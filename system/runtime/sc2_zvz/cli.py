"""Serial supervisor: one worker process group per match, with an outer time bound."""
from __future__ import annotations

import argparse
import json
import os
import shutil
import signal
import subprocess
import sys
import time
from pathlib import Path

from .common import DEFAULT_GAME_VERSION, GAME_TARGETS, now, reject_score, write_json
from .computer_opponent import AI_BUILDS, AI_RACES, DIFFICULTIES
from .profiles import PROFILES


def parser() -> argparse.ArgumentParser:
    root = argparse.ArgumentParser(description="SC2 normal-start ZvZ environment smoke runner (pinned game build)")
    commands = root.add_subparsers(dest="command", required=True)
    for command in ("match", "smoke", "_worker"):
        item = commands.add_parser(command, help={"match": "one bounded fresh-engine match",
                                                 "smoke": "serial fresh-engine matches",
                                                 "_worker": "internal isolated match worker"}[command])
        item.add_argument("--map", required=True, help="installed map stem or full .SC2Map path")
        item.add_argument("--sc2path", default=os.environ.get("SC2PATH"), required=not bool(os.environ.get("SC2PATH")))
        item.add_argument("--seed", type=int, default=20260922)
        item.add_argument("--opponent", choices=("computer", "selfplay"), default="selfplay")
        item.add_argument("--host-profile", choices=tuple(PROFILES), default="rush")
        item.add_argument("--guest-profile", choices=tuple(PROFILES), default="economy")
        item.add_argument("--host-controller", choices=("script", "bt", "policy"), default="script")
        item.add_argument("--guest-controller", choices=("script", "bt", "policy"), default="script")
        item.add_argument("--host-tree", help="JSON tree for the BT controller; defaults to host profile tree")
        item.add_argument("--guest-tree", help="JSON tree for the BT controller; defaults to guest profile tree")
        item.add_argument("--host-policy", help="Frozen Python behavior policy bundle for host controller policy")
        item.add_argument("--guest-policy", help="Frozen Python behavior policy bundle for guest controller policy")
        item.add_argument("--pressure-audit", action="store_true", help="isolated contextual BT and transparent command auditing")
        item.add_argument("--tempo-audit", action="store_true", help="observe fixed combat timing; requires pressure-audit")
        item.add_argument("--difficulty", choices=DIFFICULTIES, default="Easy")
        item.add_argument("--ai-build", choices=AI_BUILDS, default=None, help=argparse.SUPPRESS)
        item.add_argument("--ai-race", choices=AI_RACES, default=None,
                          help="computer race (default Zerg); held-out cross-race evaluation only")
        item.add_argument("--output-dir", required=True)
        item.add_argument("--game-version", choices=tuple(GAME_TARGETS), default=DEFAULT_GAME_VERSION,
                          help="pinned engine: 4.10 Linux headless package, 5.0.16 Windows retail client")
        item.add_argument("--game-step", type=int, choices=(8,), default=8)
        item.add_argument("--game-time-limit", type=int, default=1200, help="game seconds; reaching this is NOT a scored draw")
        item.add_argument("--wall-timeout", type=int, default=900, help="real seconds for match plus replay parsing")
        item.add_argument("--stats-seconds", type=int, default=10)
        item.add_argument("--trace-level", choices=("full", "minimal"), default="full",
                          help="code-policy trace: full per-tick records for postmortems, or minimal (final state "
                               "and exceptions) for large evaluation batches")
        if command == "smoke":
            item.add_argument("--count", type=int, default=5)
    return root


def _exists_group(group_id: int) -> bool:
    try:
        os.killpg(group_id, 0)
        return True
    except ProcessLookupError:
        return False


def _worker_spawn_options() -> dict:
    """A fresh group per worker: a POSIX session, or a Windows console process group."""
    if os.name == "nt":
        return {"creationflags": subprocess.CREATE_NEW_PROCESS_GROUP}
    return {"start_new_session": True}


