"""Dynamic historical league pool with SHA-256 frozen snapshots, ratings, and win-rate matrix.

Design principles:
- Pool admission and champion promotion are strictly decoupled.
- Every pooled policy is stored as an immutable snapshot under ``<league_dir>/policies/<version_id>/``
  and verified against its frozen SHA-256 bundle identity before every match or update.
- Supports initializing either from a clean T0 seed (e.g. ``zergling-rush``) or from an existing
  evolved champion (e.g. ``adaptive-zerg-4``) with optional historical seed members.
- Ratings are a Bradley-Terry fit over all scored games (reported on the Elo scale), so they do not
  depend on the order in which games were recorded; sequential Elo did (alphabetical pair order).
"""
from __future__ import annotations

from collections import Counter
import math
from pathlib import Path
import random
import shutil

from .contracts import bundle_identity
from .storage import inside, locked, name, now, read, require, sha, write

LEAGUE_SCHEMA = 'named-agent-league-pool-v1'
INITIAL_ELO = 1000.0
OUTCOME_SCORE = {'Victory': 1.0, 'Tie': 0.5, 'Defeat': 0.0}
RATING_METHOD = ('bradley_terry_mm: maximum a posteriori Bradley-Terry strengths (Hunter 2004 MM updates) with one '
                 'virtual win and one virtual loss per member against a fixed 1000-rated anchor; reported as '
                 '1000 + 400*log10(strength). Ties count half a win for each side. Independent of game order.')
BOOTSTRAP_SAMPLES = 200
BOOTSTRAP_SEED = 20261127


def bradley_terry_ratings(member_ids, games, *, prior_games=1.0, tolerance=1e-10, max_iterations=2000):
    """``games`` holds (a, b, score_of_a). Returns {member: rating on the Elo scale}."""
    ids = list(dict.fromkeys(member_ids))
    wins = {vid: float(prior_games) for vid in ids}
    pairs = Counter()
    for a, b, score in games:
        wins[a] += score
        wins[b] += 1.0 - score
        pairs[(a, b)] += 1
        pairs[(b, a)] += 1
    opponents = {vid: [(other, count) for (left, other), count in pairs.items() if left == vid] for vid in ids}
    gamma = {vid: 1.0 for vid in ids}
    for _ in range(max_iterations):
        updated = {}
        for vid in ids:
            # Two virtual games against the anchor (strength 1) keep unbeaten/winless members finite.
            denominator = 2.0 * prior_games / (gamma[vid] + 1.0)
            denominator += sum(count / (gamma[vid] + gamma[other]) for other, count in opponents[vid])
            updated[vid] = wins[vid] / denominator
        change = max((abs(math.log(updated[v] / gamma[v])) for v in ids), default=0.0)
        gamma = updated
        if change < tolerance:
            break
    return {vid: INITIAL_ELO + 400.0 * math.log10(gamma[vid]) for vid in ids}


def _bootstrap_intervals(ids, games, samples):
    """Deterministic percentile bootstrap over games (fixed RNG seed); None when there are no games."""
    if not games or samples <= 0:
        return {vid: None for vid in ids}
    rng = random.Random(BOOTSTRAP_SEED)
    draws = {vid: [] for vid in ids}
    for _ in range(samples):
        resampled = [games[rng.randrange(len(games))] for _ in games]
        for vid, rating in bradley_terry_ratings(ids, resampled).items():
            draws[vid].append(rating)
    low, high = int(.025 * (samples - 1)), int(math.ceil(.975 * (samples - 1)))
    return {vid: [round(sorted(values)[low], 2), round(sorted(values)[high], 2)] for vid, values in draws.items()}


def _copy_policy_snapshot(source_dir, dest_dir):
    source_dir, dest_dir = Path(source_dir).resolve(), Path(dest_dir).resolve()
    identity = bundle_identity(source_dir)
    dest_dir.mkdir(parents=True, exist_ok=False)
    for filename in ('policy.py', 'root.json'):
        shutil.copyfile(source_dir / filename, dest_dir / filename)
    require(bundle_identity(dest_dir) == identity, 'Copied league policy snapshot identity mismatch')
    return identity


