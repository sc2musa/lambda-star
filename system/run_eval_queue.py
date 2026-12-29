"""Run a queue of held-out evaluation batches one after another and keep a running summary.

Each queue entry is one run_policy_batch.py batch (default 10 games, 2 workers, as AGENTS.md requires);
batches never overlap, also with ablation rounds (agents/v3/sc2_slot.py). The queue file is re-read before every batch, so entries can be appended or
reordered while the queue runs. Finished batches (results.json present) are skipped, an interrupted batch
directory is renamed aside and rerun. Create <eval-dir>/STOP to stop after the current batch.

Queue entry: {"policy": "runtime/policies/adaptive-zerg-4", "difficulty": "Harder", "seed_start": 900100000,
"games": 10}; optional "game_time_limit" (game seconds, default 1200; keep one limit per eval dir) and
"game_version" (default: the default of run_policy_batch.py; keep one version per eval dir).
Results land in <eval-dir>/<policy name>/<difficulty>/s<seed_start>/.
"""
import argparse
from collections import defaultdict
import json
import math
import re
import os
from pathlib import Path
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))

from agents.v3.sc2_slot import sc2_slot  # noqa: E402
from run_policy_batch import wilson_interval  # noqa: E402

DIFFICULTY_ORDER = ('VeryEasy', 'Easy', 'Medium', 'MediumHard', 'Hard', 'Harder', 'VeryHard',
                    'CheatVision', 'CheatMoney', 'CheatInsane')


def stamp():
    return time.strftime('%Y-%m-%d %H:%M:%S')


def policy_name(policy):
    return json.loads((ROOT / policy / 'root.json').read_text(encoding='utf-8'))['name']


def batch_dir(eval_dir, entry):
    return eval_dir / policy_name(entry['policy']) / entry['difficulty'] / f"s{entry['seed_start']}"


def sign_test(better, worse):
    """Exact two-sided sign test on discordant pairs (McNemar exact); 1.0 without discordant pairs."""
    n = better + worse
    if not n:
        return 1.0
    tail = sum(math.comb(n, k) for k in range(min(better, worse) + 1)) / 2 ** n
    return round(min(1.0, 2 * tail), 4)


def paired(groups, reference):
    """Per difficulty, every policy against the reference on their common seeds (Victory=1, else 0)."""
    rows = []
    for (policy, difficulty), games in sorted(groups.items()):
        base = groups.get((reference, difficulty))
        if policy == reference or not base:
            continue
        common = sorted(set(games) & set(base))
        win = {seed: games[seed]['outcome'] == 'Victory' for seed in common}
        ref = {seed: base[seed]['outcome'] == 'Victory' for seed in common}
        better = sum(win[s] and not ref[s] for s in common)
        worse = sum(ref[s] and not win[s] for s in common)
        rows.append({'policy': policy, 'reference': reference, 'difficulty': difficulty,
                     'pairs': len(common), 'policy_wins': sum(win.values()), 'reference_wins': sum(ref.values()),
                     'policy_only_wins': better, 'reference_only_wins': worse,
                     'sign_test_p': sign_test(better, worse)})
    rows.sort(key=lambda row: (DIFFICULTY_ORDER.index(row['difficulty']), row['policy']))
    return rows


def summarize(eval_dir, reference='adaptive-zerg-4'):
    """Aggregate every finished batch per (policy, difficulty); seeds are counted once."""
    groups = defaultdict(dict)
    for results in sorted(eval_dir.glob('*/*/s*/results.json')):
        if not re.fullmatch(r's\d+', results.parent.name):
            continue  # batches moved aside (.interrupted-*, .harness-killed-*) are not results
        data = json.loads(results.read_text(encoding='utf-8'))
        key = (data['candidate_id'], data['difficulty'])
        for game in data['games']:
            groups[key][game['seed']] = game
    rows = []
    for (policy, difficulty), games in groups.items():
        outcomes = [game['outcome'] for game in games.values()]
        wins = outcomes.count('Victory')
        finished = len(outcomes)
        seconds = [game['game_seconds'] for game in games.values() if game.get('game_seconds') is not None]
        win_seconds = [game['game_seconds'] for game in games.values()
                       if game['outcome'] == 'Victory' and game.get('game_seconds') is not None]
        rows.append({
            'policy': policy, 'difficulty': difficulty, 'games': finished, 'wins': wins,
            'losses': outcomes.count('Defeat'), 'ties': outcomes.count('Tie'),
            'time_limits': outcomes.count('TimeLimit'), 'invalid': outcomes.count('Invalid'),
            'win_rate': round(wins / finished, 4) if finished else None,
            'wilson95': wilson_interval(wins, finished),
            'mean_game_seconds': round(sum(seconds) / len(seconds), 1) if seconds else None,
            'mean_victory_seconds': round(sum(win_seconds) / len(win_seconds), 1) if win_seconds else None,
            'seed_min': min(games), 'seed_max': max(games),
        })
    rows.sort(key=lambda row: (row['policy'], DIFFICULTY_ORDER.index(row['difficulty'])))
    pairs = paired(groups, reference)
    summary = {'updated': stamp(), 'note': 'Held-out seeds; TimeLimit and Invalid count as non-wins.',
               'rows': rows, 'paired_vs_reference': pairs}
    (eval_dir / 'SUMMARY.json').write_text(json.dumps(summary, indent=2) + '\n', encoding='utf-8')
    lines = ['| policy | difficulty | games | W | L | T | timeout | invalid | win rate | Wilson 95% | '
             'mean s | mean win s |', '|' + '---|' * 12]
    for row in rows:
        ci = row['wilson95']
        lines.append('| {policy} | {difficulty} | {games} | {wins} | {losses} | {ties} | {time_limits} | '
                     '{invalid} | {rate} | {ci} | {mean_game_seconds} | {mean_victory_seconds} |'.format(
                         rate='' if row['win_rate'] is None else f"{row['win_rate']:.0%}",
                         ci='' if ci is None else f'{ci[0]:.0%}-{ci[1]:.0%}', **row))
    if pairs:
        lines += ['', f'Paired against `{reference}` on common seeds (exact sign test on discordant pairs):', '',
                  '| policy | difficulty | pairs | policy W | reference W | only policy won | only reference won '
                  '| p |', '|' + '---|' * 8]
        lines += ['| {policy} | {difficulty} | {pairs} | {policy_wins} | {reference_wins} | {policy_only_wins} | '
                  '{reference_only_wins} | {sign_test_p} |'.format(**row) for row in pairs]
    (eval_dir / 'SUMMARY.md').write_text(f"Updated {summary['updated']}. {summary['note']}\n\n"
                                         + '\n'.join(lines) + '\n', encoding='utf-8')
    return rows


