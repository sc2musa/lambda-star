"""One-command Python runner for the dynamic-league Round-Robin baseline.

Run from the activated Python environment in a desktop session (Windows SC2 does not start from SSH or a
service). SC2 is taken from --sc2path or the SC2PATH environment variable; the map defaults to
<SC2PATH>/Maps/Ladder2019Season3/AcropolisLE.SC2Map:
    python -B run_league_rr.py --dry-check
    python -B run_league_rr.py --seeds 610000001 610000002
    python -B run_league_rr.py --league-dir runs/league-lineage --resume-from runs/league-lineage-rr-002         --output-dir runs/league-lineage-rr-003
--resume-from plays only the games a stopped round-robin never started, with its seeds and time limits.
--add-policies adds policies to an existing league and plays only the pairs involving them (pass the seeds and
time limit of the league's earlier round-robin so the full matrix stays comparable):
    python -B run_league_rr.py --league-dir runs/league-lineage --add-policies DIR [DIR ...] \
        --seeds 610000001 610000002 --game-time-limit 2400 --wall-timeout 5400 --output-dir runs/league-lineage-rr-004
A new --league-dir is created from --policies (first = champion); an existing one is used as it is.
The batch holds the shared SC2 slot (agents/v3/sc2_slot.py), so it never overlaps evaluation or ablation games.
Every game is a policy-vs-policy game with two SC2 clients; --workers is an SC2 client budget, so 1 or 2 play
one game at a time and 4 would play two (four clients failed to start on 2026-11-26).
"""
from __future__ import annotations

import argparse
import json
import multiprocessing
import os
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent
RUNTIME = ROOT / 'runtime'
for entry in (str(ROOT), str(RUNTIME)):
    if entry not in sys.path:
        sys.path.insert(0, entry)

DEFAULT_POLICIES = [RUNTIME / 'policies' / name for name in
                    ('adaptive-zerg-4', 'adaptive-zerg-2', 'larva-production', 'zergling-rush')]


def _next_fresh_output(base_dir: Path, prefix: str = 'league-adaptive-rr-') -> Path:
    idx = 2
    while True:
        candidate = base_dir / f'{prefix}{idx:03d}'
        if not candidate.exists():
            return candidate
        idx += 1


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--league-dir', type=Path, default=ROOT / 'runs/league-adaptive')
    parser.add_argument('--policies', type=Path, nargs='+', default=None,
                        help='policy directories for a new league (first = champion); ignored if the league exists')
    parser.add_argument('--sc2path', type=Path, default=Path(os.environ['SC2PATH']) if os.environ.get('SC2PATH') else None,
                        help='StarCraft II install directory (default: $SC2PATH)')
    parser.add_argument('--map', type=Path, default=None,
                        help='map file (default: <sc2path>/Maps/Ladder2019Season3/AcropolisLE.SC2Map)')
    parser.add_argument('--output-dir', type=Path, default=None,
                        help='Fresh output directory (defaults to next unused runs/league-adaptive-rr-NNN)')
    parser.add_argument('--seeds', type=int, nargs='+', default=None, help='default 610000001')
    parser.add_argument('--workers', type=int, default=1,
                        help='SC2 client budget; each game runs two clients, so 1 or 2 mean one game at a time')
    parser.add_argument('--game-time-limit', type=int, default=None, help='default 1200')
    parser.add_argument('--wall-timeout', type=int, default=None, help='default 3600')
    parser.add_argument('--add-policies', type=Path, nargs='+', default=None,
                        help='add these policy directories to the existing league and play only pairs involving them')
    parser.add_argument('--resume-from', type=Path, default=None,
                        help='a stopped round-robin of this league: play only its unstarted games; seeds and '
                             'time limits default to its own')
    parser.add_argument('--dry-check', action='store_true',
                        help='Verify league pool, SC2 installation, and output path without launching SC2')
    args = parser.parse_args()
    if args.sc2path is None:
        parser.error('Set SC2PATH or pass --sc2path')
    if args.map is None:
        args.map = args.sc2path / 'Maps' / 'Ladder2019Season3' / 'AcropolisLE.SC2Map'
    prior = (json.loads((args.resume_from / 'PLAN.json').read_text(encoding='utf-8'))['config']
             if args.resume_from else {})
    if args.seeds is None:
        args.seeds = prior.get('seeds', [610000001])
    if args.game_time_limit is None:
        args.game_time_limit = prior.get('game_time_limit_seconds', 1200)
    if args.wall_timeout is None:
        args.wall_timeout = prior.get('wall_timeout_seconds', 3600)

    os.environ['PYTHONUTF8'] = '1'
    os.environ['PYTHONDONTWRITEBYTECODE'] = '1'

    from agents.v3.league import add_members, init_league, league_summary, verify_league
    from agents.v3.matches import run_league_round_robin
    from agents.v3.sc2_slot import sc2_slot

    if not args.league_dir.exists():
        policies = args.policies or DEFAULT_POLICIES
        init_league(args.league_dir, policies[0], extra_policy_dirs=policies[1:])
    elif args.policies:
        print(f'[run_league_rr] {args.league_dir} exists; --policies ignored', flush=True)
    pairs_with = None
    if args.add_policies:
        if args.resume_from:
            parser.error('--add-policies and --resume-from cannot be combined')
        from agents.v3.storage import read
        names = [read(path / 'root.json')['name'] for path in args.add_policies]
        if not args.dry_check:
            add_members(args.league_dir, args.add_policies)
        pairs_with = names
    pool = verify_league(args.league_dir)
    output_dir = args.output_dir or _next_fresh_output(ROOT / 'runs')

    if args.dry_check:
        print(json.dumps({
            'dry_check': 'ok',
            'league_dir': str(args.league_dir.resolve()),
            'members': sorted(pool['members']),
            'map_exists': args.map.is_file(),
            'sc2path_exists': args.sc2path.is_dir(),
            'next_output_dir': str(output_dir.resolve()),
            'resume_from': str(args.resume_from.resolve()) if args.resume_from else None,
            'pairs_with': pairs_with,
            'seeds': args.seeds, 'game_time_limit': args.game_time_limit, 'wall_timeout': args.wall_timeout,
        }, ensure_ascii=False, indent=2))
        return 0

    print(f'[run_league_rr] Starting Round-Robin into {output_dir} (workers={args.workers}, seeds={args.seeds}'
          f'{f", resuming {args.resume_from}" if args.resume_from else ""})', flush=True)
    with sc2_slot(f'league round-robin {output_dir.name}', log=lambda m: print(f'[run_league_rr] {m}', flush=True)):
        result = run_league_round_robin(
            args.league_dir,
            map_path=args.map,
            sc2path=args.sc2path,
            output_dir=output_dir,
            seeds=args.seeds,
            workers=args.workers,
            wall_timeout_seconds=args.wall_timeout,
            game_time_limit_seconds=args.game_time_limit,
            resume_from=args.resume_from,
            pairs_with=pairs_with,
        )
    print(json.dumps({
        'completed': result['completed'],
        'stopped_on_failure': result['stopped_on_failure'],
        'not_started_games': result['not_started_games'],
        'run_dir': result['run_dir'],
        'leaderboard': league_summary(args.league_dir)['leaderboard'],
    }, ensure_ascii=False, indent=2))
    return 0 if result['completed'] else 2


if __name__ == '__main__':
    multiprocessing.freeze_support()
    raise SystemExit(main())
