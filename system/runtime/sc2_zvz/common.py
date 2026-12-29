"""Dependency-free receipt and outcome rules, shared by runner and supervisor."""
from __future__ import annotations

import asyncio
import gzip
import hashlib
import json
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

# Frozen 4.10 identity; historical receipts, audits and tests import these names.
EXPECTED_VERSION = "4.10"
EXPECTED_BASE_BUILD = 75689
EXPECTED_DATA_VERSION = "B89B5D6FA7CBF6452E721311BFBC6CB2"
EXPECTED_BURNY = "7.3.0"

# One pinned engine per label. 4.10 is Blizzard's headless Linux package; 5.0.16
# is the self-updating Windows retail client, its data version read from
# replay.gamemetadata.json of API games recorded by that build.
# BurnySc2 7.3.0's version table stops at 5.0.14, so newer builds are launched
# by Versions/Base<build> directly instead of through that table.
GAME_TARGETS = {
    "4.10": {"base_build": EXPECTED_BASE_BUILD, "data_version": EXPECTED_DATA_VERSION,
             "game_version_prefix": "4.10.", "starting_workers": 12, "zerg_supply_cap": 14},
    "5.0.16": {"base_build": 97563, "data_version": "F364D7C8BB1A0444ABC9BEE547B3FBB3",
               "game_version_prefix": "5.0.16.", "starting_workers": 8, "zerg_supply_cap": 12},
    "5.0.17": {"base_build": 98745, "data_version": "7360F2797C4A59583C27507DFCCC48C6",
               "game_version_prefix": "5.0.17.", "starting_workers": 12, "zerg_supply_cap": 14},
}
DEFAULT_GAME_VERSION = "5.0.16" if sys.platform == "win32" else "4.10"
_active_game_version = EXPECTED_VERSION


def use_game_version(label: str) -> dict:
    """Bind this process to one pinned engine; the worker calls it once before any SC2 import."""
    global _active_game_version
    if label not in GAME_TARGETS:
        raise ValueError(f"Unknown pinned game version {label!r}; known: {sorted(GAME_TARGETS)}")
    _active_game_version = label
    return game_target()


def game_target(label: str | None = None) -> dict:
    label = _active_game_version if label is None else label
    return {"label": label, **GAME_TARGETS[label]}


def expected_zerg_start(game_version: str | None = None) -> dict:
    """Standard melee opening for the selected build, also used by the auditor.

    5.0.16 reduced starting workers to 8 and Hatchery supply to 4:
    https://news.blizzard.com/en-us/article/24259080/starcraft-ii-5-0-16-patch-notes
    5.0.17 went back to 12 workers and supply 6:
    https://news.blizzard.com/en-us/article/24309308/starcraft-ii-5-0-17-patch-notes
    """
    target = game_target(game_version)
    return {"game_loop": 0, "drones": target["starting_workers"], "hatcheries": 1,
            "overlords": 1, "minerals": 50, "vespene": 0,
            "supply_used": target["starting_workers"], "supply_cap": target["zerg_supply_cap"]}


def now() -> str:
    return datetime.now(timezone.utc).isoformat()