def _cleanup_tree_windows(process: subprocess.Popen, observed: dict[int, float]) -> dict:
    """Windows has no signalable process group: end the worker and every descendant seen under it.

    Orphans outlive their parent on Windows, so descendants recorded while sampling are
    included; (pid, create_time) guards against PID reuse. Never name-match SC2.
    """
    import psutil
    identities = dict(observed)
    try:
        root = psutil.Process(process.pid)
        for member in (root, *root.children(recursive=True)):
            identities[member.pid] = member.create_time()
    except psutil.Error:
        pass

    def alive():
        found = []
        for pid, created in identities.items():
            try:
                member = psutil.Process(pid)
                if member.create_time() == created and member.is_running():
                    found.append(member)
            except psutil.Error:
                continue
        return found

    receipt = {"pgid": process.pid, "method": "windows_terminate_tree", "terminate_sent": False,
               "tracked_process_count": len(identities)}
    targets = alive()
    if targets:
        for member in targets:
            try:
                member.kill()  # TerminateProcess; Windows has no graceful SIGTERM equivalent here.
            except psutil.Error:
                pass
        receipt["terminate_sent"] = True
        psutil.wait_procs(targets, timeout=5)
    process.wait(timeout=10)
    receipt["group_present_after_signals"] = bool(alive())
    return receipt


def _cleanup_group(process: subprocess.Popen, observed: dict[int, float] | None = None) -> dict:
    """Only address the new session created for this exact worker, never name-match SC2."""
    if os.name == "nt":
        return _cleanup_tree_windows(process, observed or {})
    group_id = process.pid
    receipt = {"pgid": group_id, "sigterm_sent": False, "sigkill_sent": False}
    if group_id == os.getpgrp():
        raise RuntimeError("Refusing to signal the supervisor's own process group")
    if _exists_group(group_id):
        try:
            os.killpg(group_id, signal.SIGTERM)
            receipt["sigterm_sent"] = True
        except ProcessLookupError:
            pass
        for _ in range(50):
            process.poll()
            if not _exists_group(group_id):
                break
            time.sleep(0.1)
        if _exists_group(group_id):
            try:
                os.killpg(group_id, signal.SIGKILL)
                receipt["sigkill_sent"] = True
            except ProcessLookupError:
                pass
    process.wait(timeout=10)
    receipt["group_present_after_signals"] = _exists_group(group_id)
    return receipt


class TreeSampler:
    """Sample only this worker and descendants discovered from its process handle."""
    def __init__(self, pid: int):
        self.cpu_by_identity = {}
        self.receipt = {"available": False, "interval_seconds": 1, "sample_count": 0,
                        "sampled_peak_tree_rss_bytes": 0, "sampled_cpu_seconds_sum": 0.0,
                        "meaning": "RSS is the maximum sampled sum, not kernel peak. CPU sums each observed process's maximum cumulative user+system time; short-lived processes between samples may be missed."}
        try:
            import psutil
        except ImportError as error:
            self.receipt["error"] = repr(error)
            return
        self.psutil = psutil
        try:
            self.root = psutil.Process(pid)
            self.receipt.update(available=True, psutil_version=psutil.__version__)
        except psutil.Error as error:
            self.receipt["error"] = repr(error)

    def sample(self):
        if not self.receipt["available"]:
            return
        try:
            processes = [self.root, *self.root.children(recursive=True)]
        except self.psutil.Error:
            return
        rss = 0
        for process in processes:
            try:
                identity = (process.pid, process.create_time())
                rss += process.memory_info().rss
                cpu = process.cpu_times()
                self.cpu_by_identity[identity] = max(self.cpu_by_identity.get(identity, 0), cpu.user + cpu.system)
            except self.psutil.Error:
                continue
        self.receipt["sample_count"] += 1
        self.receipt["sampled_peak_tree_rss_bytes"] = max(self.receipt["sampled_peak_tree_rss_bytes"], rss)
        self.receipt["sampled_cpu_seconds_sum"] = round(sum(self.cpu_by_identity.values()), 3)
        self.receipt["observed_process_count"] = len(self.cpu_by_identity)

    def observed(self) -> dict[int, float]:
        return {pid: created for pid, created in self.cpu_by_identity}


