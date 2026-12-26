"""Pure, current-frame projection of observed local ground attackers.

No SC2 imports, memory, policy decisions, or side effects. The caller must bind
the COMPLETE projection to its own actual observation; schema validation alone
does not authenticate a self-consistent but fabricated observation.
"""
from __future__ import annotations

from dataclasses import dataclass
import hashlib
import json
import math
from types import MappingProxyType
from typing import Mapping

from .common import game_target


FRAME_SCHEMA = "sc2-current-enemy-projection"
CONFIG_SCHEMA = "sc2-local-ground-pressure-config"
CONTEXT_SCHEMA = "sc2-observed-local-ground-attackers"
SCHEMA_VERSION = 1
DISPLAY_TYPES = frozenset(("Visible", "Snapshot", "Hidden", "Placeholder"))
DEFAULT_CONFIG = MappingProxyType({"schema": CONFIG_SCHEMA, "version": 1,
                                   "radius": 15.0, "minimum_count": 2})
BASE_KEYS = frozenset(("tag", "x", "y"))
BOOL_FIELDS = ("is_snapshot", "is_memory", "is_blip", "is_flying",
               "is_structure", "is_worker", "can_attack_ground", "is_on_screen")
UNIT_KEYS = frozenset(("tag", "type_id", "alliance", "display_type", "x", "y",
                       "grid_x", "grid_y", "visibility_grid", "unit_game_loop",
                       "age_in_frames", *BOOL_FIELDS))
FRAME_KEYS = frozenset(("schema", "version", "base_build", "slot", "player_id", "game_loop",
                        "map_width", "map_height", "bases", "enemy_units"))


class PressureValidationError(ValueError):
    """Malformed or internally inconsistent projection/configuration."""


def pinned_base_build() -> int:
    """The base build of the engine this process is bound to (common.use_game_version)."""
    return game_target()["base_build"]


def _require(value, message):
    if not value:
        raise PressureValidationError(message)


def _keys(value, keys, context):
    _require(isinstance(value, Mapping), f"{context} must be a mapping")
    _require(set(value) == set(keys), f"{context} has missing or unknown fields")


def _integer(value, low, high, context):
    _require(type(value) is int and low <= value <= high,
             f"{context} must be an integer in [{low}, {high}]")
    return value


def _number(value, context):
    _require(type(value) in (int, float), f"{context} must be numeric, not bool")
    try:
        number = float(value)
    except (ValueError, OverflowError):
        raise PressureValidationError(f"{context} is not a finite coordinate") from None
    _require(math.isfinite(number), f"{context} must be finite")
    return number


def _position(row, width, height, context):
    x, y = _number(row["x"], f"{context}.x"), _number(row["y"], f"{context}.y")
    _require(0 <= x < width and 0 <= y < height, f"{context} is outside map bounds")
    return x, y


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


def _digest(value):
    return hashlib.sha256(json.dumps(_thaw(value), sort_keys=True, separators=(",", ":"),
                                    allow_nan=False).encode("utf-8")).hexdigest()


def _config(config):
    _keys(config, DEFAULT_CONFIG, "config")
    _require(config["schema"] == CONFIG_SCHEMA, "Unknown config schema")
    _integer(config["version"], SCHEMA_VERSION, SCHEMA_VERSION, "config.version")
    radius = _number(config["radius"], "config.radius")
    _require(radius > 0, "radius must be positive")
    minimum = _integer(config["minimum_count"], 1, 2**31 - 1, "config.minimum_count")
    return {"schema": CONFIG_SCHEMA, "version": 1, "radius": radius, "minimum_count": minimum}


@dataclass(frozen=True)
class PressureContext:
    """Deep immutable receipt; to_dict returns a detached JSON-compatible copy."""

    projection: Mapping
    config: Mapping
    projection_sha256: str
    config_sha256: str
    unknown: bool
    pressure_fresh: bool
    local_observed_ground_attacker_count: int | None
    local_observed_ground_pressure: bool
    counted_enemy_tags: tuple[int, ...]

    def to_dict(self):
        return {"schema": CONTEXT_SCHEMA, "version": 1,
                "projection": _thaw(self.projection), "config": _thaw(self.config),
                "projection_sha256": self.projection_sha256, "config_sha256": self.config_sha256,
                "unknown": self.unknown, "pressure_fresh": self.pressure_fresh,
                "local_observed_ground_attacker_count": self.local_observed_ground_attacker_count,
                "local_observed_ground_pressure": self.local_observed_ground_pressure,
                "counted_enemy_tags": list(self.counted_enemy_tags)}


