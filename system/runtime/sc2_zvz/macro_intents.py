"""Pre-decision diagnostics; pairwise budget conflicts are not causal attribution."""
from __future__ import annotations

from itertools import combinations

ACTION_BRANCH = {
    'build_pool': 'pool', 'train_overlord': 'supply', 'train_queen': 'queen',
    'expand': 'expansion', 'train_drone': 'worker', 'train_zerglings': 'army',
}
BRANCH_CONDITION = dict(zip(ACTION_BRANCH.values(),
                           ('needs_pool', 'can_supply', 'wants_queen', 'can_expand', 'can_worker', 'can_army')))
WORKER_RESERVE_FLOOR = 18


def evaluate_intents(s: dict, p: dict) -> tuple[dict, dict, list]:
    """Evaluate every fixed action against the SAME pre-macro observation."""
    wants = {
        'pool': s['pools'] == 0 and s['pending_pool'] == 0,
        'supply': s['supply_left'] <= 3 and s['pending_overlord'] == 0,
        'queen': s['queens'] + s['pending_queen'] < min(p['queen_cap'], s['hatcheries']),
        'expansion': s['hatcheries'] + s['pending_hatchery'] < p['hatchery_cap'],
        'worker': s['workers'] + s['pending_drone'] < p['worker_cap'],
        'army': True,
    }
    gates = {
        'pool': {'townhall': s['hatcheries'] > 0, 'worker_threshold': s['workers'] >= p['pool_at_workers']},
        'supply': {},
        'queen': {'pool_ready': s['pools_ready'] > 0,
                  'army_threshold': s['attack_started'] or s['zerglings'] >= p['queen_after_lings']},
        'expansion': {'pool_ready': s['pools_ready'] > 0,
                      'worker_threshold': s['workers'] >= p['expansion_at_workers'],
                      'bank_threshold': s['minerals'] >= p['expansion_mineral_bank']},
        'worker': {}, 'army': {'pool_ready': s['pools_ready'] > 0},
    }
    available = {key: s[key] for key in ('minerals', 'vespene', 'supply_left', 'larva', 'idle_hatcheries', 'workers')}
    reports = {}
    conditions = {}
    for branch, costs in s['costs'].items():
        deficits = {key: amount - available[key] for key, amount in costs.items()
                    if amount > 0 and amount > available[key]}
        gate_failures = [key for key, passed in gates[branch].items() if not passed]
        # Pool/queen preserve their original reservation behavior. Other branches
        # only select when their ordinary command is affordable and has a producer.
        if branch == 'pool':
            eligible = wants[branch] and not gate_failures
        elif branch == 'queen':
            eligible = (wants[branch] and not gate_failures
                        and s['idle_hatcheries'] > 0 and s['supply_left'] >= 2)
        else:
            eligible = wants[branch] and not gate_failures and not deficits and s['affordable'][branch]
        conditions[BRANCH_CONDITION[branch]] = bool(eligible)
        reports[branch] = {'wants': bool(wants[branch]), 'policy_gates_failed': gate_failures,
                           'request': costs, 'resource_deficits': deficits,
                           'individually_feasible': bool(wants[branch] and not gate_failures and not deficits
                                                        and s['affordable'][branch]),
                           'condition': bool(eligible)}
    pairs = []
    feasible = [branch for branch, report in reports.items() if report['individually_feasible']]
    for left, right in combinations(feasible, 2):
        over = {key: reports[left]['request'].get(key, 0) + reports[right]['request'].get(key, 0) - amount
                for key, amount in available.items()
                if reports[left]['request'].get(key, 0) + reports[right]['request'].get(key, 0) > 0
                and reports[left]['request'].get(key, 0) + reports[right]['request'].get(key, 0) > amount}
        if over:
            pairs.append({'branches': [left, right], 'joint_budget_deficits': over})
    # This optional structural guard never changes the six existing action
    # intents. Only a tree that explicitly references it changes its choices.
    conditions['worker_reserve_met'] = bool(
        s['workers'] + s['pending_drone'] >= min(WORKER_RESERVE_FLOOR, p['worker_cap'])
    )
    conditions['opening_army_window'] = bool(
        not s['attack_started'] and s['zerglings'] < p['attack_at_lings']
    )
    if 'pressure_context' in s:
        from .pressure_policy import evaluate_pressure_guards
        conditions.update(evaluate_pressure_guards(s))
    return conditions, reports, pairs