def compute_elo_and_matrix(member_ids, matches, *, bootstrap=0):
    """Order-independent Bradley-Terry ratings (Elo scale), optional bootstrap CIs, and the W/D/L matrix."""
    ids = list(dict.fromkeys(member_ids))
    members = set(ids)
    games = []
    stats = {vid: {'wins': 0, 'losses': 0, 'draws': 0, 'unscored': 0, 'games': 0, 'points': 0.0} for vid in ids}
    matrix = {
        a: {b: {'wins': 0, 'losses': 0, 'draws': 0, 'unscored': 0, 'games': 0, 'score_rate': None} for b in ids}
        for a in ids
    }
    for row in matches:
        players = row.get('players') or {}
        p1, p2 = players.get('1'), players.get('2')
        if p1 not in members or p2 not in members or p1 == p2:
            continue
        classification = row.get('classification')
        if classification == 'not_started':
            # A game that was never dispatched is not an observation of either policy.
            continue
        outcome = row.get('engine_outcome_by_player') or {}
        o1, o2 = outcome.get('1'), outcome.get('2')
        scored = (classification in ('normal', 'late_terminal')
                  and o1 in OUTCOME_SCORE and o2 in OUTCOME_SCORE)
        if not scored:
            stats[p1]['unscored'] += 1
            stats[p2]['unscored'] += 1
            matrix[p1][p2]['unscored'] += 1
            matrix[p2][p1]['unscored'] += 1
            continue
        s1, s2 = OUTCOME_SCORE[o1], OUTCOME_SCORE[o2]
        for player, opponent, result, score in ((p1, p2, o1, s1), (p2, p1, o2, s2)):
            stats[player]['games'] += 1
            stats[player]['points'] += score
            cell = matrix[player][opponent]
            cell['games'] += 1
            if result == 'Victory':
                stats[player]['wins'] += 1
                cell['wins'] += 1
            elif result == 'Defeat':
                stats[player]['losses'] += 1
                cell['losses'] += 1
            else:
                stats[player]['draws'] += 1
                cell['draws'] += 1
        games.append((p1, p2, s1))
    for a in ids:
        for b in ids:
            cell = matrix[a][b]
            if cell['games']:
                cell['score_rate'] = round((cell['wins'] + 0.5 * cell['draws']) / cell['games'], 4)
    ratings = {vid: round(value, 2) for vid, value in bradley_terry_ratings(ids, games).items()}
    intervals = _bootstrap_intervals(ids, games, bootstrap)
    leaderboard = sorted(
        [{'version_id': vid, 'elo': ratings[vid], **({'elo_ci95': intervals[vid]} if bootstrap else {}),
          **stats[vid]} for vid in ids],
        key=lambda item: (-item['elo'], -item['wins'], item['version_id']),
    )
    result = {'ratings': ratings, 'rating_method': RATING_METHOD, 'scored_games': len(games),
              'stats': stats, 'leaderboard': leaderboard, 'matrix': matrix}
    if bootstrap:
        result.update(rating_ci95=intervals, bootstrap={'samples': bootstrap, 'seed': BOOTSTRAP_SEED,
                                                        'unit': 'scored game', 'interval': 'percentile 2.5-97.5'})
    return result


def init_league(league_dir, seed_policy_dir, *, extra_policy_dirs=()):
    """Create a fresh versioned league pool rooted at ``seed_policy_dir`` as initial champion."""
    league_dir = Path(league_dir).resolve()
    require(not league_dir.exists(), 'Use a fresh league directory')
    seed_dir = Path(seed_policy_dir).resolve()
    seed_name = name(read(seed_dir / 'root.json')['name'])
    league_dir.mkdir(parents=True)
    (league_dir / 'policies').mkdir()
    members = {}
    ordered_dirs = [seed_dir, *[Path(p).resolve() for p in extra_policy_dirs]]
    for index, policy_dir in enumerate(ordered_dirs):
        vid = name(read(policy_dir / 'root.json')['name'])
        require(vid not in members, f'Duplicate seed policy name: {vid}')
        rel_path = f'policies/{vid}'
        identity = _copy_policy_snapshot(policy_dir, league_dir / rel_path)
        members[vid] = {
            'version_id': vid,
            'path': rel_path,
            'identity': identity,
            'role': 'champion' if index == 0 else 'historical_seed',
            'added_utc': now(),
            'parent_id': None,
            'admitted_round': None,
            'elo': INITIAL_ELO,
        }
    pool = {
        'schema': LEAGUE_SCHEMA,
        'created_utc': now(),
        'updated_utc': now(),
        'seed_champion_id': seed_name,
        'champion_id': seed_name,
        'members': members,
        'matches': [],
        'history': [{
            'event': 'init',
            'utc': now(),
            'champion_id': seed_name,
            'initial_members': list(members),
        }],
    }
    write(league_dir / 'POOL.json', pool)
    _write_elo_matrix(league_dir, pool)
    return league_dir


