"""Read-only capture of this player's BurnySc2 7.3.0 observation inputs.

No sc2 imports, RPCs, commands, RNG, or history. Schema validation is separate
from authenticity: these are serialized message copies, not original wire bytes.
"""
from __future__ import annotations

import base64
import copy
from dataclasses import dataclass
import hashlib
import math
from types import MappingProxyType
from typing import Mapping

from .pressure_context import FRAME_SCHEMA, PressureValidationError, pinned_base_build, project_pressure


WORKER_TYPES = MappingProxyType({45: "SCV", 84: "PROBE", 104: "DRONE", 116: "DRONEBURROWED"})
RAW_DISPLAY_TYPES = MappingProxyType({1: "Visible", 2: "Snapshot", 3: "Hidden", 4: "Placeholder"})


class PressureCaptureError(ValueError):
    """Missing fixed-dependency fields, bad types, or an inconsistent frame."""


def _require(value, message):
    if not value:
        raise PressureCaptureError(message)


def _integer(value, name):
    _require(type(value) is int, f"{name} must be a native int")
    return value


def _bool(value, name):
    # Fixed Unit.is_snapshot returns numpy.bool_ from PixelMap.data_numpy.
    # Accept that precise scalar conversion; never bool('False') or bool(1).
    if type(value) is bool:
        return value
    if type(value).__module__.split(".")[0] == "numpy":
        if value.ndim == 0 and value.dtype.kind == "b":
            result = value.item()
            if type(result) is bool:
                return result
    raise PressureCaptureError(f"{name} must be bool or a numpy boolean scalar")


def _freeze(value):
    if isinstance(value, Mapping):
        return MappingProxyType({key: _freeze(item) for key, item in value.items()})
    if isinstance(value, (list, tuple)):
        return tuple(_freeze(item) for item in value)
    return value


def _thaw(value):
    if isinstance(value, Mapping):
        return {key: _thaw(item) for key, item in value.items()}
    if isinstance(value, tuple):
        return [_thaw(item) for item in value]
    return value


def _proto_receipt(proto, *, include_bytes):
    full_name = proto.DESCRIPTOR.full_name
    _require(type(full_name) is str and bool(full_name), "Missing protobuf message type")
    payload = proto.SerializeToString()
    _require(type(payload) is bytes, "SerializeToString must return immutable bytes")
    result = {"protobuf_full_name": full_name, "byte_count": len(payload),
              "sha256": hashlib.sha256(payload).hexdigest()}
    if include_bytes:
        result["protobuf_base64"] = base64.b64encode(payload).decode("ascii")
    return result


def _position(unit, proto, width, height):
    position = unit.position
    x, y = position[0], position[1]
    _require(type(x) in (int, float) and type(y) in (int, float), "Unit position must be numeric")
    _require(math.isfinite(x) and math.isfinite(y), "Nonfinite unit position")
    _require(0 <= x < width and 0 <= y < height, "Unit position outside visibility grid")
    _require(x == proto.pos.x and y == proto.pos.y, "Wrapper position differs from raw unit")
    rounded = position.rounded
    _require(rounded[0] == math.floor(x) and rounded[1] == math.floor(y),
             "Point2.rounded must use floor in the pinned dependency")
    return float(x), float(y), rounded


@dataclass(frozen=True)
class PressureCapture:
    projection: Mapping
    capture_receipt: Mapping

    def to_dict(self):
        return {"projection": _thaw(self.projection), "capture_receipt": _thaw(self.capture_receipt)}


def capture_pressure_projection(bot) -> PressureCapture:
    """Capture all townhalls, enemy_units, then enemy_structures without filtering.

    Properties are evaluated on shallow wrapper copies, so new cached_property
    values do not alter live Units. Each copy also shadows Unit.class_cache with
    a detached CacheDict: Unit.type_id otherwise mutates that shared dictionary.
    Raw protobuf messages/collections are never
    modified. No unit-list sorting is used. Original source collection/index and
    raw message bytes remain available even for units subsequently excluded by
    project_pressure. The engine must separately enforce Burny version 7.3.0.
    """
    try:
        return _capture(bot)
    except PressureCaptureError:
        raise
    except (AttributeError, KeyError, IndexError, TypeError, ValueError, OverflowError) as error:
        raise PressureCaptureError(f"Incomplete or inconsistent pressure capture: {error}") from error


