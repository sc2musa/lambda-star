"""Recompute the numbers of the paper and of the README from the per-game results in results/ and compare them (standard library only).

    python check_results.py
"""
import csv
import difflib
import math
import random
from pathlib import Path

HERE = Path(__file__).resolve().parent / 'results'
rows = lambda name: list(csv.DictReader(open(HERE / name, encoding='utf-8')))
failed = 0


def show(label, value, paper):
    global failed
    good = value == paper
    failed += not good
    print(f"{'ok  ' if good else 'DIFF'} {label}: {value}" + ('' if good else f'   (paper: {paper})'))


games = {}
for r in rows('heldout_games.csv'):
    games.setdefault((r['policy'], int(r['level']), r['map'], r['opponent']), {})[int(r['seed'])] = r
won = lambda policy, level=10, where='Acropolis', race='Zerg', seeds=None: {
    s: r['outcome'] == 'win' for s, r in games.get((policy, level, where, race), {}).items() if r['outcome'] != 'invalid' and (seeds is None or s in seeds)}


def wilson(k, n, z=1.959964):
    p, d = k / n, 1 + z * z / n
    c, h = (p + z * z / (2 * n)) / d, z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return f'{100 * (c - h):.0f}-{100 * (c + h):.0f}%'


def sign_test(a, b):
    n = a + b
    return min(1.0, 2 * sum(math.comb(n, k) for k in range(min(a, b) + 1)) / 2 ** n) if n else 1.0


def two(p):
    return f'{p + 1e-12:.2g}'  # 0.625 -> 0.63


def compare(label, new, base, level, seeds, paper, factor=1):
    a, b = won(new, level, seeds=seeds), won(base, level, seeds=seeds)
    both = [s for s in seeds if s in a and s in b]
    only_new, only_base = sum(a[s] and not b[s] for s in both), sum(b[s] and not a[s] for s in both)
    show(f'{label}, level {level}, {len(both)} seeds', (sum(a[s] for s in both), sum(b[s] for s in both), only_new, only_base, two(min(1, factor * sign_test(only_new, only_base)))), paper)


INITIAL, EARLY, MID, FINAL = 'initial', 'stage1-league1-gen5', 'stage2-run1-gen5', 'stage3-run1-gen4'
R2, FIRST, FIRST2 = 'stage3-run2-gen3', 'stage3-run1-gen1', 'stage3-run2-gen1'
S_EARLY, S_MID, S_FINAL, CROSS = 'scratch1-run2-gen5', 'scratch1-run2-gen8', 'scratch2-run2-gen8', 'crossrace-run2-gen5'
first20, fresh, all60 = range(900100000, 900100020), range(900100020, 900100060), range(900100000, 900100060)

print('Table: wins on 20 held-out seeds at levels 6-10')
for name, policy, paper in [('Initial', INITIAL, [6, 3, 1, 0, 0]), ('Early', EARLY, [19, 20, 20, 16, 1]), ('Mid', MID, [20, 20, 19, 19, 8]), ('Final', FINAL, [20] * 5),
                            ('Scratch-Early', S_EARLY, [20, 20, 20, 16, 3]), ('Scratch-Mid', S_MID, [20, 20, 20, 16, 7]), ('Scratch-Final', S_FINAL, [20, 20, 20, 19, 14])]:
    show(name, [sum(won(policy, level, seeds=first20).values()) for level in range(6, 11)], paper)
show('Initial and the rush script, wins in 100 games', [sum(sum(won(p, level, seeds=first20).values()) for level in range(6, 11)) for p in (INITIAL, 'rush-script')], [10, 15])

print('\nTable: paired comparisons (wins of both, seeds that only one wins, p)')
compare('Mid vs. Early (Holm over 2 tests)', MID, EARLY, 10, fresh, (19, 0, 19, 0, '7.6e-06'), factor=2)
compare('Final vs. Mid', FINAL, MID, 10, all60, (59, 27, 33, 1, '4.1e-09'))
compare('Final vs. Mid, unused seeds', FINAL, MID, 10, fresh, (39, 19, 21, 1, '1.1e-05'))
compare('R2 vs. Mid', R2, MID, 10, all60, (42, 27, 24, 9, '0.014'))
compare('First vs. Mid', FIRST, MID, 10, all60, (51, 27, 27, 3, '8.4e-06'))
compare('Final vs. First', FINAL, FIRST, 10, all60, (59, 51, 9, 1, '0.021'))
compare('First (R2) vs. Mid', FIRST2, MID, 10, all60, (42, 27, 23, 8, '0.011'))
compare('R2 vs. First (R2)', R2, FIRST2, 10, all60, (42, 42, 5, 5, '1'))
compare('Single vs. multi-agent', 'stage1-single1-gen2', 'stage1-multi-gen1', 6, first20, (20, 14, 6, 0, '0.031'))
compare('Single vs. multi-agent', 'stage1-single1-gen2', 'stage1-multi-gen1', 7, first20, (18, 16, 3, 1, '0.63'))
compare('Single vs. multi-agent', 'stage1-single1-gen2', 'stage1-multi-gen1', 8, first20, (18, 8, 11, 1, '0.0063'))
compare('Single vs. multi-agent', 'stage1-single1-gen2', 'stage1-multi-gen1', 9, first20, (5, 3, 4, 2, '0.69'))
show('Final, 95% interval over 60 seeds', wilson(sum(won(FINAL, seeds=all60).values()), 60), '91-100%')