def _write_elo_matrix(league_dir, pool):
    summary = compute_elo_and_matrix(list(pool['members']), pool['matches'], bootstrap=BOOTSTRAP_SAMPLES)
    for vid, rating in summary['ratings'].items():
        if vid in pool['members']:
            pool['members'][vid]['elo'] = rating
    payload = {
        'schema': 'named-agent-league-elo-v1',
        'updated_utc': now(),
        'champion_id': pool['champion_id'],
        'member_count': len(pool['members']),
        'match_count': len(pool['matches']),
        **summary,
    }
    write(league_dir / 'ELO_MATRIX.json', payload, replace=True)
    return payload


def verify_league(league_dir):
    """Verify pool metadata and SHA-256 identity of every frozen member policy."""
    league_dir = Path(league_dir).resolve()
    pool = read(league_dir / 'POOL.json')
    require(pool.get('schema') == LEAGUE_SCHEMA, 'Unsupported league pool schema')
    members = pool.get('members')
    require(isinstance(members, dict) and members, 'League pool has no members')
    require(pool.get('champion_id') in members, 'League champion missing from members')
    for vid, entry in members.items():
        require(entry.get('version_id') == vid, 'League member ID mismatch')
        policy_dir = inside(league_dir, entry['path'])
        require(bundle_identity(policy_dir) == entry['identity'], f'League member {vid} changed after freeze')
    return pool


def league_summary(league_dir):
    """Compact JSON-safe summary for strategy_context.json and CLI inspection."""
    league_dir = Path(league_dir).resolve()
    pool = verify_league(league_dir)
    elo_info = compute_elo_and_matrix(list(pool['members']), pool['matches'])
    return {
        'schema': 'league-context-v1',
        # Directory name only: strategy_context.json must not carry install paths.
        'league_name': league_dir.name,
        'rating_method': elo_info['rating_method'],
        'champion_id': pool['champion_id'],
        'seed_champion_id': pool['seed_champion_id'],
        'member_count': len(pool['members']),
        'match_count': len(pool['matches']),
        'leaderboard': elo_info['leaderboard'],
    }


def select_opponents(league_dir, *, exclude=(), max_opponents=2, explicit=None):
    """Deterministically pick historical league opponents from the verified pool.

    Selection balances diversity and strength:
    1. If ``explicit`` is given, validate and return those exact members in order.
    2. Otherwise, pick up to ``max_opponents`` eligible members (excluding current
       parent/candidate), prioritizing:
       - the strongest remaining member by Elo (PFSP-like challenge),
       - the most recently added distinct member (anti-forgetting),
       - the original seed anchor (anti-regression to baseline).
    """
    league_dir = Path(league_dir).resolve()
    pool = verify_league(league_dir)
    excluded = set(exclude)
    members = pool['members']
    if explicit is not None:
        require(isinstance(explicit, list) and all(isinstance(v, str) for v in explicit),
                'league_opponents must be a list of version IDs')
        require(len(set(explicit)) == len(explicit), 'Duplicate league_opponents')
        selected = []
        for vid in explicit:
            require(vid in members, f'Unknown league opponent: {vid}')
            require(vid not in excluded, f'League opponent conflicts with parent/candidate: {vid}')
            selected.append(vid)
        return selected
    require(type(max_opponents) is int and 0 <= max_opponents <= 6, 'max_league_opponents must be 0..6')
    eligible = [vid for vid in members if vid not in excluded]
    if max_opponents == 0 or not eligible:
        return []
    if len(eligible) <= max_opponents:
        return sorted(eligible, key=lambda v: (-members[v].get('elo', INITIAL_ELO), v))
    chosen = []
    by_elo = sorted(eligible, key=lambda v: (-members[v].get('elo', INITIAL_ELO), v))
    by_recency = list(reversed(eligible))
    seed_id = pool.get('seed_champion_id')
    picks = [by_elo[0], by_recency[0]]
    if seed_id in eligible:
        picks.append(seed_id)
    picks.extend(by_elo)
    for vid in picks:
        if vid not in chosen:
            chosen.append(vid)
        if len(chosen) >= max_opponents:
            break
    return chosen


