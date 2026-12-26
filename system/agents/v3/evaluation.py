"""Conservative local parent selection from audited, paired game outcomes."""
import math

from .storage import require

# These are engineering thresholds for choosing the next edit parent, not a
# statistical claim of general strength. Freeze them before any match is run.
SELECTION_RULE = {'min_pairs': 4, 'min_improved_pairs': 2, 'max_regressed_pairs': 0,
                  'require_all_terminal': True, 'tie_action': 'retain_parent'}
DUAL_TRACK_SELECTION_RULE = {
    'mode': 'dual_track',
    'min_computer_pairs': 4,
    'max_computer_regressed_pairs': 0,
    'min_computer_improved_pairs': 2,
    'require_all_computer_terminal': True,
    'min_selfplay_games': 2,
    'require_all_selfplay_terminal': True,
    'min_league_score_rate': 0.5,
    'require_all_league_terminal': True,
    'tie_action': 'retain_parent',
    'pool_admission_decoupled': True,
}
# Pre-registered alternative: a game that reaches the game-time limit is scored as a Tie (0.5) instead of
# leaving its seed unscored. Chosen at init (--time-limit-tie) and frozen in ROUND.json; invalid games stay
# unscored either way. Rationale: censored games, not losses, decided 4 of 5 recorded selections.
TIME_LIMIT_TIE = {'time_limit_score': 0.5}
# Pre-registered alternative (Stage III, 2026-12-12): promote when improved - regressed >= 2, allowing regressed
# seeds. At a low base rate (CheatInsane, parent 1/8) the zero-regression rule rejected the best candidate of
# Stage II (3 improved, 1 regressed; 8/20 held-out vs 1/20) while promoting candidates that did not generalize.
# Chosen at init (net_improvement=True, with time_limit_tie) and frozen in ROUND.json.
NET_IMPROVEMENT = {'max_regressed_pairs': None, 'min_net_improved_pairs': 2}
SELECTION_RULES = (SELECTION_RULE, {**SELECTION_RULE, 'require_all_terminal': False, **TIME_LIMIT_TIE},
                   {**SELECTION_RULE, 'require_all_terminal': False, **TIME_LIMIT_TIE, **NET_IMPROVEMENT})
DUAL_TRACK_SELECTION_RULES = (DUAL_TRACK_SELECTION_RULE, {
    **DUAL_TRACK_SELECTION_RULE, 'require_all_computer_terminal': False, 'require_all_selfplay_terminal': False,
    'require_all_league_terminal': False, **TIME_LIMIT_TIE})


# Self-play is not deterministic per seed (a repeated request diverged within 40 s of game time), so a
# study may require more self-play games than the default 2 (one seed, both slots): an even number up to 16.
MAX_MIN_SELFPLAY_GAMES = 16


def selection_rule(mode, *, time_limit_tie=False, min_selfplay_games=None, net_improvement=False):
    if net_improvement:
        require(mode == 'computer_only' and time_limit_tie and min_selfplay_games is None,
                'net_improvement applies to computer_only selection with time_limit_tie')
        return dict(SELECTION_RULES[2])
    rules = DUAL_TRACK_SELECTION_RULES if mode == 'dual_track' else SELECTION_RULES
    rule = dict(rules[1 if time_limit_tie else 0])
    if min_selfplay_games is not None:
        require(mode == 'dual_track', 'min_selfplay_games applies to dual_track selection only')
        rule['min_selfplay_games'] = min_selfplay_games
        require(is_dual_track_rule(rule), f'min_selfplay_games must be an even number 2..{MAX_MIN_SELFPLAY_GAMES}')
    return rule


def is_dual_track_rule(rule):
    """A frozen dual-track rule, allowing only min_selfplay_games to differ from the registered values."""
    games = rule.get('min_selfplay_games')
    base = {**rule, 'min_selfplay_games': DUAL_TRACK_SELECTION_RULE['min_selfplay_games']}
    return (base in DUAL_TRACK_SELECTION_RULES and type(games) is int
            and 2 <= games <= MAX_MIN_SELFPLAY_GAMES and games % 2 == 0)


