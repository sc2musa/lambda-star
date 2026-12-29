"""Evaluate one SC2 code policy against the built-in computer in a Windows-compatible multiprocessing batch.

The policy is either a reviewed v3 round's admitted candidate (--round-dir) or any policy directory
(--policy runtime/policies/<name>), which is how historical snapshots are re-evaluated under one protocol.
Each seed is one deterministic game; use fresh seeds from the held-out range (agents/v3/seeds.py) for
reported results. Traces default to minimal (outcome, final state, timing) to keep large batches small.
"""
import argparse
from concurrent.futures import ProcessPoolExecutor, as_completed
import math
import multiprocessing
import os
from pathlib import Path
import sys
import traceback

ROOT = Path(__file__).resolve().parent
for entry in (str(ROOT), str(ROOT / 'runtime')):
    if entry not in sys.path:
        sys.path.insert(0, entry)

from agents.v3.contracts import RUNTIME, bundle_identity  # noqa: E402
from agents.v3.matches import verify_config  # noqa: E402
from agents.v3.pipeline import check_admission, verify_round  # noqa: E402
from agents.v3.races import check_seed_difficulties, check_seed_races, difficulty_for, race_for  # noqa: E402
from agents.v3.seeds import HELDOUT_SEED_RANGE, seed_set  # noqa: E402
from agents.v3.storage import now, read, require, sha, write  # noqa: E402
from agents.v3.validation import _check_game, _game  # noqa: E402
from sc2_zvz.common import DEFAULT_GAME_VERSION, GAME_TARGETS  # noqa: E402
from sc2_zvz.computer_opponent import AI_BUILDS, AI_RACES, DIFFICULTIES, configuration  # noqa: E402


def wilson_interval(successes, trials, z=1.959963984540054):
    """95% Wilson score interval for a binomial proportion; None without trials."""
    if not trials:
        return None
    p = successes / trials
    centre = (p + z * z / (2 * trials)) / (1 + z * z / trials)
    half = z * math.sqrt(p * (1 - p) / trials + z * z / (4 * trials * trials)) / (1 + z * z / trials)
    return [round(max(0.0, centre - half), 4), round(min(1.0, centre + half), 4)]


def scores(games, planned):
    counts = {key: 0 for key in ('Victory', 'Defeat', 'Tie', 'TimeLimit', 'Invalid')}
    for game in games:
        counts[game['outcome']] += 1
    scored = sum(counts[key] for key in ('Victory', 'Defeat', 'Tie'))
    return {
        'planned': planned, 'finished': len(games), 'scored': scored,
        'wins': counts['Victory'], 'losses': counts['Defeat'], 'draws': counts['Tie'],
        'time_limits': counts['TimeLimit'], 'invalid': counts['Invalid'],
        'win_rate': counts['Victory'] / planned if scored == planned else None,
        'scored_game_win_rate': counts['Victory'] / scored if scored else None,
        'wins_per_scheduled_game': counts['Victory'] / planned,
        # Time-limit and invalid games count as non-wins here: a conservative interval over finished games.
        'win_rate_wilson95_finished': wilson_interval(counts['Victory'], len(games)),
    }


def run_game(policy_dir, output, config, seed, identity):
    output = Path(output)
    write(output / f'worker-{seed}.json', {
        'seed': seed, 'pid': os.getpid(), 'started_utc': now(),
        'start_method': multiprocessing.get_start_method(),
    })
    row = _game(None, output, config, seed, identity, policy_dir=policy_dir)
    if config.get('seed_races') is not None:
        row['opponent_race'] = race_for(config, seed) or 'Zerg'
    if config.get('seed_difficulties') is not None:
        row['opponent_difficulty'] = difficulty_for(config, seed)
    try:
        folder = output / f'seed-{seed}'
        status, outcome = _check_game(folder, row, config, identity, config['map_sha256'])
        manifest = read(folder / 'manifest.json')
        replay = manifest['replay_verification']
        summary = folder / 'policy-summary-player-1.json'
        timing = read(summary).get('policy_tick_ms') if summary.exists() else None
        row.update(verified=True, classification=status,
                   outcome=outcome['1'] if outcome else 'TimeLimit',
                   game_seconds=replay['game_duration_seconds'],
                   replay_sha256=replay['sha256'], policy_tick_ms=timing,
                   start_desync_restarts=len(manifest.get('start_desync_restarts', [])),
                   scheduler_worker_pid=os.getpid())
    except Exception:
        row.update(verified=False, classification='invalid', outcome='Invalid',
                   verification_error=traceback.format_exc(), scheduler_worker_pid=os.getpid())
    write(output / f'verified-{seed}.json', row)
    return row