class PauseRequested(RuntimeError):
    """The caller requested a pause before this worker was started."""


START_DESYNC_ATTEMPTS = 10


def supervise(args, *, pause_check=None) -> dict:
    """Run one match, relaunching a self-play game whose clients started out of lockstep."""
    output = Path(args.output_dir).expanduser().resolve()
    restarts = []
    for _ in range(START_DESYNC_ATTEMPTS):
        manifest = _supervise_once(args, pause_check=pause_check)
        if "start_desync" not in manifest:
            break
        restarts.append({"game_loops": manifest["start_desync"], "started_utc": manifest.get("started_utc")})
        print(f"START_DESYNC relaunch {len(restarts)} loops={manifest['start_desync']} output={output}", file=sys.stderr)
        for path in output.iterdir():
            shutil.rmtree(path) if path.is_dir() else path.unlink()
    if restarts:
        manifest["start_desync_restarts"] = restarts
        write_json(output / "manifest.json", manifest)
    return manifest


def _supervise_once(args, *, pause_check=None) -> dict:
    validate_controllers(args)
    if getattr(args, 'tempo_audit', False) and not getattr(args, 'pressure_audit', False):
        raise ValueError('tempo-audit requires pressure-audit')
    if pause_check is not None and pause_check():
        raise PauseRequested('Pause requested before creating the match directory')
    output = Path(args.output_dir).expanduser().resolve()
    output.mkdir(parents=True, exist_ok=True)
    if any(output.iterdir()):
        raise RuntimeError(f"Refusing to overwrite a nonempty match directory: {output}")
    arguments = [sys.executable, "-m", "sc2_zvz", "_worker"]
    keys = ("map", "sc2path", "seed", "opponent", "host_profile", "guest_profile", "host_controller", "guest_controller",
            "host_tree", "guest_tree", "host_policy", "guest_policy", "difficulty", "ai_build", "game_version", "game_step",
            "game_time_limit", "wall_timeout", "stats_seconds", "trace_level", "ai_race")
    for key in keys:
        if getattr(args, key, None) is not None:
            arguments.extend(["--" + key.replace("_", "-"), str(getattr(args, key))])
    arguments.extend(["--output-dir", str(output)])
    if getattr(args, 'pressure_audit', False):
        arguments.append('--pressure-audit')
    if getattr(args, 'tempo_audit', False):
        arguments.append('--tempo-audit')
    started = time.monotonic()
    receipt = {"started_utc": now(), "command": arguments, "wall_timeout_seconds": args.wall_timeout,
               "timed_out": False, "interrupted": False}
    env = dict(os.environ)
    env["PYTHONUNBUFFERED"] = "1"
    env["PYTHONHASHSEED"] = str(args.seed)
    if os.name == "nt":
        env["PYTHONUTF8"] = "1"  # UTF-8 logs and file defaults instead of the local ANSI code page.
    # Also works when this package was found via the caller's current directory.
    package_parent = str(Path(__file__).resolve().parent.parent)
    env["PYTHONPATH"] = package_parent + (os.pathsep + env["PYTHONPATH"] if env.get("PYTHONPATH") else "")
    with (output / "runner.log").open("w", encoding="utf-8") as log:
        if pause_check is not None and pause_check():
            raise PauseRequested('Pause requested immediately before starting the worker')
        process = subprocess.Popen(arguments, stdout=log, stderr=subprocess.STDOUT,
                                   env=env, **_worker_spawn_options())
        receipt.update(worker_pid=process.pid, worker_pgid=process.pid)
        sampler = None
        failure = None
        try:
            try:
                # Everything after a successful Popen belongs to the cleanup
                # scope, including sampler construction and the first receipt.
                sampler = TreeSampler(process.pid)
                write_json(output / "supervisor.json", receipt)
                while process.poll() is None:
                    sampler.sample()
                    remaining = args.wall_timeout - (time.monotonic() - started)
                    if remaining <= 0:
                        receipt["timed_out"] = True
                        break
                    try:
                        process.wait(timeout=min(1.0, remaining))
                    except subprocess.TimeoutExpired:
                        pass
            except KeyboardInterrupt:
                receipt["interrupted"] = True
            except BaseException as error:
                failure = error
            finally:
                try:
                    if sampler is not None:
                        sampler.sample()
                        receipt["resource_sampling"] = sampler.receipt
                    else:
                        receipt["resource_sampling"] = None
                except BaseException as error:
                    receipt["resource_sampling"] = getattr(sampler, 'receipt', None)
                    if failure is None:
                        failure = error
                    else:
                        failure.add_note('Final resource sample also failed: ' + repr(error))
                try:
                    receipt["cleanup"] = _cleanup_group(
                        process, sampler.observed() if sampler is not None and sampler.receipt["available"] else None)
                except BaseException as error:
                    receipt["cleanup"] = {"pgid": process.pid, "error": repr(error),
                                          "group_present_after_signals": None}
                    if failure is None:
                        failure = error
                    else:
                        failure.add_note('Worker cleanup also failed: ' + repr(error))
                    # A cleanup exception must not skip the wait attempt or
                    # invent an absence-of-processes receipt.
                    try:
                        process.wait(timeout=10)
                    except BaseException as wait_error:
                        failure.add_note('Worker wait also failed: ' + repr(wait_error))
            receipt.update(returncode=process.returncode,
                           elapsed_seconds=round(time.monotonic() - started, 3), finished_utc=now())
            if failure is not None:
                raise failure
            manifest_path = output / "manifest.json"
            manifest = json.loads(manifest_path.read_text(encoding="utf-8")) if manifest_path.exists() else {
                "schema_version": 1, "status": "worker_failed", "accepted_for_smoke": False,
                "player_results": [{"player_id": index, "outcome": None} for index in (1, 2)]}
            manifest["supervisor"] = receipt
            if receipt["timed_out"]:
                reject_score(manifest, "wallclock_timeout")
            elif receipt["interrupted"]:
                reject_score(manifest, "interrupted")
            elif receipt["cleanup"]["group_present_after_signals"]:
                reject_score(manifest, "cleanup_incomplete")
            elif process.returncode != 0:
                if manifest.get("accepted_for_smoke"):
                    reject_score(manifest, "worker_failed")
            write_json(output / "supervisor.json", receipt)
            write_json(manifest_path, manifest)
        except BaseException as error:
            receipt.update(returncode=process.returncode,
                           elapsed_seconds=round(time.monotonic() - started, 3), finished_utc=now(),
                           supervisor_exception=repr(error))
            try:
                write_json(output / "supervisor.json", receipt)
            except BaseException as persistence_error:
                error.add_note('Supervisor receipt persistence failed: ' + repr(persistence_error))
            evidence = {"schema": "supervisor-failed-launch-v1", "actual_worker_started": True,
                        "output_dir": str(output), "worker_pid": process.pid,
                        "worker_pgid": process.pid, "supervisor": receipt,
                        "scope": "Actual launch and failed supervision; not an audited game or score."}
            evidence_path = output / 'launch_evidence.json'
            try:
                # Independent fallback when the normal atomic writer fails.
                # It is failure-only and never replaces a prior launch record.
                with evidence_path.open('x', encoding='utf-8') as stream:
                    stream.write(json.dumps(evidence, indent=2, ensure_ascii=False) + '\n')
            except BaseException as persistence_error:
                error.add_note('Launch evidence persistence failed: ' + repr(persistence_error))
            error.add_note(f'Actual worker PID {process.pid}; launch evidence: {evidence_path}')
            print(f'SUPERVISOR_FAILED_AFTER_LAUNCH pid={process.pid} output={output}', file=sys.stderr)
            raise
    return manifest