def project_pressure(observation: Mapping, *, current_game_loop: int,
                     config: Mapping | None = None) -> PressureContext:
    """Validate and project one complete current frame (no history is read).

    Fields are exact: no permissive truthiness, implicit integer coercion, or
    unknown fields. All input enemy rows, including excluded/duplicate rows,
    remain in the immutable projection. Identical tags count once; conflicting
    descriptions of the same tag are rejected. Radius equality is included.
    Own-base membership and static type classifications must be bound upstream
    to the actual observation/game-data source, not inferred by this module.
    """
    current = _integer(current_game_loop, 0, 2**32 - 1, "current_game_loop")
    _keys(observation, FRAME_KEYS, "observation")
    _require(observation["schema"] == FRAME_SCHEMA, "Unknown observation schema")
    _integer(observation["version"], 1, 1, "observation.version")
    build = pinned_base_build()
    _integer(observation["base_build"], build, build, "base_build")
    loop = _integer(observation["game_loop"], 0, 2**32 - 1, "game_loop")
    _require(loop == current, "Projection must belong to the current game loop")
    slot = _integer(observation["slot"], 1, 2, "slot")
    player = _integer(observation["player_id"], 1, 2, "player_id")
    width = _integer(observation["map_width"], 1, 65535, "map_width")
    height = _integer(observation["map_height"], 1, 65535, "map_height")
    parsed_config = _config(DEFAULT_CONFIG if config is None else config)
    bases, enemies = [], []
    base_by_tag, enemy_by_tag = {}, {}
    for collection in ("bases", "enemy_units"):
        _require(type(observation[collection]) in (list, tuple), f"{collection} must be a sequence")
    for index, raw in enumerate(observation["bases"]):
        label = f"bases[{index}]"
        _keys(raw, BASE_KEYS, label)
        tag = _integer(raw["tag"], 1, 2**64 - 1, f"{label}.tag")
        x, y = _position(raw, width, height, label)
        row = {"tag": tag, "x": x, "y": y}
        _require(tag not in base_by_tag or row == base_by_tag[tag], "Conflicting duplicate base tag")
        base_by_tag[tag] = row
        bases.append(row)
    for index, raw in enumerate(observation["enemy_units"]):
        label = f"enemy_units[{index}]"
        _keys(raw, UNIT_KEYS, label)
        row = dict(raw)
        tag = _integer(raw["tag"], 1, 2**64 - 1, f"{label}.tag")
        _integer(raw["type_id"], 1, 2**32 - 1, f"{label}.type_id")
        _integer(raw["alliance"], 4, 4, f"{label}.alliance")
        _require(type(raw["display_type"]) is str and raw["display_type"] in DISPLAY_TYPES,
                 f"{label}.display_type is not a raw DisplayType name")
        row["x"], row["y"] = _position(raw, width, height, label)
        _integer(raw["grid_x"], 0, width - 1, f"{label}.grid_x")
        _integer(raw["grid_y"], 0, height - 1, f"{label}.grid_y")
        # Fixed Burny 7.3.0 Point2.rounded uses floor, including fractional xy.
        _require(raw["grid_x"] == math.floor(row["x"]) and raw["grid_y"] == math.floor(row["y"]),
                 f"{label}: grid coordinates disagree with Point2.rounded (floor)")
        _integer(raw["visibility_grid"], 0, 2, f"{label}.visibility_grid")
        unit_loop = _integer(raw["unit_game_loop"], 0, loop, f"{label}.unit_game_loop")
        age = _integer(raw["age_in_frames"], 0, loop, f"{label}.age_in_frames")
        _require(age == loop - unit_loop, f"{label}: age disagrees with unit/current loop")
        for field in BOOL_FIELDS:
            _require(type(raw[field]) is bool, f"{label}.{field} must be bool")
        _require(tag not in base_by_tag, "Enemy tag cannot also identify an own base")
        _require(tag not in enemy_by_tag or row == enemy_by_tag[tag], "Conflicting duplicate enemy tag")
        enemy_by_tag[tag] = row
        enemies.append(row)
    counted = []
    for tag, row in enemy_by_tag.items():
        current_visible = (row["display_type"] == "Visible" and row["visibility_grid"] == 2
                           and row["age_in_frames"] == 0)
        excluded = any(row[field] for field in ("is_snapshot", "is_memory", "is_blip",
                                                "is_flying", "is_structure", "is_worker"))
        if current_visible and not excluded and row["can_attack_ground"]:
            if any(math.hypot(row["x"] - base["x"], row["y"] - base["y"])
                   <= parsed_config["radius"] for base in base_by_tag.values()):
                counted.append(tag)
    projection = _freeze({"schema": FRAME_SCHEMA, "version": 1, "base_build": build, "slot": slot,
                          "player_id": player, "game_loop": loop, "map_width": width,
                          "map_height": height, "bases": bases, "enemy_units": enemies})
    frozen_config = _freeze(parsed_config)
    unknown = not bases
    count = None if unknown else len(counted)
    return PressureContext(projection, frozen_config, _digest(projection), _digest(frozen_config),
                           unknown, not unknown, count,
                           not unknown and count >= parsed_config["minimum_count"],
                           tuple(sorted(counted)))