def _row_score(row, slot, time_limit_score):
    scores = {'Victory': 1.0, 'Tie': .5, 'Defeat': 0.0}
    if row.get('classification') in ('normal', 'late_terminal'):
        return scores.get((row.get('engine_outcome_by_player') or {}).get(slot))
    if row.get('classification') == 'game_time_limit' and time_limit_score is not None:
        return time_limit_score
    return None


METRIC_DEFINITIONS = {
    'peak_army_in_enemy_half': 'Maximum observed count of completed mobile Zerg combat units nearer a public enemy start than our start; tracked types are listed in army_activity. Position is not combat success.',
    'final_policy_state_bytes': 'Serialized size of the explicit policy state at the last tick; growth across a game means state is not being pruned, which slows every tick.',
    'policy_tick_ms_p95': '95th percentile wall time of one policy tree tick in milliseconds (policy code only, no SC2 or observation building); rising late-game values usually mean unpruned state or repeated linear scans. Hardware-dependent; compare paired games only.',
    'policy_tick_ms_max': 'Slowest single policy tree tick in milliseconds; same scope and caveats as policy_tick_ms_p95.',
    'rejected_intents': 'Intents the adapter dropped for the whole game because the actor was not a current own unit, a unit target was not own or strictly visible, or a point was off the map; usually stale tags kept in state.',
    **{f'policy_state_bytes_at_{second}': f'Serialized size of the explicit policy state at the first observation at/after {second}s'
       for second in (300, 600)},
    'first_twelve_army_in_enemy_half_seconds': 'First observed game time with at least twelve tracked mobile combat units in the enemy half; missing if never observed, not substituted with the game time limit.',
    **{f'{unit}_at_{second}': f'{description} at the first observation at/after {second}s; missing if the game ended earlier'
       for second in (300, 600)
       for unit, description in (
           ('ready_zerglings', 'Count of completed living Zerglings'),
           ('ready_queens', 'Count of completed living Queens'),
           ('ready_larvae', 'Count of living Larvae'),
           ('ready_drones', 'Count of completed living Drones, including burrowed Drones'),
           ('ready_townhalls', 'Count of completed Hatcheries, Lairs and Hives; home macro Hatcheries are not proof of new resource bases'),
           ('ready_extractors', 'Count of completed Extractors; completion does not prove gas mining'),
           ('completed_upgrades', 'Number of observed completed upgrade IDs; count does not measure upgrade value'),
           ('zerglings_seen', 'Distinct completed Zergling tags observed so far, including later losses'),
           ('minerals', 'Unspent mineral inventory'),
           ('vespene', 'Unspent vespene inventory; inventory does not measure gas income'),
           ('supply_blocked_seconds', 'Observed seconds with no free supply up to this time'),
           ('larva_starved_seconds', 'Observed seconds with a ready Hatchery/Lair/Hive and Pool, >=150 minerals and no Larvae up to this time'))},
}


def validate_criteria(criteria):
    require(isinstance(criteria, list) and 1 <= len(criteria) <= 3, 'Use 1..3 success_criteria')
    for item in criteria:
        require(isinstance(item, dict) and set(item) == {'metric', 'direction', 'min_delta'},
                'Each success criterion needs metric, direction, min_delta')
        require(item['metric'] in METRIC_DEFINITIONS, 'Unknown success criterion metric')
        require(item['direction'] in ('increase', 'decrease'), 'Invalid metric direction')
        require(type(item['min_delta']) in (int, float) and math.isfinite(item['min_delta'])
                and item['min_delta'] > 0, 'min_delta must be positive and finite')
    require(len({c['metric'] for c in criteria}) == len(criteria), 'Duplicate success criterion metric')