def validate_controllers(args):
    """Bind policy bundles to their explicit side; never silently use a profile."""
    if getattr(args, "ai_race", None) is not None and getattr(args, "opponent", None) != "computer":
        raise ValueError("--ai-race requires --opponent computer")
    for side in ("host", "guest"):
        controller = getattr(args, side + "_controller")
        tree = getattr(args, side + "_tree", None)
        policy = getattr(args, side + "_policy", None)
        if tree is not None and controller != "bt":
            raise ValueError(f"--{side}-tree requires --{side}-controller bt")
        if policy is not None and controller != "policy":
            raise ValueError(f"--{side}-policy requires --{side}-controller policy")
        if controller == "policy" and policy is None:
            raise ValueError(f"--{side}-controller policy requires --{side}-policy")
        if controller == "policy" and getattr(args, 'tempo_audit', False):
            raise ValueError("The old fixed-combat tempo observer is not a code-policy audit")
        for suffix, value in (("tree", tree), ("policy", policy)):
            if value is not None:
                path = Path(value).expanduser().resolve()
                if not path.exists():
                    raise ValueError(f"Missing {side} {suffix}: {path}")
                setattr(args, side + "_" + suffix, str(path))


def main(argv=None) -> int:
    args = parser().parse_args(argv)
    if any(getattr(args, name) <= 0 for name in ("game_time_limit", "wall_timeout", "stats_seconds")):
        raise SystemExit("Time bounds and stats interval must be positive")
    if not 0 <= args.seed < 2**32:
        raise SystemExit("Seed must fit an unsigned 32-bit value")
    validate_controllers(args)
    if args.command == "_worker":
        from .engine import run_worker
        return run_worker(args)
    if args.command == "match":
        manifest = supervise(args)
        print(json.dumps({"status": manifest["status"], "accepted_for_smoke": manifest["accepted_for_smoke"],
                          "player_results": manifest["player_results"], "output_dir": str(Path(args.output_dir).resolve())}, indent=2))
        return 0 if manifest["accepted_for_smoke"] else 2
    if not 1 <= args.count <= 100 or args.seed + args.count >= 2**32:
        raise SystemExit("Count must be 1..100 and seeds must fit unsigned 32-bit values")
    root = Path(args.output_dir).expanduser().resolve()
    root.mkdir(parents=True, exist_ok=True)
    if any(root.iterdir()):
        raise SystemExit(f"Refusing to overwrite a nonempty smoke directory: {root}")
    summary = {"started_utc": now(), "requested_count": args.count, "opponent": args.opponent,
               "all_passed": False, "runs": [], "serial": True, "engine_reuse": False}
    base_seed = args.seed
    for index in range(args.count):
        args.seed = base_seed + index
        args.output_dir = str(root / f"match_{index + 1:02d}_seed_{args.seed}")
        manifest = supervise(args)
        row = {"index": index + 1, "seed": args.seed, "status": manifest["status"],
               "accepted_for_smoke": manifest["accepted_for_smoke"], "output_dir": args.output_dir,
               "player_results": manifest["player_results"]}
        summary["runs"].append(row)
        print(json.dumps(row), flush=True)
        write_json(root / "smoke_summary.json", summary)
        # A failing receipt is a stop gate; do not silently run through infrastructure failures.
        if not manifest["accepted_for_smoke"]:
            break
    summary["all_passed"] = len(summary["runs"]) == args.count and all(row["accepted_for_smoke"] for row in summary["runs"])
    summary["finished_utc"] = now()
    write_json(root / "smoke_summary.json", summary)
    return 0 if summary["all_passed"] else 2
