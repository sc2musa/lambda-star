"""One fresh match per Python worker. Deliberately pinned to BurnySc2 7.3.0 and one game build."""
from __future__ import annotations

import asyncio
import importlib.metadata
import os
import platform
import random
import sys
import traceback
from contextlib import AsyncExitStack
from pathlib import Path

from .common import (EXPECTED_BURNY, Events, classify, game_target, monitor_game_loops, now, reject_score, sha256,
                     use_game_version, write_json)
from .computer_opponent import make_computer


class StartDesync(RuntimeError):
    """The two local SC2 clients began the game on different loops."""


class MidGameDesync(RuntimeError):
    """The two local SC2 clients diverged onto different game loops after start."""


def guard_start_sync(bots, manifest, *, checkpoint_interval: int = 25):
    """Stop a self-play game whose two clients fall out of lockstep.

    SC2 sometimes starts the two local clients one or two loops apart. Their
    simulations then apply every command on different loops and drift into two
    different games (both clients can even report Victory); the saved replay
    no longer plays back. Iteration 0 is NOT checked: a joined game routinely
    reports loops 0/1/2 on its first observation and the clients converge on
    iteration 1 (runs/diag-desync: 6 of 10 such starts finished normally with
    verified replays). Iteration 1 decides a clean supervisor relaunch via
    ``start_desync``; every ``checkpoint_interval`` iterations lockstep is
    verified again so mid-game drift aborts with a ``midgame_desync`` receipt.
    """
    loops_by_iteration: dict[int, dict[int, int]] = {}
    for bot in bots:
        inner = bot.on_step

        async def on_step(iteration, bot=bot, inner=inner):
            check = iteration == 1 or (checkpoint_interval > 0 and iteration > 1 and iteration % checkpoint_interval == 0)
            if check:
                bucket = loops_by_iteration.setdefault(iteration, {})
                bucket[bot.slot] = int(bot.state.game_loop)
                if len(bucket) == len(bots):
                    loops_by_iteration.pop(iteration, None)
                    if len(set(bucket.values())) > 1:
                        recorded = {str(slot): loop for slot, loop in sorted(bucket.items())}
                        if iteration <= 1:
                            manifest["start_desync"] = recorded
                            raise StartDesync(f"Clients started out of lockstep: game loops {recorded}")
                        manifest["midgame_desync"] = {"iteration": int(iteration), "game_loops": recorded}
                        raise MidGameDesync(f"Clients diverged at iteration {iteration}: game loops {recorded}")
            await inner(iteration)
        bot.on_step = on_step