def evaluate_comparison(rows, parent_id, candidate_id, *, criteria=(), rule=None):
    """Call only after package_results has validated every execution receipt."""
    rule = dict(SELECTION_RULE if rule is None else rule)
    require(rule in SELECTION_RULES, 'Unknown frozen selection rule')
    time_limit_score = rule.get('time_limit_score')
    require(parent_id != candidate_id, 'Comparison needs distinct policies')
    if criteria:
        validate_criteria(criteria)
    pairs = {}
    for row in rows:
        require(row.get('eligible_for_selection', True) is True,
                'Diagnostic validation cannot be used for paired selection')
        version, seed = row['version_id'], row['seed']
        require(version in (parent_id, candidate_id), 'Unexpected comparison policy')
        require(type(seed) is int, 'Invalid comparison seed')
        pair = pairs.setdefault(seed, {})
        require(version not in pair, 'Duplicate policy/seed result')
        pair[version] = row
    require(pairs and all(set(pair) == {parent_id, candidate_id} for pair in pairs.values()),
            'Every seed needs one parent and one candidate game')
    scored, unscored = [], []
    for seed, pair in sorted(pairs.items()):
        values = [_row_score(pair[version], '1', time_limit_score) for version in (parent_id, candidate_id)]
        if any(value is None for value in values):
            unscored.append(seed)
        else:
            scored.append({'seed': seed, 'parent_score': values[0], 'candidate_score': values[1],
                           'delta': values[1] - values[0]})
    improved = sum(p['delta'] > 0 for p in scored)
    regressed = sum(p['delta'] < 0 for p in scored)
    if unscored:
        reason = 'incomplete_or_censored_results'
    elif len(scored) < rule['min_pairs']:
        reason = 'insufficient_pairs'
    elif rule['max_regressed_pairs'] is not None and regressed > rule['max_regressed_pairs']:
        reason = 'paired_regression'
    elif improved - regressed < rule.get('min_net_improved_pairs', 0):
        reason = 'insufficient_net_improvement'
    elif improved < rule['min_improved_pairs']:
        reason = 'insufficient_outcome_improvement'
    else:
        reason = 'paired_outcome_improvement'
    selected = candidate_id if reason == 'paired_outcome_improvement' else parent_id
    predictions = []
    for criterion in criteria:
        metric, deltas = criterion['metric'], []
        for pair in pairs.values():
            values = [((pair[v].get('diagnostics') or {}).get('metrics') or {}).get(metric)
                      for v in (parent_id, candidate_id)]
            if all(type(value) in (int, float) and math.isfinite(value) for value in values):
                deltas.append(values[1] - values[0])
        mean_delta = sum(deltas) / len(deltas) if deltas else None
        sign = 1 if criterion['direction'] == 'increase' else -1
        complete = len(deltas) == len(pairs) and len(deltas) >= rule['min_pairs'] and not unscored
        status = ('met' if sign * mean_delta >= criterion['min_delta'] else 'not_met') if complete else 'insufficient_evidence'
        predictions.append({**criterion, 'paired_observations': len(deltas), 'mean_candidate_minus_parent': mean_delta,
                            'status': status})
    return {'schema': 'paired-policy-selection-v1', 'parent_id': parent_id, 'candidate_id': candidate_id,
            'selected_parent_id': selected, 'decision': 'select_candidate' if selected == candidate_id else 'retain_parent',
            'reason': reason, 'rule': rule, 'valid_pairs': len(scored), 'unscored_seeds': unscored,
            'improved_pairs': improved, 'regressed_pairs': regressed, 'tied_pairs': len(scored)-improved-regressed,
            'scores': scored, 'prediction_results': predictions,
            'scope': 'Local next-parent choice on this fixed opponent/map batch; no statistical general-strength claim. '
                     'Mechanism metrics are diagnostic and never substitute for game outcomes.'}