def write_json(path: Path, payload: Any) -> None:
    temp = path.with_suffix(path.suffix + ".tmp")
    temp.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    temp.replace(path)


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as source:
        for block in iter(lambda: source.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def open_events(path: Path, mode: str = "rt"):
    """Event files ending in .gz are gzip JSON lines; others are plain text."""
    path = Path(path)
    if path.name.endswith(".gz"):
        return gzip.open(path, mode, encoding="utf-8")
    return path.open(mode[0], encoding="utf-8")


def policy_trace_path(directory: Path, slot) -> Path:
    """A policy tick trace: gzip JSON lines, or plain .jsonl from older games."""
    compressed = Path(directory) / f"policy-player-{slot}.jsonl.gz"
    return compressed if compressed.exists() else Path(directory) / f"policy-player-{slot}.jsonl"


class Events:
    def __init__(self, path: Path):
        self.path = path

    def emit(self, event: str, **values: Any) -> None:
        line = json.dumps({"utc": now(), "event": event, **values}, ensure_ascii=False, separators=(",", ":")) + "\n"
        if self.path.name.endswith(".gz"):
            # One complete gzip member per event: a crash cannot corrupt earlier records.
            with gzip.open(self.path, "at", encoding="utf-8", compresslevel=1) as stream:
                stream.write(line)
        else:
            with self.path.open("a", encoding="utf-8") as stream:
                stream.write(line)


def validate_ping(ping: dict, game_version: str | None = None) -> None:
    """Without an explicit label, check against this process's bound engine (4.10 unless rebound)."""
    target = game_target(game_version)
    if ping.get("base_build") != target["base_build"]:
        raise RuntimeError(f"Unexpected live base_build: {ping}")
    if ping.get("data_version", "").upper() != target["data_version"]:
        raise RuntimeError(f"Unexpected live data_version: {ping}")
    if not ping.get("game_version", "").startswith(target["game_version_prefix"]):
        raise RuntimeError(f"Unexpected live game_version: {ping}")


def classify(receipts: list[dict], observed: dict[str, str], errors: list[str]) -> tuple[str, dict[str, str | None]]:
    """Never turn a library synthetic Tie, resignation on exception, or timeout into a score."""
    empty = {"1": None, "2": None}
    if errors or any(row.get("exception") for row in receipts):
        return "exception", empty
    if any(row.get("termination") == "game_time_limit" for row in receipts):
        return "game_time_limit", empty
    if not receipts or any(row.get("termination") != "normal" for row in receipts):
        return "incomplete", empty
    pair = [observed.get("1"), observed.get("2")]
    if pair not in (["Victory", "Defeat"], ["Defeat", "Victory"], ["Tie", "Tie"]):
        return "inconsistent_results", empty
    return "normal", {"1": pair[0], "2": pair[1]}


def reject_score(manifest: dict, reason: str) -> None:
    manifest["status"] = reason
    manifest["accepted_for_smoke"] = False
    for player in manifest.get("player_results", []):
        player["outcome"] = None


PEER_STOP_GRACE_SECONDS = 30.0


class PeerStopTimeout(RuntimeError):
    """A cancelled peer game loop did not stop, even after its connection was released."""


async def monitor_game_loops(coroutines, receipts: list[dict], on_abort, *, release=None,
                             grace: float = PEER_STOP_GRACE_SECONDS):
    """Keep a healthy peer running at game end, but stop a stalled peer after failure.

    Burny's on_start exception path returns Defeat instead of raising, so the
    callback receipt is part of this decision. on_abort synchronously persists
    failure evidence before cancellation or cleanup can fail. ``release(indices)``
    frees peers that a cancel alone cannot stop (see ``_stop_peers``).
    """
    tasks = [asyncio.create_task(coroutine) for coroutine in coroutines]
    pending = set(tasks)
    outcomes = [None] * len(tasks)
    try:
        while pending:
            done, pending = await asyncio.wait(pending, return_when=asyncio.FIRST_COMPLETED)
            abort = False
            for task in done:
                index = tasks.index(task)
                try:
                    outcomes[index] = task.result()
                except BaseException as error:
                    outcomes[index] = error
                receipt = receipts[index]
                if (isinstance(outcomes[index], BaseException) or receipt.get("exception")
                        or receipt.get("termination") != "normal"):
                    abort = True
            if abort:
                on_abort(outcomes, [tasks.index(task) for task in pending])
                # Taken out of pending first: a peer must never be cancelled twice (Burny exits the process then).
                stopping, pending = pending, set()
                await _stop_peers(tasks, stopping, release, grace)
                for task in stopping:
                    outcomes[tasks.index(task)] = "CancelledAfterPeerAbort"
        return outcomes
    finally:
        if pending:
            stopping, pending = pending, set()
            await _stop_peers(tasks, stopping, release, grace)


async def _stop_peers(tasks, stopping, release, grace):
    """Cancel peer game loops, releasing any that stay blocked on a lockstep reply.

    Burny's request waits for the reply to a request it already sent before it
    re-raises a cancel (sc2/protocol.py). In a two-client game the healthy
    peer's step never returns once the other client stops stepping, so a bare
    cancel hung the worker until the wall timeout (2026-12-06, a StartDesync on
    iteration 1). After ``grace`` seconds ``release`` closes the stuck peers'
    connections; their pending receive then fails and the task ends.
    """
    if not stopping:
        # Nothing left to stop: a one-client computer game that ended at the time limit (2026-12-09 this raised
        # asyncio's "Set of Tasks/Futures is empty" and voided the game), or both peers ending in the same wait.
        return
    for task in stopping:
        task.cancel()
    done, stuck = await asyncio.wait(stopping, timeout=grace)
    if stuck and release is not None:
        try:
            await asyncio.wait_for(release(sorted(tasks.index(task) for task in stuck)), timeout=grace)
        except Exception:
            pass  # judged by whether the tasks end below
        _, stuck = await asyncio.wait(stuck, timeout=grace)
    for task in stopping - stuck:
        if not task.cancelled():
            task.exception()  # retrieved: the abort receipt already holds the evidence
    if stuck:
        raise PeerStopTimeout(f"Peer game loops still running after abort: slots "
                              f"{sorted(tasks.index(task) + 1 for task in stuck)}")