async def _play(args, manifest: dict, events: Events):
    from sc2 import maps
    from sc2.client import Client
    from sc2.data import Race
    from sc2.main import _play_game
    from sc2.player import Bot
    from sc2.portconfig import Portconfig
    from sc2.sc2process import SC2Process
    from sc2.versions import VERSIONS

    from .bot import MinimalZerg, ping_dict
    from .common import validate_ping

    target = game_target()
    rows = [row for row in VERSIONS if row["label"] == target["label"]]
    # A label BurnySc2 knows must agree with it; a newer build it lacks is launched by base directory only.
    if rows and (len(rows) != 1 or rows[0]["base-version"] != target["base_build"]
                 or rows[0]["data-hash"] != target["data_version"]):
        raise RuntimeError(f"Pinned {target['label']} version table mismatch: {rows}")
    requested_map = Path(args.map).expanduser()
    selected_map = maps.Map(requested_map.resolve()) if requested_map.is_file() else maps.get(args.map)
    manifest["map"] = {"requested": args.map, "name": selected_map.name,
                       "path": str(selected_map.path.resolve()), "sha256": sha256(selected_map.path)}
    def make_bot(slot, side):
        profile = getattr(args, side + "_profile")
        if getattr(args, side + "_controller") == "policy":
            from .policy_bot import PolicyZerg
            policy_path = getattr(args, side + "_policy")
            if policy_path is None:
                raise ValueError('An explicit per-player code policy is required')
            return PolicyZerg(slot, events, args.game_step, args.stats_seconds, policy_path, args.output_dir,
                              pressure_audit=getattr(args, 'pressure_audit', False),
                              tempo_audit=getattr(args, 'tempo_audit', False),
                              trace_level=getattr(args, 'trace_level', None) or 'full')
        if getattr(args, side + "_controller") == "bt":
            from .tree_bot import TreeZerg
            tree_path = getattr(args, side + "_tree") or Path(__file__).parent / "trees" / f"{profile}.json"
            return TreeZerg(slot, events, args.game_step, args.stats_seconds, tree_path, args.output_dir,
                            pressure_audit=getattr(args, 'pressure_audit', False),
                            tempo_audit=getattr(args, 'tempo_audit', False))
        return MinimalZerg(slot, events, args.game_step, args.stats_seconds, profile)

    bots = [make_bot(1, "host")]
    players = [Bot(Race.Zerg, bots[0], name="SmokeZerg1")]
    if args.opponent == "selfplay":
        bots.append(make_bot(2, "guest"))
        players.append(Bot(Race.Zerg, bots[1], name="SmokeZerg2"))
        guard_start_sync(bots, manifest)
    else:
        players.append(make_computer(args.difficulty, getattr(args, 'ai_build', None), getattr(args, 'ai_race', None)))
    manifest["expected_bot_names"] = {str(index + 1): f"SmokeZerg{index + 1}" for index in range(len(bots))}
    manifest["engineering_profiles"] = {str(bot.slot): bot.profile.receipt() for bot in bots}
    manifest["controllers"] = {str(bot.slot): getattr(bot, "policy_receipt", {
        "controller": "legacy_script", "profile": bot.profile.receipt()}) for bot in bots}
    ports = Portconfig() if len(bots) == 2 else None
    manifest["ports"] = None if ports is None else {"server": ports.server, "players": ports.players}
    errors = []
    command_audits = []
    finalized_transports = {}
    observed: dict[str, str] = {}
    try:
        async with AsyncExitStack() as stack:
            servers, clients = [], []
            for slot in range(len(bots)):
                process = SC2Process(fullscreen=False, sc2_version=target["label"] if rows else None,
                                     base_build=f"Base{target['base_build']}", data_hash=target["data_version"])
                server = await stack.enter_async_context(process)
                servers.append(server)
                ping = ping_dict(await server.ping())
                events.emit("engine_launch", slot=slot + 1, pid=process._process.pid, ping=ping)
                manifest.setdefault("engine_processes", []).append({"slot": slot + 1, "pid": process._process.pid, "ping": ping})
                write_json(Path(args.output_dir) / "manifest.json", manifest)
                validate_ping(ping)
                if getattr(args, 'pressure_audit', False):
                    from .pressure_transport import make_audited_client
                    client, audit = make_audited_client(server._ws, slot=slot + 1, output_dir=args.output_dir,
                                                        game_time_limit=args.game_time_limit)
                    if not hasattr(bots[slot], 'pressure_audit'):
                        raise RuntimeError('Pressure audit mode requires both controllers to be behavior trees')
                    bots[slot].command_audit = audit
                    command_audits.append(audit)
                    clients.append(client)
                else:
                    clients.append(Client(server._ws))
            from .create_game_receipt import create_with_receipt
            created = await create_with_receipt(servers[0], selected_map, players, realtime=False,
                                                random_seed=args.seed, disable_fog=False,
                                                output=args.output_dir, manifest=manifest)
            if created.create_game.HasField("error"):
                raise RuntimeError(f"CreateGame failed: {created.create_game.error}: {created.create_game.error_details}")
            # Keep every SC2Process context alive until BOTH game loops finish. Exiting
            # one 7.3.0 context early invokes global KillSwitch and kills the peer too.
            def persist_abort(partial, cancelled_indices):
                manifest["bot_receipts"] = [bot.receipt for bot in bots]
                manifest["abort_before_peer_cleanup"] = {
                    "utc": now(), "cancelled_slots": [index + 1 for index in cancelled_indices],
                    "partial_results": [repr(value) for value in partial],
                }
                write_json(Path(args.output_dir) / "manifest.json", manifest)
                events.emit("peer_abort", **manifest["abort_before_peer_cleanup"])

            async def release_peers(indices):
                # A cancelled peer can wait forever on its lockstep step reply; closing the
                # websocket ends that receive. The game is already void at this point.
                for index in indices:
                    events.emit("peer_release", slot=index + 1)
                    await clients[index]._ws.close()

            raw = await monitor_game_loops([
                _play_game(player, client, realtime=False, portconfig=ports,
                           game_time_limit=args.game_time_limit)
                for player, client in zip(players, clients)
            ], [bot.receipt for bot in bots], persist_abort, release=release_peers)
            from .termination_receipts import record_time_limit_cancellations
            record_time_limit_cancellations(bots, raw, args.output_dir, events)
            manifest["raw_library_results"] = []
            for outcome in raw:
                if isinstance(outcome, BaseException):
                    detail = "".join(traceback.format_exception(outcome))
                    errors.append(detail)
                    manifest["raw_library_results"].append({"exception": detail})
                elif isinstance(outcome, str):
                    manifest["raw_library_results"].append(outcome)
                else:
                    manifest["raw_library_results"].append(outcome.name)
            for client in clients:
                for player_id, result in (client._game_result or {}).items():
                    key = str(player_id)
                    if key in observed and observed[key] != result.name:
                        errors.append(f"Conflicting live results for player {key}: {observed[key]} vs {result.name}")
                    observed[key] = result.name
            # Capture only observed facts after both loops have settled and before
            # replay/leave/quit; no callback, flush, or extra observation is added.
            manifest['precleanup_execution'] = {
                'observed_engine_results': dict(observed),
                'raw_results_repr': [repr(value) for value in raw],
                'players': {str(bot.slot): {
                    **(bot.execution_snapshot() if hasattr(bot, 'execution_snapshot') else {}),
                    'client_observation': (bot.command_audit.observation_snapshot()
                        if getattr(bot, 'command_audit', None) is not None else None),
                } for bot in bots},
            }
            # One writer only; save before any leave/quit can fabricate a resignation.
            try:
                await asyncio.wait_for(clients[0].save_replay(str(Path(args.output_dir) / "match.SC2Replay")), timeout=20)
                events.emit("replay_saved", path="match.SC2Replay")
            except Exception:
                errors.append("Replay save failed:\n" + traceback.format_exc())
            for client in clients:
                try:
                    await client.leave()
                    await client.quit()
                except Exception as error:
                    # Results and replay have already been collected. Cleanup warnings
                    # are retained; the independent supervisor also cleans this group.
                    events.emit("cleanup_warning", detail=repr(error))
    finally:
        for audit in command_audits:
            try:
                final = audit.finalize()
                final['path'] = Path(final['path']).relative_to(Path(args.output_dir)).as_posix()
                finalized_transports[audit.slot] = final
            except Exception:
                errors.append('Command audit integrity/finalization failed:\n' + traceback.format_exc())
        for bot in bots:
            if hasattr(bot, 'finish'):
                # Games cut off by the time limit or a crash never reach on_end.
                try:
                    bot.finish()
                except Exception:
                    errors.append('Policy trace finalization failed:\n' + traceback.format_exc())
            if getattr(bot, 'tempo_observer', None) is not None:
                try:
                    bot.tempo_observer.assert_integrity()
                except Exception:
                    errors.append('Tempo observation integrity failed:\n' + traceback.format_exc())
        if ports is not None:
            ports.clean()
        manifest["bot_receipts"] = [bot.receipt for bot in bots]
        manifest["observed_engine_results"] = observed
        manifest["errors"].extend(errors)


