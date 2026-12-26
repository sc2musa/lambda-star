"""Opt-in SC2 action transport evidence, without changing the action pipeline.

Root wiring (all callbacks are synchronous; do not call a filter/combiner twice)::

    client, audit = make_audited_client(server._ws, slot=slot, output_dir=out)
    bot.transport_audit = audit
    # After a BT adapter adds UnitCommand objects:
    audit.register_macro(loop, tree_sha, node_id, action_name, added_commands)
    # Around the existing TreeZerg._do_actions implementation:
    audit.flush_seen(loop, actions)
    try:
        return await super()._do_actions(actions, *args, **kwargs)
    finally:
        audit.flush_finished()  # pass error=exception if available
    # At the outer game boundary, retain original game errors separately:
    try:
        audit.finalize()
    except AuditIntegrityError:
        # Persist failure in the match receipt and invalidate/STOP the batch.
        ...

No request is added, resent or altered. The live projection scans only protobuf
top-level envelopes; complete action/error bytes are retained without capacity caps.
Action protobuf decoding and command-to-wire matching happen on recorded copies
in finalize. The optional observation boundary hook also parses a byte copy
to prove the unchanged Client return equals an actually received packet. Transport submission is not server acceptance or unit production.
"""
from __future__ import annotations

import base64
from collections import Counter, defaultdict
from dataclasses import asdict
import hashlib
import json
import math
from pathlib import Path
import struct
import zlib

from .wire_audit import (AuditIntegrityError, BoundedMemorySink, ObservedWebSocket,
                         PayloadProjection, _type_name)


ENVELOPE_KINDS = {
    1: "create_game", 2: "join_game", 3: "restart_game", 4: "start_replay",
    5: "leave_game", 6: "quick_save", 7: "quick_load", 8: "quit", 9: "game_info",
    10: "observation", 11: "action", 12: "step", 13: "data", 14: "query",
    15: "save_replay", 16: "replay_info", 17: "available_maps", 18: "save_map",
    19: "ping", 20: "debug", 21: "obs_action", 22: "map_command",
}
DEFAULT_LIMITS = {
    "wire_events": None, "wire_projection_bytes": None,
    "projection_bytes": None, "records": None,
    "record_bytes": None, "live_commands": None,
}


def _json_bytes(value):
    return json.dumps(value, ensure_ascii=True, separators=(",", ":"), allow_nan=False).encode("utf-8")


def _b64(raw):
    return base64.b64encode(raw).decode("ascii")


def _varint(raw, offset):
    value = 0
    for shift in range(0, 70, 7):
        if offset >= len(raw):
            raise AuditIntegrityError("truncated protobuf varint")
        byte = raw[offset]
        offset += 1
        value |= (byte & 127) << shift
        if not byte & 128:
            if shift == 63 and byte > 1:
                raise AuditIntegrityError("oversized protobuf varint")
            return value, offset
    raise AuditIntegrityError("unterminated protobuf varint")


def _fields(raw):
    """Yield top-level fields in source order, skipping nested payloads by length."""
    raw = memoryview(raw)
    offset = 0
    while offset < len(raw):
        key, offset = _varint(raw, offset)
        number, wire_type = key >> 3, key & 7
        if not number:
            raise AuditIntegrityError("zero protobuf field")
        if wire_type == 0:
            value, offset = _varint(raw, offset)
        elif wire_type in (1, 5):
            length = 8 if wire_type == 1 else 4
            value = raw[offset:offset + length]
            offset += length
        elif wire_type == 2:
            length, offset = _varint(raw, offset)
            value = raw[offset:offset + length]
            offset += length
        else:
            raise AuditIntegrityError("unsupported protobuf wire type")
        if offset > len(raw):
            raise AuditIntegrityError("truncated protobuf field")
        yield number, wire_type, value


def envelope_header(direction, raw):
    """No dependency imports and no nested observation parsing or retention."""
    result = {"kind": None, "id_present": False, "id": None,
              "status_present": False, "status": None, "errors": []}
    for number, wire_type, value in _fields(raw):
        if number in ENVELOPE_KINDS:
            if wire_type != 2 or result["kind"] is not None:
                raise AuditIntegrityError("unexpected/multiple envelope body")
            result["kind"] = ENVELOPE_KINDS[number]
        elif number == 97:
            if wire_type != 0 or result["id_present"]:
                raise AuditIntegrityError("invalid/repeated request id")
            result.update(id_present=True, id=value)
        elif direction == "receive" and number == 98:
            if wire_type != 2:
                raise AuditIntegrityError("invalid protocol error")
            result["errors"].append(bytes(value).decode("utf-8"))
        elif direction == "receive" and number == 99:
            if wire_type != 0 or result["status_present"]:
                raise AuditIntegrityError("invalid/repeated status")
            result.update(status_present=True, status=value)
    return result


