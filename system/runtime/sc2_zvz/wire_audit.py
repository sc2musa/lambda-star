"""Per-client, opt-in observation of existing WebSocket byte calls.

Only the original socket operation is awaited. Audit faults are sticky, bounded
metadata: they must be persisted and checked with ``assert_integrity`` in the
integrator's finally path. They do not replace a socket return, error or cancel.
An audit containing any fault is unusable, even if some events were recorded.

The hash covers a byte copy at the Python call/return boundary, not a packet
capture. Mutable send inputs are forwarded unchanged, so callers must not mutate
them while sending if they need the snapshot to describe the bytes consumed by
the underlying transport. No raw observation bytes are retained by default.
"""
from __future__ import annotations

import asyncio
from dataclasses import dataclass
import hashlib
import inspect
import re
from typing import Callable


class AuditIntegrityError(RuntimeError):
    """The recorded audit is incomplete or corrupt; it must not be scored."""


class AuditSinkFullError(AuditIntegrityError):
    """A bounded sink refused an event instead of dropping/evicting evidence."""


@dataclass(frozen=True)
class PayloadProjection:
    """Caller-selected bytes, separately hashed; never substituted for raw hash.

    ``name`` identifies the projection schema, not a claim of completeness or
    authenticity. The observer copies ``data`` even if a caller supplies a
    bytearray/memoryview. A projector may return None for hash-only retention.
    """

    name: str
    data: bytes


@dataclass(frozen=True)
class PayloadEvidence:
    raw_size: int
    raw_sha256: str
    projection_name: str | None = None
    projection_bytes: bytes | None = None
    projection_sha256: str | None = None


@dataclass(frozen=True)
class FailureEvidence:
    exception_type: str
    cancelled: bool


@dataclass(frozen=True)
class WireEvent:
    client_id: str
    sequence: int
    event_id: str
    operation_id: str
    kind: str
    payload: PayloadEvidence | None = None
    failure: FailureEvidence | None = None


@dataclass(frozen=True)
class IntegrityFault:
    stage: str
    operation_id: str
    exception_type: str


def _type_name(error: BaseException) -> str:
    # Do not call arbitrary exception.__str__ or retain a traceback/raw payload.
    # Exception classes may set __module__ to None; a custom metaclass may even
    # raise on attribute access. Describing an error must never replace it.
    try:
        cls = type(error)
        module, name = cls.__module__, cls.__qualname__
        module = module if type(module) is str else "<non-string-module>"
        name = name if type(name) is str else "<non-string-name>"
        return (module + "." + name)[:256]
    except BaseException:
        return "<unavailable-exception-type>"


def _byte_copy(value: object) -> bytes:
    # Unlike bytes(value), this cannot interpret an integer as a zero-fill size.
    return value if type(value) is bytes else memoryview(value).tobytes()


def _positive_integer(value: int, name: str, *, zero_ok: bool = False) -> None:
    if type(value) is not int or value < (0 if zero_ok else 1):
        raise ValueError(f"{name} must be {'nonnegative' if zero_ok else 'positive'} integer")


class BoundedMemorySink:
    """Synchronous append-only evidence, with optional explicit capacity limits.

    Byte accounting counts repeated projection references conservatively. Event
    count can bound metadata when explicitly configured. Defaults are unlimited.
    Explicit-limit exhaustion raises; no rolling eviction,
    retries, disk I/O, locks or implicit draining. The observer retains the fault.
    One sink can serve multiple explicitly distinct client IDs in one event loop.
    Consumes trusted ObservedWebSocket output; this storage guard is not an
    independent validator of arbitrary event semantics, hashes or operation IDs.
    """

    def __init__(self, *, max_events: int | None = None, max_projection_bytes: int | None = None):
        if max_events is not None:
            _positive_integer(max_events, "max_events")
        if max_projection_bytes is not None:
            _positive_integer(max_projection_bytes, "max_projection_bytes", zero_ok=True)
        self.max_events = max_events
        self.max_projection_bytes = max_projection_bytes
        self._events: list[WireEvent] = []
        self._last_sequence: dict[str, int] = {}
        self._projection_bytes = 0

    def __call__(self, event: WireEvent) -> None:
        if not isinstance(event, WireEvent):
            raise AuditIntegrityError("sink requires WireEvent")
        if event.sequence != self._last_sequence.get(event.client_id, 0) + 1:
            raise AuditIntegrityError("duplicate/out-of-order client event sequence")
        if event.event_id != f"{event.client_id}/event/{event.sequence}":
            raise AuditIntegrityError("event identity mismatch")
        if event.payload is not None:
            if not isinstance(event.payload, PayloadEvidence):
                raise AuditIntegrityError("sink requires PayloadEvidence")
            if event.payload.projection_bytes is not None and type(event.payload.projection_bytes) is not bytes:
                raise AuditIntegrityError("sink requires immutable projection bytes")
        size = len(event.payload.projection_bytes or b"") if event.payload else 0
        if ((self.max_events is not None and len(self._events) >= self.max_events) or
                (self.max_projection_bytes is not None and self._projection_bytes + size > self.max_projection_bytes)):
            raise AuditSinkFullError("wire audit sink capacity exhausted")
        self._events.append(event)
        self._last_sequence[event.client_id] = event.sequence
        self._projection_bytes += size

    @property
    def events(self) -> tuple[WireEvent, ...]:
        return tuple(self._events)

    @property
    def projection_bytes(self) -> int:
        return self._projection_bytes