def run_worker(args) -> int:
    output = Path(args.output_dir)
    events = Events(output / "events.jsonl")
    target = use_game_version(args.game_version)
    manifest = {
        "schema_version": 1, "status": "running", "game_status": "not_started",
        "started_utc": now(), "accepted_for_smoke": False, "config": vars(args),
        "runtime": {"python": sys.version, "executable": sys.executable, "platform": platform.platform()},
        "source_sha256": {path.name: sha256(path) for path in sorted(Path(__file__).parent.glob("*.py"))},
        "expected": {"burnysc2": EXPECTED_BURNY, "game_version": target["label"],
                     "base_build": target["base_build"], "data_version": target["data_version"]},
        "player_results": [{"player_id": 1, "kind": "bot", "outcome": None},
                           {"player_id": 2, "kind": args.opponent, "outcome": None}],
        "errors": [], "evidence_scope": "Environment smoke only; no research-method or improvement claim",
    }
    write_json(output / "manifest.json", manifest)
    try:
        if sys.version_info[:2] != (3, 11):
            raise RuntimeError(f"This environment receipt requires Python 3.11, got {sys.version}")
        version = importlib.metadata.version("burnysc2")
        manifest["runtime"]["burnysc2"] = version
        if version != EXPECTED_BURNY:
            raise RuntimeError(f"Expected burnysc2 {EXPECTED_BURNY}, got {version}")
        os.environ["SC2PATH"] = str(Path(args.sc2path).expanduser().resolve())
        # Imports after SC2PATH; Burny's Paths are cached on first access.
        from sc2 import main as _burny_main  # noqa: F401
        from loguru import logger
        logger.remove()
        logger.add(sys.stderr, level="INFO")
        # INFO keeps library warnings, errors and status changes. DEBUG wrote every protobuf request
        # (~540k lines, 14 MB per 20-minute game) that nothing reads.
        logger.add(str(output / "engine.log"), level="INFO", enqueue=False)
        random.seed(args.seed)
        asyncio.run(_play(args, manifest, events))
        status, scores = classify(manifest["bot_receipts"], manifest["observed_engine_results"], manifest["errors"])
        manifest.update(status=status, game_status=status)
        for player in manifest["player_results"]:
            player["outcome"] = scores[str(player["player_id"])]
        write_json(output / "manifest.json", manifest)
        replay_path = output / "match.SC2Replay"
        if replay_path.is_file():
            from .replay import verify_replay
            try:
                ai_race = getattr(args, 'ai_race', None)
                replay = asyncio.run(verify_replay(
                    replay_path, manifest["observed_engine_results"] if status == "normal" else {},
                    manifest["expected_bot_names"], {"1": "Zerg", "2": ai_race} if ai_race else None))
                manifest["replay_verification"] = replay
                write_json(output / "replay_info.json", replay)
            except Exception:
                detail = traceback.format_exc()
                manifest["replay_verification"] = {"verified": False, "exception": detail,
                                                    "path": str(replay_path), "sha256": sha256(replay_path)}
                write_json(output / "replay_info.json", manifest["replay_verification"])
                manifest["errors"].append(detail)
                if status == "normal":
                    reject_score(manifest, "replay_validation_failed")
        else:
            if status == "normal":
                reject_score(manifest, "replay_missing")
        manifest["accepted_for_smoke"] = manifest["status"] == "normal" and manifest.get("replay_verification", {}).get("verified", False)
    except BaseException:
        detail = traceback.format_exc()
        traceback.print_exc()
        manifest["errors"].append(detail)
        reject_score(manifest, "exception")
        events.emit("runner_exception", detail=detail)
    finally:
        manifest["finished_utc"] = now()
        write_json(output / "manifest.json", manifest)
        events.emit("runner_end", status=manifest["status"], accepted_for_smoke=manifest["accepted_for_smoke"])
    return 0 if manifest["accepted_for_smoke"] else 2
