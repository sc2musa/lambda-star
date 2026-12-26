"""Ask the pinned SC2 binary to parse replay bytes and cross-check participants/results."""
from __future__ import annotations

from pathlib import Path

from s2clientprotocol import sc2api_pb2 as sc_pb
from sc2.data import Race, Result
from sc2.sc2process import SC2Process

from .bot import ping_dict
from .common import game_target, sha256, validate_ping


async def verify_replay(path: Path, expected: dict[str, str], expected_bot_names: dict[str, str],
                        expected_races: dict[str, str] | None = None) -> dict:
    """``expected_races`` (player id -> race) only for a non-Zerg computer; by default both players are Zerg."""
    receipt = {"path": str(path), "sha256": sha256(path), "bytes": path.stat().st_size,
               "method": "SC2 RequestReplayInfo(replay_data), download_data=False", "verified": False}
    target = game_target()
    # Passing bytes avoids the Linux filesystem limitation of Controller.request_replay_info.
    async with SC2Process(fullscreen=False, base_build=f"Base{target['base_build']}",
                          data_hash=target["data_version"]) as server:
        ping = ping_dict(await server.ping())
        receipt["verifier_ping"] = ping
        validate_ping(ping)
        response = await server._execute(replay_info=sc_pb.RequestReplayInfo(
            replay_data=path.read_bytes(), download_data=False))
        info = response.replay_info
        if info.HasField("error"):
            raise RuntimeError(f"Replay parse failed: {info.error}: {info.error_details}")
        players = []
        for extra in info.player_info:
            player = extra.player_info
            players.append({"player_id": player.player_id, "name": player.player_name,
                            "race": Race(player.race_actual).name,
                            "type": int(player.type), "difficulty": int(player.difficulty),
                            "ai_build": int(player.ai_build),
                            "type_present": player.HasField("type"),
                            "difficulty_present": player.HasField("difficulty"),
                            "ai_build_present": player.HasField("ai_build"),
                            "result": Result(extra.player_result.result).name
                            if extra.HasField("player_result") else None})
        receipt.update(map_name=info.map_name, local_map_path=info.local_map_path,
                       game_duration_loops=info.game_duration_loops,
                       game_duration_seconds=info.game_duration_seconds,
                       base_build=info.base_build, data_version=info.data_version,
                       game_version=info.game_version, players=players)
        if info.base_build != target["base_build"] or info.data_version.upper() != target["data_version"]:
            raise RuntimeError(f"Replay version mismatch: {receipt}")
        if len(players) != 2 or {row["player_id"] for row in players} != {1, 2}:
            raise RuntimeError(f"Replay must have exactly player IDs 1 and 2: {players}")
        if expected_races is None:
            if any(row["race"] != "Zerg" for row in players):
                raise RuntimeError(f"Replay is not ZvZ: {players}")
        elif any(row["race"] != expected_races[str(row["player_id"])] for row in players):
            raise RuntimeError(f"Replay races differ from {expected_races}: {players}")
        for player in players:
            key = str(player["player_id"])
            if key in expected_bot_names and player["name"] != expected_bot_names[key]:
                raise RuntimeError(f"Replay bot name mismatch: {players}")
            if key in expected and player["result"] != expected[key]:
                raise RuntimeError(f"Replay outcome disagrees with live engine observation: {players} vs {expected}")
        receipt["verified"] = True
        receipt["outcome_compared"] = bool(expected)
    return receipt