def resolve_policy(args):
    """(policy_dir, identity, policy_id, provenance) for --round-dir or --policy."""
    if args.round_dir is not None:
        rd = args.round_dir.resolve()
        verify_round(rd)
        require(read(rd / 'STATE.json')['status'] == 'READY_FOR_MATCHES', 'Candidate is not admitted')
        admission = read(rd / 'ADMISSION.json')
        check_admission(rd, admission)
        identity = bundle_identity(rd / 'admitted')
        require(identity == admission['identity'], 'Admitted policy changed')
        return rd / 'admitted', identity, admission['candidate_id'], {
            'round_dir': str(rd), 'admission_sha256': sha(rd / 'ADMISSION.json')}
    policy_dir = args.policy.resolve()
    require((policy_dir / 'policy.py').is_file() and (policy_dir / 'root.json').is_file(),
            '--policy must be a directory with policy.py and root.json')
    return policy_dir, bundle_identity(policy_dir), read(policy_dir / 'root.json')['name'], {
        'policy_dir': str(policy_dir)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument('--round-dir', type=Path, help='v3 round whose admitted candidate is evaluated')
    source.add_argument('--policy', type=Path, help='any policy directory, e.g. runtime/policies/adaptive-zerg-4')
    parser.add_argument('--output-dir', type=Path, required=True)
    parser.add_argument('--map', type=Path, required=True)
    parser.add_argument('--sc2path', type=Path, required=True)
    parser.add_argument('--games', type=int, default=10)
    parser.add_argument('--workers', type=int, default=2,
                        help='Concurrent games (default: 2); --games controls the batch size')
    parser.add_argument('--seeds', default=None,
                        help='comma-separated seeds instead of --seed-start and --games (a study whose training seeds are not consecutive)')
    parser.add_argument('--seed-start', type=int, default=None,
                        help=f'first seed; reported results should use the held-out range {HELDOUT_SEED_RANGE}')
    parser.add_argument('--difficulty', choices=DIFFICULTIES, default='Easy')
    parser.add_argument('--ai-build', choices=AI_BUILDS, default=None,
                        help='pin the computer build (default: the game chooses, as in all evolution games)')
    parser.add_argument('--ai-race', choices=AI_RACES, default=None,
                        help='computer race (default Zerg); held-out cross-race evaluation only')
    parser.add_argument('--seed-races', default=None,
                        help='comma-separated computer race per seed, in seed order (cross-race study start games)')
    parser.add_argument('--seed-difficulties', default=None,
                        help='comma-separated computer difficulty per seed, in seed order (mixed-level study start '
                             'games); --difficulty stays the nominal level of the batch')
    parser.add_argument('--game-version', choices=tuple(GAME_TARGETS), default=DEFAULT_GAME_VERSION)
    parser.add_argument('--game-time-limit', type=int, default=1200)
    parser.add_argument('--wall-timeout', type=int, default=5400)
    parser.add_argument('--trace-level', choices=('minimal', 'full'), default='minimal',
                        help='minimal keeps outcome, final state and tick timing (default); full keeps per-tick traces')
    args = parser.parse_args()
    if args.seeds is not None:
        require(args.seed_start is None, 'Use --seeds or --seed-start, not both')
        args.seeds = [int(seed) for seed in args.seeds.split(',')]
        require(len(set(args.seeds)) == len(args.seeds), 'Duplicate seeds')
        args.games, args.seed_start = len(args.seeds), min(args.seeds)
    require(args.seed_start is not None, '--seeds or --seed-start is required')
    require(all(value > 0 for value in (args.games, args.workers, args.game_time_limit,
                                      args.wall_timeout)), 'Counts and timeouts must be positive')
    require(0 <= args.seed_start and max(args.seeds or [args.seed_start + args.games - 1]) < 2**31,
            'Seeds must fit the game protocol signed 32-bit range')
    output = args.output_dir.resolve()
    require(not output.exists(), 'Use a fresh batch directory; existing games are never overwritten')
    require(args.map.is_file() and args.sc2path.is_dir(), 'Installed map and SC2 directory required')
    policy_dir, identity, policy_id, provenance = resolve_policy(args)
    seeds = args.seeds or list(range(args.seed_start, args.seed_start + args.games))
    seed_races = args.seed_races.split(',') if args.seed_races else None
    require(seed_races is None or args.ai_race is None, 'Use --seed-races or --ai-race, not both')
    if seed_races is not None:
        check_seed_races(seeds, seed_races)
    seed_difficulties = args.seed_difficulties.split(',') if args.seed_difficulties else None
    if seed_difficulties is not None:
        check_seed_difficulties(seeds, seed_difficulties)
    config = {
        'map_path': str(args.map.resolve()), 'map_sha256': sha(args.map),
        'sc2path': str(args.sc2path.resolve()), 'game_version': args.game_version,
        'difficulty': args.difficulty, 'ai_build': args.ai_build,
        **({'ai_race': args.ai_race} if args.ai_race else {}),
        'opponent': configuration(args.difficulty, args.ai_build, args.ai_race),
        'seeds': seeds, **({'seed_races': seed_races} if seed_races else {}),
        **({'seed_difficulties': seed_difficulties} if seed_difficulties else {}), 'seed_set': seed_set(seeds),
        'workers': args.workers, 'game_step': 8,
        'game_time_limit_seconds': args.game_time_limit,
        'wall_timeout_seconds': args.wall_timeout, 'trace_level': args.trace_level,
        'source_sha256': {p.relative_to(RUNTIME).as_posix(): sha(p)
                          for p in sorted((RUNTIME / 'sc2_zvz').glob('*.py'))},
        'scope': 'Single-policy batch on fixed fresh seeds; no paired promotion or automatic policy changes.',
    }
    verify_config(config)
    output.mkdir(parents=True, exist_ok=False)
    receipt = {
        'schema': 'named-agent-validation-v3', 'started_utc': now(), 'completed': False,
        'candidate_id': policy_id, 'candidate_identity': identity, **provenance,
        'config': config, 'map_sha256': config['map_sha256'], 'games': [],
        'scope': config['scope'], 'scheduler': 'ProcessPoolExecutor',
        'start_method': 'spawn', 'scheduler_sha256': sha(Path(__file__)),
        'score': scores([], args.games),
    }
    write(output / 'run.json', receipt)
    os.environ['PYTHONUTF8'] = '1'
    os.environ['PYTHONDONTWRITEBYTECODE'] = '1'
    context = multiprocessing.get_context('spawn')
    with ProcessPoolExecutor(max_workers=args.workers, mp_context=context) as pool:
        futures = {pool.submit(run_game, policy_dir, output, config, seed, identity): seed
                   for seed in config['seeds']}
        for future in as_completed(futures):
            seed = futures[future]
            try:
                row = future.result()
            except Exception:
                row = {'seed': seed, 'status': 'invalid', 'classification': 'invalid',
                       'outcome': 'Invalid', 'verified': False, 'completed': False,
                       'error': traceback.format_exc(), 'finished_utc': now()}
                write(output / f'failed-{seed}.json', row)
            receipt['games'].append(row)
            receipt['score'] = scores(receipt['games'], args.games)
            write(output / 'run.json', receipt, replace=True)
            print({'seed': seed, 'outcome': row['outcome'], **receipt['score']}, flush=True)
    verify_config(config)
    require(bundle_identity(policy_dir) == identity, 'Policy changed during batch')
    receipt.update(completed=True, finished_utc=now())
    write(output / 'run.json', receipt, replace=True)
    write(output / 'results.json', {
        'candidate_id': policy_id, 'identity': identity, **provenance,
        'difficulty': args.difficulty, 'ai_build': args.ai_build,
        **({'ai_race': args.ai_race} if args.ai_race else {}),
        **({'seed_races': seed_races} if seed_races else {}),
        **({'seed_difficulties': seed_difficulties} if seed_difficulties else {}), 'seed_set': config['seed_set'],
        'completed': True, 'run_sha256': sha(output / 'run.json'),
        'score': receipt['score'], 'games': sorted(receipt['games'], key=lambda game: game['seed']),
        'scope': config['scope'],
    })
    print({'completed': True, **receipt['score']}, flush=True)


if __name__ == '__main__':
    multiprocessing.freeze_support()
    main()