def member_descriptor(league_dir, version_id):
    """Return an absolute-path policy descriptor bound to its frozen SHA-256 identity."""
    league_dir = Path(league_dir).resolve()
    pool = verify_league(league_dir)
    require(version_id in pool['members'], f'Unknown league member: {version_id}')
    entry = pool['members'][version_id]
    policy_dir = inside(league_dir, entry['path'])
    return {
        'version_id': version_id,
        'controller': 'policy',
        'path': str(policy_dir),
        'identity': entry['identity'],
    }


def record_round_outcome(league_dir, *, candidate_dir, candidate_id, parent_id, round_dir, evaluation, match_rows):
    """Update the league pool after a completed dual-track comparison.

    Pool admission and champion promotion are recorded separately:
    - Qualified candidates (``evaluation['pool_admitted']``) are snapshotted into the pool.
    - Only promoted candidates (``evaluation['decision'] == 'select_candidate'``) become ``champion_id``.
    - Head-to-head self-play and league matches involving pooled members are appended to the Elo ledger.
    """
    league_dir = Path(league_dir).resolve()
    candidate_dir = Path(candidate_dir).resolve()
    candidate_id = name(candidate_id)
    with locked(league_dir):
        pool = verify_league(league_dir)
        promoted = evaluation.get('decision') == 'select_candidate'
        admitted = bool(evaluation.get('pool_admitted') or promoted)
        newly_admitted = False
        if admitted and candidate_id not in pool['members']:
            rel_path = f'policies/{candidate_id}'
            identity = _copy_policy_snapshot(candidate_dir, league_dir / rel_path)
            pool['members'][candidate_id] = {
                'version_id': candidate_id,
                'path': rel_path,
                'identity': identity,
                'role': 'champion' if promoted else 'member',
                'added_utc': now(),
                'parent_id': parent_id,
                'admitted_round': str(Path(round_dir).resolve()),
                'elo': INITIAL_ELO,
            }
            newly_admitted = True
        elif admitted and candidate_id in pool['members']:
            require(pool['members'][candidate_id]['identity'] == bundle_identity(candidate_dir),
                    'Existing league member identity disagrees with candidate')
        if promoted:
            prev_champ = pool['champion_id']
            if prev_champ in pool['members'] and prev_champ != candidate_id:
                if pool['members'][prev_champ].get('role') == 'champion':
                    pool['members'][prev_champ]['role'] = 'former_champion'
            pool['champion_id'] = candidate_id
            pool['members'][candidate_id]['role'] = 'champion'
        appended = 0
        existing_keys = {(m.get('round_dir'), m.get('match_id')) for m in pool['matches']}
        resolved_round = str(Path(round_dir).resolve())
        for row in match_rows:
            if row.get('kind') not in ('selfplay', 'league'):
                continue
            players = row.get('players') or {}
            if not (players.get('1') in pool['members'] and players.get('2') in pool['members']):
                continue
            if row.get('classification') == 'not_started':
                continue
            key = (resolved_round, row.get('match_id'))
            if key in existing_keys:
                continue
            pool['matches'].append({
                'round_dir': resolved_round,
                'match_id': row['match_id'],
                'kind': row['kind'],
                'seed': row['seed'],
                'players': dict(players),
                'classification': row['classification'],
                'engine_outcome_by_player': row.get('engine_outcome_by_player'),
                'recorded_utc': now(),
            })
            existing_keys.add(key)
            appended += 1
        elo_payload = _write_elo_matrix(league_dir, pool)
        receipt = {
            'event': 'round_outcome',
            'utc': now(),
            'round_dir': resolved_round,
            'parent_id': parent_id,
            'candidate_id': candidate_id,
            'pool_admitted': admitted,
            'newly_admitted': newly_admitted,
            'promoted_champion': promoted,
            'champion_id': pool['champion_id'],
            'reason': evaluation.get('reason'),
            'pool_admission_reason': evaluation.get('pool_admission_reason'),
            'appended_matches': appended,
        }
        pool['history'].append(receipt)
        pool['updated_utc'] = now()
        write(league_dir / 'POOL.json', pool, replace=True)
        return {'receipt': receipt, 'elo': elo_payload}