def _float32(value):
    number = float(value)
    if not math.isfinite(number):
        raise AuditIntegrityError("nonfinite command coordinate")
    encoded = struct.pack("<f", number)
    rounded = struct.unpack("<f", encoded)[0]
    if not math.isfinite(rounded):
        raise AuditIntegrityError("coordinate overflows float32")
    return rounded, encoded.hex()


def _point(x, y):
    x, xb = _float32(x)
    y, yb = _float32(y)
    return {"kind": "point", "x": x, "y": y, "x_f32_hex": xb, "y_f32_hex": yb}


def command_fields(command):
    """Snapshot known UnitCommand fields; do not invoke combining_tuple/filter."""
    ability = getattr(command.ability, "value", command.ability)
    tag = command.unit.tag
    if type(ability) is not int or type(tag) is not int or type(command.queue) is not bool:
        raise AuditIntegrityError("noncanonical command ability/tag/queue")
    target = command.target
    if target is None:
        selected = {"kind": "none"}
    elif hasattr(target, "tag"):
        if type(target.tag) is not int:
            raise AuditIntegrityError("noninteger target tag")
        selected = {"kind": "unit", "tag": target.tag}
    elif hasattr(target, "x") and hasattr(target, "y"):
        selected = _point(target.x, target.y)
    elif isinstance(target, tuple) and len(target) == 2:
        selected = _point(*target)
    else:
        raise AuditIntegrityError("unknown UnitCommand target type")
    return {"ability_id": ability, "unit_tag": tag, "queue": command.queue, "target": selected}


def decode_action_payload(direction, raw, *, protocol_module=None):
    """Parse a retained byte COPY after the game; never feed serialization back.

    Raw Action message slices retain original ordering/unknown fields. Parsed
    semantic summaries are additional evidence, not replacement wire bytes.
    """
    if protocol_module is None:
        from s2clientprotocol import sc2api_pb2 as protocol_module
    message = protocol_module.Request() if direction == "send" else protocol_module.Response()
    message.ParseFromString(raw)
    result = envelope_header(direction, raw)
    result["raw_sha256"] = hashlib.sha256(raw).hexdigest()
    result["raw_size"] = len(raw)
    result["actions"] = []
    result["action_results"] = None
    if result["kind"] != "action":
        return result
    if direction == "receive":
        result["action_results"] = [int(value) for value in message.action.result]
        return result
    action_packets = []
    for number, wire_type, body in _fields(raw):
        if number == 11 and wire_type == 2:
            for field, nested_type, action_bytes in _fields(body):
                if field == 1 and nested_type == 2:
                    action_packets.append(bytes(action_bytes))
    if len(action_packets) != len(message.action.actions):
        raise AuditIntegrityError("protobuf action count disagrees with source envelope")
    for index, (action, packet) in enumerate(zip(message.action.actions, action_packets)):
        row = {"index": index, "raw_action_bytes_b64": _b64(packet),
               "raw_action_sha256": hashlib.sha256(packet).hexdigest(),
               "has_action_raw": action.HasField("action_raw"),
               "game_loop_present": action.HasField("game_loop"),
               "game_loop": int(action.game_loop) if action.HasField("game_loop") else None,
               "unit_command": None}
        if action.HasField("action_raw") and action.action_raw.HasField("unit_command"):
            command = action.action_raw.unit_command
            target_name = command.WhichOneof("target")
            if target_name == "target_unit_tag":
                target = {"kind": "unit", "tag": int(command.target_unit_tag)}
            elif target_name == "target_world_space_pos":
                point = command.target_world_space_pos
                target = _point(point.x, point.y)
                target["x_present"], target["y_present"] = point.HasField("x"), point.HasField("y")
            else:
                target = {"kind": "none"}
            row["unit_command"] = {
                "ability_id": int(command.ability_id), "ability_present": command.HasField("ability_id"),
                "unit_tags": [int(tag) for tag in command.unit_tags],
                "queue": bool(command.queue_command), "queue_present": command.HasField("queue_command"),
                "target": target, "target_field": target_name,
            }
        result["actions"].append(row)
    return result


def _semantic_key(fields):
    target = fields["target"]
    target_key = (("point", target["x_f32_hex"], target["y_f32_hex"]) if target["kind"] == "point"
                  else ("unit", target["tag"]) if target["kind"] == "unit" else ("none",))
    return fields["ability_id"], fields["queue"], target_key


def _event_export(event):
    result = asdict(event)
    if result["payload"] is not None:
        selected = result["payload"].pop("projection_bytes")
        result["payload"]["projection_bytes_b64"] = None if selected is None else _b64(selected)
    return result