def summarize_head_to_head(rows, candidate_id, *, kind='selfplay', time_limit_score=None):
    """Summarize candidate-perspective swapped-slot head-to-head games (self-play or league)."""
    score_map = {'Victory': 1.0, 'Tie': 0.5, 'Defeat': 0.0}
    counts = {'Victory': 0, 'Defeat': 0, 'Tie': 0, 'unscored': 0}
    by_opponent = {}
    games = []
    points = 0.0
    time_limit_ties = 0
    for row in rows:
        slot = row['candidate_slot']
        other_slot = '2' if slot == '1' else '1'
        opponent_id = row.get('opponent_id') or row['players'][other_slot]
        outcome = (row.get('engine_outcome_by_player') or {}).get(slot)
        scored = row.get('classification') in ('normal', 'late_terminal') and outcome in score_map
        if not scored and row.get('classification') == 'game_time_limit' and time_limit_score is not None:
            # Pre-registered tie rule; time_limit_score is 0.5 so the point value matches score_map['Tie'].
            outcome, scored = 'Tie', True
            time_limit_ties += 1
        bucket = by_opponent.setdefault(opponent_id, {'wins': 0, 'losses': 0, 'draws': 0, 'unscored': 0,
                                                      'scored_games': 0, 'points': 0.0, 'score_rate': None})
        if scored:
            counts[outcome] += 1
            pts = score_map[outcome]
            points += pts
            bucket['scored_games'] += 1
            bucket['points'] += pts
            if outcome == 'Victory':
                bucket['wins'] += 1
            elif outcome == 'Defeat':
                bucket['losses'] += 1
            else:
                bucket['draws'] += 1
        else:
            counts['unscored'] += 1
            bucket['unscored'] += 1
        games.append({'match_id': row['match_id'], 'seed': row['seed'], 'opponent_id': opponent_id,
                      'players': row['players'], 'candidate_slot': slot,
                      'classification': row.get('classification'), 'candidate_result': outcome if scored else None})
    for bucket in by_opponent.values():
        if bucket['scored_games']:
            bucket['score_rate'] = round(bucket['points'] / bucket['scored_games'], 4)
    scored_games = counts['Victory'] + counts['Defeat'] + counts['Tie']
    return {
        'schema': f'{kind}-summary-v2',
        'kind': kind,
        'candidate_id': candidate_id,
        'total_games': len(rows),
        'scored_games': scored_games,
        'wins': counts['Victory'],
        'losses': counts['Defeat'],
        'draws': counts['Tie'],
        'time_limit_ties': time_limit_ties,
        'unscored': counts['unscored'],
        'candidate_counts': counts,
        'points': points,
        'score_rate': round(points / scored_games, 4) if scored_games else None,
        'by_opponent': by_opponent,
        'games': games,
    }