def _capture(bot):
    state = bot.state
    loop = _integer(state.game_loop, "state.game_loop")
    player = _integer(bot.player_id, "player_id")
    slot = _integer(bot.slot, "slot")
    build = _integer(bot.base_build, "base_build")
    _require(build == pinned_base_build(), "Unsupported SC2 base build")
    response = state.response_observation
    observed = response.observation
    _require(_integer(observed.game_loop, "response.game_loop") == loop, "Response loop mismatch")
    _require(_integer(state.common.player_id, "state.common.player_id") == player
             and _integer(observed.player_common.player_id, "response.player_id") == player,
             "Observation must belong to this player")
    visibility = state.visibility
    width = _integer(visibility.width, "visibility.width")
    height = _integer(visibility.height, "visibility.height")
    # Snapshot list membership/order before reading derived Unit properties.
    collections = [(name, tuple(getattr(bot, name)))
                   for name in ("townhalls", "enemy_units", "enemy_structures")]
    projection = {"schema": FRAME_SCHEMA, "version": 1, "base_build": build, "slot": slot,
                  "player_id": player, "game_loop": loop, "map_width": width,
                  "map_height": height, "bases": [], "enemy_units": []}
    source_units, source_types = [], {}
    for name, units in collections:
        for index, original in enumerate(units):
            unit = copy.copy(original)
            _require(unit is not original, "Unit shallow copy unexpectedly aliases live wrapper")
            _require(isinstance(original.class_cache, dict), "Unit.class_cache must be the pinned CacheDict")
            private_cache = copy.copy(original.class_cache)
            _require(private_cache is not original.class_cache and type(private_cache) is type(original.class_cache),
                     "Could not isolate Unit.class_cache")
            unit.class_cache = private_cache
            proto = unit._proto
            tag = _integer(proto.tag, "raw_unit.tag")
            unit_type = _integer(proto.unit_type, "raw_unit.unit_type")
            alliance = _integer(proto.alliance, "raw_unit.alliance")
            _require(_integer(unit.tag, "unit.tag") == tag, "Wrapper tag differs from raw unit")
            x, y, rounded = _position(unit, proto, width, height)
            raw_evidence = _proto_receipt(proto, include_bytes=True)
            type_proto = bot.game_data.units[unit_type]._proto
            _require(_integer(type_proto.unit_id, "unit_type.unit_id") == unit_type,
                     "Game-data type identity mismatch")
            type_evidence = _proto_receipt(type_proto, include_bytes=True)
            type_key = str(unit_type)
            _require(type_key not in source_types or source_types[type_key] == type_evidence,
                     "Conflicting game-data source for a unit type")
            source_types[type_key] = type_evidence
            source = {"collection": name, "collection_index": index, "tag": tag,
                      "type_id": unit_type, "unit_game_loop": _integer(unit.game_loop, "unit.game_loop"),
                      "raw_unit_proto": raw_evidence, "type_data_key": type_key}
            if name == "townhalls":
                _require(alliance == 1, "townhalls contains a non-self unit")
                _require(_bool(unit.is_structure, "base.is_structure"), "townhalls contains a non-structure")
                _require(unit.game_loop == loop, "Own base wrapper is not current")
                source["projection_index"] = len(projection["bases"])
                projection["bases"].append({"tag": tag, "x": x, "y": y})
            else:
                _require(alliance == 4, "Enemy collection contains a non-enemy unit")
                display = _integer(proto.display_type, "raw_unit.display_type")
                _require(display in RAW_DISPLAY_TYPES, "Unknown raw DisplayType enum")
                grid = _integer(visibility[rounded], "visibility[unit.position.rounded]")
                row = {"tag": tag, "type_id": unit_type, "alliance": alliance,
                       "display_type": RAW_DISPLAY_TYPES[display], "x": x, "y": y,
                       "grid_x": math.floor(x), "grid_y": math.floor(y), "visibility_grid": grid,
                       "unit_game_loop": unit.game_loop,
                       "age_in_frames": _integer(unit.age_in_frames, "unit.age_in_frames"),
                       "is_snapshot": _bool(unit.is_snapshot, "unit.is_snapshot"),
                       "is_memory": _bool(unit.is_memory, "unit.is_memory"),
                       "is_blip": _bool(unit.is_blip, "unit.is_blip"),
                       "is_flying": _bool(unit.is_flying, "unit.is_flying"),
                       "is_structure": _bool(unit.is_structure, "unit.is_structure"),
                       "is_worker": unit_type in WORKER_TYPES,
                       "can_attack_ground": _bool(unit.can_attack_ground, "unit.can_attack_ground"),
                       "is_on_screen": _bool(unit.is_on_screen, "unit.is_on_screen")}
                source["projection_index"] = len(projection["enemy_units"])
                source["classification"] = {key: row[key] for key in
                                            ("is_worker", "is_structure", "can_attack_ground", "is_flying")}
                projection["enemy_units"].append(row)
            source_units.append(source)
    _require(bot.state is state and state.game_loop == loop
             and state.response_observation is response, "Observation changed during capture")
    try:
        validated = project_pressure(projection, current_game_loop=loop)
    except PressureValidationError as error:
        raise PressureCaptureError(f"Captured projection rejected: {error}") from error
    receipt = {"schema": "sc2-pressure-input-capture", "version": 1,
               "required_burnysc2": "7.3.0", "base_build": build, "slot": slot,
               "player_id": player, "game_loop": loop,
               "observation_identity": _proto_receipt(response, include_bytes=True),
               "projection_sha256": validated.projection_sha256,
               "collection_counts": {name: len(units) for name, units in collections},
               "projected_base_rows": len(projection["bases"]),
               "projected_enemy_rows": len(projection["enemy_units"]),
               "sources": source_units, "unit_type_protos": source_types,
               "classification_basis": {
                   "worker_type_ids": {str(key): value for key, value in WORKER_TYPES.items()},
                   "worker_source": "Burny 7.3.0 BotAIInternal._prepare_units worker_types",
                   "ground_attack_source": "Burny 7.3.0 Unit.can_attack_ground; includes Battlecruiser/Oracle overrides",
                   "structure_source": "Unit.is_structure from game_data unit-type attributes",
                   "flying_source": "Unit.is_flying; raw flying flag or GravitonBeam buff",
                   "grid_source": "state.visibility[unit.position.rounded]; Point2.rounded is floor; PixelMap indexes [y,x]"},
               "scope": "Complete supplied Burny collections, not all map units or all raw observation objects; serialized message copies are not wire-authenticated truth"}
    return PressureCapture(validated.projection, _freeze(receipt))