def run_batch(args, entry, folder, log):
    command = [sys.executable, '-B', str(ROOT / 'run_policy_batch.py'),
               '--policy', str(ROOT / entry['policy']), '--difficulty', entry['difficulty'],
               '--seed-start', str(entry['seed_start']), '--games', str(entry.get('games', 10)),
               '--workers', str(entry.get('workers', 2)), '--map', str(args.map),
               '--sc2path', str(args.sc2path), '--output-dir', str(folder)]
    if args.ai_race:
        command[-2:-2] = ['--ai-race', args.ai_race]
    if entry.get('game_time_limit'):
        command[-2:-2] = ['--game-time-limit', str(entry['game_time_limit'])]
    if entry.get('game_version'):
        command[-2:-2] = ['--game-version', entry['game_version']]
    folder.parent.mkdir(parents=True, exist_ok=True)
    with open(folder.parent / f'{folder.name}.log', 'a', encoding='utf-8') as out:
        out.write(f'[{stamp()}] {" ".join(command)}\n')
        out.flush()
        code = subprocess.call(command, cwd=ROOT, stdout=out, stderr=subprocess.STDOUT)
    log(f'finished {folder.relative_to(args.eval_dir)} exit={code}')
    return code


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--eval-dir', type=Path, default=ROOT / 'runs' / 'eval')
    parser.add_argument('--queue', type=Path, default=None, help='default: <eval-dir>/QUEUE.json')
    sc2 = os.environ.get('SC2PATH')
    parser.add_argument('--sc2path', type=Path, default=Path(sc2) if sc2 else None)
    parser.add_argument('--map', type=Path, default=None)
    parser.add_argument('--ai-race', choices=('Terran', 'Protoss'), default=None,
                        help='computer race for every batch of this eval dir (default Zerg)')
    parser.add_argument('--summary-only', action='store_true')
    parser.add_argument('--follow', action='store_true',
                        help='keep running when the queue is empty and pick up entries appended later (stop with STOP)')
    args = parser.parse_args()
    args.eval_dir = args.eval_dir.resolve()
    queue_path = (args.queue or args.eval_dir / 'QUEUE.json').resolve()
    if args.summary_only:
        for row in summarize(args.eval_dir):
            print(row)
        return
    if args.sc2path is None:
        parser.error('--sc2path or SC2PATH is required')
    if args.map is None:
        args.map = args.sc2path / 'Maps' / 'Ladder2019Season3' / 'AcropolisLE.SC2Map'

    def log(message):
        line = f'[{stamp()}] {message}'
        print(line, flush=True)
        with open(args.eval_dir / 'queue.log', 'a', encoding='utf-8') as out:
            out.write(line + '\n')

    args.eval_dir.mkdir(parents=True, exist_ok=True)
    log(f'queue start pid={os.getpid()}')
    failures = defaultdict(int)
    while True:
        if (args.eval_dir / 'STOP').exists():
            log('STOP file present; stopping before the next batch')
            break
        queue = json.loads(queue_path.read_text(encoding='utf-8'))
        pending = [(entry, batch_dir(args.eval_dir, entry)) for entry in queue
                   if not (batch_dir(args.eval_dir, entry) / 'results.json').exists()]
        pending = [(entry, folder) for entry, folder in pending if failures[str(folder)] < 2]
        if not pending:
            if not args.follow:
                log('queue empty')
                break
            # --follow: other runners (run_ablation.py) append candidates later; wait for them.
            if not getattr(args, 'idle_logged', False):
                log('queue empty; following QUEUE.json for new entries')
                args.idle_logged = True
            time.sleep(300)
            continue
        args.idle_logged = False
        entry, folder = pending[0]
        if folder.exists():
            aside = folder.with_name(f'{folder.name}.interrupted-{time.strftime("%Y%m%d-%H%M%S")}')
            try:
                folder.rename(aside)
            except PermissionError as exc:
                # A leftover game process still holds the folder (e.g. an orphaned SC2); retry later.
                failures[str(folder)] += 1
                log(f'cannot move unfinished batch aside yet ({exc}); retrying in 60 s')
                time.sleep(60)
                continue
            log(f'moved unfinished batch aside: {aside.name}')
        with sc2_slot(f'eval {folder.relative_to(args.eval_dir)}', log=log):
            if (args.eval_dir / 'STOP').exists():
                log('STOP file present; stopping before the next batch')
                break
            log(f'start {folder.relative_to(args.eval_dir)} ({len(pending)} pending)')
            code = run_batch(args, entry, folder, log)
        if code != 0 or not (folder / 'results.json').exists():
            failures[str(folder)] += 1
        summarize(args.eval_dir)
    summarize(args.eval_dir)
    log('queue stop')


if __name__ == '__main__':
    main()
