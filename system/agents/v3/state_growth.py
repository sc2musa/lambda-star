"""Copied into an agent INPUT; find policy state collections that grow with elapsed game time.

Replays the observations recorded in one evidence trace through a policy directory and
prints, every --every ticks, the size of each top-level state key. A key whose size keeps
rising while the unit count levels off is a leak candidate. The replayed policy's own
commands are not executed, so this checks cost and state lifecycle, not game strength.

  python -B state_growth.py --match 00-adaptive-zerg-4 --policy output
"""
import argparse
import gzip
import json
from pathlib import Path
import sys
import time


def observations(path):
    opener = gzip.open if path.name.endswith('.gz') else open
    with opener(path, 'rt', encoding='utf-8') as stream:
        try:
            for raw in stream:
                event = json.loads(raw)
                if event.get('event') != 'policy_tick':
                    continue
                # Older traces nest the observation under result.
                yield event['observation'] if 'observation' in event else event['result']['observation']
        except EOFError:
            return


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--match', required=True, help='match_id from evidence/index.json')
    parser.add_argument('--slot', default='1', choices=('1', '2'))
    parser.add_argument('--policy', required=True, help='directory with policy.py and root.json')
    parser.add_argument('--every', type=int, default=300, help='report every N ticks')
    parser.add_argument('--top', type=int, default=12)
    args = parser.parse_args()
    root = Path(__file__).resolve().parent
    sys.path.insert(0, str(root))
    from code_policy import PolicyInstance
    index = json.loads((root / 'evidence/index.json').read_text(encoding='utf-8'))
    match = next(m for m in index['matches'] if m['match_id'] == args.match)
    names = (f'policy-player-{args.slot}.jsonl.gz', f'policy-player-{args.slot}.jsonl')
    trace = root / next(f for f in match['files'] if f['path'].endswith(names))['path']
    policy = PolicyInstance.from_directory(args.policy)
    samples, ticks, spent, worst = [], 0, 0.0, 0.0
    for observation in observations(trace):
        start = time.perf_counter()
        policy.tick(observation)
        elapsed = time.perf_counter() - start
        ticks, spent, worst = ticks + 1, spent + elapsed, max(worst, elapsed)
        if ticks % args.every == 0:
            sizes = {key: len(json.dumps(value, default=repr)) for key, value in policy.state.items()}
            samples.append((observation['game_loop'], len(observation['own_units']), sizes))
    if not samples:
        print('trace too short')
        return
    print(f'ticks={ticks} mean_tick_ms={spent / ticks * 1000:.1f} worst_tick_ms={worst * 1000:.1f}')
    keys = sorted(samples[-1][2], key=samples[-1][2].get, reverse=True)[:args.top]
    print('game_loop own_units total_kb | ' + ' '.join(keys))
    for loop, units, sizes in samples:
        print(f'{loop} {units} {sum(sizes.values()) // 1024} | '
              + ' '.join(str(sizes.get(key, 0) // 1024) for key in keys))


if __name__ == '__main__':
    main()