def _projection(event):
    evidence = event.get("payload")
    if not evidence or evidence.get("projection_bytes_b64") is None:
        return None
    raw = base64.b64decode(evidence["projection_bytes_b64"], validate=True)
    if hashlib.sha256(raw).hexdigest() != evidence["projection_sha256"]:
        raise AuditIntegrityError("projection hash mismatch")
    return json.loads(raw)


def match_macro_to_wire(records, wire_events, *, decoder=decode_action_payload):
    """Offline conservative linkage. Ambiguous/mutated sources are not submitted.

    Raw request/response ID absence is explicit. Context-only response relations
    require one action request and one action/error response in the same client
    call, in observed sequence, with no conflicting protocol IDs. No result code
    is promoted to acceptance/production of an individual macro command here.
    """
    calls, call_ends, registrations, flushes, flush_ends = {}, {}, [], {}, {}
    macro_ids = set()
    last_cursor = 0
    wire_count = len(wire_events)
    for sequence, record in enumerate(records, 1):
        cursor = record.get("wire_event_cursor")
        if (type(record.get("sequence")) is not int or record["sequence"] != sequence or
                type(cursor) is not int or not last_cursor <= cursor <= wire_count):
            raise AuditIntegrityError("metadata sequence gap or invalid wire cursor")
        last_cursor = cursor
        if record["kind"] == "client_actions_input":
            if record["call_id"] in calls:
                raise AuditIntegrityError("duplicate Client.actions begin")
            calls[record["call_id"]] = record
        elif record["kind"] == "client_actions_finished":
            if record["call_id"] in call_ends:
                raise AuditIntegrityError("duplicate Client.actions end")
            call_ends[record["call_id"]] = record
        elif record["kind"] in ("macro_registered", "combat_registered"):
            source_id = record.get("macro_id") if record["kind"] == "macro_registered" else record.get("combat_id")
            if record["kind"] == "combat_registered" and (record.get("source_scope") != "fixed_combat" or
                    record.get("action_name") != "attack" or not record.get("source_record_id") or
                    "node_id" in record or "macro_id" in record):
                raise AuditIntegrityError("combat source must not claim a BT node")
            if not isinstance(source_id, str) or source_id in macro_ids:
                raise AuditIntegrityError("duplicate macro registration id")
            macro_ids.add(source_id)
            registrations.append(record)
        elif record["kind"] == "flush_seen":
            if record["flush_id"] in flushes:
                raise AuditIntegrityError("duplicate flush begin")
            flushes[record["flush_id"]] = record
        elif record["kind"] == "flush_finished":
            if record["flush_id"] in flush_ends:
                raise AuditIntegrityError("duplicate flush end")
            flush_ends[record["flush_id"]] = record
        else:
            raise AuditIntegrityError("unknown lifecycle metadata record")
    if set(calls) != set(call_ends) or set(flushes) != set(flush_ends):
        raise AuditIntegrityError("incomplete Client.actions or flush begin/end pair")
    for flush_id, begin in flushes.items():
        end = flush_ends[flush_id]
        if begin["sequence"] >= end["sequence"] or begin["wire_event_cursor"] > end["wire_event_cursor"]:
            raise AuditIntegrityError("flush ends before it begins")
    for call_id, begin in calls.items():
        end = call_ends[call_id]
        if (begin["sequence"] >= end["sequence"] or begin["wire_event_cursor"] > end["wire_event_cursor"] or
                begin["flush_id"] != end["flush_id"]):
            raise AuditIntegrityError("Client.actions begin/end disagreement")
        if begin["flush_id"] is not None:
            flush = flushes.get(begin["flush_id"])
            finish = flush_ends.get(begin["flush_id"])
            if (flush is None or finish is None or
                    not flush["sequence"] < begin["sequence"] < end["sequence"] < finish["sequence"] or
                    not flush["wire_event_cursor"] <= begin["wire_event_cursor"] <= end["wire_event_cursor"] <= finish["wire_event_cursor"]):
                raise AuditIntegrityError("Client.actions lies outside its flush")
    requests, responses, completed = [], [], {}
    seen_ids, last_sequences = set(), {}
    for event in wire_events:
        if event["event_id"] in seen_ids:
            raise AuditIntegrityError("duplicate wire event")
        seen_ids.add(event["event_id"])
        client = event["client_id"]
        if event["sequence"] != last_sequences.get(client, 0) + 1:
            raise AuditIntegrityError("wire event sequence gap")
        last_sequences[client] = event["sequence"]
        if len(last_sequences) != 1:
            raise AuditIntegrityError("per-client receipt mixes multiple clients")
        metadata = _projection(event)
        if event["kind"] != "receive_failure" and metadata is None:
            raise AuditIntegrityError("missing transport projection")
        if metadata is not None and metadata["call_id"] is not None:
            begin = calls.get(metadata["call_id"])
            end = call_ends.get(metadata["call_id"])
            if (begin is None or end is None or
                    not begin["wire_event_cursor"] < event["sequence"] <= end["wire_event_cursor"] or
                    metadata["flush_id"] != begin["flush_id"]):
                raise AuditIntegrityError("wire event lies outside its Client.actions call")
        if event["kind"] == "send_completed":
            if event["operation_id"] in completed:
                raise AuditIntegrityError("duplicate completion for operation")
            completed[event["operation_id"]] = event
        if event["kind"] not in ("send_attempt", "receive"):
            continue
        if not metadata or metadata["raw_payload_b64"] is None:
            continue
        raw = base64.b64decode(metadata["raw_payload_b64"], validate=True)
        evidence = event["payload"]
        if len(raw) != evidence["raw_size"] or hashlib.sha256(raw).hexdigest() != evidence["raw_sha256"]:
            raise AuditIntegrityError("retained raw payload hash/size mismatch")
        direction = "send" if event["kind"] == "send_attempt" else "receive"
        parsed = decoder(direction, raw)
        if parsed["kind"] != metadata["header"]["kind"]:
            raise AuditIntegrityError("live header disagrees with offline decoder")
        row = {"event_id": event["event_id"], "sequence": event["sequence"],
               "operation_id": event["operation_id"], "call_id": metadata["call_id"],
               "flush_id": metadata["flush_id"], "parsed": parsed,
               "projection_sha256": evidence["projection_sha256"]}
        (requests if direction == "send" else responses).append(row)
    requests = [request for request in requests if request["parsed"]["kind"] == "action"]
    requests_by_call, responses_by_call = defaultdict(list), defaultdict(list)
    for request in requests:
        requests_by_call[request["call_id"]].append(request)
    for response in responses:
        responses_by_call[response["call_id"]].append(response)
    for request in requests:
        success = completed.get(request["operation_id"])
        request["send_completed"] = success is not None
        request["completion_event_id"] = None if success is None else success["event_id"]
        if success is not None:
            completion_meta = _projection(success)
            if (success["payload"]["raw_sha256"] != request["parsed"]["raw_sha256"] or
                    success["payload"]["raw_size"] != request["parsed"]["raw_size"] or
                    success["payload"]["projection_sha256"] != request["projection_sha256"] or
                    completion_meta["call_id"] != request["call_id"] or success["sequence"] <= request["sequence"]):
                raise AuditIntegrityError("send completion does not bind original request")
        peers = [peer for peer in responses_by_call[request["call_id"]] if
                 peer["call_id"] is not None and peer["sequence"] > (success["sequence"] if success else request["sequence"]) and
                 (peer["parsed"]["kind"] == "action" or peer["parsed"]["errors"])]
        sibling_requests = requests_by_call[request["call_id"]]
        relation = "unresolved"
        if success is not None and len(peers) == len(sibling_requests) == 1:
            rp, sp = request["parsed"], peers[0]["parsed"]
            if rp["id_present"] and sp["id_present"] and rp["id"] == sp["id"]:
                relation = "matching_protocol_id_and_call"
            elif not rp["id_present"] and not sp["id_present"]:
                relation = "unique_call_context_without_protocol_id"
        request["response_relation"] = relation
        request["response_event_ids"] = [peer["event_id"] for peer in peers]
    # Index identities once. A complete late-game trace can contain tens of
    # thousands of registrations; repeated whole-match scans are unnecessary.
    flushes_by_command, calls_by_command = defaultdict(list), defaultdict(list)
    for flush in flushes.values():
        for command_id in dict.fromkeys(item["command_id"] for item in flush["commands"]):
            flushes_by_command[command_id].append(flush)
    for call in calls.values():
        for command_id in dict.fromkeys(item["command_id"] for item in call["commands"]):
            calls_by_command[command_id].append(call)
    registration_counts = Counter(item["command_id"] for registration in registrations
                                  for item in registration["commands"])
    outputs = []
    for registration in registrations:
        for registered in registration["commands"]:
            command_id, fields = registered["command_id"], registered["fields"]
            seen_flushes = flushes_by_command[command_id]
            seen_calls = calls_by_command[command_id]
            for flush in seen_flushes:
                if (registration["sequence"] >= flush["sequence"] or
                        registration["wire_event_cursor"] > flush["wire_event_cursor"] or
                        registration["game_loop"] != flush["game_loop"]):
                    raise AuditIntegrityError("macro registration must precede its same-loop flush")
            for call in seen_calls:
                if (call["flush_id"] not in {flush["flush_id"] for flush in seen_flushes} or
                        registration["sequence"] >= call["sequence"] or
                        registration["wire_event_cursor"] > call["wire_event_cursor"]):
                    raise AuditIntegrityError("registered macro was not forwarded through its flush")
            row = {"command_id": command_id,
                   "game_loop": registration["game_loop"], "tree_sha": registration["tree_sha"],
                   "action_name": registration["action_name"],
                   "flush_ids": [item["flush_id"] for item in seen_flushes],
                   "call_ids": [item["call_id"] for item in seen_calls], "matches": [],
                   "status": "unflushed", "transport_submitted": False,
                   "server_acceptance": "not_inferred", "production_complete": "not_inferred"}
            if registration['kind'] == 'macro_registered':
                row.update(macro_id=registration['macro_id'], node_id=registration['node_id'])
            else:
                row.update(combat_id=registration['combat_id'], source_scope='fixed_combat',
                           source_record_id=registration['source_record_id'])
            if seen_flushes:
                row["status"] = "filtered_or_not_forwarded"
            if seen_calls:
                row["status"] = "unmatched_wire"
            duplicate_sources = False
            mutation = any(item["fields"] != fields for call in seen_calls for item in call["commands"]
                           if item["command_id"] == command_id)
            mutation |= any(item["fields"] != fields for flush in seen_flushes for item in flush["commands"]
                            if item["command_id"] == command_id)
            for call in seen_calls:
                equivalents = [item for item in call["commands"] if item["fields"] == fields]
                duplicate_sources |= len(equivalents) != 1
                if call["flush_id"] not in row["flush_ids"]:
                    mutation = True
                for request in requests_by_call[call["call_id"]]:
                    if request["flush_id"] != call["flush_id"]:
                        continue
                    for action in request["parsed"]["actions"]:
                        command = action["unit_command"]
                        if command is None or not command["ability_present"]:
                            continue
                        if fields["unit_tag"] in command["unit_tags"] and _semantic_key(fields) == _semantic_key(command):
                            duplicate_sources |= command["unit_tags"].count(fields["unit_tag"]) != 1
                            row["matches"].append({"request_event_id": request["event_id"],
                                                   "action_index": action["index"],
                                                   "send_completed": request["send_completed"],
                                                   "response_relation": request["response_relation"]})
            duplicate_registrations = registration_counts[command_id] != 1
            if mutation or duplicate_sources or duplicate_registrations or len(row["matches"]) > 1:
                row["status"] = "ambiguous"
            elif len(row["matches"]) == 1:
                row["transport_submitted"] = row["matches"][0]["send_completed"]
                row["status"] = "submitted" if row["transport_submitted"] else "send_failed_or_unconfirmed"
            outputs.append(row)
    result = {"macro_commands": [r for r in outputs if 'macro_id' in r], "action_requests": requests, "retained_responses": responses,
            "submitted_definition": "unique identity-and-fields linkage to actual send_completed only",
            "acceptance_or_production_inferred": False}
    if any(r['kind'] == 'combat_registered' for r in registrations):
        result['combat_commands'] = [r for r in outputs if 'combat_id' in r]
    return result