def record_external_matches(league_dir, match_rows, *, tag='round_robin'):
    """Append verified head-to-head league matches (e.g. Round-Robin evaluation) and recompute Elo."""
    league_dir = Path(league_dir).resolve()
    with locked(league_dir):
        pool = verify_league(league_dir)
        existing_keys = {(m.get('round_dir'), m.get('match_id')) for m in pool['matches']}
        appended = 0
        for row in match_rows:
            players = row.get('players') or {}
            if not (players.get('1') in pool['members'] and players.get('2') in pool['members']):
                continue
            if row.get('classification') == 'not_started':
                # A stopped batch leaves undispatched rows; they are not games and must not enter the ledger.
                continue
            key = (tag, row.get('match_id'))
            if key in existing_keys:
                continue
            pool['matches'].append({
                'round_dir': tag,
                'match_id': row['match_id'],
                'kind': row.get('kind', 'round_robin'),
                'seed': row['seed'],
                'players': dict(players),
                'classification': row['classification'],
                'engine_outcome_by_player': row.get('engine_outcome_by_player'),
                'recorded_utc': now(),
            })
            existing_keys.add(key)
            appended += 1
        elo_payload = _write_elo_matrix(league_dir, pool)
        pool['history'].append({
            'event': 'round_robin_recorded',
            'utc': now(),
            'tag': tag,
            'appended_matches': appended,
        })
        pool['updated_utc'] = now()
        write(league_dir / 'POOL.json', pool, replace=True)
        return elo_payload


def import_round_robins(league_dir, run_dirs):
    """Record the games of finished round-robin runs between current members (each run under its own tag).

    A run counts only if every member it shares with this league has the same frozen identity there."""
    league_dir = Path(league_dir).resolve()
    pool = verify_league(league_dir)
    appended = 0
    for run_dir in run_dirs:
        run_dir = Path(run_dir).resolve()
        identities = read(run_dir / 'PLAN.json')['identities']
        for vid, identity in identities.items():
            if vid in pool['members']:
                require(pool['members'][vid]['identity'] == identity,
                        f'{vid} in {run_dir.name} is not the league member of that name')
        before = len(verify_league(league_dir)['matches'])
        record_external_matches(league_dir, read(run_dir / 'summary.json')['runs'], tag=str(run_dir))
        appended += len(verify_league(league_dir)['matches']) - before
    return appended


def add_members(league_dir, policy_dirs):
    """Add frozen policy snapshots to an existing league (role 'member'); returns the added version IDs.

    A policy already pooled under its name is skipped if its identity matches and refused otherwise."""
    league_dir = Path(league_dir).resolve()
    added = []
    with locked(league_dir):
        pool = verify_league(league_dir)
        for policy_dir in policy_dirs:
            policy_dir = Path(policy_dir).resolve()
            vid = name(read(policy_dir / 'root.json')['name'])
            if vid in pool['members']:
                require(pool['members'][vid]['identity'] == bundle_identity(policy_dir),
                        f'{vid} is already a league member with different code')
                continue
            rel_path = f'policies/{vid}'
            identity = _copy_policy_snapshot(policy_dir, league_dir / rel_path)
            pool['members'][vid] = {'version_id': vid, 'path': rel_path, 'identity': identity, 'role': 'member',
                                    'added_utc': now(), 'parent_id': None, 'admitted_round': None,
                                    'source': str(policy_dir), 'elo': INITIAL_ELO}
            added.append(vid)
        if added:
            _write_elo_matrix(league_dir, pool)
            pool['history'].append({'event': 'members_added', 'utc': now(), 'members': added})
            pool['updated_utc'] = now()
            write(league_dir / 'POOL.json', pool, replace=True)
    return added