def evaluate_dual_track(computer_rows, selfplay_rows, league_rows, parent_id, candidate_id, *, criteria=(), rule=None):
    """Dual-track selection: computer no-regression gate + self-play/league promotion, decoupled from pool admission.

    Solves the computer-ceiling deadlock (e.g. when parent already wins 4/4 against the built-in AI):
    - Track 1 (Computer): verifies all pairs terminate cleanly with 0 paired regressions.
    - Track 2 (Self-play vs parent): swapped-slot head-to-head determines whether candidate beats parent.
    - Track 3 (Historical league pool): guards against cyclic forgetting across pooled opponents.
    - Pool admission is decided separately from Champion promotion.
    """
    rule = dict(DUAL_TRACK_SELECTION_RULE if rule is None else rule)
    require(is_dual_track_rule(rule), 'Unknown frozen dual-track selection rule')
    time_limit_score = rule.get('time_limit_score')
    computer_rule = selection_rule('computer_only', time_limit_tie=time_limit_score is not None)
    comp = evaluate_comparison(computer_rows, parent_id, candidate_id, criteria=criteria, rule=computer_rule)
    sp = summarize_head_to_head(selfplay_rows, candidate_id, kind='selfplay', time_limit_score=time_limit_score)
    lg = summarize_head_to_head(league_rows, candidate_id, kind='league', time_limit_score=time_limit_score)

    computer_complete = not comp['unscored_seeds'] and comp['valid_pairs'] >= rule['min_computer_pairs']
    computer_gate_passed = computer_complete and comp['regressed_pairs'] <= rule['max_computer_regressed_pairs']
    computer_improved = computer_gate_passed and comp['improved_pairs'] >= rule['min_computer_improved_pairs']

    selfplay_complete = sp['unscored'] == 0 and sp['scored_games'] >= rule['min_selfplay_games']
    selfplay_improved = selfplay_complete and sp['points'] > (sp['scored_games'] / 2.0)
    selfplay_non_regressed = sp['unscored'] == 0 and (sp['scored_games'] == 0 or sp['points'] >= sp['scored_games'] / 2.0)

    league_complete = lg['unscored'] == 0
    league_gate_passed = league_complete and (lg['scored_games'] == 0 or lg['score_rate'] >= rule['min_league_score_rate'])

    if comp['unscored_seeds']:
        reason = 'computer_incomplete_or_censored'
        promoted = False
    elif comp['valid_pairs'] < rule['min_computer_pairs']:
        reason = 'computer_insufficient_pairs'
        promoted = False
    elif comp['regressed_pairs'] > rule['max_computer_regressed_pairs']:
        reason = 'computer_regression'
        promoted = False
    elif sp['unscored'] > 0:
        reason = 'selfplay_incomplete_or_censored'
        promoted = False
    elif lg['unscored'] > 0:
        reason = 'league_incomplete_or_censored'
        promoted = False
    elif not league_gate_passed:
        reason = 'league_gate_failed'
        promoted = False
    elif selfplay_improved:
        reason = 'dual_track_selfplay_and_league_promoted'
        promoted = True
    elif computer_improved and selfplay_non_regressed:
        reason = 'dual_track_computer_and_league_promoted'
        promoted = True
    elif sp['scored_games'] < rule['min_selfplay_games']:
        reason = 'insufficient_selfplay_games'
        promoted = False
    else:
        reason = 'selfplay_not_improved'
        promoted = False

    if promoted:
        pool_admitted = True
        pool_admission_reason = 'promoted_as_champion'
    elif computer_gate_passed and sp['unscored'] == 0 and lg['unscored'] == 0 and (sp['wins'] + lg['wins']) >= 1:
        pool_admitted = True
        pool_admission_reason = 'qualified_diverse_challenger'
    else:
        pool_admitted = False
        pool_admission_reason = 'did_not_meet_pool_gate'

    selected = candidate_id if promoted else parent_id
    return {
        'schema': 'dual-track-policy-selection-v1',
        'parent_id': parent_id,
        'candidate_id': candidate_id,
        'selected_parent_id': selected,
        'decision': 'select_candidate' if promoted else 'retain_parent',
        'reason': reason,
        'rule': rule,
        'computer_gate_passed': computer_gate_passed,
        'computer_improved': computer_improved,
        'selfplay_improved': selfplay_improved,
        'league_gate_passed': league_gate_passed,
        'pool_admitted': pool_admitted,
        'pool_admission_reason': pool_admission_reason,
        'valid_pairs': comp['valid_pairs'],
        'unscored_seeds': comp['unscored_seeds'],
        'improved_pairs': comp['improved_pairs'],
        'regressed_pairs': comp['regressed_pairs'],
        'tied_pairs': comp['tied_pairs'],
        'scores': comp['scores'],
        'prediction_results': comp['prediction_results'],
        'selfplay_summary': sp,
        'league_summary': lg,
        'scope': 'Dual-track next-parent and league-pool selection: computer no-regression gate plus '
                 'head-to-head self-play and historical league evaluation; pool admission is decoupled '
                 'from champion promotion. Mechanism metrics remain diagnostic only.',
    }