class PressureTransportAudit:
    def __init__(self, raw_ws, *, slot, output_dir, limits=None, decoder=decode_action_payload,
                 game_time_limit=None):
        if type(slot) is not int or slot < 1:
            raise ValueError("slot must be positive integer")
        self.slot, self.output_dir = slot, Path(output_dir)
        self.limits = dict(DEFAULT_LIMITS)
        if limits:
            if set(limits) - set(self.limits):
                raise ValueError("unknown transport audit limit")
            self.limits.update(limits)
        if any(value is not None and (type(value) is not int or value <= 0) for value in self.limits.values()):
            raise ValueError("transport audit limits must be None or positive integers")
        self.decoder = decoder
        if game_time_limit is not None and (not math.isfinite(float(game_time_limit)) or float(game_time_limit) <= 0):
            raise ValueError("game_time_limit must be finite and positive")
        self.game_time_limit = None if game_time_limit is None else float(game_time_limit)
        # Only the latest wire observation and at most two returned boundary
        # snapshots are retained. Bulk observations never enter the wire event sink.
        self._observation_max_bytes = None
        self._pending_observation_raw = self._last_observation_packet = None
        self._observation_call_sequence = 0
        self._last_observation_call = self._last_returned = self._first_over_cap = None
        self._observation_final = None
        self.records, self._record_bytes, self._refs = [], 0, {}
        self._command_seq = self._macro_seq = self._flush_seq = self._call_seq = 0
        self._combat_seq = 0
        self._active_flush = self._active_call = None
        self._fault_count, self._first_fault, self._final = 0, None, None
        self._sealed = False
        self._sealed_records_digest = None
        self.sink = BoundedMemorySink(max_events=self.limits["wire_events"],
                                      max_projection_bytes=self.limits["wire_projection_bytes"])
        self.websocket = ObservedWebSocket(raw_ws, client_id=f"slot{slot}", enabled=True,
                                           record=self._record_wire, projector=self._project,
                                           max_projection_bytes=self.limits["projection_bytes"])

    def _fault(self, stage, error):
        self._fault_count += 1
        if self._first_fault is None:
            self._first_fault = {"stage": stage, "exception_type": _type_name(error)}

    def _add(self, kind, **values):
        self._require_open()
        record = {"sequence": len(self.records) + 1, "kind": kind,
                  "wire_event_cursor": self.websocket.integrity_snapshot()["event_attempts"], **values}
        encoded = _json_bytes(record)
        if ((self.limits["records"] is not None and len(self.records) >= self.limits["records"]) or
                (self.limits["record_bytes"] is not None and self._record_bytes + len(encoded) > self.limits["record_bytes"])):
            raise AuditIntegrityError("transport metadata record budget exhausted")
        self.records.append(json.loads(encoded))
        self._record_bytes += len(encoded)

    def _project(self, direction, raw):
        self._require_open()
        header = envelope_header(direction, raw)
        if self.game_time_limit is not None and direction == "receive" and header["kind"] == "observation":
            self._pending_observation_raw = bytes(raw)
        keep_raw = header["kind"] == "action" or bool(header["errors"])
        selected = {"schema": "pressure-transport-envelope-v1", "direction": direction,
                    "slot": self.slot, "flush_id": self._active_flush, "call_id": self._active_call,
                    "header": header, "raw_payload_b64": _b64(raw) if keep_raw else None}
        return PayloadProjection("pressure-transport-envelope-v1", _json_bytes(selected))

    def _require_open(self):
        if self._sealed:
            raise AuditIntegrityError("activity after transport audit was sealed")

    def _record_wire(self, event):
        self._require_open()
        self.sink(event)
        if self._pending_observation_raw is not None and event.kind == "receive":
            raw = self._pending_observation_raw
            self._pending_observation_raw = None
            if event.payload.raw_sha256 != hashlib.sha256(raw).hexdigest():
                raise AuditIntegrityError("observation event/raw binding mismatch")
            self._last_observation_packet = (raw, event.event_id, event.sequence)

    def _observation_begin(self):
        if self.game_time_limit is None:
            return None
        try:
            self._require_open()
            self._observation_call_sequence += 1
            self._last_observation_call = {
                "call_sequence": self._observation_call_sequence,
                "begin_wire_event_cursor": self.websocket.integrity_snapshot()["event_attempts"],
                "end_wire_event_cursor": None, "status": "started",
                "exception_type": None, "cancelled": False,
            }
            return self._observation_call_sequence
        except BaseException as error:
            self._fault("observation_begin", error)
            return None

    def _observation_end(self, call_sequence, result=None, error=None):
        if self.game_time_limit is None:
            return
        try:
            import asyncio
            self._require_open()
            call = self._last_observation_call
            if call is None or call["call_sequence"] != call_sequence or call["status"] != "started":
                raise AuditIntegrityError("observation call boundary mismatch")
            call.update(end_wire_event_cursor=self.websocket.integrity_snapshot()["event_attempts"],
                        status="failed" if error is not None else "returned",
                        exception_type=None if error is None else _type_name(error),
                        cancelled=isinstance(error, asyncio.CancelledError))
            if error is not None:
                return
            from s2clientprotocol import sc2api_pb2
            if self._last_observation_packet is None:
                raise AuditIntegrityError("returned observation lacks actual wire packet")
            raw, event_id, sequence = self._last_observation_packet
            parsed = sc2api_pb2.Response()
            parsed.ParseFromString(raw)
            if parsed != result or not parsed.HasField("observation") or not call["begin_wire_event_cursor"] < sequence <= call["end_wire_event_cursor"]:
                raise AuditIntegrityError("returned observation is not the recorded wire response")
            observation = parsed.observation.observation
            header = envelope_header("receive", raw)
            snapshot = {"response_sha256": hashlib.sha256(raw).hexdigest(),
                        "response_bytes": len(raw), "wire_event_id": event_id,
                        "wire_event_sequence": sequence, "call_sequence": call_sequence,
                        "request_id": header["id"], "request_id_present": header["id_present"],
                        "game_loop": int(observation.game_loop),
                        "player_id": int(observation.player_common.player_id),
                        "player_results": [{"player_id": int(r.player_id), "result": int(r.result)}
                                           for r in parsed.observation.player_result],
                        "raw_wire_binding_equal": True, "_raw": raw}
            self._last_returned = snapshot
            if (self._first_over_cap is None and not snapshot["player_results"] and
                    snapshot["game_loop"] / 22.4 > self.game_time_limit):
                self._first_over_cap = snapshot
        except BaseException as fault:
            self._fault("observation_end", fault)

    def observation_snapshot(self, *, include_payload=False):
        def exported(value):
            if value is None:
                return None
            result = {key: item for key, item in value.items() if key != "_raw"}
            if include_payload:
                result["response_zlib_base64"] = _b64(zlib.compress(value["_raw"]))
            return result
        return {"schema": "sc2-client-observation-v1", "slot": self.slot,
                "game_time_limit_seconds": self.game_time_limit,
                "raw_packet_byte_limit": self._observation_max_bytes,
                "last_returned": exported(self._last_returned),
                "first_over_cap": exported(self._first_over_cap),
                "last_call": None if self._last_observation_call is None else dict(self._last_observation_call)}

    def _commands(self, commands):
        if not isinstance(commands, (list, tuple)):
            raise AuditIntegrityError("audit commands require an already materialized list/tuple")
        result = []
        for command in commands:
            key = id(command)
            retained = self._refs.get(key)
            if retained is None:
                if self.limits["live_commands"] is not None and len(self._refs) >= self.limits["live_commands"]:
                    raise AuditIntegrityError("live command reference budget exhausted")
                self._command_seq += 1
                retained = (command, f"slot{self.slot}/command/{self._command_seq}")
                self._refs[key] = retained
            elif retained[0] is not command:
                raise AuditIntegrityError("command identity reuse while strong reference exists")
            result.append({"command_id": retained[1], "fields": command_fields(command)})
        return result

    def register_macro(self, game_loop, tree_sha, node_id, action_name, commands):
        try:
            self._require_open()
            self._macro_seq += 1
            rows = self._commands(commands)
            self._add("macro_registered", macro_id=f"slot{self.slot}/macro/{self._macro_seq}",
                      game_loop=int(game_loop), tree_sha=str(tree_sha), node_id=str(node_id),
                      action_name=str(action_name), commands=rows)
            return [row["command_id"] for row in rows]
        except BaseException as error:
            self._fault("register_macro", error)
            return []

    def register_combat(self, game_loop, tree_sha, source_record_id, commands):
        """Record original fixed-combat objects; never represent them as BT nodes."""
        try:
            self._require_open()
            self._combat_seq += 1
            rows = self._commands(commands)
            self._add('combat_registered', combat_id=f'slot{self.slot}/combat/{self._combat_seq}',
                source_scope='fixed_combat', source_record_id=str(source_record_id),
                game_loop=int(game_loop), tree_sha=str(tree_sha), action_name='attack', commands=rows)
            return [row['command_id'] for row in rows]
        except BaseException as error:
            self._fault('register_combat', error)
            return []

    def flush_seen(self, game_loop, commands):
        try:
            self._require_open()
            if self._active_flush is not None:
                raise AuditIntegrityError("overlapping flushes")
            self._flush_seq += 1
            self._active_flush = f"slot{self.slot}/flush/{self._flush_seq}"
            self._add("flush_seen", flush_id=self._active_flush, game_loop=int(game_loop),
                      commands=self._commands(commands))
            return self._active_flush
        except BaseException as error:
            self._fault("flush_seen", error)
            return None

    def flush_finished(self, error=None):
        try:
            if self._active_flush is None:
                raise AuditIntegrityError("flush_finished without flush_seen")
            self._add("flush_finished", flush_id=self._active_flush,
                      exception_type=None if error is None else _type_name(error),
                      released_command_ids=[entry[1] for entry in self._refs.values()])
        except BaseException as fault:
            self._fault("flush_finished", fault)
        finally:
            self._active_flush = None
            self._refs.clear()

    def _actions_begin(self, actions, return_successes):
        call_id = None
        try:
            self._require_open()
            if self._active_call is not None:
                raise AuditIntegrityError("overlapping Client.actions calls")
            self._call_seq += 1
            call_id = f"slot{self.slot}/actions/{self._call_seq}"
            self._active_call = call_id
            selected = actions if isinstance(actions, list) else [actions]
            self._add("client_actions_input", call_id=call_id, flush_id=self._active_flush,
                      return_successes=return_successes, commands=self._commands(selected))
        except BaseException as error:
            self._fault("client_actions_input", error)
        return call_id

    def _actions_end(self, call_id, result=None, error=None):
        try:
            self._add("client_actions_finished", call_id=call_id, flush_id=self._active_flush,
                      exception_type=None if error is None else _type_name(error),
                      returned_list_length=len(result) if isinstance(result, list) else None,
                      meaning="return list is not evidence of individual command success")
        except BaseException as fault:
            self._fault("client_actions_finished", fault)
        finally:
            if self._active_call == call_id:
                self._active_call = None
            # Calls outside a bot flush must not retain UnitCommand objects.
            if self._active_flush is None:
                self._refs.clear()

    def integrity_snapshot(self):
        self._check_sealed_records()
        wire = self.websocket.integrity_snapshot()
        return {"valid": self._fault_count == 0 and wire["valid"], "fault_count": self._fault_count,
                "first_fault": None if self._first_fault is None else dict(self._first_fault), "wire": wire,
                "active_flush": self._active_flush, "active_call": self._active_call,
                "retained_commands": len(self._refs), "sealed": self._sealed}

    def assert_integrity(self):
        self._check_sealed_records()
        self.websocket.assert_integrity()
        if self._fault_count:
            raise AuditIntegrityError(f"slot{self.slot}: {self._fault_count} transport audit faults; {self._first_fault}")

    def _check_sealed_records(self):
        # Public offline records remain inspectable, but a caller cannot mutate
        # them after finalization and reuse the original valid receipt hash.
        if self._sealed_records_digest is not None:
            try:
                if hashlib.sha256(_json_bytes(self.records)).hexdigest() != self._sealed_records_digest:
                    raise AuditIntegrityError("metadata changed after transport audit was sealed")
            except BaseException as error:
                self._fault("sealed_records_changed", error)
                self._sealed_records_digest = None  # Sticky fault; do not re-log indefinitely.

    def finalize(self):
        """Persist first, then raise if invalid; never treat [] as game success.

        On I/O failure the exception propagates as AuditIntegrityError, and the
        outer match receipt must record it. Existing evidence is never overwritten.
        Repeated calls after a successful write are idempotent and recheck health.
        """
        if self._final is not None:
            self.assert_integrity()
            return dict(self._final)
        if self._sealed:
            self._fault("repeated_incomplete_finalize", AuditIntegrityError())
            self.assert_integrity()
        self._sealed = True
        if self._active_flush is not None or self._active_call is not None:
            self._fault("finalize_incomplete_context", AuditIntegrityError())
        events = [_event_export(event) for event in self.sink.events]
        linkage = None
        try:
            linkage = match_macro_to_wire(self.records, events, decoder=self.decoder)
        except BaseException as error:
            self._fault("offline_match", error)
        retained = [entry[1] for entry in self._refs.values()]
        self._refs.clear()
        self._sealed_records_digest = hashlib.sha256(_json_bytes(self.records)).hexdigest()
        if self.game_time_limit is not None:
            boundary = self.observation_snapshot(include_payload=True)
            boundary["integrity"] = self.integrity_snapshot()
            target = self.output_dir / f"client-observation-player-{self.slot}.json"
            try:
                self.output_dir.mkdir(parents=True, exist_ok=True)
                with target.open("xb") as handle:
                    handle.write(_json_bytes(boundary))
                self._observation_final = {"path": target.name, "sha256": hashlib.sha256(target.read_bytes()).hexdigest(),
                                           "bytes": target.stat().st_size}
            except BaseException as error:
                self._fault("observation_finalize_io", error)
        receipt = {"schema": "pressure-transport-audit-v1", "slot": self.slot,
                   "integrity": self.integrity_snapshot(), "limits": self.limits,
                   "record_bytes": self._record_bytes, "wire_projection_bytes": self.sink.projection_bytes,
                   "released_at_finalize_command_ids": retained,
                   "records": self.records, "wire_events": events, "linkage": linkage}
        if self.game_time_limit is not None:
            receipt["client_observation"] = self._observation_final
        target = self.output_dir / f"transport-player-{self.slot}.json"
        try:
            self.output_dir.mkdir(parents=True, exist_ok=True)
            with target.open("xb") as handle:
                handle.write(_json_bytes(receipt))
        except BaseException as error:
            self._fault("finalize_io", error)
            raise AuditIntegrityError(f"transport audit could not persist slot{self.slot}") from error
        self._final = {"path": str(target), "sha256": hashlib.sha256(target.read_bytes()).hexdigest(),
                       "valid": receipt["integrity"]["valid"]}
        self.assert_integrity()
        return dict(self._final)


def make_audited_client(raw_ws, *, slot, output_dir, client_class=None, limits=None,
                        decoder=decode_action_payload, game_time_limit=None):
    """Return a Client subclass INSTANCE plus its per-client audit.

    client_class/decoder injection is for pure offline tests. Production omits
    both, uses the pinned installed Client, and performs one super call unchanged.
    """
    if client_class is None:
        from sc2.client import Client as client_class
    audit = PressureTransportAudit(raw_ws, slot=slot, output_dir=output_dir, limits=limits, decoder=decoder,
                                    game_time_limit=game_time_limit)

    class AuditedClient(client_class):
        async def observation(self, *args, **kwargs):
            call_sequence = audit._observation_begin()
            try:
                result = await super().observation(*args, **kwargs)
            except BaseException as error:
                audit._observation_end(call_sequence, error=error)
                raise
            audit._observation_end(call_sequence, result=result)
            return result

        async def actions(self, actions, return_successes=False):
            call_id = audit._actions_begin(actions, return_successes)
            try:
                result = await super().actions(actions, return_successes=return_successes)
            except BaseException as error:
                audit._actions_end(call_id, error=error)
                raise
            audit._actions_end(call_id, result=result)
            return result

    return AuditedClient(audit.websocket), audit
