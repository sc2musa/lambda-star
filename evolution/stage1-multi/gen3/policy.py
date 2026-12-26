"""stage1-multi-gen3: parent stage1-multi-gen1 plus the round-3 plan (C1-C9).

Retained from the parent: pool-first opening, scouting-gated threat branch, map-driven expansion,
Roach/Hydra/Ravager -> Hive army, launch triggers (threat-clear counter, dominance 1.5x on the 60 s
visible estimate, max_timing, stalled_home, end_game sweep), retreat/regroup, squads, CR-1/CR-2/CR-4.
New: C1 launch_inputs logging; C2 HIGH Drone-floor ledger, soft clear, gas pull, extractor cancel
(ported from stage1-multi-gen2 without its estimate/parity/army-floor code); C3 symmetric
post-hold counter, post_hold_window launch and the soft-clear rescout; C4 expansion departure
reservation and the HIGH-hold third base; C5 Pit/Hive on reservation, Cavern at 3 bases, level 3 at
Hive, pre-emptive Spire, Lair kept free of research; C6 8 extractors, mineral filler, Queen cap;
C7 concentrated home defense (M11) and the AD12 behind state; C8 Overseer escort after Lurkers.
Pure functions emit intents only. SUCCESS describes a proposal, never engine acceptance.
Geometry, timings and force weights are heuristics, not hidden engine queries.
"""
POLICY_API_VERSION = 1
UNIT_TYPES = [104, 105, 106, 89, 86, 151, 103, 116, 100, 101, 88, 97, 91, 90, 126, 110, 107, 688, 687, 129, 128, 99, 98, 94, 92, 112, 87, 138, 137, 502, 503, 114, 108, 9, 118, 117, 109, 102, 8, 111, 499, 93]
TOWNS = [86, 100, 101]
BUILDINGS = [86, 88, 89, 90, 91, 92, 93, 94, 97, 98, 99]
MOBILE = [105, 110, 107, 688, 112, 109]
GROUND_ARMY = [105, 110, 107, 688, 109]
AIR_WEAPONS = [107, 126, 112, 99, 108]
ANTI_AIR = [126, 99, 107, 108, 112]
HARMLESS = [103, 151, 106, 129, 128, 687, 113, 501, 1912, 892, 893, 12, 13, 14, 15, 16, 17]
WORKERS = [104, 116, 45, 84]
WEIGHTS = {'105': 0.5, '9': 1.5, '110': 2, '107': 2.2, '688': 3, '126': 2, '108': 2.5, '112': 2.5, '502': 6, '503': 6, '109': 7, '114': 6, '98': 4, '99': 4, '118': 2, '117': 2.2, '289': 0.5}
SUPPLY = {'105': 0.5, '110': 2, '107': 2, '688': 3, '112': 2, '109': 6}
VALUE = {'105': 25, '9': 50, '110': 100, '688': 200, '107': 150, '126': 150, '108': 200, '112': 250, '114': 550, '109': 500, '111': 250, '499': 300, '502': 300, '503': 300, '494': 175, '98': 150, '99': 125, '106': 100, '129': 150, '118': 100, '117': 150}
MORPHS = {'100': [150, 100, 0], '101': [200, 150, 0], '688': [25, 75, 1], '129': [50, 50, 0]}
MORPH_ABILITIES = [1216, 1218, 2330, 1448]
# [upgrade, producer types, research ability, minerals, gas, prior upgrade, prerequisite structure]
UPGRADES = [[2, [97], 216, 100, 100, 0, 100], [59, [90], 1192, 100, 100, 0, 89], [134, [91], 1282, 100, 100, 0, 100],
            [135, [91], 1283, 100, 100, 134, 100], [56, [90], 1189, 150, 150, 0, 89], [60, [90], 1193, 150, 150, 59, 100],
            [57, [90], 1190, 225, 225, 56, 100], [61, [90], 1194, 200, 200, 60, 101], [58, [90], 1191, 300, 300, 57, 101],
            [62, [86, 100, 101], 1223, 100, 100, 0, 100], [4, [93], 265, 150, 150, 0, 93], [88, [93], 263, 150, 150, 0, 93],
            [53, [90], 1186, 100, 100, 0, 89], [54, [90], 1187, 150, 150, 53, 100], [55, [90], 1188, 200, 200, 54, 101],
            [66, [89], 1253, 100, 100, 0, 89], [68, [92], 1312, 100, 100, 0, 92]]
DIRECTIONS = [[1, 0], [0.70710678, 0.70710678], [0, 1], [-0.70710678, 0.70710678], [-1, 0], [-0.70710678, -0.70710678], [0, -1], [0.70710678, -0.70710678]]
THREAT_RANK = {'unknown': 0, 'macro': 1, 'cleared': 1, 'medium': 2, 'high': 3}
# C9: Evolution Chamber (90) added for enemy tech staging.
TECH_SEEN_TYPES = [89, 90, 96, 97, 91, 92, 93, 94, 100, 101, 102, 504]
FOCUS_PRIORITY = [111, 499, 114, 108, 9, 503, 502, 107, 688, 126, 110]
TOWN_BUILD_SECONDS = 71
# C2 / BO12a: HIGH-threat ledger constants (ported from stage1-multi-gen2).
HIGH_DRONE_FLOOR = 18
HIGH_DRONE_HOLD = 22
HIGH_EARLY_ROACHES = 6
# Items 2-4 run before the expansion reservation (C4/E6); items 5-6 after it.
HIGH_LEDGER_FIRST = ['inject_queens', 'early_roaches', 'drone_floor']
HIGH_LEDGER_SECOND = ['spines', 'roach_floor']
# C3 / BO15: post_hold_window launch deadline and ratio (calibrate: 1.2x, 570 s).
POST_HOLD_DEADLINE = 570
POST_HOLD_RATIO = 1.2
# C6 / E10: Queen cap and inject coverage.
QUEEN_CAP = 8
QUEEN_CAP_ANTI_AIR = 10
INJECT_TOWN_CAP = 6
# C6 / E13: mineral filler minimum bank (calibrate: 400).
FILLER_MINERALS = 400
# C7 / M11: concentration trigger in enemy WEIGHTS (calibrate 12-20).
CONCENTRATE_ENEMY_WEIGHT = 16
# C8 / M12: longest launch wait for an Overseer escort.
DETECTION_WAIT_LIMIT = 90


def initial_state():
    return {'now': 0, 'previous_tick': 0, 'phase': 'opening',
            'requests': {}, 'builds': {}, 'commands': {}, 'roles': {}, 'queen_roles': {},
            'claims': {}, 'worker_idle': {}, 'worker_history': {}, 'gas_transfers': {}, 'gas_departures': {},
            'gas_targets': {}, 'gas_staffing': {}, 'gas_discrepancy': {}, 'gas_adjust_at': 0,
            'gas_imbalance_since': None, 'gas_flood': False,
            'town_memory': {}, 'bases': [], 'resources': {}, 'usable_bases': 0, 'mining_bases': 0,
            'mineral_capacity': 0, 'gas_capacity': 0, 'capacity': 0,
            'enemy_buildings': {}, 'enemy_mobile': {}, 'enemy_previous': {},
            # C3/C6: enemy combat units (weight > 0, not Queens/workers) by tag for 120 s; removed on
            # observed kill (track_casualties) and by age (record_enemy_memory).
            'enemy_army_memory': {},
            'intel': {'first_roach_at': None, 'tech': {}, 'natural_seen_at': None, 'natural_start': None,
                      'natural_visible_at': None, 'natural_absent_at': None, 'alternate_town_at': None,
                      'enemy_roaches_max': 0, 'army_seen_at': -999, 'army_value_seen': 0,
                      'enemy_in_our_half_at': -999, 'towns_destroyed': 0, 'air_at': -999,
                      'mutalisks': 0, 'broodlords': 0, 'ultras': 0, 'infestors': 0, 'lurkers_at': -999,
                      'lurkers_ever': None, 'casters_ever': None, 'mutalisks_120': 0,
                      'air_weight_120': 0, 'ground_weight_120': 0,
                      'composition': 'default', 'composition_at': -999},
            'threat': {'level': 'unknown', 'facts': {}, 'set_at': 0, 'cleared_at': None,
                       'high_workers': None, 'attack_seen': False, 'soft_cleared_at': None, 'soft_rearms': 0,
                       'cleared_from': None, 'counter_evals_done': [], 'post_hold_drones_done': False},
            # C2 (BO12a): last funded/blocked ledger item; overwritten in place.
            'high_ledger': {'item': None, 'reason': None, 'at': None, 'hold': None, 'hold_paused_until': 0,
                            'low_minerals_since': None, 'spines_skipped': False, 'stopped_at': None},
            # C2 (BO12a gas pull): toggles is a 120 s window pruned in update_gas_pull/prune_time_windows.
            'gas_pull': {'active': False, 'reason': None, 'since': 0, 'toggles': [], 'locked': False},
            # C3 (BO14): last counter evaluation inputs and decision; overwritten in place.
            'counter_eval': None,
            # C3 (SC8): one rescout task at the soft clear; set to None when it finishes or its unit dies.
            'hold_rescout': None, 'hold_rescout_result': None,
            # C6 (E13): filler Zergling pairs in 30 s buckets (pruned to 300 s) and the gas-blocked timer.
            'filler': {'lings': [], 'gas_blocked_since': None, 'last_at': None, 'last_type': None, 'lings_5min': 0},
            # C7 (M11/AD12): concentration record (None outside a concentrated defense) and the behind state.
            'defense_concentration': None,
            'behind': {'active': False, 'since': None, 'ratio': 0, 'above_since': None, 'below_since': None,
                       'forward_seen_at': -999},
            'air': False, 'heavy_air': False,
            'casts': {}, 'cast_backoff': {}, 'inject_locks': {}, 'heal_locks': {}, 'creep_connections': {},
            'tumor_spread': {}, 'bile_at': {},
            'supply_history': [], 'starved_samples': [], 'overlord_losses': [], 'supply_boost_until': 0,
            'larva_cycle': 0, 'next_transfer': 0, 'research_attempts': {}, 'milestones': {},
            'worker_samples': [], 'worker_recovery': False,
            'expansion': {'trip': None, 'sites_owned': 0, 'in_flight': 0, 'last_start_at': -999,
                          'blocker': None, 'attempts': {}, 'site_peak': {}, 'escort': None, 'desired': 1,
                          'wait_started_at': None, 'last_wait': None, 'departure_shortfall': 0},
            'army': {'mode': 'gather', 'mode_at': 0, 'reason': 'opening', 'target': None, 'launch': None,
                     'last_launch_at': -999, 'regroup_since': -999, 'bad_since': None, 'value_samples': [],
                     'front': None, 'rendezvous': None, 'counter_request': None, 'arrival_since': None,
                     'launch_inputs': None, 'post_hold_used': False, 'detection_wait_since': None,
                     'release_home': False},
            'launches': [], 'squads': {}, 'staging_since': {}, 'transit': {},
            'own_previous': {}, 'own_deaths': [], 'enemy_kills': [], 'enemy_visible_previous': {},
            'defense': {'active': False, 'started_at': None, 'last_threat_at': -999, 'enemy_lost': 0, 'own_lost': 0},
            'last_defense': None,
            'ovi_posts': {}, 'ling_scouts': {}, 'rescout': None, 'scout_losses': [],
            'site_clear': {}, 'grid': {'index': 0, 'at': 0, 'best': 999999},
            'endgame': {'entered_at': None, 'weak_since': None, 'reason': None, 'depleted_since': None,
                        'recovered_since': None, 'owned_minerals': 0, 'exited_at': None, 'exits': 0},
            'home_threat': {'active': False, 'point': None, 'enemy': 0, 'ratio': 999, 'base': None},
            'home_quiet': 999, 'home_last_threat': -999, 'pressure': False, 'early_pressure': False,
            'home_recall': False, 'home_damage': [], 'home_point': None, 'unsafe_home_at': -999,
            'structure_damage': {}, 'own_health': {}, 'obligation': None, 'ledger': None, 'blockers': {}, 'task_outcomes': {},
            'natural_wait_at': None, 'recent_biles': [], 'spacing_steps': {}, 'rescout_next_at': 0, 'squad_retry_at': 0,
            'squad_recalled': {}, 'last_squad_end': None,
            'bank_sink': False, 'worker_target': 0, 'gas_demand': 0, 'queen_target': 0, 'worker_recovery_goal': 0}


def result(state, intents):
    return {'status': 'SUCCESS', 'state': state, 'intents': intents}


# ---------------------------------------------------------------------------
# Shared utilities: per-tick lookup index, geometry, unit filters
# ---------------------------------------------------------------------------

def build_lookup(obs):
    # Leaves receive the observation dict itself; this per-tick index never enters state.
    own = {}
    by_type = {}
    for u in obs['own_units']:
        if u['tag'] > 0:
            own[u['tag']] = u
            by_type.setdefault(u['unit_type'], []).append(u)
    enemy = {}
    for e in obs['enemy_units']:
        enemy[e['tag']] = e
    table = {'own': own, 'by_type': by_type, 'enemy': enemy, 'observed_pending': {}, 'threat_points': None}
    obs['lookup'] = table
    return table


def lookup(obs):
    table = obs.get('lookup')
    if table is None:
        table = build_lookup(obs)
    return table


def units(obs, unit_type):
    return list(lookup(obs)['by_type'].get(unit_type, []))


def ready(obs, types):
    table = lookup(obs)['by_type']
    return [u for typ in types for u in table.get(typ, []) if u['build_progress'] >= 1]


def own_unit(obs, tag):
    if tag is None:
        return None
    return lookup(obs)['own'].get(tag)


def visible_enemy(obs, tag):
    return lookup(obs)['enemy'].get(tag)


def distance2(left, right):
    dx = left['x'] - right['x']
    dy = left['y'] - right['y']
    return dx * dx + dy * dy


def square_root(value):
    # Newton iteration because the policy API excludes math imports and **.
    if value <= 0:
        return 0
    estimate = max(1, value)
    for iteration in range(20):
        estimate = (estimate + value / estimate) / 2
    return estimate


def distance(left, right):
    return square_root(distance2(left, right))


def point(obs, x, y):
    return {'kind': 'point', 'x': max(1, min(obs['map']['width'] - 1, x)),
            'y': max(1, min(obs['map']['height'] - 1, y))}


def position(unit):
    return {'kind': 'point', 'x': unit['x'], 'y': unit['y']}


def target(unit):
    return {'kind': 'unit', 'tag': unit['tag']}


def toward(obs, start, end, amount, lateral):
    dx = end['x'] - start['x']
    dy = end['y'] - start['y']
    length = max(0.01, square_root(dx * dx + dy * dy))
    return point(obs, start['x'] + (amount * dx - lateral * dy) / length,
                 start['y'] + (amount * dy + lateral * dx) / length)


def nearest(rows, loc):
    return min(rows, key=lambda u: (distance2(u, loc), u.get('tag', 0))) if rows else None


def nearby(rows, loc, radius):
    return [u for u in rows if distance2(u, loc) <= radius * radius]


def center(rows, fallback):
    return {'kind': 'point', 'x': sum(u['x'] for u in rows) / len(rows),
            'y': sum(u['y'] for u in rows) / len(rows)} if rows else position(fallback)


