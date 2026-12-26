"""Frozen, bounded behavior trees with reactive asynchronous execution.

This module has no SC2 dependency. Actions are awaited inline; SUCCESS means
the adapter accepted an atomic command, not that in-game production completed.
"""
from __future__ import annotations

import hashlib
import json
import re
from collections.abc import Awaitable, Callable, Mapping
from dataclasses import dataclass
from enum import Enum
from pathlib import Path
from types import MappingProxyType
from typing import Any


class Status(str, Enum):
    SUCCESS = "SUCCESS"
    FAILURE = "FAILURE"
    RUNNING = "RUNNING"


CONDITIONS = frozenset({
    "needs_pool", "can_supply", "wants_queen", "can_expand", "can_worker", "can_army",
    "worker_reserve_met", "opening_army_window",
})
PRESSURE_CONDITIONS = frozenset({
    "pressure_fresh", "local_ground_pressure", "pressure_budget_available", "below_defence_cap",
})
PRESSURE_PARAMETER_BOUNDS = MappingProxyType({
    "radius": (1, 128), "minimum_count": (1, 400),
    "army_cap": (1, 400), "queue_budget": (1, 64),
})
ACTIONS = frozenset({
    "build_pool", "train_overlord", "train_queen", "expand", "train_drone",
    "train_zerglings", "idle",
})
PARAMETER_BOUNDS: Mapping[str, tuple[int, int]] = MappingProxyType({
    "worker_cap": (1, 200),
    "pool_at_workers": (1, 200),
    "attack_at_lings": (1, 400),
    "queen_cap": (0, 20),
    "queen_after_lings": (0, 400),
    "hatchery_cap": (1, 50),
    "expansion_at_workers": (1, 200),
    "expansion_mineral_bank": (1, 100000),
})
MAX_DEPTH = 16  # Root is depth 1.
MAX_NODES = 128
MAX_FILE_BYTES = 65536
_IDENTIFIER = re.compile(r"[A-Za-z][A-Za-z0-9_.-]{0,63}\Z")


class TreeValidationError(ValueError):
    """The serialized tree is outside the explicitly supported schema."""


@dataclass(frozen=True, slots=True)
class FrozenNode:
    node_id: str
    type: str
    name: str | None = None
    children: tuple[FrozenNode, ...] = ()

    def to_dict(self) -> dict[str, Any]:
        result: dict[str, Any] = {"id": self.node_id, "type": self.type}
        if self.type in {"sequence", "selector"}:
            result["children"] = [child.to_dict() for child in self.children]
        else:
            result["name"] = self.name
        return result


@dataclass(frozen=True, slots=True)
class FrozenTree:
    name: str
    revision: int
    parameters: Mapping[str, int]
    root: FrozenNode
    sha256: str
    file_sha256: str
    schema_version: int = 1
    pressure_parameters: Mapping[str, int] | None = None

    def to_dict(self) -> dict[str, Any]:
        """Return a detached JSON snapshot; edits cannot affect the loaded tree."""
        result = {
            "schema_version": self.schema_version,
            "name": self.name,
            "revision": self.revision,
            "parameters": dict(self.parameters),
            "root": self.root.to_dict(),
        }
        if self.schema_version == 2:
            result["pressure_parameters"] = dict(self.pressure_parameters)
        return result


def _exact_keys(value: Any, expected: set[str], context: str) -> dict[str, Any]:
    if not isinstance(value, dict):
        raise TreeValidationError(f"{context} must be a JSON object")
    if set(value) != expected:
        missing = sorted(expected - set(value))
        unknown = sorted(set(value) - expected)
        raise TreeValidationError(f"{context}: missing fields {missing}, unknown fields {unknown}")
    return value


def _identifier(value: Any, context: str) -> str:
    if not isinstance(value, str) or not _IDENTIFIER.fullmatch(value):
        raise TreeValidationError(f"{context} must be an ASCII identifier of 1 to 64 characters")
    return value


def _integer(value: Any, low: int, high: int, context: str) -> int:
    if type(value) is not int or not low <= value <= high:
        raise TreeValidationError(f"{context} must be an integer in [{low}, {high}]")
    return value