compare('Scratch-Final vs. Scratch-Mid', S_FINAL, S_MID, 10, all60, (41, 19, 27, 5, '0.00011'))
compare('Scratch-Final vs. Scratch-Mid, unused seeds', S_FINAL, S_MID, 10, fresh, (27, 12, 19, 4, '0.0026'))
show('Scratch-Early, wins in 100 games at levels 6-10', sum(sum(won(S_EARLY, level, seeds=first20).values()) for level in range(6, 11)), 79)

print('\nUnseen maps (level 10, 20 seeds per map; invalid games are left out)')
maps = sorted({k[2] for k in games} - {'Acropolis', 'Mothership'})  # Mothership: a map with three start positions, tested apart
total = {}
for policy, name in ((FINAL, 'Final'), (MID, 'Mid')):
    results = [won(policy, 10, m) for m in maps]
    total[name] = (sum(sum(r.values()) for r in results), sum(map(len, results)))
    print('    ', name, ', '.join(f'{m} {sum(r.values())}/{len(r)}' for m, r in zip(maps, results)))
show('Final', total['Final'], (136, 159))
show('Mid', total['Mid'], (46, 158))
by_seed = {}  # the maps share their 20 seeds, so the interval resamples seeds
for m in maps:
    for s, win in won(FINAL, 10, m).items():
        w, n = by_seed.get(s, (0, 0))
        by_seed[s] = w + win, n + 1
rng, draws = random.Random(0), []
for _ in range(20000):
    picked = rng.choices(list(by_seed.values()), k=len(by_seed))
    draws.append(sum(w for w, _ in picked) / sum(n for _, n in picked))
draws.sort()
show('Final, interval with resampled seeds', f'{100 * draws[499]:.0f}-{100 * draws[19499]:.0f}%', '79-91%')
adjusted, largest = [], 0
tests = []
for m in maps:
    a, b = won(FINAL, 10, m), won(MID, 10, m)
    both = a.keys() & b.keys()
    tests.append(sign_test(sum(a[s] and not b[s] for s in both), sum(b[s] and not a[s] for s in both)))
for i, p in enumerate(sorted(tests)):
    largest = max(largest, min(1, (len(tests) - i) * p))
    adjusted.append(largest)
show('maps with Holm-adjusted p <= 0.016', sum(p <= 0.0165 for p in adjusted), 7)
for opening, paper in (('economic', (106, 119)), ('rush', (30, 40))):
    picked = [r['outcome'] == 'win' for m in maps for r in games[FINAL, 10, m, 'Zerg'].values() if r['opening'] == opening and r['outcome'] != 'invalid']
    show(f'Final against {opening} openings', (sum(picked), len(picked)), paper)

print('\nRushes among the 60 held-out seeds')
rush = [s for s, r in games[FINAL, 10, 'Acropolis', 'Zerg'].items() if r['opening'] == 'rush' and s in all60]
show('seeds, wins of Mid, wins of Final', (len(rush), sum(won(MID, seeds=rush).values()), sum(won(FINAL, seeds=rush).values())), (16, 4, 16))

print('\nOther races (level 10, 60 seeds)')
for race, papers in (('Terran', (12, 11, 24)), ('Protoss', (20, 40, 43))):
    show(f'Final, cross-race replicate 1 and replicate 2 against {race}', tuple(sum(won(p, 10, race=race).values()) for p in (FINAL, 'crossrace-run1-gen3', CROSS)), papers)

print('\nIndependent rewrites and rejected programs')
show('wins of the eight rewrites on 20 seeds', sorted(sum(won(f'rewrite{k}-gen1', seeds=first20).values()) for k in range(1, 9))[::7], [7, 12])
show('wins of First and First (R2)', [sum(won(p, seeds=first20).values()) for p in (FIRST, FIRST2)], [16, 15])
show('rejected first rewrites of the single agent, level 6', [sum(won(f'stage1-single{k}-gen1', 6, seeds=first20).values()) for k in (1, 2, 3)], [10, 9, 13])
show('their successors, level 6', [sum(won(f'stage1-single{k}-gen2', 6, seeds=first20).values()) for k in (1, 2, 3)], [20, 20, 20])

print('\nThe gate, applied again to the training games')
scores, blocked = {}, set()
for r in rows('training_games.csv'):
    key = r['run'], int(r['generation'])
    if r['parent_score'] and r['candidate_score']:
        scores.setdefault(key, []).append(float(r['candidate_score']) - float(r['parent_score']))
    else:
        blocked.add(key)  # an invalid game leaves its seed without a score, and the candidate cannot be promoted