def median_point(rows, fallback):
    if not rows:
        return position(fallback)
    xs = sorted([u['x'] for u in rows])
    ys = sorted([u['y'] for u in rows])
    return {'kind': 'point', 'x': xs[len(xs) // 2], 'y': ys[len(ys) // 2]}


def health(unit):
    return unit['health'] / max(1, unit['health_max'])


def creation(obs, typ):
    return obs['unit_data'].get(str(typ), {}).get('creation_ability_id')


def has_order(unit, ability):
    return ability is not None and any(o['ability_id'] == ability for o in unit['orders'])


def order_tags(unit):
    return [o['target']['tag'] for o in unit['orders'] if o.get('target') and o['target']['kind'] == 'unit']


def next_row(rows, tag):
    for u in rows:
        if u['tag'] == tag:
            return u
    return None


def enemy_start(obs):
    return obs['map']['enemy_starts'][0] if obs['map']['enemy_starts'] else obs['map']['center']


def in_our_half(obs, loc):
    return distance2(loc, obs['map']['start']) < distance2(loc, enemy_start(obs))


def is_morphing(unit, state):
    if unit['unit_type'] in [128, 687] or unit['build_progress'] < 1:
        return True
    for order in unit['orders']:
        if order['ability_id'] in MORPH_ABILITIES:
            return True
    req = state['requests'].get(str(unit['tag']))
    return bool(req and str(req.get('type')) in MORPHS)


def observed_pending(obs, typ):
    cache = lookup(obs)['observed_pending']
    key = str(typ)
    if key in cache:
        return cache[key]
    ability = creation(obs, typ)
    orders = 0
    if ability is not None:
        orders = sum(1 for u in obs['own_units'] if has_order(u, ability))
    cocoon = {688: 687, 129: 128}.get(typ)
    unfinished = sum(1 for u in obs['own_units'] if (u['unit_type'] == typ and u['build_progress'] < 1)
                     or u['unit_type'] == cocoon)
    value = max(obs['unit_data'].get(key, {}).get('pending', 0), orders, unfinished)
    cache[key] = value
    return value


def pending(obs, state, typ):
    ability = creation(obs, typ)
    packet = 2 if typ == 105 else 1
    provisional = 0
    for key, r in state['requests'].items():
        if r.get('type') != typ:
            continue
        actor = own_unit(obs, int(key))
        if actor is not None and not has_order(actor, ability) and actor['unit_type'] == r['source']:
            provisional += 1
    # SDK pending and actual orders/cocoons overlap; newly proposed actors do not.
    return (observed_pending(obs, typ) + provisional) * packet


def count(obs, state, typ):
    return len([u for u in ready(obs, [typ]) if not is_morphing(u, state)]) + pending(obs, state, typ)


def tech(obs, typ):
    if typ == 100:
        return bool(ready(obs, [100, 101]))
    return bool(ready(obs, [typ]))


def combat_supply(rows):
    return sum(SUPPLY.get(str(u['unit_type']), 0) for u in rows)


def unit_value(unit):
    return VALUE.get(str(unit['unit_type']), 0)


def weight(unit):
    typ = unit['unit_type']
    if typ in HARMLESS or typ in WORKERS or unit['is_structure'] and typ not in [98, 99]:
        return 0
    return WEIGHTS.get(str(typ), 3) * max(0.25, health(unit))


def attack_domains(unit):
    typ = unit['unit_type']
    if typ in [104, 45, 84, 105, 9, 110, 688, 109, 98, 114, 503, 289, 489, 7]:
        return {'ground': True, 'air': False, 'spell': False, 'uncertain': False}
    if typ in [107, 126, 108]:
        return {'ground': True, 'air': True, 'spell': False, 'uncertain': False}
    if typ in [112, 99]:
        return {'ground': False, 'air': True, 'spell': False, 'uncertain': False}
    if typ in [111, 499]:
        return {'ground': False, 'air': False, 'spell': True, 'uncertain': False}
    if typ in HARMLESS or typ in [116, 117, 118, 502] or unit['is_structure']:
        return {'ground': False, 'air': False, 'spell': False, 'uncertain': False}
    return {'ground': True, 'air': True, 'spell': False, 'uncertain': True}


def potential_harm(unit, enemy):
    domains = attack_domains(unit)
    return domains['air' if enemy['is_flying'] else 'ground'] or domains['spell']


def can_hit(unit, enemy):
    return attack_domains(unit)['air' if enemy['is_flying'] else 'ground']


def threat_points(obs, state):
    table = lookup(obs)
    if table['threat_points'] is None:
        ground = {'is_flying': False}
        now = state['now']
        rows = list(state['enemy_mobile'].values()) + [e for e in state['enemy_buildings'].values() if e['unit_type'] in [98, 99]]
        table['threat_points'] = [e for e in rows if now - e['seen'] <= 10 and potential_harm(e, ground)]
    return table['threat_points']


def safe(obs, state, loc, radius):
    for e in threat_points(obs, state):
        limit = min(radius, 3) if e['unit_type'] in WORKERS else radius
        if distance2(e, loc) < limit * limit:
            return False
    return True


def milestone(state, name, detail):
    if name not in state['milestones']:
        state['milestones'][name] = {'at': state['now'], 'detail': detail}


def operational_townhalls(obs, state):
    return [u for u in ready(obs, TOWNS) + [t for t in units(obs, 86) if t['build_progress'] < 1]
            if u['build_progress'] >= 1 or state['town_memory'].get(str(u['tag']), {}).get('operational', False)]


def expansion_sites(obs):
    table = lookup(obs)
    if 'sites' not in table:
        table['sites'] = [{'key': 'site_' + str(i), 'x': p['x'], 'y': p['y'], 'index': i}
                          for i, p in enumerate(obs['map']['expansions'])]
    return table['sites']


def natural_of(obs, home, other):
    # Natural = the entry minimizing distance(home)+distance(other) among the 3 nearest to home.
    sites = [p for p in obs['map']['expansions'] if distance2(p, home) > 4]
    near = sorted(sites, key=lambda p: (distance2(p, home), p['x'], p['y']))[:3]
    if not near:
        return {'natural': None, 'alternate': None}
    natural = min(near, key=lambda p: (distance(p, home) + distance(p, other), p['x'], p['y']))
    others = [p for p in near if distance2(p, natural) > 4]
    alternate = min(others, key=lambda p: (distance2(p, home), p['x'], p['y'])) if others else None
    return {'natural': {'x': natural['x'], 'y': natural['y']}, 'alternate': {'x': alternate['x'], 'y': alternate['y']} if alternate else None}


def enemy_natural(obs):
    # Evidence (seed 2/6/7 traces): the built-in AI's second Hatchery is the site nearest its main
    # ((144.5,58.5) / mirrored (31.5,113.5)); the plan's min(d_own+d_enemy) site is its later third.
    # Primary watch = nearest site to the enemy main; alternate = the plan's formula site.
    table = lookup(obs)
    if 'enemy_natural' not in table:
        home = enemy_start(obs)
        formula = natural_of(obs, home, obs['map']['start'])
        sites = sorted([p for p in obs['map']['expansions'] if distance2(p, home) > 4], key=lambda p: (distance2(p, home), p['x'], p['y']))
        primary = {'x': sites[0]['x'], 'y': sites[0]['y']} if sites else formula['natural']
        alternate = formula['natural']
        if primary and alternate and distance2(primary, alternate) <= 4:
            alternate = formula['alternate']
        table['enemy_natural'] = {'natural': primary, 'alternate': alternate}
    return table['enemy_natural']


def own_natural(obs):
    table = lookup(obs)
    if 'own_natural' not in table:
        table['own_natural'] = natural_of(obs, obs['map']['start'], enemy_start(obs))
    return table['own_natural']


# ---------------------------------------------------------------------------
# Spending ledger, reservations and command arbitration
# ---------------------------------------------------------------------------

def production_cost(obs, typ):
    data = obs['unit_data'].get(str(typ), {})
    if typ == 105:
        return [50, 0, 1]
    if str(typ) in MORPHS:
        cost = MORPHS[str(typ)]
        return [data.get('minerals', cost[0]), data.get('vespene', cost[1]), cost[2]]
    return [data.get('minerals', 0), data.get('vespene', 0), max(0, data.get('supply', 0))]


def emit(obs, state, out, actor, kind, payload, costs, protected):
    ledger = state['ledger']
    if not actor or actor['tag'] <= 0 or actor['tag'] in ledger['actors']:
        return False
    reserve_m = 0 if protected else ledger['reserved_minerals']
    reserve_g = 0 if protected else ledger['reserved_gas']
    reserve_s = 0 if protected else ledger.get('reserved_supply', 0)
    # Each resource is checked only when the item costs it: a gas shortfall below a gas reservation must not
    # block a mineral-only Drone/Overlord (observed deadlock in the one-base fixture).
    if (costs[0] > 0 and ledger['minerals'] - reserve_m < costs[0] or costs[1] > 0 and ledger['gas'] - reserve_g < costs[1]
            or costs[2] > 0 and ledger['supply'] - reserve_s < costs[2]):
        return False
    intent = {'kind': kind, 'unit_tag': actor['tag']}
    intent.update(payload)
    out.append(intent)
    ledger['actors'].append(actor['tag'])
    ledger['minerals'] -= costs[0]
    ledger['gas'] -= costs[1]
    ledger['supply'] -= costs[2]
    return True


def reserve_item(state, name, minerals, gas):
    ledger = state['ledger']
    if ledger['reservation'] not in [None, name]:
        return False
    now = state['now']
    previous = state.get('obligation')
    if previous and previous['purpose'] == name and now - previous['last'] <= 2:
        since = previous['since']
    else:
        since = now
    expirable = name.startswith('tech_') or name.startswith('upgrade_')
    if expirable and now - since >= 30:
        # T10: a tech reservation may hold minerals for at most 30 s, then pauses for 15 s.
        if now - since >= 45:
            since = now
        else:
            state['obligation'] = {'purpose': name, 'cost': [minerals, gas], 'since': since, 'last': now, 'expired': True}
            return False
    ledger.update(reservation=name, reserved_minerals=minerals, reserved_gas=gas)
    state['obligation'] = {'purpose': name, 'cost': [minerals, gas], 'since': since, 'last': now, 'expired': False}
    return True


def release_reservation(state):
    state['obligation'] = None
    state['ledger'].update(reservation=None, reserved_minerals=0, reserved_gas=0, reserved_supply=0)


def available_actor(state, actor):
    return actor['tag'] not in state['ledger']['actors'] and str(actor['tag']) not in state['requests']


def prerequisites(obs, typ):
    required = {105: 89, 126: 89, 110: 97, 107: 91, 112: 92, 688: 97, 109: 93,
                129: 100, 100: 89, 101: 94, 97: 89, 98: 89, 99: 89,
                91: 100, 92: 100, 94: 100, 93: 101}
    return typ not in required or tech(obs, required[typ])


def producer_types(typ):
    return {126: TOWNS, 100: [86], 101: [100], 688: [110], 129: [106]}.get(typ, [151])


def elective_morph_actor(obs, state, unit):
    # Ravager morph only from a healthy, unengaged Roach once the Roach base is large enough (plan: Roaches >12).
    role = state['roles'].get(str(unit['tag']))
    if role in ['home', 'scout', 'escort', 'squad'] or is_morphing(unit, state) or health(unit) < 0.8:
        return False
    if not safe(obs, state, unit, 15) or enemies_near(obs, state, unit, 12):
        return False
    # Morph in transit/staging is allowed when nothing is near (checked above); never while retreating or defending.
    if state['army']['mode'] in ['retreat', 'defend'] and role == 'army':
        return False
    roaches = len([u for u in ready(obs, [110]) if not is_morphing(u, state)])
    return roaches > (6 if state['air'] else 12)


def production_actor(obs, state, typ):
    actors = [u for u in ready(obs, producer_types(typ)) if available_actor(state, u) and not u['orders'] and not is_morphing(u, state)]
    if typ == 100:
        actors = [u for u in actors if nearby(ready(obs, [126]), u, 12)] or actors
    if typ in [100, 101, 129, 688]:
        actors = [u for u in actors if safe(obs, state, u, 15)]
    if typ in [129, 688]:
        actors = [u for u in actors if health(u) >= 0.8]
    if typ == 688:
        actors = [u for u in actors if elective_morph_actor(obs, state, u)]
    if typ == 129:
        actors = [u for u in actors if state['roles'].get(str(u['tag'])) not in ['scout_overlord', 'scout']] or actors
    if typ == 126 and not tech(obs, 101) and (planned_structure_count(obs, state, 94) or tech(obs, 94)):
        # C5/K7: once the Infestation Pit is planned, Queens come from other townhalls so the Lair stays free
        # for the Hive morph.
        actors = [u for u in actors if u['unit_type'] != 100]
    anchor = obs['map']['start']
    if typ == 129 and state['intel']['lurkers_ever'] is not None:
        # C8/M12: the replacement Overseer comes from the Overlord nearest the army staging point.
        anchor = staging_point(obs, state)
    actors.sort(key=lambda u: (state['roles'].get(str(u['tag'])) in ['scout', 'scout_overlord'], distance2(u, anchor), u['tag']))
    return actors[0] if actors else None


def produce(obs, state, out, typ, protected):
    if not prerequisites(obs, typ) or not creation(obs, typ):
        state['blockers']['produce_' + str(typ)] = 'missing_completed_prerequisite_or_creation'
        return False
    actor = production_actor(obs, state, typ)
    if actor is None:
        state['blockers']['produce_' + str(typ)] = 'no_idle_safe_current_producer'
        return False
    cost = production_cost(obs, typ)
    # Conservatively honor DTO supply when it exceeds the incremental morph supply (Ravager).
    if str(typ) in MORPHS and obs['unit_data'].get(str(typ), {}).get('supply', 0) > state['ledger']['supply']:
        state['blockers']['produce_' + str(typ)] = 'adapter_conservative_morph_supply'
        return False
    if emit(obs, state, out, actor, 'train', {'unit_type': typ}, cost, protected):
        state['requests'][str(actor['tag'])] = {'type': typ, 'source': actor['unit_type'], 'until': state['now'] + 3, 'at': state['now']}
        if typ == 688:
            state['roles'][str(actor['tag'])] = 'morph'
        state['task_outcomes']['train_' + str(typ)] = 'proposed'
        return True
    return False


def fund_production(obs, state, out, typ, purpose):
    actor = production_actor(obs, state, typ)
    cost = production_cost(obs, typ)
    blocked = ('missing_completed_prerequisite' if not prerequisites(obs, typ) else 'no_idle_producer' if not actor
               else 'actual_supply' if state['ledger']['supply'] < cost[2] else None)
    if blocked:
        state['blockers'][purpose] = blocked
        return False
    owned = state['ledger']['reservation'] in [None, purpose]
    if produce(obs, state, out, typ, owned):
        if state['ledger']['reservation'] == purpose:
            release_reservation(state)
        return True
    if reserve_item(state, purpose, cost[0], cost[1]):
        state['ledger']['reserved_supply'] = cost[2]
    return False


def command(obs, state, out, unit, kind, loc, emergency):
    if not available_actor(state, unit) or is_morphing(unit, state):
        return False
    previous = state['commands'].get(str(unit['tag']))
    same = previous and previous['kind'] == kind and previous['target'] == loc
    abilities = [16] if kind == 'move' else [3674, 23] if kind == 'attack' else [1183, 3666]
    if any(o['ability_id'] in abilities and o.get('target') == loc for o in unit['orders']):
        return False
    if not emergency:
        if previous and state['now'] - previous['at'] < 0.7:
            return False
        if same and not unit['is_idle'] and state['now'] - previous['at'] < 5:
            return False
    if emit(obs, state, out, unit, kind, {'target': loc}, [0, 0, 0], True):
        state['commands'][str(unit['tag'])] = {'kind': kind, 'target': loc, 'at': state['now']}
        return True
    return False


def move_near(obs, state, out, unit, loc, kind, tolerance, emergency):
    # Point orders are not reissued when the unit already stands within tolerance of the goal.
    if distance2(unit, loc) <= tolerance * tolerance and (unit['is_idle'] or kind == 'move'):
        return False
    return command(obs, state, out, unit, kind, loc, emergency)


# ---------------------------------------------------------------------------
# Construction: placement, confirmation and pruning of build records
# ---------------------------------------------------------------------------

def construction_workers(obs, state):
    building_abilities = [creation(obs, t) for t in BUILDINGS]
    busy = [r['worker'] for r in state['builds'].values() if r['status'] in ['submitted', 'ordered']]
    trip = state['expansion']['trip']
    if trip:
        busy.append(trip['worker'])
    return [u for u in ready(obs, [104]) if available_actor(state, u) and health(u) >= 0.5
            and u['tag'] not in busy and state['roles'].get(str(u['tag'])) not in ['scout', 'evacuating', 'worker_defense']
            and not any(o['ability_id'] in building_abilities + [1184, 3667] for o in u['orders'])]


def build_structure(obs, state, out, typ, loc, key, placement, preferred, protected):
    old = state['builds'].get(key)
    if old and old['status'] in ['submitted', 'ordered', 'foundation']:
        return 'in_flight'
    if old and old['status'] == 'absent' and state['now'] - old.get('failed_at', old['at']) < 5:
        return 'retry_backoff'
    if not prerequisites(obs, typ):
        return 'waiting_prerequisite'
    builders = construction_workers(obs, state)
    worker = next_row(builders, preferred) or nearest(builders, loc)
    if preferred is not None:
        chosen = own_unit(obs, preferred)
        if chosen is not None and available_actor(state, chosen) and chosen['unit_type'] == 104:
            worker = chosen
    if not worker:
        return 'waiting_builder'
    payload = {'unit_type': typ, 'target': target(loc) if typ == 88 else position(loc)}
    if typ != 88:
        payload['placement'] = placement
    if not emit(obs, state, out, worker, 'build', payload, production_cost(obs, typ), protected):
        return 'waiting_resources'
    state['roles'][str(worker['tag'])] = 'builder'
    state['claims'].pop(str(worker['tag']), None)
    state['builds'][key] = {'type': typ, 'point': position(loc), 'worker': worker['tag'],
        'existing': [u['tag'] for u in obs['own_units'] if u['unit_type'] in (TOWNS if typ == 86 else [typ])],
        'status': 'submitted', 'at': state['now'], 'attempt': old['attempt'] + 1 if old else 1,
        'failures': old.get('failures', 0) if old else 0, 'placement': placement,
        'anchor': position(worker), 'progress_at': state['now']}
    state['task_outcomes'][key] = 'proposed'
    return 'submitted'


def reconcile_builds(obs, state):
    now = state['now']
    assigned = []
    for key, rec in list(state['builds'].items()):
        family = TOWNS if rec['type'] == 86 else [rec['type']]
        prior = own_unit(obs, rec.get('tag'))
        found = prior if prior and prior['unit_type'] in family else None
        if found is None and rec['status'] in ['submitted', 'ordered', 'foundation']:
            # Exact sites confirm within 3.5; 'near' uses find_placement(max_distance 20).
            radius = 3.5 if rec['placement'] == 'exact' else 20
            real = [u for u in obs['own_units'] if u['unit_type'] in family and u['build_progress'] > 0
                    and u['tag'] not in rec['existing'] and u['tag'] not in assigned
                    and distance2(u, rec['point']) <= radius * radius]
            found = nearest(real, rec['point'])
        builder = own_unit(obs, rec['worker'])
        if found:
            assigned.append(found['tag'])
            rec.update(tag=found['tag'], actual=position(found), status='complete' if found['build_progress'] >= 1 else 'foundation')
            rec['offset'] = distance(found, rec['point'])
            if found['build_progress'] >= 1:
                rec.setdefault('completed_at', now)
        elif rec.get('tag'):
            if rec['status'] != 'lost':
                rec.update(status='lost', failed_at=now)
        elif builder and has_order(builder, creation(obs, rec['type'])):
            rec['status'] = 'ordered'
            rec.pop('no_order_since', None)
        elif rec['status'] in ['submitted', 'ordered']:
            if not builder:
                rec.update(status='absent', outcome='builder_unavailable', failed_at=now, failures=rec.get('failures', 0) + 1)
            else:
                local = distance2(builder, rec['point']) <= 16
                if local:
                    rec.setdefault('no_order_since', now)
                else:
                    rec.pop('no_order_since', None)
                if local and now - rec.get('no_order_since', now) >= 4 or now - rec['at'] >= 14:
                    rec.update(status='absent', outcome='no_effect', failed_at=now, failures=rec.get('failures', 0) + 1)
                    if state['roles'].get(str(builder['tag'])) == 'builder':
                        state['roles'][str(builder['tag'])] = 'miner'
        if builder and rec['status'] in ['submitted', 'ordered']:
            d = distance(builder, rec['point'])
            if d < rec.get('best_distance', d + 1) - 0.5:
                rec.update(best_distance=d, progress_at=now)
        rec['stalled'] = now - rec['progress_at'] >= 8 and rec['status'] in ['submitted', 'ordered']
        # Pruning: finished, lost and failed records are kept only while a reader can use them.
        live = own_unit(obs, rec.get('tag'))
        finished = rec['status'] == 'complete' and (live is None or now - rec.get('completed_at', now) >= 30)
        failed = rec['status'] in ['absent', 'lost'] and now - rec.get('failed_at', rec['at']) >= 90
        if finished or failed:
            state['builds'].pop(key)


def corridor_clear(loc, base, patches):
    for p in patches:
        dx = p['x'] - base['x']
        dy = p['y'] - base['y']
        length2 = dx * dx + dy * dy
        projection = ((loc['x'] - base['x']) * dx + (loc['y'] - base['y']) * dy) / max(0.01, length2)
        if 0 < projection < 1:
            nearest_point = {'x': base['x'] + projection * dx, 'y': base['y'] + projection * dy}
            if distance2(loc, nearest_point) < 9:
                return False
    return True


def home_placement(obs, state, base, typ, attempt):
    patches = [r for r in obs['neutral_units'] if r['mineral_contents'] > 0 or r['vespene_contents'] > 0]
    structures = [u for u in obs['own_units'] if u['is_structure']]
    choices = []
    for radius in [6, 7, 9]:
        for direction in DIRECTIONS:
            loc = point(obs, base['x'] + radius * direction[0], base['y'] + radius * direction[1])
            if any(distance2(loc, r) < 16 for r in patches) or any(distance2(loc, b) < 16 for b in structures):
                continue
            if not corridor_clear(loc, base, nearby(patches, base, 12)):
                continue
            choices.append(loc)
    choices.sort(key=lambda p: (-distance2(p, obs['map']['center']), p['x'], p['y']))
    return choices[attempt % len(choices)] if choices else toward(obs, base, obs['map']['center'], -7, 5)


def planned_structure_count(obs, state, typ):
    awaiting = sum(r['type'] == typ and r['status'] in ['submitted', 'ordered'] for r in state['builds'].values())
    return max(count(obs, state, typ), len(ready(obs, [typ])) + awaiting)


def ensure_building(obs, state, out, typ, desired, protected):
    if planned_structure_count(obs, state, typ) >= desired or not prerequisites(obs, typ):
        return False
    bases = [b for b in operational_townhalls(obs, state) if safe(obs, state, b, 20)]
    if not bases:
        return False
    bases.sort(key=lambda b: (distance2(b, obs['map']['start']), b['tag']))
    key = 'tech_' + str(typ) + '_' + str(int(count(obs, state, typ)))
    old = state['builds'].get(key)
    if old and old['status'] in ['submitted', 'ordered', 'foundation']:
        return False
    loc = home_placement(obs, state, bases[0], typ, old['attempt'] if old else 0)
    return build_structure(obs, state, out, typ, loc, key, 'near', None, protected) == 'submitted'



# ---------------------------------------------------------------------------
# World model: requests, enemy memory (SC6), intel facts, casualties
# ---------------------------------------------------------------------------

def reconcile_requests(obs, state):
    now = state['now']
    for key, rec in list(state['requests'].items()):
        actor = own_unit(obs, int(key))
        ability = rec.get('ability', creation(obs, rec.get('type')))
        acknowledged = actor and (has_order(actor, ability) or actor['unit_type'] != rec['source'])
        if acknowledged and rec.get('filler') and actor['unit_type'] != rec['source']:
            # C6/E13: a filler Zergling pair counts once its larva is observed as an egg.
            record_filler_packet(state)
        if rec.get('upgrade'):
            acknowledged = acknowledged or rec['upgrade'] in obs['upgrades']
            research = state['research_attempts'].setdefault(str(rec['upgrade']), {'failures': 0, 'retry_at': 0})
            if acknowledged:
                research.update(status='observed_order_or_upgrade', failures=0)
            elif not actor or now >= rec['until']:
                research['failures'] += 1
                research.update(status='no_effect', retry_at=now + (20 if research['failures'] >= 2 else 3))
        if acknowledged or not actor or now >= rec['until']:
            state['requests'].pop(key)
    # research_attempts is keyed by upgrade ID (bounded by UPGRADES); finished upgrades are dropped.
    for key in list(state['research_attempts'].keys()):
        if int(key) in obs['upgrades']:
            state['research_attempts'].pop(key)
    old_towns = state['town_memory']
    state['town_memory'] = {str(u['tag']): {'x': u['x'], 'y': u['y'], 'type': u['unit_type'],
        'operational': u['build_progress'] >= 1 or old_towns.get(str(u['tag']), {}).get('operational', False)}
        for u in obs['own_units'] if u['build_progress'] > 0 and u['unit_type'] in TOWNS}


def prune_tag_collections(obs, state):
    # One place per tick: every tag-keyed collection drops tags that are no longer own units.
    alive = lookup(obs)['own']
    for field in ['commands', 'roles', 'queen_roles', 'worker_idle', 'staging_since', 'transit',
                  'bile_at', 'tumor_spread', 'heal_locks', 'inject_locks', 'squad_recalled']:
        state[field] = {k: v for k, v in state[field].items() if int(k) in alive}
    for name, squad in list(state['squads'].items()):
        squad['tags'] = [t for t in squad['tags'] if t in alive]
        if not squad['tags']:
            state['squads'].pop(name)
    now = state['now']
    for key, rec in list(state['casts'].items()):
        if own_unit(obs, rec['caster']) is None or rec['status'] not in ['proposed', 'ordered'] and now - rec['at'] >= 60:
            state['casts'].pop(key)
    for key, rec in list(state['cast_backoff'].items()):
        if now - rec['until'] >= 60 and key not in state['casts']:
            state['cast_backoff'].pop(key)


def record_enemy_memory(obs, state):
    now = state['now']
    previous = state['enemy_previous']
    current_previous = {}
    for e in obs['enemy_units']:
        key = str(e['tag'])
        old = previous.get(key)
        stationary = old['stationary_since'] if old and distance2(e, old) < 1 else now
        row = {'tag': e['tag'], 'unit_type': e['unit_type'], 'x': e['x'], 'y': e['y'], 'health': e['health'],
               'health_max': e['health_max'], 'is_flying': e['is_flying'], 'is_structure': e['is_structure'],
               'build_progress': e['build_progress'], 'seen': now, 'stationary_since': stationary}
        if e['is_structure']:
            state['enemy_buildings'][key] = row
        else:
            state['enemy_mobile'][key] = row
            if weight(e) > 0 and e['unit_type'] != 126 and e['unit_type'] not in WORKERS:
                state['enemy_army_memory'][key] = {'unit_type': e['unit_type'], 'weight': weight(e),
                                                   'is_flying': e['is_flying'], 'x': e['x'], 'y': e['y'], 'seen': now}
        current_previous[key] = row
    # enemy_previous holds only currently visible rows (stationary detection for bile).
    state['enemy_previous'] = current_previous
    # SC6: mobile memory decays after 60 s.
    state['enemy_mobile'] = {k: e for k, e in state['enemy_mobile'].items() if now - e['seen'] <= 60}
    # C3/C6: the symmetric/anti-air memory decays after 120 s (kills are removed in track_casualties).
    state['enemy_army_memory'] = {k: e for k, e in state['enemy_army_memory'].items() if now - e['seen'] <= 120}
    # SC6: a remembered structure is removed when its area is observed (own unit within 6) without it for >=5 s.
    observers = [u for u in obs['own_units'] if not u['is_structure'] or u['unit_type'] in TOWNS]
    for key, row in list(state['enemy_buildings'].items()):
        if row['seen'] == now:
            row.pop('absent_since', None)
            continue
        watched = any(distance2(u, row) <= 36 for u in observers)
        if watched:
            row.setdefault('absent_since', now)
            if now - row['absent_since'] >= 5:
                state['enemy_buildings'].pop(key)
                if row['unit_type'] in TOWNS:
                    state['intel']['towns_destroyed'] += 1
                    milestone(state, 'first_enemy_town_gone', {'x': row['x'], 'y': row['y']})
        else:
            row.pop('absent_since', None)


def update_intel(obs, state):
    now = state['now']
    intel = state['intel']
    natural = enemy_natural(obs)['natural']
    alternate = enemy_natural(obs)['alternate']
    estart = enemy_start(obs)
    for e in obs['enemy_units']:
        typ = e['unit_type']
        if typ == 110 and intel['first_roach_at'] is None:
            intel['first_roach_at'] = now
        if typ in TECH_SEEN_TYPES and str(typ) not in intel['tech']:
            intel['tech'][str(typ)] = now
        if typ in [108, 114]:
            intel['air_at'] = now
        if typ in [502, 503, 504]:
            intel['lurkers_at'] = now
            # C8: the first Lurker/Lurker Den sighting arms the Overseer escort rule for the rest of the game.
            if intel['lurkers_ever'] is None:
                intel['lurkers_ever'] = now
        if typ in [111, 499] and intel['casters_ever'] is None:
            # C5/C8 (AD11): first Infestor/Viper sighting.
            intel['casters_ever'] = now
        if typ in TOWNS and natural and distance2(e, natural) <= 36:
            if intel['natural_seen_at'] is None:
                intel['natural_seen_at'] = now
                intel['natural_start'] = now - e['build_progress'] * TOWN_BUILD_SECONDS if e['build_progress'] < 1 else now - TOWN_BUILD_SECONDS
        if typ in TOWNS and alternate and distance2(e, alternate) <= 36 and intel['alternate_town_at'] is None:
            intel['alternate_town_at'] = now
    if natural:
        watchers = [u for u in obs['own_units'] if not u['is_structure'] and distance2(u, natural) <= (100 if u['is_flying'] else 49)]
        if watchers:
            intel['natural_visible_at'] = now
            present = any(e['unit_type'] in TOWNS and distance2(e, natural) <= 36 for e in obs['enemy_units'])
            if not present and intel['natural_seen_at'] is None:
                intel['natural_absent_at'] = now
    recent = [e for e in state['enemy_mobile'].values() if now - e['seen'] <= 30]
    army = [e for e in state['enemy_mobile'].values() if weight(e) > 0 and now - e['seen'] <= 60]
    intel['roach_count'] = sum(e['unit_type'] == 110 for e in recent)
    intel['enemy_roaches_max'] = max(intel['enemy_roaches_max'], intel['roach_count'])
    intel['ling_count'] = sum(e['unit_type'] == 105 for e in recent)
    intel['mutalisks'] = sum(e['unit_type'] == 108 for e in recent)
    intel['broodlords'] = sum(e['unit_type'] == 114 for e in recent)
    intel['ultras'] = sum(e['unit_type'] == 109 for e in recent)
    intel['infestors'] = sum(e['unit_type'] in [111, 499] for e in recent)
    # C6 (E10/E13): Mutalisks and the air/ground weight split over the 120 s army memory.
    memory = list(state['enemy_army_memory'].values())
    intel['mutalisks_120'] = sum(e['unit_type'] == 108 for e in memory)
    intel['air_weight_120'] = sum(e['weight'] for e in memory if e['is_flying'])
    intel['ground_weight_120'] = sum(e['weight'] for e in memory if not e['is_flying'])
    visible_army = [e for e in obs['enemy_units'] if weight(e) > 0 and not e['is_structure']]
    intel['visible_far_army'] = sum(1 for e in visible_army if distance2(e, estart) > 2025)
    if visible_army:
        intel['army_seen_at'] = now
    intel['army_value_seen'] = sum(weight(e) for e in army)
    if intel['army_value_seen'] > 0:
        intel['army_value_last'] = intel['army_value_seen']
    if sum(weight(e) for e in visible_army if in_our_half(obs, e)) >= 4:
        intel['enemy_in_our_half_at'] = now
    # Air flags (retain parent semantics: air seen within 120 s, heavy air on Brood Lords).
    state['air'] = now - intel['air_at'] <= 120 or '92' in intel['tech'] and now - intel['tech']['92'] <= 240
    if intel['broodlords'] >= 1 or '102' in intel['tech']:
        state['heavy_air'] = True
        intel['heavy_at'] = now
    elif now - intel.get('heavy_at', -999) >= 120:
        state['heavy_air'] = False
    # A7: composition flag from units seen in the last 60 s, recomputed with a 30 s dwell.
    ground = sum(weight(e) for e in army if not e['is_flying'])
    swarm = sum(weight(e) for e in army if e['unit_type'] in [9, 105])
    wanted = 'air' if state['air'] else 'swarm' if ground and swarm >= ground / 2 else 'ranged' if ground else 'default'
    if intel['ultras'] >= 1 and not state['air']:
        wanted = 'ultra'
    if wanted != intel['composition'] and (wanted == 'air' or now - intel['composition_at'] >= 30):
        intel['composition'] = wanted
        intel['composition_at'] = now


def track_casualties(obs, state):
    # Own deaths: army/Queen/Overlord tags that vanished (tags persist through morphs).
    now = state['now']
    alive = lookup(obs)['own']
    previous = state['own_previous']
    for key, row in previous.items():
        if int(key) not in alive:
            state['own_deaths'].append({'at': now, 'value': row['value'], 'x': row['x'], 'y': row['y'], 'type': row['type']})
            if row['type'] == 106:
                state['overlord_losses'].append(now)
            if row['role'] == 'scout':
                state['scout_losses'].append(now)
    state['own_previous'] = {str(u['tag']): {'type': u['unit_type'], 'value': unit_value(u), 'x': u['x'], 'y': u['y'],
                                             'role': state['roles'].get(str(u['tag']))}
                             for u in obs['own_units'] if u['unit_type'] in list(MOBILE) + [126, 106, 129] and u['build_progress'] >= 1}
    # Enemy losses: a visible fighting unit near our units vanished while its spot is still watched.
    watchers = [u for u in obs['own_units'] if not u['is_structure'] or u['unit_type'] in [98, 99] + list(TOWNS)]
    visible = lookup(obs)['enemy']
    for key, row in state['enemy_visible_previous'].items():
        if int(key) in visible:
            continue
        if any(distance2(u, row) <= 25 for u in watchers):
            state['enemy_kills'].append({'at': now, 'value': row['value'], 'x': row['x'], 'y': row['y']})
            state['enemy_mobile'].pop(key, None)
            state['enemy_army_memory'].pop(key, None)
    state['enemy_visible_previous'] = {str(e['tag']): {'x': e['x'], 'y': e['y'], 'value': VALUE.get(str(e['unit_type']), 50)}
                                       for e in obs['enemy_units'] if not e['is_structure'] and weight(e) > 0
                                       and any(distance2(u, e) <= 225 for u in watchers)}
    # Windows are time-bounded: 60 s of casualties, 30 s of Overlord/scout losses.
    state['own_deaths'] = [d for d in state['own_deaths'] if now - d['at'] <= 60]
    state['enemy_kills'] = [d for d in state['enemy_kills'] if now - d['at'] <= 60]
    state['overlord_losses'] = [t for t in state['overlord_losses'] if now - t <= 30]
    state['scout_losses'] = [t for t in state['scout_losses'] if now - t <= 60]


def losses_near(rows, loc, radius, since):
    return sum(d['value'] for d in rows if d['at'] >= since and (loc is None or distance2(d, loc) <= radius * radius))


def record_damage(obs, state):
    damage = []
    old = state['structure_damage']
    current = {}
    previous = state.get('own_health', {})
    health_now = {}
    for u in obs['own_units']:
        key = str(u['tag'])
        prior = previous.get(key)
        if prior is not None and prior['type'] == u['unit_type'] and prior['max'] == u['health_max'] and prior['hp'] - u['health'] > 2:
            if u['unit_type'] in WORKERS or u['is_structure']:
                damage.append(position(u))
        if u['is_structure']:
            rec = old.get(key)
            if not rec or u['health'] >= rec['health']:
                rec = {'at': state['now'], 'health': u['health']}
            current[key] = rec
        if u['unit_type'] in WORKERS or u['is_structure']:
            health_now[key] = {'type': u['unit_type'], 'max': u['health_max'], 'hp': u['health']}
    # Both maps are rebuilt from current units each tick, so dead tags never persist.
    state['structure_damage'] = current
    state['own_health'] = health_now
    state['home_damage'] = damage


# ---------------------------------------------------------------------------
# Threat model (C1): AD1-AD3 / SC7 facts with escalation-only before 4:30
# ---------------------------------------------------------------------------

def threat_facts(obs, state):
    now = state['now']
    intel = state['intel']
    high = []
    medium = []
    macro = False
    if intel['first_roach_at'] is not None and intel['first_roach_at'] <= 235:
        high.append('enemy_roach_by_3_55')
    if now >= 165 and intel['natural_seen_at'] is None and intel['natural_absent_at'] is not None \
            and intel['natural_absent_at'] >= 165 and intel['alternate_town_at'] is None:
        high.append('one_base_confirmed')
    if now < 360 and intel.get('visible_far_army', 0) >= 6:
        high.append('six_army_units_left_enemy_base')
    own_nat = own_natural(obs)['natural']
    if now < 360 and own_nat and sum(1 for e in obs['enemy_units'] if weight(e) > 0 and not e['is_structure']
                                     and distance2(e, own_nat) <= 1600) >= 4:
        high.append('four_army_units_near_our_natural')
    if intel['natural_absent_at'] is not None and intel['natural_absent_at'] >= 120:
        medium.append('enemy_natural_absent_after_2_00')
    if intel['natural_start'] is not None and intel['natural_start'] >= 130:
        medium.append('enemy_natural_started_after_2_10')
    if '97' in intel['tech'] and intel['tech']['97'] < 165:
        medium.append('roach_warren_before_2_45')
    if '96' in intel['tech'] and intel['tech']['96'] < 240:
        medium.append('baneling_nest_before_4_00')
    if now < 210 and intel.get('ling_count', 0) >= 10:
        medium.append('ten_zerglings_before_3_30')
    if now >= 165 and intel['natural_visible_at'] is None:
        medium.append('no_scouting_information_by_2_45')
    if intel['natural_start'] is not None and intel['natural_start'] <= 120:
        macro = True
    return {'high': high, 'medium': medium, 'macro': macro}


def set_threat_level(state, level, facts):
    threat = state['threat']
    if threat['level'] != level:
        threat.update(level=level, set_at=state['now'])
        milestone(state, 'threat_' + level, list(facts))
    for name in facts:
        threat['facts'].setdefault(name, state['now'])


def update_threat_level(obs, state):
    now = state['now']
    threat = state['threat']
    level = threat['level']
    # 'cleared' (after a HIGH episode) is terminal. A cleared MEDIUM returns to 'macro' (CR-2), so the
    # AD1 backup facts (six units left the enemy base / four near our natural, both before 6:00)
    # can still escalate to HIGH.
    if level == 'cleared' or now > 600 and level not in ['medium', 'high']:
        return
    facts = threat_facts(obs, state)
    if now < 390:
        if facts['high'] and THREAT_RANK[level] < 3 and (now < 270 or 'six_army_units_left_enemy_base' in facts['high']
                                                          or 'four_army_units_near_our_natural' in facts['high'] or level == 'medium'):
            set_threat_level(state, 'high', facts['high'])
            threat['high_workers'] = effective_workers(obs, state, False)
        elif facts['medium'] and THREAT_RANK[level] < 2 and now < 270:
            set_threat_level(state, 'medium', facts['medium'])
        elif facts['macro'] and level == 'unknown':
            set_threat_level(state, 'macro', ['enemy_natural_started_by_2_00'])
    if state['defense']['active'] and threat['level'] in ['medium', 'high']:
        threat['attack_seen'] = True
    level = threat['level']
    if level == 'high':
        update_soft_clear(obs, state)
    if level == 'medium' and now >= 270:
        clear_medium_threat(state, 'medium_cleared_at_4_30_without_high_fact')
    elif level == 'high':
        last = state['last_defense']
        repelled = (threat['attack_seen'] and last is not None and last['ended_at'] >= threat['set_at']
                    and last['enemy_lost'] >= last['own_lost'] and now - state['intel']['enemy_in_our_half_at'] >= 30
                    and not state['defense']['active'])
        quiet = (now >= 390 and not threat['attack_seen'] and count(obs, state, 110) >= 8
                 and state['intel']['natural_seen_at'] is not None)
        # Implementation fallback (plan leaves it open): 8:00 with no enemy army in our half for 60 s.
        stale = now >= 480 and now - state['intel']['enemy_in_our_half_at'] >= 60 and not state['defense']['active']
        if repelled or quiet or stale:
            clear_threat(obs, state, 'attack_repelled' if repelled else 'no_attack_by_6_30' if quiet else 'no_attack_by_8_00')


def clear_medium_threat(state, reason):
    # AD2: "Clear to macro at 4:30 if no HIGH fact". Not terminal: update_threat_level keeps evaluating
    # the AD1 facts while the level is 'macro'. cleared_at drives the BO12 post-clear Drone priority.
    threat = state['threat']
    threat.update(level='macro', set_at=state['now'], cleared_at=state['now'], clear_reason=reason)
    milestone(state, 'threat_medium_cleared_to_macro', {'reason': reason})


def clear_threat(obs, state, reason):
    threat = state['threat']
    was = threat['level']
    threat.update(level='cleared', cleared_at=state['now'], clear_reason=reason, cleared_from=was)
    milestone(state, 'threat_cleared', {'from': was, 'reason': reason})
    if was == 'high':
        # C3/BO14: the parent's asymmetric 1.3x test is replaced by the symmetric evaluation.
        evaluate_post_hold_counter(obs, state, 'hard_clear_' + reason)


def threat_active(state):
    return state['threat']['level'] in ['medium', 'high']


# ---------------------------------------------------------------------------
# C2 / BO12a-BO12b: HIGH ledger state, soft clear and the Drone floor helpers
# ---------------------------------------------------------------------------

def high_ledger_active(state):
    # BO12a: the HIGH spending ledger runs from the HIGH classification until the soft clear.
    threat = state['threat']
    return threat['level'] == 'high' and threat.get('soft_cleared_at') is None


def high_soft_cleared(state):
    threat = state['threat']
    return threat['level'] == 'high' and threat.get('soft_cleared_at') is not None


def update_soft_clear(obs, state):
    # BO12b: soft clear after a finished defense episode with the natural alive and no enemy army weight >= 4
    # in our half for 15 s; or 6:30 with Roaches >= 8 and no attack. Re-arms on a new entry into our half.
    now = state['now']
    threat = state['threat']
    intel = state['intel']
    soft = threat.get('soft_cleared_at')
    if soft is not None:
        if intel['enemy_in_our_half_at'] > soft:
            threat['soft_cleared_at'] = None
            threat['soft_rearms'] = threat.get('soft_rearms', 0) + 1
            milestone(state, 'high_soft_clear_rearmed', {'at': now})
        return
    last = state['last_defense']
    natural = own_natural(obs)['natural']
    natural_alive = bool(natural and any(u['unit_type'] in TOWNS and u['build_progress'] > 0 and distance2(u, natural) <= 36
                                         for u in obs['own_units']))
    quiet_half = now - intel['enemy_in_our_half_at'] >= 15
    episode_done = (last is not None and last['ended_at'] >= threat['set_at'] and not state['defense']['active']
                    and not state['home_threat']['active'])
    timed = now >= 390 and count(obs, state, 110) >= 8 and not threat['attack_seen'] and quiet_half
    if episode_done and natural_alive and quiet_half or timed:
        threat['soft_cleared_at'] = now
        milestone(state, 'high_soft_clear', {'reason': 'defense_ended' if episode_done else 'quiet_6_30',
                                             'drones': living_drones(obs, state)})
        # C3: one symmetric counter evaluation and one non-blocking rescout at the soft clear.
        evaluate_post_hold_counter(obs, state, 'soft_clear')
        start_hold_rescout(obs, state)


def living_drones(obs, state):
    # BO12 floor: living Drones (mineral + gas, incl. Drones inside extractors), builders in transit excluded.
    table = lookup(obs)
    if 'living_drones' not in table:
        building = [creation(obs, t) for t in BUILDINGS]
        builders = [w for w in units(obs, 104) if state['roles'].get(str(w['tag'])) == 'builder'
                    or any(o['ability_id'] in building for o in w['orders'])]
        table['living_drones'] = max(0, effective_workers(obs, state, False) - len(builders))
    return table['living_drones']


def home_fight_active(state):
    # BO12: an active home fight (enemy army weight >= 4 within 25 of a townhall) and 5 s afterwards.
    return state['home_threat']['active'] or state['now'] - state['defense']['last_threat_at'] < 5


def roach_floor(state):
    level = state['threat']['level']
    if level == 'high':
        if state['threat'].get('soft_cleared_at') is not None:
            return 8
        return 12 if state['intel']['enemy_roaches_max'] >= 6 else 10
    if level == 'medium':
        return 8
    return 4


def natural_spine_goal(obs, state):
    # BO11: medium 1, high 2; a 3rd only when >= 8 enemy Roaches were seen and living Drones >= 18;
    # no new Spines after the HIGH soft clear.
    level = state['threat']['level']
    if level == 'high':
        if state['threat'].get('soft_cleared_at') is not None:
            return 0
        if state['intel']['enemy_roaches_max'] >= 8 and living_drones(obs, state) >= HIGH_DRONE_FLOOR:
            return 3
        return 2
    if level == 'medium':
        return 1
    return 0


# ---------------------------------------------------------------------------
# C3 / BO14-BO15: symmetric strength and the post-hold counter evaluation
# ---------------------------------------------------------------------------

def symmetric_launch_units(obs, state):
    # Units that would launch: army-role plus home-role combat units, excluding Queens (not MOBILE),
    # scouts, Overseers (not MOBILE) and the <= 4 home Zerglings kept before 6:30.
    rows = []
    early = state['now'] < 390
    for u in ready(obs, list(MOBILE)):
        role = state['roles'].get(str(u['tag']))
        if is_morphing(u, state) or role not in ['army', 'home']:
            continue
        if role == 'home' and early and u['unit_type'] == 105:
            continue
        rows.append(u)
    return rows


def symmetric_strength(obs, state, memory):
    # own/enemy without Queens or workers on either side; both Queen-inclusive variants are logged.
    now = state['now']
    launchers = symmetric_launch_units(obs, state)
    own = sum(weight(u) for u in launchers)
    queens = sum(weight(u) for u in ready(obs, [126]))
    enemy = sum(e['weight'] for e in state['enemy_army_memory'].values() if now - e['seen'] <= memory)
    enemy_queens = sum(weight(e) for e in state['enemy_mobile'].values() if e['unit_type'] == 126 and now - e['seen'] <= memory)
    return {'own': round(own, 2), 'enemy': round(enemy, 2), 'own_incl_queens': round(own + queens, 2),
            'enemy_incl_queens': round(enemy + enemy_queens, 2), 'supply': combat_supply(launchers),
            'units': len(launchers)}


def evaluate_post_hold_counter(obs, state, trigger):
    # BO14: evaluated once at the soft clear and once at the hard clear. Requests threat_clear_counter when the
    # launching supply is >= 16 and own >= 1.3 x enemy, or a defense ended <= 60 s ago with enemy_lost >= own_lost
    # and own >= 1.0 x enemy. With no enemy army remembered, supply >= 16 suffices.
    now = state['now']
    threat = state['threat']
    slot = 'soft' if trigger == 'soft_clear' else 'hard'
    if slot in threat['counter_evals_done']:
        return
    threat['counter_evals_done'].append(slot)
    sym = symmetric_strength(obs, state, 60)
    last = state['last_defense']
    even_hold = bool(last and now - last['ended_at'] <= 60 and last['enemy_lost'] >= last['own_lost'])
    rule = None
    if sym['enemy'] <= 0:
        rule = 'no_enemy_seen_supply_16'
    elif sym['own'] >= 1.3 * sym['enemy']:
        rule = 'own_ge_1_3_enemy'
    elif even_hold and sym['own'] >= 1.0 * sym['enemy']:
        rule = 'even_hold_own_ge_1_0_enemy'
    decision = rule is not None and sym['supply'] >= 16
    state['counter_eval'] = {'at': now, 'trigger': trigger, 'own': sym['own'], 'enemy': sym['enemy'],
                             'own_incl_queens': sym['own_incl_queens'], 'enemy_incl_queens': sym['enemy_incl_queens'],
                             'supply': sym['supply'], 'even_hold': even_hold, 'rule': rule or 'none',
                             'decision': 'counter' if decision else 'hold'}
    milestone(state, 'counter_eval_' + slot, dict(state['counter_eval']))
    if decision:
        state['army']['counter_request'] = {'at': now, 'kind': 'threat_clear_counter',
                                            'target': enemy_natural(obs)['natural'], 'trigger': trigger}


def post_hold_clear_time(state):
    # BO15: time of the HIGH soft clear (while HIGH) or of the hard clear from HIGH (earliest of both).
    threat = state['threat']
    if threat['level'] == 'high':
        return threat.get('soft_cleared_at')
    if threat['level'] == 'cleared' and threat.get('cleared_from') == 'high':
        times = [t for t in [threat.get('soft_cleared_at'), threat.get('cleared_at')] if t is not None]
        return min(times) if times else None
    return None


def post_hold_window_ready(obs, state):
    # BO15: once per game, before 9:30, after a HIGH soft/hard clear with no launch since, home not threatened,
    # launching supply >= 30, an enemy army sighting <= 120 s old and own >= 1.2 x enemy (symmetric, 120 s).
    now = state['now']
    record = state['army']
    clear_at = post_hold_clear_time(state)
    if record['post_hold_used'] or clear_at is None or now > POST_HOLD_DEADLINE:
        return False
    if record['last_launch_at'] >= clear_at or state['home_threat']['active']:
        return False
    if now - state['intel']['army_seen_at'] > 120:
        return False
    sym = symmetric_strength(obs, state, 120)
    # A sighting <= 120 s old is required above; remembered units killed in our sight leave the memory.
    return sym['supply'] >= 30 and sym['own'] >= POST_HOLD_RATIO * sym['enemy']


# ---------------------------------------------------------------------------
# Resources, bases and mining capacity
# ---------------------------------------------------------------------------

def remember_resources(obs, state):
    now = state['now']
    visible_tags = {}
    for u in obs['neutral_units']:
        if u['mineral_contents'] > 0 or u['vespene_contents'] > 0 or str(u['tag']) in state['resources']:
            state['resources'][str(u['tag'])] = {'tag': u['tag'], 'x': u['x'], 'y': u['y'],
                'minerals': u['mineral_contents'], 'gas': u['vespene_contents'], 'seen': now}
        visible_tags[u['tag']] = True
    watchers = [u for u in obs['own_units'] if not u['is_structure'] or u['unit_type'] in TOWNS]
    for key, r in list(state['resources'].items()):
        if r['tag'] not in visible_tags and r['minerals'] + r['gas'] > 0 and any(distance2(u, r) <= 25 for u in watchers):
            if now - r.get('absent_since', now) >= 5:
                r.update(minerals=0, gas=0)
            else:
                r.setdefault('absent_since', now)
        elif r['tag'] in visible_tags:
            r.pop('absent_since', None)
        # Exhausted resource records are never read again (site totals skip zero entries).
        if r['minerals'] <= 0 and r['gas'] <= 0:
            state['resources'].pop(key)
    peaks = state['expansion']['site_peak']
    for site in expansion_sites(obs):
        patches = [r for r in state['resources'].values() if r['minerals'] > 0 and distance2(r, site) <= 144]
        total = sum(r['minerals'] for r in patches)
        if total > peaks.get(site['key'], 0):
            peaks[site['key']] = total


def site_resources(state, site):
    patches = [r for r in state['resources'].values() if r['minerals'] > 0 and distance2(r, site) <= 144]
    return {'patches': len(patches), 'minerals': sum(r['minerals'] for r in patches),
            'known': any(distance2(r, site) <= 144 for r in state['resources'].values()),
            'peak': state['expansion']['site_peak'].get(site['key'], 0)}


def site_of(obs, loc):
    sites = [s for s in expansion_sites(obs) if distance2(s, loc) <= 36]
    return nearest(sites, loc)


def mineral_base_assignments(obs, state):
    patches = [p for p in obs['neutral_units'] if p['mineral_contents'] > 0]
    towns = operational_townhalls(obs, state)
    coverage = {str(b['tag']): len(nearby(patches, b, 10)) for b in towns}
    mapping = {}
    for patch in patches:
        candidates = nearby(towns, patch, 10)
        if candidates:
            base = min(candidates, key=lambda b: (-coverage[str(b['tag'])], distance2(b, patch), b['tag']))
            mapping[str(patch['tag'])] = base['tag']
    return mapping


def mining_capacity(obs, state):
    patches = [u for u in obs['neutral_units'] if u['mineral_contents'] > 0]
    bases = []
    ownership = mineral_base_assignments(obs, state)
    drones = units(obs, 104)
    for b in operational_townhalls(obs, state):
        local = [p for p in patches if ownership.get(str(p['tag'])) == b['tag']]
        patch_tags = [p['tag'] for p in local]
        miners = [w for w in drones if any(t in patch_tags for t in order_tags(w))]
        cycles = [w for w in drones if state['worker_history'].get(str(w['tag']), {}).get('cycle_base') == b['tag']
                  and state['now'] - state['worker_history'].get(str(w['tag']), {}).get('cycle_at', -999) < 30]
        good = safe(obs, state, b, 25)
        site = site_of(obs, b)
        minerals = sum(p['mineral_contents'] for p in local)
        peak = state['expansion']['site_peak'].get(site['key'], minerals) if site else minerals
        bases.append({'tag': b['tag'], 'x': b['x'], 'y': b['y'], 'patches': patch_tags,
                      'minerals': minerals, 'safe': good, 'site': site['key'] if site else None,
                      'peak': max(peak, minerals),
                      'capacity': 2 * len(local) if len(local) > 2 and good else 0,
                      'resource_capable': len(local) >= 4, 'miners': len(miners), 'cycling': len(cycles),
                      'mining': len(local) >= 4 and len(miners) + len([w for w in cycles if w not in miners]) >= 8 and bool(cycles)})
    state['bases'] = bases
    state['usable_bases'] = sum(b['resource_capable'] and b['safe'] for b in bases)
    state['mining_bases'] = sum(b['mining'] and b['safe'] for b in bases)
    state['mineral_capacity'] = sum(b['capacity'] for b in bases)
    state['gas_capacity'] = 3 * len(operating_extractors(obs, state))
    state['capacity'] = state['mineral_capacity'] + state['gas_capacity']


def gas_supported(obs, state, gas):
    return (gas['build_progress'] >= 1 and gas['vespene_contents'] > 0 and safe(obs, state, gas, 15)
            and bool(nearby(operational_townhalls(obs, state), gas, 12)))


def operating_extractors(obs, state):
    table = lookup(obs)
    if 'operating_extractors' not in table:
        table['operating_extractors'] = [g for g in units(obs, 88) if gas_supported(obs, state, g)]
    return table['operating_extractors']


def effective_workers(obs, state, include_pending):
    visible = [str(w['tag']) for w in ready(obs, [104, 116])]
    gas_tags = [g['tag'] for g in ready(obs, [88]) if g['vespene_contents'] > 0]
    absent = [key for key, claim in state['claims'].items() if key not in visible
              and claim.get('confirmed') and claim['target'] in gas_tags
              and state['now'] - claim.get('last_seen', -999) <= 12]
    return len(visible) + len(absent) + (pending(obs, state, 104) if include_pending else 0)


def update_worker_samples(obs, state):
    # E11: detect a Drone drop of >=8 within 30 s; samples are a 30 s window.
    now = state['now']
    workers = effective_workers(obs, state, False)
    state['worker_samples'] = [s for s in state['worker_samples'] if now - s['at'] <= 30] + [{'at': now, 'n': workers}]
    peak = max(s['n'] for s in state['worker_samples'])
    if peak - workers >= 8:
        state['worker_recovery_goal'] = peak
        state['worker_recovery'] = True
    if state['worker_recovery'] and workers >= state.get('worker_recovery_goal', 0):
        state['worker_recovery'] = False


def commit_walking_builds(obs, state):
    # SC2 charges a structure when the Drone places it, not when the order is accepted. Hold the cost of
    # ordered-but-unplaced structures so later branches do not spend it during the walk (placement would fail).
    # Hatcheries are excluded: manage_expansion keeps its own travel-time reservation for them.
    for rec in state['builds'].values():
        if rec['type'] == 86 or rec['status'] not in ['submitted', 'ordered']:
            continue
        builder = own_unit(obs, rec['worker'])
        if builder is None or builder['unit_type'] != 104:
            continue
        cost = production_cost(obs, rec['type'])
        state['ledger']['minerals'] -= cost[0]
        state['ledger']['gas'] -= cost[1]


def prune_time_windows(state):
    # C9: time-window lists added this round are pruned here every tick (and where they are written).
    now = state['now']
    filler = state['filler']
    filler['lings'] = [b for b in filler['lings'] if now - b[0] <= 300]
    filler['lings_5min'] = 2 * sum(b[1] for b in filler['lings'])
    state['gas_pull']['toggles'] = [t for t in state['gas_pull']['toggles'] if now - t <= 120]


def observe_world(obs, state):
    build_lookup(obs)
    state['now'] = obs['game_seconds']
    state['ledger'] = {'minerals': obs['minerals'], 'gas': obs['vespene'], 'supply': max(0, obs['supply_left']),
                       'actors': [], 'reserved_minerals': 0, 'reserved_gas': 0, 'reservation': None, 'reserved_supply': 0}
    state['task_outcomes'] = {}
    state['blockers'] = {}
    prune_tag_collections(obs, state)
    reconcile_requests(obs, state)
    reconcile_builds(obs, state)
    commit_walking_builds(obs, state)
    record_enemy_memory(obs, state)
    update_intel(obs, state)
    track_casualties(obs, state)
    record_damage(obs, state)
    reconcile_abilities(obs, state)
    remember_resources(obs, state)
    reconcile_workers(obs, state)
    mining_capacity(obs, state)
    update_site_clear(obs, state)
    update_worker_samples(obs, state)
    prune_time_windows(state)
    for typ in [89, 126, 88, 97, 110, 100, 91, 107, 90, 94, 101, 93, 109]:
        if ready(obs, [typ]):
            milestone(state, 'ready_' + str(typ), len(ready(obs, [typ])))
    starved = bool(tech(obs, 89) and operational_townhalls(obs, state) and obs['minerals'] >= 150 and not units(obs, 151))
    elapsed = max(0, state['now'] - state['previous_tick'])
    state['starved_samples'] = [r for r in state['starved_samples'] if state['now'] - r['at'] <= 60] + [{'at': state['now'], 'duration': elapsed if starved else 0}]
    state['previous_tick'] = state['now']
    return result(state, [])



# ---------------------------------------------------------------------------
# Workers: mineral/gas claims and harvesting (parent logic retained)
# ---------------------------------------------------------------------------

def valid_mineral_targets(obs, state):
    table = lookup(obs)
    if 'valid_minerals' in table:
        return table['valid_minerals']
    bases = [b for b in operational_townhalls(obs, state) if safe(obs, state, b, 25)]
    patches = [p for p in obs['neutral_units'] if p['mineral_contents'] > 0]
    rich = [b for b in bases if len(nearby(patches, b, 10)) > 2]
    table['valid_minerals'] = [p for p in patches if any(distance2(p, b) <= 100 for b in rich)]
    return table['valid_minerals']


def safe_home_point(obs, state, loc):
    bases = [b for b in state['bases'] if b['safe']]
    return position(nearest(bases, loc)) if bases else toward(obs, obs['map']['start'], obs['map']['center'], -5, 0)


def gas_load(obs, state, gas):
    confirmed = [key for key, claim in state['claims'].items() if claim['target'] == gas['tag'] and claim.get('confirmed')]
    aggregate = max(0, gas['assigned_harvesters'])
    key = str(gas['tag'])
    departure = state['gas_departures'].get(key)
    if departure and (aggregate < departure['aggregate_before'] or state['now'] - departure['at'] >= 8):
        state['gas_departures'].pop(key)
        departure = None
    load = max(aggregate - int(bool(departure)), len(confirmed))
    transfer = state['gas_transfers'].get(key)
    outstanding = int(bool(transfer and str(transfer['worker']) not in confirmed))
    state['gas_staffing'][key] = {'aggregate': aggregate, 'confirmed': len(confirmed), 'effective': load, 'outstanding': outstanding}
    return load + outstanding


def reconcile_workers(obs, state):
    now = state['now']
    minerals = valid_mineral_targets(obs, state)
    gases = [g for g in ready(obs, [88]) if g['vespene_contents'] > 0]
    valid = {}
    for p in minerals + gases:
        valid[p['tag']] = p
    gas_tags = [g['tag'] for g in gases]
    drones = units(obs, 104)
    visible = {}
    for w in drones:
        visible[str(w['tag'])] = True
    owners = mineral_base_assignments(obs, state)
    kept = {}
    for key, claim in state['claims'].items():
        if claim['target'] not in valid:
            continue
        if key in visible or claim['target'] in gas_tags and claim.get('confirmed') and now - claim.get('last_seen', claim['at']) <= 12:
            kept[key] = claim
    state['claims'] = kept
    building_abilities = [creation(obs, typ) for typ in BUILDINGS]
    for w in drones:
        key = str(w['tag'])
        claim = state['claims'].get(key)
        history = state['worker_history'].setdefault(key, {})
        history['last_seen'] = now
        if any(o['ability_id'] in building_abilities for o in w['orders']) or state['roles'].get(key) == 'scout':
            state['claims'].pop(key, None)
            continue
        gather = [o for o in w['orders'] if o['ability_id'] in [1183, 3666] and o.get('target')
                  and o['target']['kind'] == 'unit' and o['target']['tag'] in valid]
        returning = any(o['ability_id'] in [1184, 3667] for o in w['orders'])
        if gather:
            resource = valid[gather[0]['target']['tag']]
            state['claims'][key] = {'target': resource['tag'], 'at': now, 'progress_at': now, 'confirmed': True,
                                    'last_seen': now, 'best_distance': distance(w, resource)}
            history.update(last_gather=now)
            if resource['unit_type'] != 88:
                base = own_unit(obs, owners.get(str(resource['tag'])))
                history['gather_base'] = base['tag'] if base else None
            else:
                history['gather_base'] = None
        elif returning:
            if history.get('gather_base') and now - history.get('last_gather', -999) < 30:
                history.update(cycle_base=history['gather_base'], cycle_at=now)
            if claim:
                claim.update(progress_at=now, last_seen=now)
        elif claim:
            resource = valid[claim['target']]
            d = distance(w, resource)
            if d <= claim.get('best_distance', d + 1) - 1:
                claim.update(progress_at=now, best_distance=d)
            claim['last_seen'] = now
            if now - claim['progress_at'] >= 8:
                history['failed_target'] = claim['target']
                state['claims'].pop(key)
        if w['is_idle']:
            state['worker_idle'].setdefault(key, now)
        else:
            state['worker_idle'].pop(key, None)
    for key, transfer in list(state['gas_transfers'].items()):
        gas = valid.get(int(key))
        worker = own_unit(obs, transfer['worker'])
        claim = state['claims'].get(str(transfer['worker']))
        acknowledged = claim and claim['target'] == int(key) and claim.get('confirmed')
        aggregate_ack = gas and gas['unit_type'] == 88 and gas['assigned_harvesters'] > transfer['aggregate_before']
        if aggregate_ack and claim and claim['target'] == int(key):
            claim['confirmed'] = True
        if worker and gas:
            d = distance(worker, gas)
            if d <= transfer['best_distance'] - 1:
                transfer.update(best_distance=d, progress_at=now)
        if not gas or acknowledged or aggregate_ack or now - transfer['progress_at'] >= 8:
            state['gas_transfers'].pop(key)
            if not acknowledged and not aggregate_ack and claim and not claim.get('confirmed'):
                state['claims'].pop(str(transfer['worker']), None)
    # Worker history is kept only for visible Drones or Drones with a live gas claim.
    state['worker_history'] = {k: v for k, v in state['worker_history'].items() if k in visible or k in state['claims']}
    state['gas_staffing'] = {k: v for k, v in state['gas_staffing'].items() if int(k) in valid}
    state['gas_departures'] = {k: v for k, v in state['gas_departures'].items() if int(k) in valid}
    state['gas_targets'] = {k: v for k, v in state['gas_targets'].items() if int(k) in valid}


def selected_gas_targets(obs, state, gases):
    now = state['now']
    workers = effective_workers(obs, state, False)
    immediate_counter = state['air'] and count(obs, state, 107) < 6
    if obs['vespene'] > 400 and obs['minerals'] < 200 and not immediate_counter:
        if state['gas_imbalance_since'] is None:
            state['gas_imbalance_since'] = now
    elif obs['vespene'] <= 250 or obs['minerals'] >= 300:
        state['gas_imbalance_since'] = None
    # E3 rebalance: large gas bank with a mineral shortage caps every geyser at 2 until gas < 800.
    if obs['vespene'] >= 2000 and obs['minerals'] < 300 and not state['ledger']['reserved_gas']:
        state['gas_flood'] = True
    elif obs['vespene'] < 800:
        state['gas_flood'] = False
    targets = state['gas_targets']
    selected = sorted(gases, key=lambda g: g['tag'])
    has_minerals = bool(valid_mineral_targets(obs, state))
    # Under a medium/high threat with the Warren up, Roach gas must not stop when Drones dip (first geyser from 9).
    first_floor = 9 if threat_active(state) and tech(obs, 97) else 12
    budget = max(0, workers - first_floor) if has_minerals else 3 * len(gases)
    for index, gas in enumerate(selected):
        key = str(gas['tag'])
        floor = [first_floor, 18, 22, 26, 32, 36][min(index, 5)]
        allowed = min(3, max(0, workers - floor - 3 * index)) if budget else 0
        if not has_minerals:
            allowed = 3
        if state['gas_flood']:
            allowed = min(allowed, 2)
        targets[key] = min(targets.get(key, allowed), allowed, budget)
        budget -= targets[key]
    if now >= state['gas_adjust_at']:
        if state['gas_imbalance_since'] is not None and now - state['gas_imbalance_since'] >= 10:
            choices = [g for g in reversed(selected) if targets[str(g['tag'])] > 1]
            if choices:
                targets[str(choices[0]['tag'])] = 1
                state['gas_adjust_at'] = now + 10
            elif obs['vespene'] > 800 and not state['ledger']['reserved_gas'] and len(selected) > 1:
                choices = [g for g in reversed(selected[1:]) if targets[str(g['tag'])] > 0]
                if choices:
                    targets[str(choices[0]['tag'])] = 0
                    state['gas_adjust_at'] = now + 10
        elif (obs['vespene'] < 150 or immediate_counter or state['ledger']['reserved_gas'] > obs['vespene']) and not state['gas_flood']:
            for index, gas in enumerate(selected):
                key = str(gas['tag'])
                floor = [12, 18, 22, 26, 32, 36][min(index, 5)]
                if targets[key] < 3 and (not has_minerals or workers - sum(targets.values()) - 1 >= floor):
                    targets[key] += 1
            state['gas_adjust_at'] = now + 10
    state['gas_targets'] = {str(g['tag']): targets[str(g['tag'])] for g in selected}
    view = state['gas_targets']
    if update_gas_pull(obs, state, selected):
        # C2/BO12a: the pull is a view; stored targets stay intact so restaffing is immediate.
        view = {k: 0 for k in state['gas_targets']}
    state['gas_capacity'] = sum(view.values())
    state['capacity'] = state['mineral_capacity'] + state['gas_capacity']
    return view


def update_gas_pull(obs, state, gases):
    # C2/BO12a: under the HIGH ledger with the Warren ready, move the extractor's Drones to minerals while
    # vespene >= 25 x Roach-floor deficit + 100; restaff below 25 x deficit + 25, at the soft clear or when
    # the Lair is next. 20 s dwell per toggle; more than 4 toggles in 120 s keeps gas staffed until the soft clear.
    now = state['now']
    pull = state['gas_pull']
    pull['toggles'] = [t for t in pull['toggles'] if now - t <= 120]
    eligible = high_ledger_active(state) and tech(obs, 97) and len(gases) >= 1 and not lair_allowed(obs, state)
    if not high_ledger_active(state):
        pull['locked'] = False
    if not eligible or pull['locked']:
        if pull['active']:
            pull.update(active=False, since=now, reason='restaff_soft_clear_or_lair' if not eligible else 'restaff_locked')
        return False
    deficit = max(0, roach_floor(state) - count(obs, state, 110))
    gas = obs['vespene']
    if now - pull['since'] < 20:
        return pull['active']
    if not pull['active'] and gas >= 25 * deficit + 100:
        pull.update(active=True, since=now, reason='gas_banked_' + str(int(gas)) + '_deficit_' + str(deficit))
        pull['toggles'].append(now)
    elif pull['active'] and gas < 25 * deficit + 25:
        pull.update(active=False, since=now, reason='restaff_gas_low')
        pull['toggles'].append(now)
    if len(pull['toggles']) > 4:
        pull.update(active=False, locked=True, reason='toggle_limit_keep_staffed')
    return pull['active']


def assign_harvester(obs, state, out, worker, resource, loads):
    key = str(worker['tag'])
    old = state['claims'].get(key)
    if not command(obs, state, out, worker, 'gather', target(resource), False):
        return False
    if old and key in loads.get(str(old['target']), []):
        loads[str(old['target'])].remove(key)
    loads.setdefault(str(resource['tag']), []).append(key)
    state['claims'][key] = {'target': resource['tag'], 'at': state['now'], 'progress_at': state['now'],
                            'confirmed': False, 'last_seen': state['now'], 'best_distance': distance(worker, resource)}
    if resource['unit_type'] == 88:
        state['gas_transfers'][str(resource['tag'])] = {'worker': worker['tag'], 'at': state['now'],
            'aggregate_before': resource['assigned_harvesters'], 'best_distance': distance(worker, resource), 'progress_at': state['now']}
    return True


def transfer_to_new_mining_base(obs, state, out, minerals, loads, transferred):
    # E7: saturate a newly completed base from over-saturated or depleting bases.
    if state['now'] < state['next_transfer'] or state['home_quiet'] < 10:
        return transferred
    gas_tags = [g['tag'] for g in operating_extractors(obs, state)]
    for base in state['bases']:
        if not base['resource_capable'] or not base['safe']:
            continue
        claims_here = sum(len(loads.get(str(tag), [])) for tag in base['patches'])
        wanted = 2 * len(base['patches'])
        if claims_here >= wanted:
            continue
        targets = [p for p in minerals if p['tag'] in base['patches'] and len(loads[str(p['tag'])]) < 2]
        donors = [w for w in units(obs, 104) if available_actor(state, w) and state['roles'].get(str(w['tag'])) == 'miner'
                  and distance2(w, base) > 225 and not any(o['ability_id'] in [1184, 3667] for o in w['orders'])
                  and state['claims'].get(str(w['tag']), {}).get('target') not in base['patches']]
        for worker in sorted(donors, key=lambda w: (distance2(w, base), w['tag'])):
            if transferred >= 12 or claims_here >= wanted or not targets:
                break
            claim = state['claims'].get(str(worker['tag']))
            if claim and claim['target'] in gas_tags:
                continue
            source = nearest([b for b in state['bases'] if claim and claim['target'] in b['patches']], worker)
            if source and sum(len(loads.get(str(tag), [])) for tag in source['patches']) <= 2 * len(source['patches']) \
                    and source['minerals'] >= 0.4 * max(1, source['peak']):
                continue
            patch = min(targets, key=lambda p: (len(loads[str(p['tag'])]), distance2(worker, p), p['tag']))
            if not safe(obs, state, toward(obs, worker, patch, min(8, distance(worker, patch)), 0), 14):
                continue
            if assign_harvester(obs, state, out, worker, patch, loads):
                transferred += 1
                claims_here += 1
                targets = [p for p in targets if len(loads[str(p['tag'])]) < 2]
    return transferred


def refill_selected_gas(obs, state, out, minerals, gases, loads, gas_targets, transferred):
    mineral_tags = [p['tag'] for p in minerals]
    miners = [w for w in units(obs, 104) if state['roles'].get(str(w['tag'])) == 'miner'
              and state['claims'].get(str(w['tag']), {}).get('target') in mineral_tags and safe(obs, state, w, 10)]
    mineral_workers = len(miners)
    for index, gas in enumerate(gases):
        key = str(gas['tag'])
        floor = [12, 18, 22, 26, 32, 36][min(index, 5)]
        if gas_load(obs, state, gas) >= gas_targets.get(key, 0) or key in state['gas_transfers']:
            continue
        for worker in sorted(miners, key=lambda w: (distance2(w, gas), w['tag'])):
            if mineral_workers <= floor:
                break
            claim = state['claims'].get(str(worker['tag']))
            if not claim or claim['target'] not in mineral_tags or not available_actor(state, worker):
                continue
            if not any(o['ability_id'] in [1183, 3666] for o in worker['orders']) or any(o['ability_id'] in [1184, 3667] for o in worker['orders']):
                continue
            long_transfer = distance2(worker, gas) > 225
            if long_transfer and (state['now'] < state['next_transfer'] or transferred >= 4):
                continue
            if assign_harvester(obs, state, out, worker, gas, loads):
                mineral_workers -= 1
                transferred += int(long_transfer)
                break
    return transferred


def emergency_worker_surround(obs, state, out):
    home = state['home_point']
    if not home:
        return
    enemies = [e for e in nearby(obs['enemy_units'], home, 10) if not e['is_flying'] and weight(e) > 0]
    if not state['home_damage'] or not 1 <= len(enemies) <= 2 or any(e['unit_type'] not in [105] for e in enemies):
        return
    if any(e['unit_type'] in [9, 688, 502, 503] for e in nearby(obs['enemy_units'], home, 14)):
        return
    workers = [u for u in nearby(ready(obs, [104]), home, 8) if state['roles'].get(str(u['tag'])) == 'miner'
               and health(u) >= 0.7 and available_actor(state, u) and not any(o['ability_id'] in [1184, 3667] for o in u['orders'])]
    if len(workers) < 2 * len(enemies) or not operational_townhalls(obs, state):
        return
    for worker in sorted(workers, key=lambda u: distance2(u, home))[:6]:
        command(obs, state, out, worker, 'attack', target(nearest(enemies, worker)), False)
        state['roles'][str(worker['tag'])] = 'worker_defense'


def harvest_actions(obs, state):
    out = []
    emergency_worker_surround(obs, state, out)
    minerals = valid_mineral_targets(obs, state)
    gases = operating_extractors(obs, state)
    resources = {}
    for p in minerals + gases:
        resources[p['tag']] = p
    loads = {str(p['tag']): [] for p in minerals + gases}
    for key, claim in state['claims'].items():
        if str(claim['target']) in loads:
            loads[str(claim['target'])].append(key)
    targets = selected_gas_targets(obs, state, gases)
    transferred = 0
    gas_removed = []
    for worker in sorted(units(obs, 104), key=lambda w: (not w['is_idle'], w['tag'])):
        key = str(worker['tag'])
        role = state['roles'].get(key)
        if role in ['builder', 'scout', 'worker_defense'] or not available_actor(state, worker):
            if role == 'worker_defense' and not state['home_damage']:
                state['roles'][key] = 'miner'
            continue
        if worker['build_progress'] < 1:
            continue
        if not safe(obs, state, worker, 10):
            state['roles'][key] = 'evacuating'
            command(obs, state, out, worker, 'move', safe_home_point(obs, state, worker), True)
            state['claims'].pop(key, None)
            continue
        state['roles'][key] = 'miner'
        if any(o['ability_id'] in [1184, 3667] for o in worker['orders']):
            continue
        claim = state['claims'].get(key)
        assigned = resources.get(claim['target']) if claim else None
        gas = assigned is not None and assigned['unit_type'] == 88
        load = gas_load(obs, state, assigned) if gas else len(loads.get(str(assigned['tag']), [])) if assigned else 0
        limit = targets.get(str(assigned['tag']), 2) if assigned else 0
        keep = assigned is not None and load <= limit
        if gas and (assigned['tag'] in gas_removed or str(assigned['tag']) in state['gas_departures']) and not worker['is_idle']:
            continue
        if keep and not worker['is_idle']:
            continue
        choices = [assigned] if keep else []
        if not choices:
            choices = [p for p in minerals if len(loads[str(p['tag'])]) - int(key in loads[str(p['tag'])]) < 2]
            if not choices:
                choices = [g for g in gases if gas_load(obs, state, g) < targets.get(str(g['tag']), 0) and str(g['tag']) not in state['gas_transfers']]
            if not choices and worker['is_idle']:
                choices = minerals
        if not choices:
            continue
        failed = state['worker_history'].get(key, {}).get('failed_target')
        choices = sorted(choices, key=lambda p: (p['tag'] == failed, distance2(worker, p), p['tag']))
        chosen = choices[0]
        long_transfer = distance2(worker, chosen) > 225
        if long_transfer and (state['now'] < state['next_transfer'] or transferred >= 6) and not worker['is_idle']:
            continue
        if assign_harvester(obs, state, out, worker, chosen, loads):
            transferred += int(long_transfer)
            if gas and chosen['tag'] != assigned['tag']:
                gas_removed.append(assigned['tag'])
                state['gas_departures'][str(assigned['tag'])] = {'worker': worker['tag'], 'at': state['now'], 'aggregate_before': assigned['assigned_harvesters']}
    transferred = transfer_to_new_mining_base(obs, state, out, minerals, loads, transferred)
    transferred = refill_selected_gas(obs, state, out, minerals, gases, loads, targets, transferred)
    if transferred:
        state['next_transfer'] = state['now'] + 5
    return result(state, out)


# ---------------------------------------------------------------------------
# Home assessment (C2/M3) and economic targets (E1/E2/E10/BO12)
# ---------------------------------------------------------------------------

def score_force(allies, enemies):
    own = sum(weight(a) for a in allies)
    enemy = sum(weight(e) for e in enemies)
    own_air = sum(weight(a) for a in allies if attack_domains(a)['air'])
    enemy_air = sum(weight(e) for e in enemies if e['is_flying'])
    ratio = own / enemy if enemy > 0 else 999
    air_ratio = own_air / enemy_air if enemy_air > 0 else 999
    return {'own': own, 'enemy': enemy, 'ratio': ratio, 'air_ratio': air_ratio,
            'favorable': ratio >= 1.2 and air_ratio >= 1.0}


def home_assessment(obs, state):
    now = state['now']
    towns = [u for u in obs['own_units'] if u['unit_type'] in TOWNS and u['build_progress'] > 0]
    ground = {'is_flying': False}
    recent = [e for e in state['enemy_mobile'].values() if now - e['seen'] <= 5]
    home = [e for e in recent if potential_harm(e, ground) and any(distance2(e, b) <= 625 for b in towns)
            and (e['unit_type'] not in WORKERS or any(distance2(e, w) <= 9 for w in units(obs, 104)))]
    enemy_weight = sum(weight(e) for e in home)
    if home or state['home_damage']:
        state['home_last_threat'] = now
    state['home_quiet'] = now - state['home_last_threat']
    base = nearest(towns, center(home, obs['map']['start'])) if home else None
    location = center(home, base if base else obs['map']['start'])
    defenders = nearby(ready(obs, list(MOBILE) + [126, 98, 99]), location, 16)
    assessment = score_force(defenders, home)
    state['home_point'] = location if home else (position(base) if base else position(obs['map']['start']))
    unsafe = bool(state['home_damage'] and home or home and not assessment['favorable'])
    if unsafe:
        state['unsafe_home_at'] = now
    state['pressure'] = unsafe or now - state['unsafe_home_at'] < 15
    # M3: enemy army weight >= 4 within 25 of a base triggers defend; the ratio includes Spines/Queens.
    home_force = [u for u in ready(obs, [126, 98, 99]) if any(distance2(u, b) <= 400 for b in towns)]
    home_force += [u for u in ready(obs, list(MOBILE)) if state['roles'].get(str(u['tag'])) == 'home']
    ratio = sum(weight(u) for u in home_force) / enemy_weight if enemy_weight > 0 else 999
    state['home_threat'] = {'active': enemy_weight >= 4, 'point': location, 'enemy': enemy_weight,
                            'ratio': ratio, 'base': base['tag'] if base else None}
    state['home_recall'] = enemy_weight >= 4 and ratio < 1.2
    state['early_pressure'] = state['pressure'] or now < 150 and sum(e['unit_type'] == 105 for e in home) >= 6
    update_defense_episode(obs, state, home, towns)


def update_defense_episode(obs, state, home, towns):
    now = state['now']
    episode = state['defense']
    active = state['home_threat']['active']
    if active:
        if not episode['active']:
            episode.update(active=True, started_at=now, enemy_lost=0, own_lost=0)
        episode['last_threat_at'] = now
    if episode['active']:
        since = now - 0.5
        episode['enemy_lost'] += sum(d['value'] for d in state['enemy_kills'] if d['at'] >= since and any(distance2(d, b) <= 900 for b in towns))
        episode['own_lost'] += sum(d['value'] for d in state['own_deaths'] if d['at'] >= since and any(distance2(d, b) <= 900 for b in towns))
        if not active and now - episode['last_threat_at'] >= 10:
            state['last_defense'] = {'started_at': episode['started_at'], 'ended_at': now,
                                     'enemy_lost': episode['enemy_lost'], 'own_lost': episode['own_lost']}
            episode.update(active=False, started_at=None, enemy_lost=0, own_lost=0)
            milestone(state, 'first_defense_result', dict(state['last_defense']))


def worker_target(obs, state):
    workers = effective_workers(obs, state, True)
    living = effective_workers(obs, state, False)
    target_count = 16
    if resource_base_in_flight(obs, state):
        target_count = 22
    if state['usable_bases'] >= 2:
        target_count = 28
    if tech(obs, 100) or pending(obs, state, 100):
        target_count = max(target_count, 32)
    if state['usable_bases'] >= 2 and (len(operating_extractors(obs, state)) >= 4 or tech(obs, 100) and planned_structure_count(obs, state, 91) > 0):
        target_count = 44
    if state['usable_bases'] >= 3:
        target_count = 60 if len(operating_extractors(obs, state)) < 6 else 66
    if state['usable_bases'] >= 4 and state['phase'] in ['late_game', 'end_game']:
        target_count = 66
    if state['usable_bases'] >= 5 and obs['supply_used'] < 190:
        target_count = 70
    # C6/E1: 72 at >= 5 mining bases with >= 8 operating extractors (supply_used < 190).
    if state['mining_bases'] >= 5 and len(operating_extractors(obs, state)) >= 8 and obs['supply_used'] < 190:
        target_count = max(target_count, 72)
    if state['natural_wait_at'] is not None and state['now'] - state['natural_wait_at'] >= 20:
        target_count = max(target_count, min(24, state['capacity']))
    level = state['threat']['level']
    if level == 'medium':
        target_count = min(target_count, 24)
    elif level == 'high' and high_ledger_active(state):
        # C2/BO12: hold 22 until the soft clear; the 18 floor is applied below after every other cap.
        # After the soft clear the parent ladder applies again (the 18 floor stays).
        target_count = min(target_count, HIGH_DRONE_HOLD)
    if state['early_pressure']:
        target_count = min(target_count, 22 if state['usable_bases'] >= 2 else 16)
    if not workers and (units(obs, 151) or operational_townhalls(obs, state)):
        return 1
    headroom = 8 if resource_base_in_flight(obs, state) else 0
    builders = sum(state['roles'].get(str(w['tag'])) == 'builder' for w in units(obs, 104))
    capped = min(target_count, state['capacity'] + headroom + builders)
    if level == 'high':
        # C2: the 18 living-Drone floor overrides the early_pressure and capacity caps (builders on top).
        capped = max(capped, HIGH_DRONE_FLOOR + builders)
    return capped


def gas_demand(obs, state):
    workers = effective_workers(obs, state, False)
    natural_started = any(u['build_progress'] < 1 for u in units(obs, 86)) or len(operational_townhalls(obs, state)) >= 2
    eligible = state['natural_wait_at'] is not None and (state['now'] - state['natural_wait_at'] >= 20 or natural_started)
    demand = 1 if eligible and workers >= 16 else 0
    if state['threat']['level'] == 'medium' and tech(obs, 97):
        demand = max(demand, 2)
    if state['threat']['level'] == 'high' and tech(obs, 97) and (high_soft_cleared(state) or living_drones(obs, state) >= 20):
        # C2/BO10: the HIGH 2nd extractor only with >= 20 living Drones or after the soft clear.
        demand = max(demand, 2)
    if workers >= 24 and workers - 6 >= 18 and (count(obs, state, 110) >= 4 or state['air']):
        demand = max(demand, 2)
    if workers >= 32 and workers - 9 >= 22 and (tech(obs, 100) or state['air']):
        demand = 3
    if workers >= 40 and workers - 12 >= 26 and planned_structure_count(obs, state, 91):
        demand = 4
    if workers >= 52 and state['usable_bases'] >= 3:
        demand = 5
    if workers >= 60 and state['mining_bases'] >= 3:
        demand = 6
    # C6/E3: 7 at >= 4 mining bases, workers >= 62 and Lair done; 8 at >= 5 mining bases with workers >= 66,
    # or at >= 4 mining bases once the Infestation Pit is planned.
    if workers >= 62 and state['mining_bases'] >= 4 and tech(obs, 100):
        demand = max(demand, 7)
    if state['mining_bases'] >= 5 and workers >= 66 or state['mining_bases'] >= 4 and planned_structure_count(obs, state, 94):
        demand = max(demand, 8)
    if state['pressure'] and not threat_active(state):
        demand = max(1 if eligible else 0, min(demand, len(operating_extractors(obs, state))))
    if high_ledger_active(state) and living_drones(obs, state) < 20:
        # C2/BO12a: one extractor under the HIGH ledger until 20 Drones (the Roach extractor below the gas ladder).
        demand = 1 if demand >= 1 or units(obs, 97) else 0
    return demand


def base_queen_coverage(obs, state):
    # C6/E10: inject coverage counts at most the 6 townhalls nearest the start (assign_roles uses the same 6).
    towns = operational_townhalls(obs, state)
    imminent = [u for u in units(obs, 86) if 0.72 <= u['build_progress'] < 1 and safe(obs, state, u, 20)]
    return min(len(towns) + len(imminent), INJECT_TOWN_CAP)


def mutalisk_dominant(state):
    # C6/E10/E13: >= 6 Mutalisks seen in the last 120 s and enemy air weight above its ground weight.
    intel = state['intel']
    return intel['mutalisks_120'] >= 6 and intel['air_weight_120'] > intel['ground_weight_120']


def queen_cap(state):
    return QUEEN_CAP_ANTI_AIR if mutalisk_dominant(state) else QUEEN_CAP


def queen_target(obs, state):
    # C6/E10: inject Queens for at most 6 townhalls plus 1-3 spares, capped at 8 (10 vs Mutalisk-dominant air);
    # the bank sink never exceeds the cap.
    operating = base_queen_coverage(obs, state)
    spare = 2 if operating >= 3 or state['air'] else 1 if effective_workers(obs, state, True) >= 28 else 0
    if threat_active(state) or state['early_pressure']:
        spare = max(spare, 1)
    if state.get('bank_sink'):
        spare = 3
    wanted = min(operating + spare, operating + 3) if operating else 0
    return min(wanted, queen_cap(state))


# ---------------------------------------------------------------------------
# Supply (parent manage_supply + RB4 Overlord-loss lead)
# ---------------------------------------------------------------------------

def manage_supply(obs, state, out):
    used = obs['supply_used']
    now = state['now']
    history = [h for h in state['supply_history'] if now - h['at'] <= 30]
    history.append({'at': now, 'used': used})
    state['supply_history'] = history
    growth = max(0, used - history[0]['used']) / max(1, now - history[0]['at'])
    lead = max(6 if used < 40 else 10 if used < 100 else 16, growth * 25)
    if len(state['overlord_losses']) >= 3:
        state['supply_boost_until'] = now + 60
    if now < state['supply_boost_until']:
        lead += 16
    if tech(obs, 89) and count(obs, state, 126) < state['queen_target']:
        lead += 2
    prospective = obs['supply_left'] + 8 * pending(obs, state, 106)
    workers = effective_workers(obs, state, True)
    first = obs['supply_cap'] <= 12 and workers >= 9 and not pending(obs, state, 106)
    needed = max(0, int((lead - prospective + 7) // 8))
    if first:
        needed = max(1, needed)
    if workers < 9 and obs['supply_left'] >= 2:
        needed = 0
    for packet in range(needed):
        if obs['supply_cap'] + 8 * pending(obs, state, 106) >= 200:
            break
        if not fund_production(obs, state, out, 106, 'supply'):
            break


def manage_queens(obs, state, out):
    coverage = base_queen_coverage(obs, state)
    desired = state['queen_target']
    for packet in range(max(0, int(desired - count(obs, state, 126)))):
        purpose = 'base_inject_queen' if count(obs, state, 126) < coverage else 'spare_queen'
        if purpose == 'spare_queen' and count(obs, state, 110) < 4 and not state['air'] and not threat_active(state):
            break
        if not fund_production(obs, state, out, 126, purpose):
            break


def manage_gas(obs, state, out):
    demand = state['gas_demand']
    operating = operating_extractors(obs, state)
    outstanding = sum(r['type'] == 88 and r['status'] in ['submitted', 'ordered', 'foundation'] for r in state['builds'].values())
    unfinished = len([u for u in units(obs, 88) if u['build_progress'] < 1])
    if len(operating) + max(outstanding, unfinished, pending(obs, state, 88)) >= demand:
        return
    bases = operational_townhalls(obs, state)
    extractors = units(obs, 88)
    geysers = [g for g in obs['neutral_units'] if g['vespene_contents'] > 0 and any(distance2(g, b) <= 144 for b in bases)
               and safe(obs, state, g, 15) and not nearby(extractors, g, 3)
               and not any(r['type'] == 88 and r['status'] in ['submitted', 'ordered', 'foundation'] and distance2(r['point'], g) < 9
                           for r in state['builds'].values())]
    depleted = [g for g in ready(obs, [88]) if g['vespene_contents'] <= 0]
    if depleted:
        # C6/E3: once an older geyser is depleted, replacements go to the newest safe base
        # (approximated as the geyser farthest from our start).
        geysers.sort(key=lambda g: (-distance2(g, obs['map']['start']), g['tag']))
    else:
        geysers.sort(key=lambda g: (distance2(g, obs['map']['start']), g['tag']))
    if geysers:
        g = geysers[0]
        state['task_outcomes']['gas'] = build_structure(obs, state, out, 88, g, 'gas_' + str(g['tag']), 'exact', None, False)


# ---------------------------------------------------------------------------
# Build order (BO1-BO13) with the scouting-gated threat branch
# ---------------------------------------------------------------------------

def opening_priority(obs, state, out):
    # Runs before the expansion reservation (C4/E6): BO4 Pool, the natural timer and HIGH ledger items 2-4.
    living = effective_workers(obs, state, False)
    # BO4: Spawning Pool at 14 living workers (10 under early pressure; any count after 3:00).
    if not planned_structure_count(obs, state, 89) and living >= (1 if state['now'] >= 180 else 10 if state['early_pressure'] else 14):
        if not ensure_building(obs, state, out, 89, 1, state['ledger']['reservation'] is None):
            if construction_workers(obs, state):
                reserve_item(state, 'pool', 200, 0)
    if units(obs, 89) and effective_workers(obs, state, True) >= 16 and state['natural_wait_at'] is None:
        state['natural_wait_at'] = state['now']
    state['high_ledger']['stopped_at'] = None
    if high_ledger_active(state):
        high_threat_ledger(obs, state, out, HIGH_LEDGER_FIRST)


def execute_opening(obs, state, out):
    workers = effective_workers(obs, state, True)
    high = state['threat']['level'] == 'high'
    if tech(obs, 89) and not high_ledger_active(state):
        manage_queens(obs, state, out)
    manage_gas(obs, state, out)
    # BO8: Roach Warren after Pool, 18 workers and an Extractor (16 under pressure/threat).
    early_signal = state['early_pressure'] or threat_active(state)
    # Under medium/high threat the Warren is the defensive answer, so a lower worker gate (12) applies.
    if units(obs, 89) and (units(obs, 88) and workers >= 18 or early_signal and workers >= 12 or state['now'] >= 300 and workers >= 12):
        if not planned_structure_count(obs, state, 97):
            if not ensure_building(obs, state, out, 97, 1, high) and construction_workers(obs, state) and tech(obs, 89):
                reserve_item(state, 'warren', 150, 0)
    if high_ledger_active(state):
        # C2/BO12a: the HIGH ledger replaces the Queen/Zergling/Roach/Spine steps below until the soft clear.
        # Items 5-6 run only when items 2-4 did not stop the walk this tick (an earlier item is never blocked).
        if state['high_ledger']['stopped_at'] != state['now']:
            high_threat_ledger(obs, state, out, HIGH_LEDGER_SECOND)
        return
    # BO7/A1: six Zerglings (2 scouts, 4 home); high threat with gas short fills to 12.
    ling_goal = 12 if (state['pressure'] or high) and count(obs, state, 110) < roach_floor(state) else 6
    if tech(obs, 89) and count(obs, state, 126) > 0 and count(obs, state, 110) < roach_floor(state):
        for larva in units(obs, 151):
            if count(obs, state, 105) >= ling_goal:
                break
            if high and tech(obs, 97) and obs['vespene'] >= 25:
                break
            if not fund_production(obs, state, out, 105, 'opening_lings'):
                break
    # BO10: Roach floor by threat level (macro 4, medium 8, high 10-12).
    if tech(obs, 97) and count(obs, state, 110) < roach_floor(state):
        for larva in units(obs, 151):
            if count(obs, state, 110) >= roach_floor(state) or not fund_production(obs, state, out, 110, 'roach_defense_floor'):
                break
    natural_spines(obs, state, out, True)


# ---------------------------------------------------------------------------
# C2 / BO12a: HIGH-threat spending ledger (one item funded at a time, in order)
# ---------------------------------------------------------------------------

def ledger_hold_allowed(state, item):
    # BO12a: an item may hold a reservation for at most 20 s; it then yields to later items for 10 s.
    now = state['now']
    record = state['high_ledger']
    hold = record.get('hold')
    if now < record.get('hold_paused_until', 0) and hold and hold['item'] == item:
        return False
    if hold is None or hold['item'] != item or now - hold['last'] > 2:
        record['hold'] = {'item': item, 'since': now, 'last': now}
        return True
    hold['last'] = now
    if now - hold['since'] >= 20:
        record['hold_paused_until'] = now + 10
        record['hold'] = {'item': item, 'since': now + 10, 'last': now}
        return False
    return True


def ledger_fund_unit(obs, state, out, typ, item):
    # Funds one unit of typ for a ledger item: 'funded', 'waiting_resources' (reservation held),
    # 'yielded' (hold expired) or 'not_actionable' (no producer, prerequisite or supply).
    purpose = 'high_' + item
    cost = production_cost(obs, typ)
    if not prerequisites(obs, typ) or production_actor(obs, state, typ) is None or state['ledger']['supply'] < cost[2]:
        return 'not_actionable'
    owned = state['ledger']['reservation'] in [None, purpose]
    if produce(obs, state, out, typ, owned):
        if state['ledger']['reservation'] == purpose:
            release_reservation(state)
        return 'funded'
    if not ledger_hold_allowed(state, item):
        return 'yielded'
    if reserve_item(state, purpose, cost[0], cost[1]):
        state['ledger']['reserved_supply'] = cost[2]
    return 'waiting_resources'


def ledger_fill(obs, state, out, typ, item, goal):
    # Repeats ledger_fund_unit until goal (observed + pending count) is met; returns the item status.
    status = 'satisfied'
    for larva in range(len(units(obs, 151)) + 2):
        current = living_drones(obs, state) + pending(obs, state, 104) if typ == 104 else count(obs, state, typ)
        if current >= goal:
            return status
        outcome = ledger_fund_unit(obs, state, out, typ, item)
        if outcome != 'funded':
            return outcome
        if typ == 104:
            lookup(obs).pop('living_drones', None)
        status = 'funded'
    return status


def high_ledger_item(obs, state, out, item):
    now = state['now']
    drones = living_drones(obs, state)
    fight = home_fight_active(state)
    if item == 'inject_queens':
        if not tech(obs, 89):
            return 'not_actionable'
        goal = min(2, len(ready(obs, TOWNS)))
        return ledger_fill(obs, state, out, 126, item, goal)
    if item == 'early_roaches':
        if tech(obs, 97) and obs['vespene'] >= 25:
            return ledger_fill(obs, state, out, 110, item, HIGH_EARLY_ROACHES)
        if tech(obs, 89) and count(obs, state, 110) < HIGH_EARLY_ROACHES:
            # Zerglings to 8 when there is no Warren or less than 25 gas.
            return ledger_fill(obs, state, out, 105, item, 8)
        return 'not_actionable'
    if item == 'drone_floor':
        if fight and drones >= 12:
            # emergency_defense owns larvae during a home fight; the floor resumes 5 s afterwards.
            return 'skipped_home_fight'
        if not units(obs, 151) and drones + pending(obs, state, 104) < HIGH_DRONE_FLOOR:
            # No larva now: hold one Drone's minerals so Spines/Roaches 7+ do not take them (<= 20 s).
            if ledger_hold_allowed(state, item) and reserve_item(state, 'high_' + item, 50, 0):
                return 'waiting_larva'
            return 'yielded'
        return ledger_fill(obs, state, out, 104, item, HIGH_DRONE_FLOOR)
    if item == 'spines':
        record = state['high_ledger']
        if drones < HIGH_DRONE_FLOOR and obs['minerals'] < 50:
            record['low_minerals_since'] = record.get('low_minerals_since') or now
        elif drones >= HIGH_DRONE_FLOOR:
            record['low_minerals_since'] = None
        skip = drones < HIGH_DRONE_FLOOR and record.get('low_minerals_since') is not None and now - record['low_minerals_since'] >= 30
        record['spines_skipped'] = skip
        if skip:
            # BO12a recovery: minerals < 50 for 30 s with Drones < 18 skips Spines until Drones >= 18.
            return 'skipped_drone_floor'
        outcome = natural_spines(obs, state, out, state['ledger']['reservation'] is None)
        if outcome in [None, 'complete']:
            return 'satisfied'
        if outcome == 'submitted':
            return 'funded'
        if outcome == 'waiting_resources':
            if ledger_hold_allowed(state, item) and reserve_item(state, 'high_' + item, production_cost(obs, 98)[0], 0):
                return 'waiting_resources'
            return 'yielded'
        return 'not_actionable'
    if item == 'roach_floor':
        if not tech(obs, 97):
            return 'not_actionable'
        return ledger_fill(obs, state, out, 110, item, roach_floor(state))
    return 'not_actionable'


def high_threat_ledger(obs, state, out, items):
    # BO12a order: Overlord (manage_supply, first in macro_actions) -> inject Queens -> Roaches 1-6 -> Drones to 18
    # [expansion reservation, C4] -> Spines -> Roaches to the floor; then Drones 18-22 on 1 of 3 larvae
    # (army_production) and the spare Queen (high_ledger_spare_queen). The first item waiting on resources stops
    # the walk, so a later item never holds a reservation that blocks an earlier one.
    record = state['high_ledger']
    for item in items:
        status = high_ledger_item(obs, state, out, item)
        if status in ['waiting_resources', 'waiting_larva']:
            record.update(item=item, reason=status, at=state['now'], stopped_at=state['now'])
            return
        if status == 'funded':
            record.update(item=item, reason='funded', at=state['now'])
    if record.get('reason') != 'funded' or record.get('at') != state['now']:
        record.update(item='drone_hold_and_army', reason='ledger_items_met_or_not_actionable', at=state['now'])


def high_ledger_spare_queen(obs, state, out):
    # BO12a item 8: a spare (3rd) Queen once Roaches >= 8; never reserves ahead of earlier items.
    if not high_ledger_active(state) or not tech(obs, 89) or count(obs, state, 110) < 8:
        return
    goal = min(2, len(ready(obs, TOWNS))) + 1
    if count(obs, state, 126) >= goal or state['ledger']['reservation'] is not None:
        return
    if produce(obs, state, out, 126, False):
        state['high_ledger'].update(item='spare_queen', reason='funded', at=state['now'])


def natural_spines(obs, state, out, protected):
    # BO11: Spines at the natural under medium/high threat; retry 5 -> 3 -> 7 tiles -> main ramp top.
    # Returns None when nothing is wanted, 'complete' when the goal is met, else the build outcome.
    goal = natural_spine_goal(obs, state)
    if goal <= 0 or not tech(obs, 89):
        return None
    site = own_natural(obs)['natural']
    started = [u for u in obs['own_units'] if u['unit_type'] in TOWNS and site and distance2(u, site) <= 36]
    if started and not [u for u in started if u['build_progress'] >= 1]:
        # BO11 trigger is the completed natural; spines need its creep, so wait instead of spending at the main.
        return 'waiting_natural'
    natural = nearest([u for u in started if u['build_progress'] >= 1], site) if started else None
    if natural is None:
        main = nearest(ready(obs, TOWNS), obs['map']['start'])
        if main is None or not threat_active(state):
            return None
        natural = main
    existing = nearby(units(obs, 98), natural, 14)
    requests = [r for r in state['builds'].values() if r['type'] == 98 and r['status'] in ['submitted', 'ordered'] and distance2(r['point'], natural) <= 196]
    if len(existing) + len(requests) >= goal:
        return 'complete'
    index = len(existing)
    key = 'natural_spine_' + str(index)
    old = state['builds'].get(key)
    attempt = old['failures'] if old else 0
    distances = [5, 3, 7, 0]
    step = distances[min(attempt, 3)]
    lateral = [0, 3, -3][index % 3]
    if step == 0:
        main = nearest(ready(obs, TOWNS), obs['map']['start']) or natural
        loc = toward(obs, main, natural, 9, lateral)
    else:
        loc = toward(obs, natural, obs['map']['center'], step, lateral)
    enemies = [e for e in obs['enemy_units'] if weight(e) > 0 and distance2(e, loc) <= 64]
    if enemies and old and old['status'] == 'lost':
        return 'waiting_enemy_at_lost_spine'
    if state['threat']['level'] == 'high' and old and old['status'] == 'lost':
        # BO11 HIGH rebuild of a lost Spine: minerals >= 100, Drones >= 18, no enemy within 8 (checked above).
        if obs['minerals'] < 100 or living_drones(obs, state) < HIGH_DRONE_FLOOR:
            return 'waiting_rebuild_condition'
    outcome = build_structure(obs, state, out, 98, loc, key, 'near', None, protected)
    state['task_outcomes'][key] = outcome
    return outcome


# ---------------------------------------------------------------------------
# Expansion (C3): map.expansions sites, schedule, builder trip, replacement
# ---------------------------------------------------------------------------

def owned_sites(obs, state):
    towns = [u for u in obs['own_units'] if u['unit_type'] in TOWNS and u['build_progress'] > 0]
    owned = {}
    for site in expansion_sites(obs):
        town = nearest(towns, site)
        if town and distance2(town, site) <= 36:
            owned[site['key']] = town
    return owned


def site_depleted(state, site, town):
    res = site_resources(state, site)
    if not res['known']:
        return False
    if town is not None and town['build_progress'] < 1:
        return False
    return res['patches'] <= 4 or res['peak'] > 0 and res['minerals'] < 0.4 * res['peak']


def resource_base_in_flight(obs, state):
    table = lookup(obs)
    if 'bases_in_flight' in table:
        return table['bases_in_flight']
    owned = owned_sites(obs, state)
    count_in_flight = sum(1 for town in owned.values() if town['build_progress'] < 1)
    trip = state['expansion']['trip']
    if trip and not any(key == trip['site'] for key in owned):
        count_in_flight += 1
    count_in_flight += sum(1 for r in state['builds'].values() if r['type'] == 86 and r.get('resource')
                           and r['status'] in ['submitted', 'ordered'] and not (trip and r.get('site') == trip['site']))
    table['bases_in_flight'] = count_in_flight
    return count_in_flight


def desired_resource_bases(obs, state):
    # E4 schedule in game seconds; counts exclude depleted bases (replacement at <40% / <=4 patches).
    now = state['now']
    workers = effective_workers(obs, state, True)
    lair_started = tech(obs, 100) or pending(obs, state, 100) > 0
    desired = 2
    if workers >= 32 and lair_started and not threat_active(state):
        desired = 3
    owned = owned_sites(obs, state)
    # 4th trigger: with 3 operating bases, every base at >=75% of 2-per-patch saturation.
    third_saturated = len(state['bases']) >= 3 and min(b['miners'] - 1.5 * len(b['patches']) for b in state['bases']) >= 0
    if desired >= 3 and (workers >= 44 or third_saturated):
        desired = 4
    half_mined = any(b['peak'] > 0 and b['minerals'] < 0.5 * b['peak'] for b in state['bases'])
    if desired >= 4 and (now >= 780 or half_mined):
        desired = 5
    if desired >= 5 and now >= 1020:
        desired = 6
    if now >= 900:
        desired = max(desired, 5)
    if state.get('bank_sink') and now >= 600:
        desired = max(desired, 6)
    if state['phase'] == 'end_game' or state['intel'].get('enemy_town_count', 0) >= len(owned) + 2 and now >= 900:
        desired = max(desired, 6)
    if high_hold_third_due(state):
        # C4/BO16: after a HIGH hold the third base is mandated from 7:30 regardless of workers or Lair.
        desired = max(desired, 3)
    # Hysteresis: a reached schedule step is kept (worker-count dips during transfers/builds caused 2<->3 flapping)
    # unless the medium/high threat hold is active.
    if not threat_active(state):
        desired = max(desired, state['expansion'].get('desired', 2))
    return desired


def high_hold_third_due(state):
    # C4/BO16: the threat was HIGH, it was soft-cleared >= 45 s ago or hard-cleared, and now >= 450 s.
    threat = state['threat']
    if state['now'] < 450:
        return False
    soft = threat.get('soft_cleared_at')
    if threat['level'] == 'high':
        return soft is not None and state['now'] - soft >= 45
    return threat['level'] == 'cleared' and threat.get('cleared_from') == 'high'


def expansion_candidates(obs, state):
    now = state['now']
    owned = owned_sites(obs, state)
    start = obs['map']['start']
    estart = enemy_start(obs)
    attempts = state['expansion']['attempts']
    buildings = [e for e in state['enemy_buildings'].values() if now - e['seen'] <= 180]
    hostile = [e for e in state['enemy_mobile'].values() if now - e['seen'] <= 20 and weight(e) > 0]
    bases = [b for b in operational_townhalls(obs, state)] or [start]
    natural = own_natural(obs)['natural']
    candidates = []
    for site in expansion_sites(obs):
        # Our own start stays eligible so a destroyed main can be retaken (RB10); enemy start never.
        if site['key'] in owned or distance2(site, estart) <= 36:
            continue
        if now < attempts.get(site['key'], {}).get('until', 0):
            continue
        if any(distance2(e, site) <= 144 for e in buildings):
            continue
        if sum(weight(e) for e in hostile if distance2(e, site) <= 225) >= 4:
            continue
        res = site_resources(state, site)
        if res['known'] and (res['patches'] < 4 or res['minerals'] < 3000):
            continue
        enemy_side = distance2(site, estart) < distance2(site, start)
        # E5 order: plan natural first, then distance to our start, then to our nearest base.
        not_natural = natural is None or distance2(site, natural) > 4
        candidates.append({'site': site, 'enemy_side': enemy_side,
                           'order': (enemy_side, not_natural, distance2(site, start), min(distance2(site, b) for b in bases), site['index'])})
    candidates.sort(key=lambda c: c['order'])
    own_half = [c['site'] for c in candidates if not c['enemy_side']]
    if own_half:
        return own_half
    # Enemy-side sites only once our half is exhausted and the game is late or won.
    if state['phase'] == 'end_game' or now >= 1200 or len(owned) >= 8:
        return [c['site'] for c in candidates]
    return []


def select_expansion(obs, state):
    trip = state['expansion']['trip']
    candidates = expansion_candidates(obs, state)
    if trip:
        current = [s for s in candidates if s['key'] == trip['site']]
        if current:
            return current[0]
    return candidates[0] if candidates else None


def income_rate(state):
    # Roughly 0.9 minerals/s per mining worker on close patches (heuristic).
    return 0.9 * sum(min(b['miners'], 2 * len(b['patches'])) for b in state['bases'])


def record_site_failure(state, site_key, reason, blacklist):
    attempts = state['expansion']['attempts']
    rec = attempts.setdefault(site_key, {'failures': 0, 'until': 0})
    rec['failures'] += 1
    rec['last_reason'] = reason
    if blacklist or rec['failures'] >= 3:
        rec.update(until=state['now'] + 90, failures=0)
        state['expansion']['trip'] = None


def manage_expansion(obs, state, out, purpose):
    # E5/E6: choose a public expansion site, move the nearest mining Drone, build exact -> exact -> near.
    now = state['now']
    expansion = state['expansion']
    trip = expansion['trip']
    owned = owned_sites(obs, state)
    if trip and trip['site'] in owned:
        expansion['trip'] = None
        expansion['last_start_at'] = now
        return 'started'
    site = select_expansion(obs, state)
    if site is None:
        expansion['blocker'] = 'no_eligible_site'
        return 'no_site'
    worker = own_unit(obs, trip['worker']) if trip else None
    if trip and (worker is None or trip['site'] != site['key']):
        if worker is None:
            record_site_failure(state, trip['site'], 'builder_died', True)
        expansion['trip'] = None
        trip = None
        worker = None
    if trip and now - trip['progress_at'] > 60:
        record_site_failure(state, trip['site'], 'stale_trip_no_progress', False)
        expansion['trip'] = None
        return 'stale_trip_cleared'
    if trip is None:
        candidates = [w for w in construction_workers(obs, state) if state['roles'].get(str(w['tag'])) == 'miner']
        worker = nearest(candidates, site)
        if worker is None:
            expansion['blocker'] = 'waiting_builder'
            return 'waiting_builder'
        # C4/E6: reserve the departure shortfall before army, Drone and Queen spending (expansion_actions runs
        # ahead of them in macro_actions); the Drone leaves on the tick the ledger can fund it.
        travel = distance(worker, site) / 3.9
        shortfall = max(0, 300 - int(income_rate(state) * travel))
        expansion['departure_shortfall'] = shortfall
        ledger = state['ledger']
        held = ledger['reserved_minerals'] if ledger['reservation'] not in [None, purpose] else 0
        if ledger['minerals'] - held < shortfall:
            if purpose == 'natural' and state['natural_wait_at'] is None:
                # CR-9: before BO5 the natural Drone leaves on the parent rule (minerals + income x travel >= 300)
                # and nothing is reserved while it waits.
                return 'waiting_minerals_for_departure'
            if not reserve_item(state, purpose, shortfall, 0):
                state['blockers']['expansion_departure'] = 'reservation_held_by_' + str(ledger['reservation'])
            return 'waiting_minerals_for_departure'
        trip = {'worker': worker['tag'], 'site': site['key'], 'at': now, 'progress_at': now, 'best': distance(worker, site)}
        expansion['trip'] = trip
    state['roles'][str(worker['tag'])] = 'builder'
    state['claims'].pop(str(worker['tag']), None)
    d = distance(worker, site)
    if d < trip['best'] - 1:
        trip.update(best=d, progress_at=now)
    remaining = max(0, d - 3) / 3.9
    reserve = max(0, 300 - int(income_rate(state) * remaining))
    if reserve > 0:
        reserve_item(state, purpose, reserve, 0)
    if not safe(obs, state, worker, 8) or not safe(obs, state, site, 12):
        record_site_failure(state, site['key'], 'enemy_at_site', True)
        command(obs, state, out, worker, 'move', safe_home_point(obs, state, worker), True)
        state['roles'][str(worker['tag'])] = 'miner'
        return 'unsafe'
    key = 'base_' + site['key']
    rec = state['builds'].get(key)
    if rec and rec['status'] in ['submitted', 'ordered', 'foundation']:
        return 'in_flight'
    if d > 6:
        loc = point(obs, site['x'], site['y'])
        command(obs, state, out, worker, 'move', loc, False)
        trip['status'] = 'travel'
        return 'travel'
    failures = rec.get('failures', 0) if rec else 0
    placement = 'exact' if failures < 2 else 'near'
    if failures >= 3:
        record_site_failure(state, site['key'], 'placement_failed_three_times', True)
        state['builds'].pop(key, None)
        return 'blacklisted'
    if state['ledger']['reservation'] == purpose:
        release_reservation(state)
    outcome = build_structure(obs, state, out, 86, point(obs, site['x'], site['y']), key, placement, worker['tag'], True)
    if outcome == 'submitted':
        state['builds'][key].update(resource=True, site=site['key'], failures=failures)
        trip['status'] = 'submitted'
        expansion['last_start_at'] = now
    elif outcome == 'waiting_resources':
        reserve_item(state, purpose, 300, 0)
    return outcome


def expansion_actions(obs, state, out):
    expansion = state['expansion']
    owned = owned_sites(obs, state)
    usable = [key for key, town in owned.items() if not site_depleted(state, next_row_key(expansion_sites(obs), key), town)]
    desired = desired_resource_bases(obs, state)
    in_flight = resource_base_in_flight(obs, state)
    expansion.update(sites_owned=len(owned), usable_sites=len(usable), in_flight=in_flight, desired=desired)
    # CR-9: the natural is due once the Pool is placed (parent departure timing, ~1:11-1:20). Before the BO5
    # trigger (natural_wait_at) manage_expansion departs on the parent rule without reserving, so opening Drones
    # are never blocked; from BO5 on the C4 departure reservation applies.
    natural_due = (state['natural_wait_at'] is not None or bool(units(obs, 89))) and len(owned) < 2 and not state['pressure']
    if not operational_townhalls(obs, state) and units(obs, 104):
        natural_due = True
    # The parent's desired=2 schedule alone made the second base 'due' from 0:00, which the C4 departure
    # reservation would turn into a Drone block; it is therefore gated on the Pool (above).
    scheduled = len(owned) >= 2 and len(usable) < desired and state['home_quiet'] >= 15 and not state['home_threat']['active']
    due = natural_due or scheduled
    if threat_active(state) and len(owned) >= 2 and not high_hold_third_due(state):
        # The medium/high hold blocks a third base, except the C4/BO16 post-hold third (soft clear + 45 s).
        due = False
    if expansion['trip'] is None and (not due or in_flight >= 2):
        expansion['blocker'] = 'not_due' if not due else 'two_in_flight'
        close_departure_wait(state, expansion['blocker'])
        return
    if expansion['trip'] is None and in_flight >= 1 and len(owned) < 2:
        close_departure_wait(state, 'natural_in_flight')
        return
    outcome = manage_expansion(obs, state, out, 'natural' if len(owned) < 2 else 'resource_expansion')
    state['task_outcomes']['expansion'] = outcome
    expansion['blocker'] = outcome
    if outcome == 'waiting_minerals_for_departure':
        if expansion['wait_started_at'] is None:
            expansion['wait_started_at'] = state['now']
    else:
        close_departure_wait(state, outcome)
    expansion_escort(obs, state, out)


def close_departure_wait(state, outcome):
    # C4: the length of each waiting_minerals_for_departure run is kept as one overwritten record.
    expansion = state['expansion']
    started = expansion['wait_started_at']
    if started is None:
        return
    expansion['last_wait'] = {'started_at': started, 'ended_at': state['now'], 'seconds': round(state['now'] - started, 1),
                              'outcome': outcome}
    expansion['wait_started_at'] = None


def next_row_key(rows, key):
    for row in rows:
        if row['key'] == key:
            return row
    return None


def expansion_escort(obs, state, out):
    # E6 optional escort: up to 4 idle army units walk ahead for remote sites; never blocks the build.
    expansion = state['expansion']
    trip = expansion['trip']
    escort = expansion['escort']
    if trip is None or state['army']['mode'] not in ['gather', 'regroup']:
        if escort:
            for tag in escort['tags']:
                if state['roles'].get(str(tag)) == 'escort':
                    state['roles'][str(tag)] = 'army'
        expansion['escort'] = None
        return
    site = next_row_key(expansion_sites(obs), trip['site'])
    if site is None or distance2(site, obs['map']['start']) <= 3600:
        return
    if escort is None or escort['site'] != trip['site']:
        pool = [u for u in ready(obs, list(GROUND_ARMY)) if state['roles'].get(str(u['tag'])) == 'army' and not is_morphing(u, state)]
        chosen = sorted(pool, key=lambda u: (distance2(u, site), u['tag']))[:4]
        escort = {'site': trip['site'], 'tags': [u['tag'] for u in chosen]}
        expansion['escort'] = escort
    escort['tags'] = [t for t in escort['tags'] if own_unit(obs, t) is not None]
    for tag in escort['tags']:
        unit = own_unit(obs, tag)
        state['roles'][str(tag)] = 'escort'
        move_near(obs, state, out, unit, point(obs, site['x'], site['y']), 'attack', 5, False)



# ---------------------------------------------------------------------------
# Technology (T1-T11, C7)
# ---------------------------------------------------------------------------

def lair_allowed(obs, state):
    level = state['threat']['level']
    if level == 'high':
        # C2/BO13: under HIGH, the Lair is allowed 45 s after the soft clear with Roaches >= 8 and Drones >= 20.
        soft = state['threat'].get('soft_cleared_at')
        return (soft is not None and state['now'] - soft >= 45 and count(obs, state, 110) >= 8
                and living_drones(obs, state) >= 20)
    if level == 'medium' and state['now'] < 270:
        return False
    return True


def ultra_cavern_due(obs, state):
    if not tech(obs, 101) or planned_structure_count(obs, state, 93):
        return False
    if state['intel']['broodlords'] >= 3 or '102' in state['intel']['tech']:
        # T11: Brood Lords/Greater Spire -> Spire + Corruptors before the Cavern.
        if not tech(obs, 92) or count(obs, state, 112) < 8:
            return False
    swarm = state['intel']['composition'] == 'swarm'
    # C5/T6: Hive and >= 3 resource-capable bases (was 4), or a 'swarm' enemy composition.
    return len([b for b in state['bases'] if b['resource_capable']]) >= 3 or swarm


def enemy_fast_tech(state):
    # C5/AD11: enemy Lair before 6:30 plus Pit/Spire/Hive before 10:00, or any enemy Hive, Greater Spire,
    # Lurker Den, Infestor or Viper seen (T5 list).
    seen = state['intel']['tech']
    early_lair = '100' in seen and seen['100'] < 390 and any(key in seen and seen[key] < 600 for key in ['94', '92', '101'])
    advanced = any(key in seen for key in ['101', '102', '504']) or state['intel']['casters_ever'] is not None
    return early_lair or advanced


def overseer_target(state, army_supply):
    # C8/M12 + AD11: 2 Overseers once Lurkers were ever seen, Infestors/Vipers seen, enemy fast tech or a big army.
    intel = state['intel']
    if intel['lurkers_ever'] is not None or intel['casters_ever'] is not None or army_supply >= 80 \
            or enemy_fast_tech(state) or detection_needed(state):
        return 2
    return 1


def lair_unit_for_hive(obs, state):
    # C5/K7: an idle, non-morphing Lair for the Hive morph.
    lairs = [u for u in ready(obs, [100]) if not is_morphing(u, state)]
    idle = [u for u in lairs if not u['orders'] and available_actor(state, u)]
    return {'any': bool(lairs), 'idle': bool(idle)}


def next_technology(obs, state):
    workers = effective_workers(obs, state, True)
    roaches = count(obs, state, 110)
    hydras = count(obs, state, 107)
    army_supply = combat_supply(ready(obs, list(MOBILE)))
    if not tech(obs, 97):
        return None
    queens_ok = count(obs, state, 126) >= base_queen_coverage(obs, state)
    can_lair = workers >= 24 and len(ready(obs, [110])) >= 4 and queens_ok and (state['usable_bases'] >= 2 or state['capacity'] >= 24)
    if state['air'] and workers >= 18 and roaches >= 6 and queens_ok:
        can_lair = True
    if state['threat']['level'] == 'high' and lair_allowed(obs, state) and queens_ok:
        # C2/BO13 HIGH: soft clear + 45 s with Roaches >= 8 and Drones >= 20 (checked in lair_allowed).
        can_lair = True
    if not tech(obs, 100) and count(obs, state, 100) + count(obs, state, 101) == 0 and can_lair and state['home_quiet'] >= 15 and lair_allowed(obs, state):
        return {'kind': 'train', 'type': 100, 'cost': production_cost(obs, 100)}
    # C8/M12: a missing Overseer is morphed before the other tech items once detection is needed.
    detection_priority = state['intel']['lurkers_ever'] is not None or state['intel']['casters_ever'] is not None or enemy_fast_tech(state)
    overseers = overseer_target(state, army_supply)
    overseer_due = tech(obs, 100) and (hydras >= 4 or detection_priority or detection_needed(state)) and count(obs, state, 129) < overseers
    if overseer_due and detection_priority:
        return {'kind': 'train', 'type': 129, 'cost': production_cost(obs, 129)}
    if tech(obs, 100) and not planned_structure_count(obs, state, 91) and (roaches >= 8 and workers >= 28 or state['air']):
        return {'kind': 'build', 'type': 91, 'cost': production_cost(obs, 91)}
    if overseer_due:
        return {'kind': 'train', 'type': 129, 'cost': production_cost(obs, 129)}
    if state['heavy_air'] and hydras >= 6 and tech(obs, 100) and not planned_structure_count(obs, state, 92):
        return {'kind': 'build', 'type': 92, 'cost': production_cost(obs, 92)}
    if preemptive_spire_due(obs, state):
        # C5/T9: Spire when the enemy Greater Spire, or enemy Hive and Spire after 10:00, are in intel.tech.
        return {'kind': 'build', 'type': 92, 'cost': production_cost(obs, 92)}
    if threat_active(state):
        return None
    if (tech(obs, 100) or pending(obs, state, 100)) and workers >= 24 and roaches >= 4 and hydras >= 6 and not planned_structure_count(obs, state, 90):
        return {'kind': 'build', 'type': 90, 'cost': production_cost(obs, 90)}
    if workers >= 44 and len(operating_extractors(obs, state)) >= 4 and army_supply >= 40 and planned_structure_count(obs, state, 90) < 2:
        return {'kind': 'build', 'type': 90, 'cost': production_cost(obs, 90), 'desired': 2}
    item = hive_path_item(obs, state, workers)
    if item:
        return item
    if ultra_cavern_due(obs, state):
        return {'kind': 'build', 'type': 93, 'cost': production_cost(obs, 93)}
    melee_waiting = melee_upgrades_wanted(obs, state) and 55 not in obs['upgrades'] and not idle_evolution_chamber(obs, state)
    if tech(obs, 101) and melee_waiting and obs['minerals'] > 1500 and obs['vespene'] > 800 and planned_structure_count(obs, state, 90) < 3:
        return {'kind': 'build', 'type': 90, 'cost': production_cost(obs, 90), 'desired': 3}
    return None


def hive_path_item(obs, state, workers):
    # C5/T5: Infestation Pit when the Lair is done, >= 3 mining bases, workers >= 50, no home threat and
    # (now >= 540 s or enemy fast tech with workers >= 44); Hive on an idle Lair once the Pit is ready.
    # Both are normal items reserved by macro_actions as tech_94 / tech_101 (no bank surplus or army gates).
    if tech(obs, 101) or count(obs, state, 101) or state['home_threat']['active'] or not tech(obs, 100):
        return None
    if not planned_structure_count(obs, state, 94):
        fast = enemy_fast_tech(state)
        if state['mining_bases'] >= 3 and workers >= (44 if fast else 50) and (fast or state['now'] >= 540):
            return {'kind': 'build', 'type': 94, 'cost': production_cost(obs, 94)}
        return None
    if not tech(obs, 94):
        return None
    lair = lair_unit_for_hive(obs, state)
    if not lair['idle']:
        # K7: wait for the Lair (an Overlord-speed order completes in <= 43 s); recorded for the trace.
        state['blockers']['tech_101'] = 'hive_waiting_lair_busy' if lair['any'] else 'hive_waiting_no_lair'
        return None
    return {'kind': 'train', 'type': 101, 'cost': production_cost(obs, 101)}


def preemptive_spire_due(obs, state):
    # C5/T9: enemy Greater Spire seen, or enemy Hive and Spire both seen, after 10:00.
    if not tech(obs, 100) or planned_structure_count(obs, state, 92):
        return False
    seen = state['intel']['tech']
    return '102' in seen or state['now'] >= 600 and '101' in seen and '92' in seen


def melee_upgrades_wanted(obs, state):
    # C6/T7: melee attacks once Ultralisks >= 4, or after >= 24 filler Zerglings in the last 5 minutes.
    return count(obs, state, 109) >= 4 or state['filler']['lings_5min'] >= 24


def idle_evolution_chamber(obs, state):
    return [u for u in ready(obs, [90]) if not u['orders'] and available_actor(state, u)]


def research_eligible(obs, state, row):
    upgrade, producers, ability, minerals, gas, prior, prerequisite = row
    now = state['now']
    if now < state['research_attempts'].get(str(upgrade), {}).get('retry_at', 0):
        return False
    if upgrade in obs['upgrades'] or prior and prior not in obs['upgrades'] or not tech(obs, prerequisite):
        return False
    if any(has_order(u, ability) for u in obs['own_units']) or any(r.get('upgrade') == upgrade for r in state['requests'].values()):
        return False
    hydras = count(obs, state, 107)
    roaches = count(obs, state, 110)
    economy = (state['mining_bases'] >= 3 or resource_base_in_flight(obs, state) or obs['minerals'] >= 300 + minerals) \
        and effective_workers(obs, state, True) >= 44 and len(operating_extractors(obs, state)) >= 4 \
        and combat_supply(ready(obs, list(MOBILE))) >= 40
    if upgrade == 2:
        return tech(obs, 91) and roaches >= 8 and hydras >= (6 if state['air'] else 2) and producer_ready(obs, state, producers)
    if upgrade in [134, 135]:
        return hydras >= 6 and producer_ready(obs, state, producers)
    if upgrade == 59:
        return 2 in obs['upgrades'] and tech(obs, 91) and hydras >= 6 and roaches >= 8 and producer_ready(obs, state, producers)
    if upgrade in [61, 58]:
        # C5/T3: level 3 as soon as the Hive is done (row prerequisite 101) and an Evo is idle; economy gate kept.
        return economy and producer_ready(obs, state, producers)
    if upgrade in [56, 60, 57]:
        return economy and hydras >= 6 and producer_ready(obs, state, producers)
    if upgrade == 62:
        missile_started = 59 in obs['upgrades'] or any(has_order(u, 1192) for u in ready(obs, [90]))
        return missile_started and state['home_quiet'] >= 20 and count(obs, state, 126) >= base_queen_coverage(obs, state) and producer_ready(obs, state, producers)
    if upgrade in [4, 88]:
        return producer_ready(obs, state, producers)
    if upgrade in [53, 54, 55]:
        # C6/T7: Ultralisks >= 4 or >= 24 filler Zerglings in the last 5 minutes.
        return melee_upgrades_wanted(obs, state) and producer_ready(obs, state, producers)
    if upgrade == 66:
        # C6/T8: end_game, Hive with gas > 1000, or >= 12 filler Zerglings in the last 5 minutes.
        wanted = state['phase'] == 'end_game' or tech(obs, 101) and obs['vespene'] > 1000 or state['filler']['lings_5min'] >= 12
        return wanted and producer_ready(obs, state, producers)
    if upgrade == 68:
        return count(obs, state, 112) >= 8 and producer_ready(obs, state, producers)
    return False


def producer_ready(obs, state, producers):
    return bool(research_actors(obs, state, producers))


def research_actors(obs, state, producers):
    actors = [u for u in ready(obs, producers) if not u['orders'] and available_actor(state, u) and not is_morphing(u, state)]
    if 100 in producers:
        # C5/K7: Overlord speed prefers Hatcheries; once the Infestation Pit is planned or built the Lair never
        # receives a research order, so the Hive morph is not blocked (62 is deferred if no Hatchery is idle).
        hatcheries = [u for u in actors if u['unit_type'] != 100]
        if planned_structure_count(obs, state, 94) or tech(obs, 94):
            actors = hatcheries
        elif hatcheries:
            actors = hatcheries
    return sorted(actors, key=lambda u: (u['unit_type'] != 86, u['tag']))


def tech_and_research(obs, state, out, item):
    if item:
        typ = item['type']
        owns = state['ledger']['reservation'] == 'tech_' + str(typ)
        if item['kind'] == 'build':
            done = ensure_building(obs, state, out, typ, item.get('desired', 1), owns)
        else:
            done = produce(obs, state, out, typ, owns)
        if done and owns:
            release_reservation(state)
    # T10: research pauses during pressure, critical replacement or the threat branch.
    if state['pressure'] or threat_active(state) or state['home_threat']['active']:
        return
    for row in UPGRADES:
        if not research_eligible(obs, state, row):
            continue
        upgrade, producers, ability, minerals, gas, prior, prerequisite = row
        actors = research_actors(obs, state, producers)
        owned = state['ledger']['reservation'] == 'upgrade_' + str(upgrade)
        if emit(obs, state, out, actors[0], 'research', {'upgrade_id': upgrade}, [minerals, gas, 0], owned):
            if owned:
                release_reservation(state)
            state['requests'][str(actors[0]['tag'])] = {'upgrade': upgrade, 'source': actors[0]['unit_type'], 'ability': ability, 'until': state['now'] + 5}
            state['task_outcomes']['research_' + str(upgrade)] = 'proposed'
        elif not item and state['ledger']['reservation'] is None:
            reserve_item(state, 'upgrade_' + str(upgrade), minerals, gas)
            break


def detection_needed(state):
    return state['now'] - state['intel']['lurkers_at'] <= 120


# ---------------------------------------------------------------------------
# Army composition and larva allocation (A1-A5, E2, E11)
# ---------------------------------------------------------------------------

def next_army_type(obs, state):
    roaches = count(obs, state, 110)
    hydras = count(obs, state, 107)
    ravagers = count(obs, state, 688)
    corruptors = count(obs, state, 112)
    ultras = count(obs, state, 109)
    if not tech(obs, 97):
        return 105 if count(obs, state, 105) < (12 if state['pressure'] or state['threat']['level'] == 'high' else 6) else None
    floor = max(roach_floor(state), 6 if state['air'] else 8)
    if roaches < floor:
        return 110
    hydra_floor = max(8, min(24, 2 * state['intel']['mutalisks'])) if state['air'] else 8
    if tech(obs, 91) and hydras < 8:
        return 107
    if state['heavy_air'] and tech(obs, 92):
        goal = max(6, min(14, 2 * state['intel']['broodlords'] + 4))
        if corruptors < 6 or corruptors < goal and state['larva_cycle'] % 2 == 0:
            return 112
    if tech(obs, 91) and hydras < hydra_floor:
        return 107
    if not tech(obs, 91):
        return 110 if roaches < 14 or state['pressure'] or threat_active(state) else None
    if tech(obs, 93):
        # A3: late composition by army supply share (Ultra 25%, Roach 30%, Hydra 35%, Ravager ~10%).
        ultra_cap = 4 if state['intel']['broodlords'] >= 3 or state['heavy_air'] else 8
        shares = [[109, 0.25, 6, ultras], [110, 0.30, 2, roaches], [107, 0.35, 2, hydras], [688, 0.10, 3, ravagers]]
        if state['intel']['ultras'] >= 3:
            shares = [[109, 0.25, 6, ultras], [110, 0.30, 2, roaches], [107, 0.33, 2, hydras], [688, 0.12, 3, ravagers]]
        total = sum(row[2] * row[3] for row in shares)
        target_supply = max(60, total + 6)
        deficits = []
        for row in shares:
            if row[0] == 109 and ultras >= ultra_cap:
                continue
            if row[0] == 688 and (ravagers >= 6 or roaches <= 8 or production_actor(obs, state, 688) is None):
                continue
            deficits.append([row[0], (row[1] * target_supply - row[2] * row[3]) / row[1]])
        return max(deficits, key=lambda d: d[1])[0] if deficits else 110
    shares = {'default': [0.60, 0.30, 0.10], 'ranged': [0.60, 0.25, 0.15], 'swarm': [0.75, 0.15, 0.10],
              'air': [0.35, 0.60, 0.05], 'ultra': [0.40, 0.50, 0.10]}[state['intel']['composition']]
    total = 2 * roaches + 2 * hydras + 3 * ravagers
    target_supply = max(54, total + 4)
    deficits = [[110, (shares[0] * target_supply - 2 * roaches) / shares[0]],
                [107, (shares[1] * target_supply - 2 * hydras) / shares[1]],
                [688, (shares[2] * target_supply - 3 * ravagers) / shares[2]]]
    if ravagers >= (2 if state['air'] else 6) or roaches <= (6 if state['air'] else 12) or production_actor(obs, state, 688) is None:
        # No eligible (healthy, unengaged) Roach this tick: a Ravager deficit must not stall all larva spending.
        deficits = [d for d in deficits if d[0] != 688]
    return max(deficits, key=lambda d: d[1])[0]


def scout_replacement_due(obs, state):
    losses = state['scout_losses']
    scouts = [s for s in state['ling_scouts'].values() if own_unit(obs, s.get('tag')) is not None]
    return (len(scouts) < 2 and len(losses) <= 2 and state['home_quiet'] >= 15 and state['now'] < 600
            and count(obs, state, 110) >= 4 and (not losses or state['now'] - losses[-1] >= 10)
            and count(obs, state, 105) < 2)


def hunter_lings_due(obs, state):
    # A5: 16 speed Zerglings as end-game hunters; replace losses while minerals > 500.
    # CR-1: no hunter production while the home is threatened (larvae go to the defense instead).
    return (state['phase'] == 'end_game' and obs['minerals'] > 500 and count(obs, state, 105) < 16
            and not state['home_threat']['active'])


def army_production(obs, state, out):
    if scout_replacement_due(obs, state):
        produce(obs, state, out, 105, False)
    for larva in units(obs, 151):
        if not available_actor(state, larva):
            continue
        workers = effective_workers(obs, state, True)
        typ = next_army_type(obs, state)
        if hunter_lings_due(obs, state) and state['larva_cycle'] % 4 == 0:
            typ = 105
        # Opening supply packet is acknowledged before further Drone spending.
        if obs['supply_cap'] <= 12 and workers >= 9 and not pending(obs, state, 106):
            continue
        if obs['supply_cap'] <= 12 and obs['supply_left'] <= 2 and pending(obs, state, 106):
            continue
        if any(u['build_progress'] >= 0.8 for u in units(obs, 89)) and count(obs, state, 126) < base_queen_coverage(obs, state):
            state['ledger']['reserved_supply'] = max(2, state['ledger'].get('reserved_supply', 0))
        if high_ledger_active(state):
            # C2/BO12a item 7: Drones 18 -> 22 on 1 of 3 larvae (the ledger funds Drones below 18 first);
            # during a home fight all larvae go to the army unless Drones < 12.
            drones = living_drones(obs, state) + pending(obs, state, 104)
            worker_due = drones < HIGH_DRONE_HOLD and (not home_fight_active(state) or drones < 12)
            worker_turn = drones < HIGH_DRONE_FLOOR or state['larva_cycle'] % 3 == 0
        else:
            # E2 army-first: after the HIGH soft clear Roaches come first only while the Roach floor (8) is unmet,
            # never while living Drones are below the 18 floor.
            roach_first = (state['threat']['level'] == 'high' and tech(obs, 97) and count(obs, state, 110) < roach_floor(state)
                           and state['ledger']['gas'] >= 25 and not (high_soft_cleared(state) and living_drones(obs, state) < HIGH_DRONE_FLOOR))
            army_first = roach_first or state['home_recall'] or state['pressure']
            worker_due = workers < state['worker_target'] and (not army_first or workers < 16 or typ is None)
            worker_turn = larva_drone_turn(obs, state, workers)
        if worker_due and (worker_turn or typ is None or workers < 10):
            if produce(obs, state, out, 104, False):
                state['larva_cycle'] += 1
                continue
        if typ is not None and typ != 110 and tech(obs, 97) and production_actor(obs, state, typ) is None:
            typ = 110
        if typ is not None and produce(obs, state, out, typ, False):
            state['larva_cycle'] += 1
            state['filler']['gas_blocked_since'] = None
        elif typ is not None and gas_blocked_only(obs, state, typ) and mineral_filler(obs, state, out):
            # C6/E13: a gas-only blocker no longer stops larva spending.
            state['larva_cycle'] += 1
        elif worker_due and produce(obs, state, out, 104, False):
            state['larva_cycle'] += 1
        else:
            # Nothing affordable/eligible this iteration; later larvae would see the same ledger.
            break


def larva_drone_turn(obs, state, workers):
    # Parent E2 larva cycle: 2/3 Drones below 28 workers, 1/2 below 60, 1/3 above; 2/3 during E11 recovery and
    # for 90 s after a medium clear. C2/BO12b: after a HIGH soft or hard clear, 2/3 until the target is first met.
    cycle = state['larva_cycle']
    threat = state['threat']
    if count(obs, state, 110) < 4 and tech(obs, 97):
        return False
    if state['worker_recovery'] and state['home_quiet'] >= 10:
        return cycle % 3 < 2
    if post_hold_clear_time(state) is not None and not threat['post_hold_drones_done']:
        if workers >= state['worker_target']:
            threat['post_hold_drones_done'] = True
        else:
            return cycle % 3 < 2
    if threat['level'] in ['cleared', 'macro'] and threat.get('cleared_at') is not None and state['now'] - threat['cleared_at'] <= 90:
        return cycle % 3 < 2
    if workers < 28:
        return cycle % 3 < 2
    if workers < 60:
        return cycle % 2 == 0
    return cycle % 3 == 0


def gas_blocked_only(obs, state, typ):
    # C6/E13: the selected unit is affordable in minerals but not in gas, with >= 400 minerals,
    # >= 2 free supply and a larva.
    ledger = state['ledger']
    cost = production_cost(obs, typ)
    minerals = ledger['minerals'] - ledger['reserved_minerals']
    gas = ledger['gas'] - ledger['reserved_gas']
    blocked = (cost[1] > 0 and minerals >= cost[0] and gas < cost[1] and obs['minerals'] >= FILLER_MINERALS
               and ledger['supply'] - ledger.get('reserved_supply', 0) >= 2 and bool(units(obs, 151)))
    filler = state['filler']
    if blocked:
        if filler['gas_blocked_since'] is None:
            filler['gas_blocked_since'] = state['now']
    elif gas >= cost[1]:
        filler['gas_blocked_since'] = None
    return blocked


def mineral_filler(obs, state, out):
    # C6/E13: against a Mutalisk-dominant enemy, Spores to 2 per mining base, then Queens up to the cap;
    # otherwise (and when those are met) a Zergling pair (role army by default in assign_roles).
    filler = state['filler']
    if mutalisk_dominant(state):
        if filler_spore(obs, state, out):
            filler.update(last_at=state['now'], last_type=99)
            return True
        if count(obs, state, 126) < queen_cap(state) and produce(obs, state, out, 126, False):
            filler.update(last_at=state['now'], last_type=126)
            return True
    if produce(obs, state, out, 105, False):
        # Counted when the larva is observed to become an egg (reconcile_requests), not on proposal.
        request = state['requests'].get(str(state['ledger']['actors'][-1]))
        if request is not None:
            request['filler'] = True
        filler.update(last_at=state['now'], last_type=105)
        return True
    return False


def record_filler_packet(state):
    # One filler Zergling pair observed as an egg, counted in the current 30 s bucket (buckets pruned at 300 s).
    now = state['now']
    buckets = state['filler']['lings']
    start = now - now % 30
    if buckets and buckets[-1][0] == start:
        buckets[-1][1] += 1
    else:
        buckets.append([start, 1])
    state['filler']['lings_5min'] = 2 * sum(b[1] for b in buckets)


def filler_spore(obs, state, out):
    # C6/E13 anti-air filler: 2 Spores per mining base, 3 tiles toward the mineral centre.
    if not tech(obs, 89):
        return False
    for base in forward_bases(obs, state):
        if not base['mining']:
            continue
        existing = len(nearby(units(obs, 99), base, 12))
        requests = sum(r['type'] == 99 and distance2(r['point'], base) <= 144 and r['status'] in ['submitted', 'ordered']
                       for r in state['builds'].values())
        if existing + requests >= 2:
            continue
        patches = [p for p in valid_mineral_targets(obs, state) if p['tag'] in base['patches']]
        loc = toward(obs, base, center(patches, base), 3, [0, 3, -3][existing % 3])
        key = 'filler_spore_' + str(base['tag']) + '_' + str(existing)
        return build_structure(obs, state, out, 99, loc, key, 'near', None, False) == 'submitted'
    return False


def first_hydra_support(obs, state, out):
    if not tech(obs, 91) or count(obs, state, 110) < 4:
        return
    for larva in units(obs, 151):
        if count(obs, state, 107) >= 6:
            break
        if not fund_production(obs, state, out, 107, 'first_six_hydras'):
            break


def emergency_defense(obs, state, out):
    if not state['home_recall'] and not (state['home_damage'] and state['home_threat']['enemy'] > 0):
        return
    if state['ledger']['reservation'] not in [None, 'supply']:
        release_reservation(state)
    typ = 110 if tech(obs, 97) else 105 if tech(obs, 89) else None
    if typ == 110 and obs['vespene'] < 25:
        typ = 105
    goal = max(8, roach_floor(state)) if typ == 110 else 12
    for larva in units(obs, 151):
        if typ is None or count(obs, state, typ) >= goal + (8 if state['home_recall'] else 0) or not fund_production(obs, state, out, typ, 'emergency_ground'):
            break


# ---------------------------------------------------------------------------
# Static defense (reactive, AD4 spores, E9 late defense) and the bank sink (C4)
# ---------------------------------------------------------------------------

def forward_bases(obs, state):
    estart = enemy_start(obs)
    bases = [b for b in state['bases'] if b['resource_capable']]
    return sorted(bases, key=lambda b: (distance2(b, estart), b['tag']))


def static_goal(obs, state, base, typ, rank):
    now = state['now']
    ground = [e for e in nearby(obs['enemy_units'], base, 25) if not e['is_flying'] and weight(e) > 0]
    air = [e for e in nearby(obs['enemy_units'], base, 14) if e['is_flying'] and weight(e) > 0]
    if typ == 98:
        if state['threat']['level'] == 'high':
            # C2/BO11: under HIGH the natural Spines are the ledger's; no new Spines after the soft clear.
            return 0
        wanted = int(bool(ground and state['pressure']))
        if ground:
            local = score_force(nearby(ready(obs, list(MOBILE) + [126, 98]), base, 12), ground)
            if local['enemy'] > 1.5 * local['own']:
                wanted = 2
        if state.get('bank_sink') and rank < 2 and now >= 600:
            wanted = max(wanted, 3 if rank == 0 else 2)
        if state['army']['mode'] == 'defend' and state['home_threat']['base'] == base['tag'] and now >= 600:
            wanted = max(wanted, 2)
        behind = state['behind']
        if rank == 0 and behind['active'] and now - behind['forward_seen_at'] <= 120:
            # C7/AD12: behind in army -> 2 Spines at the forward base once enemy ground came within 40 in 120 s.
            wanted = max(wanted, 2)
        return wanted
    wanted = 1 if state['air'] and len(base['patches']) >= 4 else 0
    if state['intel']['mutalisks'] >= 6 or len(air) >= 6:
        wanted = 2
    if now >= 720 and len(base['patches']) >= 4 and (state.get('bank_sink') or obs['minerals'] > 1000):
        wanted = max(wanted, 2 if state['intel']['air_at'] > 0 else 1)
    return wanted


def defensive_structures(obs, state, out):
    if not tech(obs, 89):
        return
    ordered = forward_bases(obs, state)
    for rank, base in enumerate(ordered):
        for typ in [98, 99]:
            wanted = static_goal(obs, state, base, typ, rank)
            existing = len(nearby(units(obs, typ), base, 12))
            requests = sum(r['type'] == typ and distance2(r['point'], base) <= 144 and r['status'] in ['submitted', 'ordered']
                           for r in state['builds'].values())
            if existing + requests >= wanted:
                continue
            ground = [e for e in nearby(obs['enemy_units'], base, 25) if not e['is_flying'] and weight(e) > 0]
            patches = [p for p in valid_mineral_targets(obs, state) if p['tag'] in base['patches']]
            goal = center(ground, obs['map']['center']) if typ == 98 and ground else enemy_start(obs) if typ == 98 else center(patches, base)
            lateral = [0, 3, -3][existing % 3]
            loc = toward(obs, base, goal, 6 if typ == 98 else 3, lateral)
            key = 'static_' + str(base['tag']) + '_' + str(typ) + '_' + str(existing)
            urgent = bool(nearby(obs['enemy_units'], base, 14) or state['home_recall'])
            protected = urgent and state['ledger']['reservation'] not in ['supply', 'base_inject_queen']
            outcome = build_structure(obs, state, out, typ, loc, key, 'near', None, protected)
            if outcome == 'waiting_resources' and urgent and construction_workers(obs, state):
                reserve_item(state, 'home_' + str(typ), production_cost(obs, typ)[0], 0)
            if outcome == 'submitted':
                return


def update_bank_sink(obs, state):
    larvae = len(units(obs, 151))
    sink = obs['minerals'] > 1500 and (obs['supply_used'] >= 190 or larvae >= 10)
    state['bank_sink'] = sink
    return sink


def macro_hatchery_due(obs, state):
    bases = operational_townhalls(obs, state)
    if not bases:
        return False
    if any(r.get('macro') and r['status'] in ['submitted', 'ordered', 'foundation'] for r in state['builds'].values()):
        return False
    macro_count = len([u for u in ready(obs, TOWNS) if site_of(obs, u) is None])
    if state.get('bank_sink') and obs['minerals'] > 3000 and obs['supply_used'] >= 190 and macro_count < 2:
        return True
    if effective_workers(obs, state, True) < 44 or state['mining_bases'] < 2 or obs['minerals'] < 600:
        return False
    if sum(r['duration'] for r in state['starved_samples']) < 20 or state['ledger']['supply'] < 4:
        return False
    return all(state['inject_locks'].get(str(b['tag']), 0) > state['now'] for b in bases) and macro_count < 2


def extractor_cancel_due(obs, state, unit):
    # C2/AB6: under the HIGH ledger with living Drones < 18, an extractor below 30% progress is cancelled,
    # unless it is our only extractor (the Roach gas, BO6/BO10).
    if unit['unit_type'] != 88 or unit['build_progress'] >= 0.3 or not high_ledger_active(state):
        return False
    if living_drones(obs, state) >= HIGH_DRONE_FLOOR:
        return False
    others = [g for g in units(obs, 88) if g['tag'] != unit['tag']]
    return bool(others)


def recovery_actions(obs, state, out):
    if not effective_workers(obs, state, False) and units(obs, 151):
        fund_production(obs, state, out, 104, 'last_worker')
    for rec in state['builds'].values():
        if rec.get('stalled') and state['now'] - rec['progress_at'] >= 16:
            worker = own_unit(obs, rec['worker'])
            if worker and has_order(worker, creation(obs, rec['type'])):
                command(obs, state, out, worker, 'move', safe_home_point(obs, state, worker), True)
                rec.update(status='absent', outcome='stalled_build_order_recovered', failed_at=state['now'], failures=rec.get('failures', 0) + 1)
    larva_needed = not operational_townhalls(obs, state) or sum(r['duration'] for r in state['starved_samples']) >= 20
    for unit in obs['own_units']:
        if unit['unit_type'] not in BUILDINGS or unit['build_progress'] >= 1:
            continue
        # AB6: cancel a misplaced resource Hatchery (<40% progress) that does not sit on its site.
        misplaced = any(r.get('tag') == unit['tag'] and r.get('resource') and r.get('offset', 0) > 3.5 for r in state['builds'].values())
        if misplaced and unit['build_progress'] < 0.4 and not larva_needed:
            cast_ability(obs, state, out, unit, 314, None, 0, 3, 'cancel_misplaced')
            continue
        if extractor_cancel_due(obs, state, unit):
            # C2/AB6: refund 75% and return the Drone; the 18-Drone floor outranks a 2nd extractor.
            cast_ability(obs, state, out, unit, 314, None, 0, 3, 'cancel_extractor_drone_floor')
            continue
        damage =state['structure_damage'].get(str(unit['tag']), {})
        declining = state['now'] - damage.get('at', state['now']) >= 2 and unit['health'] < damage.get('health', 0)
        enemies = [e for e in nearby(obs['enemy_units'], unit, 10) if weight(e) > 0]
        defenders = nearby(ready(obs, list(MOBILE) + [126, 98, 99]), unit, 12)
        assessment = score_force(defenders + [unit], enemies)
        if health(unit) < 0.35 and declining and enemies and assessment['ratio'] < 0.85:
            cast_ability(obs, state, out, unit, 314, None, 0, 3, 'cancel_losing')


def macro_actions(obs, state):
    out = []
    update_bank_sink(obs, state)
    manage_supply(obs, state, out)
    recovery_actions(obs, state, out)
    emergency_defense(obs, state, out)
    # C4/E6 ordering: Pool and HIGH ledger items 2-4 -> expansion departure reservation -> everything else.
    opening_priority(obs, state, out)
    expansion_actions(obs, state, out)
    execute_opening(obs, state, out)
    defensive_structures(obs, state, out)
    first_hydra_support(obs, state, out)
    item = next_technology(obs, state)
    if item and not state['pressure']:
        actionable = bool(construction_workers(obs, state)) if item['kind'] == 'build' else bool(production_actor(obs, state, item['type']))
        if actionable and prerequisites(obs, item['type']):
            reserve_item(state, 'tech_' + str(item['type']), item['cost'][0], item['cost'][1])
        else:
            state['blockers']['tech_' + str(item['type'])] = 'no_current_producer_or_prerequisite'
    tech_and_research(obs, state, out, item if not state['pressure'] else None)
    army_production(obs, state, out)
    high_ledger_spare_queen(obs, state, out)
    if macro_hatchery_due(obs, state):
        bases = sorted(operational_townhalls(obs, state), key=lambda b: (distance2(b, obs['map']['start']), b['tag']))
        loc = home_placement(obs, state, bases[0], 86, 0)
        key = 'macro_hatch_' + str(len(ready(obs, TOWNS)))
        if build_structure(obs, state, out, 86, loc, key, 'near', None, False) == 'submitted':
            state['builds'][key]['macro'] = True
    return result(state, out)


# ---------------------------------------------------------------------------
# Strategic phase (opening -> early -> mid -> late -> end_game)
# ---------------------------------------------------------------------------

def economic_depletion(obs, state):
    # CR-1: depletion is measured from the minerals and patches still standing at our own townhalls
    # (no transient 'safe' flag), must persist for 60 s, and only counts while no replacement base is
    # in flight or available. Returns True once the depletion has persisted; also tracks recovery time.
    now = state['now']
    endgame = state['endgame']
    owned_minerals = sum(b['minerals'] for b in state['bases'])
    rich_bases = sum(1 for b in state['bases'] if b['resource_capable'])
    low = now >= 500 and (rich_bases <= 1 or owned_minerals < 6000)
    # Enemy-half candidates are opened by the end_game phase itself; counting them here would make a
    # depletion end_game cancel itself. Before 20:00 only our-half sites count as an available replacement.
    start = obs['map']['start']
    estart = enemy_start(obs)
    candidates = [s for s in expansion_candidates(obs, state)
                  if now >= 1200 or distance2(s, estart) >= distance2(s, start)]
    replacement = resource_base_in_flight(obs, state) > 0 or bool(candidates)
    endgame['owned_minerals'] = owned_minerals
    if low and not replacement:
        if endgame['depleted_since'] is None:
            endgame['depleted_since'] = now
        endgame['recovered_since'] = None
    else:
        endgame['depleted_since'] = None
        if endgame['recovered_since'] is None:
            endgame['recovered_since'] = now
    return endgame['depleted_since'] is not None and now - endgame['depleted_since'] >= 60


def enemy_army_broken(obs, state):
    # Plan late_game -> end_game: enemy army estimate < 25% of ours for 60 s and >= 1 enemy townhall killed.
    now = state['now']
    endgame = state['endgame']
    ours = sum(weight(u) for u in army_units(obs, state))
    enemy = state['intel']['army_value_seen'] if now - state['intel']['army_seen_at'] <= 60 else ours
    if enemy < 0.25 * ours and ours > 0:
        if endgame['weak_since'] is None:
            endgame['weak_since'] = now
    else:
        endgame['weak_since'] = None
    return endgame['weak_since'] is not None and now - endgame['weak_since'] >= 60 and state['intel']['towns_destroyed'] >= 1


def enter_or_leave_end_game(state, previous, dominant, time_and_supply, depleted):
    # Dominance and the 25:00/150-supply rule are terminal (plan: end_game -> victory or time limit).
    # A depletion-only end_game is left after 30 s of recovery (replacement available or minerals back).
    now = state['now']
    endgame = state['endgame']
    latched = previous == 'end_game' and endgame['reason'] in ['dominance', 'time_and_supply']
    if latched:
        return True
    if now >= 600 and (dominant or time_and_supply):
        reason = 'dominance' if dominant else 'time_and_supply'
        if previous != 'end_game':
            endgame['entered_at'] = now
        endgame['reason'] = reason
        milestone(state, 'end_game', {'reason': reason})
        return True
    if previous == 'end_game':
        if depleted:
            return True
        recovered = endgame['recovered_since'] is not None and now - endgame['recovered_since'] >= 30
        if not recovered:
            return True
        endgame.update(entered_at=None, reason=None, exited_at=now, exits=endgame.get('exits', 0) + 1)
        milestone(state, 'end_game_exit_depletion_recovered', {'owned_minerals': endgame.get('owned_minerals')})
        return False
    if now >= 600 and depleted:
        endgame.update(entered_at=now, reason='depleted')
        milestone(state, 'end_game', {'reason': 'depleted'})
        return True
    return False


def select_phase(obs, state):
    now = state['now']
    supply = combat_supply(ready(obs, list(MOBILE)))
    workers = effective_workers(obs, state, False)
    previous = state['phase']
    dominant = enemy_army_broken(obs, state)
    depleted = economic_depletion(obs, state)
    time_and_supply = now >= 1500 and supply >= 150
    if enter_or_leave_end_game(state, previous, dominant, time_and_supply, depleted):
        phase = 'end_game'
    elif state['mining_bases'] >= 3 and workers >= 60 and supply >= 80 or now >= 900:
        phase = 'late_game'
    elif tech(obs, 91) and len(ready(obs, [107])) >= 6 and supply >= 40 or state['army']['last_launch_at'] > 0:
        phase = 'mid_game'
    elif tech(obs, 89) and tech(obs, 97) and ready(obs, [126]) and (state['mining_bases'] >= 2 or state['natural_wait_at'] is not None and now - state['natural_wait_at'] >= 30):
        phase = 'early_game'
    else:
        phase = 'opening'
    order = ['opening', 'early_game', 'mid_game', 'late_game', 'end_game']
    if phase != 'end_game' and order.index(phase) < order.index(previous) and previous != 'opening':
        # Phases before end_game never regress; leaving a depletion end_game returns to late_game.
        phase = 'late_game' if previous == 'end_game' else previous
    state['phase'] = phase


def choose_plan(obs, state):
    home_assessment(obs, state)
    update_threat_level(obs, state)
    select_phase(obs, state)
    selected_gas_targets(obs, state, operating_extractors(obs, state))
    state['worker_target'] = worker_target(obs, state)
    state['gas_demand'] = gas_demand(obs, state)
    state['queen_target'] = queen_target(obs, state)
    state['intel']['enemy_town_count'] = sum(1 for e in state['enemy_buildings'].values() if e['unit_type'] in TOWNS)
    assign_roles(obs, state)
    update_behind(obs, state)
    select_army_mode(obs, state)
    update_defense_concentration(obs, state)
    manage_squads(obs, state)
    return result(state, [])



# ---------------------------------------------------------------------------
# Abilities: cast bookkeeping, inject, transfuse, creep tumors, bile (AB1-AB6)
# ---------------------------------------------------------------------------

def reconcile_abilities(obs, state):
    now = state['now']
    tumors = ready(obs, [87, 138, 137])
    for key, rec in state['casts'].items():
        if rec['status'] not in ['proposed', 'ordered']:
            continue
        caster = own_unit(obs, rec['caster'])
        target_unit = own_unit(obs, rec.get('target_tag'))
        order = bool(caster and any(o['ability_id'] == rec['ability'] for o in caster['orders']))
        energy = bool(caster and rec['energy_cost'] > 0 and rec['energy'] - caster['energy'] >= rec['energy_cost'] - 1 and now - rec['at'] <= 2)
        effect = False
        if rec['ability'] in [1694, 1733]:
            effect = any(distance2(u, rec['point']) <= 9 and u['tag'] not in rec['existing'] for u in tumors)
        elif rec['ability'] == 314:
            effect = caster is None
        elif rec['ability'] == 1664 and target_unit:
            effect = target_unit['health'] - rec['target_health'] >= 25
        elif target_unit:
            effect = target_unit['buff_ids'] != rec['target_buffs']
        if order or energy or effect:
            rec['status'] = 'corroborated'
            if rec['ability'] == 251 and rec['target_tag'] is not None:
                state['inject_locks'][str(rec['target_tag'])] = now + 29
            if rec['ability'] in [1694, 1733] and effect:
                state['creep_connections'][rec['purpose']] = 'observed_tumor'
        elif now - rec['at'] >= (15 if rec['ability'] == 1733 else 2):
            rec['status'] = 'unconfirmed'
            failures = state['cast_backoff'].get(key, {}).get('failures', 0) + 1
            delay = 10 if failures >= (2 if rec['ability'] == 1664 else 3) else 5
            if rec['ability'] in [1694, 1733]:
                delay = 30 if failures >= 2 else 10
            if rec['ability'] == 314:
                delay = 3
            state['cast_backoff'][key] = {'until': now + delay, 'failures': failures}
    # Creep connection records are keyed by own townhall tag: drop dead keys.
    alive = lookup(obs)['own']
    state['creep_connections'] = {k: v for k, v in state['creep_connections'].items()
                                  if not k.startswith('connection_') or int(k.split('_')[-1]) in alive}


def cast_ability(obs, state, out, actor, ability, loc, energy_cost, delay, purpose):
    key = str(actor['tag']) + '_' + str(ability) + '_' + purpose
    old = state['casts'].get(key)
    if not available_actor(state, actor) or actor['energy'] < energy_cost:
        return False
    if old and old['status'] in ['proposed', 'ordered']:
        return False
    until = state['cast_backoff'].get(key, {}).get('until', -999)
    if state['now'] < until or old and old['status'] == 'corroborated' and state['now'] - old['at'] < delay:
        return False
    payload = {'ability_id': ability}
    if loc is not None:
        payload['target'] = loc
    if not emit(obs, state, out, actor, 'cast', payload, [0, 0, 0], True):
        return False
    target_unit = own_unit(obs, loc['tag']) if loc and loc['kind'] == 'unit' else None
    state['casts'][key] = {'caster': actor['tag'], 'ability': ability, 'target_tag': target_unit['tag'] if target_unit else None,
        'point': loc if loc and loc['kind'] == 'point' else position(target_unit or actor),
        'at': state['now'], 'status': 'proposed', 'energy': actor['energy'], 'energy_cost': energy_cost,
        'target_health': target_unit['health'] if target_unit else 0,
        'target_buffs': list(target_unit['buff_ids']) if target_unit else [],
        'existing': [u['tag'] for u in ready(obs, [87, 138, 137])] if ability in [1694, 1733] else [], 'purpose': purpose}
    state['cast_backoff'][key] = {'until': state['now'] + delay, 'failures': state['cast_backoff'].get(key, {}).get('failures', 0)}
    return True


TRANSFUSE_PRIORITY = [109, 688, 126, 110, 107, 98, 99]


def queen_heal_target(obs, state, queen):
    eligible = [u for u in nearby(obs['own_units'], queen, 7) if u['tag'] != queen['tag'] and not u['is_flying']
                and u['build_progress'] >= 1 and health(u) < 0.5 and u['health_max'] - u['health'] >= 75
                and u['unit_type'] in TRANSFUSE_PRIORITY and state['heal_locks'].get(str(u['tag']), 0) <= state['now']]
    eligible.sort(key=lambda u: (TRANSFUSE_PRIORITY.index(u['unit_type']), health(u), u['tag']))
    return eligible[0] if eligible else None


def within_leash(obs, loc, radius):
    towns = [u for u in obs['own_units'] if u['unit_type'] in TOWNS and u['build_progress'] > 0]
    return any(distance2(loc, b) <= radius * radius for b in towns)


def creep_path_points(obs, state):
    points = []
    natural = own_natural(obs)['natural']
    if natural:
        points.append(natural)
    trip = state['expansion']['trip']
    if trip:
        site = next_row_key(expansion_sites(obs), trip['site'])
        if site:
            points.append(site)
    points.append(obs['map']['center'])
    return points


def queen_actions(obs, state):
    out = []
    now = state['now']
    for queen in ready(obs, [126]):
        if not available_actor(state, queen):
            continue
        threats = [e for e in nearby(obs['enemy_units'], queen, 10) if can_hit(e, queen)]
        if health(queen) < 0.25 and threats:
            command(obs, state, out, queen, 'move', toward(obs, queen, nearest(threats, queen), -6, 0), True)
            continue
        heal = queen_heal_target(obs, state, queen) if queen['energy'] >= 50 else None
        if heal and cast_ability(obs, state, out, queen, 1664, target(heal), 50, 5, 'heal'):
            state['heal_locks'][str(heal['tag'])] = now + 5
            continue
        base = own_unit(obs, state['queen_roles'].get(str(queen['tag'])))
        due = base and base['build_progress'] >= 1 and state['inject_locks'].get(str(base['tag']), 0) <= now
        inject_owner = base and any(c['ability'] == 251 and c['target_tag'] == base['tag'] and c['status'] in ['proposed', 'ordered']
                                    for c in state['casts'].values())
        if due and queen['energy'] >= 25 and not inject_owner and not threats:
            if distance2(queen, base) > 36:
                command(obs, state, out, queen, 'move', toward(obs, base, queen, 3, 0), False)
                continue
            if cast_ability(obs, state, out, queen, 251, target(base), 25, 5, 'inject'):
                continue
        # M2 leash: Queens only attack enemies within 25 of an own townhall.
        enemies = [e for e in nearby(obs['enemy_units'], queen, 10) if can_hit(queen, e) and (weight(e) > 0 or e['unit_type'] in WORKERS)
                   and within_leash(obs, e, 25)]
        if enemies:
            command(obs, state, out, queen, 'attack', target(nearest(enemies, queen)), False)
            continue
        if not within_leash(obs, queen, 30):
            home = nearest(ready(obs, TOWNS), queen)
            if home:
                command(obs, state, out, queen, 'move', toward(obs, home, obs['map']['center'], 3, 0), True)
            continue
        if base:
            if distance2(queen, base) > 49:
                command(obs, state, out, queen, 'move', toward(obs, base, obs['map']['center'], 3, 0), False)
            continue
        if queen['energy'] >= 25 and place_creep_tumor(obs, state, out, queen):
            continue
        bases = [b for b in ready(obs, TOWNS) if safe(obs, state, b, 20)]
        home = nearest(bases, queen)
        if home and distance2(queen, home) > 100:
            command(obs, state, out, queen, 'move', toward(obs, home, obs['map']['center'], 4, 0), False)
    spread_creep_tumors(obs, state, out)
    return result(state, out)


def place_creep_tumor(obs, state, out, queen):
    # AB3: spare Queens place tumors toward natural -> next base -> map centre (no creep grid: retried).
    bases = [b for b in ready(obs, TOWNS) if safe(obs, state, b, 20)]
    if not bases or not safe(obs, state, queen, 15):
        return False
    home = nearest(bases, queen)
    key = 'connection_' + str(home['tag'])
    path = creep_path_points(obs, state)
    destination = path[0] if distance2(home, path[0]) > 64 else path[-1]
    tumors = ready(obs, [87, 138, 137])
    reach = nearest(tumors, destination)
    anchor = reach if reach and distance2(reach, destination) < distance2(home, destination) and distance2(reach, home) <= 900 else home
    failed = sum(1 for c in state['casts'].values() if c['ability'] == 1694 and c['purpose'] == key and c['status'] == 'unconfirmed')
    loc = toward(obs, anchor, destination, 5 if failed == 0 else 3, 0 if failed == 0 else 3)
    if distance2(queen, loc) > 144 or any(u['is_structure'] and distance2(u, loc) < 9 for u in obs['own_units']):
        if distance2(queen, loc) > 144 and distance2(queen, home) <= 400:
            return command(obs, state, out, queen, 'move', toward(obs, loc, home, 2, 0), False)
        return False
    return cast_ability(obs, state, out, queen, 1694, loc, 25, 10, key)


def spread_creep_tumors(obs, state, out):
    # AB3 refinement: each burrowed tumor spreads once ~8 tiles toward the next path point.
    now = state['now']
    path = creep_path_points(obs, state)
    for tumor in ready(obs, [137]):
        key = str(tumor['tag'])
        rec = state['tumor_spread'].get(key)
        if rec and (rec['status'] in ['spread', 'exhausted'] or now - rec['at'] < 15):
            continue
        if rec and rec['status'] == 'tried':
            confirm = state['casts'].get(key + '_1733_spread')
            if confirm and confirm['status'] == 'corroborated':
                rec['status'] = 'spread'
                continue
            if rec['tries'] >= 2:
                rec['status'] = 'exhausted'
                continue
        if not safe(obs, state, tumor, 10):
            continue
        goals = [p for p in path if distance2(p, tumor) > 49]
        goal = goals[0] if goals else obs['map']['center']
        tries = rec['tries'] if rec else 0
        loc = toward(obs, tumor, goal, 8 if tries == 0 else 6, 0 if tries == 0 else 3)
        if any(u['is_structure'] and distance2(u, loc) < 4 for u in obs['own_units']):
            continue
        state['casts'].pop(key + '_1733_spread', None)
        if cast_ability(obs, state, out, tumor, 1733, loc, 0, 15, 'spread'):
            state['tumor_spread'][key] = {'at': now, 'tries': tries + 1, 'status': 'tried'}


def ravager_bile(obs, state, out, unit):
    # AB4: own 7 s cooldown; priority static defense > burrowed Lurker > casters > stationary groups > any.
    now = state['now']
    if now - state['bile_at'].get(str(unit['tag']), -999) < 7 or not available_actor(state, unit):
        return False
    enemies = [e for e in nearby(obs['enemy_units'], unit, 9) if not e['is_flying']]
    if not enemies:
        return False
    recent = [b for b in state.get('recent_biles', []) if now - b['at'] < 2]
    candidates = []
    for e in enemies:
        memory = state['enemy_previous'].get(str(e['tag']), {})
        stationary = e['is_structure'] or now - memory.get('stationary_since', now) >= 1
        group = len(nearby(enemies, e, 1.5))
        if e['unit_type'] in [98, 99]:
            rank = 0
        elif e['unit_type'] == 503:
            rank = 1
        elif e['unit_type'] in [111, 499]:
            rank = 2
        elif stationary and group >= 3:
            rank = 3
        elif stationary and weight(e) > 0:
            rank = 4
        elif e['is_structure']:
            rank = 5
        else:
            continue
        if any(distance2(u, e) < 6.25 for u in obs['own_units'] if not u['is_flying']):
            continue
        if sum(1 for b in recent if distance2(b, e) < 9) >= 2:
            continue
        candidates.append([rank, e['tag'], e])
    if not candidates:
        return False
    candidates.sort(key=lambda c: (c[0], c[1]))
    chosen = candidates[0][2]
    if emit(obs, state, out, unit, 'cast', {'ability_id': 2338, 'target': position(chosen)}, [0, 0, 0], True):
        state['bile_at'][str(unit['tag'])] = now
        state['recent_biles'] = recent + [{'at': now, 'x': chosen['x'], 'y': chosen['y']}]
        return True
    return False


# ---------------------------------------------------------------------------
# Scouting (C1/SC1-SC5): Overlord posts, Zergling scouts, mid-game re-scouting
# ---------------------------------------------------------------------------

def edge_point(obs, site, amount):
    width = obs['map']['width']
    height = obs['map']['height']
    gaps = [[site['x'], -1, 0], [width - site['x'], 1, 0], [site['y'], 0, -1], [height - site['y'], 0, 1]]
    gap = min(gaps, key=lambda g: g[0])
    return point(obs, site['x'] + gap[1] * amount, site['y'] + gap[2] * amount)


def overlord_posts(obs, state):
    now = state['now']
    middle = obs['map']['center']
    posts = []
    enat = enemy_natural(obs)['natural']
    onat = own_natural(obs)['natural']
    if enat:
        if now < 390:
            posts.append(['enemy_natural', toward(obs, enat, middle, 9, 0)])
        else:
            posts.append(['enemy_route', toward(obs, enat, middle, 24, 0)])
    if onat:
        posts.append(['natural_front', toward(obs, onat, middle, 10, 0)])
        posts.append(['midpoint', point(obs, (onat['x'] + middle['x']) / 2, (onat['y'] + middle['y']) / 2)])
    owned = owned_sites(obs, state)
    for site in expansion_sites(obs):
        if site['key'] in owned and distance2(site, obs['map']['start']) > 36 and not (onat and distance2(site, onat) <= 36):
            posts.append(['base_' + site['key'], toward(obs, site, middle, 10, 0)])
    if 62 in obs['upgrades'] or now >= 900:
        estart = enemy_start(obs)
        for site in expansion_sites(obs):
            if site['key'] not in owned and distance2(site, estart) > 100:
                posts.append(['watch_' + site['key'], edge_point(obs, site, 11)])
    return posts


def overlord_danger(obs, unit):
    return [e for e in nearby(obs['enemy_units'], unit, 11) if e['unit_type'] in ANTI_AIR or can_hit(e, unit)]


def overlord_scout_actions(obs, state, out):
    now = state['now']
    posts = overlord_posts(obs, state)
    keys = [p[0] for p in posts]
    records = state['ovi_posts']
    for key in list(records.keys()):
        if key not in keys:
            records.pop(key)
    used = []
    hold_scout = state['hold_rescout']['tag'] if state['hold_rescout'] else None
    free = [u for u in ready(obs, [106]) if health(u) >= 0.5 and not is_morphing(u, state) and u['tag'] != hold_scout]
    for key, goal in posts:
        rec = records.setdefault(key, {'tag': None, 'lost_at': -999})
        unit = own_unit(obs, rec['tag'])
        if unit is None or unit['unit_type'] != 106 or unit['tag'] == hold_scout:
            if rec['tag'] is not None:
                rec.update(tag=None, lost_at=now)
                if key == 'enemy_natural' and state['intel']['natural_visible_at'] is None:
                    state['intel']['scout_info'] = 'missing'
            cooldown = 120 if key.startswith('watch_') else 0
            if now - rec['lost_at'] < cooldown:
                continue
            choices = [u for u in free if u['tag'] not in used and state['roles'].get(str(u['tag'])) != 'scout_overlord']
            unit = nearest(choices, goal)
            if unit is None:
                continue
            rec['tag'] = unit['tag']
        used.append(unit['tag'])
        state['roles'][str(unit['tag'])] = 'scout_overlord'
        if not available_actor(state, unit):
            continue
        danger = overlord_danger(obs, unit)
        if danger or health(unit) < 0.5:
            if key == 'enemy_natural' and enemy_natural(obs)['natural']:
                retreat = toward(obs, enemy_natural(obs)['natural'], obs['map']['center'], 14, 0)
                if distance2(retreat, nearest(danger, unit) or unit) < 121:
                    retreat = toward(obs, unit, nearest(danger, unit) or obs['map']['start'], -8, 0)
            else:
                retreat = toward(obs, unit, nearest(danger, unit), -8, 0) if danger else safe_home_point(obs, state, unit)
            command(obs, state, out, unit, 'move', retreat, True)
            continue
        move_near(obs, state, out, unit, goal, 'move', 1.5, False)
    # Overlords without a post stay home and never follow the army (SC2).
    for unit in free:
        if unit['tag'] in used:
            continue
        if state['roles'].get(str(unit['tag'])) == 'scout_overlord':
            state['roles'][str(unit['tag'])] = 'overlord'
        if state['roles'].get(str(unit['tag'])) is None:
            state['roles'][str(unit['tag'])] = 'overlord'
        danger = overlord_danger(obs, unit)
        if danger and available_actor(state, unit):
            command(obs, state, out, unit, 'move', toward(obs, unit, nearest(danger, unit), -8, 0), True)


def ling_scout_routes(obs):
    enat = enemy_natural(obs)['natural']
    onat = own_natural(obs)['natural'] or obs['map']['start']
    estart = enemy_start(obs)
    middle = obs['map']['center']
    if not enat:
        return {'a': [position(estart)], 'b': [position(estart)]}
    alternate = enemy_natural(obs)['alternate'] or enat
    span = distance(enat, onat)
    return {'a': [toward(obs, enat, middle, 3, 0), toward(obs, estart, enat, 9, 0), toward(obs, enat, onat, 0.3 * span, 0)],
            'b': [toward(obs, alternate, middle, 3, 0), toward(obs, enat, middle, 3, 3), toward(obs, estart, enat, 12, 6),
                  toward(obs, enat, onat, 0.6 * span, 0)]}


def route_step(obs, state, out, unit, rec, points):
    # Shared waypoint follower with flee, progress tracking and a single lateral detour.
    now = state['now']
    danger = [e for e in nearby(obs['enemy_units'], unit, 6) if weight(e) >= 1 and can_hit(e, unit)]
    if danger or now < rec.get('flee_until', 0):
        if danger:
            rec['flee_until'] = now + 4
            command(obs, state, out, unit, 'move', toward(obs, unit, nearest(danger, unit), -8, 0), True)
        return 'flee'
    index = min(rec['index'], len(points) - 1)
    goal = rec.get('detour') or points[index]
    d = distance(unit, goal)
    if d <= 3:
        if rec.get('detour'):
            rec['detour'] = None
        elif rec['index'] < len(points) - 1:
            rec['index'] += 1
        else:
            rec['arrived'] = True
        rec.update(progress_at=now, best=999999)
        return 'arrived'
    if d < rec.get('best', 999999) - 1:
        rec.update(best=d, progress_at=now)
    if now - rec.get('progress_at', now) >= 12:
        if rec.get('detour') is None and not rec.get('detoured'):
            rec.update(detour=toward(obs, unit, goal, 0, 6), detoured=True, progress_at=now, best=999999)
        else:
            rec.update(index=rec['index'] + 1, detour=None, detoured=False, progress_at=now, best=999999)
            if rec['index'] >= len(points):
                rec['index'] = len(points) - 1
                rec['arrived'] = True
        return 'stalled'
    move_near(obs, state, out, unit, goal, 'move', 2, False)
    return 'travel'


def ling_scout_actions(obs, state, out):
    now = state['now']
    if now >= 600 or state['phase'] in ['late_game', 'end_game']:
        for name, rec in list(state['ling_scouts'].items()):
            if rec.get('tag') is not None and state['roles'].get(str(rec['tag'])) == 'scout':
                state['roles'][str(rec['tag'])] = 'army'
        state['ling_scouts'] = {}
        return
    routes = ling_scout_routes(obs)
    taken = [r.get('tag') for r in state['ling_scouts'].values()]
    for name in ['a', 'b']:
        rec = state['ling_scouts'].setdefault(name, {'tag': None, 'index': 0, 'progress_at': now, 'best': 999999})
        unit = own_unit(obs, rec['tag'])
        if unit is None:
            pool = [u for u in ready(obs, [105]) if u['tag'] not in taken and state['roles'].get(str(u['tag'])) in [None, 'army', 'home']]
            unit = nearest(pool, obs['map']['start'])
            if unit is None:
                rec['tag'] = None
                continue
            rec.update(tag=unit['tag'], index=0, progress_at=now, best=999999, detour=None, detoured=False, arrived=False)
            taken.append(unit['tag'])
        state['roles'][str(unit['tag'])] = 'scout'
        if available_actor(state, unit):
            route_step(obs, state, out, unit, rec, routes[name])


def rescout_actions(obs, state, out):
    # SC4: every 90 s re-scout enemy-half expansion sites with a free Zergling or a spare Overseer.
    now = state['now']
    task = state['rescout']
    if state['phase'] not in ['mid_game', 'late_game'] or now < 390:
        if task and own_unit(obs, task['tag']) is not None and state['roles'].get(str(task['tag'])) == 'scout':
            state['roles'][str(task['tag'])] = 'army'
        state['rescout'] = None
        return
    if task:
        unit = own_unit(obs, task['tag'])
        if unit is None or task.get('arrived'):
            state['rescout'] = None
            state['rescout_next_at'] = now + 90
            if unit is not None:
                state['roles'][str(unit['tag'])] = 'army'
            return
        state['roles'][str(unit['tag'])] = 'scout'
        if available_actor(state, unit):
            route_step(obs, state, out, unit, task, task['points'])
        return
    if now < state.get('rescout_next_at', 0):
        return
    estart = enemy_start(obs)
    sites = [s for s in expansion_sites(obs) if distance2(s, estart) < distance2(s, obs['map']['start'])]
    if not sites:
        return
    lings = [u for u in ready(obs, [105]) if state['roles'].get(str(u['tag'])) in ['army', 'home'] and health(u) >= 0.6]
    overseers = ready(obs, [129])
    pool = lings + (overseers[1:] if len(overseers) >= 2 else [])
    actor = nearest(pool, nearest(sites, obs['map']['center']))
    if actor is None:
        state['rescout_next_at'] = now + 30
        return
    ordered = []
    cursor = actor
    remaining = list(sites)
    for step in range(len(sites)):
        nxt = nearest(remaining, cursor)
        ordered.append(position(nxt))
        remaining = [s for s in remaining if s['key'] != nxt['key']]
        cursor = nxt
    state['rescout'] = {'tag': actor['tag'], 'points': ordered, 'index': 0, 'started_at': now, 'progress_at': now, 'best': 999999}
    state['roles'][str(actor['tag'])] = 'scout'


def update_site_clear(obs, state):
    # Sites are marked clear when watched (ground within 7, air within 9) with no enemy structure within 12.
    now = state['now']
    viewers = [u for u in obs['own_units'] if not u['is_structure']]
    structures = [e for e in obs['enemy_units'] if e['is_structure']]
    for site in expansion_sites(obs):
        seen = any(distance2(u, site) <= (81 if u['is_flying'] else 49) for u in viewers)
        if not seen:
            continue
        if any(distance2(e, site) <= 144 for e in structures):
            state['site_clear'].pop(site['key'], None)
        else:
            state['site_clear'][site['key']] = now


def start_hold_rescout(obs, state):
    # C3/SC8: at the HIGH soft clear, one rescout (Zergling > Overseer > Overlord) to the enemy natural, then main.
    # Nothing waits for it; it is never replaced.
    if state['hold_rescout'] is not None:
        return
    enat = enemy_natural(obs)['natural']
    estart = enemy_start(obs)
    points = ([toward(obs, enat, obs['map']['center'], 3, 0)] if enat else []) + [toward(obs, estart, enat or obs['map']['center'], 6, 0)]
    lings = [u for u in ready(obs, [105]) if state['roles'].get(str(u['tag'])) in ['army', 'home'] and health(u) >= 0.6]
    overseers = [u for u in ready(obs, [129]) if not is_morphing(u, state)]
    overlords = [u for u in ready(obs, [106]) if health(u) >= 0.8 and not is_morphing(u, state)]
    overlords.sort(key=lambda u: (state['roles'].get(str(u['tag'])) == 'scout_overlord', distance2(u, points[0]), u['tag']))
    actor = nearest(lings, points[0]) or nearest(overseers, points[0]) or (overlords[0] if overlords else None)
    if actor is None:
        state['hold_rescout_result'] = {'at': state['now'], 'outcome': 'no_actor'}
        return
    state['hold_rescout'] = {'tag': actor['tag'], 'type': actor['unit_type'], 'points': points, 'index': 0,
                             'started_at': state['now'], 'progress_at': state['now'], 'best': 999999}
    state['roles'][str(actor['tag'])] = 'scout'


def hold_rescout_actions(obs, state, out):
    # SC8: the task ends after reaching the enemy main, when its unit dies, or after 120 s.
    task = state['hold_rescout']
    if task is None:
        return
    now = state['now']
    unit = own_unit(obs, task['tag'])
    outcome = 'died' if unit is None else 'arrived' if task.get('arrived') else 'timeout' if now - task['started_at'] >= 120 else None
    if outcome:
        state['hold_rescout'] = None
        state['hold_rescout_result'] = {'at': now, 'outcome': outcome, 'started_at': task['started_at']}
        if unit is not None:
            state['roles'][str(unit['tag'])] = 'overlord' if unit['unit_type'] == 106 else 'detector' if unit['unit_type'] == 129 else 'army'
        return
    state['roles'][str(unit['tag'])] = 'scout'
    if available_actor(state, unit):
        route_step(obs, state, out, unit, task, task['points'])


def scout_actions(obs, state):
    out = []
    overlord_scout_actions(obs, state, out)
    ling_scout_actions(obs, state, out)
    rescout_actions(obs, state, out)
    hold_rescout_actions(obs, state, out)
    return result(state, out)



# ---------------------------------------------------------------------------
# Army roles (M1): main army, home guard, scouts, escorts, squads, detectors
# ---------------------------------------------------------------------------

def assign_roles(obs, state):
    now = state['now']
    # C6/E10: inject assignment covers the 6 townhalls nearest the start.
    bases = sorted(operational_townhalls(obs, state), key=lambda b: (distance2(b, obs['map']['start']), b['tag']))[:INJECT_TOWN_CAP]
    queens = ready(obs, [126])
    owned = []
    for q in queens:
        base_tag = state['queen_roles'].get(str(q['tag']))
        if base_tag and next_row(bases, base_tag) and base_tag not in owned:
            owned.append(base_tag)
        else:
            state['queen_roles'].pop(str(q['tag']), None)
    for b in bases:
        if b['tag'] in owned:
            continue
        free = [q for q in queens if str(q['tag']) not in state['queen_roles']]
        q = nearest(free, b)
        if q:
            state['queen_roles'][str(q['tag'])] = b['tag']
            owned.append(b['tag'])
    for q in queens:
        state['roles'][str(q['tag'])] = 'inject_queen' if str(q['tag']) in state['queen_roles'] else 'defensive_queen'
    scouts = [r.get('tag') for r in state['ling_scouts'].values()]
    if state['rescout']:
        scouts.append(state['rescout']['tag'])
    hold_scout = state['hold_rescout']['tag'] if state['hold_rescout'] else None
    if hold_scout is not None:
        scouts.append(hold_scout)
    squad_of = {}
    for name, squad in state['squads'].items():
        for tag in squad['tags']:
            squad_of[tag] = name
    escort = state['expansion']['escort']['tags'] if state['expansion']['escort'] else []
    home_tags = []
    # CR-4: squads recalled for home defense stay home guards until the defense episode ends.
    if not state['defense']['active'] and not state['home_threat']['active']:
        state['squad_recalled'] = {}
    # C3: during a post-hold counter/window attack the home combat units counted in 'own' launch with the army
    # (the <= 4 early home Zerglings excepted); the release ends when the army leaves attack mode.
    record = state['army']
    release = record['release_home'] and record['mode'] == 'attack'
    if not release:
        record['release_home'] = False
    else:
        state['squad_recalled'] = {}
    home_tags.extend([int(k) for k in state['squad_recalled'] if int(k) not in squad_of])
    start = obs['map']['start']
    if state['air'] and not release:
        hydras = sorted([u for u in ready(obs, [107]) if u['tag'] not in squad_of and u['tag'] not in scouts],
                        key=lambda u: (state['roles'].get(str(u['tag'])) != 'home', distance2(u, start), u['tag']))
        if len(hydras) >= 4:
            home_tags.extend([u['tag'] for u in hydras[:2]])
    if now < 390:
        lings = sorted([u for u in ready(obs, [105]) if u['tag'] not in scouts and u['tag'] not in squad_of],
                       key=lambda u: (state['roles'].get(str(u['tag'])) != 'home', u['tag']))
        home_tags.extend([u['tag'] for u in lings[:4]])
    for u in ready(obs, list(MOBILE)):
        key = str(u['tag'])
        if is_morphing(u, state):
            state['roles'][key] = 'morph'
        elif u['tag'] in scouts:
            state['roles'][key] = 'scout'
        elif u['tag'] in squad_of:
            state['roles'][key] = squad_of[u['tag']]
        elif u['tag'] in escort:
            state['roles'][key] = 'escort'
        elif u['tag'] in home_tags:
            state['roles'][key] = 'home'
        else:
            state['roles'][key] = 'army'
    for u in units(obs, 687):
        state['roles'][str(u['tag'])] = 'morph'
    for u in ready(obs, [129]):
        state['roles'][str(u['tag'])] = 'scout' if u['tag'] == hold_scout else 'detector'
    if hold_scout is not None and own_unit(obs, hold_scout) is not None and own_unit(obs, hold_scout)['unit_type'] == 106:
        state['roles'][str(hold_scout)] = 'scout'


def army_units(obs, state):
    return [u for u in ready(obs, list(MOBILE)) if state['roles'].get(str(u['tag'])) == 'army' and not is_morphing(u, state)]


def staging_point(obs, state):
    table = lookup(obs)
    if 'staging' in table:
        return table['staging']
    towns = operational_townhalls(obs, state)
    resource = [t for t in towns if site_of(obs, t) is not None] or towns
    estart = enemy_start(obs)
    if resource:
        forward = min(resource, key=lambda b: (distance2(b, estart), b['tag']))
        loc = toward(obs, forward, obs['map']['center'], 8, 0)
    else:
        loc = toward(obs, obs['map']['start'], obs['map']['center'], 8, 0)
    table['staging'] = loc
    return loc


def army_front(obs, state, army):
    ground = [u for u in army if not u['is_flying']] or army
    fallback = staging_point(obs, state)
    first = median_point(ground, fallback)
    body = nearby(ground, first, 30) or ground
    second = median_point(body, first)
    anchor = nearest(body, second)
    return position(anchor) if anchor else position(fallback)


def enemies_near(obs, state, loc, radius):
    now = state['now']
    visible = [e for e in obs['enemy_units'] if distance2(e, loc) <= radius * radius]
    tags = {}
    for e in visible:
        tags[e['tag']] = True
    remembered = [e for e in state['enemy_mobile'].values() if now - e['seen'] <= 20 and e['tag'] not in tags and distance2(e, loc) <= radius * radius]
    remembered += [e for e in state['enemy_buildings'].values() if e['unit_type'] in [98, 99] and e['tag'] not in tags and distance2(e, loc) <= radius * radius]
    return visible + remembered


def enemy_army_estimate(state):
    intel = state['intel']
    if state['now'] - intel['army_seen_at'] > 120:
        return None
    return max(intel['army_value_seen'], intel.get('army_value_last', 0))


def set_army_mode(state, mode, reason):
    army = state['army']
    if army['mode'] != mode:
        if army['mode'] == 'attack' or mode != 'attack':
            state['transit'] = {}
            state['staging_since'] = {}
        army.update(mode=mode, mode_at=state['now'], bad_since=None, rendezvous=None)
        if mode == 'regroup':
            army['regroup_since'] = state['now']
    army['reason'] = reason


# ---------------------------------------------------------------------------
# Launch doctrine (M4) and target selection (M5)
# ---------------------------------------------------------------------------

def launch_readiness(obs, state, army):
    # Parent M4 triggers and thresholds are unchanged (C1). C3 adds the symmetric launching supply for the
    # threat-clear counter and the once-per-game post_hold_window; C8 gates non-counter kinds on an Overseer
    # escort once Lurkers were ever seen (replacing the parent's 60 s detection_short wait).
    now = state['now']
    record = state['army']
    supply = combat_supply(army)
    value = sum(weight(u) for u in army)
    if state['home_threat']['active']:
        return None
    request = record['counter_request']
    if request and now - request['at'] <= 45 and combat_supply(symmetric_launch_units(obs, state)) >= 16:
        return 'threat_clear_counter'
    if post_hold_window_ready(obs, state):
        return detection_gate(obs, state, army, 'post_hold_window')
    if supply <= 0 or threat_active(state):
        return None
    last = state['last_defense']
    if last and now - last['ended_at'] <= 45 and last['enemy_lost'] > 0 and last['enemy_lost'] >= 1.3 * last['own_lost'] \
            and supply >= 40 and record['last_launch_at'] < last['ended_at']:
        return 'counterattack'
    kind = None
    estimate = enemy_army_estimate(state)
    if (obs['supply_used'] >= 185 or now >= 810 and supply >= 100) and (59 in obs['upgrades'] or now >= 660):
        kind = 'max_timing'
    elif estimate is not None and supply >= 40 and value >= 1.5 * max(estimate, 1):
        kind = 'dominance'
    elif now >= 720 and now - record['last_launch_at'] >= 240 and supply >= 120:
        kind = 'stalled_home'
    elif end_game_sweep_ready(state, supply, value, estimate):
        kind = 'end_game_sweep'
    if kind is None:
        record['detection_wait_since'] = None
        return None
    return detection_gate(obs, state, army, kind)


def detection_gate(obs, state, army, kind):
    # C8/M12: once Lurkers were ever seen, a non-counter launch needs >= 1 Overseer (role detector) within 15 of
    # the army front; after 90 s blocked the army launches anyway with detection 'missing'.
    now = state['now']
    record = state['army']
    table = lookup(obs)
    if kind in ['threat_clear_counter', 'counterattack'] or state['intel']['lurkers_ever'] is None:
        table['launch_detection'] = 'not_required'
        return kind
    front = army_front(obs, state, army)
    escorts = [u for u in ready(obs, [129]) if state['roles'].get(str(u['tag'])) == 'detector' and distance2(u, front) <= 225]
    if escorts:
        table['launch_detection'] = 'present'
        record['detection_wait_since'] = None
        return kind
    if record['detection_wait_since'] is None:
        record['detection_wait_since'] = now
    if now - record['detection_wait_since'] >= DETECTION_WAIT_LIMIT:
        table['launch_detection'] = 'missing'
        return kind
    table['awaiting_overseer'] = kind
    return None


def end_game_sweep_ready(state, supply, value, estimate):
    # CR-1: the end-game sweep is not a bypass of M4 after a lost army. It needs the late_game
    # "army lost" floor (>= 60 army supply), no remembered enemy army stronger than ours, no home
    # threat and the army not defending (launch_readiness is only reached from gather/regroup).
    if state['phase'] != 'end_game' or state['home_threat']['active'] or state['army']['mode'] == 'defend':
        return False
    if supply < 60:
        return False
    return estimate is None or value >= estimate


def static_defense_near(state, loc, radius):
    return [e for e in state['enemy_buildings'].values() if e['unit_type'] == 98 and distance2(e, loc) <= radius * radius]


def target_record(kind, key, loc, now):
    return {'kind': kind, 'key': key, 'x': loc['x'], 'y': loc['y'], 'selected_at': now}


def select_target(obs, state, front, value, ravagers, avoid):
    now = state['now']
    estart = enemy_start(obs)
    # (1) a visible enemy army in the open that we beat at >= 1.2.
    visible = [e for e in obs['enemy_units'] if weight(e) > 0 and not e['is_structure'] and e['unit_type'] != 126]
    if visible:
        core = median_point(visible, front)
        group = nearby(visible, core, 12)
        if group and not static_defense_near(state, core, 10) and value >= 1.2 * sum(weight(e) for e in group):
            if avoid is None or distance2(core, avoid) > 400:
                return target_record('army', 'army', core, now)
    # (2) remembered townhall with the lowest defense score, farthest from the enemy main.
    queens = [e for e in state['enemy_mobile'].values() if e['unit_type'] == 126 and now - e['seen'] <= 60]
    towns = []
    for e in state['enemy_buildings'].values():
        if e['unit_type'] not in TOWNS:
            continue
        if avoid is not None and distance2(e, avoid) <= 400:
            continue
        spines = len(static_defense_near(state, e, 10))
        local = sum(weight(m) for m in enemies_near(obs, state, e, 12))
        ratio = value / local if local > 0 else 999
        if spines >= 4 and ravagers < 4 and ratio < 2:
            continue
        score = 4 * spines + len(nearby(queens, e, 12))
        towns.append([score, -distance2(e, estart), e['tag'], e])
    if towns:
        towns.sort(key=lambda t: (t[0], t[1], t[2]))
        chosen = towns[0][3]
        return target_record('building', 'building_' + str(chosen['tag']), chosen, now)
    # (3)/(4) enemy natural then main unless recently confirmed clear.
    enat = enemy_natural(obs)['natural']
    for loc, key in [[enat, 'enemy_natural'], [estart, 'enemy_main']]:
        if loc is None:
            continue
        site = site_of(obs, loc)
        cleared = site and now - state['site_clear'].get(site['key'], -999) <= 90
        if not cleared and (avoid is None or distance2(loc, avoid) > 400):
            return target_record('site', site['key'] if site else key, loc, now)
    # Any other remembered structure.
    others = [e for e in state['enemy_buildings'].values() if avoid is None or distance2(e, avoid) > 400]
    if others:
        chosen = min(others, key=lambda e: (distance2(e, front), e['tag']))
        return target_record('building', 'building_' + str(chosen['tag']), chosen, now)
    # Unknown positions: sweep enemy-half sites (oldest clear first, nearest to the army), then the rest.
    sites = sorted(expansion_sites(obs), key=lambda s: (not (distance2(s, estart) < distance2(s, obs['map']['start'])),
                   state['site_clear'].get(s['key'], -999) > now - 90, state['site_clear'].get(s['key'], -999),
                   distance2(s, front), s['index']))
    owned = owned_sites(obs, state)
    for site in sites:
        if site['key'] in owned or avoid is not None and distance2(site, avoid) <= 400:
            continue
        if now - state['site_clear'].get(site['key'], -999) > 90:
            return target_record('site', site['key'], site, now)
    grid = grid_target(obs, state)
    if grid:
        return grid
    return target_record('site', 'enemy_main', estart, now)


def grid_points(obs):
    rows = []
    width = obs['map']['width']
    height = obs['map']['height']
    for column in range(int(width // 20)):
        for row in range(int(height // 20)):
            rows.append({'x': 10 + 20 * column, 'y': 10 + 20 * row})
    return rows


def grid_target(obs, state):
    # C8: with no known structure and every site clear for 120 s, sweep a 20-tile grid.
    now = state['now']
    if state['phase'] != 'end_game' or state['enemy_buildings']:
        return None
    owned = owned_sites(obs, state)
    if any(now - state['site_clear'].get(s['key'], -999) > 120 for s in expansion_sites(obs) if s['key'] not in owned):
        return None
    points = grid_points(obs)
    if not points:
        return None
    grid = state['grid']
    index = grid['index'] % len(points)
    loc = point(obs, points[index]['x'], points[index]['y'])
    return target_record('grid', 'grid_' + str(index), loc, now)


def target_done(obs, state, target_rec, front):
    now = state['now']
    if target_rec is None:
        return True
    if target_rec['kind'] == 'building':
        return target_rec['key'][9:] not in state['enemy_buildings']
    if target_rec['kind'] == 'army':
        return not [e for e in obs['enemy_units'] if weight(e) > 0 and distance2(e, target_rec) <= 225] or now - target_rec['selected_at'] >= 15
    if target_rec['kind'] == 'grid':
        grid = state['grid']
        d = distance(front, target_rec)
        if d < grid['best'] - 1:
            grid.update(best=d, at=now)
        if d <= 6 or now - grid['at'] >= 10:
            grid.update(index=grid['index'] + 1, at=now, best=999999)
            return True
        return False
    if distance2(front, target_rec) <= 64:
        structures = [e for e in obs['enemy_units'] if e['is_structure'] and distance2(e, target_rec) <= 144]
        if not structures:
            site = site_of(obs, target_rec)
            if site:
                state['site_clear'][site['key']] = now
            return True
    return False


def release_home_units(obs, state, army):
    # C3: units counted in the symmetric 'own' launch together; home-role combat units (not Queens, not the
    # <= 4 early home Zerglings) become army for this attack. assign_roles keeps them released while attacking.
    released = [u for u in symmetric_launch_units(obs, state) if state['roles'].get(str(u['tag'])) == 'home']
    for u in released:
        state['roles'][str(u['tag'])] = 'army'
        state['squad_recalled'].pop(str(u['tag']), None)
    state['army']['release_home'] = True
    return army + [u for u in released if u['tag'] not in [a['tag'] for a in army]]


def launch_army(obs, state, army, kind):
    now = state['now']
    record = state['army']
    if kind in ['threat_clear_counter', 'post_hold_window']:
        army = release_home_units(obs, state, army)
    if kind == 'post_hold_window':
        record['post_hold_used'] = True
    front = army_front(obs, state, army)
    value = sum(weight(u) for u in army)
    request = record['counter_request']
    if kind == 'threat_clear_counter' and request and request.get('target'):
        target_rec = target_record('site', 'enemy_natural', request['target'], now)
    else:
        target_rec = select_target(obs, state, front, value, sum(u['unit_type'] == 688 for u in army), None)
    set_army_mode(state, 'attack', 'launch_' + kind)
    record.update(target=target_rec, last_launch_at=now, counter_request=None, value_samples=[], arrival_since=None)
    launch = {'at': now, 'kind': kind, 'cohort_supply': combat_supply(army), 'cohort_units': len(army),
              'target': target_rec['key'], 'contact_at': None, 'enemy_half_at': None, 'retreat_at': None, 'reason': None}
    record['launch'] = launch
    state['launches'] = state['launches'][-19:] + [launch]
    # C1: observability only; overwritten at every launch.
    estimate = enemy_army_estimate(state)
    record['launch_inputs'] = {'at': now, 'kind': kind, 'own': round(value, 2),
                               'estimate': round(estimate, 2) if estimate is not None else None,
                               'estimate_excl_queens': symmetric_strength(obs, state, 60)['enemy'],
                               'supply': combat_supply(army), 'detection': lookup(obs).get('launch_detection', 'not_required')}
    record['detection_wait_since'] = None
    milestone(state, 'first_launch', {'kind': kind, 'supply': combat_supply(army)})
    if kind == 'post_hold_window':
        milestone(state, 'post_hold_window_launch', dict(record['launch_inputs']))


# ---------------------------------------------------------------------------
# Army mode state machine: gather / defend / attack / retreat / regroup (M3, M6)
# ---------------------------------------------------------------------------

def engagement_metrics(obs, state, army, front):
    now = state['now']
    enemies = [e for e in enemies_near(obs, state, front, 18) if weight(e) > 0]
    enemy_value = sum(weight(e) for e in enemies)
    committed = nearby(army, front, 20)
    arriving = [u for u in army if distance2(u, front) > 400 and distance2(u, front) <= 2500]
    own_value = sum(weight(u) for u in committed + arriving)
    supply = max(1, combat_supply(army))
    arrived = combat_supply(nearby(army, front, 15)) / supply
    hp_supply = max(1, combat_supply(committed))
    mean_hp = sum(health(u) * SUPPLY.get(str(u['unit_type']), 0) for u in committed) / hp_supply if committed else 1
    record = state['army']
    record['value_samples'] = [s for s in record['value_samples'] if now - s['at'] <= 20] + [{'at': now, 'value': sum(unit_value(u) for u in army)}]
    lost = sum(d['value'] for d in state['own_deaths'] if now - d['at'] <= 20 and str(d['type']) in SUPPLY)
    killed = sum(d['value'] for d in state['enemy_kills'] if now - d['at'] <= 20 and distance2(d, front) <= 900)
    reference = max(1, record['value_samples'][0]['value'] if record['value_samples'] else 1)
    return {'enemy': enemy_value, 'own': own_value, 'ratio': own_value / enemy_value if enemy_value > 0 else 999,
            'arrived': arrived, 'mean_hp': mean_hp, 'lost': lost, 'killed': killed, 'reference': reference,
            'contact': enemy_value > 0}


def begin_retreat(obs, state, reason):
    launch = state['army']['launch']
    if launch and launch['retreat_at'] is None:
        launch.update(retreat_at=state['now'], reason=reason)
    set_army_mode(state, 'retreat', reason)


def winning_elsewhere(state):
    record = state['army']
    metrics = record.get('metrics')
    return record['mode'] == 'attack' and metrics is not None and metrics['contact'] and metrics['ratio'] >= 1.5


def select_army_mode(obs, state):
    now = state['now']
    record = state['army']
    army = army_units(obs, state)
    threat = state['home_threat']
    dwell = now - record['mode_at']
    if threat['active']:
        recall = record['mode'] in ['gather', 'regroup', 'retreat', 'defend'] or threat['ratio'] < 1.2 and not winning_elsewhere(state)
        if recall:
            if record['mode'] == 'attack':
                begin_retreat(obs, state, 'home_defense_recall')
            set_army_mode(state, 'defend', 'enemy_weight_near_base')
            return
    if record['mode'] == 'defend':
        if now - state['defense']['last_threat_at'] >= 5:
            set_army_mode(state, 'gather', 'home_quiet_after_defense')
        return
    if record['mode'] in ['gather', 'regroup']:
        kind = launch_readiness(obs, state, army)
        if kind and record['mode'] == 'regroup' and now - record['regroup_since'] < 30 and kind not in ['counterattack', 'threat_clear_counter']:
            record['reason'] = 'regroup_minimum_30s'
            return
        if kind:
            launch_army(obs, state, army, kind)
        else:
            record['reason'] = 'awaiting_overseer' if lookup(obs).get('awaiting_overseer') else 'awaiting_launch_condition'
        return
    if record['mode'] == 'retreat':
        staging = staging_point(obs, state)
        home = combat_supply(nearby(army, staging, 15)) / max(1, combat_supply(army))
        if home >= 0.7 or dwell >= 45 or not army:
            set_army_mode(state, 'regroup', 'retreat_arrived')
        return
    # attack
    if not army:
        set_army_mode(state, 'regroup', 'army_lost')
        return
    front = army_front(obs, state, army)
    record['front'] = front
    metrics = engagement_metrics(obs, state, army, front)
    record['metrics'] = metrics
    launch = record['launch']
    if launch:
        if metrics['contact'] and launch['contact_at'] is None:
            launch['contact_at'] = now
        if launch['enemy_half_at'] is None and not in_our_half(obs, front):
            launch['enemy_half_at'] = now
    if metrics['contact']:
        if metrics['ratio'] < 0.7:
            if record['bad_since'] is None:
                record['bad_since'] = now
            if metrics['arrived'] >= 0.7 and now - record['bad_since'] >= 4 and dwell >= 8:
                begin_retreat(obs, state, 'ratio_below_0_7_for_4s')
                return
            if metrics['arrived'] < 0.7:
                column = median_point(army, front)
                record['rendezvous'] = toward(obs, front, column, 5, 0)
        else:
            record['bad_since'] = None
            if metrics['ratio'] >= 1.0 or metrics['arrived'] >= 0.7:
                record['rendezvous'] = None
        if metrics['lost'] >= 0.4 * metrics['reference'] and metrics['killed'] < 0.5 * metrics['lost'] and dwell >= 8:
            begin_retreat(obs, state, 'lost_40_percent_in_20s')
            return
        if metrics['mean_hp'] < 0.35 and dwell >= 8:
            begin_retreat(obs, state, 'mean_hp_below_35_percent')
            return
    else:
        record['bad_since'] = None
        record['rendezvous'] = None
    target_rec = record['target']
    stale = target_rec and now - target_rec['selected_at'] >= 10 and not metrics['contact'] and target_rec['kind'] in ['site', 'grid']
    if target_done(obs, state, target_rec, front) or stale:
        value = sum(weight(u) for u in army)
        record['target'] = select_target(obs, state, front, value, sum(u['unit_type'] == 688 for u in army), None)
        if launch:
            launch['target'] = record['target']['key']
    record['reason'] = 'engaging' if metrics['contact'] else 'advancing'


# ---------------------------------------------------------------------------
# Squads (M9/M10, C8): flank squad and Zergling hunters
# ---------------------------------------------------------------------------

def home_defense_needs_squads(state):
    # CR-4 / plan end_game fallback (M3): enemy at our bases with the home force ratio below 1.2,
    # or the main army already defending, recalls squads; squads are never formed meanwhile.
    threat = state['home_threat']
    return threat['active'] and (threat['ratio'] < 1.2 or state['army']['mode'] == 'defend')


def dissolve_squad(state, squads, name, members, reason):
    # A recalled squad becomes home guard (M2 leash: walk home, engage within 25 of a townhall)
    # until the defense episode ends; other dissolutions merge back into the main army.
    recalled = reason == 'home_defense_recall'
    for u in members:
        state['roles'][str(u['tag'])] = 'home' if recalled else 'army'
        if recalled:
            state['squad_recalled'][str(u['tag'])] = state['now']
    squads.pop(name)
    state['squad_retry_at'] = state['now'] + 60
    state['last_squad_end'] = {'at': state['now'], 'squad': name, 'reason': reason}


def manage_squads(obs, state):
    now = state['now']
    phase = state['phase']
    squads = state['squads']
    recall = home_defense_needs_squads(state)
    for name, squad in list(squads.items()):
        members = [own_unit(obs, t) for t in squad['tags']]
        members = [u for u in members if u is not None]
        value = sum(unit_value(u) for u in members)
        late = phase in ['late_game', 'end_game']
        if recall:
            dissolve_squad(state, squads, name, members, 'home_defense_recall')
        elif not members:
            dissolve_squad(state, squads, name, members, 'no_members')
        elif not late:
            dissolve_squad(state, squads, name, members, 'phase_' + phase)
        elif phase != 'end_game' and (name == 'hunter' or squad.get('purpose') == 'end_game_flank'):
            # A depletion end_game that recovered to late_game keeps only AD8 raid squads.
            dissolve_squad(state, squads, name, members, 'end_game_left')
        elif value < 0.5 * squad['start_value'] and name == 'flank':
            dissolve_squad(state, squads, name, members, 'lost_half_value')
    if recall or state['home_threat']['active']:
        return
    army = army_units(obs, state)
    own_towns = len(owned_sites(obs, state))
    raid_due = phase == 'late_game' and state['intel']['enemy_town_count'] >= own_towns + 2 and state['army']['mode'] in ['gather', 'regroup']
    if (phase == 'end_game' or raid_due) and 'flank' not in squads and now >= state.get('squad_retry_at', 0) and combat_supply(army) >= 100:
        total = sum(unit_value(u) for u in army)
        pool = sorted([u for u in army if u['unit_type'] in [110, 109, 688, 107]],
                      key=lambda u: (u['unit_type'] not in [110, 109], u['unit_type'] == 107, u['tag']))
        chosen = []
        for u in pool:
            if sum(unit_value(c) for c in chosen) >= 0.30 * total:
                break
            chosen.append(u)
        if combat_supply(chosen) >= 30 and sum(unit_value(c) for c in chosen) <= 0.36 * total:
            squads['flank'] = {'tags': [u['tag'] for u in chosen], 'start_value': sum(unit_value(c) for c in chosen),
                               'target': None, 'status': 'move', 'formed_at': now, 'fallback_until': 0,
                               'purpose': 'raid' if raid_due and phase != 'end_game' else 'end_game_flank'}
            for u in chosen:
                state['roles'][str(u['tag'])] = 'flank'
    if phase == 'end_game':
        lings = [u for u in ready(obs, [105]) if state['roles'].get(str(u['tag'])) in ['army', 'hunter'] and not is_morphing(u, state)]
        if lings:
            squad = squads.setdefault('hunter', {'tags': [], 'start_value': 0, 'target': None, 'status': 'move',
                                                 'formed_at': now, 'fallback_until': 0, 'purpose': 'hunt_structures'})
            for u in lings:
                if u['tag'] not in squad['tags']:
                    squad['tags'].append(u['tag'])
                state['roles'][str(u['tag'])] = 'hunter'
            squad['start_value'] = max(squad['start_value'], sum(unit_value(u) for u in lings))


def squad_target(obs, state, squad, loc, name):
    now = state['now']
    main = state['army']['target']
    avoid = {'x': main['x'], 'y': main['y']} if main else None
    if name == 'hunter':
        structures = [e for e in state['enemy_buildings'].values() if e['unit_type'] not in [98, 99]
                      and not static_defense_near(state, e, 10)
                      and sum(weight(m) for m in state['enemy_mobile'].values() if now - m['seen'] <= 30 and distance2(m, e) <= 144) <= 1]
        if structures:
            chosen = min(structures, key=lambda e: (distance2(e, loc), e['tag']))
            return target_record('building', 'building_' + str(chosen['tag']), chosen, now)
        owned = owned_sites(obs, state)
        sites = [s for s in expansion_sites(obs) if s['key'] not in owned]
        if sites:
            chosen = min(sites, key=lambda s: (state['site_clear'].get(s['key'], -999), distance2(s, loc), s['index']))
            return target_record('site', chosen['key'], chosen, now)
        return grid_target(obs, state)
    value = sum(weight(own_unit(obs, t)) for t in squad['tags'] if own_unit(obs, t))
    if squad.get('purpose') == 'raid':
        last_army = [e for e in state['enemy_mobile'].values() if weight(e) > 0]
        anchor = median_point(last_army, enemy_start(obs)) if last_army else enemy_start(obs)
        towns = [e for e in state['enemy_buildings'].values() if e['unit_type'] in TOWNS]
        if towns:
            chosen = max(towns, key=lambda e: (distance2(e, anchor), -e['tag']))
            return target_record('building', 'building_' + str(chosen['tag']), chosen, now)
    return select_target(obs, state, loc, value, 0, avoid)


def squad_actions(obs, state, out, name, squad, packets):
    now = state['now']
    members = [own_unit(obs, t) for t in squad['tags']]
    members = [u for u in members if u is not None and available_actor(state, u) and not is_morphing(u, state)]
    if not members:
        return
    loc = median_point(members, members[0])
    if squad['target'] is None or target_done(obs, state, squad['target'], loc) or now - squad['target']['selected_at'] >= 90:
        squad['target'] = squad_target(obs, state, squad, loc, name)
    goal = point(obs, squad['target']['x'], squad['target']['y']) if squad['target'] else staging_point(obs, state)
    enemies = [e for e in enemies_near(obs, state, loc, 18) if weight(e) > 0]
    value = sum(weight(u) for u in members)
    threat_value = sum(weight(e) for e in enemies)
    if name == 'hunter':
        danger = [e for e in enemies if weight(e) > 1 and distance2(e, loc) <= 100]
        flee = bool(danger)
    else:
        flee = threat_value > 0 and value / threat_value < 0.7
    if flee:
        squad['fallback_until'] = now + 10
        squad['target'] = None
    if now < squad['fallback_until']:
        squad['status'] = 'fallback'
        main_front = state['army']['front'] if state['army']['mode'] == 'attack' and state['army']['front'] else staging_point(obs, state)
        for u in members:
            command(obs, state, out, u, 'move', main_front, False)
        return
    squad['status'] = 'attack'
    for u in members:
        if u['unit_type'] == 688 and ravager_bile(obs, state, out, u):
            continue
        local = [e for e in nearby(obs['enemy_units'], u, 9) if can_hit(u, e)]
        if name == 'hunter':
            structures = [e for e in local if e['is_structure']]
            workers = [e for e in local if e['unit_type'] in WORKERS]
            victim = nearest(workers, u) or nearest(structures, u)
            if victim:
                command(obs, state, out, u, 'attack', target(victim), False)
                continue
        move_near(obs, state, out, u, goal, 'attack', 4, False)


# ---------------------------------------------------------------------------
# Unit control: targeting (M7), spacing (M8), defense (M3), leash (M2), reinforcements (M1)
# ---------------------------------------------------------------------------

def focus_rank(enemy):
    typ = enemy['unit_type']
    return FOCUS_PRIORITY.index(typ) if typ in FOCUS_PRIORITY else len(FOCUS_PRIORITY)


def choose_weapon_target(obs, state, unit, enemies, packets):
    candidates = [e for e in nearby(enemies, unit, 10) if can_hit(unit, e) and (weight(e) > 0 or e['unit_type'] in WORKERS or e['is_structure'])]
    mobile = [e for e in candidates if not e['is_structure'] and weight(e) > 0]
    if mobile:
        # Static defense is focused only once the enemy army within 10 of it is dead (bile excepted).
        candidates = [e for e in candidates if not e['is_structure'] or not nearby(mobile, e, 10)]
    candidates.sort(key=lambda e: (e['is_structure'], weight(e) <= 0, focus_rank(e), e['health'] + e.get('shield', 0), distance2(unit, e), e['tag']))
    for enemy in candidates:
        key = str(enemy['tag'])
        budget = 1.5 * (enemy['health'] + enemy.get('shield', 0))
        if packets.get(key, 0) >= budget:
            continue
        packets[key] = packets.get(key, 0) + {105: 5, 110: 16, 107: 12, 688: 16, 126: 8, 112: 14, 109: 35}.get(unit['unit_type'], 8)
        return enemy
    return None


def ranged_spacing_control(obs, state, out, unit, enemies, screen_units):
    # M8: Hydras/Ravagers hold 2-3 tiles behind the Roach/Ultra front.
    if unit['unit_type'] not in [107, 688]:
        return False
    key = str(unit['tag'])
    previous = state.setdefault('spacing_steps', {}).get(key, -999)
    if state['now'] - previous < 3:
        return False
    melee = [e for e in nearby(enemies, unit, 2.5) if e['unit_type'] in [105, 9, 109]]
    screen = [u for u in nearby(screen_units, unit, 8) if u['unit_type'] in [110, 109] and health(u) >= 0.4]
    if melee and screen:
        goal = toward(obs, unit, center(melee, unit), -3, 0)
        if command(obs, state, out, unit, 'move', goal, False):
            state['spacing_steps'][key] = state['now']
            return True
    threats = [e for e in enemies if potential_harm(e, unit)]
    enemy = nearest(threats, unit)
    front = nearest(screen, enemy) if enemy and screen else None
    if front and distance(unit, enemy) + 2 < distance(front, enemy) and distance(unit, enemy) > 5:
        return False
    if front and distance(unit, enemy) + 1 < distance(front, enemy):
        goal = toward(obs, front, enemy, -2.5, 0)
        if command(obs, state, out, unit, 'move', goal, False):
            state['spacing_steps'][key] = state['now']
            return True
    return False


def fight_micro(obs, state, out, unit, packets, allies, fallback):
    # Engagement micro for army/defense: bile, spacing, focus for ranged, attack-move for melee/frontline.
    if unit['unit_type'] == 688 and ravager_bile(obs, state, out, unit):
        return True
    enemies = [e for e in nearby(obs['enemy_units'], unit, 11) if weight(e) > 0 or e['is_structure'] or e['unit_type'] in WORKERS]
    if not enemies:
        return False
    if ranged_spacing_control(obs, state, out, unit, enemies, allies):
        return True
    if unit['unit_type'] in [107, 112, 126]:
        victim = choose_weapon_target(obs, state, unit, enemies, packets)
        if victim:
            command(obs, state, out, unit, 'attack', target(victim), False)
            return True
    if unit['unit_type'] == 105 and any(e['unit_type'] == 9 for e in nearby(enemies, unit, 6)):
        command(obs, state, out, unit, 'move', toward(obs, unit, nearest(enemies, unit), -6, 0), True)
        return True
    ground = [e for e in enemies if not e['is_flying'] and weight(e) > 0] or [e for e in enemies if not e['is_flying']]
    goal = position(nearest(ground, unit)) if ground else fallback
    move_near(obs, state, out, unit, goal, 'attack', 2, False)
    return True


def segment_distance(loc, start, end):
    # Straight-line distance from loc to the segment start -> end (no pathing data, capability gap).
    dx = end['x'] - start['x']
    dy = end['y'] - start['y']
    length2 = dx * dx + dy * dy
    if length2 <= 0.0001:
        return distance(loc, start)
    t = max(0, min(1, ((loc['x'] - start['x']) * dx + (loc['y'] - start['y']) * dy) / length2))
    return distance(loc, {'x': start['x'] + t * dx, 'y': start['y'] + t * dy})


def home_defense_enemies(obs, state):
    # Visible enemy combat units within 25 of an own townhall (the parent defend_actions set).
    towns = [u for u in obs['own_units'] if u['unit_type'] in TOWNS and u['build_progress'] > 0]
    return [e for e in obs['enemy_units'] if weight(e) > 0 and any(distance2(e, b) <= 625 for b in towns)]


def defending_units(obs, state):
    return [u for u in ready(obs, list(MOBILE)) if state['roles'].get(str(u['tag'])) in ['army', 'home'] and not is_morphing(u, state)]


def local_defense_ratio(obs, state, loc, base, enemies):
    # M11 local ratio: army + home units within 20 of the threat point plus Queens/Spines/Spores within 12 of
    # the threatened base, against the visible enemy weight near our bases.
    enemy = sum(weight(e) for e in enemies)
    if enemy <= 0:
        return 999
    own = sum(weight(u) for u in nearby(defending_units(obs, state), loc, 20))
    if base is not None:
        own += sum(weight(u) for u in nearby(ready(obs, [126, 98, 99]), base, 12))
    return own / enemy


def defense_rally_point(obs, state, base, loc):
    # M11: 6 tiles from the nearest own Spine cluster (else the threatened townhall) toward our start.
    start = obs['map']['start']
    towns = [u for u in obs['own_units'] if u['unit_type'] in TOWNS and u['build_progress'] > 0]
    anchor_base = base or nearest(towns, loc) or start
    spines = nearby(ready(obs, [98]), anchor_base, 14)
    cluster = center(spines, anchor_base) if spines else position(anchor_base)
    gap = distance(cluster, start)
    return toward(obs, cluster, start, min(6, max(0, gap - 3)), 0) if gap > 1 else point(obs, cluster['x'], cluster['y'])


def structures_under_attack(obs, state, enemies):
    # Townhalls and tech structures that lost HP since their last full reading with an enemy within 12.
    rows = []
    for u in obs['own_units']:
        typ = u['unit_type']
        if not u['is_structure'] or typ not in TOWNS and typ not in BUILDINGS or typ in [88, 98, 99]:
            continue
        rec = state['structure_damage'].get(str(u['tag']))
        if rec and u['health'] < rec['health'] and nearby(enemies, u, 12):
            rows.append(u)
    return rows


def update_defense_concentration(obs, state):
    # C7/M11: in defend mode against a large threat (>= 16 WEIGHTS) with a local ratio < 1.0, or whenever the
    # AD12 behind state is active, the army gathers at defense_rally and engages as one group. The record is
    # cleared when defend mode ends.
    now = state['now']
    if state['army']['mode'] != 'defend':
        state['defense_concentration'] = None
        return
    threat = state['home_threat']
    enemies = home_defense_enemies(obs, state)
    base = own_unit(obs, threat['base'])
    loc = threat['point'] or position(obs['map']['start'])
    ratio = local_defense_ratio(obs, state, loc, base, enemies)
    conc = state['defense_concentration']
    if conc is None:
        large = threat['enemy'] >= CONCENTRATE_ENEMY_WEIGHT and ratio < 1.0
        if not (large or state['behind']['active']) or not enemies:
            return
        conc = {'since': now, 'rally': defense_rally_point(obs, state, base, loc), 'base': threat['base'],
                'trigger': 'large_threat' if large else 'behind', 'gathered_supply': 0, 'ratio': 0,
                'enemy_center': None, 'engaged_at': None, 'reason': None, 'released': [], 'reanchors': 0}
        state['defense_concentration'] = conc
        milestone(state, 'first_defense_concentration', {'enemy': round(threat['enemy'], 1), 'ratio': round(ratio, 2)})
    else:
        reanchor_defense_rally(obs, state, conc, threat, base, loc, enemies)
    enemy_center = center(enemies, loc) if enemies else conc['enemy_center'] or position(loc)
    defenders = defending_units(obs, state)
    total = combat_supply(defenders)
    gathered = nearby(defenders, conc['rally'], 8)
    conc.update(enemy_center=enemy_center, gathered_supply=combat_supply(gathered), ratio=round(ratio, 2),
                defending_supply=total)
    if conc['engaged_at'] is not None:
        release_defenders(obs, state, conc, defenders, enemies)
        return
    reason = None
    enemy_weight = sum(weight(e) for e in enemies)
    attacked = structures_under_attack(obs, state, enemies)
    static = sum(weight(u) for s in attacked for u in nearby(ready(obs, [98, 99, 126]), s, 12))
    if total > 0 and combat_supply(gathered) >= 0.7 * total:
        reason = 'gathered_70_percent'
    elif now - conc['since'] >= 15:
        reason = 'timeout_15s'
    elif nearby(enemies, conc['rally'], 8):
        reason = 'enemy_at_rally'
    elif attacked and enemy_weight > 0 and (sum(weight(u) for u in gathered) + static) / enemy_weight >= 0.8:
        reason = 'structure_attacked_ratio_0_8'
    elif ratio >= 1.0:
        reason = 'local_ratio_recovered'
    if reason:
        conc.update(engaged_at=now, reason=reason)
        release_defenders(obs, state, conc, defenders, enemies)


def reanchor_defense_rally(obs, state, conc, threat, base, loc, enemies):
    # CR-8: the rally follows the live threat. It is recomputed when home_threat.base changes or the nearest
    # visible home enemy is > 15 tiles from it; 'since' is kept so a base switch never extends the 15 s gather.
    if not enemies:
        return
    moved = threat['base'] is not None and threat['base'] != conc['base']
    far = distance2(nearest(enemies, conc['rally']), conc['rally']) > 225
    if not (moved or far):
        return
    rally = defense_rally_point(obs, state, base, loc)
    if threat['base'] is not None:
        conc['base'] = threat['base']
    if distance2(rally, conc['rally']) > 9:
        conc['rally'] = rally
        conc['reanchors'] = conc.get('reanchors', 0) + 1
        conc['reanchored_at'] = state['now']


def defense_contact(unit, enemies, enemy_center):
    # M11 contact rule: within 15 of the enemy centre or within 10 of any visible home enemy.
    return distance2(unit, enemy_center) <= 225 or bool(nearby(enemies, unit, 10))


def release_defenders(obs, state, conc, defenders, enemies):
    # CR-8: once engaged, a defender is released (keeps advancing on the live threat) when it stands within 8 of
    # the rally, is in contact, or is within 20 of the already released group. Released units are never recalled
    # to the rally. Every arrival is judged on its own, so a pending cohort never holds back later units.
    # Lifecycle: tags of units that are no longer defenders are dropped here each tick; the whole record is
    # cleared with defense_concentration when defend mode ends.
    alive = {}
    for u in defenders:
        alive[u['tag']] = u
    released = [tag for tag in conc.get('released', []) if tag in alive]
    group = [alive[tag] for tag in released]
    group_center = center(group, conc['rally']) if group else None
    enemy_center = conc['enemy_center'] or conc['rally']
    for u in defenders:
        if u['tag'] in released:
            continue
        joined = distance2(u, conc['rally']) <= 64 or bool(enemies) and defense_contact(u, enemies, enemy_center)
        if not joined and group_center is not None and distance2(u, group_center) <= 400:
            joined = True
        if joined:
            released.append(u['tag'])
    conc['released'] = released


def engage_goal(obs, unit, enemies, enemy_center):
    # Attack-move goal for a released defender: the centre of the visible enemy cluster nearest to it (the
    # enemy centre when the enemies stand together).
    enemy = nearest(enemies, unit)
    if enemy is None:
        return position(enemy_center)
    return center(nearby(enemies, enemy, 10), enemy)


def advance_on_threat(obs, state, out, unit, goal):
    # CR-8: keep one attack order toward the threat. A new order is only sent when the goal moved more than
    # 4 tiles from the last attack target or the unit went idle, so an advancing unit is not re-ordered every tick.
    previous = state['commands'].get(str(unit['tag']))
    if (previous and previous['kind'] == 'attack' and previous['target'].get('kind') == 'point'
            and distance2(previous['target'], goal) <= 16 and not unit['is_idle']):
        return
    move_near(obs, state, out, unit, goal, 'attack', 3, False)


def unit_local_ratio(obs, state, unit, enemies):
    near_enemies = nearby(enemies, unit, 10)
    enemy = sum(weight(e) for e in near_enemies)
    if enemy <= 0:
        return 999
    allies = nearby(defending_units(obs, state), unit, 10) + nearby(ready(obs, [126, 98, 99]), unit, 10)
    return sum(weight(u) for u in allies) / enemy


def move_to_rally(obs, state, out, unit, rally, enemy_center):
    # M11: 'move' when the enemy centre is > 12 from the straight line to the rally, otherwise attack-move.
    kind = 'move' if segment_distance(enemy_center, unit, rally) > 12 else 'attack'
    move_near(obs, state, out, unit, rally, kind, 3, False)


def concentrated_defense_actions(obs, state, out, unit, packets, allies, conc):
    # Returns True when the unit was handled by the M11 concentration rules.
    enemies = home_defense_enemies(obs, state)
    if not enemies or conc['enemy_center'] is None:
        return False
    rally = conc['rally']
    enemy_center = conc['enemy_center']
    in_contact = defense_contact(unit, enemies, enemy_center)
    if conc['engaged_at'] is None:
        if in_contact:
            if unit_local_ratio(obs, state, unit, enemies) >= 0.8:
                near = nearby(enemies, unit, 12)
                if near and fight_micro(obs, state, out, unit, packets, allies, position(enemy_center)):
                    return True
                move_near(obs, state, out, unit, position(enemy_center), 'attack', 3, False)
                return True
            command(obs, state, out, unit, 'move', rally, False)
            return True
        move_to_rally(obs, state, out, unit, rally, enemy_center)
        return True
    # Engaged (CR-8): released units keep advancing on the live threat until contact; units that have not joined
    # yet (new or far behind the group) go to the current rally first and are released on arrival.
    if unit['tag'] not in conc.get('released', []) and not in_contact:
        move_to_rally(obs, state, out, unit, rally, enemy_center)
        return True
    goal = engage_goal(obs, unit, enemies, enemy_center)
    near = nearby(enemies, unit, 12)
    if near and fight_micro(obs, state, out, unit, packets, allies, goal):
        return True
    advance_on_threat(obs, state, out, unit, goal)
    return True


def update_behind(obs, state):
    # C7/AD12: behind when the parent 60 s visible estimate >= 1.4 x our army WEIGHTS for 20 s after 7:00; leaves
    # below 1.1 for 20 s. Effects: M11 concentration in defend mode and 2 forward Spines (static_goal).
    now = state['now']
    behind = state['behind']
    ours = max(1, sum(weight(u) for u in army_units(obs, state)))
    estimate = enemy_army_estimate(state)
    ratio = estimate / ours if estimate is not None else 0
    behind['ratio'] = round(ratio, 2)
    above = now >= 420 and ratio >= 1.4
    below = ratio < 1.1
    behind['above_since'] = (behind['above_since'] if behind['above_since'] is not None else now) if above else None
    behind['below_since'] = (behind['below_since'] if behind['below_since'] is not None else now) if below else None
    if not behind['active'] and above and now - behind['above_since'] >= 20:
        behind.update(active=True, since=now)
        milestone(state, 'behind_enter', {'ratio': behind['ratio']})
    elif behind['active'] and below and now - behind['below_since'] >= 20:
        behind.update(active=False, since=now)
    forward = forward_bases(obs, state)
    if forward:
        ground = [e for e in obs['enemy_units'] if weight(e) > 0 and not e['is_flying'] and not e['is_structure']
                  and distance2(e, forward[0]) <= 1600]
        if ground:
            behind['forward_seen_at'] = now


def defend_actions(obs, state, out, unit, packets, allies):
    conc = state['defense_concentration']
    if conc is not None and concentrated_defense_actions(obs, state, out, unit, packets, allies, conc):
        return
    threat = state['home_threat']
    towns = [u for u in obs['own_units'] if u['unit_type'] in TOWNS and u['build_progress'] > 0]
    hold = threat['point'] or staging_point(obs, state)
    enemies = [e for e in obs['enemy_units'] if weight(e) > 0 and any(distance2(e, b) <= 625 for b in towns)]
    base = own_unit(obs, threat['base'])
    if base and enemies:
        spines = nearby(ready(obs, [98]), base, 14)
        structures = [u for u in obs['own_units'] if u['is_structure']]
        closest = min(distance2(e, s) for e in enemies for s in structures) if structures else 0
        if spines and closest > 100 and distance2(unit, center(enemies, base)) > 64:
            line = toward(obs, center(spines, base), base, 4, 0)
            move_near(obs, state, out, unit, line, 'attack', 3, False)
            return
    near = [e for e in enemies if distance2(e, unit) <= 144]
    if near and fight_micro(obs, state, out, unit, packets, allies, hold):
        return
    goal = position(nearest(enemies, unit)) if enemies else hold
    move_near(obs, state, out, unit, goal, 'attack', 3, False)


def home_guard_actions(obs, state, out, unit, packets):
    # M2 leash: home units only engage enemies within 25 of a townhall and return beyond 30.
    towns = [u for u in obs['own_units'] if u['unit_type'] in TOWNS and u['build_progress'] > 0]
    if not towns:
        return
    enemies = [e for e in obs['enemy_units'] if can_hit(unit, e) and (weight(e) > 0 or e['unit_type'] in WORKERS and state['home_damage'])
               and any(distance2(e, b) <= 625 for b in towns)]
    if not any(distance2(unit, b) <= 900 for b in towns):
        command(obs, state, out, unit, 'move', home_post(obs, state, unit), True)
        return
    if enemies:
        if unit['unit_type'] == 105 and ling_surround(obs, state, out, unit, enemies):
            return
        victim = choose_weapon_target(obs, state, unit, enemies, packets) or nearest(enemies, unit)
        command(obs, state, out, unit, 'attack', target(victim), False)
        return
    move_near(obs, state, out, unit, home_post(obs, state, unit), 'attack', 4, False)


def home_post(obs, state, unit):
    towns = sorted(operational_townhalls(obs, state), key=lambda b: (distance2(b, obs['map']['start']), b['tag']))
    if not towns:
        return position(obs['map']['start'])
    if unit['unit_type'] == 105:
        natural = own_natural(obs)['natural']
        base = nearest([t for t in towns if natural and distance2(t, natural) <= 36], natural) if natural else None
        return toward(obs, base or towns[0], obs['map']['center'], 6, (unit['tag'] % 5) - 2)
    return toward(obs, towns[0], obs['map']['center'], 4, (unit['tag'] % 3) - 1)


def ling_surround(obs, state, out, unit, enemies):
    ground = [e for e in nearby(enemies, unit, 10) if not e['is_flying'] and weight(e) > 0]
    allies = [u for u in nearby(ready(obs, [105]), unit, 10) if state['roles'].get(str(u['tag'])) == 'home']
    splash = any(e['unit_type'] in [9, 688, 502, 503] for e in nearby(obs['enemy_units'], unit, 10))
    if not ground or len(ground) > 2 or len(allies) < 2 * len(ground) or splash or health(unit) < 0.35:
        return False
    enemy = nearest(ground, unit)
    side = 2 if unit['tag'] % 2 else -2
    flank = toward(obs, enemy, state['home_point'] or obs['map']['start'], 0, side)
    if distance2(unit, flank) <= 6.25 or distance2(unit, enemy) <= 4:
        command(obs, state, out, unit, 'attack', target(enemy), False)
    else:
        command(obs, state, out, unit, 'move', flank, False)
    return True


def dispatch_reinforcements(obs, state, army, front):
    # M1: staged reinforcements leave in groups of >= 8 supply or after 20 s; each unit is tracked to arrival.
    now = state['now']
    staged = [u for u in army if str(u['tag']) in state['staging_since']]
    if not staged:
        return
    oldest = min(state['staging_since'][str(u['tag'])] for u in staged)
    if combat_supply(staged) >= 8 or now - oldest >= 20:
        for u in staged:
            state['transit'][str(u['tag'])] = now
            state['staging_since'].pop(str(u['tag']), None)


def reinforcement_actions(obs, state, out, unit, front, staging):
    key = str(unit['tag'])
    d2 = distance2(unit, front)
    if d2 <= 400:
        state['transit'].pop(key, None)
        state['staging_since'].pop(key, None)
        return False
    if key in state['transit'] or d2 <= 1225:
        state['staging_since'].pop(key, None)
        move_near(obs, state, out, unit, front, 'attack', 4, False)
        return True
    if distance2(unit, staging) <= 64:
        state['staging_since'].setdefault(key, state['now'])
        return True
    state['staging_since'].pop(key, None)
    move_near(obs, state, out, unit, staging, 'attack', 4, False)
    return True


def detector_control(obs, state, out, unit):
    threats = [e for e in nearby(obs['enemy_units'], unit, 9) if e['unit_type'] in ANTI_AIR or can_hit(e, unit)]
    if threats:
        command(obs, state, out, unit, 'move', toward(obs, unit, nearest(threats, unit), -8, 0), True)
        return
    record = state['army']
    if record['mode'] == 'attack' and record['front'] and record['target']:
        goal = toward(obs, record['front'], record['target'], -4, 0)
    elif record['mode'] == 'defend':
        goal = state['home_threat']['point'] or staging_point(obs, state)
    else:
        goal = staging_point(obs, state)
    move_near(obs, state, out, unit, goal, 'move', 2, False)


def air_wing_control(obs, state, out, unit, packets, goal):
    hydras = [u for u in ready(obs, [107]) if state['roles'].get(str(u['tag'])) in ['army', 'home']]
    cover = nearest(hydras, unit)
    air = [e for e in nearby(obs['enemy_units'], unit, 10) if e['is_flying'] and weight(e) > 0]
    if air and (cover is None or distance2(cover, unit) <= 225):
        victim = choose_weapon_target(obs, state, unit, air, packets)
        if victim:
            command(obs, state, out, unit, 'attack', target(victim), False)
            return
    anchor = center(nearby(hydras, cover, 10), cover) if cover else goal
    rest = toward(obs, anchor, goal, -2, 0) if cover else goal
    move_near(obs, state, out, unit, rest, 'attack' if air else 'move', 2, False)


def army_unit_actions(obs, state, out, unit, packets, army, front, staging):
    record = state['army']
    mode = record['mode']
    key = str(unit['tag'])
    if mode == 'defend':
        defend_actions(obs, state, out, unit, packets, army)
        return
    if mode == 'retreat':
        move_near(obs, state, out, unit, staging, 'move', 5, False)
        return
    if mode in ['gather', 'regroup']:
        if health(unit) < 0.5:
            queens = [q for q in ready(obs, [126]) if distance2(q, unit) <= 1600]
            if queens:
                move_near(obs, state, out, unit, position(nearest(queens, unit)), 'move', 3, False)
                return
        near = [e for e in obs['enemy_units'] if weight(e) > 0 and distance2(e, unit) <= 100 and within_leash(obs, e, 25)]
        if near and fight_micro(obs, state, out, unit, packets, army, staging):
            return
        slot = toward(obs, staging, obs['map']['center'], 0, (unit['tag'] % 7) - 3)
        move_near(obs, state, out, unit, slot, 'attack', 4, False)
        return
    # attack mode
    goal = point(obs, record['target']['x'], record['target']['y']) if record['target'] else staging
    if unit['unit_type'] == 112:
        air_wing_control(obs, state, out, unit, packets, front)
        return
    if reinforcement_actions(obs, state, out, unit, front, staging):
        return
    if fight_micro(obs, state, out, unit, packets, army, goal):
        return
    contact = record.get('metrics') and record['metrics']['contact']
    if health(unit) < 0.3 and not contact:
        move_near(obs, state, out, unit, toward(obs, front, goal, -6, 0), 'move', 3, False)
        return
    rendezvous = record['rendezvous']
    if rendezvous and distance2(unit, goal) < distance2(rendezvous, goal):
        move_near(obs, state, out, unit, rendezvous, 'attack', 3, False)
        return
    move_near(obs, state, out, unit, goal, 'attack', 4, False)


def combat_actions(obs, state):
    out = []
    packets = {}
    record = state['army']
    army = army_units(obs, state)
    staging = staging_point(obs, state)
    front = record['front'] if record['mode'] == 'attack' and record['front'] else army_front(obs, state, army)
    if record['mode'] == 'attack':
        dispatch_reinforcements(obs, state, army, front)
    for name, squad in list(state['squads'].items()):
        squad_actions(obs, state, out, name, squad, packets)
    ordered = sorted(ready(obs, list(MOBILE) + [129]), key=lambda u: (u['unit_type'] not in [110, 109, 105], u['unit_type'] == 129, u['tag']))
    for unit in ordered:
        role = state['roles'].get(str(unit['tag']))
        if not available_actor(state, unit) or is_morphing(unit, state):
            continue
        if role in ['scout', 'escort', 'flank', 'hunter', 'morph']:
            continue
        if unit['unit_type'] == 129:
            detector_control(obs, state, out, unit)
        elif role == 'home':
            if record['mode'] == 'defend':
                defend_actions(obs, state, out, unit, packets, army)
            else:
                home_guard_actions(obs, state, out, unit, packets)
        else:
            army_unit_actions(obs, state, out, unit, packets, army, front, staging)
    # Policy state memory of spacing steps is keyed by unit tag; prune dead tags here.
    alive = lookup(obs)['own']
    state['spacing_steps'] = {k: v for k, v in state.get('spacing_steps', {}).items() if int(k) in alive}
    return result(state, out)


CONDITIONS = {}
ACTIONS = {'observe_world': observe_world, 'choose_plan': choose_plan, 'macro_actions': macro_actions,
           'queen_actions': queen_actions, 'scout_actions': scout_actions,
           'harvest_actions': harvest_actions, 'combat_actions': combat_actions}