class ObservedWebSocket:
    """Transparent socket calls with explicit, independently checkable audit health.

    ``client_id`` must be unique within the match/run; no random/global allocator
    is used. Send and receive operation IDs are independent and are deliberately
    not paired: the protobuf integration must prove request/response relations.
    ``projector(direction, immutable_raw_bytes)`` is synchronous and returns a
    PayloadProjection or None. Stored projections have their own size limit.

    All instrumentation exceptions (including callback cancellation) become an
    explicit sticky integrity fault. The underlying operation is still called
    once, with the original arguments and original exception propagation. Call
    ``integrity_snapshot`` and ``assert_integrity`` in finally, even on failures.
    Audit fault metadata is bounded to the first fault plus total count. Never
    infer command success from a socket event or from Client.actions returning [].

    Normal attribute access, assignment and deletion delegate to the underlying
    socket. This is not an adapter for Python special protocols (async iteration,
    context managers); the pinned SC2 byte interface must be integrated explicitly.
    """

    __slots__ = ("_audit_ws", "_audit_client_id", "_audit_enabled", "_audit_record",
                 "_audit_projector", "_audit_projection_limit", "_audit_sequence",
                 "_audit_send_sequence", "_audit_receive_sequence", "_audit_fault_count",
                 "_audit_first_fault")

    def __init__(self, websocket: object, *, client_id: str, enabled: bool = False,
                 record: Callable[[WireEvent], None] | None = None,
                 projector: Callable[[str, bytes], PayloadProjection | None] | None = None,
                 max_projection_bytes: int | None = None):
        if not isinstance(client_id, str) or not re.fullmatch(r"[A-Za-z0-9_.:-]{1,128}", client_id):
            raise ValueError("client_id must be 1..128 ASCII letters, digits or _.:-")
        if type(enabled) is not bool:
            raise TypeError("enabled must be bool")
        if max_projection_bytes is not None:
            _positive_integer(max_projection_bytes, "max_projection_bytes", zero_ok=True)
        if record is not None and not callable(record):
            raise TypeError("record must be callable")
        if projector is not None and not callable(projector):
            raise TypeError("projector must be callable")
        for callback in (record, projector):
            if inspect.iscoroutinefunction(callback) or inspect.iscoroutinefunction(getattr(callback, "__call__", None)):
                raise TypeError("audit callbacks must be synchronous")
        self._audit_ws = websocket
        self._audit_client_id = client_id
        self._audit_enabled = enabled
        self._audit_record = record if record is not None else BoundedMemorySink()
        self._audit_projector = projector
        self._audit_projection_limit = max_projection_bytes
        self._audit_sequence = 0
        self._audit_send_sequence = 0
        self._audit_receive_sequence = 0
        self._audit_fault_count = 0
        self._audit_first_fault: IntegrityFault | None = None

    def __getattr__(self, name: str):
        return getattr(self._audit_ws, name)

    def __setattr__(self, name: str, value: object) -> None:
        if name in self.__slots__:
            object.__setattr__(self, name, value)
        else:
            setattr(self._audit_ws, name, value)

    def __delattr__(self, name: str) -> None:
        if name in self.__slots__:
            raise AttributeError("cannot delete observer audit state")
        delattr(self._audit_ws, name)

    @property
    def audit_sink(self) -> Callable[[WireEvent], None]:
        return self._audit_record

    def _fault(self, stage: str, operation_id: str, error: BaseException) -> None:
        self._audit_fault_count += 1
        if self._audit_first_fault is None:
            self._audit_first_fault = IntegrityFault(stage, operation_id, _type_name(error))

    def integrity_snapshot(self) -> dict:
        fault = self._audit_first_fault
        return {
            "client_id": self._audit_client_id,
            "enabled": self._audit_enabled,
            "valid": self._audit_fault_count == 0,
            "fault_count": self._audit_fault_count,
            "event_attempts": self._audit_sequence,
            "send_calls": self._audit_send_sequence,
            "receive_calls": self._audit_receive_sequence,
            "first_fault": None if fault is None else {
                "stage": fault.stage, "operation_id": fault.operation_id,
                "exception_type": fault.exception_type,
            },
        }

    def assert_integrity(self) -> None:
        if self._audit_fault_count:
            fault = self._audit_first_fault
            if fault is None:
                raise AuditIntegrityError(f"{self._audit_client_id}: audit fault metadata missing")
            raise AuditIntegrityError(
                f"{self._audit_client_id}: {self._audit_fault_count} audit fault(s); first "
                f"{fault.stage} at {fault.operation_id}: {fault.exception_type}")

    def _payload(self, direction: str, raw: object, operation_id: str) -> PayloadEvidence | None:
        try:
            copied = _byte_copy(raw)
            evidence = PayloadEvidence(len(copied), hashlib.sha256(copied).hexdigest())
        except BaseException as error:
            self._fault(direction + "_snapshot", operation_id, error)
            return None
        if self._audit_projector is None:
            return evidence
        try:
            projection = self._audit_projector(direction, copied)
            if inspect.iscoroutine(projection):
                projection.close()
                raise TypeError("projector returned a coroutine")
            if projection is None:
                return evidence
            if not isinstance(projection, PayloadProjection):
                raise TypeError("projector must return PayloadProjection or None")
            if not isinstance(projection.name, str) or not re.fullmatch(r"[A-Za-z0-9_.:-]{1,128}", projection.name):
                raise ValueError("projection schema name must be bounded ASCII identifier")
            # Check nbytes before copying so a faulty projector cannot force a
            # second unbounded copy. The callback itself must respect its budget.
            view = memoryview(projection.data)
            if self._audit_projection_limit is not None and view.nbytes > self._audit_projection_limit:
                raise AuditIntegrityError("projection exceeds per-payload byte limit")
            selected = view.tobytes()
            return PayloadEvidence(evidence.raw_size, evidence.raw_sha256, projection.name,
                                   selected, hashlib.sha256(selected).hexdigest())
        except BaseException as error:
            self._fault(direction + "_projection", operation_id, error)
            return evidence

    def _emit(self, kind: str, operation_id: str, payload: PayloadEvidence | None,
              error: BaseException | None = None) -> None:
        self._audit_sequence += 1
        event = WireEvent(
            self._audit_client_id, self._audit_sequence,
            f"{self._audit_client_id}/event/{self._audit_sequence}", operation_id,
            kind, payload,
            None if error is None else FailureEvidence(_type_name(error), isinstance(error, asyncio.CancelledError)),
        )
        try:
            returned = self._audit_record(event)
            if inspect.iscoroutine(returned):
                returned.close()
            if returned is not None:
                raise TypeError("record callback must return None synchronously")
        except BaseException as fault:
            self._fault(kind + "_record", operation_id, fault)

    async def send_bytes(self, *args, **kwargs):
        if not self._audit_enabled:
            return await self._audit_ws.send_bytes(*args, **kwargs)
        self._audit_send_sequence += 1
        operation_id = f"{self._audit_client_id}/send/{self._audit_send_sequence}"
        # Extract evidence only; invalid/duplicate arguments still reach the
        # underlying method unchanged and produce its original exception.
        raw = args[0] if args else kwargs.get("data")
        evidence = self._payload("send", raw, operation_id)
        self._emit("send_attempt", operation_id, evidence)
        try:
            result = await self._audit_ws.send_bytes(*args, **kwargs)
        except BaseException as error:
            self._emit("send_failure", operation_id, evidence, error)
            raise
        self._emit("send_completed", operation_id, evidence)
        return result

    async def receive_bytes(self, *args, **kwargs):
        if not self._audit_enabled:
            return await self._audit_ws.receive_bytes(*args, **kwargs)
        self._audit_receive_sequence += 1
        operation_id = f"{self._audit_client_id}/receive/{self._audit_receive_sequence}"
        try:
            result = await self._audit_ws.receive_bytes(*args, **kwargs)
        except BaseException as error:
            self._emit("receive_failure", operation_id, None, error)
            raise
        evidence = self._payload("receive", result, operation_id)
        self._emit("receive", operation_id, evidence)
        return result