checked = agree = passed = 0
for r in rows('gate_decisions.csv'):
    key = r['run'], int(r['generation'])
    if key not in scores:
        continue
    better, worse = sum(d > 0 for d in scores[key]), sum(d < 0 for d in scores[key])
    if 'league' in r['run']:  # league gate: points of 8 against the parent and against earlier policies
        parent, earlier = (float(x.split('/')[0]) for x in r['points_against_parent | earlier_policies'].split('|'))
        promote = worse == 0 and earlier >= 4 and (parent > 4 or better >= 2 and parent == 4)
    else:
        promote = better - worse >= 2 if r['run'].startswith(('stage3', 'rewrite', 'crossrace', 'scratch', 'patch5017')) else better >= 2 and worse == 0
    promote = promote and key not in blocked
    checked, agree = checked + 1, agree + (('promoted' if promote else 'rejected') == r['decision'])
    passed += promote and r['run'].startswith('rewrite')
show('decisions reproduced', (agree, checked), (checked, checked))
show('independent rewrites that pass the gate', passed, 6)

print('\nTraining games and cost of the lineage of Final')
per_run = {}
for r in rows('training_games.csv'):
    per_run.setdefault(r['run'], {}).setdefault(int(r['generation']), set()).add(r['seed'])
extra = sum(r['run'] == 'stage1-league1' for r in rows('training_games_against_earlier_policies.csv'))
count = lambda run, last: len(per_run[run][1]) + sum(len(s) for g, s in per_run[run].items() if g <= last)  # start games + candidates
stages = [count('stage1-league1', 5) + extra, count('stage2-run1', 5), count('stage3-run1', 4)]
show('games in Stages I, II, III', stages, [128, 48, 80])
show('all', sum(stages), 256)
usd = {r['run']: float(r['usd_all_sessions']) for r in rows('runs.csv')}
last = sum(float(r['usd']) for r in rows('sessions.csv') if r['run'] == 'stage3-run1' and int(r['generation']) <= 4)
show('US$ in Stages I, II, III', [round(usd['stage1-league1']), round(usd['stage2-run1']), round(last)], [47, 45, 28])
show('US$ of the 18 runs, to the nearest 10', round(sum(v for k, v in usd.items() if not k.startswith(('rewrite', 'patch5017'))) / 10) * 10, 1070)

print('\nLeague of 17 policies')
league = rows('league_games.csv')
show('games', len(league), 544)
wins = sum((r['player_1'] == FINAL and r['result'] == 'win of player 1') or (r['player_2'] == FINAL and r['result'] == 'win of player 2') for r in league)
lost = sum((r['player_1'] == FINAL and r['result'] == 'win of player 2') or (r['player_2'] == FINAL and r['result'] == 'win of player 1') for r in league)
show('Final, wins and losses', (wins, lost), (54, 10))
show('policy with the highest rating', max(rows('league_ratings.csv'), key=lambda r: int(r['rating']))['paper_name'], 'Final')

print('\nLines of Initial that are left')
code = lambda path: (HERE.parent / path / 'policy.py').read_text(encoding='utf-8').splitlines()
start = code('policies/initial')
for name, path, paper in (('first rewrite of Stage I', 'evolution/stage1-league1/gen1', 4), ('Final', 'policies/final', 5)):
    blocks = difflib.SequenceMatcher(None, start, code(path), autojunk=False).get_matching_blocks()
    show(f'% of the lines of Initial, {name}', round(100 * sum(m.size for m in blocks) / len(start)), paper)

print('\nGame version 5.0.17 (README, not in the paper)')
newer = {}
for r in rows('version_5.0.17_games.csv'):
    if r['purpose'] == 'test':
        newer.setdefault(r['policy'], {})[int(r['seed'])] = r
wins = {p: {s: r['outcome'] == 'win' for s, r in g.items()} for p, g in newer.items()}
for policy, name, paper in ((FINAL, 'Final, unchanged', (109, 120, 11, 22)), ('patch5017-run1-gen5', 'run 1', (113, 120, 18, 21)), ('patch5017-run2-gen5', 'run 2 (Final-5.0.17)', (115, 120, 19, 22))):
    early = [r['outcome'] == 'win' for r in newer[policy].values() if r['early_attack'] == 'yes']
    show(f'{name}: wins, games, wins against early attacks, early attacks', (sum(wins[policy].values()), len(wins[policy]), sum(early), len(early)), paper)
    if policy != FINAL:
        gained, dropped = sum(w and not wins[FINAL][s] for s, w in wins[policy].items()), sum(wins[FINAL][s] and not w for s, w in wins[policy].items())
        show('     seeds won only by it, only by Final, p', (gained, dropped, two(sign_test(gained, dropped))), {'run 1': (7, 3, '0.34')}.get(name, (8, 2, '0.11')))

print('\nall checked numbers agree with the paper and the README' if not failed else f'\n{failed} numbers differ')