def _reject_duplicates(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    result: dict[str, Any] = {}
    for key, value in pairs:
        if key in result:
            raise TreeValidationError(f"Duplicate JSON object key: {key}")
        result[key] = value
    return result


def _reject_constant(value: str) -> None:
    raise TreeValidationError(f"Non-finite JSON number is forbidden: {value}")


def load_tree(path: str | Path) -> FrozenTree:
    """Read, strictly validate, and freeze one tree without retaining its path.

    Only this explicit load reads the file. Subsequent ticks never reload it.
    The canonical hash ignores JSON whitespace and key order; file_sha256
    additionally identifies the exact input bytes for provenance receipts.
    """
    with Path(path).open("rb") as stream:
        data = stream.read(MAX_FILE_BYTES + 1)
    if len(data) > MAX_FILE_BYTES:
        raise TreeValidationError(f"Tree file exceeds {MAX_FILE_BYTES} bytes")
    try:
        spec = json.loads(data.decode("utf-8"), object_pairs_hook=_reject_duplicates,
                          parse_constant=_reject_constant)
    except (UnicodeDecodeError, json.JSONDecodeError, RecursionError) as exc:
        raise TreeValidationError(f"Invalid tree JSON: {exc}") from exc
    if not isinstance(spec, dict):
        raise TreeValidationError("tree must be a JSON object")
    version = _integer(spec.get("schema_version"), 1, 2, "schema_version")
    keys = {"schema_version", "name", "revision", "parameters", "root"}
    if version == 2:
        keys.add("pressure_parameters")
    spec = _exact_keys(spec, keys, "tree")
    pressure_parameters = None
    if version == 2:
        pressure_values = _exact_keys(spec["pressure_parameters"], set(PRESSURE_PARAMETER_BOUNDS),
                                     "pressure_parameters")
        pressure_parameters = MappingProxyType({
            key: _integer(pressure_values[key], bounds[0], bounds[1], f"pressure parameter {key}")
            for key, bounds in PRESSURE_PARAMETER_BOUNDS.items()
        })
    name = _identifier(spec["name"], "tree name")
    revision = _integer(spec["revision"], 1, 2147483647, "revision")
    values = _exact_keys(spec["parameters"], set(PARAMETER_BOUNDS), "parameters")
    parameters = MappingProxyType({
        key: _integer(values[key], bounds[0], bounds[1], f"parameter {key}")
        for key, bounds in PARAMETER_BOUNDS.items()
    })
    node_ids: set[str] = set()

    def freeze_node(value: Any, depth: int) -> FrozenNode:
        if depth > MAX_DEPTH:
            raise TreeValidationError(f"Tree exceeds maximum depth {MAX_DEPTH}")
        if not isinstance(value, dict):
            raise TreeValidationError("Every node must be a JSON object")
        kind = value.get("type")
        if not isinstance(kind, str) or kind not in {"sequence", "selector", "condition", "action"}:
            raise TreeValidationError(f"Unsupported node type: {kind!r}")
        composite = kind in {"sequence", "selector"}
        _exact_keys(value, {"id", "type", "children" if composite else "name"}, "node")
        node_id = _identifier(value["id"], "node id")
        if node_id in node_ids:
            raise TreeValidationError(f"Duplicate node id: {node_id}")
        node_ids.add(node_id)
        if len(node_ids) > MAX_NODES:
            raise TreeValidationError(f"Tree exceeds maximum node count {MAX_NODES}")
        if composite:
            children = value["children"]
            if not isinstance(children, list) or not children:
                raise TreeValidationError(f"Node {node_id}: children must be a nonempty array")
            return FrozenNode(node_id, kind, children=tuple(
                freeze_node(child, depth + 1) for child in children
            ))
        leaf_name = value["name"]
        whitelist = (CONDITIONS | (PRESSURE_CONDITIONS if version == 2 else frozenset())) if kind == "condition" else ACTIONS
        if not isinstance(leaf_name, str) or leaf_name not in whitelist:
            raise TreeValidationError(f"Node {node_id}: unsupported {kind} leaf {leaf_name!r}")
        return FrozenNode(node_id, kind, name=leaf_name)

    root = freeze_node(spec["root"], 1)
    canonical = json.dumps(spec, sort_keys=True, separators=(",", ":"),
                           ensure_ascii=False, allow_nan=False).encode("utf-8")
    return FrozenTree(name, revision, parameters, root,
                      hashlib.sha256(canonical).hexdigest(), hashlib.sha256(data).hexdigest(),
                      schema_version=version, pressure_parameters=pressure_parameters)


async def tick_tree(
    tree: FrozenTree,
    condition_fn: Callable[[str], bool],
    action_fn: Callable[[str], Awaitable[Status]],
    trace_fn: Callable[[dict[str, Any]], None] | None = None,
) -> Status:
    """Tick reactively from the root, without retaining a running child index.

    A sequence stops on FAILURE or RUNNING; a selector stops on SUCCESS or
    RUNNING. Trace records are post-order, exactly once per evaluated node.
    Adapter exceptions propagate; they must invalidate the game receipt rather
    than being converted into an ordinary behavior-tree failure.
    """
    async def visit(node: FrozenNode) -> Status:
        if node.type == "condition":
            value = condition_fn(node.name)
            if type(value) is not bool:
                raise TypeError(f"Condition {node.name} must return bool, got {type(value).__name__}")
            status = Status.SUCCESS if value else Status.FAILURE
        elif node.type == "action":
            status = await action_fn(node.name)
            if not isinstance(status, Status):
                raise TypeError(f"Action {node.name} must return Status, got {status!r}")
        elif node.type == "sequence":
            status = Status.SUCCESS
            for child in node.children:
                status = await visit(child)
                if status is not Status.SUCCESS:
                    break
        elif node.type == "selector":
            status = Status.FAILURE
            for child in node.children:
                status = await visit(child)
                if status is not Status.FAILURE:
                    break
        else:
            raise TreeValidationError(f"Unsupported frozen node type: {node.type!r}")
        if trace_fn is not None:
            trace_fn({"node_id": node.node_id, "type": node.type,
                      "status": status.value, "leaf_name": node.name})
        return status

    return await visit(tree.root)
