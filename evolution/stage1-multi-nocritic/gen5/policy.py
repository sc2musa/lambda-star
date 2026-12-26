"""stage1-multi-nocritic-gen5 (editing parent initial).

Port method (plan C01): this file starts from a byte copy of stage1-multi-nocritic-gen4's policy.py (the parent
initial plus the gen3 and gen4 game-tested deltas), exactly as gen4 started from gen3. Every
gen4 function that the plan does not name is unchanged. gen5 changes on top of that copy:
  C02 read-branch economy: drone window to 20/22, a latched roach cut at 225 s or on a sighted army, 1-2
      conditional natural spines, 3 Queens, gas throttle (allin_defense_production, read_larva_choice,
      read_cut_active, allin_static_defense, read_spine_goal, queen_target, selected_gas_targets).
  C03 home defense: defend_target with 8 s hysteresis over threat clusters, grouped reinforcements, leash to
      any own structure, Queens that do not trickle (update_defend_target, defend_control, defend_queen_control).
  C04 worker safety without income loss: mine unless a real threat and a safe destination exist
      (worker_threat_assessment, worker_evacuation_actions, emergency_worker_surround, harvest_actions).
  C05 base capacity and worker_target never collapse from a nearby enemy; phase labels are monotonic.
  C06 recovery economy after a base loss, priority rebuild of Pool/Warren/natural, recovery spines.
  C07 bounded new state and review milestones. C08 standard-branch outputs are kept equal to gen4.
gen4 history: pre-max launch discipline, commit check, all-in read, 38/44 standard economy, bounded state.
Weapon ranges, build times, force weights, the enemy time floor, launch margins and the gen5 thresholds
(225 s cut, 20/22 drones, 8 s hysteresis, 0.5 x floor in recovery, 1500 spine gap) are calibration values,
not hidden engine queries. SUCCESS describes scheduling, never command acceptance.
"""
POLICY_API_VERSION = 1
UNIT_TYPES = [104, 105, 106, 89, 86, 151, 103, 116, 100, 101, 88, 97, 91, 90, 126, 110, 107, 688, 687, 129, 128, 99, 98, 94, 92, 112, 87, 138, 137, 502, 503, 114, 108, 9, 118, 117, 109, 102, 8, 111, 499, 93]
TOWNS = [86, 100, 101]
BUILDINGS = [86, 88, 89, 90, 91, 92, 93, 94, 97, 98, 99]
MOBILE = [105, 110, 107, 688, 112, 109]
AIR_WEAPONS = [107, 126, 112, 99, 108]
HARMLESS = [103, 151, 106, 129, 128, 687, 113, 501, 1912, 892, 893, 12, 13, 14, 15, 16, 17]
WORKERS = [104, 116, 45, 84]
WEIGHTS = {'105': 0.5, '9': 1.5, '110': 2, '107': 2.2, '688': 3, '126': 2, '108': 2.5, '112': 2.5, '502': 6, '503': 6, '109': 7, '114': 6, '98': 4, '99': 4, '118': 2, '117': 2.2, '289': 0.5, '111': 3.5, '499': 3, '494': 2}
SUPPLY = {'105': 0.5, '110': 2, '107': 2, '688': 3, '112': 2, '109': 6}
MORPHS = {'100': [150, 100, 0], '101': [200, 150, 0], '688': [25, 75, 1], '129': [50, 50, 0]}
MORPH_ABILITIES = [1216, 1218, 2330, 1448]
# Row: upgrade, producer, research ability, minerals, gas, prior upgrade, prerequisite structure.
# Producer 86 means any idle Hatchery/Lair/Hive (research_producers). C05 adds Overlord speed; C07 adds
# Chitinous Plating, Anabolic Synthesis and melee attacks 1-3.
UPGRADES = [[2, 97, 216, 100, 100, 0, 100], [59, 90, 1192, 100, 100, 0, 89], [134, 91, 1282, 100, 100, 0, 100], [135, 91, 1283, 100, 100, 134, 100], [56, 90, 1189, 150, 150, 0, 89], [60, 90, 1193, 150, 150, 59, 100], [57, 90, 1190, 225, 225, 56, 100], [61, 90, 1194, 200, 200, 60, 101], [58, 90, 1191, 300, 300, 57, 101],
            [62, 86, 1223, 100, 100, 0, 100], [4, 93, 265, 150, 150, 0, 101], [88, 93, 263, 150, 150, 4, 101],
            [53, 90, 1186, 100, 100, 0, 89], [54, 90, 1187, 150, 150, 53, 100], [55, 90, 1188, 200, 200, 54, 101]]
MISSILE_LINE = [56, 57, 58]
ARMOR_LINE = [59, 60, 61]
MELEE_LINE = [53, 54, 55]
DIRECTIONS = [[1, 0], [0.70710678, 0.70710678], [0, 1], [-0.70710678, 0.70710678], [-1, 0], [-0.70710678, -0.70710678], [0, -1], [0.70710678, -0.70710678]]
# C02/M01: weapon ranges (game data constants; the observation has no range field). Center-distance allowance
# 1.5 for ranged units, 2.0 for Zerglings and 2.5 for Ultralisks covers unit radii.
GROUND_RANGE = {'105': 0.5, '110': 4, '688': 6, '107': 5, '126': 5, '109': 1, '98': 7, '104': 0.5, '9': 0.5,
                '108': 3, '502': 8, '503': 8, '114': 10, '494': 7, '111': 9, '499': 9, '45': 0.5, '84': 0.5}
AIR_RANGE = {'107': 5, '126': 7, '112': 6, '99': 7, '108': 3}
RANGE_ALLOWANCE = {'105': 2.0, '109': 2.5}
PACKET_DAMAGE = {'105': 5, '110': 16, '107': 12, '688': 16, '126': 8, '109': 35, '112': 14}
# M01 priority tier 2: high-value casters and ranged cores.
PRIORITY_TARGETS = [111, 499, 502, 503, 688, 494, 126, 107]
# C03/M07 and C04: resource value (minerals + gas) of a single unit for kill/loss accounting.
UNIT_VALUES = {'105': 25, '9': 50, '110': 100, '688': 200, '107': 150, '126': 150, '108': 200, '112': 250,
               '111': 250, '494': 175, '502': 300, '503': 300, '109': 475, '114': 550, '499': 300, '98': 100,
               '99': 75, '104': 50, '106': 100, '129': 150, '89': 200, '97': 150, '91': 150, '90': 75,
               '86': 300, '100': 550, '101': 900, '88': 25, '92': 400, '94': 200, '93': 350}
# C04/A01 and M05: enemy army supply by type.
ARMY_SUPPLY = {'105': 0.5, '9': 0.5, '110': 2, '688': 3, '126': 2, '107': 2, '108': 2, '112': 2, '111': 2,
               '494': 3, '502': 3, '503': 3, '109': 6, '114': 4, '499': 3, '118': 2, '117': 2}
# C04/A01: LotV build times used to infer an enemy structure's start from build_progress (assumption).
BUILD_SECONDS = {'86': 71.4, '97': 39.3}
# C05/S01-S02: units that threaten Overlords.
ANTI_AIR = [126, 107, 99, 108, 112]
# gen4 C02/S06: [game seconds, P2 army value] floor table (calibration values from standard replays).
ENEMY_FLOOR_TABLE = [[240, 0], [360, 1200], [480, 3000], [600, 4200], [720, 5000], [840, 6000]]
# gen4 C03: score_force weights are roughly resource value / 50 (Roach 100 -> 2, Zergling 25 -> 0.5); the
# unseen reserve R (resource value) is converted with this divisor before entering the weighted ratio.
VALUE_PER_WEIGHT = 50
# gen4 C04/AL3: roach cap and spine count while the all-in read is latched.
ALLIN_ROACH_CAP = 16
ALLIN_SPINES = 2
# Reservations a protected all-in spine may displace (it ranks above roaches, spare Queens and lings).
ALLIN_SPINE_OUTRANKS = ['allin_roach', 'spare_queen', 'opening_lings', 'roach_defense_floor', 'allin_spine']
# gen5 C02/R1-R3: read drone window (20 drones, 22 with roaches), latched cut time, drone floor during the cut.
READ_CUT_SECONDS = 225
READ_DRONE_WINDOW = 20
READ_DRONE_CAP = 22
READ_DRONE_FLOOR = 16
READ_FIRST_ROACHES = 4
# gen5 C03/M-DEFEND: hysteresis seconds, clear seconds, switch score factor; structure stakes by type.
DEFEND_HOLD_SECONDS = 8
DEFEND_CLEAR_SECONDS = 2
DEFEND_SWITCH_FACTOR = 2
# Calibration: the 2x override also needs an absolute score gap, so single-ling clusters (score 0.5-1) do not flicker.
DEFEND_SWITCH_GAP = 2
TECH_STAKE_TYPES = [89, 97, 91]
# gen5 C06: recovery window end, recovery spine limit and the remembered-army gap that adds one.
RECOVERY_END_SECONDS = 720
RECOVERY_SPINE_LIMIT = 3
RECOVERY_SPINE_GAP = 1500


def initial_state():
    return {'now': 0, 'previous_tick': 0, 'phase': 'opening', 'mode': 'assemble',
            'mode_at': 0, 'reason': 'opening', 'natural_wait': None,
            'requests': {}, 'builds': {}, 'commands': {}, 'tasks': {}, 'task_serial': 0,
            'roles': {}, 'queen_roles': {}, 'claims': {}, 'worker_idle': {}, 'worker_history': {},
            'town_memory': {}, 'bases': [], 'resources': {}, 'clusters': [], 'breadcrumbs': {},
            'enemy_buildings': {}, 'enemy_mobile': {}, 'enemy_previous': {}, 'own_previous': {},
            'air': False, 'air_at': -999, 'heavy_air': False, 'heavy_at': -999,
            'stealth_points': [], 'tech_seen': False, 'composition': 'default', 'composition_at': -999,
            'home_last_threat': -999, 'home_damage': [], 'failures': [], 'air_retreats': [],
            'scout_losses': [], 'scout_failures': [], 'casts': {}, 'cast_backoff': {},
            'inject_locks': {}, 'heal_locks': {}, 'creep_connections': {},
            'injured': {}, 'core': [], 'reinforcement': [], 'rally': None, 'rally_version': 0,
            'rally_stalls': 0, 'slots': {}, 'assembly_anchor': None, 'assembly_at': 0,
            'objective': None, 'searched': {}, 'waypoint': None, 'waypoint_at': 0,
            'advance_anchor': None, 'advance_at': 0, 'advance_stalls': 0,
            'ready_since': None, 'hold_since': None, 'bad_ratio_since': None,
            'regroup_coherent_since': None, 'rebuild_until': 0, 'launch_kind': None,
            'core_samples': [], 'safe_army_points': [], 'raid': None, 'raid_after': 0,
            'larva_cycle': 0, 'next_transfer': 0, 'gas_imbalance_since': None,
            'next_replacement_check': 0, 'replacement': False, 'critical_replacement': False,
            'expansion_trip': None, 'route_request': None, 'starved_samples': [],
            'milestones': {}, 'offense': {'launches': 0, 'departed': False, 'enemy_half': False,
            'max_forward_distance': 0, 'contact_at': None, 'building_target_at': None,
            'building_hp_loss': 0, 'last_effect': 0}, 'task_outcomes': {}, 'blockers': {}}


def result(state, intents):
    return {'status': 'SUCCESS', 'state': state, 'intents': intents}


def units(obs, unit_type):
    return [u for u in obs['own_units'] if u['unit_type'] == unit_type and u['tag'] > 0]


def ready(obs, types):
    return [u for u in obs['own_units'] if u['unit_type'] in types and u['tag'] > 0 and u['build_progress'] >= 1]


def distance2(left, right):
    dx = left['x'] - right['x']
    dy = left['y'] - right['y']
    return dx * dx + dy * dy


def square_root(value):
    # Newton iteration because policy API excludes math imports and **.
    estimate = max(1, value)
    for iteration in range(20):
        estimate = (estimate + value / estimate) / 2
    return estimate if value > 0 else 0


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


def health(unit):
    return unit['health'] / max(1, unit['health_max'])


def creation(obs, typ):
    return obs['unit_data'].get(str(typ), {}).get('creation_ability_id')


def has_order(unit, ability):
    return ability is not None and any(o['ability_id'] == ability for o in unit['orders'])


def order_tags(unit):
    return [o['target']['tag'] for o in unit['orders'] if o.get('target') and o['target']['kind'] == 'unit']


def next_row(rows, tag):
    found = [u for u in rows if u['tag'] == tag]
    return found[0] if found else None


def own_unit(obs, tag):
    return next_row(obs['own_units'], tag)


def is_morphing(unit, state):
    req = state['requests'].get(str(unit['tag']))
    return (unit['unit_type'] in [128, 687] or unit['build_progress'] < 1
            or any(has_order(unit, a) for a in MORPH_ABILITIES)
            or bool(req and str(req.get('type')) in MORPHS))


def observation_index(obs, state):
    """C09 performance (ported from gen2): per-tick index of the immutable observation.

    Keyed by (game_loop, game_seconds, own unit count). observe_world drops it at its start, after enemy
    memory changes and at its end, so it never outlives the tick. It holds ints and threat points only."""
    key = [obs['game_loop'], obs['game_seconds'], len(obs['own_units'])]
    index = state.get('obs_index')
    if index and index['key'] == key:
        return index
    orders = {}
    unfinished = {}
    type_count = {}
    ready_rows = {}
    morph_order = {}
    positions = {}
    for position_index, unit in enumerate(obs['own_units']):
        positions[str(unit['tag'])] = position_index
        typ = str(unit['unit_type'])
        type_count[typ] = type_count.get(typ, 0) + 1
        if unit['build_progress'] < 1:
            unfinished[typ] = unfinished.get(typ, 0) + 1
        elif unit['tag'] > 0:
            ready_rows.setdefault(typ, []).append(position_index)
        seen = []
        for order in unit['orders']:
            if order['ability_id'] not in seen:
                seen.append(order['ability_id'])
                orders[str(order['ability_id'])] = orders.get(str(order['ability_id']), 0) + 1
            if order['ability_id'] in MORPH_ABILITIES:
                morph_order[str(unit['tag'])] = True
    ground = {'is_flying': False}
    threats = []
    for row in list(state['enemy_mobile'].values()) + list(state['enemy_buildings'].values()):
        if state['now'] - row['seen'] <= 10 and potential_harm(row, ground):
            threats.append({'x': row['x'], 'y': row['y'], 'worker': row['unit_type'] in WORKERS})
    index = {'key': key, 'orders': orders, 'unfinished': unfinished, 'type_count': type_count, 'ready': ready_rows,
             'morph_order': morph_order, 'positions': positions, 'threats': threats}
    state['obs_index'] = index
    return index


def indexed_own_unit(obs, index, tag):
    position_index = index['positions'].get(str(tag))
    return obs['own_units'][position_index] if position_index is not None else None


def pending(obs, state, typ):
    ability = creation(obs, typ)
    packet = 2 if typ == 105 else 1
    index = observation_index(obs, state)
    orders = index['orders'].get(str(ability), 0) if ability is not None else 0
    cocoon = {688: 687, 129: 128}.get(typ)
    unfinished = index['unfinished'].get(str(typ), 0) + (index['type_count'].get(str(cocoon), 0) if cocoon else 0)
    provisional = 0
    for key, r in state['requests'].items():
        if r.get('type') != typ:
            continue
        actor = indexed_own_unit(obs, index, int(key))
        if actor is not None and not has_order(actor, ability) and actor['unit_type'] == r['source']:
            provisional += 1
    # SDK pending and actual orders/cocoons overlap. Newly proposed actors do not.
    return (max(obs['unit_data'].get(str(typ), {}).get('pending', 0), orders, unfinished) + provisional) * packet


def count(obs, state, typ):
    index = observation_index(obs, state)
    finished = 0
    for position_index in index['ready'].get(str(typ), []):
        unit = obs['own_units'][position_index]
        req = state['requests'].get(str(unit['tag']))
        if unit['unit_type'] in [128, 687] or index['morph_order'].get(str(unit['tag'])) or req and str(req.get('type')) in MORPHS:
            continue
        finished += 1
    return finished + pending(obs, state, typ)


def tech(obs, typ):
    return bool(ready(obs, [100, 101] if typ == 100 else [typ]))


def combat_supply(rows):
    return sum(SUPPLY.get(str(u['unit_type']), 0) for u in rows)


def weight(unit):
    typ = unit['unit_type']
    if typ in HARMLESS or typ in WORKERS or unit['is_structure'] and typ not in [98, 99]:
        return 0
    return WEIGHTS.get(str(typ), 3) * max(0.25, health(unit))


def can_hit(unit, enemy):
    return attack_domains(unit)['air' if enemy['is_flying'] else 'ground']


def safe(state, loc, radius):
    index = state.get('obs_index')
    if index and index['key'][1] == state['now']:
        for e in index['threats']:
            reach = min(radius, 3) if e['worker'] else radius
            if distance2(e, loc) < reach * reach:
                return False
        return True
    ground = {'is_flying': False}
    sightings = list(state['enemy_mobile'].values()) + list(state['enemy_buildings'].values())
    return not any(state['now'] - e['seen'] <= 10 and potential_harm(e, ground)
                   and distance2(e, loc) < (min(radius, 3) if e['unit_type'] in WORKERS else radius) * (min(radius, 3) if e['unit_type'] in WORKERS else radius)
                   for e in sightings)


def milestone(state, name, detail):
    if name not in state['milestones']:
        state['milestones'][name] = {'at': state['now'], 'detail': detail}


def operational_townhalls(obs, state):
    return [u for u in obs['own_units'] if u['tag'] > 0 and u['unit_type'] in TOWNS
            and (u['build_progress'] >= 1 or state['town_memory'].get(str(u['tag']), {}).get('operational', False))]


def reconcile_requests(obs, state):
    now = state['now']
    for key, rec in list(state['requests'].items()):
        actor = own_unit(obs, int(key))
        ability = rec.get('ability', creation(obs, rec.get('type')))
        acknowledged = actor and (has_order(actor, ability) or actor['unit_type'] != rec['source'])
        if rec.get('upgrade'):
            acknowledged = acknowledged or rec['upgrade'] in obs['upgrades']
            research = state['research_attempts'].setdefault(str(rec['upgrade']), {'failures': 0, 'retry_at': 0})
            if acknowledged:
                research.update(status='observed_order_or_upgrade', failures=0)
            elif not actor or now >= rec['until']:
                research['failures'] += 1
                research.update(status='no_effect', retry_at=now + (10 if research['failures'] >= 2 else 0))
        if acknowledged or not actor or now >= rec['until']:
            state['requests'].pop(key)
    old_towns = state['town_memory']
    state['town_memory'] = {str(u['tag']): {'x': u['x'], 'y': u['y'], 'type': u['unit_type'],
        'operational': u['build_progress'] >= 1 or old_towns.get(str(u['tag']), {}).get('operational', False)}
        for u in obs['own_units'] if u['tag'] > 0 and u['build_progress'] > 0 and u['unit_type'] in TOWNS}
    assigned_foundations = []
    for key, rec in state['builds'].items():
        family = TOWNS if rec['type'] == 86 else [rec['type']]
        real = [u for u in obs['own_units'] if u['unit_type'] in family and u['tag'] > 0
                and u['build_progress'] > 0 and u['tag'] not in rec['existing']
                and u['tag'] not in assigned_foundations and distance2(u, rec['point']) <= 400]
        prior = own_unit(obs, rec.get('tag'))
        found = prior if prior and prior['unit_type'] in family else nearest(real, rec['point'])
        builder = own_unit(obs, rec['worker'])
        if found:
            assigned_foundations.append(found['tag'])
            rec.update(tag=found['tag'], actual=position(found), status='complete' if found['build_progress'] >= 1 else 'foundation')
            milestone(state, key + '_foundation', {'tag': found['tag'], 'actual': position(found)})
            if rec['type'] == 86 and rec.get('resource'):
                patches = [p for p in state['resources'].values() if p['minerals'] > 0 and distance2(p, found) <= 100]
                rec['patch_coverage'] = len(patches)
                rec['resource_geometry'] = len(patches) >= 4
            if found['build_progress'] >= 1:
                rec.setdefault('completed_at', now)
        elif rec.get('tag'):
            rec['status'] = 'lost'
        elif builder and has_order(builder, creation(obs, rec['type'])):
            rec['status'] = 'ordered'
            rec.pop('no_order_since', None)
        elif rec['status'] in ['submitted', 'ordered', 'placeholder_or_pending']:
            if not builder:
                rec.update(status='absent', outcome='builder_unavailable')
            else:
                local = distance2(builder, rec['point']) <= 16
                if local:
                    rec.setdefault('no_order_since', rec['at'] if distance2(rec['anchor'], rec['point']) <= 16 else now)
                else:
                    rec.pop('no_order_since', None)
                if local and now - rec.get('no_order_since', now) >= 4 or now - rec['at'] >= 12:
                    rec.update(status='absent', outcome='no_effect', failed_at=now)
                    state['construction_outcomes'].append({'key': key, 'at': now, 'placement': rec['placement'], 'outcome': 'no_effect'})
                    if rec.get('cluster') and rec['placement'] == 'near':
                        site = state['construction_backoff'].setdefault(rec['cluster'], {'failures': 0, 'until': 0})
                        site['failures'] += 1
                        if site['failures'] % 2 == 0:
                            site['until'] = now + 20
                            state['route_request'] = {'point': rec['point'], 'purpose': 'placement_reinspection'}
        if builder:
            distance = square_root(distance2(builder, rec['point']))
            if distance < rec.get('best_distance', distance + 1) - 0.5:
                rec.update(best_distance=distance, anchor=position(builder), progress_at=now)
        rec['stalled'] = now - rec['progress_at'] >= 8 and rec['status'] in ['submitted', 'ordered', 'placeholder_or_pending']
    alive = [str(u['tag']) for u in obs['own_units'] if u['tag'] > 0]
    for field in ['commands', 'roles', 'injured', 'queen_roles', 'worker_idle', 'slots']:
        state[field] = {k: v for k, v in state[field].items() if k in alive}


def add_stealth_point(state, loc, reason):
    now = state['now']
    prior = nearest([p for p in state['stealth_points'] if p.get('status') != 'reassessed_no_current_evidence'], loc)
    if prior and distance2(prior, loc) <= 100:
        prior.update(at=now, last_evidence=now, reason=reason, status='suspected_active', clear_since=None,
                     refresh_reason='new_independent_unexplained_loss')
    else:
        state['marker_serial'] += 1
        state['stealth_points'].append({'id': 'suspected_' + str(state['marker_serial']),
            'x': loc['x'], 'y': loc['y'], 'at': now, 'created_at': now, 'last_evidence': now,
            'reason': reason, 'status': 'suspected_active', 'clear_since': None,
            'refresh_reason': 'two_independent_loss_samples'})


def assess_enemy(obs, state):
    now = state['now']
    previous = state['enemy_previous']
    for e in obs['enemy_units']:
        key = str(e['tag'])
        old = previous.get(key)
        stationary = old['stationary_since'] if old and distance2(e, old) < 1 else now
        row = {k: e[k] for k in ['tag', 'unit_type', 'x', 'y', 'health', 'health_max', 'is_flying', 'is_structure']}
        row.update(seen=now, stationary_since=stationary,
                   toward_home=bool(old and distance2(e, obs['map']['start']) + 1 < distance2(old, obs['map']['start'])))
        if e['is_structure']:
            memory = state['enemy_buildings'].get(key)
            if memory and now-memory['seen'] <= 2 and memory['health'] > e['health'] and state['offense']['building_target_at'] is not None:
                state['offense']['building_hp_loss'] += memory['health'] - e['health']
                state['offense']['last_effect'] = now
            state['enemy_buildings'][key] = row
        else:
            state['enemy_mobile'][key] = row
        record_information_fact(state, row)
        if e['unit_type'] in [503, 118, 117, 116]:
            prior_fact = state['confirmed_stealth'].get(key, {})
            state['confirmed_stealth'][key] = dict(row, inspected_at=prior_fact.get('inspected_at', -999), reason='strict_visible_burrow_family')
        if old and old['health'] > row['health'] and any(distance2(u, row) <= 196 for u in ready(obs, MOBILE) if u['tag'] in state['core']):
            state['offense']['last_effect'] = now
        previous[key] = row
    state['enemy_mobile'] = {k: e for k, e in state['enemy_mobile'].items() if now - e['seen'] <= 120}
    state['enemy_previous'] = {k: e for k, e in previous.items() if now - e['seen'] <= 120}
    recent = [e for e in state['enemy_mobile'].values() if now - e['seen'] <= 30]
    ground = sum(weight(e) for e in recent if not e['is_flying'])
    flying = [e for e in recent if e['unit_type'] in [108, 114]]
    for row in list(state['enemy_mobile'].values()) + list(state['enemy_buildings'].values()):
        record_information_fact(state, row)
    info = state['information']
    info['advanced_unknown'] = now - info['advanced_at'] > 90
    info['air_confirmed'] = now - info['air_to_ground_at'] <= 120
    info['air_to_ground_confirmed'] = info['air_confirmed']
    info['air_to_air_confirmed'] = now - info['air_to_air_at'] <= 120
    info['air_capability'] = now - max(info['air_capability_at'], info['air_observed_at']) <= 120
    state['tech_seen'] = not info['advanced_unknown']
    state['unknown_insurance'] = bool(now >= 300 and info['advanced_unknown'] or info['air_capability'])
    state['mutalisks'] = sum(e['unit_type'] == 108 for e in recent)
    state['broodlords'] = sum(e['unit_type'] == 114 for e in recent)
    state['air_retreats'] = [t for t in state['air_retreats'] if now - t <= 90]
    if state['broodlords'] >= 4 or len(flying) >= 12 and len(state['air_retreats']) >= 2:
        state.update(heavy_air=True, heavy_at=now)
    if ground >= 10 and not flying:
        if now - state['air_at'] >= 120:
            state['air'] = False
        if now - state['heavy_at'] >= 120:
            state['heavy_air'] = False
    wanted = 'air' if state['air'] else 'swarm' if ground and sum(weight(e) for e in recent if e['unit_type'] in [9, 105]) >= ground / 2 else 'ranged' if ground else 'default'
    if any(e['unit_type'] == 109 for e in recent) and not state['air']:
        wanted = 'ultra'
    if wanted == 'air' or now - state['composition_at'] >= 30:
        if wanted != state['composition']:
            state.update(composition=wanted, composition_at=now)
    state['economic'] = sum(e['unit_type'] in TOWNS and now - e['seen'] <= 30 for e in state['enemy_buildings'].values()) >= 2


def record_damage(obs, state):
    now = state['now']
    damage = []
    state.setdefault('structure_damage', {})
    state['damage_events'] = []
    state['unexplained_damage'] = [d for d in state.get('unexplained_damage', []) if now - d['at'] <= 3 and 'sample_id' in d]
    snapshots = {}
    for u in obs['own_units']:
        key = str(u['tag'])
        old = state['own_previous'].get(key)
        stable = bool(old and old.get('unit_type') == u['unit_type'] and old.get('health_max') == u['health_max']
                      and 0 < now - old.get('at', -999) <= 2)
        if u['is_structure']:
            rec = state['structure_damage'].setdefault(key, {'at': now, 'health': u['health']})
            if not stable or u['health'] >= rec['health']:
                rec.update(at=now, health=u['health'])
        loss = max(0, old['health'] + old.get('shield', 0) - u['health'] - u.get('shield', 0)) if stable else 0
        accumulator = state['damage_accumulators'].get(key)
        if not stable or not accumulator or now - accumulator['at'] > 1:
            accumulator = {'at': now, 'loss': 0}
        accumulator['loss'] += loss
        state['damage_accumulators'][key] = accumulator
        if stable and accumulator['loss'] > 2:
            source = damage_sources(obs, state, u)
            event = {'tag': u['tag'], 'unit_type': u['unit_type'], 'at': now, 'x': u['x'], 'y': u['y'],
                     'loss': accumulator['loss'], 'sample_id': key + ':' + str(now)}
            event.update(source)
            state['damage_events'].append(event)
            accumulator.update(at=now, loss=0)
            if u['unit_type'] in WORKERS or u['is_structure']:
                damage.append(position(u))
            if source['classification'] == 'unexplained':
                hits = [d for d in state['unexplained_damage'] if d['sample_id'] != event['sample_id'] and distance2(d, u) <= 100]
                if hits:
                    add_stealth_point(state, u, 'repeated_unexplained_damage')
                state['unexplained_damage'].append(event)
        elif old and (old.get('unit_type') != u['unit_type'] or old.get('health_max') != u['health_max']):
            state['damage_events'].append({'tag': u['tag'], 'at': now, 'classification': 'transition_baseline',
                'from_type': old.get('unit_type'), 'to_type': u['unit_type'],
                'fraction_change': health(u) - old.get('fraction', health(u)),
                'reason': 'type_maximum_or_legacy_record_changed_not_confirmed_damage'})
        snapshots[key] = {k: u[k] for k in ['unit_type', 'health_max', 'health', 'shield', 'x', 'y', 'build_progress']}
        snapshots[key].update(at=now, fraction=health(u), morph=state['morph_lineage'].get(key))
    state['own_previous'] = snapshots
    state['damage_accumulators'] = {k:v for k,v in state['damage_accumulators'].items() if k in snapshots}
    state['home_damage'] = damage
    for marker in state['stealth_points']:
        age = now - marker['last_evidence']
        if marker['status'] == 'suspected_active' and age > 30:
            marker.update(status='stale_caution', downgrade_at=now, downgrade_reason='thirty_seconds_without_new_loss')
        if marker['status'] == 'stale_caution' and age > 150:
            marker.update(status='expired_caution', downgrade_at=now, downgrade_reason='caution_window_elapsed_not_proof_of_safety')


def remember_resources(obs, state):
    now = state['now']
    for u in obs['neutral_units']:
        if u['mineral_contents'] > 0 or u['vespene_contents'] > 0 or str(u['tag']) in state['resources']:
            state['resources'][str(u['tag'])] = {'tag': u['tag'], 'x': u['x'], 'y': u['y'],
                'minerals': u['mineral_contents'], 'gas': u['vespene_contents'], 'seen': now}
    visible_tags = [u['tag'] for u in obs['neutral_units']]
    for r in state['resources'].values():
        if r['tag'] not in visible_tags and nearby(obs['own_units'], r, 5):
            if now - r.get('absent_since', now) >= 5:
                r.update(minerals=0, gas=0, likely_exhausted=True)
            else:
                r.setdefault('absent_since', now)
        else:
            r.pop('absent_since', None)
    prior_clusters = list(state['clusters'])
    clusters = []
    for r in sorted(state['resources'].values(), key=lambda r: r['tag']):
        if r['minerals'] <= 0:
            continue
        matching = [c for c in clusters if any(distance2(r, p) <= 100 for p in c['patches'])]
        if matching:
            matching[0]['patches'].append(r)
            for merged in matching[1:]:
                matching[0]['patches'].extend(merged['patches'])
                clusters.remove(merged)
        else:
            clusters.append({'patches': [r]})
    for c in clusters:
        c.update(center(c['patches'], obs['map']['start']))
        c['id'] = 'cluster_' + str(min(p['tag'] for p in c['patches']))
        c['visited'] = max([b['at'] for b in state['breadcrumbs'].values() if distance2(b, c) <= 144] + [-999])
    state['clusters'] = clusters
    remap_resource_clusters(state, prior_clusters)


def gas_supported(obs, state, gas):
    return (gas['build_progress'] >= 1 and gas['vespene_contents'] > 0 and safe(state, gas, 15)
            and bool(nearby(operational_townhalls(obs, state), gas, 12)))


def operating_extractors(obs, state):
    return [g for g in units(obs, 88) if gas_supported(obs, state, g)]


def base_contested(obs, state, base, defenders):
    """gen5 C05: a base is contested (no new transfers or rallies there) when visible enemy army supply within
    15 is >= 4 or the enemy army value there exceeds the local defense value (own army, Queens, spines)."""
    enemies = [e for e in obs['enemy_units'] if not e['is_structure'] and weight(e) > 0 and distance2(e, base) <= 225]
    if not enemies:
        return False
    local = [u for u in defenders if distance2(u, base) <= 225]
    defense = army_value([u for u in local if u['unit_type'] in MOBILE]) + 150 * sum(u['unit_type'] == 126 for u in local) + 100 * sum(u['unit_type'] == 98 for u in local)
    return enemy_army_supply(enemies) >= 4 or army_value(enemies) > defense


def mining_capacity(obs, state):
    patches = [u for u in obs['neutral_units'] if u['mineral_contents'] > 0]
    bases = []
    ownership = mineral_base_assignments(obs, state)
    defenders = ready(obs, list(MOBILE) + [126, 98])
    contested_since = state['base_contested_since']
    for b in operational_townhalls(obs, state):
        local = [p for p in patches if ownership.get(str(p['tag'])) == b['tag']]
        patch_tags = [p['tag'] for p in local]
        miners = [w for w in units(obs, 104) if any(t in patch_tags for t in order_tags(w))]
        cycles = [w for w in units(obs, 104) if state['worker_history'].get(str(w['tag']), {}).get('cycle_base') == b['tag']
                  and state['now'] - state['worker_history'].get(str(w['tag']), {}).get('cycle_at', -999) < 30]
        good = safe(state, b, 25)
        # gen5 C05: capacity counts while the townhall lives; safety only gates transfers (contested flag).
        contested = base_contested(obs, state, b, defenders)
        if contested:
            contested_since.setdefault(str(b['tag']), state['now'])
        else:
            contested_since.pop(str(b['tag']), None)
        bases.append({'tag': b['tag'], 'x': b['x'], 'y': b['y'], 'patches': patch_tags,
                      'minerals': sum(p['mineral_contents'] for p in local), 'safe': good,
                      'contested': contested, 'contested_long': contested and state['now'] - contested_since[str(b['tag'])] >= 30,
                      'capacity': 2 * len(local) if len(local) > 2 else 0,
                      'resource_capable': len(local) >= 4, 'miners': len(miners),
                      'cycling': len(cycles), 'mining': len(local) >= 4 and len(miners) + len([w for w in cycles if w['tag'] not in [m['tag'] for m in miners]]) >= 8 and bool(cycles)})
    state['bases'] = bases
    for b in bases:
        # C06/E06: first remembered (maximum observed) mineral total per townhall; pruned with the townhall tag.
        key = str(b['tag'])
        state['base_initial_minerals'][key] = max(state['base_initial_minerals'].get(key, 0), b['minerals'])
    state['usable_bases'] = sum(b['resource_capable'] and not b['contested_long'] for b in bases)
    for key in list(contested_since.keys()):
        if not next_row(bases, int(key)):
            contested_since.pop(key)
    state['mining_bases'] = sum(b['mining'] and b['safe'] for b in bases)
    state['mineral_capacity'] = sum(b['capacity'] for b in bases)
    state['gas_capacity'] = 3 * len(operating_extractors(obs, state))
    state['capacity'] = state['mineral_capacity'] + state['gas_capacity']
    for b in bases:
        if b['mining']:
            milestone(state, 'mining_' + str(b['tag']), {'cycling_workers': b['cycling']})
    for rec in state['builds'].values():
        if rec['type'] == 86 and rec['status'] in ['complete', 'ready_nonmining', 'mining']:
            b = next_row(bases, rec.get('tag'))
            if b:
                rec['status'] = 'mining' if b['mining'] else 'complete' if b['resource_capable'] else 'ready_nonmining'


def record_breadcrumb(state, loc, source):
    key = str(int(loc['x'] / 3)) + ':' + str(int(loc['y'] / 3))
    if key not in state['breadcrumbs']:
        state['breadcrumbs'][key] = {'x': loc['x'], 'y': loc['y'], 'at': state['now'], 'source': source}
    elif distance2(state['breadcrumbs'][key], loc) <= 9:
        state['breadcrumbs'][key]['at'] = state['now']


def observe_world(obs, state):
    state['now'] = obs['game_seconds']
    state.pop('obs_index', None)
    initialize_revision_state(state)
    state['ledger'] = {'minerals': obs['minerals'], 'gas': obs['vespene'], 'supply': max(0, obs['supply_left']),
                       'actors': [], 'reserved_minerals': 0, 'reserved_gas': 0, 'reservation': None, 'reserved_supply': 0}
    state['obligation_queue'] = []
    state['task_outcomes'] = {}
    state['blockers'] = {}
    reconcile_morph_roles(obs, state)
    reconcile_requests(obs, state)
    assess_enemy(obs, state)
    # Enemy memory changed: any index built earlier this tick has stale threat points.
    state.pop('obs_index', None)
    record_damage(obs, state)
    record_worker_damage(obs, state)
    reconcile_abilities(obs, state)
    for u in obs['own_units']:
        if u['tag'] > 0 and (state['roles'].get(str(u['tag'])) in ['scout', 'builder'] or u['unit_type'] in MOBILE):
            record_breadcrumb(state, u, 'flying' if u['is_flying'] else 'ground')
    remember_resources(obs, state)
    reconcile_workers(obs, state)
    record_base_losses(obs, state)
    mining_capacity(obs, state)
    reconcile_scout_tasks(obs, state)
    reconcile_resource_tasks(obs, state)
    if units(obs, 89) and effective_workers(obs, state, True) >= 16 and state['natural_wait'] is None:
        state['natural_wait'] = state['now']
    for typ in [89, 126, 88, 97, 110, 100, 91, 107, 129, 93, 109]:
        if ready(obs, [typ]):
            milestone(state, 'ready_' + str(typ), len(ready(obs, [typ])))
    if obs['vespene'] > 0:
        milestone(state, 'gas_bank_positive', obs['vespene'])
    starved = bool(tech(obs, 89) and operational_townhalls(obs, state) and obs['minerals'] >= 150 and not units(obs, 151))
    elapsed = max(0, state['now'] - state['previous_tick'])
    state['starved_samples'].append({'at': state['now'], 'duration': elapsed if starved else 0})
    state['starved_samples'] = [r for r in state['starved_samples'] if state['now'] - r['at'] <= 60]
    state['previous_tick'] = state['now']
    record_combat_exchange(obs, state)
    record_opening_facts(obs, state)
    update_allin_read(obs, state)
    record_allin_damage_points(obs, state)
    update_allin_concede(obs, state)
    track_army_peak(obs, state)
    prune_state(obs, state)
    # Pruning may drop remembered buildings; rebuild the index once from the final memory for later leaves.
    state.pop('obs_index', None)
    observation_index(obs, state)
    return result(state, [])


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
    if ledger['minerals'] - reserve_m < costs[0] or ledger['gas'] - reserve_g < costs[1] or ledger['supply'] - (0 if protected else ledger.get('reserved_supply', 0)) < costs[2]:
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
        state['obligation_queue'].append({'purpose': name, 'cost': [minerals, gas], 'blocked_reason': 'higher_priority_' + ledger['reservation']})
        return False
    previous = state.get('obligation')
    since = previous['eligible_since'] if previous and previous['purpose'] == name else state['now']
    ledger.update(reservation=name, reserved_minerals=minerals, reserved_gas=gas)
    state['obligation'] = {'purpose': name, 'cost': [minerals, gas], 'producer': None,
        'eligible_since': since, 'blocked_reason': 'resource_shortfall',
        'income_inspection_due': state['now'] - since >= 20}
    if state['obligation']['income_inspection_due']:
        state['obligation']['mining_inspection'] = {'mineral_capacity': state.get('mineral_capacity', 0),
            'claimed_workers': len(state['claims']), 'gas_staffing': dict(state['gas_staffing'])}
    return True


def release_reservation(state):
    if state.get('obligation'):
        state['obligation_history'].append(dict(state['obligation'], released_at=state['now'], release_reason='proposed_spend_or_dependency_change'))
    state['obligation'] = None
    state['ledger'].update(reservation=None, reserved_minerals=0, reserved_gas=0, reserved_supply=0)


def available_actor(state, actor):
    return actor['tag'] not in state['ledger']['actors'] and str(actor['tag']) not in state['requests']


def prerequisites(obs, typ):
    required = {105: 89, 126: 89, 110: 97, 107: 91, 112: 92, 688: 97,
                129: 100, 100: 89, 101: 94, 97: 89, 98: 89, 99: 89,
                91: 100, 92: 100, 94: 100, 93: 101, 109: 93}
    return typ not in required or tech(obs, required[typ])


def produce(obs, state, out, typ, protected):
    if not prerequisites(obs, typ) or not creation(obs, typ):
        state['blockers']['produce_' + str(typ)] = 'missing_completed_prerequisite_or_creation'
        return False
    producer_types = {126: TOWNS, 100: [86], 101: [100], 688: [110], 129: [106]}.get(typ, [151])
    actors = [u for u in ready(obs, producer_types) if available_actor(state, u) and not u['orders'] and not is_morphing(u, state)]
    if typ == 100:
        actors = [u for u in actors if nearby(ready(obs, [126]), u, 12)]
    if typ in [688, 129]:
        actors = [u for u in actors if safe(state, u, 15) and health(u) >= 0.8]
    if typ == 688:
        actors = [u for u in actors if elective_morph_actor(obs, state, u)]
    actors.sort(key=lambda u: (state['roles'].get(str(u['tag'])) == 'scout', u['tag']))
    if not actors:
        state['blockers']['produce_' + str(typ)] = 'no_idle_safe_current_producer'
        return False
    cost = production_cost(obs, typ)
    # The adapter checks ability affordability. Conservatively honor DTO supply
    # as well when it exceeds the incremental morph supply (e.g. Ravager).
    if str(typ) in MORPHS and obs['unit_data'].get(str(typ), {}).get('supply', 0) > state['ledger']['supply']:
        state['blockers']['produce_' + str(typ)] = 'adapter_conservative_morph_supply'
        return False
    actor = actors[0]
    if emit(obs, state, out, actor, 'train', {'unit_type': typ}, cost, protected):
        state['requests'][str(actor['tag'])] = {'type': typ, 'source': actor['unit_type'], 'until': state['now'] + 3, 'at': state['now']}
        if typ == 688:
            state['morph_lineage'][str(actor['tag'])] = {'source_type': 110, 'source_role': state['roles'].get(str(actor['tag']), 'reinforcement'), 'was_core': actor['tag'] in state['core'], 'at': state['now'], 'status': 'morphing'}
            state['roles'][str(actor['tag'])] = 'morph'
        state['task_outcomes']['train_' + str(typ)] = 'proposed'
        return True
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
        abilities = [16] if kind == 'move' else [3674, 23] if kind == 'attack' else [1183, 3666]
        relevant = any(o['ability_id'] in abilities and o.get('target') == loc for o in unit['orders'])
        if relevant or same and not unit['is_idle'] and state['now'] - previous['at'] < 5:
            return False
    if emit(obs, state, out, unit, kind, {'target': loc}, [0, 0, 0], True):
        state['commands'][str(unit['tag'])] = {'kind': kind, 'target': loc, 'at': state['now']}
        return True
    return False


def construction_workers(obs, state):
    building_abilities = [creation(obs, t) for t in BUILDINGS]
    busy = [r['worker'] for r in state['builds'].values()
            if r['status'] in ['submitted', 'ordered', 'placeholder_or_pending']]
    return [u for u in ready(obs, [104]) if available_actor(state, u) and health(u) >= 0.5
            and u['tag'] not in busy and str(u['tag']) not in state['builder_recovery'] and state['roles'].get(str(u['tag'])) not in ['scout', 'evacuating']
            and str(u['tag']) not in state.get('worker_defense', {})
            and not any(o['ability_id'] in building_abilities + [1184, 3667] for o in u['orders'])]


def build_structure(obs, state, out, typ, loc, key, placement, preferred, protected):
    old = state['builds'].get(key)
    if old and old['status'] in ['submitted', 'ordered', 'placeholder_or_pending', 'foundation']:
        return 'in_flight'
    if old and old.get('outcome') == 'no_effect' and old.get('placement') == 'near':
        if state['now'] - old.get('failed_at', old['at']) < 5:
            return 'retry_backoff'
    elif old and old.get('placement') != 'exact' and state['now'] - old['at'] < 5:
        return 'retry_backoff'
    if not prerequisites(obs, typ):
        return 'waiting_prerequisite'
    builders = construction_workers(obs, state)
    worker = next_row(builders, preferred) or nearest(builders, loc)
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
        'anchor': position(worker), 'progress_at': state['now'], 'placement': placement}
    state['task_outcomes'][key] = 'proposed'
    return 'submitted'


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


def ensure_building(obs, state, out, typ, desired, protected):
    if count(obs, state, typ) >= desired or not prerequisites(obs, typ):
        return False
    bases = [b for b in operational_townhalls(obs, state) if safe(state, b, 20)]
    if not bases:
        return False
    key = 'tech_' + str(typ) + '_' + str(int(count(obs, state, typ)))
    old = state['builds'].get(key)
    if old and old['status'] in ['submitted', 'ordered', 'placeholder_or_pending', 'foundation']:
        return False
    loc = home_placement(obs, state, bases[0], typ, old['attempt'] if old else 0)
    return build_structure(obs, state, out, typ, loc, key, 'near', None, protected) == 'submitted'


def cluster_served(state, cluster):
    tags = [p['tag'] for p in cluster['patches']]
    return any(b['resource_capable'] and sum(t in tags for t in b['patches']) >= 4 for b in state['bases'])


def expansion_candidates(obs, state, cluster):
    structures = [u for u in obs['own_units'] if u['is_structure'] and u['build_progress'] > 0]
    choices = []
    for radius in [5, 7, 9]:
        for direction in DIRECTIONS:
            loc = point(obs, cluster['x'] + radius * direction[0], cluster['y'] + radius * direction[1])
            if sum(distance2(loc, p) <= 100 for p in cluster['patches']) < 4:
                continue
            if any(distance2(loc, p) < 25 for p in cluster['patches']):
                continue
            if any(distance2(loc, b) < (49 if b['unit_type'] in TOWNS else 25) for b in structures):
                continue
            if any(distance2(loc, r) < 25 for r in state['resources'].values() if r['gas'] > 0):
                continue
            choices.append(loc)
    choices.sort(key=lambda p: (sum(distance2(p, r) for r in cluster['patches']), p['x'], p['y']))
    return choices


def select_expansion(obs, state):
    clusters=[c for c in state['clusters'] if len(c['patches'])>=4 and sum(p['minerals'] for p in c['patches'])>=2000
              and not cluster_served(state,c) and safe(state,c,25) and expansion_candidates(obs,state,c)
              and state['now']>=state['construction_backoff'].get(c['id'],{}).get('until',0)
              and state['now']>=state['site_failures'].get(c['id'],{}).get('until',0)
              and not cluster_claimed(obs,state,c) and not recent_enemy_army_near(state,c,25,20)]
    bases=[b for b in state['bases'] if b['safe']] or [obs['map']['start']]
    local=[c for c in clusters if not remote_cluster(obs,state,c)]
    if local:
        # E06: until four bases, sites beyond 0.5 of the start -> enemy-start lane come last.
        forward_last=state['usable_bases']<4
        return min(local,key=lambda c:(forward_last and lane_projection(obs,c)>0.5,min(distance2(c,b) for b in bases),c['x'],c['y']))
    if local_partial_clusters(obs,state):
        state['blockers']['expansion']='local_partial_cluster_inspection_before_remote_trip'
        return None
    remote=[c for c in clusters if remote_inspected(obs,state,c)]
    escorts=[u for u in ready(obs,[110]) if state['roles'].get(str(u['tag'])) in ['reinforcement','escort'] and health(u)>=0.8 and u['tag'] not in state['core']]
    if len(escorts)<2:
        state['blockers']['remote_expansion']='two_roach_escort_unavailable'
        return None
    return min(remote,key=lambda c:(min(distance2(c,b) for b in bases),c['id'])) if remote else None


def cluster_claimed(obs, state, cluster):
    """C06: a cluster already has an own Hatchery (any progress) or an active resource build; never double-book it."""
    misplaced = [r.get('tag') for r in state['builds'].values() if r['type'] == 86
                 and (r['status'] == 'ready_nonmining' or not r.get('resource_geometry', True))]
    if any(u['unit_type'] in TOWNS and u['build_progress'] > 0 and u['tag'] not in misplaced and distance2(u, cluster) <= 144
           for u in obs['own_units']):
        return True
    return any(r['type'] == 86 and r.get('cluster') == cluster['id'] and r['status'] in ['submitted', 'ordered', 'placeholder_or_pending', 'foundation']
               for r in state['builds'].values())


def recent_enemy_army_near(state, loc, radius, seconds):
    """C06/E05 site safety: an enemy army unit was remembered within radius in the last seconds."""
    return any(state['now'] - e['seen'] <= seconds and weight(e) > 0 and not e['is_structure'] and distance2(e, loc) <= radius * radius
               for e in state['enemy_mobile'].values())


def resource_base_in_flight(obs, state):
    for unit in units(obs, 86):
        if unit['build_progress'] >= 1:
            continue
        served = [tag for b in state['bases'] if b['resource_capable'] for tag in b['patches']]
        macro = any(r.get('tag') == unit['tag'] and r.get('macro') for r in state['builds'].values())
        patches = [r for r in state['resources'].values() if r['minerals'] > 0 and r['tag'] not in served and distance2(r, unit) <= 100]
        if len(patches) >= 4 and not macro:
            return True
    for rec in state['builds'].values():
        if rec['type'] == 86 and rec.get('resource') and rec['status'] in ['submitted', 'ordered', 'placeholder_or_pending']:
            return True
    return False


def evaluate_replacement(obs, state):
    workers = effective_workers(obs, state, False)
    bases = state['bases']
    nonmining = any(r['type'] == 86 and r.get('resource') and r['status'] == 'ready_nonmining'
                    and any(c['id'] == r.get('cluster') and not cluster_served(state, c) for c in state['clusters'])
                    for r in state['builds'].values())
    depleted = any(len(b['patches']) <= 4 or b['minerals'] <= 2500 for b in bases)
    displaced = sum(1 for w in units(obs, 104) if w['is_idle'] and state['roles'].get(str(w['tag'])) not in ['scout', 'builder'])
    critical = workers > 0 and (not bases or state['capacity'] < workers or any(len(b['patches']) <= 2 for b in bases) and displaced >= 8)
    state['critical_replacement'] = critical or nonmining
    # C06/E06: a base is depleting below 35% of its first remembered minerals or at <= 5 patches; keep four
    # healthy resource bases by starting one replacement as soon as any base depletes.
    initial = state['base_initial_minerals']
    depleting = [b for b in bases if b['resource_capable'] and (len(b['patches']) <= 5
                 or b['minerals'] < 0.35 * initial.get(str(b['tag']), b['minerals']))]
    healthy = [b for b in bases if b['resource_capable'] and b['safe'] and b not in depleting]
    state['depleting_bases'] = [b['tag'] for b in depleting]
    early_replacement = bool(depleting) and len(healthy) < 4 and state['now'] >= 300
    state['replacement'] = state['critical_replacement'] or depleted and state['capacity'] < workers + 8 or early_replacement


def inspected(state, loc):
    return any(state['now'] - b['at'] <= 30 and distance2(b, loc) <= 100 for b in state['breadcrumbs'].values())


def route_builder(obs, state, out, cluster, loc):
    trip = state['expansion_trip']
    now = state['now']
    if trip and trip.get('worker') in [r['worker'] for r in state['builds'].values() if r['status'] in ['foundation', 'complete', 'mining', 'ready_nonmining']]:
        state['expansion_trip'] = None
        trip = None
    if not trip or trip['cluster'] != cluster['id'] or not own_unit(obs, trip['worker']):
        worker = nearest(construction_workers(obs, state), loc)
        if not worker:
            return 'waiting_builder'
        trip = {'worker': worker['tag'], 'cluster': cluster['id'], 'destination': position(loc),
                'waypoint': None, 'anchor': position(worker), 'progress_at': now, 'at': now,
                'best_distance': square_root(distance2(worker, loc)), 'stalls': 0,
                'blocked_until': 0, 'status': 'travel', 'quiet_since': now}
        state['expansion_trip'] = trip
    worker = own_unit(obs, trip['worker'])
    if distance2(trip['destination'], loc) > 1:
        trip.update(destination=position(loc), waypoint=None, best_distance=square_root(distance2(worker, loc)),
                    progress_at=now, stalls=0)
    trip.setdefault('best_distance', square_root(distance2(worker, loc)))
    trip.setdefault('quiet_since', now)
    if not safe(state, worker, 14) or not safe(state, loc, 25):
        record_site_failure(state, cluster, 'observed_unsafe_trip')
        trip.update(status='unsafe', blocked_until=now + 15, quiet_since=now)
        worker_retreat(obs, state, out, worker)
        return 'unsafe'
    if now < trip['blocked_until']:
        return 'blocked'
    if has_order(worker, creation(obs, 86)):
        return 'ordered'
    distance = square_root(distance2(worker, loc))
    if distance <= trip['best_distance'] - 1:
        trip.update(best_distance=distance, anchor=position(worker), progress_at=now)
    if distance <= 4:
        trip['status'] = 'arrived'
        state['roles'][str(worker['tag'])] = 'builder'
        if now - trip['quiet_since'] < 10:
            return 'local_safety_inspection'
        return 'arrived'
    if now - trip['progress_at'] >= 8:
        if trip['stalls']:
            record_site_failure(state, cluster, 'second_no_progress_interval')
            trip.update(status='blocked', blocked_until=now + 20)
            state['construction_backoff'][cluster['id']] = {'failures': 0, 'until': now + 20}
            worker_retreat(obs, state, out, worker)
            state['route_request'] = {'point': position(loc), 'purpose': 'alternate_builder_route'}
            return 'blocked'
        trip.update(stalls=1, waypoint=toward(obs, worker, loc, 0, 6), progress_at=now)
    if trip['waypoint'] is None or distance2(worker, trip['waypoint']) <= 9:
        trip['waypoint'] = toward(obs, worker, loc, min(8, distance), 0)
    waypoint = trip['waypoint']
    if not inspected(state, waypoint):
        state['route_request'] = {'point': position(waypoint), 'purpose': 'builder_route'}
    # Actual builder travel acquires ground information; no scout-return dependency.
    trip['status'] = 'travel'
    state['roles'][str(worker['tag'])] = 'builder'
    command(obs, state, out, worker, 'move', waypoint, False)
    escort = sorted([u for u in ready(obs, [110]) if state['roles'].get(str(u['tag'])) in ['reinforcement', 'escort']
                     and str(u['tag']) not in state['injured'] and health(u) >= 0.8
                     and u['tag'] not in state['core']], key=lambda u: distance2(u, worker))[:2]
    for unit in escort:
        state['roles'][str(unit['tag'])] = 'escort'
        command(obs, state, out, unit, 'attack', waypoint, False)
    return 'travel' if now - trip['progress_at'] < 20 else 'travel_reservation_released'


def manage_expansion(obs, state, out, critical):
    if expansion_slots_full(obs, state):
        return 'in_flight'
    cluster = select_expansion(obs, state)
    if not cluster:
        schedule_resource_discovery(obs, state)
        state['route_request'] = {'point': toward(obs, obs['map']['start'], obs['map']['center'], 24, 14), 'purpose': 'resource_discovery'}
        return 'waiting_discovery'
    if state['now'] - cluster['visited'] > 30:
        state['route_request'] = {'point': position(cluster), 'purpose': 'resource_revisit'}
    candidates = expansion_candidates(obs, state, cluster)
    key = 'resource_' + cluster['id']
    old = state['builds'].get(key)
    if old and (old['status'] == 'ready_nonmining' or old['status'] == 'foundation' and not old.get('resource_geometry', True)):
        key += '_replacement_' + str(old.get('tag', 0))
        old = state['builds'].get(key)
    attempt = old['attempt'] if old else 0
    loc = candidates[attempt % len(candidates)]
    if old and old.get('placement') == 'exact' and old.get('outcome') == 'no_effect':
        loc = old['point']
    elif old and old.get('placement') == 'near' and old.get('outcome') == 'no_effect':
        alternatives = [p for p in candidates if distance2(p, old['point']) >= 36]
        if alternatives:
            loc = alternatives[0]
    route = route_builder(obs, state, out, cluster, loc)
    if route != 'arrived':
        return route
    trip = state['expansion_trip']
    outcome = build_structure(obs, state, out, 86, loc, key, 'near', trip['worker'], critical)
    if outcome == 'submitted':
        state['builds'][key].update(resource=True, cluster=cluster['id'])
        trip['status'] = 'submitted'
        state['route_request'] = None
    return outcome


def worker_retreat(obs, state, out, worker):
    """gen5 C04: a builder leaving an unsafe trip or a stalled build walks to the nearest safe resource townhall
    (builder_recovery). Without one it is released to mining instead of moving to the old start-shifted
    fallback point, which could lie inside the threat; a move never targets a point within 10 of a threat."""
    refuge = worker_refuge_base(obs, state, worker, None)
    key = str(worker['tag'])
    if refuge and safe(state, refuge, 10):
        state['builder_recovery'][key] = {'point': position(refuge), 'at': state['now']}
        state['roles'][key] = 'evacuating'
        command(obs, state, out, worker, 'move', position(refuge), True)
        return True
    release_worker_to_mining(obs, state, out, worker)
    return False


def release_worker_to_mining(obs, state, out, worker):
    """gen5 C04: send a drone straight back to the nearest valid mineral patch (gather, bypassing the 0.7 s
    re-command throttle because its previous order is being replaced on purpose) and record the claim."""
    key = str(worker['tag'])
    state['roles'][key] = 'miner'
    state['claims'].pop(key, None)
    patch = nearest(valid_mineral_targets(obs, state), worker)
    if patch and command(obs, state, out, worker, 'gather', target(patch), True):
        state['claims'][key] = {'target': patch['tag'], 'at': state['now'], 'progress_at': state['now'],
                                'anchor': position(worker), 'confirmed': False, 'last_seen': state['now'],
                                'best_distance': square_root(distance2(worker, patch))}
        return True
    return False


def safe_home_point(obs, state, loc):
    bases = [b for b in state['bases'] if b['safe']]
    return position(nearest(bases, loc)) if bases else toward(obs, obs['map']['start'], obs['map']['center'], -5, 0)


def valid_mineral_targets(obs, state):
    conceded = state.get('allin', {}).get('conceded_tag') if allin_active(state) else None
    # C04/AL4: a conceded natural's patches are invalid, so its workers transfer to the main.
    # gen5 C04: a nearby enemy no longer invalidates a base's patches; only an active transfer episode
    # (banelings or a heavy unfavorable threat with a safe destination) does.
    evacuated = [int(key) for key in state.get('worker_evacuations', {})]
    bases = [b for b in operational_townhalls(obs, state) if b['tag'] != conceded and b['tag'] not in evacuated]
    return [p for p in obs['neutral_units'] if p['mineral_contents'] > 0
            and any(distance2(p, b) <= 100 for b in bases)
            and any(len([r for r in obs['neutral_units'] if r['mineral_contents'] > 0 and distance2(r, b) <= 100]) > 2
                    for b in bases if distance2(p, b) <= 100)]


def reconcile_workers(obs, state):
    now = state['now']
    minerals = valid_mineral_targets(obs, state)
    gases = [g for g in ready(obs, [88]) if g['vespene_contents'] > 0]
    valid = minerals + gases
    valid_tags = [p['tag'] for p in valid]
    gas_tags = [g['tag'] for g in gases]
    visible = [str(w['tag']) for w in units(obs, 104)]
    mineral_owners = mineral_base_assignments(obs, state)
    kept = {}
    for key, claim in state['claims'].items():
        if claim['target'] not in valid_tags:
            continue
        if key in visible or claim['target'] in gas_tags and claim.get('confirmed') and now - claim.get('last_seen', claim['at']) <= 12:
            kept[key] = claim
    state['claims'] = kept
    for w in units(obs, 104):
        key = str(w['tag'])
        claim = state['claims'].get(key)
        history = state['worker_history'].setdefault(key, {})
        history['last_seen'] = now
        building = any(has_order(w, creation(obs, typ)) for typ in BUILDINGS)
        if building or state['roles'].get(key) == 'scout':
            state['claims'].pop(key, None)
            continue
        gather = [o for o in w['orders'] if o['ability_id'] in [1183, 3666] and o.get('target')
                  and o['target']['kind'] == 'unit' and o['target']['tag'] in valid_tags]
        returning = any(o['ability_id'] in [1184, 3667] for o in w['orders'])
        if gather:
            resource = next_row(valid, gather[0]['target']['tag'])
            state['claims'][key] = {'target': resource['tag'], 'at': now, 'progress_at': now,
                'anchor': position(w), 'confirmed': True, 'last_seen': now,
                'best_distance': square_root(distance2(w, resource))}
            history.update(last_target=resource['tag'], last_gather=now, resource_kind='gas' if resource['unit_type'] == 88 else 'mineral')
            if resource['unit_type'] != 88:
                base_tag = mineral_owners.get(str(resource['tag']))
                base = own_unit(obs, base_tag)
                history['gather_base'] = base['tag'] if base else None
            else:
                history['gather_base'] = None
        elif returning:
            if history.get('gather_base') and now - history.get('last_gather', -999) < 30:
                history.update(cycle_base=history['gather_base'], cycle_at=now)
            if claim:
                claim.update(progress_at=now, anchor=position(w), last_seen=now)
        elif claim:
            resource = next_row(valid, claim['target'])
            distance = square_root(distance2(w, resource))
            if distance <= claim.get('best_distance', distance + 1) - 1:
                claim.update(progress_at=now, anchor=position(w), best_distance=distance)
            claim['last_seen'] = now
            if now - claim['progress_at'] >= 8:
                history['failed_target'] = claim['target']
                state['claims'].pop(key)
        if w['is_idle']:
            state['worker_idle'].setdefault(key, now)
        else:
            state['worker_idle'].pop(key, None)
    for key, transfer in list(state['gas_transfers'].items()):
        gas = next_row(gases, int(key))
        worker = own_unit(obs, transfer['worker'])
        claim = state['claims'].get(str(transfer['worker']))
        acknowledged = claim and claim['target'] == int(key) and claim.get('confirmed')
        aggregate_ack = gas and gas['assigned_harvesters'] > transfer['aggregate_before']
        if aggregate_ack and claim and claim['target'] == int(key):
            claim['confirmed'] = True
        if worker and gas:
            distance = square_root(distance2(worker, gas))
            if distance <= transfer['best_distance'] - 1:
                transfer.update(best_distance=distance, progress_at=now)
        latest = state['commands'].get(str(transfer['worker']), {})
        contradicted = bool(worker and any(has_order(worker, creation(obs, typ)) for typ in BUILDINGS)
                            or latest.get('at', -999) > transfer['at'] and latest.get('target') != {'kind': 'unit', 'tag': int(key)})
        if not gas or acknowledged or aggregate_ack or contradicted or now - transfer['progress_at'] >= 8:
            state['gas_transfers'].pop(key)
            if not acknowledged and not aggregate_ack and claim and not claim.get('confirmed'):
                state['claims'].pop(str(transfer['worker']), None)
    state['worker_history'] = {k: v for k, v in state['worker_history'].items()
                               if k in visible or k in state['claims']}
    state['worker_absence'] = [k for k in state['claims'] if k not in visible]
    for gas in gases:
        gas_load(obs, state, gas)


def refill_selected_gas(obs, state, out, minerals, gases, loads, gas_targets, transferred):
    mineral_tags = [p['tag'] for p in minerals]
    miners = [w for w in units(obs, 104) if state['roles'].get(str(w['tag'])) == 'miner'
              and state['claims'].get(str(w['tag']), {}).get('target') in mineral_tags and safe(state, w, 10)]
    mineral_workers = len(miners)
    for index, gas in enumerate(gases):
        key = str(gas['tag'])
        floor = [12, 18, 22, 26, 32, 36][min(index, 5)]
        if gas_load(obs, state, gas) >= gas_targets[key] or key in state['gas_transfers']:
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


def harvest_actions(obs, state):
    out = []
    threats = worker_threat_assessment(obs, state)
    emergency_worker_surround(obs, state, out, threats)
    worker_evacuation_actions(obs, state, out, threats)
    minerals = valid_mineral_targets(obs, state)
    gases = operating_extractors(obs, state)
    resources = minerals + gases
    loads = {str(p['tag']): [] for p in resources}
    for key, claim in state['claims'].items():
        if str(claim['target']) in loads:
            loads[str(claim['target'])].append(key)
    targets = selected_gas_targets(obs, state, gases)
    transferred = 0
    gas_removed = []
    workers = sorted(units(obs, 104), key=lambda w: (not w['is_idle'], w['tag']))
    for worker in workers:
        key = str(worker['tag'])
        if state['roles'].get(key) in ['builder', 'scout'] or not available_actor(state, worker):
            continue
        # gen5 C04: no blanket evacuation. Worker defenders and short damage steps keep their orders.
        if key in state['worker_defense'] or state['worker_steps'].get(key, -999) > state['now']:
            continue
        state['roles'][key] = 'miner'
        if any(o['ability_id'] in [1184, 3667] for o in worker['orders']):
            continue
        claim = state['claims'].get(key)
        assigned = next_row(resources, claim['target']) if claim else None
        gas = assigned and assigned['unit_type'] == 88
        load = gas_load(obs, state, assigned) if gas else len(loads.get(str(assigned['tag']), [])) if assigned else 0
        limit = targets.get(str(assigned['tag']), 2) if assigned else 0
        keep = assigned and load <= limit
        if gas and (assigned['tag'] in gas_removed or str(assigned['tag']) in state['gas_departures']) and not worker['is_idle']:
            continue
        if keep and not worker['is_idle']:
            continue
        choices = [assigned] if keep else []
        if not choices:
            choices = [p for p in minerals if len(loads[str(p['tag'])]) - int(key in loads[str(p['tag'])]) < 2]
            if not choices:
                choices = [g for g in gases if gas_load(obs, state, g) < targets[str(g['tag'])]
                           and str(g['tag']) not in state['gas_transfers']]
            if not choices and worker['is_idle']:
                choices = minerals
        if not choices:
            continue
        failed = state['worker_history'].get(key, {}).get('failed_target')
        choices.sort(key=lambda p: (p['tag'] == failed, distance2(worker, p), p['tag']))
        chosen = choices[0]
        long_transfer = distance2(worker, chosen) > 225
        if long_transfer and (state['now'] < state['next_transfer'] or transferred >= 4):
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
    state['harvest_loads'] = {key: len(tags) for key, tags in loads.items()}
    for gas in gases:
        gas_load(obs, state, gas)
    return result(state, out)


def home_assessment(obs, state):
    bases=operational_townhalls(obs,state)
    ground={'is_flying':False}
    home=[e for e in obs['enemy_units'] if potential_harm(e,ground) and any(distance2(e,b)<=625 for b in bases)
          and (e['unit_type'] not in WORKERS or any(distance2(e,w)<=9 for w in units(obs,104)))]
    state['home_enemies']=[e['tag'] for e in home]
    if home or state['home_damage']:
        state['home_last_threat']=state['now']
    state['home_quiet']=state['now']-state['home_last_threat']
    location=center(home,bases[0] if bases else obs['map']['start'])
    if state.get('defend_target'):
        # gen5 C03: the defend target (hysteresis over threat clusters) replaces the centre of all home enemies.
        location=state['defend_target']['point']
    local=nearby(ready(obs,list(MOBILE)+[126,98,99]),location,14)
    protected=nearby(ready(obs,[104]+list(TOWNS)),location,14)
    assessment=assess_force(state, local+protected,home)
    state['home_force']=assessment
    state['home_point']=location
    # C03/M05: visible enemy army supply within 30 of a townhall; >= 4 supply is a defend trigger.
    near=[e for e in obs['enemy_units'] if not e['is_structure'] and weight(e)>0 and any(distance2(e,b)<=900 for b in bases)]
    state['home_threat_supply']=enemy_army_supply(near)
    state['home_threat_point']=center(near,location) if near else None
    state['home_defense']=state['home_threat_supply']>=4
    if near:
        state['home_army_seen_at']=state['now']
    unsafe=bool(state['home_damage'] or home and not assessment['favorable'])
    if unsafe:
        state['unsafe_home_at']=state['now']
    state['pressure']=unsafe or state['now']-state.get('unsafe_home_at',-999)<15
    state['home_recall']=bool(home and (not assessment['favorable'] or state['home_defense']))
    state['home_recalled_tags']=[]
    state['full_home_recall']=False
    if state['home_recall']:
        defenders=list(local)+protected
        offensive=state['mode'] not in ['assemble','regroup','defend']
        choices=sorted([u for u in ready(obs,MOBILE) if u not in local and health(u)>=0.7
                        and state['roles'].get(str(u['tag'])) not in ['scout','injured','morph']
                        and not (offensive and u['tag'] in state['core'])],key=lambda u:distance2(u,location))
        for unit in choices:
            # Hypothetical detachment capacity is explicitly a planning estimate, not arrived defense.
            # Favorable recall still keeps a 1.5x supply cushion over the visible home threat.
            if assess_force(state, defenders,home)['favorable'] and combat_supply([d for d in defenders if d['unit_type'] in MOBILE])>=1.5*state['home_threat_supply']:
                break
            state['home_recalled_tags'].append(unit['tag'])
            defenders.append(dict(unit,x=location['x'],y=location['y']))
        state['full_home_recall']=not assess_force(state, defenders,home)['favorable'] or bool(state['home_damage'] and len([b for b in state['bases'] if b.get('mining')])<=1)
    state['early_pressure']=state['pressure'] or state['now']<150 and sum(e['unit_type']==105 for e in home)>=6 or allin_active(state)


def force_assessment(allies, enemies):
    relevant = [e for e in enemies if relevant_enemy_value(e, allies) > 0]
    margin = 1.5 if any(e['unit_type'] in [9, 503] for e in relevant) or sum(e['unit_type'] == 98 for e in relevant) >= 2 else 1.2
    return score_force(allies, relevant, margin)


def score_force(allies, relevant, margin):
    enemy_ground = sum(relevant_enemy_value(e, allies) for e in relevant if not e['is_flying'])
    enemy_air = sum(relevant_enemy_value(e, allies) for e in relevant if e['is_flying'])
    ground_only = sum(weight(a) for a in allies if attack_domains(a)['ground'] and not attack_domains(a)['air'])
    air_only = sum(weight(a) for a in allies if attack_domains(a)['air'] and not attack_domains(a)['ground'])
    dual = sum(weight(a) for a in allies if attack_domains(a)['air'] and attack_domains(a)['ground'])
    air_share = min(dual, max(0, margin * enemy_air - air_only)) if enemy_air else 0
    own_air = air_only + air_share
    own_ground = ground_only + dual - air_share
    own_total = ground_only + air_only + dual
    enemy_total = enemy_ground + enemy_air
    favorable = own_ground >= margin * enemy_ground and own_air >= margin * enemy_air and own_total >= margin * enemy_total
    return {'ground': enemy_ground, 'air': enemy_air, 'own_ground': own_ground, 'own_air': own_air,
        'own_total': own_total, 'enemy_total': enemy_total, 'ground_ratio': own_ground / enemy_ground if enemy_ground else 999,
        'air_ratio': own_air / enemy_air if enemy_air else 999, 'margin': margin, 'favorable': favorable,
        'relevant_enemy_tags': [e['tag'] for e in relevant], 'uncertain_domain_tags': [e['tag'] for e in relevant if attack_domains(e)['uncertain']],
        'dual_allocation': {'air': air_share, 'ground': dual-air_share},
        'exposed_tags': [a['tag'] for a in allies if any(potential_harm(e,a) and distance2(e,a)<=196 for e in relevant)]}


def worker_target(obs, state):
    workers = effective_workers(obs, state, True)
    if state['home_force']['air'] > 0 and state['home_force']['air_ratio'] < 1.2:
        return int(workers)
    target_count = 16
    in_flight = resource_base_in_flight(obs, state)
    if in_flight:
        target_count = 22
    if state['usable_bases'] >= 2:
        # C05/E01: standard two-base droning to 38, 44 with a third base in flight or >= 3 operating extractors.
        target_count = 38
        if in_flight or len(operating_extractors(obs, state)) >= 3:
            target_count = 44
    if tech(obs, 100):
        target_count = max(target_count, 32)
    if state['usable_bases'] >= 3:
        target_count = 60 if len(operating_extractors(obs, state)) < 6 else 66
    if state['usable_bases'] >= 4 and state['phase'] in ['late_game', 'end_game']:
        target_count = 66
    if state['mining_bases'] >= 5 and state['phase'] in ['late_game', 'end_game']:
        target_count = 70
    if state['natural_wait'] is not None and state['now'] - state['natural_wait'] >= 20:
        target_count = max(target_count, min(24, state['capacity']))
    if allin_active(state):
        # gen5 C02/R1-R3: 22 during the read's drone window; after the cut hold the current count within
        # [16, 22] so only losses below 16 are replaced.
        target_count = READ_DRONE_CAP
        if read_cut_active(obs, state):
            target_count = max(READ_DRONE_FLOOR, min(READ_DRONE_CAP, int(workers)))
    elif state['early_pressure']:
        # C05/E01: early_pressure without the latch caps at 28 on two bases / 22 on one.
        target_count = min(target_count, 28 if state['usable_bases'] >= 2 else 22)
    headroom = 8 if any(r['type'] == 86 and r.get('resource') and r['status'] == 'foundation'
                       and (own_unit(obs, r.get('tag')) or {}).get('build_progress', 0) >= 0.5
                       and safe(state, r['point'], 25) for r in state['builds'].values()) else 0
    if not workers and (units(obs, 151) or operational_townhalls(obs, state)):
        return 1
    builders = sum(state['roles'].get(str(w['tag'])) == 'builder' for w in units(obs, 104))
    goal = min(target_count, state['capacity'] + headroom + builders)
    if any(b['resource_capable'] for b in state['bases']):
        # gen5 C05: never below min(current workers, 16) and never 0 while a townhall with >= 4 patches lives.
        goal = max(goal, min(int(workers), READ_DRONE_FLOOR), 1)
    return goal


def gas_demand(obs, state):
    workers = effective_workers(obs, state, False)
    eligible = state['natural_wait'] is not None and (state['now'] - state['natural_wait'] >= 20 or any(r['type'] == 86 and r.get('resource') and r['status'] in ['foundation', 'complete', 'mining'] for r in state['builds'].values()))
    demand = 1 if eligible and workers >= 16 else 0
    if workers >= 24 and workers - 6 >= 18 and (count(obs, state, 110) >= 4 or state['air']):
        demand = 2
    if workers >= 28 and not allin_active(state) and not state['early_pressure']:
        # C05/E02: standard branch takes the second gas at 28 workers without waiting for 4 roaches.
        demand = max(demand, 2)
    if workers >= 32 and workers - 9 >= 22 and (tech(obs, 100) or state['air']):
        demand = 3
    if workers >= 40 and workers - 12 >= 26 and planned_structure_count(obs, state, 91):
        demand = 4
    if workers >= 38 and (tech(obs, 100) or count(obs, state, 100) > 0):
        # C05/ST4: extractors 3 and 4 at 38 workers once the Lair has started (count includes the morph order).
        demand = max(demand, 4)
    if workers >= 52 and state['usable_bases'] >= 3:
        demand = 5
    if workers >= 60 and state['mining_bases'] >= 3:
        demand = 6
    if state['mining_bases'] >= 5 and planned_structure_count(obs, state, 93) > 0:
        demand = 8 if workers >= 66 else 7
    if state['pressure']:
        demand = max(1 if eligible else 0, min(demand, len(operating_extractors(obs, state))))
    if allin_active(state):
        demand = 1 if eligible or tech(obs, 89) else 0
    return demand


def queen_target(obs, state):
    operating = base_queen_coverage(obs, state)
    spare = 2 if operating >= 3 or state['air'] else 1 if effective_workers(obs, state, True) >= 28 else 0
    if state.get('unknown_insurance') or state['early_pressure']:
        spare = max(spare, 1)
    if allin_active(state) and operating:
        # gen5 C02/R4: one per townhall plus one defensive (3 on two bases); a 4th only after 8 ready roaches.
        if len(ready(obs, [110])) >= 8:
            return min(4, operating + 2)
        return min(3, operating + 1)
    return operating + spare if operating else 0


def assign_roles(obs, state):
    recovering = recovering_wave_tags(state)
    active_builders = [r['worker'] for r in state['builds'].values() if r['status'] in ['submitted', 'ordered', 'placeholder_or_pending']]
    trip = state['expansion_trip']
    if trip and trip['status'] in ['travel', 'waiting_route', 'arrived'] and state['now'] - trip['progress_at'] < 20:
        active_builders.append(trip['worker'])
    for w in units(obs, 104):
        key = str(w['tag'])
        if key in state['builder_recovery']:
            state['roles'][key] = 'evacuating'
            continue
        if w['tag'] in active_builders or any(has_order(w, creation(obs, t)) for t in BUILDINGS):
            state['roles'][key] = 'builder'
        elif state['roles'].get(key) != 'scout':
            state['roles'][key] = 'miner'
    bases = operational_townhalls(obs, state)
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
    active_scouts = [task['actor'] for task in state['tasks'].values() if task['status'] in ['traveling', 'suspended'] and task.get('actor')]
    raid_tags = state['raid']['tags'] if state['raid'] else []
    traveling = state['mode'] not in ['assemble', 'regroup', 'defend']
    protected_core = list(state['core']) if traveling else []
    home_hydras = sorted([u for u in ready(obs, [107]) if u['tag'] not in raid_tags and u['tag'] not in recovering and u['tag'] not in protected_core and health(u) >= 0.7],
                         key=lambda u: (state['roles'].get(str(u['tag'])) != 'home', distance2(u, obs['map']['start']), u['tag']))[:2] if state['air'] and (len(ready(obs, [107])) >= 8 or state['home_force']['air'] > 0 and state['home_force']['air_ratio'] < 1.2) else []
    home_tags = [u['tag'] for u in home_hydras]
    lings = [u for u in ready(obs, [105]) if u['tag'] not in active_scouts and u['tag'] not in raid_tags and u['tag'] not in protected_core and health(u) >= 0.7]
    home_tags.extend([u['tag'] for u in sorted(lings, key=lambda u: u['tag'])[:4]])
    if len(ready(obs, [110])) >= 4:
        reserves = sorted([u for u in ready(obs, [110]) if u['tag'] not in raid_tags and u['tag'] not in recovering and u['tag'] not in protected_core and not is_morphing(u,state) and health(u) >= 0.7], key=lambda u: (state['roles'].get(str(u['tag'])) != 'home', distance2(u, obs['map']['start']), u['tag']))[:(4 if len(lings) < 4 else 2)]
        home_tags.extend([u['tag'] for u in reserves])
    home_tags.extend(state.get('home_recalled_tags', []))
    if allin_active(state):
        # C04/A01-response: every mobile unit holds at the natural until the read releases.
        home_tags.extend([u['tag'] for u in ready(obs, MOBILE) if u['tag'] not in raid_tags])
    for u in ready(obs, MOBILE):
        key = str(u['tag'])
        if is_morphing(u, state):
            state['roles'][key] = 'morph'
            continue
        if u['unit_type'] in [110, 107, 688] and health(u) < (0.30 if u['unit_type'] == 110 else 0.40):
            state['injured'].setdefault(key, state['now'])
        if u['tag'] in active_scouts:
            role = 'scout'
        elif u['tag'] in raid_tags:
            role = 'raid'
        elif key in state['injured']:
            role = 'injured'
        elif u['tag'] in recovering:
            role = 'reinforcement'
        elif u['tag'] in home_tags:
            role = 'home'
        elif state['roles'].get(key) == 'escort' and trip and trip['status'] == 'travel':
            role = 'escort'
        else:
            role = 'main' if u['tag'] in state['core'] or state['mode'] in ['assemble', 'regroup'] else 'reinforcement'
        state['roles'][key] = role
    for u in ready(obs, [129]):
        state['roles'][str(u['tag'])] = 'detector'
    state['core'] = [tag for tag in state['core'] if state['roles'].get(str(tag)) == 'main'
                     and own_unit(obs, tag) and not is_morphing(own_unit(obs, tag), state)]


PHASE_RANK = {'opening': 0, 'early_game': 1, 'mid_game': 2, 'late_game': 3, 'end_game': 4}


def select_phase(obs, state):
    supply = combat_supply(ready(obs, MOBILE))
    workers = effective_workers(obs, state, False)
    state['recovery'] = workers < 24 or not tech(obs, 89) or not tech(obs, 97)
    developed = state['mining_bases'] >= 3 and workers >= 60 and supply >= 80
    # gen5 C05: 'depleted' needs >= 1200 s, owned-base minerals < 6000 and a pending replacement; a one-base
    # state earlier is a recovery, never end_game.
    depleted = state['now'] >= 1200 and sum(b['minerals'] for b in state['bases']) < 6000 and state['replacement']
    if state['now'] < 1200 and state['mining_bases'] <= 1 and state['now'] >= 300:
        state['recovery'] = True
    cleaned = sum(r.get('reason') == 'visited_repeated_absence_not_global_elimination' and r.get('enemy_resource_objective', False) for r in state['searched'].values()) >= 2 and not any(weight(e) > 0 for e in obs['enemy_units'])
    previous = state['phase']
    if depleted or cleaned:
        phase = 'end_game'
    elif developed or state['now'] >= 900:
        phase = 'late_game'
    elif tech(obs, 91) and len(ready(obs, [107])) >= 6 and supply >= 40 or state.get('launch_kind') == 'assault' and state['offense']['departed']:
        phase = 'mid_game'
    elif tech(obs, 89) and tech(obs, 97) and ready(obs, [126]) and (state['mining_bases'] >= 2 or state['natural_wait'] is not None and state['now'] - state['natural_wait'] >= 30):
        phase = 'early_game'
    else:
        phase = 'opening'
    # gen5 C05: mid/late never regress to opening/early; early never regresses to opening after 240 s.
    if previous in ['mid_game', 'late_game'] and PHASE_RANK[phase] < PHASE_RANK['mid_game']:
        phase = previous
    elif previous == 'early_game' and phase == 'opening' and state['now'] >= 240:
        phase = previous
    state['phase'] = phase
    if not operational_townhalls(obs, state) and not units(obs, 104) and not units(obs, 151):
        state['blockers']['economic_recovery'] = 'no_worker_no_base_no_larva'


def choose_plan(obs, state):
    update_defend_target(obs, state)
    home_assessment(obs, state)
    evaluate_replacement(obs, state)
    select_phase(obs, state)
    update_recovery_economy(obs, state)
    selected_gas_targets(obs, state, operating_extractors(obs, state))
    state['worker_target'] = worker_target(obs, state)
    state['gas_demand'] = gas_demand(obs, state)
    state['queen_target'] = queen_target(obs, state)
    scout_schedule(obs, state)
    assign_roles(obs, state)
    update_army_estimate(obs, state)
    if state['now'] >= 195 and not allin_active(state) and not state['early_pressure']:
        milestone(state, 'branch_standard', {'workers': effective_workers(obs, state, False), 'worker_target': state['worker_target']})
    select_objective(obs, state, False)
    manage_rally(obs, state)
    select_army_mode(obs, state)
    return result(state, [])


def manage_supply(obs, state, out):
    used = obs['supply_used']
    now = state['now']
    history = [h for h in state['supply_history'] if now - h['at'] <= 30]
    history.append({'at': now, 'used': used})
    state['supply_history'] = history
    growth = max(0, used - history[0]['used']) / max(1, now - history[0]['at'])
    lead = max(6 if used < 40 else 10 if used < 100 else 16, growth * 25)
    queen_due = tech(obs, 89) and count(obs, state, 126) < state['queen_target']
    if queen_due:
        lead += 2
    if next_army_type(obs, state) == 688:
        lead += 1
    prospective = obs['supply_left'] + 8 * pending(obs, state, 106)
    workers = effective_workers(obs, state, True)
    first = obs['supply_cap'] <= 12 and workers >= 9 and not pending(obs, state, 106)
    needed = max(0, int((lead - prospective + 7) // 8))
    if first:
        needed = max(1, needed)
    if workers < 9 and obs['supply_left'] >= 2:
        needed = 0
    # C05/E03 rule 1: Overlord losses (cap below used) or a near-max cap take supply ahead of every reservation.
    urgent = obs['supply_cap'] < used or obs['supply_cap'] < 200 and used >= 180
    if urgent:
        needed = max(needed, 1)
    state['supply_priority'] = urgent
    for packet in range(needed):
        if obs['supply_cap'] + 8 * pending(obs, state, 106) >= 200:
            break
        if urgent:
            if not produce(obs, state, out, 106, True):
                if production_actor(obs, state, 106) and state['ledger']['reservation'] not in [None, 'supply']:
                    release_reservation(state)
                if production_actor(obs, state, 106):
                    reserve_item(state, 'supply', production_cost(obs, 106)[0], 0)
                break
            continue
        if not fund_production(obs, state, out, 106, 'supply'):
            break


def manage_queens(obs, state, out):
    coverage = base_queen_coverage(obs, state)
    desired = state['queen_target']
    if allin_active(state):
        # gen5 C02/R4 recovery: under the read a dead Queen is requeued only with >= 4 roaches or no Warren yet.
        facts = state['allin']
        living = len(ready(obs, [126]))
        facts['queen_peak'] = max(facts.get('queen_peak', 0), living)
        if living < facts['queen_peak'] and tech(obs, 97) and count(obs, state, 110) < READ_FIRST_ROACHES:
            state['blockers']['read_queen_replacement'] = 'waiting_first_roaches'
            return
    for packet in range(max(0, int(desired - count(obs, state, 126)))):
        purpose = 'base_inject_queen' if count(obs, state, 126) < coverage else 'spare_queen'
        if purpose == 'spare_queen' and count(obs, state, 110) < 4 and not state['air'] and not state.get('unknown_insurance') and not allin_active(state):
            break
        if not fund_production(obs, state, out, 126, purpose):
            break


def planned_structure_count(obs, state, typ):
    awaiting = sum(r['type'] == typ and r['status'] == 'submitted' for r in state['builds'].values())
    return max(count(obs, state, typ), len(ready(obs, [typ])) + awaiting)


def manage_gas(obs, state, out):
    demand = state['gas_demand']
    operating = operating_extractors(obs, state)
    outstanding = sum(r['type'] == 88 and r['status'] in ['submitted', 'ordered', 'placeholder_or_pending', 'foundation'] for r in state['builds'].values())
    unfinished = len([u for u in units(obs, 88) if u['build_progress'] < 1])
    if len(operating) + max(outstanding, unfinished, pending(obs, state, 88)) >= demand:
        return
    bases = operational_townhalls(obs, state)
    geysers = [g for g in obs['neutral_units'] if g['vespene_contents'] > 0 and any(distance2(g, b) <= 144 for b in bases)
               and safe(state, g, 15) and not nearby(units(obs, 88), g, 3)
               and not any(r['type'] == 88 and r['status'] in ['submitted', 'ordered', 'placeholder_or_pending', 'foundation']
                           and distance2(r['point'], g) < 9 for r in state['builds'].values())]
    geysers.sort(key=lambda g: (distance2(g, obs['map']['start']), g['tag']))
    if geysers:
        g = geysers[0]
        status = build_structure(obs, state, out, 88, g, 'gas_' + str(g['tag']), 'exact', None, False)
        state['task_outcomes']['gas'] = status


def execute_opening(obs, state, out):
    workers = effective_workers(obs, state, True)
    living = effective_workers(obs, state, False)
    if not planned_structure_count(obs, state, 89) and living >= (1 if state['now'] >= 180 else 10 if state['early_pressure'] else 14):
        if not ensure_building(obs, state, out, 89, 1, state['ledger']['reservation'] is None):
            if construction_workers(obs, state):
                reserve_item(state, 'pool', 200, 0)
    if tech(obs, 89):
        manage_queens(obs, state, out)
    if state['natural_wait'] is not None and state['usable_bases'] < 2 and not state['pressure']:
        outcome = manage_expansion(obs, state, out, state['ledger']['reservation'] is None)
        state['task_outcomes']['natural'] = outcome
        if outcome == 'waiting_resources':
            reserve_item(state, 'natural', 300, 0)
    manage_gas(obs, state, out)
    allin = allin_active(state)
    if tech(obs, 89) and (allin or units(obs, 88) and workers >= 18 or state['early_pressure'] and workers >= 16 or state['now'] >= 300 and workers >= 12):
        if not planned_structure_count(obs, state, 97):
            # C04/B08: under the all-in read the Roach Warren is protected and precedes every spine.
            protected = allin and state['ledger']['reservation'] in [None, 'warren']
            if not ensure_building(obs, state, out, 97, 1, protected) and construction_workers(obs, state):
                if allin and state['ledger']['reservation'] not in [None, 'warren', 'supply']:
                    release_reservation(state)
                reserve_item(state, 'warren', 150, 0)
    if allin:
        # gen5 C02: the first 4 roaches (and the drone window) are funded before any spine; afterwards the
        # spine is funded first so its 100 minerals are not spent by larvae in the same tick.
        if count(obs, state, 110) < READ_FIRST_ROACHES:
            allin_defense_production(obs, state, out)
            allin_static_defense(obs, state, out)
        else:
            allin_static_defense(obs, state, out)
            allin_defense_production(obs, state, out)
        return
    ling_goal = 12 if state['pressure'] and count(obs, state, 110) < 4 else 6
    if tech(obs, 89) and count(obs, state, 126) > 0 and count(obs, state, 110) < 4:
        for larva in units(obs, 151):
            if count(obs, state, 105) >= ling_goal:
                break
            if not fund_production(obs, state, out, 105, 'opening_lings'):
                break
    if tech(obs, 97) and count(obs, state, 110) < 4:
        for larva in units(obs, 151):
            if count(obs, state, 110) >= 4 or not fund_production(obs, state, out, 110, 'roach_defense_floor'):
                break


def defensive_structures(obs, state, out):
    if not tech(obs, 89):
        return
    for base in state['bases']:
        ground = [e for e in nearby(obs['enemy_units'], base, 25) if not e['is_flying'] and weight(e) > 0]
        air = [e for e in nearby(obs['enemy_units'], base, 14) if e['is_flying'] and weight(e) > 0]
        for typ in [98, 99]:
            wanted = int(bool(ground and state['pressure'])) if typ == 98 else int(bool(local_air_insurance(obs, state, base) and len(base['patches']) >= 4))
            if typ == 99 and len(air) >= 6:
                wanted = 2
            if typ == 98 and ground:
                assessment = assess_force(state, nearby(ready(obs, list(MOBILE) + [126, 98]), base, 12), ground)
                if assessment['ground'] > 1.5 * assessment['own_ground']:
                    wanted = 2
            existing = len(nearby(units(obs, typ), base, 12))
            requests = sum(r['type'] == typ and distance2(r['point'], base) <= 144 and r['status'] in ['submitted', 'ordered', 'placeholder_or_pending'] for r in state['builds'].values())
            if existing + requests >= wanted:
                continue
            patches = [p for p in valid_mineral_targets(obs, state) if p['tag'] in base['patches']]
            goal = center(ground, obs['map']['center']) if typ == 98 else center(patches, base)
            loc = toward(obs, base, goal, 6 if typ == 98 else 3, 3)
            key = 'static_' + str(base['tag']) + '_' + str(typ) + '_' + str(existing)
            urgent = bool(air or state['home_recall'])
            protected = urgent and state['ledger']['reservation'] not in ['supply', 'base_inject_queen']
            outcome = build_structure(obs, state, out, typ, loc, key, 'near', None, protected)
            if outcome == 'waiting_resources' and construction_workers(obs, state):
                reserve_item(state, 'home_' + str(typ), production_cost(obs, typ)[0], 0)


def forward_base_spines(obs, state, out):
    """C02/B05: standard branch from 8:00 with >= 3 operational townhalls and >= 300 minerals, never under
    early_pressure or the all-in latch: keep 2 Spine Crawlers within 8 of a point 5 from the forward base
    toward the enemy start, one build at a time (keys forward_spine_<i>). A spine lost after the peak was
    reached is rebuilt only at home_quiet >= 30. state['forward_spines'] is a single {base, peak} record."""
    if state['now'] < 480 or state['early_pressure'] or allin_active(state) or not tech(obs, 89):
        return 'inactive'
    towns = operational_townhalls(obs, state)
    if len(towns) < 3 or obs['minerals'] < 300:
        return 'waiting_bases_or_minerals'
    forward = nearest(towns, enemy_start_point(obs))
    if distance2(forward, obs['map']['start']) <= 225:
        return 'forward_base_is_main'
    site = toward(obs, forward, enemy_start_point(obs), 5, 0)
    record = state['forward_spines']
    if record.get('base') != forward['tag']:
        state['forward_spines'] = record = {'base': forward['tag'], 'peak': 0}
    # Count spines around the forward Hatchery (14) as well as at the site, because near-placement may shift
    # the foundation; this prevents repeated builds when the adapter places a spine off the requested point.
    existing = len([s for s in units(obs, 98) if distance2(s, site) <= 64 or distance2(s, forward) <= 196])
    record['peak'] = max(record['peak'], existing)
    if any(r['type'] == 98 and r['status'] in ['submitted', 'ordered', 'placeholder_or_pending'] and distance2(r['point'], site) <= 196
           for r in state['builds'].values()):
        return 'in_flight'
    if existing >= 2:
        return 'satisfied'
    if existing < record['peak'] and state['home_quiet'] < 30:
        return 'rebuild_waits_for_quiet'
    key = 'forward_spine_' + str(existing)
    loc = toward(obs, forward, enemy_start_point(obs), 5, 2.5 if existing % 2 == 0 else -2.5)
    outcome = build_structure(obs, state, out, 98, loc, key, 'near', None, False)
    state['task_outcomes']['forward_spine'] = outcome
    return outcome


def next_army_type(obs, state):
    roaches = count(obs, state, 110)
    hydras = count(obs, state, 107)
    ravagers = count(obs, state, 688)
    corruptors = count(obs, state, 112)
    if not tech(obs, 97):
        return 105 if count(obs, state, 105) < (12 if state['pressure'] else 6) else None
    if allin_active(state):
        return 110
    if roaches < (6 if state['air'] else 8):
        return 110
    hydra_floor = max(8, min(24, 2 * state['mutalisks'])) if state['air'] else 8
    if tech(obs, 91) and hydras < 8:
        return 107
    if state['heavy_air'] and tech(obs, 92):
        goal = max(6, min(14, 2 * state['broodlords'] + 4))
        if corruptors < 6 or corruptors < goal and state['larva_cycle'] % 2 == 0:
            return 112
    if tech(obs, 91) and hydras < hydra_floor:
        return 107
    if not tech(obs, 91):
        return 110 if roaches < 14 or state['pressure'] else None
    if tech(obs, 93):
        return late_army_type(obs, state, roaches, hydras, ravagers)
    shares = {'default': [0.60, 0.30, 0.10], 'ranged': [0.60, 0.25, 0.15], 'swarm': [0.75, 0.15, 0.10], 'air': [0.35, 0.60, 0.05], 'ultra': [0.40, 0.50, 0.10]}[state['composition']]
    total = 2 * roaches + 2 * hydras + 3 * ravagers
    target_supply = max(54, total + 4)
    deficits = [[110, (shares[0] * target_supply - 2 * roaches) / shares[0]],
                [107, (shares[1] * target_supply - 2 * hydras) / shares[1]],
                [688, (shares[2] * target_supply - 3 * ravagers) / shares[2]]]
    if ravagers >= (2 if state['air'] else 6) or roaches <= (6 if state['air'] else 12):
        deficits = [d for d in deficits if d[0] != 688]
    return max(deficits, key=lambda d: d[1])[0]


def late_army_shares(state):
    """C07/A-late: supply shares [ultralisk, hydralisk, roach, ravager] once the Ultralisk Cavern is ready."""
    now = state['now']
    enemy_ultras = sum(e['unit_type'] == 109 and now - e['seen'] <= 90 for e in state['enemy_mobile'].values())
    broods = sum(e['unit_type'] == 114 and now - e['seen'] <= 90 for e in state['enemy_mobile'].values())
    if broods >= 2 or state['heavy_air'] or state['air']:
        return [0.15, 0.45, 0.25, 0.05]
    if enemy_ultras >= 4:
        return [0.15, 0.45, 0.35, 0.05]
    return [0.30, 0.40, 0.25, 0.05]


def late_army_type(obs, state, roaches, hydras, ravagers):
    """C07: Ultralisks first while below their share (gas >= 200), else the largest supply deficit."""
    ultras = count(obs, state, 109)
    shares = late_army_shares(state)
    total = 6 * ultras + 2 * hydras + 2 * roaches + 3 * ravagers
    target_supply = max(80, total + 6)
    if 6 * ultras < shares[0] * target_supply and obs['vespene'] >= 200:
        return 109
    deficits = [[107, (shares[1] * target_supply - 2 * hydras) / shares[1]],
                [110, (shares[2] * target_supply - 2 * roaches) / shares[2]],
                [688, (shares[3] * target_supply - 3 * ravagers) / shares[3]]]
    if ravagers >= 6 or roaches <= 12:
        deficits = [d for d in deficits if d[0] != 688]
    return max(deficits, key=lambda d: d[1])[0]


def scout_replacement_due(obs, state):
    losses = [t for t in state['scout_losses'] if state['now'] - t <= 60]
    scouts = [u for u in ready(obs, [105]) if state['roles'].get(str(u['tag'])) == 'scout']
    return (len(scouts) < 2 and len(losses) <= 2 and state['home_quiet'] >= 15
            and count(obs, state, 110) >= 4 and (not losses or state['now'] - losses[-1] >= 10)
            and count(obs, state, 105) < 2)


def army_production(obs, state, out):
    if scout_replacement_due(obs, state):
        produce(obs, state, out, 105, False)
    state['army_floor'] = army_floor_status(obs, state)
    if allin_active(state):
        # gen5 C02: allin_defense_production (execute_opening) owns the larvae while the read is latched.
        return
    recovery_split = recovery_split_active(obs, state)
    for larva in units(obs, 151):
        if not available_actor(state, larva):
            continue
        workers = effective_workers(obs, state, True)
        typ = next_army_type(obs, state)
        # Opening supply packet is acknowledged before further Drone spending.
        if obs['supply_cap'] <= 12 and workers >= 9 and not pending(obs, state, 106):
            continue
        if obs['supply_cap'] <= 12 and obs['supply_left'] <= 2 and pending(obs, state, 106):
            continue
        if any(u['build_progress'] >= 0.8 for u in units(obs, 89)) and count(obs, state, 126) < base_queen_coverage(obs, state):
            state['ledger']['reserved_supply'] = max(2, state['ledger'].get('reserved_supply', 0))
        # gen5 C02: a base under attack never takes the economy below 16 drones on purpose (gen4: 12).
        worker_due = workers < state['worker_target'] and (not state['pressure'] or workers < READ_DRONE_FLOOR)
        if remax_active(obs, state) and workers >= state.get('worker_peak', 0) - 2:
            # C08/E03 rule 4: after a trade, drones only replace worker losses until supply 180.
            worker_due = False
        floor = state['army_floor']
        if floor == 'deficit' and typ is None and tech(obs, 97):
            typ = 110
        if floor == 'severe' and workers >= 12 and not recovery_split:
            # C05/E05: below 0.4 x E_est the army takes every larva (gen5 C06: not in a threat-free recovery).
            worker_due = False
            if typ is None and tech(obs, 97):
                typ = 110
        if allin_released_burst(obs, state):
            worker_turn = state['larva_cycle'] % 3 < 2
        elif recovery_split:
            # gen5 C06: recovery without a visible threat splits larvae 2 drones : 1 army.
            worker_turn = state['larva_cycle'] % 3 < 2
        elif count(obs, state, 110) < 4 and tech(obs, 97):
            worker_turn = False
        elif floor == 'deficit':
            # C05/E05: below 0.6 x E_est larvae alternate army/drone 1:1.
            worker_turn = state['larva_cycle'] % 2 == 0
        elif workers < 28:
            worker_turn = state['larva_cycle'] % 3 < 2
        elif workers < 60:
            worker_turn = state['larva_cycle'] % 2 == 0
        else:
            worker_turn = state['larva_cycle'] % 3 == 0
        if worker_due and (worker_turn or typ is None or workers < 10):
            if produce(obs, state, out, 104, False):
                state['larva_cycle'] += 1
                continue
        if typ is not None and produce(obs, state, out, typ, False):
            state['larva_cycle'] += 1
        elif worker_due and floor != 'deficit' and state['ledger']['reservation'] != 'first_six_hydras' and produce(obs, state, out, 104, False):
            state['larva_cycle'] += 1
        elif worker_due and floor == 'deficit' and typ is None and produce(obs, state, out, 104, False):
            state['larva_cycle'] += 1


def next_technology(obs, state):
    workers = effective_workers(obs, state, True)
    roaches = count(obs, state, 110)
    hydras = count(obs, state, 107)
    if not tech(obs, 97) or allin_active(state):
        # C04/A01-response: Lair, Evolution Chamber and further tech wait until the all-in read releases.
        return None
    # C05/ST4: Lair at >= 32 workers (gen3: 24) with 4 ready roaches, Queen coverage and home quiet >= 15 s.
    can_lair =workers >= 32 and len(ready(obs, [110])) >= 4 and count(obs, state, 126) >= base_queen_coverage(obs, state) and (state['usable_bases'] >= 2 or state['capacity'] >= 24)
    if state['air'] and workers >= 18 and roaches >= 6 and count(obs, state, 126) >= base_queen_coverage(obs, state):
        can_lair = True
    if not tech(obs, 100) and count(obs, state, 100) + count(obs, state, 101) == 0 and can_lair and state['home_quiet'] >= 15:
        return {'kind': 'train', 'type': 100, 'cost': production_cost(obs, 100)}
    if tech(obs, 100) and not planned_structure_count(obs, state, 91) and (roaches >= 8 and workers >= 28 or state['air']):
        return {'kind': 'build', 'type': 91, 'cost': production_cost(obs, 91)}
    if tech(obs, 100) and (hydras >= 4 or detection_needed(state)) and count(obs, state, 129) < (2 if combat_supply(ready(obs, MOBILE)) >= 80 or detection_needed(state) and state['pressure'] else 1):
        return {'kind': 'train', 'type': 129, 'cost': production_cost(obs, 129)}
    if state['heavy_air'] and hydras >= 6 and tech(obs, 100) and not planned_structure_count(obs, state, 92):
        return {'kind': 'build', 'type': 92, 'cost': production_cost(obs, 92)}
    if (tech(obs, 100) or pending(obs, state, 100)) and workers >= 24 and roaches >= 4 and hydras >= 6 and not planned_structure_count(obs, state, 90):
        return {'kind': 'build', 'type': 90, 'cost': production_cost(obs, 90)}
    if workers >= 44 and sum(gas_load(obs, state, g) > 0 for g in operating_extractors(obs, state)) >= 4 and combat_supply(ready(obs, MOBILE)) >= 40 and planned_structure_count(obs, state, 90) < 2 and (state['mining_bases'] >= 3 or resource_base_in_flight(obs, state) or obs['minerals'] >= 375):
        return {'kind': 'build', 'type': 90, 'cost': production_cost(obs, 90), 'desired': 2}
    hive_economy = workers >= 60 and state['mining_bases'] >= 3 and combat_supply(ready(obs, MOBILE)) >= 80 and state['home_quiet'] >= 20
    if hive_economy and not tech(obs, 101):
        typ = 94 if not planned_structure_count(obs, state, 94) else 101 if tech(obs, 94) and not count(obs, state, 101) else None
        if typ and obs['minerals'] >= production_cost(obs, typ)[0] + 300 and obs['vespene'] >= production_cost(obs, typ)[1] + 100:
            return {'kind': 'build' if typ == 94 else 'train', 'type': typ, 'cost': production_cost(obs, typ)}
    # C07/B14: Ultralisk Cavern after Hive with four mining bases or a 1000/600 bank, home quiet for 15 s.
    if tech(obs, 101) and not planned_structure_count(obs, state, 93) and state['home_quiet'] >= 15:
        if state['mining_bases'] >= 4 or obs['minerals'] >= 1000 and obs['vespene'] >= 600:
            return {'kind': 'build', 'type': 93, 'cost': production_cost(obs, 93)}
    return None


def research_eligible(obs, state, row):
    upgrade, producer, ability, minerals, gas, prior, prerequisite = row
    if state['now'] < state['research_attempts'].get(str(upgrade), {}).get('retry_at', 0):
        return False
    if upgrade in obs['upgrades'] or prior and prior not in obs['upgrades'] or not tech(obs, prerequisite):
        return False
    if any(has_order(u, ability) for u in obs['own_units']) or any(r.get('upgrade') == upgrade for r in state['requests'].values()):
        return False
    if upgrade in [2, 59] and count(obs, state, 110) < 8:
        return False
    if upgrade in [134, 135] and count(obs, state, 107) < 6:
        return False
    if upgrade in [59, 134, 135, 56, 57, 58, 60, 61] and count(obs, state, 107) < 6:
        return False
    if upgrade == 59 and (2 not in obs['upgrades'] or not tech(obs, 91) or count(obs, state, 107) < 6):
        return False
    if upgrade == 2 and (not tech(obs, 91) or count(obs, state, 107) < (6 if state['air'] else 2)):
        return False
    # C07/T02: missile/armor gates relaxed from 44 workers / 4 gassed extractors to 40 / 3.
    if upgrade in [56, 60, 57, 61, 58] and (not (state['mining_bases'] >= 3 or resource_base_in_flight(obs, state) or obs['minerals'] >= 300 + minerals) or effective_workers(obs, state, True) < 40 or sum(gas_load(obs, state, g) > 0 for g in operating_extractors(obs, state)) < 3 or combat_supply(ready(obs, MOBILE)) < 40):
        return False
    # C05: Overlord speed after Lair with a 200/200 bank.
    if upgrade == 62 and (obs['minerals'] < 200 or obs['vespene'] < 200):
        return False
    # C07: melee only with two Ultralisks, a 400/400 bank and both ranged lines researching or finished.
    if upgrade in MELEE_LINE and (count(obs, state, 109) < 2 or obs['minerals'] < 400 or obs['vespene'] < 400
                                  or not upgrade_line_busy(obs, MISSILE_LINE) or not upgrade_line_busy(obs, ARMOR_LINE)):
        return False
    return bool(research_producers(obs, state, row))


def upgrade_line_busy(obs, line):
    """C07: an Evolution Chamber line is 'busy' when every level is done or one level is being researched."""
    if all(level in obs['upgrades'] for level in line):
        return True
    abilities = [r[2] for r in UPGRADES if r[0] in line]
    return any(has_order(u, ability) for u in ready(obs, [90]) for ability in abilities)


def research_producers(obs, state, row):
    """Idle current producers for one UPGRADES row; producer 86 accepts any idle, non-morphing townhall,
    preferring townhalls without an assigned inject Queen (C05 Overlord speed)."""
    producer = row[1]
    types = TOWNS if producer == 86 else [producer]
    actors = [u for u in ready(obs, types) if not u['orders'] and available_actor(state, u) and not is_morphing(u, state)]
    if producer == 86:
        injected = list(state['queen_roles'].values())
        actors.sort(key=lambda u: (u['tag'] in injected, u['tag']))
    return actors


def tech_and_research(obs, state, out, item):
    if item:
        typ = item['type']
        owns_reservation = state['ledger']['reservation'] == 'tech_' + str(typ)
        if item['kind'] == 'build':
            done = ensure_building(obs, state, out, typ, item.get('desired', 1), owns_reservation)
        else:
            done = produce(obs, state, out, typ, owns_reservation)
        if done and owns_reservation:
            release_reservation(state)
            state.pop('tech_reservation', None)
    if state['pressure'] or state['critical_replacement'] or state['recovery'] or allin_active(state):
        return
    for row in UPGRADES:
        if not research_eligible(obs, state, row):
            continue
        upgrade, producer, ability, minerals, gas, prior, prerequisite = row
        actors = research_producers(obs, state, row)
        owned = state['ledger']['reservation'] == 'upgrade_' + str(upgrade)
        if emit(obs, state, out, actors[0], 'research', {'upgrade_id': upgrade}, [minerals, gas, 0], owned):
            if owned:
                release_reservation(state)
            state['requests'][str(actors[0]['tag'])] = {'upgrade': upgrade, 'source': actors[0]['unit_type'], 'ability': ability, 'until': state['now'] + 5}
        elif not item and state['ledger']['reservation'] is None:
            reserve_item(state, 'upgrade_' + str(upgrade), minerals, gas)
            break


def recovery_actions(obs, state, out):
    if not effective_workers(obs, state, False) and units(obs, 151) and not state['home_force']['air']:
        fund_production(obs, state, out, 104, 'last_worker')
    if not operational_townhalls(obs, state) and units(obs, 104) and not resource_base_in_flight(obs, state):
        state['task_outcomes']['restart'] = manage_expansion(obs, state, out, state['ledger']['reservation'] is None)
    for rec in state['builds'].values():
        if rec.get('stalled') and state['now'] - rec['progress_at'] >= 16:
            worker = own_unit(obs, rec['worker'])
            if worker and has_order(worker, creation(obs, rec['type'])):
                worker_retreat(obs, state, out, worker)
                rec.update(status='absent', outcome='stalled_build_order_recovered', failed_at=state['now'])
    for unit in obs['own_units']:
        if unit['unit_type'] not in BUILDINGS or unit['build_progress'] >= 1 or is_town_morph(obs, state, unit):
            continue
        misplaced = any(r.get('tag') == unit['tag'] and r.get('resource') and not r.get('resource_geometry', True)
                        for r in state['builds'].values())
        larva_needed = not operational_townhalls(obs, state) or sum(r['duration'] for r in state['starved_samples']) >= 20
        if misplaced and unit['build_progress'] < 0.4 and not larva_needed:
            cast_ability(obs, state, out, unit, 314, None, 0, 3, 'cancel_nonmining_' + str(unit['tag']))
            continue
        damage = state.get('structure_damage', {}).get(str(unit['tag']), {})
        declining = state['now'] - damage.get('at', state['now']) >= 2 and unit['health'] < damage.get('health', 0)
        enemies = [e for e in nearby(obs['enemy_units'], unit, 10) if weight(e) > 0]
        defenders = nearby(ready(obs, list(MOBILE) + [126]), unit, 12)
        assessment = assess_force(state, defenders + [unit], enemies)
        if health(unit) < 0.35 and declining and enemies and min(assessment['ground_ratio'], assessment['air_ratio']) < 0.85:
            cast_ability(obs, state, out, unit, 314, None, 0, 3, 'cancel_' + str(unit['tag']))


def is_town_morph(obs, state, unit):
    return unit['unit_type'] in TOWNS and (state['town_memory'].get(str(unit['tag']), {}).get('operational')
        or any(has_order(unit, ability) for ability in [1216, 1218]))


def macro_hatchery_due(obs, state):
    if effective_workers(obs, state, True) < 44 or state['mining_bases'] < 2 or obs['minerals'] < 600 or state['critical_replacement']:
        return False
    if sum(r['duration'] for r in state['starved_samples']) < 20 or state['ledger']['supply'] < 4:
        return False
    bases = operational_townhalls(obs, state)
    if not all(state['inject_locks'].get(str(b['tag']), 0) > state['now'] for b in bases):
        return False
    return not any(r.get('macro') and (r['status'] in ['submitted', 'ordered', 'placeholder_or_pending', 'foundation'] or state['now'] - r.get('completed_at', -999) < 60) for r in state['builds'].values())


def macro_actions(obs, state):
    out = []
    recover_expansion_workers(obs, state, out)
    manage_supply(obs, state, out)
    recovery_actions(obs, state, out)
    state['task_outcomes']['priority_rebuild'] = priority_rebuild(obs, state, out)
    if state['critical_replacement'] and not state['pressure']:
        outcome = manage_expansion(obs, state, out, state['ledger']['reservation'] is None)
        state['task_outcomes']['critical_replacement'] = outcome
        if outcome == 'waiting_resources':
            reserve_item(state, 'critical_minerals', 300, 0)
    emergency_defense(obs, state, out)
    execute_opening(obs, state, out)
    defensive_structures(obs, state, out)
    recovery_static_defense(obs, state, out)
    forward_base_spines(obs, state, out)
    first_hydra_support(obs, state, out)
    expanding = growth_expansion_due(obs, state) or state['replacement'] and state['home_quiet'] >= 15
    if expanding:
        outcome = manage_expansion(obs, state, out, state['ledger']['reservation'] is None)
        state['task_outcomes']['growth_base'] = outcome
        if outcome == 'waiting_resources':
            reserve_item(state, 'resource_expansion', 300, 0)
    if state['usable_bases'] == 2 and resource_bases_in_flight(obs, state) >= 1:
        milestone(state, 'third_base_started', {'workers': effective_workers(obs, state, False), 'allin_released': state['allin'].get('released_at') is not None})
    item = next_technology(obs, state)
    if item and not state['pressure']:
        actionable = bool(construction_workers(obs, state)) if item['kind'] == 'build' else bool(production_actor(obs, state, item['type']))
        if actionable and prerequisites(obs, item['type']):
            reserve_item(state, 'tech_' + str(item['type']), item['cost'][0], item['cost'][1])
        else:
            state['blockers']['tech_' + str(item['type'])] = 'no_current_producer_or_prerequisite'
    tech_and_research(obs, state, out, item if not state['pressure'] else None)
    army_production(obs, state, out)
    if macro_hatchery_due(obs, state):
        bases = operational_townhalls(obs, state)
        if bases:
            loc = home_placement(obs, state, bases[0], 86, 0)
            key = 'macro_hatch_' + str(len(bases))
            if build_structure(obs, state, out, 86, loc, key, 'near', None, False) == 'submitted':
                state['builds'][key]['macro'] = True
    bank_spending(obs, state, out)
    annotate_spend_obligation(obs, state)
    if state['ledger']['reservation'] is None and state.get('obligation'):
        state['obligation_history'].append(dict(state['obligation'], released_at=state['now'], release_reason='no_longer_actionable_or_already_observed'))
        state['obligation'] = None
    return result(state, out)


def add_scout_task(state, purpose, waypoints, priority, family):
    active = [t for t in state['tasks'].values() if t['purpose'] == purpose and t['family'] == family
              and t['status'] in ['requested', 'traveling', 'suspended']]
    if active:
        return active[0]['id']
    previous = [t for t in state['tasks'].values() if t['purpose'] == purpose and t['family'] == family]
    if previous and state['now'] < max(t.get('revisit_at', 0) for t in previous):
        return None
    state['task_serial'] += 1
    identity = 'scout_' + str(state['task_serial'])
    state['tasks'][identity] = {'id': identity, 'purpose': purpose, 'family': family,
        'points': [position(p) for p in waypoints], 'index': 0, 'status': 'requested',
        'priority': priority, 'actor': None, 'at': state['now'], 'progress_at': state['now'],
        'anchor': None, 'stalls': 0, 'backoff_until': 0, 'revisit_at': 0, 'detour': None}
    return identity


def enemy_route(obs, side):
    start = obs['map']['start']
    enemy = obs['map']['enemy_starts'][0] if obs['map']['enemy_starts'] else obs['map']['center']
    return [toward(obs, start, enemy, square_root(distance2(start, enemy)) / 2 - 10, 12 * side),
            toward(obs, enemy, start, 20, 12 * side), toward(obs, enemy, start, 10, 8 * side),
            toward(obs, enemy, start, 5, 0)]


def search_candidates(obs, state):
    candidates = []
    for c in state['clusters']:
        if not cluster_served(state, c):
            candidates.append({'id': c['id'], 'point': position(c), 'origin': 'resource_memory'})
    for index, p in enumerate(obs['map']['enemy_starts']):
        candidates.append({'id': 'public_' + str(index), 'point': position(p), 'origin': 'public'})
        for side in [-1, 1]:
            candidates.append({'id': 'perimeter_' + str(index) + '_' + str(side),
                'point': toward(obs, p, obs['map']['start'], 20, side * 20), 'origin': 'public_perimeter'})
    for column in range(3):
        for row in range(3):
            x = int((column + 0.5) * obs['map']['width'] / 3)
            y = int((row + 0.5) * obs['map']['height'] / 3)
            candidates.append({'id': 'grid_' + str(x) + '_' + str(y), 'point': point(obs, x, y), 'origin': 'public_grid'})
    enemy = obs['map']['enemy_starts'][0] if obs['map']['enemy_starts'] else obs['map']['center']
    candidates.sort(key=lambda c: (state['searched'].get(c['id'], {}).get('at', -999),
                                   c['origin'] == 'public_grid', distance2(c['point'], enemy), c['id']))
    return candidates


def scout_schedule(obs, state):
    start = obs['map']['start']
    middle = obs['map']['center']
    schedule_resource_discovery(obs, state)
    if not state['scout_done'].get('local_discovery') and not any(t['purpose'] == 'local_discovery' for t in state['tasks'].values()):
        points = [toward(obs, start, middle, 18, 0), toward(obs, start, middle, 18, 14),
                  toward(obs, start, middle, 18, -14), toward(obs, start, middle, 30, 14), toward(obs, start, middle, 30, -14)]
        add_scout_task(state, 'local_discovery', points, 3, 'flying')
    request = state['route_request']
    if request:
        purpose = request['purpose'] + '_' + str(round(request['point']['x'], 1)) + '_' + str(round(request['point']['y'], 1))
        # C05/S02: a route request on the enemy side is a ground (Zergling) task once Overlords are confined.
        family = 'ground' if request['purpose'] == 'independent_ground_route' or not overlord_point_allowed(obs, state, request['point']) else 'either'
        add_scout_task(state, purpose, [request['point']], 1, family)
    discovered = any(len(c['patches']) >= 5 and not cluster_served(state, c) and state['now'] - c['visited'] <= 30 for c in state['clusters'])
    local_done = state['scout_done'].get('local_discovery') or any(t['purpose'] == 'local_discovery' and t['status'] == 'reached' for t in state['tasks'].values())
    if local_done or discovered or state['now'] >= 180:
        side = -1 if len(state['scout_failures']) % 2 else 1
        # C05: enemy-side scouting uses the ground family only; S01 replaces the parent's flying tech route.
        add_scout_task(state, 'enemy_ground', enemy_route(obs, 0), 4, 'ground')
        add_scout_task(state, 'enemy_ground_lateral', enemy_route(obs, -side), 4, 'ground')
    schedule_ling_scouting(obs, state)
    if state['home_quiet'] >= 15:
        candidates = search_candidates(obs, state)
        if candidates:
            candidate = candidates[0]
            add_scout_task(state, 'resource_search_' + candidate['id'], [candidate['point']], 5, 'ground')
    if len(ready(obs, [106])) >= 2:
        latest = state['bases'][-1] if state['bases'] else start
        watch = toward(obs, latest, middle, 18, 0)
        if not overlord_point_allowed(obs, state, watch):
            watch = lane_point(obs, 0.4, 0)
        add_scout_task(state, 'approach_watch', [watch], 6, 'flying')
    if state['home_damage']:
        add_scout_task(state, 'home_damage_inspection', state['home_damage'], 0, 'either')
    for task in state['tasks'].values():
        actor = own_unit(obs, task.get('actor'))
        if task['status'] == 'suspended' and actor is None:
            task.update(status='requested', actor=None)
    used = []
    active = sorted([t for t in state['tasks'].values() if t['status'] in ['requested', 'traveling', 'suspended']
                     and state['now'] >= t['backoff_until']], key=lambda t: (t['priority'], t['at'], t['id']))
    s01 = state['s01'].get('tag') if state['s01'].get('stage') not in [None, 'done'] else None
    available = [u for u in ready(obs, [106, 105]) if not is_morphing(u, state) and u['tag'] != s01]
    ground = sorted([u for u in available if u['unit_type'] == 105], key=lambda u: (state['roles'].get(str(u['tag'])) != 'scout', u['tag']))
    ground = ground[:2] if len(ready(obs, [105])) >= 6 or count(obs, state, 110) >= 4 else []
    if state['home_quiet'] < 15:
        ground = [u for u in ground if state['roles'].get(str(u['tag'])) == 'scout' and not nearby(state['bases'], u, 25)]
    if allin_active(state):
        # C04/A01-response: scouting Zerglings come home while the all-in read is latched.
        ground = []
    available = [u for u in available if u['unit_type'] == 106] + ground
    for task in active:
        existing = own_unit(obs, task.get('actor'))
        overlord_ok = all(overlord_point_allowed(obs, state, p) for p in task['points'][task['index']:])
        choices = [u for u in available if u['tag'] not in used and (task['family'] == 'either'
                   or task['family'] == 'flying' and u['is_flying'] or task['family'] == 'ground' and not u['is_flying'])
                   and (overlord_ok or not u['is_flying'])]
        if existing and existing in choices:
            actor = existing
        else:
            if task.get('local_resource'):
                first_enemy = [t for t in state['tasks'].values() if t['purpose'] in ['enemy_tech','enemy_ground','enemy_ground_lateral'] and t['status'] == 'traveling' and t.get('actor')]
                first_done = any(t['purpose'] in ['enemy_tech','enemy_ground','enemy_ground_lateral'] and t['status'] == 'reached' for t in state['tasks'].values())
                if len(first_enemy) == 1 and not first_done:
                    choices = [u for u in choices if u['tag'] != first_enemy[0]['actor']]
                flights = [u for u in choices if u['is_flying']]
                choices = flights or choices
            actor = nearest(choices, task['points'][task['index']])
        if actor:
            if task['status'] == 'suspended':
                task.update(progress_at=state['now'], anchor=position(actor))
            task.update(actor=actor['tag'], status='traveling')
            if task['anchor'] is None:
                task.update(anchor=position(actor), progress_at=state['now'])
            used.append(actor['tag'])
            state['roles'][str(actor['tag'])] = 'scout'
        elif task.get('actor'):
            task.update(status='suspended', actor=None, blocked_reason='higher_priority_task_owns_actor')
        else:
            task['blocked_reason'] = 'no_available_current_scout'
        if task.get('local_resource') and task.get('actor'):
            task['blocked_reason'] = None


def reconcile_scout_tasks(obs, state):
    now = state['now']
    for task in state['tasks'].values():
        if task['status'] not in ['traveling', 'suspended']:
            if task['status'] in ['blocked', 'lost'] and now >= task['backoff_until']:
                task.update(status='requested', actor=None, anchor=None, progress_at=now)
            continue
        actor = own_unit(obs, task.get('actor'))
        if actor is None:
            task.update(status='lost', actor=None, backoff_until=now + 10, revisit_at=now + 45)
            state['scout_losses'].append(now)
            state['scout_failures'].append({'at': now, 'task': task['id'], 'reason': 'disappeared_unknown_cause'})
            continue
        if task['status'] == 'suspended':
            continue
        destination = task['detour'] or task['points'][task['index']]
        arrival = 5
        if distance2(actor, destination) <= arrival * arrival:
            record_breadcrumb(state, actor, 'flying' if actor['is_flying'] else 'ground')
            task.update(arrival_at=now, anchor=position(actor))
            if task['detour']:
                task['detour'] = None
            elif task['index'] + 1 < len(task['points']):
                task.update(progress_at=now, stalls=0)
                task['index'] += 1
            else:
                task.update(progress_at=now, stalls=0)
                task.update(status='reached', revisit_at=now + (75 if task['purpose'] == 'enemy_tech' else 60 if task['purpose'].startswith('resource') or task['purpose'] == 'ling_natural' else 45))
                if task['purpose'] in ['enemy_tech', 'enemy_ground'] and not state['tech_seen']:
                    state['scout_failures'].append({'at': now, 'task': task['id'], 'reason': 'route_completed_no_tech_seen'})
        else:
            fixed_goal = task['points'][task['index']]
            distance = square_root(distance2(actor, fixed_goal))
            if task.get('progress_goal') != objective_key(fixed_goal):
                task.update(progress_goal=objective_key(fixed_goal), best_distance=distance, progress_at=now)
            elif distance <= task.get('best_distance', distance) - 2:
                task.update(anchor=position(actor), progress_at=now, best_distance=distance)
    state['scout_losses'] = [t for t in state['scout_losses'] if now - t <= 60]


def scout_actions(obs, state):
    out = []
    overlord_natural_scout(obs, state, out)
    for task in sorted(state['tasks'].values(), key=lambda t: (t['priority'], t['id'])):
        if task['status'] != 'traveling':
            continue
        actor = own_unit(obs, task['actor'])
        if not actor or not available_actor(state, actor):
            continue
        enemies = [e for e in nearby(obs['enemy_units'], actor, 12 if actor['is_flying'] else 10) if can_hit(e, actor)]
        if actor['unit_type'] == 105:
            # C05/S03: a Zergling scout hides only from >= 4 enemy army supply within 8 (or low HP).
            army = [e for e in nearby(obs['enemy_units'], actor, 8) if not e['is_structure'] and weight(e) > 0]
            enemies = army if enemy_army_supply(army) >= 4 else []
        elif actor['is_flying']:
            enemies = enemies + [e for e in nearby(obs['enemy_units'], actor, 11) if e['unit_type'] in ANTI_AIR and e not in enemies]
        if enemies or health(actor) < 0.6:
            danger = nearest(enemies, actor)
            destination = toward(obs, actor, danger, -8, 0) if danger else safe_home_point(obs, state, actor)
            command(obs, state, out, actor, 'move', destination, True)
            task.update(status='blocked', backoff_until=state['now'] + 30, revisit_at=state['now'] + 45)
            state['scout_failures'].append({'at': state['now'], 'task': task['id'], 'reason': 'visible_danger_or_low_hp'})
            # The blocked task retains its own route/index. An alternate edge
            # is a new task, never a reinterpretation of that saved index.
            if task.get('local_resource'):
                state['resource_inspections'][task['resource_cluster']].update(status='unsafe_approach', reinspect_at=state['now'] + 45)
            elif not actor['is_flying'] and not task['purpose'].endswith('_alternate'):
                # C05: no flying alternates into the enemy half; one ground alternate per blocked purpose.
                add_scout_task(state, task['purpose'] + '_alternate', enemy_route(obs, -1 if actor['tag'] % 2 else 1), task['priority'] + 1, 'ground')
            continue
        destination = task['detour'] or task['points'][task['index']]
        if state['now'] - task['progress_at'] >= 12 and distance2(actor, destination) > 36:
            task['stalls'] += 1
            if task['stalls'] > 1:
                task.update(status='blocked', backoff_until=state['now'] + 45, revisit_at=state['now'] + 45)
                state['scout_failures'].append({'at': state['now'], 'task': task['id'], 'reason': 'no_position_progress'})
                continue
            task.update(detour=toward(obs, actor, destination, 0, 8 if task['stalls'] == 1 else -8), progress_at=state['now'])
            destination = task['detour']
        command(obs, state, out, actor, 'move', destination, False)
    overlord_post_actions(obs, state, out)
    return result(state, out)


def reconcile_abilities(obs, state):
    now = state['now']
    for key, rec in list(state['casts'].items()):
        if rec['status'] == 'corroborated' and rec['ability'] == 251 and now - rec['at'] >= 20 and len(units(obs, 151)) > rec.get('larva_before', 0):
            rec['later_larva_increase'] = now
        if rec['status'] == 'corroborated' and rec['ability'] == 1694:
            rec['effect_seen'] = any(distance2(u, rec['point']) <= 9 and u['tag'] not in rec['existing'] for u in ready(obs, [87, 138, 137]))
            if rec['effect_seen']:
                state['creep_connections'][rec['purpose']] = 'observed_tumor'
        if rec['status'] not in ['proposed', 'ordered']:
            continue
        caster = own_unit(obs, rec['caster'])
        target_unit = own_unit(obs, rec.get('target_tag'))
        order = bool(caster and any(o['ability_id'] == rec['ability'] and (rec['target_tag'] is None or o.get('target') == {'kind': 'unit', 'tag': rec['target_tag']}) for o in caster['orders']))
        energy = bool(caster and rec['energy'] - caster['energy'] >= rec['energy_cost'] - 1 and rec['energy_cost'] > 0
                      and not rec.get('energy_ambiguous') and now - rec['at'] <= 2)
        rec['order_seen'] = rec.get('order_seen', False) or order
        rec['energy_spent'] = rec.get('energy_spent', False) or energy
        if target_unit:
            rec['buff_changed'] = target_unit['buff_ids'] != rec['target_buffs']
            rec['health_increase'] = max(0, target_unit['health'] - rec['target_health'])
        if rec['ability'] == 1694:
            rec['effect_seen'] = any(distance2(u, rec['point']) <= 9 and u['tag'] not in rec['existing']
                                     for u in ready(obs, [87, 138, 137]))
        elif rec['ability'] == 314:
            rec['effect_seen'] = caster is None
        elif rec['ability'] == 1664:
            rec['effect_seen'] = rec.get('health_increase', 0) >= 25
        else:
            rec['effect_seen'] = rec.get('buff_changed', False)
        if order or energy or rec['effect_seen']:
            rec['status'] = 'corroborated'
            if rec['ability'] == 251:
                state['inject_locks'][str(rec['target_tag'])] = now + 32
                milestone(state, 'first_inject_corroboration', {'caster': rec['caster'], 'order': order, 'energy': energy, 'buff': rec['effect_seen']})
            if rec['ability'] == 1694 and rec['effect_seen']:
                state['creep_connections'][rec['purpose']] = 'observed_tumor'
            rec['larva_before'] = len(units(obs, 151))
        elif now - rec['at'] >= 2:
            rec['status'] = 'unconfirmed'
            failures = state['cast_backoff'].get(key, {}).get('failures', 0) + 1
            delay = 10 if failures >= (2 if rec['ability'] == 1664 else 3) else 5
            if rec['ability'] == 2338:
                delay = 2 if failures == 1 else 8
            if rec['ability'] == 1694:
                delay = 30 if failures >= 2 else 10
            if rec['ability'] == 314:
                delay = 3
            state['cast_backoff'][key] = {'until': now + delay, 'failures': failures}
        if rec['ability'] == 251 and rec['status'] == 'corroborated' and len(units(obs, 151)) > rec.get('larva_before', 0):
            rec['later_larva_increase'] = now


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
    # Explicit attribution: any competing paid cast invalidates the older
    # pending energy inference; 50 spent healing cannot confirm failed inject.
    if energy_cost:
        for other in state['casts'].values():
            if other['caster'] == actor['tag'] and other['status'] in ['proposed', 'ordered']:
                other['energy_ambiguous'] = True
    target_unit = own_unit(obs, loc['tag']) if loc and loc['kind'] == 'unit' else None
    state['casts'][key] = {'caster': actor['tag'], 'ability': ability, 'target_tag': target_unit['tag'] if target_unit else None,
        'point': loc if loc and loc['kind'] == 'point' else position(target_unit or actor),
        'at': state['now'], 'status': 'proposed', 'energy': actor['energy'], 'energy_cost': energy_cost,
        'target_health': target_unit['health'] if target_unit else 0,
        'target_buffs': list(target_unit['buff_ids']) if target_unit else [], 'energy_ambiguous': False,
        'existing': [u['tag'] for u in ready(obs, [87, 138, 137])], 'purpose': purpose}
    state['cast_backoff'][key] = {'until': state['now'] + delay, 'failures': state['cast_backoff'].get(key, {}).get('failures', 0)}
    return True


def queen_heal_target(obs, state, queen):
    bases = ready(obs, TOWNS)
    # AB02: transfuse range 7; any own unit or structure in the home area (25 of a townhall).
    eligible = [u for u in nearby(obs['own_units'], queen, 7) if u['tag'] != queen['tag'] and not u['is_flying']
                and u['build_progress'] >= 1 and health(u) < 0.5 and u['health_max'] - u['health'] >= 75
                and any(distance2(u, b) <= 625 for b in bases)
                and state['heal_locks'].get(str(u['tag']), 0) <= state['now']]
    eligible.sort(key=lambda u: (u['unit_type'] != 126, u['unit_type'] not in [110, 107], health(u), u['tag']))
    return eligible[0] if eligible else None


def queen_actions(obs, state):
    out = []
    now = state['now']
    packets = {}
    for queen in ready(obs, [126]):
        if not available_actor(state, queen):
            continue
        threats = [e for e in nearby(obs['enemy_units'], queen, 10) if can_hit(e, queen)]
        if health(queen) < 0.25 and threats:
            command(obs, state, out, queen, 'move', toward(obs, queen, nearest(threats, queen), -6, 0), True)
            continue
        heal = queen_heal_target(obs, state, queen) if queen['energy'] >= 50 else None
        if heal and cast_ability(obs, state, out, queen, 1664, target(heal), 50, 5, 'heal_' + str(heal['tag'])):
            state['heal_locks'][str(heal['tag'])] = now + 2
            continue
        if defend_queen_control(obs, state, out, queen, packets):
            continue
        base = own_unit(obs, state['queen_roles'].get(str(queen['tag'])))
        due = base and base['build_progress'] >= 1 and state['inject_locks'].get(str(base['tag']), 0) <= now
        inject_owner = any(c['ability'] == 251 and c['target_tag'] == (base['tag'] if base else None) and c['status'] in ['proposed', 'ordered'] for c in state['casts'].values())
        if due and queen['energy'] >= 25 and not inject_owner:
            if distance2(queen, base) > 36:
                command(obs, state, out, queen, 'move', toward(obs, base, queen, 3, 0), False)
                continue
            if cast_ability(obs, state, out, queen, 251, target(base), 25, 5, 'inject_' + str(base['tag'])):
                continue
            inject_key = str(queen['tag']) + '_251_inject_' + str(base['tag'])
            if state['cast_backoff'].get(inject_key, {}).get('failures', 0) >= 3 and not threats:
                command(obs, state, out, queen, 'move', toward(obs, base, queen, 2, 0), False)
                continue
        enemies = [e for e in nearby(obs['enemy_units'], queen, 10) if can_hit(queen, e) and (weight(e) > 0 or e['unit_type'] in WORKERS)]
        if enemies:
            # C02/M01-M02: shoot an in-range target, else attack-move toward the nearest enemy.
            victim = choose_weapon_target(obs, state, queen, enemies, packets)
            if victim:
                command(obs, state, out, queen, 'attack', target(victim), False)
            else:
                attack_move(obs, state, out, queen, position(nearest(enemies, queen)))
            continue
        if base:
            if distance2(queen, base) > 36:
                command(obs, state, out, queen, 'move', toward(obs, base, obs['map']['center'], 3, 0), False)
            continue
        bases = [b for b in ready(obs, TOWNS) if safe(state, b, 20)]
        mining_tags = [b['tag'] for b in state['bases'] if b['capacity'] > 0]
        bases = [b for b in bases if b['tag'] in mining_tags] or bases
        missed = any(state['inject_locks'].get(str(b['tag']), 0) <= now for b in bases)
        if bases and queen['energy'] >= 50 and not missed and safe(state, queen, 20):
            home = nearest(bases, queen)
            key = 'connection_' + str(home['tag'])
            if state['creep_connections'].get(key) != 'observed_tumor':
                destination = state['expansion_trip']['destination'] if state['expansion_trip'] else obs['map']['center']
                loc = toward(obs, home, destination, 4, 0)
                failed = sum(c['ability'] == 1694 and c['purpose'] == key and c['status'] == 'unconfirmed' for c in state['casts'].values())
                if failed:
                    loc = toward(obs, home, destination, 3, 3)
                if distance2(queen, loc) <= 64 and not any(u['is_structure'] and distance2(u, loc) < 9 for u in obs['own_units']):
                    if cast_ability(obs, state, out, queen, 1694, loc, 25, 10, key):
                        continue
        home = nearest(bases, queen)
        if home and distance2(queen, home) > 64:
            command(obs, state, out, queen, 'move', toward(obs, home, obs['map']['center'], 4, 0), False)
    return result(state, out)


def allin_main_injector(obs, state):
    """C04/M09: the one Queen that keeps injecting the main during a latched fight: the Queen assigned to the
    townhall nearest our start (else the ready Queen nearest the start)."""
    towns = operational_townhalls(obs, state)
    main = nearest(towns, obs['map']['start']) if towns else None
    queens = ready(obs, [126])
    if main:
        owners = [q for q in queens if state['queen_roles'].get(str(q['tag'])) == main['tag']]
        if owners:
            return owners[0]['tag']
    chosen = nearest(queens, obs['map']['start'])
    return chosen['tag'] if chosen else None


def allin_queen_control(obs, state, out, queen, packets):
    """C04/M09 under the all-in latch without a defend target (gen5 C03 moved fights to defend_queen_control):
    a Queen with no inject base holds the hold point instead of idling in the main. Returns True when it
    issued/kept control."""
    if not allin_active(state) or queen['tag'] == allin_main_injector(obs, state):
        return False
    hold = allin_hold_point(obs, state)
    if state['queen_roles'].get(str(queen['tag'])) is None and not nearby(obs['enemy_units'], queen, 10):
        if distance2(queen, hold) > 16:
            attack_move(obs, state, out, queen, hold)
        return True
    return False


def objective_key(loc):
    return 'point_' + str(round(loc['x'], 1)) + '_' + str(round(loc['y'], 1))


def select_objective(obs, state, rotate):
    current = state['objective']
    now = state['now']
    if current:
        seen_buildings = [e for e in obs['enemy_units'] if e['is_structure'] and distance2(e, current['point']) <= 100]
        visitors = nearby([u for u in obs['own_units'] if not u['is_flying']], current['point'], 6)
        if visitors and not seen_buildings:
            current.setdefault('absence_since', now)
            if now - current['absence_since'] >= 2:
                state['searched'][current['id']] = {'at': now, 'reason': 'visited_repeated_absence_not_global_elimination',
                    'enemy_resource_objective': any('building_' + str(e['tag']) == current['id'] and e['unit_type'] in TOWNS for e in state['enemy_buildings'].values())}
                rotate = True
        else:
            current.pop('absence_since', None)
        if not rotate:
            return
        if state['searched'].get(current['id'], {}).get('reason') != 'visited_repeated_absence_not_global_elimination':
            state['searched'][current['id']] = {'at': now, 'reason': 'rotate' if seen_buildings else 'searched'}
    memories = [e for e in state['enemy_buildings'].values() if state['objective_backoff'].get('building_' + str(e['tag']), 0) <= now and now - state['searched'].get('building_' + str(e['tag']), {}).get('at', -999) >= 60
                and (state['searched'].get('building_' + str(e['tag']), {}).get('reason') not in ['searched', 'visited_repeated_absence_not_global_elimination'] or e['seen'] > state['searched']['building_' + str(e['tag'])]['at'])]
    if memories:
        # C08/M10: remembered townhalls first, ordered by distance from our forward base; objectives with >= 4
        # remembered spines within 10 are avoided unless our army has >= 150 supply.
        forward = forward_base_point(obs, state)
        strong = combat_supply(ready(obs, MOBILE)) >= 150
        spines = [d for d in state['enemy_buildings'].values() if d['unit_type'] == 98]
        candidates = sorted(memories, key=lambda e: (e['unit_type'] not in TOWNS,
            not strong and len([s for s in spines if distance2(s, e) <= 100]) >= 4,
            distance2(e, forward), e['tag']))
        e = candidates[0]
        origin = 'visible' if any(u['tag'] == e['tag'] for u in obs['enemy_units']) else 'memory'
        state['objective'] = {'id': 'building_' + str(e['tag']), 'point': position(e), 'origin': origin, 'selected_at': now}
    else:
        public = [{'id': 'public_' + str(i), 'point': position(p), 'origin': 'public'} for i, p in enumerate(obs['map']['enemy_starts'])
                  if state['objective_backoff'].get('public_' + str(i), 0) <= now and now - state['searched'].get('public_' + str(i), {}).get('at', -999) >= 60]
        candidates = public or [c for c in search_candidates(obs, state) if state['objective_backoff'].get(c['id'], 0) <= now]
        if candidates:
            chosen = candidates[0]
            state['objective'] = {'id': chosen['id'], 'point': chosen['point'], 'origin': chosen['origin'], 'selected_at': now}
        else:
            state['objective'] = {'id': 'public_center', 'point': position(obs['map']['center']), 'origin': 'public', 'selected_at': now}
    state['waypoint'] = None
    state['objective_staged'] = False
    state['waypoint_reached_at'] = None
    state['hold_since'] = None
    state['march_progress'] = None
    state['cohesion_episode'] = None


def rally_clear(obs, loc, base):
    resources = [r for r in obs['neutral_units'] if r['mineral_contents'] > 0 or r['vespene_contents'] > 0]
    if any(distance2(loc, r) < 25 for r in resources):
        return False
    if any(distance2(loc, b) < (49 if b['unit_type'] in TOWNS else 16) for b in obs['own_units'] if b['is_structure']):
        return False
    return corridor_clear(loc, base, nearby(resources, base, 12))


def choose_rally(obs, state, alternate):
    bases = [b for b in state['bases'] if b['safe'] and b['resource_capable']]
    if not bases:
        bases = [b for b in state['bases'] if b['safe']]
    objective = state['objective']['point'] if state['objective'] else obs['map']['center']
    choices = []
    for b in reversed(bases):
        for radius in [12, 15, 18]:
            for direction in DIRECTIONS:
                loc = point(obs, b['x'] + direction[0] * radius, b['y'] + direction[1] * radius)
                if rally_clear(obs, loc, b) and safe(state, loc, 15):
                    choices.append(loc)
    if alternate and state['rally']:
        choices = [p for p in choices if distance2(p, state['rally']) >= 36]
    if choices:
        return min(choices, key=lambda p: (distance2(p, objective), p['x'], p['y']))
    army = [u for u in ready(obs, MOBILE) if safe(state, u, 15)]
    return center(army, obs['map']['start'])


def main_eligible(obs, state):
    recovering = recovering_wave_tags(state)
    return [u for u in ready(obs, MOBILE) if state['roles'].get(str(u['tag'])) in ['main', 'reinforcement']
            and u['tag'] not in recovering and str(u['tag']) not in state['injured']
            and not is_morphing(u, state) and health(u) >= 0.7]


def dense_core(obs, state):
    eligible = main_eligible(obs, state)
    prior = [u for u in eligible if u['tag'] in state['core']]
    if prior and combat_supply(prior) >= 24 and combat_supply(nearby(prior, center(prior, obs['map']['start']), 12)) >= 0.7 * combat_supply(prior):
        if state['mode'] not in ['assemble', 'regroup']:
            return prior
        # A stationary launch cohort must include eligible reinforcements that
        # have actually assembled. Otherwise a missing counter-unit type can
        # block the offensive mode that normally admits reinforcements.
        # Keep the old center as the preferred anchor, exclude distant units,
        # and leave a moving cohort to reinforcement_actions on arrival.
        assembled = nearby(eligible, center(prior, obs['map']['start']), 12)
        if combat_supply(assembled) >= 24:
            return assembled
    objective = state['objective']['point'] if state['objective'] else obs['map']['center']
    anchors = sorted(eligible, key=lambda u: (-combat_supply(nearby(eligible, u, 12)), distance2(u, objective), u['tag']))
    return nearby(eligible, anchors[0], 12) if anchors else []


def manage_rally(obs, state):
    if state['rally'] is None:
        state['rally'] = choose_rally(obs, state, False)
        state['assembly_at'] = state['now']
    if state['mode'] not in ['assemble', 'regroup']:
        return
    army = main_eligible(obs, state)
    current = center(army, state['rally'])
    cohesion = combat_supply(nearby(army, state['rally'], 12)) / max(1, combat_supply(army))
    anchor = state['assembly_anchor']
    if anchor is None or distance2(current, anchor) >= 1 or cohesion > state.get('assembly_cohesion', 0) + 0.03:
        state.update(assembly_anchor=position(current), assembly_at=state['now'], assembly_cohesion=cohesion)
    if army and state['now'] - state['assembly_at'] >= 12 and cohesion < 0.8:
        state['rally_stalls'] += 1
        if state['rally_stalls'] >= 2:
            core = dense_core(obs, state)
            if combat_supply(core) >= 24:
                state['rally'] = center(core, current)
        else:
            state['rally'] = choose_rally(obs, state, True)
        state['rally_version'] += 1
        state.update(assembly_at=state['now'], assembly_anchor=position(current))


def home_cover(obs, state):
    bases = state['bases']
    local_queens = [u for u in ready(obs, [126]) if any(distance2(u, b) <= 225 for b in bases)]
    home = [u for u in ready(obs, MOBILE) if state['roles'].get(str(u['tag'])) == 'home']
    ground_cover = (sum(u['unit_type'] == 105 for u in home) >= 4 and sum(u['unit_type'] == 110 for u in home) >= 2) or sum(u['unit_type'] == 110 for u in home) >= 4
    anti_air = bool(local_queens) and (not state['air'] or len(ready(obs, [99])) >= max(1, state['usable_bases']) or sum(u['unit_type'] == 107 for u in home) >= 2)
    return bool(local_queens) and ground_cover and anti_air


def launch_readiness(obs, state, core):
    """C02/M02 (a)/(b). gen3's 24-supply 'recon' and 44-supply 'assault' probes are removed. A pre-max launch
    needs mean HP >= 0.8, cohesion >= 0.75 of the main-eligible army within 16 of the core anchor, home quiet
    >= 15 s, a favorable rally encounter and either (a) army >= 60 supply with V_own >= 1.35 x E_est and home
    cover, or (b) army >= 120 supply with V_own >= 1.1 x E_est. Returns {kind, reason, core} or None."""
    estimate=state.get('army_estimate') or update_army_estimate(obs,state)
    army=main_eligible(obs,state)
    supply=combat_supply(army)
    v_own=army_value(army)
    e_est=estimate['e_est']
    roaches=sum(u['unit_type']==110 for u in army)
    hydras=sum(u['unit_type']==107 for u in army)
    mean_hp=sum(health(u)*SUPPLY.get(str(u['unit_type']),0) for u in army)/max(1,supply)
    anchor=occupied_anchor([u for u in core if not u['is_flying']] or core,state['rally'])
    group=nearby(army,anchor,16)
    cohesion=combat_supply(group)/max(1,supply)
    cover=home_cover(obs,state)
    assessment=encounter_geometry(obs,state,core) if core else {'favorable':False}
    state['encounter']=assessment
    common=bool(core) and mean_hp>=0.8 and state['home_quiet']>=15 and cohesion>=0.75 and assessment['favorable']
    advantage=common and supply>=60 and v_own>=1.35*e_est and cover
    big_army=common and supply>=120 and v_own>=1.1*e_est
    state['launch_metrics']={'supply':supply,'roaches':roaches,'hydras':hydras,'health':mean_hp,'cohesion':cohesion,
        'home_cover':cover,'anchor':anchor,'v_own':v_own,'e_mem':estimate['e_mem'],'e_floor':estimate['e_floor'],
        'e_est':e_est,'margin':v_own/max(1,e_est),'rule_a':advantage,'rule_b':big_army}
    if common and state['ready_since'] is None:
        state['ready_since']=state['now']
    elif not common:
        state['ready_since']=None
    if advantage:
        return {'kind':'assault','reason':'advantage_1_35_over_estimate','core':group}
    if big_army:
        return {'kind':'assault','reason':'big_army_1_1_over_estimate','core':group}
    return None


def encounter_enemies(obs, state, loc):
    visible = nearby(obs['enemy_units'], loc, 14)
    tags = [e['tag'] for e in visible]
    recent = [e for e in list(state['enemy_mobile'].values()) + list(state['enemy_buildings'].values())
              if state['now'] - e['seen'] <= 10 and e['tag'] not in tags and distance2(e, loc) <= 196]
    return visible + recent


def enter_mode(state, mode, reason):
    if mode in ['retreat', 'regroup', 'assemble', 'defend']:
        suspend_detection_contact(state, reason)
    if state['mode'] != mode:
        state.update(mode=mode, mode_at=state['now'])
    state['reason'] = reason


def begin_retreat(obs, state, reason, air):
    core_rows = [u for u in ready(obs, MOBILE) if u['tag'] in state['core'] and not u['is_flying']]
    anchor = occupied_anchor(core_rows, state['rally'])
    if any(distance2(anchor, b) <= 900 for b in operational_townhalls(obs, state)):
        # C03/M04: within 30 of our townhalls the army never retreats; it defends at the enemy's position.
        enemies = [e for e in nearby(obs['enemy_units'], anchor, 20) if weight(e) > 0]
        if enemies:
            state['home_point'] = center(enemies, anchor)
            state['defend_point'] = state['home_point']
        enter_mode(state, 'defend', 'no_retreat_near_home_' + reason)
        return
    state['last_retreat_at'] = state['now']
    reset_engagement_record(state)
    finish_engagement(obs, state, reason)
    suspend_detection_contact(state, reason)
    if state['mode'] not in ['retreat', 'regroup']:
        state['failures'].append(state['now'])
        state['failures'] = [t for t in state['failures'] if state['now'] - t <= 90]
        if air:
            state['air_retreats'].append(state['now'])
        if len(state['failures']) >= 2:
            state['rebuild_until'] = state['now'] + 45
            select_objective(obs, state, True)
    core = [u for u in ready(obs, MOBILE) if u['tag'] in state['core']]
    loc = center(core, state['rally'])
    points = [p for p in state['safe_army_points'] if distance2(p, loc) >= 64 and distance2(p, loc) <= 225 and safe(state, p, 14)]
    state['retreat_point'] = position(nearest(points, obs['map']['start'])) if points else safe_home_point(obs, state, loc)
    state['cohesion_episode'] = None
    state['air_rendezvous'] = None
    state['retreat_quiet_at'] = state['now']
    state['contact_rendezvous'] = None
    if state['offense_cycles']:
        state['offense_cycles'][-1].update(retreat_at=state['now'], retreat_reason=reason, retreat_point=state['retreat_point'])
    enter_mode(state, 'retreat', reason)


def record_offensive_progress(obs, state, core):
    if not core:
        return
    loc = occupied_anchor([u for u in core if not u['is_flying']], obs['map']['start'])
    start = obs['map']['start']
    destination = obs['map']['enemy_starts'][0] if obs['map']['enemy_starts'] else obs['map']['center']
    dx = destination['x'] - start['x']
    dy = destination['y'] - start['y']
    length = max(1, square_root(dx * dx + dy * dy))
    forward = ((loc['x'] - start['x']) * dx + (loc['y'] - start['y']) * dy) / length
    state['offense']['max_forward_distance'] = max(state['offense']['max_forward_distance'], forward)
    bases = operational_townhalls(obs, state)
    departed = [u for u in core if all(distance2(u, b) > 625 for b in bases)]
    if combat_supply(departed) >= 24:
        state['offense']['departed'] = True
        milestone(state, 'actual_departure', {'supply_outside_all_bases': combat_supply(departed), 'center': loc})
    if forward >= length / 2:
        state['offense']['enemy_half'] = True
        milestone(state, 'actual_enemy_half', {'forward_projection': forward})
    if any(weight(e) > 0 for e in nearby(obs['enemy_units'], loc, 14)):
        state['offense']['contact_at'] = state['now']
    if state['offense']['departed'] and nearby(obs['enemy_units'], loc, 14):
        milestone(state, 'forward_enemy_vision', {'visible_tags': [e['tag'] for e in nearby(obs['enemy_units'], loc, 14)]})
    if state['offense_cycles']:
        cycle = state['offense_cycles'][-1]
        if combat_supply(departed) >= 24:
            cycle.setdefault('departure_at', state['now'])
        if forward >= length/2:
            cycle.setdefault('enemy_half_at', state['now'])
        if any(weight(e)>0 for e in nearby(obs['enemy_units'],loc,14)):
            cycle.setdefault('contact_at', state['now'])
        cycle['observed_building_hp_loss_total'] = state['offense']['building_hp_loss']
    if safe(state, loc, 14):
        if not state['safe_army_points'] or distance2(loc, state['safe_army_points'][-1]) >= 36:
            state['safe_army_points'].append({'x': loc['x'], 'y': loc['y'], 'at': state['now']})


def select_army_mode(obs, state):
    now=state['now']
    core=[u for u in main_eligible(obs,state) if u['tag'] in state['core']]
    loc=occupied_anchor(core,state['rally'])
    update_defend_episode(obs, state)
    if state['home_recall'] and state.get('full_home_recall',True):
        finish_engagement(obs, state, 'home_defense_reassignment')
        reset_engagement_record(state)
        state['defend_point']=state['home_point']
        enter_mode(state,'defend','home_relevant_defense_shortfall')
        return
    if state['mode']=='defend':
        # C03/M05: stay in defend while home pressure, a recent home army (5 s) or an army-local threat persists.
        threat=army_self_defense_threat(obs,state)
        if state['pressure'] or now-state['home_army_seen_at']<5 or threat:
            if threat:
                state['defend_point']=threat
            state['home_point']=state.get('defend_point') or state['home_point']
            return
        state['defend_point']=None
        enter_mode(state,'regroup','home_quiet_again')
    if state['mode'] in ['assemble','regroup']:
        threat=army_self_defense_threat(obs,state)
        if threat:
            # C03/M05: a regrouping army fights a nearby enemy instead of standing or walking away.
            state['defend_point']=threat
            state['home_point']=threat
            enter_mode(state,'defend','regroup_self_defense')
            return
    if state['mode'] in ['assemble','regroup']:
        suspend_detection_contact(state, 'stationary_' + state['mode'])
        if counter_launch(obs,state):
            return
        if launch_blocked(state):
            state['reason']='launch_guard_after_retreat_or_failed_trades'
            return
        trade=max_trade_launch(obs,state)
        if trade:
            launch_army(obs,state,trade['core'],trade['kind'],trade['reason'])
            return
        core=dense_core(obs,state)
        readiness=launch_readiness(obs,state,core)
        if core and not operational_townhalls(obs,state) and not units(obs,104) and not units(obs,151):
            # M02(h): last force without townhalls, workers or larvae fights only when favorable.
            readiness={'kind':'last_force','reason':'last_force_no_economy','core':core} if encounter_geometry(obs,state,core)['favorable'] else None
        if state['mode']=='regroup':
            coherent=combat_supply(nearby(core,occupied_anchor(core,state['rally']),12))>=0.75*max(1,combat_supply(core))
            if coherent and state['regroup_coherent_since'] is None:
                state['regroup_coherent_since']=now
            elif not coherent:
                state['regroup_coherent_since']=None
            if now-state['mode_at']<10 or state['regroup_coherent_since'] is None or now-state['regroup_coherent_since']<5:
                readiness=None
        if readiness and now>=state['rebuild_until']:
            if readiness['kind']!='last_force':
                choice=nearest_enemy_base_objective(obs,state)
                set_objective(state,choice['id'],choice['point'],choice['origin'])
            launch_army(obs,state,readiness['core'],readiness['kind'],readiness['reason'])
        else:
            state['reason']='waiting_for_launch_rule_advantage_max_counter_or_time'
        return
    if state['mode']=='retreat':
        suspend_detection_contact(state, 'retreat_continuation')
        if retreat_conversion(obs,state,core,loc):
            return
        destination=state.get('retreat_point',state['rally'])
        if not safe(state,destination,14):
            state['retreat_quiet_at']=now
        else:
            state.setdefault('retreat_quiet_at',now)
        arrived=combat_supply(nearby(core,destination,12))>=0.75*max(1,combat_supply(core))
        if not core or arrived and now-state['retreat_quiet_at']>=5:
            state['rally']=destination
            state['rally_version']+=1
            state['regroup_coherent_since']=None
            if state['offense_cycles']:
                state['offense_cycles'][-1]['retreat_arrived_at']=now
            enter_mode(state,'regroup','observed_retreat_arrival_and_quiet')
        elif not safe(state,destination,14):
            alternative=safe_home_point(obs,state,loc)
            if distance2(alternative,destination)>=36:
                state['retreat_point']=alternative
                state['reason']='retreat_endpoint_under_observed_threat'
        return
    if not core:
        enter_mode(state,'regroup','core_unavailable_or_injured')
        return
    record_offensive_progress(obs,state,core)
    update_march_progress(state,core)
    assessment=encounter_geometry(obs,state,core)
    state['encounter']=assessment
    observe_engagement(obs, state, core, assessment)
    hp_drop=cohort_health_evidence(obs,state,core)
    threats=assessment['enemy_total']>0
    # C03/M04: trade-based commit/hold/disengage with hysteresis; committed fights skip the parent's
    # standalone HP/ratio retreats, contact rendezvous and air-support retreats.
    decision=engagement_decision(obs,state,core,assessment)
    if decision=='retreat':
        begin_retreat(obs,state,'engagement_'+state['engagement'].get('decision_reason','disengage'),assessment['air']>0)
        return
    committed=state['engagement']['committed']
    if not committed:
        mean_hp=sum(health(u)*SUPPLY.get(str(u['unit_type']),0) for u in core)/max(1,combat_supply(core))
        continuing_loss=any(e.get('classification')=='unexplained' and e.get('tag') in state['core'] for e in state['damage_events'])
        if mean_hp<0.5 or hp_drop>=0.2 and (threats or continuing_loss):
            begin_retreat(obs,state,'observed_stable_cohort_damage',assessment['air']>0)
            return
        if air_support_rendezvous(obs,state,core):
            return
        if decision=='hold':
            hold=state.get('contact_rendezvous')
            if not hold or hold.get('reason')!='precommit_hold':
                state['contact_rendezvous']={'at':now,'point':assessment['occupied_anchor'],'clear_since':None,'reason':'precommit_hold'}
            enter_mode(state,'contact_rendezvous','precommit_hold')
            return
        if state.get('contact_rendezvous') and state['contact_rendezvous'].get('reason')=='precommit_hold':
            state['contact_rendezvous']=None
        if detection_rendezvous(obs,state,core,assessment):
            return
        if state.get('contact_rendezvous') and state['contact_rendezvous']['reason']=='protected_detection_inspection':
            state['contact_rendezvous']=None
        if decision!='commit' and recover_cohesion(obs,state,core):
            return
    else:
        state['contact_rendezvous']=None
        state['bad_ratio_since']=None
    if threats:
        begin_supported_engagement(obs, state, core, assessment)
        enter_mode(state,'engage','local_relevant_advantage')
        if now-state['offense']['last_effect']>=20:
            select_objective(obs,state,True)
            state['reason']='combat_no_effect_alternate_target'
        return
    state['contact_rendezvous']=None
    transit_member_recovery(obs,state,core)
    enter_mode(state,'advance' if state['launch_kind']=='assault' else 'recon','clear_common_ground_transit')
    if now-state['offense']['last_effect']>=30 and distance2(loc,state['objective']['point'])<=400:
        select_objective(obs,state,True)
        state['reason']='rotate_after_no_effect'


def waypoint_arrival_fraction(state, core, waypoint):
    return combat_supply(nearby(core,waypoint,4))/max(1,combat_supply(core))


def movement_destination(obs, state, core):
    if state['mode']=='retreat':
        return state.get('retreat_point',state['rally'])
    if state['mode']=='defend':
        return state['home_point']
    if state['mode'] in ['assemble','regroup']:
        return state['rally']
    if state.get('contact_rendezvous'):
        return state['contact_rendezvous']['point']
    if state['air_rendezvous']:
        return state['air_rendezvous']['point']
    objective=state['objective']['point']
    loc=occupied_anchor([u for u in core if not u['is_flying']],state['rally'])
    record=state['march_progress']
    if not record or record['objective_id']!=state['objective']['id']:
        start_march_progress(state,core)
        record=state['march_progress']
    if state['mode']=='engage':
        return objective
    if record['recovery_stage']==0 and state['now']-record['last_progress']>=12:
        alternatives=[p for p in state['safe_army_points'] if safe(state,p,14) and 36<=distance2(p,loc)<=400
                      and distance2(p,objective)<distance2(loc,objective) and state['now']-state['failed_points'].get(objective_key(p),-999)>60]
        goal=position(nearest(alternatives,objective)) if alternatives else toward(obs,loc,objective,0,6)
        record.update(recovery_stage=1,recovery_at=state['now'],recovery_goal=goal,reason='fixed_objective_alternate_approach')
        state['waypoint']=goal
        enter_mode(state,'navigation_recovery','march_stall_fixed_detour')
    if record['recovery_stage']==1:
        if state['now']-record['recovery_at']>=12:
            state['failed_points'][objective_key(record['recovery_goal'])]=state['now']
            failures=state['navigation_failures'].setdefault(record['objective_id'],{'attempts':0,'first_at':state['now']})
            failures['attempts']+=1
            state['movement_recovery']={'at':state['now'],'reason':'two_no_progress_intervals','objective_id':record['objective_id']}
            if failures['attempts']>=2:
                state['objective_backoff'][record['objective_id']]=state['now']+60
                state['route_request']={'point':position(objective),'purpose':'independent_ground_route'}
                record.update(recovery_stage=2,forward_hold=loc,inspection_at=state['now'])
                enter_mode(state,'navigation_recovery','forward_route_inspection')
                return loc
            choose_navigation_alternative(obs,state,core,'march_stall_alternate_objective',objective)
            return state['objective']['point']
        if waypoint_arrival_fraction(state,core,record['recovery_goal'])>=0.7:
            record['detour_arrival_at']=state['now']
            return objective
        return record['recovery_goal']
    if record['recovery_stage']==2:
        if state['now']-record['inspection_at']>=15:
            choose_navigation_alternative(obs,state,core,'bounded_route_inspection_alternative',objective)
            return state['objective']['point']
        return record['forward_hold']
    state['waypoint']=position(objective)
    return objective


def formation_slot(obs, state, unit, destination):
    key = str(unit['tag'])
    role = state['roles'].get(key, 'main')
    if state['mode'] in ['recon', 'advance', 'navigation_recovery', 'contact_rendezvous', 'retreat']:
        return position(destination)
    goal = formation_key(state, destination, role)
    stored = state['slots'].get(key)
    if stored and stored['goal'] == goal:
        return stored['point']
    geometry = state['formation_geometry'].get(goal)
    if not geometry:
        size = max(1, len([u for u in ready(obs, MOBILE) if state['roles'].get(str(u['tag'])) == role]))
        columns = int(square_root(size))
        if columns * columns < size:
            columns += 1
        spacing = 2.2 if any(e['unit_type'] in [9, 688, 502, 503] for e in obs['enemy_units']) else 1.8
        rows = int((size + columns - 1) // columns)
        geometry = {'columns': columns, 'rows': rows, 'spacing': spacing,
                    'direction': position(state['objective']['point'] if state['objective'] else obs['map']['center'])}
        state['formation_geometry'][goal] = geometry
    occupied = [v['index'] for k, v in state['slots'].items() if k != key and v['goal'] == goal]
    index = 0
    for candidate in range(len(occupied) + 1):
        if candidate not in occupied:
            index = candidate
            break
    columns = geometry['columns']
    lateral = (index % columns - (columns - 1) / 2) * geometry['spacing']
    forward = ((geometry['rows'] - 1) / 2 - index // columns) * geometry['spacing']
    if unit['unit_type'] == 129:
        forward = -4
    slot = toward(obs, destination, geometry['direction'], forward, lateral)
    state['slots'][key] = {'goal': goal, 'point': slot, 'index': index}
    return slot


def ravager_bile(obs, state, out, unit, enemies):
    candidates = []
    for e in nearby(enemies, unit, 8):
        memory = state['enemy_previous'].get(str(e['tag']), {})
        held = state['now'] - memory.get('stationary_since', state['now'])
        stationary = e['is_structure'] or held >= 1
        cluster = nearby(enemies, e, 2)
        # AB04: two or more clustered Ultralisks (stationary >= 0.5 s) are also bile targets.
        ultra_pair = e['unit_type'] == 109 and held >= 0.5 and len([x for x in nearby(enemies, e, 3) if x['unit_type'] == 109]) >= 2
        if stationary and (e['unit_type'] in [503, 98, 126] or e['is_structure'] or len(cluster) >= 3) or ultra_pair:
            if any(distance2(u, e) < 6.25 for u in obs['own_units']):
                continue
            risky = any(not u['is_flying'] and u['unit_type'] in MOBILE and distance2(u, e) < 25
                        and any(o.get('target') and o['target']['kind'] == 'point' and distance2(o['target'], e) < 16 for o in u['orders'])
                        for u in obs['own_units'])
            if risky:
                continue
            assigned = sum(c['ability'] == 2338 and state['now'] - c['at'] < 2 and distance2(c['point'], e) < 9 for c in state['casts'].values())
            if assigned >= 2:
                continue
            candidates.append(e)
    candidates.sort(key=lambda e: (e['unit_type'] != 503, e['unit_type'] != 98, e['unit_type'] != 109, not e['is_structure'], e['tag']))
    if candidates:
        return cast_ability(obs, state, out, unit, 2338, position(candidates[0]), 0, 8, 'bile')
    return False


def damaged_unit_control(obs, state, out, unit, core_center):
    key = str(unit['tag'])
    threshold = 0.30 if unit['unit_type'] == 110 else 0.40
    if health(unit) < threshold and unit['unit_type'] in [110, 107, 688]:
        state['injured'].setdefault(key, state['now'])
    if key not in state['injured']:
        return False
    if health(unit) >= 0.7:
        state['injured'].pop(key)
        return False
    if state['mode'] == 'defend' or engagement_committed(state) and unit['tag'] in state['core']:
        # C03/M06: no injury withdrawal in defend mode or a committed fight, except a < 25% HP unit with a
        # Queen within 12 stepping 3 cells back for a transfuse.
        queens = nearby(ready(obs, [126]), unit, 12)
        enemies = [e for e in nearby(obs['enemy_units'], unit, 10) if weight(e) > 0]
        if health(unit) < 0.25 and queens and enemies:
            command(obs, state, out, unit, 'move', toward(obs, unit, center(enemies, unit), -3, 0), True)
            return True
        return False
    allies =[u for u in nearby(ready(obs, list(MOBILE) + [126]), unit, 10) if u['tag'] != unit['tag'] and health(u) > 0.6]
    enemies = [e for e in nearby(obs['enemy_units'], unit, 10) if weight(e) > 0]
    if allies and enemies:
        rear = toward(obs, unit, center(enemies, state['objective']['point']), -5, 0)
        if safe(state, rear, 4):
            command(obs, state, out, unit, 'move', rear, True)
            return True
    command(obs, state, out, unit, 'move', safe_home_point(obs, state, unit), False)
    # Ownership is independent of emission: an acknowledged move or cadence
    # suppression still protects withdrawal until recovery/emergency release.
    return True


def detector_control(obs, state, out, unit, core_center):
    threats = [e for e in nearby(obs['enemy_units'], unit, 9) if potential_harm(e, unit)]
    hydras = [u for u in ready(obs, [107]) if health(u) >= 0.7
              and state['roles'].get(str(u['tag'])) not in ['scout', 'injured']]
    if threats:
        enemy = nearest(threats, unit)
        covered = [u for u in hydras if distance2(u, enemy) > 81 and distance2(u, unit) <= 400]
        escape = position(nearest(covered, unit)) if covered else toward(obs, unit, enemy, -8, 0)
        command(obs, state, out, unit, 'move', escape, False)
        state['detector_orders'][str(unit['tag'])] = {'at': state['now'], 'reason': 'local_flying_support_threat',
            'threat_tags': [e['tag'] for e in threats], 'goal': escape}
        return
    defensive = state['mode'] in ['retreat', 'regroup', 'assemble', 'defend']
    if defensive:
        suspend_detection_contact(state, 'defensive_' + state['mode'])
    contact = state.get('detection_contact')
    main_hydras = [u for u in hydras if u['tag'] in state['core']]
    valid_contact = bool(contact and not defensive and contact.get('objective_id') == state['objective']['id']
        and contact.get('route_version') == state['route_version'] and contact.get('updated_at') == state['now']
        and contact.get('protected_goal') and len(nearby(main_hydras, contact['goal'], 8)) >= 2
        and distance2(contact['goal'], contact['marker']) <= 81 and distance2(contact['goal'], contact['contact']) <= 81
        and not any(potential_harm(e, unit) and distance2(e, contact['goal']) <= 81 for e in obs['enemy_units']))
    if contact and not valid_contact:
        suspend_detection_contact(state, 'current_protection_or_contact_epoch_changed')
    if valid_contact:
        goal = contact['goal']
        reason = 'shared_contact_support'
    else:
        goal = detector_support_goal(obs, state, unit, core_center)
        reason = 'current_' + state['mode'] + '_support'
    approach_threats = [e for e in obs['enemy_units'] if potential_harm(e, unit) and distance2(e, goal) <= 81]
    if approach_threats:
        covered = [u for u in hydras if all(distance2(u, e) > 81 for e in approach_threats)]
        goal = position(nearest(covered, unit)) if covered else toward(obs, unit, nearest(approach_threats, unit), -8, 0)
        reason = 'unsafe_support_approach_evasion'
    command(obs, state, out, unit, 'move', goal, False)
    state['detector_orders'][str(unit['tag'])] = {'at': state['now'], 'reason': reason, 'goal': goal,
        'cover_tags': [u['tag'] for u in nearby(hydras, goal, 8)],
        'actual_contact_distance': square_root(distance2(unit, contact['contact'])) if valid_contact else None}


def choose_weapon_target(obs, state, unit, enemies, packets):
    candidates = [e for e in nearby(enemies, unit, 10) if can_hit(unit, e)]
    if unit['unit_type'] == 112:
        support = [u for u in ready(obs, [107, 126]) if state['roles'].get(str(u['tag'])) not in ['scout', 'injured']]
        support_center = center(nearby(support, unit, 14), unit)
        candidates = [e for e in candidates if e['is_flying'] and distance2(e, support_center) <= 100]
        threats = [e for e in nearby(obs['enemy_units'], unit, 14) if e['unit_type'] in AIR_WEAPONS]
        if sum(weight(e) for e in threats) > sum(weight(a) for a in nearby(support + ready(obs, [112]), unit, 12)) / 1.2:
            return None
    # C02/M01: only enemies inside weapon range plus the radius allowance are candidates.
    candidates = [e for e in candidates if in_weapon_range(obs, unit, e, 0)]
    packet = PACKET_DAMAGE.get(str(unit['unit_type']), 8)
    key = str(unit['tag'])
    # M03: keep a live, visible current target while it stays within range + 1 (no baneling switch needed).
    held = state['attack_targets'].get(key)
    baneling_close = unit['unit_type'] != 105 and any(e['unit_type'] == 9 for e in nearby(candidates, unit, 4))
    if held and not baneling_close:
        current = next_row(enemies, held['target'])
        if current and can_hit(unit, current) and in_weapon_range(obs, unit, current, 1):
            packets[str(current['tag'])] = packets.get(str(current['tag']), 0) + packet
            held['checked_at'] = state['now']
            return current
    candidates.sort(key=lambda e: (target_tier(unit, e), e['health'] + e.get('shield', 0), distance2(unit, e), e['tag']))
    for enemy in candidates:
        budget = 1.2 * (enemy['health'] + enemy.get('shield', 0))
        if packets.get(str(enemy['tag']), 0) >= budget:
            continue
        packets[str(enemy['tag'])] = packets.get(str(enemy['tag']), 0) + packet
        state['attack_targets'][key] = {'target': enemy['tag'], 'at': state['now'], 'checked_at': state['now']}
        return enemy
    state['attack_targets'].pop(key, None)
    return None


def weapon_range(obs, unit, enemy):
    """C02/M01: our weapon range against this enemy's domain (None if it cannot hit it)."""
    if not can_hit(unit, enemy):
        return None
    typ = str(unit['unit_type'])
    table = AIR_RANGE if enemy['is_flying'] else GROUND_RANGE
    value = table.get(typ, 5)
    if unit['unit_type'] == 107 and 134 in obs['upgrades']:
        value += 1
    return value


def in_weapon_range(obs, unit, enemy, extra):
    reach = weapon_range(obs, unit, enemy)
    if reach is None:
        return False
    reach += RANGE_ALLOWANCE.get(str(unit['unit_type']), 1.5) + extra
    return distance2(unit, enemy) <= reach * reach


def enemy_threat_range(enemy, target_unit):
    """M04 engaged fraction: the enemy's reach against one of our units (spellcasters use spell range)."""
    if target_unit['is_flying']:
        return AIR_RANGE.get(str(enemy['unit_type']), GROUND_RANGE.get(str(enemy['unit_type']), 5))
    return GROUND_RANGE.get(str(enemy['unit_type']), 5)


def target_tier(unit, enemy):
    """M01 priority: 0 banelings within 4 (non-Zergling attackers), 1 casters/ranged cores, 2 other combat
    units including static defense, 3 workers, 4 other structures and harmless units."""
    typ = enemy['unit_type']
    if typ == 9 and unit['unit_type'] != 105 and distance2(unit, enemy) <= 16:
        return 0
    if typ in PRIORITY_TARGETS:
        return 1
    if typ in WORKERS:
        return 3
    if weight(enemy) > 0:
        return 2
    return 4


def attack_move(obs, state, out, unit, loc):
    """C02/M02: point attack-move so the engine auto-acquires; skip when an attack order already points within 3."""
    for order in unit['orders']:
        goal = order.get('target')
        if order['ability_id'] in [23, 3674] and goal and goal['kind'] == 'point' and distance2(goal, loc) <= 9:
            return False
    if unit['is_idle'] and distance2(unit, loc) <= 9:
        return False
    state['attack_targets'].pop(str(unit['tag']), None)
    return command(obs, state, out, unit, 'attack', point(obs, loc['x'], loc['y']), False)


def fallback_attack_point(obs, state, unit, enemies, default):
    """C02/M02: nearest relevant enemy within 12 as an attack-move point, else the supplied default point."""
    relevant = [e for e in nearby(enemies, unit, 12) if can_hit(unit, e) and weight(e) > 0]
    return position(nearest(relevant, unit)) if relevant else default


def structure_target(obs, state, unit, enemies):
    """M02 exception: a visible structure may be unit-targeted only when no enemy combat unit is within 12."""
    if any(weight(e) > 0 and not e['is_structure'] for e in nearby(obs['enemy_units'], unit, 12)):
        return None
    buildings = [e for e in nearby(enemies, unit, 10) if e['is_structure'] and can_hit(unit, e)]
    return min(buildings, key=lambda e: (e['unit_type'] not in TOWNS, distance2(unit, e), e['tag'])) if buildings else None


def ling_surround(obs, state, out, unit, enemies, core_center):
    if state['roles'].get(str(unit['tag'])) != 'home' or unit['unit_type'] != 105:
        # M08: the surround is a Zergling behavior; other home units use in-range targeting.
        return False
    ground = [e for e in nearby(enemies, unit, 10) if not e['is_flying'] and weight(e) > 0]
    allies = [u for u in nearby(ready(obs, [105]), unit, 10) if state['roles'].get(str(u['tag'])) == 'home']
    splash = any(e['unit_type'] in [9, 688, 502, 503] for e in nearby(obs['enemy_units'], unit, 10))
    if not ground or len(ground) > 2 or len(allies) < 2 * len(ground) or splash or health(unit) < 0.35:
        return False
    enemy = nearest(ground, unit)
    key = str(unit['tag'])
    flank = state.setdefault('ling_flanks', {}).get(key)
    if not flank or flank['enemy'] != enemy['tag']:
        flank = {'enemy': enemy['tag'], 'point': toward(obs, enemy, state['home_point'], 0, 2 if unit['tag'] % 2 else -2), 'at': state['now']}
        state['ling_flanks'][key] = flank
    if distance2(unit, flank['point']) <= 6.25 or state['now'] - flank['at'] >= 4:
        # C02/M02: unit-target only within range + 2; otherwise attack-move onto the enemy's position.
        if in_weapon_range(obs, unit, enemy, 2):
            command(obs, state, out, unit, 'attack', target(enemy), False)
        else:
            attack_move(obs, state, out, unit, position(enemy))
    else:
        command(obs, state, out, unit, 'move', flank['point'], False)
    return True


def raid_actions(obs, state, out):
    raid = state['raid']
    army = main_eligible(obs, state)
    if raid is None and state['now'] >= state['raid_after'] and combat_supply(army) >= 78 and not state['home_recall']:
        targets = [e for e in state['enemy_buildings'].values() if e['unit_type'] in TOWNS and state['now'] - e['seen'] <= 30
                   and state['objective'] and distance2(e, state['objective']['point']) > 625
                   and sum(weight(d) for d in state['enemy_mobile'].values() if state['now'] - d['seen'] <= 30 and distance2(d, e) <= 400) < 4]
        members = [u for u in army if u['unit_type'] == 110 and health(u) >= 0.8 and u['tag'] not in state['core']]
        if targets and len(members) >= 4 and combat_supply(army) - 8 >= 70 and home_cover(obs, state):
            state['raid'] = {'tags': [u['tag'] for u in members[:4]], 'point': position(targets[0]), 'at': state['now']}
            raid = state['raid']
    if not raid:
        return
    members = [u for u in ready(obs, MOBILE) if u['tag'] in raid['tags']]
    if len(members) < len(raid['tags']):
        state['raid_after'] = state['now'] + 60
    if not members:
        state['raid'] = None
        return
    loc = center(members, raid['point'])
    enemies = nearby(obs['enemy_units'], loc, 14)
    fighters = [e for e in enemies if weight(e) > 0]
    score = assess_force(state, members, enemies)
    retreat = score['ground'] + score['air'] > 0.85 * sum(weight(u) for u in members) or score['air'] > 0 and not score['own_air']
    for u in members:
        state['roles'][str(u['tag'])] = 'raid'
        if retreat:
            command(obs, state, out, u, 'move', state['rally'], True)
        else:
            # C02: raid roaches shoot in-range targets (workers preferred by tiering), else attack-move.
            workers = [e for e in enemies if e['unit_type'] in WORKERS]
            victim = choose_weapon_target(obs, state, u, nearby(enemies, u, 10), {})
            if victim:
                command(obs, state, out, u, 'attack', target(victim), False)
            else:
                nearest_worker = nearest(workers, u)
                attack_move(obs, state, out, u, position(nearest_worker) if nearest_worker else raid['point'])
    if retreat:
        state.update(raid=None, raid_after=state['now'] + 60)


def recovering_wave_tags(state):
    return [tag for wave in state.get('waves', {}).values() for tag in wave['tags']
            if wave['members'][str(tag)]['status'] == 'recover']


def recovering_reinforcement_actions(obs, state, out):
    # Regroup/assembly must not drop a stalled individual's recovery ownership.
    # Healthy local arrivals still use dense_core; new dispatch waits for launch.
    for wave in state['waves'].values():
        for tag in list(wave['tags']):
            member = wave['members'][str(tag)]
            if member['status'] != 'recover':
                continue
            unit = own_unit(obs, tag)
            if unit is None or state['roles'].get(str(tag)) != 'reinforcement':
                wave['tags'].remove(tag)
                continue
            goal = wave_member_destination(obs, state, wave, unit)
            if member['status'] == 'gathered':
                wave['tags'].remove(tag)
            elif goal:
                command(obs, state, out, unit, 'move', goal, False)
    state['reinforcement'] = [tag for wave in state['waves'].values() for tag in wave['tags']]


def reinforcement_actions(obs, state, out, core, destination):
    core_center = occupied_anchor([u for u in core if not u['is_flying']], state['rally'])
    snapshot = toward(obs, core_center, state['objective']['point'], -4, 0)
    if state['mode'] == 'retreat':
        snapshot = state.get('retreat_point', state['rally'])
    elif state['air_rendezvous']:
        snapshot = state['air_rendezvous']['point']
    reinforcements = [u for u in ready(obs, MOBILE) if state['roles'].get(str(u['tag'])) == 'reinforcement'
        and str(u['tag']) not in state['injured'] and not is_morphing(u, state) and health(u) >= 0.7]
    available_tags = [u['tag'] for u in reinforcements]
    owned = []
    for wave in state['waves'].values():
        wave['tags'] = [tag for tag in wave['tags'] if tag in available_tags]
        owned.extend(wave['tags'])
    # Migrate saved parent state for replay; its singleton is an independent wave.
    legacy = [u for u in reinforcements if u['tag'] in state['reinforcement'] and u['tag'] not in owned]
    if legacy:
        create_reinforcement_wave(obs, state, legacy, snapshot, 'legacy_cohort_recovery')
        owned.extend([u['tag'] for u in legacy])
    recovering = recovering_wave_tags(state)
    for unit in nearby(reinforcements, core_center, 12):
        if unit['tag'] in recovering:
            continue
        local = [u for u in nearby(core + reinforcements, unit, 14) if str(u['tag']) not in state['injured']]
        threats = [e for e in encounter_enemies(obs, state, unit) if weight(e) > 0]
        if not core or not assess_force(state, local, threats)['favorable']:
            continue
        if unit['tag'] not in state['core']:
            state['core'].append(unit['tag'])
        state['roles'][str(unit['tag'])] = 'main'
        history = state['reinforcement_history'].setdefault(str(unit['tag']), {'first_observed': state['now']})
        history.update(merged_at=state['now'], merge_point=position(unit), core_anchor=core_center)
        for wave in state['waves'].values():
            if unit['tag'] in wave['tags']:
                wave['tags'].remove(unit['tag'])
    waiting = [u for u in reinforcements if u['tag'] not in owned and state['roles'].get(str(u['tag'])) == 'reinforcement']
    for attempt in range(len(waiting)):
        if not waiting:
            break
        anchor = max(waiting, key=lambda u: combat_supply(nearby(waiting, u, 10)))
        gathered = nearby(waiting, anchor, 10)
        if combat_supply(gathered) < 8:
            break
        threats = encounter_enemies(obs, state, anchor)
        if not assess_force(state, gathered, threats)['favorable']:
            break
        create_reinforcement_wave(obs, state, gathered, snapshot, 'independent_gathered_wave')
        owned.extend([u['tag'] for u in gathered])
        waiting = [u for u in waiting if u['tag'] not in owned]
    for wave in state['waves'].values():
        members = [u for u in reinforcements if u['tag'] in wave['tags'] and state['roles'].get(str(u['tag'])) == 'reinforcement']
        if not members:
            wave['status'] = 'complete_or_unavailable'
            continue
        refresh_wave_destination(obs, state, wave, snapshot)
        loc = center(members, state['rally'])
        threats = encounter_enemies(obs, state, loc)
        local = nearby(members, loc, 14)
        assessment = assess_force(state, local, threats)
        unsafe = not assessment['favorable'] and (assessment['ground'] > 0 or assessment['air'] > 0)
        for unit in members:
            member = wave['members'][str(unit['tag'])]
            if unsafe:
                if member['status'] != 'recover':
                    begin_wave_recovery(obs, state, member, unit, 'wave_local_force_shortfall')
            goal = wave_member_destination(obs, state, wave, unit)
            if member['status'] == 'gathered':
                wave['tags'].remove(unit['tag'])
                continue
            if goal:
                kind = 'move' if member['status'] == 'recover' else 'attack'
                command(obs, state, out, unit, kind, goal, False)
            if distance2(unit, member['source']) >= 64:
                history = state['reinforcement_history'].setdefault(str(unit['tag']), {'first_observed': state['now']})
                history.setdefault('departed_at', state['now'])
                if wave['departed_at'] is None:
                    wave['departed_at'] = state['now']
        travel = [u for u in members if wave['members'][str(u['tag'])]['status'] == 'travel']
        for cursor in range(wave['cursor'] + 1, len(wave['route'])):
            passed = [u for u in travel if wave['members'][str(u['tag'])]['cursor'] >= cursor]
            if combat_supply(passed) >= 0.7 * max(1, combat_supply(travel)):
                wave['cursor'] = cursor
                if wave['tail_since'] is None:
                    wave['tail_since'] = state['now']
        if wave['tail_since'] is not None and state['now'] - wave['tail_since'] >= 8:
            for unit in travel:
                member = wave['members'][str(unit['tag'])]
                if member['cursor'] < wave['cursor']:
                    begin_wave_recovery(obs, state, member, unit, 'eight_second_tail_wait')
            wave['tail_since'] = None
    for unit in waiting:
        command(obs, state, out, unit, 'attack', state['rally'], False)
    state['reinforcement'] = [tag for wave in state['waves'].values() for tag in wave['tags']]


def combat_actions(obs, state):
    out = []
    core = [u for u in ready(obs, MOBILE) if u['tag'] in state['core'] and not is_morphing(u, state)]
    core_center = occupied_anchor([u for u in core if not u['is_flying']], state['rally'])
    # Establish withdrawal ownership before reinforcement movement can claim
    # a newly injured unit. A maintained order can own the decision silently.
    withdrawing = []
    for unit in ready(obs, MOBILE):
        role = state['roles'].get(str(unit['tag']))
        if role in ['scout', 'raid', 'escort'] or not available_actor(state, unit) or is_morphing(unit, state):
            continue
        if damaged_unit_control(obs, state, out, unit, core_center):
            withdrawing.append(unit['tag'])
    destination = movement_destination(obs, state, core)
    raid_actions(obs, state, out)
    if state['mode'] in ['recon', 'advance', 'engage', 'retreat', 'contact_rendezvous', 'navigation_recovery']:
        reinforcement_actions(obs, state, out, core, destination)
    else:
        recovering_reinforcement_actions(obs, state, out)
    recovering = recovering_wave_tags(state)
    packets = {}
    for unit in sorted(ready(obs, list(MOBILE) + [129]), key=lambda u: (u['unit_type'] not in [110, 105], u['unit_type'] == 129, u['tag'])):
        role = state['roles'].get(str(unit['tag']))
        if role in ['scout', 'raid', 'escort'] or not available_actor(state, unit) or is_morphing(unit, state):
            continue
        if unit['unit_type'] == 129:
            detector_control(obs, state, out, unit, core_center)
            continue
        if unit['tag'] in withdrawing or unit['tag'] in recovering:
            continue
        if unit['unit_type'] == 112 and role != 'reinforcement':
            air_wing_control(obs, state, out, unit, packets)
            continue
        home_air_recall = unit['tag'] in state.get('home_recalled_tags', [])
        if home_air_recall or role == 'home':
            home_role_control(obs, state, out, unit, packets, core_center)
            continue
        if role == 'reinforcement' and state['mode'] in ['recon', 'advance', 'engage', 'retreat', 'contact_rendezvous', 'navigation_recovery']:
            continue
        enemies = nearby(obs['enemy_units'], unit, 12)
        if unit['unit_type'] == 688 and ravager_bile(obs, state, out, unit, enemies):
            continue
        if unit['unit_type'] == 105 and any(e['unit_type'] == 9 for e in nearby(enemies, unit, 8)):
            command(obs, state, out, unit, 'move', safe_home_point(obs, state, unit), True)
            continue
        if state['mode'] == 'retreat':
            command(obs, state, out, unit, 'move', formation_slot(obs, state, unit, destination), True)
            continue
        if state['mode'] in ['regroup', 'assemble']:
            # C03/M05 + C02: regrouping units shoot an in-range enemy instead of moving away from it.
            victim = choose_weapon_target(obs, state, unit, enemies, packets)
            if victim:
                command(obs, state, out, unit, 'attack', target(victim), False)
            else:
                command(obs, state, out, unit, 'move', formation_slot(obs, state, unit, destination), False)
            continue
        if ranged_spacing_control(obs, state, out, unit, enemies, core):
            continue
        victim = choose_weapon_target(obs, state, unit, enemies, packets)
        if victim:
            command(obs, state, out, unit, 'attack', target(victim), False)
            continue
        building = structure_target(obs, state, unit, enemies)
        if building and state['mode'] in ['recon', 'advance', 'engage', 'navigation_recovery']:
            if command(obs, state, out, unit, 'attack', target(building), False):
                state['offense']['building_target_at'] = state['now']
                milestone(state, 'enemy_building_target_proposed', {'tag': building['tag'], 'hp': building['health']})
            continue
        holding = state['mode'] == 'contact_rendezvous' or state['reason'] in ['bounded_encounter_hold', 'air_support_rendezvous']
        if holding:
            goal = formation_slot(obs, state, unit, destination)
        elif state['reason'] == 'bounded_cohesion_hold' and state['cohesion_episode']:
            holding = True
            goal = state['cohesion_episode']['front_holds'].get(str(unit['tag'])) or formation_slot(obs, state, unit, destination)
        else:
            goal = formation_slot(obs, state, unit, destination)
        # C02/M02: no in-range target -> point attack-move toward the nearest relevant enemy within 12, else the
        # slot. A pre-commit hold keeps its attack-move at the anchor (M04).
        aim = None if holding else fallback_attack_point(obs, state, unit, enemies, None)
        if aim is not None:
            attack_move(obs, state, out, unit, aim)
        else:
            command(obs, state, out, unit, 'attack', goal, False)
    return result(state, out)


def home_role_control(obs, state, out, unit, packets, core_center):
    """C02/C04: home defenders shoot in range, attack-move toward the nearest home threat, else hold their post.
    gen5 C03: while a defend target exists every home defender uses defend_control (both branches); otherwise
    the read's leashed hold (allin_leash_control) or the gen4 post behavior applies."""
    if state.get('defend_target'):
        defend_control(obs, state, out, unit, packets, core_center)
        return
    if allin_active(state):
        allin_leash_control(obs, state, out, unit, packets, core_center)
        return
    home_enemies = [e for e in obs['enemy_units'] if e['tag'] in state['home_enemies'] and can_hit(unit, e)]
    local = [e for e in nearby(obs['enemy_units'], unit, 12) if can_hit(unit, e) and e not in home_enemies]
    if ling_surround(obs, state, out, unit, home_enemies, core_center):
        return
    victim = choose_weapon_target(obs, state, unit, home_enemies + local, packets)
    if victim:
        command(obs, state, out, unit, 'attack', target(victim), False)
        return
    threats = [e for e in home_enemies + local if weight(e) > 0]
    if threats:
        attack_move(obs, state, out, unit, position(nearest(threats, unit)))
        return
    if allin_active(state):
        post = allin_hold_point(obs, state)
    elif state['pressure']:
        post = state['home_point']
    else:
        post = toward(obs, safe_home_point(obs, state, unit), obs['map']['center'], 6, 0)
    attack_move(obs, state, out, unit, post)


def allin_leash_control(obs, state, out, unit, packets, core_center):
    """C04/M09 leashed hold under the all-in latch when no defend target exists (gen5 C03 moved fights,
    grouping and the generalized leash into defend_control).
    - Units engage leash enemies (within 9 of the natural, a spine or the hold point, or enemies that damaged
      us in the last 3 s) close to the hold point, shooting in range or attack-moving toward them.
    - A unit never goes beyond 10 from the hold point toward the enemy: past that it moves back.
    - With no leash enemy it returns to / holds the hold point."""
    hold = allin_hold_point(obs, state)
    enemies = allin_leash_enemies(obs, state, unit)
    close = nearby(enemies, unit, 12)
    distance = square_root(distance2(unit, hold))
    beyond = distance > 10 and lane_projection(obs, unit) > lane_projection(obs, hold)
    if close and not beyond:
        if ling_surround(obs, state, out, unit, close, core_center):
            return
        victim = choose_weapon_target(obs, state, unit, close, packets)
        if victim:
            command(obs, state, out, unit, 'attack', target(victim), False)
            return
        attack_move(obs, state, out, unit, position(nearest(close, unit)))
        return
    if beyond:
        # Never chase past the leash: walk back without stopping to shoot.
        command(obs, state, out, unit, 'move', hold, False)
        return
    if enemies and distance <= 12:
        attack_move(obs, state, out, unit, position(nearest(enemies, unit)))
        return
    if distance > 4:
        attack_move(obs, state, out, unit, hold)


def initialize_revision_state(state):
    defaults = {'gas_transfers': {}, 'gas_departures': {}, 'gas_staffing': {}, 'gas_targets': {},
                'gas_adjust_at': 0, 'gas_discrepancy': {}, 'worker_absence': [],
                'obligation': None, 'obligation_queue': [], 'obligation_history': [],
                'supply_history': [], 'construction_backoff': {}, 'construction_outcomes': [],
                'information': {'basic_at': -999, 'advanced_at': -999, 'air_observed_at': -999,
                                'air_capability_at': -999, 'ground_at': -999},
                'waves': {}, 'wave_serial': 0, 'reinforcement_history': {},
                'route_version': 0, 'route_cursor': 0, 'march_progress': None,
                'cohesion_episode': None, 'cohesion_bad_since': None,
                'hold_usage': [], 'failed_points': {}, 'air_rendezvous': None,
                'combat_history': {}, 'research_attempts': {}, 'formation_geometry': {},
                'expansion_quiet': {}, 'mining_diagnostics': {}}
    defaults.update(marker_serial=0, confirmed_stealth={}, marker_inspections={}, damage_accumulators={},
        damage_events=[], morph_lineage={}, contact_rendezvous=None, detection_contact=None,
        detector_orders={}, navigation_history=[], objective_backoff={}, navigation_failures={},
        transit_members={}, offense_cycles=[], air_support_waited_at=-999, resource_inspections={},
        site_failures={}, builder_recovery={}, local_discovery_task=None,
        engagement_serial=0, active_engagement=None, engagement_history=[], combat_caution={},
        transit_recovery_assessment={}, detector_assignment_history=[])
    # stage1-multi-nocritic-gen3 state. Pruning owner per collection is noted (C09 rule: delete what is unreadable).
    defaults.update(
        # C04: all-in read facts (ling_tags emptied after 200 s; scalars otherwise).
        allin={'read': False, 'set_at': None, 'sets': 0, 'evidence': [], 'released_at': None, 'release_reason': None,
               'natural': None, 'natural_absent_at': None, 'warren': None, 'first_roach_at': None,
               'ling_tags': [], 'ling_count': 0, 'reactive_at': None, 'army_near_at': None, 'near_supply': 0,
               'army_near_since_set': False, 'cleared_at': None, 'conceded': False, 'conceded_tag': None},
        s01={'tag': None, 'stage': None, 'at': 0},
        map_cache={},
        # C02: keyed by own tag; prune_own_unit_records drops dead tags and entries unchecked for 10 s.
        attack_targets={},
        # C03: single engagement record, single active/last defend episode, single pending counter-launch.
        engagement={'committed': False, 'committed_at': None, 'entry_supply': 0, 'entry_ratio': None,
                    'low_ratio_since': None, 'hold_since': None, 'contact_at': None},
        defend_episode=None, last_defend_episode=None, counter_launch_due=None, defend_point=None,
        # Exchange snapshots are rebuilt from current units every tick in record_combat_exchange.
        exchange={'at': 0, 'killed': 0, 'lost': 0}, exchange_enemy={}, exchange_own={},
        home_army_seen_at=-999, home_threat_supply=0, home_threat_point=None, home_defense=False,
        last_launch_at=-999, last_retreat_at=-999, launch_hold_until=0, army_peak=0, worker_peak=0,
        # gen4 C02/C03: scalar estimate, launch origin/reason and a recent window of 8 launch records.
        army_estimate=None, launch_origin=None, launch_reason=None, launch_records=[],
        # gen4 C02/B05: single record {base, peak} of forward-base spines (scalar).
        forward_spines={'base': None, 'peak': 0},
        # C06: keyed by townhall tag; prune_own_unit_records drops dead tags.
        base_initial_minerals={}, base_completed_at={}, bank_macro_at=-999, bank_macro_count=0,
        gas_bank_saturated=False, depleting_bases=[],
        # C05: overlord_posts keyed by own tag (pruned by alive); post_backoff pruned when expired;
        # expansion_seen keyed by map expansion index (bounded by the map).
        overlord_posts={}, post_backoff={}, expansion_seen={}, scout_done={},
        # C09: own tag -> last seen time, dropped after 30 s unseen.
        own_last_seen={})
    # gen5 state. Removal owner per collection (C07):
    defaults.update(
        # C03: scalar defend record (dropped 2 s after its cluster clears); defend_join keyed by own tag, pruned
        # by alive tags in prune_own_unit_records, emptied when no defend target exists, and popped on arrival.
        defend_target=None, defend_switch_count=0, defend_join={},
        # C03: own damaged points of the last 3 s (time window, record_allin_damage_points rebuilds it).
        damage_points=[],
        # C04: own tag -> last damage time (2 s window), worker_defense own tag -> {at, base} (10 s, alive),
        # worker_steps own tag -> until (expired/dead dropped), worker_evacuations townhall tag -> episode
        # (ended after 3 s clear or on re-evaluation; dead townhalls dropped). All in prune_zerg5_records.
        worker_damage={}, worker_defense={}, worker_steps={}, worker_evacuations={},
        # C05: townhall tag -> contested since (dropped when uncontested or the townhall dies).
        base_contested_since={},
        # C06: latest resource-base loss (scalar record with a count), recovery flags (scalar), recovery spine
        # counter, rebuild backoff keyed by structure type (bounded by 3 types, expired entries dropped).
        base_lost=None, recovery_economy={'active': False, 'since': None, 'reason': None, 'entries': 0},
        recovery_spines=0, rebuild_backoff={})
    for key, value in defaults.items():
        state.setdefault(key, value)
    state['information'].setdefault('air_to_ground_at', -999)
    state['information'].setdefault('air_to_air_at', -999)
    if state.get('control_revision') != 4:
        state['control_revision'] = 4
        state['air'] = False
        state['air_at'] = -999
        for marker in state['stealth_points']:
            state['marker_serial'] += 1
            marker.update(id='suspected_' + str(state['marker_serial']), created_at=marker['at'],
                last_evidence=marker['at'], status='suspected_active' if state['now']-marker['at']<=30 else 'stale_caution',
                clear_since=None, migration_reason='historical_suspicion_not_new_evidence')


def effective_workers(obs, state, include_pending):
    visible = [str(w['tag']) for w in ready(obs, [104, 116])]
    gas_tags = [g['tag'] for g in ready(obs, [88]) if g['vespene_contents'] > 0]
    absent = [key for key, claim in state['claims'].items() if key not in visible
              and claim.get('confirmed') and claim['target'] in gas_tags
              and state['now'] - claim.get('last_seen', -999) <= 12]
    return len(visible) + len(absent) + (pending(obs, state, 104) if include_pending else 0)


def gas_load(obs, state, gas):
    confirmed = [key for key, claim in state['claims'].items()
                 if claim['target'] == gas['tag'] and claim.get('confirmed')]
    aggregate = max(0, gas['assigned_harvesters'])
    key = str(gas['tag'])
    departure = state['gas_departures'].get(key)
    if departure and (aggregate < departure['aggregate_before'] or state['now'] - departure['at'] >= 8):
        state['gas_departures'].pop(key)
        departure = None
    load = max(aggregate - int(bool(departure)), len(confirmed))
    if aggregate > len(confirmed):
        state['gas_discrepancy'].setdefault(key, state['now'])
    else:
        state['gas_discrepancy'].pop(key, None)
    transfer = state['gas_transfers'].get(key)
    outstanding = int(bool(transfer and str(transfer['worker']) not in confirmed))
    state['gas_staffing'][key] = {'aggregate': aggregate, 'confirmed': len(confirmed),
        'effective': load, 'outstanding': outstanding,
        'discrepancy_recheck_due': state['now'] - state['gas_discrepancy'].get(key, state['now']) >= 8}
    return load + outstanding


def selected_gas_targets(obs, state, gases):
    now = state['now']
    workers = effective_workers(obs, state, False)
    immediate_counter = state['home_force']['air'] > 0 and count(obs, state, 107) < 6
    if obs['vespene'] > 400 and obs['minerals'] < 200 and not immediate_counter:
        if state['gas_imbalance_since'] is None:
            state['gas_imbalance_since'] = now
    elif obs['vespene'] <= 250 or obs['minerals'] >= 300:
        state['gas_imbalance_since'] = None
    targets = state['gas_targets']
    selected = sorted(gases, key=lambda g: g['tag'])
    budget = max(0, workers - 12) if valid_mineral_targets(obs, state) else 3 * len(gases)
    for index, gas in enumerate(selected):
        key = str(gas['tag'])
        floor = [12, 18, 22, 26, 32, 36][min(index, 5)]
        allowed = min(3, max(0, workers - floor - 3 * index)) if budget else 0
        if not valid_mineral_targets(obs, state):
            allowed = 3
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
        elif obs['vespene'] < 150 or immediate_counter or state['ledger']['reserved_gas'] > obs['vespene']:
            for index, gas in enumerate(selected):
                key = str(gas['tag'])
                floor = [12, 18, 22, 26, 32, 36][min(index, 5)]
                if targets[key] < 3 and (not valid_mineral_targets(obs, state) or workers - sum(targets.values()) - 1 >= floor):
                    targets[key] += 1
            state['gas_adjust_at'] = now + 10
    # C06/E02: a 2000+ gas bank with < 300 minerals pulls two workers per extractor to minerals until gas < 600.
    if obs['vespene'] > 2000 and obs['minerals'] < 300:
        state['gas_bank_saturated'] = True
    elif obs['vespene'] < 600:
        state['gas_bank_saturated'] = False
    state['gas_targets'] = {str(g['tag']): targets[str(g['tag'])] for g in selected}
    # The persistent targets stay unchanged; the saturated view is what harvesting uses this tick.
    effective = dict(state['gas_targets'])
    if state.get('gas_bank_saturated') and valid_mineral_targets(obs, state):
        effective = {key: min(value, 1) for key, value in effective.items()}
    effective = read_gas_throttle(obs, state, selected, effective)
    state['gas_capacity'] = sum(effective.values())
    state['capacity'] = state['mineral_capacity'] + state['gas_capacity']
    return effective


def read_gas_throttle(obs, state, selected, effective):
    """gen5 C02/R5: while the read is latched and no Lair exists or is ordered, a gas bank >= 200 throttles each
    extractor to 1 worker (never 0); below 100, or once the read releases, the first extractor returns to 3.
    The latch facts.gas_throttle is part of the read record and is reset with it."""
    facts = state['allin']
    if not allin_active(state) or count(obs, state, 100) + count(obs, state, 101) > 0:
        if facts.get('gas_throttle'):
            facts['gas_throttle'] = False
        return effective
    if obs['vespene'] >= 200:
        if not facts.get('gas_throttle'):
            milestone(state, 'read_gas_throttle_' + str(facts['sets']), {'vespene': obs['vespene']})
        facts['gas_throttle'] = True
    elif obs['vespene'] < 100:
        facts['gas_throttle'] = False
    view = dict(effective)
    for index, gas in enumerate(selected):
        key = str(gas['tag'])
        if facts.get('gas_throttle'):
            view[key] = 1
        elif index == 0 and obs['vespene'] < 100:
            view[key] = 3
        else:
            view[key] = max(1, view.get(key, 1))
    return view


def assign_harvester(obs, state, out, worker, resource, loads):
    key = str(worker['tag'])
    old = state['claims'].get(key)
    if not command(obs, state, out, worker, 'gather', target(resource), False):
        return False
    if old and key in loads.get(str(old['target']), []):
        loads[str(old['target'])].remove(key)
    loads[str(resource['tag'])].append(key)
    state['claims'][key] = {'target': resource['tag'], 'at': state['now'],
        'progress_at': state['now'], 'anchor': position(worker), 'confirmed': False,
        'last_seen': state['now'], 'best_distance': square_root(distance2(worker, resource))}
    if resource['unit_type'] == 88:
        state['gas_transfers'][str(resource['tag'])] = {'worker': worker['tag'], 'at': state['now'],
            'aggregate_before': resource['assigned_harvesters'], 'best_distance': square_root(distance2(worker, resource)),
            'progress_at': state['now']}
    return True


def transfer_to_new_mining_base(obs, state, out, minerals, loads, transferred):
    if state['now'] < state['next_transfer'] or state['home_quiet'] < 15:
        return transferred
    builders = [w['tag'] for w in units(obs, 104) if state['roles'].get(str(w['tag'])) == 'builder']
    for base in state['bases']:
        if not base['resource_capable'] or not base['safe']:
            continue
        claims_here = sum(len(loads.get(str(tag), [])) for tag in base['patches'])
        if claims_here >= 8:
            continue
        targets = [p for p in minerals if p['tag'] in base['patches'] and len(loads[str(p['tag'])]) < 2]
        donors = [w for w in units(obs, 104) if w['tag'] not in builders and available_actor(state, w)
                  and state['roles'].get(str(w['tag'])) == 'miner' and distance2(w, base) > 225
                  and not any(o['ability_id'] in [1184, 3667] for o in w['orders'])
                  and state['claims'].get(str(w['tag']), {}).get('target') not in base['patches']]
        for worker in sorted(donors, key=lambda w: (distance2(w, base), w['tag'])):
            if transferred >= 4 or claims_here >= 8 or not targets:
                break
            claim = state['claims'].get(str(worker['tag']))
            source_base = nearest([b for b in state['bases'] if claim and claim['target'] in b['patches']], worker)
            if source_base and sum(len(loads.get(str(tag), [])) for tag in source_base['patches']) <= 8:
                continue
            if claim and claim['target'] in [g['tag'] for g in operating_extractors(obs, state)]:
                continue
            patch = min(targets, key=lambda p: (len(loads[str(p['tag'])]), distance2(worker, p), p['tag']))
            if not safe(state, toward(obs, worker, patch, min(8, square_root(distance2(worker, patch))), 0), 14):
                continue
            if assign_harvester(obs, state, out, worker, patch, loads):
                transferred += 1
                claims_here += 1
                targets = [p for p in targets if len(loads[str(p['tag'])]) < 2]
    return transferred


def production_actor(obs, state, typ):
    types = {126: TOWNS, 100: [86], 101: [100], 688: [110], 129: [106]}.get(typ, [151])
    actors = [u for u in ready(obs, types) if available_actor(state, u) and not u['orders'] and not is_morphing(u, state)]
    if typ in [100, 101, 129, 688]:
        actors = [u for u in actors if safe(state, u, 15)]
    if typ in [129, 688]:
        actors = [u for u in actors if health(u) >= 0.8]
    if typ == 688:
        actors = [u for u in actors if elective_morph_actor(obs,state,u)]
    return actors[0] if actors else None


def fund_production(obs, state, out, typ, purpose):
    actor = production_actor(obs, state, typ)
    cost = production_cost(obs, typ)
    blocked = 'missing_completed_prerequisite' if not prerequisites(obs, typ) else 'no_idle_producer' if not actor else 'actual_supply' if state['ledger']['supply'] < cost[2] else None
    if blocked:
        state['blockers'][purpose] = blocked
        state['obligation_queue'].append({'purpose': purpose, 'blocked_reason': blocked})
        return False
    owned = state['ledger']['reservation'] in [None, purpose]
    if produce(obs, state, out, typ, owned):
        if state['ledger']['reservation'] == purpose:
            release_reservation(state)
        return True
    if reserve_item(state, purpose, cost[0], cost[1]):
        state['obligation']['producer'] = actor['tag']
        state['ledger']['reserved_supply'] = cost[2]
    return False


def base_queen_coverage(obs, state):
    towns = operational_townhalls(obs, state)
    imminent = [u for u in units(obs, 86) if u['build_progress'] < 1 and u['build_progress'] >= 0.72
                and u['tag'] not in [b['tag'] for b in towns] and safe(state, u, 20)]
    return len(towns) + len(imminent)


def growth_expansion_due(obs, state):
    workers = effective_workers(obs, state, True)
    if allin_active(state) or state['home_quiet'] < 15:
        return False
    if state['usable_bases'] < 3:
        if state['home_quiet'] < 20:
            return False
        if allin_released_burst(obs, state) and state['usable_bases'] == 2:
            # C04/A01-release: third base at 34 workers with the roach defense still standing.
            return workers >= 34 and count(obs, state, 110) >= 8
        return standard_third_base_due(obs, state, workers)
    army = combat_supply(ready(obs, MOBILE))
    if state['usable_bases'] < 4:
        # C06: fourth base at 55 workers and 70 army supply (parent 60 / 90).
        return state['home_quiet'] >= 20 and workers >= 55 and army >= 70
    # C06/E05: continuous expansion to five and six mining bases.
    timed = state['mining_bases'] < 5 and state['now'] >= 780 and workers >= 55 and obs['minerals'] >= 500
    maxed = obs['supply_used'] >= 180 and obs['minerals'] >= 800 and state['mining_bases'] < 6
    return timed or maxed


def standard_third_base_due(obs, state, workers):
    """C05/E04/ST3: third base at >= 30 workers, >= 4 ready roaches, >= 2 ready Queens, a ready natural
    (two usable bases), home quiet >= 20 s (checked by the caller) and no remembered enemy army of >= 6 supply
    within 40 of our townhalls in the last 30 s. Replaces gen3's Hydralisk Den / 8-roach gate."""
    if state['usable_bases'] < 2 or state['early_pressure']:
        return False
    if workers < 30 or len(ready(obs, [110])) < 4 or len(ready(obs, [126])) < 2:
        return False
    return remembered_enemy_army_near_bases(obs, state, 40, 30) < 6


def remembered_enemy_army_near_bases(obs, state, radius, seconds):
    """Army supply of distinct remembered enemy mobile units seen <= seconds ago within radius of an own townhall."""
    now = state['now']
    towns = [u for u in obs['own_units'] if u['unit_type'] in TOWNS and u['tag'] > 0]
    rows = [e for e in state['enemy_mobile'].values() if now - e['seen'] <= seconds and weight(e) > 0
            and any(distance2(e, b) <= radius * radius for b in towns)]
    return enemy_army_supply(rows)


def resource_bases_in_flight(obs, state):
    """Number of unfinished resource Hatcheries plus submitted resource-base builds (macro hatcheries excluded)."""
    served = [tag for b in state['bases'] if b['resource_capable'] for tag in b['patches']]
    macro = [r.get('tag') for r in state['builds'].values() if r.get('macro')]
    found = []
    for unit in units(obs, 86):
        if unit['build_progress'] >= 1 or unit['tag'] in macro:
            continue
        patches = [r for r in state['resources'].values() if r['minerals'] > 0 and r['tag'] not in served and distance2(r, unit) <= 100]
        if len(patches) >= 4:
            found.append(unit['tag'])
    submitted = sum(rec['type'] == 86 and rec.get('resource') and rec['status'] in ['submitted', 'ordered', 'placeholder_or_pending']
                    for rec in state['builds'].values())
    return len(found) + submitted


def expansion_slots_full(obs, state):
    """C06/E05: one resource base in flight, two when the bank is >= 2000 minerals."""
    allowed = 2 if obs['minerals'] >= 2000 and state['usable_bases'] >= 3 else 1
    return resource_bases_in_flight(obs, state) >= allowed


def first_hydra_support(obs, state, out):
    if not tech(obs, 91) or count(obs, state, 110) < 4:
        return
    if count(obs, state, 107) >= 2 and not state['air']:
        row = UPGRADES[0]
        if research_eligible(obs, state, row):
            reserve_item(state, 'upgrade_2', row[3], row[4])
            tech_and_research(obs, state, out, None)
            if state['ledger']['reservation'] == 'upgrade_2':
                return
    if growth_expansion_due(obs, state) and effective_workers(obs, state, True) >= 40 and not state['air']:
        return
    for larva in units(obs, 151):
        if count(obs, state, 107) >= 6:
            break
        if not fund_production(obs, state, out, 107, 'first_six_hydras'):
            break


def emergency_defense(obs, state, out):
    if not state['home_recall'] and not state['home_damage']:
        return
    if state['home_force']['ground'] <= 0:
        return
    if state['ledger']['reservation'] not in [None, 'supply']:
        state['obligation_history'].append({'purpose': state['ledger']['reservation'], 'released_at': state['now'], 'release_reason': 'observed_home_defense_shortfall'})
        release_reservation(state)
    typ = 110 if tech(obs, 97) else 105 if tech(obs, 89) else None
    goal = 8 if typ == 110 else 12
    for larva in units(obs, 151):
        if typ is None or count(obs, state, typ) >= goal or not fund_production(obs, state, out, typ, 'emergency_ground'):
            break


def record_information_fact(state, row):
    info = state['information']
    typ = row['unit_type']
    seen = row['seen']
    if typ in [89, 97, 126, 110]:
        info['basic_at'] = max(info['basic_at'], seen)
    if typ in [100, 101, 91, 92, 94, 102, 107, 108, 112, 114, 109, 111, 499, 502, 503, 688, 687]:
        info['advanced_at'] = max(info['advanced_at'], seen)
    if typ in [92, 102] or row['is_flying'] and weight(row) > 0:
        info['air_capability_at'] = max(info['air_capability_at'], seen)
    if typ in [108, 114]:
        info['air_observed_at'] = max(info['air_observed_at'], seen)
        info['air_to_ground_at'] = max(info['air_to_ground_at'], seen)
        if state['now'] - seen <= 120:
            state.update(air=True, air_at=max(state['air_at'], seen))
    if typ == 112:
        info['air_to_air_at'] = max(info['air_to_air_at'], seen)
    if not row['is_flying'] and not row['is_structure'] and weight(row) > 0:
        info['ground_at'] = max(info['ground_at'], seen)


def local_air_insurance(obs, state, base):
    hydras = [u for u in ready(obs, [107]) if distance2(u, base) <= 400 and str(u['tag']) not in state['injured']]
    return state['air'] or detection_needed(state) or state.get('unknown_insurance') and len(hydras) < 6


def connected_group(rows, seed):
    group = [seed] if seed else []
    tags = [u['tag'] for u in group]
    for step in range(len(rows)):
        added = [u for u in rows if u['tag'] not in tags and any(distance2(u, v) <= 64 for v in group)]
        if not added:
            break
        group.extend(added)
        tags.extend([u['tag'] for u in added])
    return group


def encounter_geometry(obs, state, core):
    objective = state['objective']['point']
    ground = [u for u in core if not u['is_flying'] and not is_morphing(u,state)]
    loc = occupied_anchor(ground, state['rally'])
    screen = [u for u in ground if u['unit_type'] in [110,688,105]] or ground
    front = sorted(screen, key=lambda u: (distance2(u,objective),u['tag']))[:3]
    leading = front[0] if front else nearest(ground, objective)
    contact = toward(obs, leading or loc, objective, min(8,square_root(distance2(leading or loc,objective))),0)
    nearby_hostiles = [e for e in encounter_enemies(obs,state,leading or loc) if potential_harm(e, {'is_flying':False})]
    if nearby_hostiles:
        contact = position(nearest(nearby_hostiles,leading or loc))
    connected = connected_group(ground,leading)
    allies = [u for u in connected if distance2(u,contact)<=196 and str(u['tag']) not in state['injured']]
    if nearby(state['bases'],contact,14):
        allies.extend(nearby(ready(obs,[126,98,99]),contact,14))
    geometry = ground + [contact]
    visible = [e for e in obs['enemy_units'] if any(distance2(e,p)<=196 for p in geometry)]
    tags = [e['tag'] for e in visible]
    recent = [e for e in list(state['enemy_mobile'].values())+list(state['enemy_buildings'].values())
              if state['now']-e['seen']<=10 and e['tag'] not in tags and any(distance2(e,p)<=196 for p in geometry)]
    reconcile_combat_caution(obs, state, allies, visible+recent)
    assessment = assess_force(state, allies, visible+recent)
    support = [u for u in ground if u['unit_type'] in [107,688] and u != leading]
    local_support = nearby(support,leading,14) if leading else []
    support = local_support or sorted(support,key=lambda u:distance2(u,leading or loc))[:3]
    support_anchor = occupied_anchor(support,loc)
    flyers = [u for u in ready(obs,[129,112]) if state['roles'].get(str(u['tag'])) not in ['scout','injured']]
    flyer_threats = [e for e in obs['enemy_units'] if any(potential_harm(e,u) and distance2(e,u)<=196 for u in flyers)]
    # Flying support can disengage independently; its escorts never inflate the ground allocation.
    flying_score = assess_force(state, flyers,flyer_threats)
    assessment.update(front_tags=[u['tag'] for u in front], support_center=support_anchor, occupied_anchor=loc,
        rear=position(max(ground,key=lambda u:distance2(u,objective))) if ground else loc,
        contact_point=contact, ally_tags=[u['tag'] for u in allies],
        visible_enemy_tags=[e['tag'] for e in visible if e['tag'] in assessment['relevant_enemy_tags']],
        uncertain_enemy_tags=[e['tag'] for e in recent if e['tag'] in assessment['relevant_enemy_tags']],
        support_gap=square_root(distance2(leading,support_anchor)) if leading and support else 0,
        flying_support=flying_score, flying_threat_tags=[e['tag'] for e in flyer_threats],
        detector_distances=[{'tag':u['tag'],'distance':square_root(distance2(u,contact))} for u in ready(obs,[129])])
    return assessment


def cohort_health_evidence(obs, state, core):
    now = state['now']
    samples = [s for s in state['core_samples'] if now-s['at']<=5 and 'typed_health' in s]
    old = samples[0]['typed_health'] if samples else {}
    tags = [u['tag'] for u in core]
    current = {str(u['tag']): {'health':u['health'],'max':u['health_max'],'type':u['unit_type']}
               for u in obs['own_units'] if u['tag'] in tags or str(u['tag']) in old}
    common = [k for k in old if k in current and old[k]['type']==current[k]['type'] and old[k]['max']==current[k]['max']
              and samples and now-samples[-1]['at']<=2 and all(k in s['typed_health'] and s['typed_health'][k]['type']==old[k]['type'] and s['typed_health'][k]['max']==old[k]['max'] for s in samples)]
    initial = sum(old[k]['health'] for k in common)
    lost = sum(max(0,old[k]['health']-current[k]['health']) for k in common)
    previous = state.get('last_core_tags',[])
    state['cohort_health']={'same_tag_hp_loss_fraction':lost/max(1,initial), 'stable_type_tags':common,
        'unavailable_tags_not_confirmed_dead':[t for t in previous if not own_unit(obs,t)],
        'role_or_injury_removed':[t for t in previous if own_unit(obs,t) and t not in tags]}
    samples.append({'at':now,'typed_health':current})
    state['core_samples']=samples
    state['last_core_tags']=tags
    return lost/max(1,initial)


def supported_recon_floor(obs, state, core):
    core = [u for u in core if u['build_progress']>=1 and not is_morphing(u,state)]
    roaches = sum(u['unit_type']==110 for u in core)
    hydras = sum(u['unit_type']==107 for u in core)
    credit = ground_screen_credit(core)
    floor = credit>=12 and roaches>=8 or credit>=8 and hydras>=4 and roaches>=4
    floor = floor or state['air'] and credit>=6 and hydras>=6 and roaches>=4
    return combat_supply(core)>=24 and floor and (not state['air'] or hydras>=6)


def formation_key(state, destination, role):
    return objective_key(destination) + '_' + role + '_' + str(state['route_version']) + '_' + str(state['rally_version'])


def start_march_progress(state, core):
    objective = state['objective']['point']
    state['march_progress'] = {'objective_id': state['objective']['id'], 'version': state['route_version'],
        'objective': position(objective), 'at': state['now'], 'last_progress': state['now'],
        'best_by_tag': {str(u['tag']): square_root(distance2(u, objective)) for u in core},
        'best_waypoint_distance': square_root(distance2(center(core, state['rally']), objective)),
        'candidate_at': None, 'candidate_samples': 0, 'recovery_stage': 0,
        'recovery_at': None, 'cursor': state['route_cursor'], 'reason': 'objective_initialized'}


def update_march_progress(state, core):
    record = state['march_progress']
    if not record or record['objective_id'] != state['objective']['id'] or record['version'] != state['route_version']:
        start_march_progress(state, core)
        record = state['march_progress']
    objective = record['objective']
    common = [u for u in core if str(u['tag']) in record['best_by_tag']]
    improvement = sorted([record['best_by_tag'][str(u['tag'])] - square_root(distance2(u, objective)) for u in common])
    median = improvement[len(improvement) // 2] if improvement else 0
    # A changing membership cannot move this baseline: compare the same tags.
    if median >= 2 and combat_supply(common) >= 0.65 * max(1, combat_supply(core)):
        record['candidate_samples'] += 1
        if record['candidate_at'] is None:
            record['candidate_at'] = state['now']
        if record['candidate_samples'] >= 2 and state['now'] > record['candidate_at']:
            for unit in common:
                key = str(unit['tag'])
                record['best_by_tag'][key] = min(record['best_by_tag'][key], square_root(distance2(unit, objective)))
            record.update(last_progress=state['now'], candidate_at=None, candidate_samples=0,
                          recovery_stage=0, recovery_at=None, reason='sustained_common_tag_objective_gain')
            state['offense']['last_effect'] = state['now']
    else:
        record.update(candidate_samples=0, candidate_at=None)
    for unit in core:
        record['best_by_tag'].setdefault(str(unit['tag']), square_root(distance2(unit, objective)))
    record['median_improvement'] = median
    record['observed_common_supply'] = combat_supply(common)


def recover_cohesion(obs, state, core):
    assessment=state['encounter']
    threats=assessment['enemy_total']>0
    if not threats:
        state['cohesion_episode']=None
        state['cohesion_bad_since']=None
        return False
    bad=not assessment['favorable'] or assessment['support_gap']>10
    episode=state.get('contact_rendezvous')
    if not episode and bad:
        support=[u for u in core if u['tag'] in assessment['ally_tags'] and health(u)>=0.7]
        if not support:
            support=[u for u in core if u['unit_type']==107 and safe(state,u,8)]
        anchor=occupied_anchor(support,assessment['occupied_anchor'])
        episode={'at':state['hold_since'] if state.get('hold_since') is not None else state['now'],
                 'point':anchor,'clear_since':None,'reason':'relevant_contact_support'}
        state['contact_rendezvous']=episode
    if not episode:
        return False
    if assessment['favorable'] and assessment['support_gap']<=8:
        if episode.get('clear_since') is None:
            episode['clear_since']=state['now']
        if state['now']-episode['clear_since']>=3:
            state['contact_rendezvous']=None
            return False
    else:
        episode['clear_since']=None
    if state['now']-episode['at']>=8:
        if assessment['favorable']:
            choose_navigation_alternative(obs,state,core,'contact_angle_timeout',assessment['contact_point'])
            state['contact_rendezvous']=None
            return False
        begin_retreat(obs,state,'dangerous_contact_support_expired',assessment['air']>0)
        return True
    enter_mode(state,'contact_rendezvous','relevant_contact_support')
    return True


def air_support_rendezvous(obs, state, core):
    assessment=state['encounter']
    hydras=[u for u in core if u['unit_type']==107 and health(u)>=0.7]
    if assessment['air']>0 and assessment['air_ratio']<0.85:
        begin_retreat(obs,state,'ground_exposed_to_air_target_without_cover',True)
        return True
    rendezvous=state['air_rendezvous']
    if rendezvous:
        if len(hydras)>=6 and assessment['air_ratio']>=1.2:
            state['air_rendezvous']=None
            return False
        if state['now']-rendezvous['at']>=20:
            state['air_rendezvous']=None
            if assessment['enemy_total']>0 and not assessment['favorable']:
                begin_retreat(obs,state,'dangerous_air_support_timeout',True)
                return True
            choose_navigation_alternative(obs,state,core,'safe_air_support_timeout',state['objective']['point'])
            return False
        state['reason']='air_support_rendezvous'
        return True
    if not state['air'] or len(hydras)>=6 or state['now']-state['information']['air_to_ground_at']>30:
        return False
    if state['air_support_waited_at']>=state['information']['air_to_ground_at']:
        return False
    loc=occupied_anchor(core,state['rally'])
    points=[p for p in state['safe_army_points'] if 64<=distance2(p,loc)<=225 and safe(state,p,14)]
    goal=position(nearest(points,loc)) if points else loc
    state['air_rendezvous']={'at':state['now'],'point':goal,'objective_id':state['objective']['id'],'reason':'recent_ground_attacking_air'}
    state['air_support_waited_at']=state['information']['air_to_ground_at']
    state['reason']='air_support_rendezvous'
    return True


def monotonic_reinforcement_route(obs, state, source, destination):
    route = []
    best = square_root(distance2(source, destination))
    previous = source
    for row in sorted(state['safe_army_points'], key=lambda p: p['at']):
        distance = square_root(distance2(row, destination))
        if distance < best - 3 and distance2(previous, row) >= 16 and safe(state, row, 14):
            route.append(position(row))
            best = distance
            previous = row
    if not route or distance2(route[-1], destination) >= 9:
        route.append(position(destination))
    return route


def create_reinforcement_wave(obs, state, members, destination, purpose):
    state['wave_serial'] += 1
    identity = 'wave_' + str(state['wave_serial'])
    source = center(members, state['rally'])
    route = monotonic_reinforcement_route(obs, state, source, destination)
    state['waves'][identity] = {'id': identity, 'tags': [u['tag'] for u in members],
        'route_version': state['route_version'], 'route': route, 'cursor': 0,
        'destination': position(destination), 'destination_at': state['now'],
        'objective_id': state['objective']['id'], 'at': state['now'], 'purpose': purpose,
        'departed_at': None, 'status': 'travel', 'tail_since': None,
        'members': {str(u['tag']): {'cursor': 0, 'best_distance': square_root(distance2(u, route[0])),
            'progress_at': state['now'], 'detour': None, 'detour_at': None,
            'status': 'travel', 'source': position(u), 'segment': None} for u in members}}
    for unit in members:
        history = state['reinforcement_history'].setdefault(str(unit['tag']), {'first_observed': state['now']})
        history.update(wave=identity, dispatched_at=state['now'], source=position(unit), previous_main=unit['tag'] in state.get('last_core_tags', []))
    return identity


def refresh_wave_destination(obs, state, wave, destination):
    # A retreat is an event, not progress on every tick spent in that mode.
    retreat_epoch = state['mode_at'] if state['mode'] == 'retreat' else None
    entered_retreat = retreat_epoch is not None and wave.get('retreat_epoch') != retreat_epoch
    route_changed = wave['objective_id'] != state['objective']['id'] or wave['route_version'] != state['route_version']
    endpoint_changed = distance2(wave['destination'], destination) >= 36
    redirect = route_changed or entered_retreat or state['mode'] == 'retreat' and endpoint_changed
    if not redirect and state['now'] - wave['destination_at'] < 10:
        return
    wave['destination_at'] = state['now']
    wave['retreat_epoch'] = retreat_epoch
    if not redirect and not endpoint_changed:
        return
    # Do not append duplicates, including a new route epoch with the same goal.
    old_length = len(wave['route'])
    if distance2(wave['route'][-1], destination) >= 1:
        wave['route'].append(position(destination))
    destination_cursor = len(wave['route']) - 1
    if redirect:
        for key, member in wave['members'].items():
            if member['status'] != 'travel':
                continue
            actor = own_unit(obs, int(key))
            old_goal = wave['route'][min(member['cursor'], old_length - 1)]
            member['last_redirect'] = {'at': state['now'], 'from_cursor': member['cursor'],
                'to_cursor': destination_cursor, 'reason': 'retreat' if retreat_epoch is not None else 'main_route_changed'}
            # A skipped prefix is not recorded as physically visited. Changing
            # goals rebaselines distance, never fabricates physical progress.
            if distance2(old_goal, destination) >= 1:
                member.update(segment=None, detour=None,
                    best_distance=square_root(distance2(actor, destination)) if actor else 999999)
            member['cursor'] = destination_cursor
        wave['cursor'] = destination_cursor
    wave.update(destination=position(destination), objective_id=state['objective']['id'], route_version=state['route_version'])


def begin_wave_recovery(obs, state, member, unit, reason):
    others = [u for u in ready(obs, MOBILE) if u['tag'] in state['core'] and u['tag'] != unit['tag']
              and 144 <= distance2(u, unit) <= 900 and safe(state, u, 14)]
    endpoint = position(nearest(others, unit)) if others else safe_home_point(obs, state, unit)
    member.update(status='recover', recovery_point=endpoint, recovery_at=state['now'],
        recovery_reason=reason, recovery_source=position(unit),
        recovery_best_distance=square_root(distance2(unit, endpoint)),
        recovery_progress_at=state['now'], recovery_detour=None,
        recovery_detour_at=None, recovery_attempts=0)
    # Already at a real safe base/support is a separate reconciliation outcome;
    # it is never reported as travel or arrival at a newly invented point.
    reconcile_local_recovery(obs, state, member, unit)


def recovery_destination(obs, state, member, unit):
    # recovery_point remains the safety endpoint; detours cannot replace it.
    now = state['now']
    endpoint = member['recovery_point']
    distance = square_root(distance2(unit, endpoint))
    member.setdefault('recovery_source', position(unit))
    member.setdefault('recovery_best_distance', distance)
    member.setdefault('recovery_progress_at', member.get('recovery_at', now))
    member.setdefault('recovery_detour', None)
    member.setdefault('recovery_detour_at', None)
    member.setdefault('recovery_attempts', 0)
    if member['status'] == 'gathered' or reconcile_local_recovery(obs, state, member, unit):
        return None
    original_distance = square_root(distance2(member['recovery_source'], endpoint))
    # A marginally-outside unit must actually approach. A long route retains
    # the ten-unit collision-tolerant arrival envelope used by AZ3R-002.
    arrival_radius = min(10, max(3, original_distance - 2))
    physical_gain = original_distance - distance >= 2
    if original_distance > 10 and distance <= arrival_radius and physical_gain and safe(state, endpoint, 14) and safe(state, unit, 14):
        member.update(status='gathered', recovery_arrived_at=now,
            recovery_arrival_point=position(unit), recovery_detour=None,
            recovery_completion='observed_safe_endpoint_arrival')
        return None
    if not safe(state, endpoint, 14):
        alternative = safe_home_point(obs, state, unit)
        if safe(state, alternative, 14) and distance2(alternative, endpoint) >= 36:
            member.update(recovery_point=alternative, recovery_best_distance=square_root(distance2(unit, alternative)),
                recovery_detour=None, recovery_detour_at=None, recovery_redirect_at=now, recovery_source=position(unit))
            endpoint = alternative
            distance = square_root(distance2(unit, endpoint))
            if reconcile_local_recovery(obs, state, member, unit):
                return None
    if distance <= member['recovery_best_distance'] - 2:
        member.update(recovery_best_distance=distance, recovery_progress_at=now)
    detour = member['recovery_detour']
    if detour is not None:
        if distance2(unit, detour) <= 9 or now - member['recovery_detour_at'] >= 12:
            member['recovery_detour'] = None
            member['recovery_retry_at'] = now + 12
            member['recovery_route_status'] = 'retry_safe_endpoint'
        else:
            return detour
    retry_at = member.get('recovery_retry_at', member['recovery_progress_at'] + 12)
    if now - member['recovery_progress_at'] >= 12 and now >= retry_at:
        side = 6 if member['recovery_attempts'] % 2 == 0 else -6
        # Coincident points have no direction; choose an explicit lateral probe.
        detour = toward(obs, unit, endpoint, 0, side) if distance > 0.1 else point(obs, unit['x'] + side, unit['y'])
        member.update(recovery_detour=detour, recovery_detour_at=now,
            recovery_attempts=member['recovery_attempts'] + 1, recovery_route_status='fixed_detour_still_owned')
        return detour
    return endpoint


def wave_member_destination(obs, state, wave, unit):
    member = wave['members'][str(unit['tag'])]
    now = state['now']
    if member['status'] == 'recover':
        return recovery_destination(obs, state, member, unit)
    if member['status'] == 'gathered':
        return None
    route = wave['route']
    for step in range(len(route)):
        cursor = min(member['cursor'], len(route) - 1)
        goal = route[cursor]
        if distance2(unit, goal) > 16 or cursor == len(route) - 1:
            break
        member.setdefault('visited_cursors', []).append(cursor)
        member.update(cursor=cursor + 1, best_distance=999999, progress_at=now, segment=None, detour=None, detour_at=None)
    goal = route[min(member['cursor'], len(route) - 1)]
    distance = square_root(distance2(unit, goal))
    if distance <= member['best_distance'] - 2:
        member.update(best_distance=distance, progress_at=now)
    if member['detour']:
        if distance2(unit, member['detour']) <= 9:
            member.update(detour=None, segment=None)
        elif now - member['detour_at'] >= 12:
            begin_wave_recovery(obs, state, member, unit, 'second_no_progress_interval')
            return member['recovery_point']
        else:
            return member['detour']
    if now - member['progress_at'] >= 12:
        if member['detour_at'] is not None:
            begin_wave_recovery(obs, state, member, unit, 'no_forward_gain_after_detour')
            return member['recovery_point']
        member.update(detour=toward(obs, unit, goal, 0, 6), detour_at=now)
        return member['detour']
    # The engine navigates toward the shared physically visited waypoint.
    member['segment'] = position(goal)
    return goal


def ranged_spacing_control(obs, state, out, unit, enemies, core):
    if unit['unit_type'] not in [107, 688]:
        return False
    melee = [e for e in nearby(enemies, unit, 2) if e['unit_type'] in [105, 9, 109]]
    screen = [u for u in nearby(core, unit, 8) if u['unit_type'] == 110 and health(u) >= 0.5]
    key = str(unit['tag'])
    previous = state.setdefault('spacing_steps', {}).get(key, -999)
    if melee and screen and state['now'] - previous >= 4:
        goal = toward(obs, unit, center(melee, unit), -3, 0)
        if safe(state, goal, 2) and nearby(screen, goal, 6):
            if command(obs, state, out, unit, 'move', goal, False):
                state['spacing_steps'][key] = state['now']
                return True
    if state['mode'] == 'engage' and screen and enemies and state['now'] - previous >= 4:
        threats = [e for e in enemies if potential_harm(e,unit)]
        enemy = nearest(threats,unit)
        front = nearest(screen,enemy) if enemy else None
        if front and square_root(distance2(unit,enemy)) + 3 < square_root(distance2(front,enemy)):
            goal = toward(obs,front,enemy,-3,0)
            if safe(state,goal,2) and command(obs,state,out,unit,'move',goal,False):
                state['spacing_steps'][key] = state['now']
                return True
    return False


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


def annotate_spend_obligation(obs, state):
    obligation = state.get('obligation')
    if not obligation or state['ledger']['reservation'] != obligation['purpose']:
        return
    if obligation['producer'] is None:
        purpose = obligation['purpose']
        actor = None
        if purpose.startswith('upgrade_'):
            rows = [r for r in UPGRADES if r[0] == int(purpose.split('_')[-1])]
            if rows:
                actors = research_producers(obs, state, rows[0])
                actor = actors[0] if actors else None
        elif purpose.startswith('tech_') and int(purpose.split('_')[-1]) in [100, 101, 129]:
            actor = production_actor(obs, state, int(purpose.split('_')[-1]))
        elif purpose in ['natural', 'resource_expansion', 'critical_minerals'] and state['expansion_trip']:
            actor = own_unit(obs, state['expansion_trip']['worker'])
        else:
            workers = construction_workers(obs, state)
            actor = workers[0] if workers else None
        obligation['producer'] = actor['tag'] if actor else None
        if actor is None:
            obligation['blocked_reason'] = 'producer_no_longer_actionable'
            state['obligation_history'].append(dict(obligation, released_at=state['now'], release_reason=obligation['blocked_reason']))
            state['ledger'].update(reservation=None, reserved_minerals=0, reserved_gas=0, reserved_supply=0)
            state['obligation'] = None


def worker_line_point(obs, state, base):
    """Mineral-line proxy: midpoint between the townhall and the centre of its remembered patches."""
    patches = [state['resources'][str(tag)] for tag in base['patches'] if str(tag) in state['resources']]
    if not patches:
        return position(base)
    middle = center(patches, base)
    return {'kind': 'point', 'x': (base['x'] + middle['x']) / 2, 'y': (base['y'] + middle['y']) / 2}


def worker_threat_assessment(obs, state):
    """gen5 C04/M-WORKER classification per resource base (state['bases']) of visible ground-harming enemies
    within 10 of the mineral line: None, 'lings_only' (<= 8 Zerglings, no Banelings), 'baneling', 'heavy'
    (>= 6 army supply with an unfavorable local force) or 'light'. Also records whether a defender group
    (own combat unit or Queen) is within 25 and which drones there lost health in the last 2 s. Per tick only."""
    ground = {'is_flying': False}
    defenders = ready(obs, list(MOBILE) + [126])
    drones = units(obs, 104)
    hurt = state['worker_damage']
    rows = {}
    for base in state['bases']:
        line = worker_line_point(obs, state, base)
        threats = [e for e in obs['enemy_units'] if weight(e) > 0 and potential_harm(e, ground) and distance2(e, line) <= 100]
        local_drones = [w for w in drones if distance2(w, line) <= 144]
        kind = None
        if threats:
            if any(e['unit_type'] == 9 for e in threats):
                kind = 'baneling'
            elif all(e['unit_type'] == 105 for e in threats) and len(threats) <= 8:
                kind = 'lings_only'
            else:
                allies = nearby(ready(obs, list(MOBILE) + [126, 98]), line, 12) + local_drones + nearby(ready(obs, TOWNS), line, 12)
                unfavorable = not score_force(allies, threats, 1.0)['favorable']
                kind = 'heavy' if enemy_army_supply(threats) >= 6 and unfavorable else 'light'
        rows[str(base['tag'])] = {'base': base, 'line': line, 'kind': kind, 'threats': threats,
                                  'defended': any(distance2(u, line) <= 625 for u in defenders),
                                  'hurt': [w['tag'] for w in local_drones if state['now'] - hurt.get(str(w['tag']), -999) <= 2],
                                  'drones': [w['tag'] for w in local_drones]}
    return rows


def record_worker_damage(obs, state):
    """C04: own drone tag -> last health-loss time from this tick's damage events (2 s window, alive tags)."""
    now = state['now']
    for event in state['damage_events']:
        if 'loss' in event and event['unit_type'] in WORKERS:
            state['worker_damage'][str(event['tag'])] = now
    alive = [str(w['tag']) for w in units(obs, 104)]
    for key, at in list(state['worker_damage'].items()):
        if now - at > 2 or key not in alive:
            state['worker_damage'].pop(key)


def emergency_worker_surround(obs, state, out, threats):
    """gen5 C04/M-WORKER (extends the gen4 surround): Zerglings only (<= 8, no Banelings) hitting drones at a
    base with no own combat unit or Queen within 25 -> 2 healthy drones (health >= 0.7) per ling, at most 12,
    attack the nearest ling. Defenders return to mining (claim dropped so harvest re-gathers) after 10 s or when
    the lings are gone. state['worker_defense'] own tag -> {at, base}."""
    now = state['now']
    for key, rec in list(state['worker_defense'].items()):
        info = threats.get(rec['base'])
        worker = own_unit(obs, int(key))
        lings = info['threats'] if info and info['kind'] == 'lings_only' else []
        if not worker or now - rec['at'] >= 10 or not lings:
            state['worker_defense'].pop(key)
            state['claims'].pop(key, None)
            if worker:
                release_worker_to_mining(obs, state, out, worker)
            continue
        if available_actor(state, worker) and not any(t in [e['tag'] for e in lings] for t in order_tags(worker)):
            command(obs, state, out, worker, 'attack', target(nearest(lings, worker)), False)
    for base_key, info in threats.items():
        if info['kind'] != 'lings_only' or info['defended'] or not info['hurt'] or not operational_townhalls(obs, state):
            continue
        lings = info['threats']
        active = [k for k, r in state['worker_defense'].items() if r['base'] == base_key]
        wanted = min(12, 2 * len(lings)) - len(active)
        if wanted <= 0:
            continue
        candidates = [w for w in ready(obs, [104]) if w['tag'] in info['drones'] and str(w['tag']) not in state['worker_defense']
                      and state['roles'].get(str(w['tag'])) in ['miner', None] and health(w) >= 0.7 and available_actor(state, w)]
        candidates.sort(key=lambda w: (distance2(w, nearest(lings, w)), w['tag']))
        for worker in candidates[:wanted]:
            if command(obs, state, out, worker, 'attack', target(nearest(lings, worker)), False):
                state['worker_defense'][str(worker['tag'])] = {'at': now, 'base': base_key}
                state['roles'][str(worker['tag'])] = 'worker_defense'
        milestone(state, 'worker_surround_lings', {'lings': len(lings), 'base': base_key})


def worker_refuge_base(obs, state, loc, exclude):
    """C04: nearest other operational townhall with >= 4 patches that is safe(..., 15); None if none."""
    rows = [b for b in state['bases'] if b['tag'] != exclude and b['resource_capable'] and safe(state, b, 15)
            and next_row(operational_townhalls(obs, state), b['tag'])]
    return nearest(rows, loc)


def worker_evacuation_actions(obs, state, out, threats):
    """gen5 C04/M-WORKER transfers. Banelings or a heavy unfavorable threat at a mineral line start an episode
    when another safe townhall exists: that base's patches stop being valid and its drones gather at the
    destination's patches (gather, not move). Without a safe townhall only drones hurt in the last 2 s step away
    for 5 s, and only to a point >= 10 from every current threat; the rest keep mining. An episode ends after 3 s
    without a threat within 10 of the line and is re-evaluated after 20 s."""
    now = state['now']
    episodes = state['worker_evacuations']
    for base_key, info in threats.items():
        episode = episodes.get(base_key)
        serious = info['kind'] in ['baneling', 'heavy']
        if episode:
            if info['threats']:
                episode['clear_since'] = None
            elif episode['clear_since'] is None:
                episode['clear_since'] = now
            if episode['clear_since'] is not None and now - episode['clear_since'] >= 3 or now - episode['evaluated_at'] >= 20 and not serious:
                episodes.pop(base_key)
                continue
            if now - episode['evaluated_at'] >= 20:
                episode['evaluated_at'] = now
        elif serious:
            refuge = worker_refuge_base(obs, state, info['base'], info['base']['tag'])
            if refuge:
                episode = {'kind': info['kind'], 'started_at': now, 'evaluated_at': now, 'clear_since': None, 'destination': refuge['tag']}
                episodes[base_key] = episode
                milestone(state, 'worker_transfer_threat_' + info['kind'], {'base': info['base']['tag'], 'destination': refuge['tag']})
        if episode:
            worker_transfer_episode(obs, state, out, info, episode)
        elif serious:
            worker_damage_steps(obs, state, out, info)
    for key in list(episodes.keys()):
        if key not in threats:
            episodes.pop(key)


def worker_transfer_episode(obs, state, out, info, episode):
    """Gather the threatened base's drones at the destination base's least-loaded patches."""
    destination = next_row(state['bases'], episode['destination'])
    if not destination:
        return
    patches = [p for p in obs['neutral_units'] if p['mineral_contents'] > 0 and p['tag'] in destination['patches']]
    if not patches:
        return
    loads = {str(p['tag']): [k for k, c in state['claims'].items() if c['target'] == p['tag']] for p in patches}
    source_patches = info['base']['patches']
    for worker in ready(obs, [104]):
        key = str(worker['tag'])
        claim = state['claims'].get(key, {})
        at_base = claim.get('target') in source_patches or worker['tag'] in info['drones'] and claim.get('target') not in destination['patches']
        if not at_base or state['roles'].get(key) in ['builder', 'scout'] or key in state['worker_defense'] or not available_actor(state, worker):
            continue
        if any(o['ability_id'] in [1183, 3666] and (o.get('target') or {}).get('tag') in destination['patches'] for o in worker['orders']):
            continue
        patch = min(patches, key=lambda p: (len(loads[str(p['tag'])]), distance2(worker, p), p['tag']))
        if command(obs, state, out, worker, 'gather', target(patch), True):
            loads[str(patch['tag'])].append(key)
            state['claims'][key] = {'target': patch['tag'], 'at': state['now'], 'progress_at': state['now'],
                                    'anchor': position(worker), 'confirmed': False, 'last_seen': state['now'],
                                    'best_distance': square_root(distance2(worker, patch))}


def worker_damage_steps(obs, state, out, info):
    """No safe destination: only drones hurt in the last 2 s step away from the nearest threat for 5 s, to a
    point that is >= 10 from every current threat; otherwise they keep mining."""
    for tag in info['hurt']:
        worker = own_unit(obs, tag)
        key = str(tag)
        if not worker or key in state['worker_defense'] or state['worker_steps'].get(key, -999) > state['now'] or not available_actor(state, worker):
            continue
        threat = nearest(info['threats'], worker)
        gap = square_root(distance2(worker, threat))
        step = max(6, 11 - gap)
        goal = toward(obs, worker, threat, -step, 0)
        if any(distance2(goal, e) < 100 for e in obs['enemy_units'] if weight(e) > 0):
            continue
        if command(obs, state, out, worker, 'move', goal, True):
            state['worker_steps'][key] = state['now'] + 5


def attack_domains(unit):
    typ = unit['unit_type']
    if typ in [104, 45, 84, 105, 9, 110, 688, 109, 98, 114, 503, 289]:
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

def threat_envelope(unit):
    if unit['unit_type'] in [104, 45, 84, 105, 9, 109, 289]:
        return 3
    return 14 if unit['unit_type'] in [503, 114, 111, 499, 688] else 10

def damage_sources(obs, state, unit):
    current = [e for e in obs['enemy_units'] if potential_harm(e, unit)
               and distance2(e, unit) <= threat_envelope(e) * threat_envelope(e)]
    if current:
        return {'classification': 'plausible_visible', 'tags': [e['tag'] for e in current]}
    visible = [e['tag'] for e in obs['enemy_units']]
    recent = [e for e in state['enemy_previous'].values() if e['tag'] not in visible
              and 0 <= state['now'] - e['seen'] <= 2 and potential_harm(e, unit)
              and distance2(e, unit) <= (threat_envelope(e) + 4) * (threat_envelope(e) + 4)]
    return {'classification': 'plausible_recent' if recent else 'unexplained', 'tags': [e['tag'] for e in recent]}

def relevant_enemy_value(enemy, allies):
    exposed = [a for a in allies if potential_harm(enemy, a) and distance2(enemy, a) <= 196]
    if enemy['unit_type'] in WORKERS:
        return 0.25 * max(0.25, health(enemy)) if any(distance2(enemy, a) <= 9 for a in exposed) else 0
    return weight(enemy) if exposed else 0

def occupied_anchor(rows, fallback):
    return position(min(rows, key=lambda u: (sum(distance2(u,v) for v in rows),u['tag']))) if rows else position(fallback)

def ground_screen_credit(core):
    roaches = sum(u['unit_type']==110 for u in core)
    ravagers = sum(u['unit_type']==688 for u in core)
    return roaches + min(ravagers, int(roaches//2))

def elective_morph_actor(obs, state, unit):
    role = state['roles'].get(str(unit['tag']))
    if role in ['home','scout','escort','injured','raid'] or is_morphing(unit,state) or health(unit)<0.8 or not safe(state,unit,15):
        return False
    if unit['tag'] in state['core'] and state['mode'] not in ['assemble','regroup']:
        return False
    if len([u for u in ready(obs,[110]) if not is_morphing(u,state)]) <= (6 if state['air'] else 12):
        return False
    if unit['tag'] in state['core']:
        remainder=[u for u in main_eligible(obs,state) if u['tag'] in state['core'] and u['tag']!=unit['tag']]
        return supported_recon_floor(obs,state,remainder) and home_cover(obs,state)
    return True

def reconcile_morph_roles(obs, state):
    for unit in obs['own_units']:
        key=str(unit['tag'])
        lineage=state['morph_lineage'].get(key)
        if unit['unit_type'] in [110,687] and is_morphing(unit,state):
            if not lineage or lineage.get('status')=='complete':
                lineage={'source_type':110,'source_role':state['roles'].get(key,'reinforcement'),
                    'was_core':unit['tag'] in state['core'],'at':state['now'],'status':'morphing'}
                state['morph_lineage'][key]=lineage
            state['roles'][key]='morph'
        elif lineage and lineage['status']=='morphing' and unit['unit_type']==688 and unit['build_progress']>=1:
            lineage.update(status='complete',completed_at=state['now'])
            anchors=[u for u in ready(obs,MOBILE) if u['tag'] in state['core'] and u['tag']!=unit['tag']]
            local=bool(nearby(anchors,unit,12))
            state['roles'][key]='main' if lineage['was_core'] and local else 'reinforcement'
            if lineage['was_core'] and local and unit['tag'] not in state['core']:
                state['core'].append(unit['tag'])

def detection_rendezvous(obs, state, core, assessment):
    now=state['now']
    contact=assessment['contact_point']
    hazards=[p for p in state['stealth_points'] if p['status'] in ['suspected_active','stale_caution'] and distance2(p,contact)<=225]
    known=[dict(p,id='known_'+str(p['tag']),status='known_recent',last_evidence=p['seen'])
           for p in state['confirmed_stealth'].values() if now-p['seen']<=90 and distance2(p,contact)<=225]
    hazards.extend(known)
    if not hazards:
        state['detection_contact']=None
        return False
    marker=nearest(hazards,contact)
    episode=state['marker_inspections'].get(marker['id'])
    if not episode:
        episode={'at':now,'evidence':marker['last_evidence'],'clear_since':None,'observations':0,'status':'inspection_requested'}
        state['marker_inspections'][marker['id']]=episode
    elif marker['last_evidence']>episode.get('evidence',-999):
        episode.update(evidence=marker['last_evidence'],clear_since=None,observations=0,status='inspection_requested')
    if episode.get('alternate_until',0)>now and episode.get('alternate_objective')==state['objective']['id'] and marker['last_evidence']<=episode.get('diverted_evidence',-999):
        state['detection_contact']=None
        return False
    hydras=[u for u in core if u['unit_type']==107 and health(u)>=0.7]
    screen=nearest(hydras,marker)
    ground=[u for u in core if not u['is_flying']]
    safe_edge=[u for u in ground if distance2(u,marker)>=36 and safe(state,u,8)]
    anchor=position(nearest(safe_edge,marker)) if safe_edge else occupied_anchor(ground,state['rally'])
    goal=toward(obs,screen,marker,4,0) if screen else anchor
    protected=bool(screen and len(nearby(hydras,goal,8))>=2 and distance2(goal,marker)<=81 and distance2(goal,contact)<=81)
    anti_air=[e for e in obs['enemy_units'] if potential_harm(e,{'is_flying':True}) and distance2(e,goal)<=81]
    protected=protected and not anti_air
    detectors=[u for u in ready(obs,[129]) if distance2(u,marker)<=81 and distance2(u,contact)<=81
               and len(nearby(hydras,u,8))>=2 and not any(potential_harm(e,u) and distance2(e,u)<=81 for e in obs['enemy_units'])]
    new_loss=any(e.get('classification')=='unexplained' and distance2(e,marker)<=100 for e in state['damage_events'])
    burrowed=any(e['unit_type']==503 and distance2(e,marker)<=196 for e in obs['enemy_units'])
    coverage=bool(detectors and nearby(ground,marker,6))
    if coverage and not new_loss and not burrowed:
        if episode['clear_since'] is None:
            episode['clear_since']=now
            episode['observations']=0
        episode['observations']+=1
        if now-episode['clear_since']>=5 and episode['observations']>=2:
            episode.update(status='reassessed_no_current_evidence',cleared_at=now)
            marker.update(status='reassessed_no_current_evidence',cleared_at=now,clear_reason='protected_five_second_inspection_not_certified_absence')
            if marker['id'].startswith('known_'):
                state['confirmed_stealth'][str(marker['tag'])]['inspected_at']=now
            state['detection_contact']=None
            return False
    else:
        episode.update(clear_since=None,observations=0)
    if marker['id'].startswith('known_'):
        fact=state['confirmed_stealth'][str(marker['tag'])]
        if fact.get('inspected_at',-999)>fact['seen'] and not new_loss and not burrowed:
            return False
    episode.update(goal=goal,ground_anchor=anchor,protected_goal=protected,coverage=coverage,
                   detector_tags=[u['tag'] for u in detectors],new_unexplained_loss=new_loss,visible_burrowed=burrowed)
    state['detection_contact']={'marker_id':marker['id'],'marker':position(marker),'contact':contact,
        'goal':goal if protected else anchor,'ground_anchor':anchor,'coverage':coverage,
        'protected_goal':protected,'at':episode['at'],'updated_at':now,
        'objective_id':state['objective']['id'],'route_version':state['route_version'],'anti_air_tags':[e['tag'] for e in anti_air]}
    if coverage and marker['status']=='known_recent' and assessment['favorable']:
        return False
    if now-episode['at']>=20:
        episode.update(status='alternate_approach_due',blocked_reason='coverage_unsafe_or_no_clearance')
        choose_navigation_alternative(obs,state,core,'detection_inspection_timeout',position(marker))
        episode.update(alternate_until=now+60,alternate_objective=state['objective']['id'],diverted_evidence=marker['last_evidence'])
        state['detection_contact']=None
        return False
    state['contact_rendezvous']={'at':episode['at'],'point':anchor,'reason':'protected_detection_inspection','marker_id':marker['id']}
    enter_mode(state,'contact_rendezvous','protected_detection_inspection')
    return True

def choose_navigation_alternative(obs, state, core, reason, avoid):
    finish_engagement(obs, state, 'navigation_' + reason)
    suspend_detection_contact(state, reason)
    now=state['now']
    current=state['objective']
    loc=occupied_anchor([u for u in core if not u['is_flying']],state['rally'])
    state['objective_backoff'][current['id']]=now+60
    candidates=[{'id':'building_'+str(e['tag']),'point':position(e),'origin':'memory'} for e in state['enemy_buildings'].values()]
    candidates.extend(search_candidates(obs,state))
    candidates=[c for c in candidates if c['id']!=current['id'] and state['objective_backoff'].get(c['id'],0)<=now
                and distance2(c['point'],avoid)>225 and distance2(c['point'],loc)>64 and safe(state,c['point'],10)]
    candidates.sort(key=lambda c:(c['origin']=='public_grid',distance2(c['point'],loc),c['id']))
    if candidates:
        chosen=candidates[0]
    else:
        goal=toward(obs,loc,avoid,0,18 if state['route_version']%2 else -18)
        chosen={'id':objective_key(goal),'point':goal,'origin':'unverified_alternate_angle'}
    state['navigation_history'].append({'at':now,'reason':reason,'old_objective':current['id'],
        'new_objective':chosen['id'],'position':loc,'physical_progress_claimed':False})
    state['objective']=dict(chosen,selected_at=now)
    state['route_version']+=1
    state['contact_rendezvous']=None
    state['waypoint']=None
    start_march_progress(state,core)
    enter_mode(state,'navigation_recovery',reason)

def transit_member_recovery(obs, state, core):
    # Observe the complete cohort before changing any ownership. A blocked group
    # belongs to movement_destination; a tail needs a progressing remainder.
    now = state['now']
    objective = state['objective']['point']
    if state['encounter']['enemy_total'] > 0:
        return
    ground = [u for u in core if not u['is_flying']]
    stalled = []
    progressing = []
    for unit in ground:
        key = str(unit['tag'])
        rec = state['transit_members'].get(key)
        distance = square_root(distance2(unit, objective))
        if not rec or rec['objective'] != state['objective']['id'] or rec.get('epoch') != state['route_version']:
            state['transit_members'][key] = {'objective': state['objective']['id'], 'epoch': state['route_version'],
                'position': position(unit), 'motion_at': now, 'best': distance, 'gain_at': now,
                'observed_gain': False}
            continue
        if distance2(rec['position'], unit) >= 1:
            rec.update(position=position(unit), motion_at=now)
        if distance <= rec['best'] - 2:
            rec.update(best=distance, gain_at=now, observed_gain=True)
        stationary = now - rec['motion_at'] >= 12
        oscillating = now - rec['gain_at'] >= 24
        if distance > 12 and (stationary or oscillating):
            stalled.append({'unit': unit, 'reason': 'stationary_transit' if stationary else 'oscillating_transit'})
        elif rec.get('observed_gain') and now - rec['gain_at'] < 12:
            progressing.append(unit)
    # This is continuation of a healthy march, not a new launch-floor test.
    remainder_supply = combat_supply(progressing)
    independent_tail = len(progressing) >= 2 and remainder_supply >= 0.65 * max(1, combat_supply(ground))
    state['transit_recovery_assessment'] = {'at': now, 'progressing_tags': [u['tag'] for u in progressing],
        'stalled_tags': [r['unit']['tag'] for r in stalled], 'progressing_supply': remainder_supply,
        'group_supply': combat_supply(ground), 'individual_recovery_allowed': independent_tail}
    if not independent_tail:
        return
    for row in stalled:
        unit = row['unit']
        key = str(unit['tag'])
        wave_id = create_reinforcement_wave(obs, state, [unit], objective, 'individual_transit_recovery')
        member = state['waves'][wave_id]['members'][key]
        begin_wave_recovery(obs, state, member, unit, row['reason'])
        state['roles'][key] = 'reinforcement'
        state['core'] = [tag for tag in state['core'] if tag != unit['tag']]

def local_partial_clusters(obs, state):
    bases=[b for b in state['bases'] if b['safe']] or [obs['map']['start']]
    served=[t for b in state['bases'] for t in b['patches']]
    clusters=[c for c in state['clusters'] if 1<=len(c['patches'])<=3 and not any(p['tag'] in served for p in c['patches'])
              and min(distance2(c,b) for b in bases)<=2025 and safe(state,c,15)
              and state['resource_inspections'].get(c['id'],{}).get('reinspect_at',0)<=state['now']]
    return sorted(clusters,key=lambda c:(min(distance2(c,b) for b in bases),c['id']))

def remote_cluster(obs, state, cluster):
    bases=[b for b in state['bases'] if b['safe']] or [obs['map']['start']]
    enemies=obs['map']['enemy_starts']
    return min(distance2(cluster,b) for b in bases)>3025 or bool(enemies and min(distance2(cluster,e) for e in enemies)<distance2(cluster,obs['map']['start']))

def resource_inspection_points(obs, cluster):
    patches=cluster['patches']
    first=min(patches,key=lambda p:(p['x'],p['y']))
    last=max(patches,key=lambda p:distance2(p,first))
    direction=last if distance2(first,last)>1 else toward(obs,cluster,obs['map']['center'],6,0)
    return [position(cluster),position(first),position(last),toward(obs,cluster,direction,0,6),toward(obs,cluster,direction,0,-6)]

def schedule_resource_discovery(obs, state):
    due=state.get('replacement',False) or effective_workers(obs,state,False)>=24 and state.get('home_quiet',0)>=15
    if not due:
        return
    partial=local_partial_clusters(obs,state)
    if partial:
        cluster=partial[0]
        purpose='local_resource_'+cluster['id']
        identity=add_scout_task(state,purpose,resource_inspection_points(obs,cluster),0.5,'either')
        if identity:
            task=state['tasks'][identity]
            task.update(resource_cluster=cluster['id'],patch_tags=[p['tag'] for p in cluster['patches']],local_resource=True)
            state['resource_inspections'].setdefault(cluster['id'],{'at':state['now'],'patch_tags':task['patch_tags'],'status':'requested','reinspect_at':0})
            state['local_discovery_task']=identity
        return
    remote=[c for c in state['clusters'] if len(c['patches'])>=4 and not cluster_served(state,c) and remote_cluster(obs,state,c)
            and safe(state,c,25) and state['site_failures'].get(c['id'],{}).get('until',0)<=state['now']]
    if not remote:
        return
    cluster=min(remote,key=lambda c:distance2(c,obs['map']['start']))
    bases=[b for b in state['bases'] if b['safe']] or [obs['map']['start']]
    base=nearest(bases,cluster)
    for family,points in [('flying',[position(cluster)]),('ground',[position(base),toward(obs,cluster,base,12,0)])]:
        # C05/S02: an enemy-side remote site is inspected by the ground family (the 'flying' purpose name is kept
        # because remote_inspected requires that inspection record).
        kind='flying' if family=='flying' and overlord_point_allowed(obs,state,cluster) else 'ground'
        identity=add_scout_task(state,'remote_'+family+'_'+cluster['id'],points,2,kind)
        if identity:
            state['tasks'][identity].update(resource_cluster=cluster['id'],remote_resource=True,patch_tags=[p['tag'] for p in cluster['patches']])

def reconcile_resource_tasks(obs, state):
    for task in state['tasks'].values():
        if not task.get('resource_cluster'):
            continue
        matches=[c for c in state['clusters'] if any(p['tag'] in task.get('patch_tags',[]) for p in c['patches'])]
        if not matches:
            continue
        cluster=max(matches,key=lambda c:sum(p['tag'] in task.get('patch_tags',[]) for p in c['patches']))
        old_id=task['resource_cluster']
        task['resource_cluster']=cluster['id']
        if task.get('local_resource'):
            task['purpose']='local_resource_'+cluster['id']
        task['patch_tags']=[p['tag'] for p in cluster['patches']]
        if old_id!=cluster['id'] and old_id in state['resource_inspections']:
            state['resource_inspections'][cluster['id']]=state['resource_inspections'].pop(old_id)
        if not task.get('local_resource'):
            continue
        record=state['resource_inspections'].setdefault(cluster['id'],{'at':task['at'],'reinspect_at':0})
        record.update(task=task['id'],actor=task.get('actor'),index=task['index'],patch_tags=task['patch_tags'])
        if len(cluster['patches'])>=4 and sum(p['minerals'] for p in cluster['patches'])>=2000:
            task.update(status='reached',revisit_at=state['now']+45)
            record.update(status='eligible_observed_cluster',completed_at=state['now'],reinspect_at=state['now']+45)
        elif task['status']=='reached':
            record.update(status='inspected_partial_unsuitable',completed_at=state['now'],reinspect_at=state['now']+45)
            task['revisit_at']=state['now']+45
        elif task['status']=='blocked':
            record.update(status='route_blocked_try_next_cluster',reinspect_at=task['backoff_until'])
        else:
            record['status']=task['status']

def remote_inspected(obs, state, cluster):
    tasks=[t for t in state['tasks'].values() if t.get('resource_cluster')==cluster['id'] and t.get('remote_resource')]
    ground=any(t['purpose'].startswith('remote_ground_') and t['status']=='reached' for t in tasks)
    site=any(t['purpose'].startswith('remote_flying_') and t['status']=='reached' and state['now']-t.get('arrival_at',-999)<=30 for t in tasks)
    approaches=[p for t in tasks if t['purpose'].startswith('remote_ground_') and t['status']=='reached' for p in t['points']]
    return ground and site and all(safe(state,p,14) for p in approaches)

def record_site_failure(state, cluster, reason):
    now=state['now']
    record=state['site_failures'].setdefault(cluster['id'],{'events':[],'until':0,'last_at':-999})
    if now-record['last_at']<15:
        return
    record['events']=[e for e in record['events'] if now-e['at']<=90]
    record['events'].append({'at':now,'reason':reason})
    record['last_at']=now
    if len(record['events'])>=2:
        record['until']=now+60
        state['route_request']=None

def recover_expansion_workers(obs, state, out):
    for key,rec in list(state['builder_recovery'].items()):
        worker=own_unit(obs,int(key))
        if not worker:
            state['builder_recovery'].pop(key)
            continue
        if distance2(worker,rec['point'])<=36 and safe(state,worker,14):
            state['builder_recovery'].pop(key)
            state['roles'][key]='miner'
            continue
        state['roles'][key]='evacuating'
        command(obs,state,out,worker,'move',rec['point'],False)

def detection_needed(state):
    return any(p['status'] in ['suspected_active','stale_caution'] for p in state['stealth_points']) or any(state['now']-p['seen']<=90 for p in state['confirmed_stealth'].values())

def air_wing_control(obs, state, out, unit, packets):
    support=[u for u in ready(obs,[107,126]) if health(u)>=0.7 and state['roles'].get(str(u['tag'])) not in ['scout','injured']]
    cover=nearest(support,unit)
    enemies=[e for e in nearby(obs['enemy_units'],unit,14) if potential_harm(e,unit)]
    local=nearby(support+ready(obs,[112]),unit,14)
    assessment=assess_force(state, local,enemies)
    if state['mode']=='retreat' or enemies and not assessment['favorable']:
        goal=position(cover) if cover else state.get('retreat_point',state['rally'])
        command(obs,state,out,unit,'move',goal,False)
        return
    victim=choose_weapon_target(obs,state,unit,obs['enemy_units'],packets)
    if victim and cover and distance2(victim,cover)<=100:
        command(obs,state,out,unit,'attack',target(victim),False)
    else:
        # C02/M02: no in-range air target near cover -> point attack-move near the hydra/queen cover.
        goal=toward(obs,cover,state['objective']['point'],4,0) if cover else state['rally']
        attack_move(obs,state,out,unit,goal)

def remap_resource_clusters(state, prior_clusters):
    for old in prior_clusters:
        tags=[p['tag'] for p in old['patches']]
        matches=[c for c in state['clusters'] if any(p['tag'] in tags for p in c['patches'])]
        if not matches:
            continue
        current=max(matches,key=lambda c:sum(p['tag'] in tags for p in c['patches']))
        if current['id']==old['id']:
            continue
        trip=state['expansion_trip']
        if trip and trip['cluster']==old['id']:
            trip['cluster']=current['id']
        for rec in state['builds'].values():
            if rec.get('cluster')==old['id']:
                rec['cluster']=current['id']
        for field in ['site_failures','construction_backoff','resource_inspections']:
            old_record=state[field].pop(old['id'],None)
            if old_record:
                present=state[field].get(current['id'])
                if present:
                    present['until']=max(present.get('until',0),old_record.get('until',0))
                    if field=='site_failures':
                        present['events'].extend(old_record.get('events',[]))
                else:
                    state[field][current['id']]=old_record


CONDITIONS = {}
ACTIONS = {'observe_world': observe_world, 'choose_plan': choose_plan, 'macro_actions': macro_actions,
           'queen_actions': queen_actions, 'scout_actions': scout_actions,
           'harvest_actions': harvest_actions, 'combat_actions': combat_actions}


def reconcile_local_recovery(obs, state, member, unit):
    endpoint = member['recovery_point']
    if distance2(member['recovery_source'], endpoint) > 100 or distance2(unit, endpoint) > 100:
        return False
    if not safe(state, endpoint, 14) or not safe(state, unit, 14):
        return False
    # Independent world evidence, not the distance to an arbitrary new waypoint.
    bases = [b for b in operational_townhalls(obs, state) if distance2(b, endpoint) <= 16 and distance2(b, unit) <= 100]
    support = [u for u in ready(obs, MOBILE) if u['tag'] in state['core'] and u['tag'] != unit['tag']
               and health(u) >= 0.7 and distance2(u, endpoint) <= 16 and distance2(u, unit) <= 100]
    if not bases and combat_supply(support) < 8:
        return False
    member.update(status='gathered', recovery_reconciled_at=state['now'],
        recovery_completion='already_safe_at_observed_base_or_support', recovery_detour=None,
        recovery_safety_tags=[u['tag'] for u in bases + support])
    return True


def suspend_detection_contact(state, reason):
    contact = state.get('detection_contact')
    if contact:
        state.setdefault('detector_assignment_history', []).append({'at': state['now'],
            'marker_id': contact['marker_id'], 'old_goal': contact['goal'], 'reason': reason})
        episode = state.get('marker_inspections', {}).get(contact['marker_id'])
        if episode:
            episode.update(status='suspended_' + reason, clear_since=None, observations=0)
        state['detection_contact'] = None


def detector_support_goal(obs, state, detector, core_center):
    defensive = state['mode'] in ['retreat', 'regroup', 'assemble', 'defend']
    desired = state.get('retreat_point', state['rally']) if state['mode'] == 'retreat' else state['home_point'] if state['mode'] == 'defend' else state['rally'] if defensive else state['objective']['point']
    hydras = [u for u in ready(obs, [107]) if health(u) >= 0.7
              and state['roles'].get(str(u['tag'])) not in ['scout', 'injured']
              and (u['tag'] in state['core'] or state['mode'] == 'defend')]
    pairs = [u for u in hydras if len(nearby(hydras, u, 8)) >= 2
             and not any(potential_harm(e, detector) and distance2(e, u) <= 81 for e in obs['enemy_units'])]
    if pairs:
        anchor = nearest(pairs, desired)
        goal = toward(obs, anchor, desired, min(4, square_root(distance2(anchor, desired))), 0)
        return goal if len(nearby(hydras, goal, 8)) >= 2 else position(anchor)
    support = hydras + [u for u in ready(obs, [126, 99]) if health(u) >= 0.7]
    support = [u for u in support if not any(potential_harm(e, detector) and distance2(e, u) <= 81 for e in obs['enemy_units'])]
    if support:
        return position(nearest(support, core_center))
    return safe_home_point(obs, state, detector) if defensive else position(core_center)


def observed_composition(enemies):
    # Quarter-share type buckets distinguish observed mixtures without encoding
    # exact enemy tags or pretending that fog gives a complete army composition.
    counts = {}
    for enemy in enemies:
        if weight(enemy) > 0:
            key = str(enemy['unit_type'])
            counts[key] = counts.get(key, 0) + 1
    total = max(1, sum(counts.values()))
    key = ''
    for typ in sorted(counts):
        key += typ + ':' + str(max(1, int(4 * counts[typ] / total + 0.5))) + ';'
    return key


def assess_force(state, allies, enemies):
    base = force_assessment(allies, enemies)
    relevant = [e for e in enemies if e['tag'] in base['relevant_enemy_tags']]
    composition = observed_composition(relevant)
    caution = state.get('combat_caution', {}).get(composition)
    if caution and caution['active']:
        base = score_force(allies, relevant, max(1.5, base['margin']))
    base.update(observed_composition=composition, learned_caution=bool(caution and caution['active']))
    return base


def relevant_combat_upgrades(obs, allies):
    ids = [56, 57, 58, 59, 60, 61]
    if any(u['unit_type'] == 110 for u in allies):
        ids.append(2)
    if any(u['unit_type'] == 107 for u in allies):
        ids.extend([134, 135])
    return [upgrade for upgrade in obs['upgrades'] if upgrade in ids]


def reconcile_combat_caution(obs, state, allies, enemies):
    relevant = [e for e in enemies if relevant_enemy_value(e, allies) > 0]
    key = observed_composition(relevant)
    caution = state.get('combat_caution', {}).get(key)
    if not caution or not caution['active']:
        return
    new_units = [u for u in allies if u['tag'] not in caution['baseline_tags'] and u['build_progress'] >= 1
                 and health(u) >= 0.8 and not is_morphing(u, state)]
    upgrades = [u for u in relevant_combat_upgrades(obs, allies) if u not in caution['baseline_upgrades']]
    reinforced = combat_supply(new_units) >= max(8, 0.25 * caution['baseline_supply'])
    if reinforced or upgrades:
        caution.update(active=False, reset_at=state['now'], reset_reason='arrived_healthy_reinforcement' if reinforced else 'observed_relevant_upgrade',
            reset_tags=[u['tag'] for u in new_units], reset_upgrades=upgrades)


def begin_supported_engagement(obs, state, core, assessment):
    if state.get('active_engagement') or not assessment['favorable'] or assessment['support_gap'] > 8:
        return
    allies = [u for u in core if u['tag'] in assessment['ally_tags']]
    enemies = [e for e in obs['enemy_units'] if e['tag'] in assessment['relevant_enemy_tags'] and weight(e) > 0]
    if len(allies) < 2 or not enemies or any(health(u) < 0.7 for u in allies):
        return
    contact = assessment['contact_point']
    hazard = any(p['status'] == 'suspected_active' and distance2(p, contact) <= 225 for p in state['stealth_points'])
    if hazard or any(e['unit_type'] == 503 for e in enemies) and not nearby(ready(obs, [129]), contact, 9):
        return
    state['engagement_serial'] += 1
    samples = {str(u['tag']): {'type': u['unit_type'], 'max': u['health_max'], 'hp': u['health']} for u in allies}
    state['active_engagement'] = {'id': state['engagement_serial'], 'at': state['now'], 'last_observed': state['now'],
        'last_contact': state['now'], 'last_damage': None, 'composition': observed_composition(enemies),
        'entry_margin': assessment['margin'], 'entry_favorable': True, 'supported': True,
        'baseline_tags': [u['tag'] for u in allies], 'baseline_supply': combat_supply(allies),
        'baseline_upgrades': relevant_combat_upgrades(obs, allies), 'baseline_hp': sum(u['health'] for u in allies),
        'samples': samples, 'stable_observed_hp_loss': 0, 'entry_enemy_tags': [e['tag'] for e in enemies]}


def observe_engagement(obs, state, core, assessment):
    episode = state.get('active_engagement')
    if not episode:
        return
    now = state['now']
    enemies = [e for e in obs['enemy_units'] if e['tag'] in assessment['relevant_enemy_tags'] and weight(e) > 0]
    same_contact = observed_composition(enemies) == episode['composition']
    if enemies and not same_contact:
        finish_engagement(obs, state, 'observed_composition_changed')
        return
    if same_contact:
        episode['last_contact'] = now
    current = {}
    for key, previous in episode['samples'].items():
        unit = own_unit(obs, int(key))
        if unit and unit['unit_type'] == previous['type'] and unit['health_max'] == previous['max']:
            if 0 < now - episode['last_observed'] <= 2:
                loss = max(0, previous['hp'] - unit['health'])
                plausible_combat = any(potential_harm(e, unit) and distance2(e, unit) <= threat_envelope(e) * threat_envelope(e) for e in enemies)
                if plausible_combat:
                    episode['stable_observed_hp_loss'] += loss
                if loss > 0 and plausible_combat:
                    episode['last_damage'] = now
            current[key] = {'type': unit['unit_type'], 'max': unit['health_max'], 'hp': unit['health']}
    # Missing/morphing tags never become invented casualties or HP losses.
    episode.update(samples=current, last_observed=now)
    if now - episode['last_contact'] > 10:
        finish_engagement(obs, state, 'contact_ended_without_qualifying_retreat')


def finish_engagement(obs, state, reason):
    episode = state.get('active_engagement')
    if not episode:
        return
    actual_retreat = reason in ['observed_stable_cohort_damage', 'unfavorable_exposed_front',
        'dangerous_contact_support_expired', 'ground_exposed_to_air_target_without_cover', 'dangerous_air_support_timeout']
    loss_fraction = episode['stable_observed_hp_loss'] / max(1, episode['baseline_hp'])
    qualifies = actual_retreat and episode['entry_favorable'] and episode['supported'] and loss_fraction >= 0.2 and state['now'] - episode['last_contact'] <= 10
    episode.update(ended_at=state['now'], end_reason=reason, observed_loss_fraction=loss_fraction, qualifying_loss=qualifies)
    # C09: history keeps only the fields the A05 caution reader uses (samples and tag lists are never read again);
    # entries are removed 300 s after ended_at in prune_histories_and_timers.
    state['engagement_history'].append({'id': episode['id'], 'composition': episode['composition'], 'ended_at': state['now'],
                                        'end_reason': reason, 'qualifying_loss': qualifies,
                                        'observed_loss_fraction': loss_fraction})
    state['active_engagement'] = None
    if not qualifies:
        return
    key = episode['composition']
    prior = state['combat_caution'].get(key)
    reset_at = prior.get('reset_at', -999) if prior else -999
    # A05 learns across repeated contacts with an unchanged force situation.
    # Only a meaningful reinforcement/upgrade reset retires this evidence;
    # the separate 90-second failed-assault rebuild window does not apply here.
    losses = [e for e in state['engagement_history'] if e['qualifying_loss'] and e['composition'] == key
              and e['ended_at'] > reset_at]
    if len(losses) >= 2 and not (prior and prior['active']):
        state['combat_caution'][key] = {'active': True, 'at': state['now'], 'margin': 1.5,
            'qualifying_engagement_ids': [e['id'] for e in losses], 'baseline_tags': list(episode['baseline_tags']),
            'baseline_supply': episode['baseline_supply'], 'baseline_upgrades': list(episode['baseline_upgrades'])}


# ---------------------------------------------------------------------------
# Shared public-map geometry (static map facts) for the read, defense, scouting and objectives.
# ---------------------------------------------------------------------------

def enemy_start_point(obs):
    return position(obs['map']['enemy_starts'][0]) if obs['map']['enemy_starts'] else position(obs['map']['center'])


def enemy_natural_point(obs, state):
    """map.expansions entry nearest the public enemy start, excluding the start itself (cached once)."""
    cache = state['map_cache']
    if cache.get('enemy_natural') is None:
        enemy = enemy_start_point(obs)
        rows = [p for p in obs['map']['expansions'] if distance2(p, enemy) > 9]
        best = min(rows, key=lambda p: (distance2(p, enemy), p['x'], p['y'])) if rows else obs['map']['center']
        cache['enemy_natural'] = position(best)
    return cache['enemy_natural']


def enemy_third_point(obs, state):
    """Second-nearest expansion to the enemy start (excluding the start): the likely enemy third."""
    cache = state['map_cache']
    if cache.get('enemy_third') is None:
        enemy = enemy_start_point(obs)
        rows = sorted([p for p in obs['map']['expansions'] if distance2(p, enemy) > 9],
                      key=lambda p: (distance2(p, enemy), p['x'], p['y']))
        cache['enemy_third'] = position(rows[1] if len(rows) > 1 else rows[0] if rows else obs['map']['center'])
    return cache['enemy_third']


def own_natural_town(obs, state):
    """Our second resource townhall: the own townhall nearest the start outside the main (any progress)."""
    start = obs['map']['start']
    macro = [r.get('tag') for r in state['builds'].values() if r.get('macro')]
    towns = [u for u in obs['own_units'] if u['unit_type'] in TOWNS and u['tag'] > 0 and u['build_progress'] > 0
             and distance2(u, start) > 225 and u['tag'] not in macro]
    return nearest(towns, start)


def main_ramp_point(obs, state):
    """No ramp data exists in the observation: 10 from the main start toward our natural (or the map centre)."""
    nat = own_natural_town(obs, state)
    return toward(obs, obs['map']['start'], nat if nat else obs['map']['center'], 10, 0)


def lane_projection(obs, loc):
    """Fraction of the start -> enemy-start vector covered by loc's projection (0 at our start, 1 at theirs)."""
    start = obs['map']['start']
    enemy = enemy_start_point(obs)
    dx = enemy['x'] - start['x']
    dy = enemy['y'] - start['y']
    length2 = max(1, dx * dx + dy * dy)
    return ((loc['x'] - start['x']) * dx + (loc['y'] - start['y']) * dy) / length2


def lane_point(obs, fraction, lateral):
    start = obs['map']['start']
    enemy = enemy_start_point(obs)
    return toward(obs, start, enemy, fraction * square_root(distance2(start, enemy)), lateral)


def overlord_point_allowed(obs, state, loc):
    """C05/S02: after 4:00 no Overlord task may target a point beyond 0.45 of the start -> enemy vector,
    except the post-game hunt once the end-game phase has cleaned enemy resource sites."""
    if state['now'] < 240:
        return True
    if state['phase'] == 'end_game' and not state['replacement']:
        return True
    return lane_projection(obs, loc) <= 0.45


def forward_base_point(obs, state):
    """Own operational townhall nearest the enemy start (our start if none)."""
    towns = operational_townhalls(obs, state)
    enemy = enemy_start_point(obs)
    return position(nearest(towns, enemy)) if towns else position(obs['map']['start'])


def enemy_army_supply(rows):
    return sum(0 if e['is_structure'] or weight(e) <= 0 else ARMY_SUPPLY.get(str(e['unit_type']), 2) for e in rows)


def unit_value(typ):
    return UNIT_VALUES.get(str(typ), 100)


# ---------------------------------------------------------------------------
# C02/S06: enemy-army estimate (memory + game-time floor) and own army values.
# ---------------------------------------------------------------------------

def enemy_floor_value(seconds):
    """S06 E_floor(t): piecewise-linear P2 army value table (calibration from 8 standard replays)."""
    table = ENEMY_FLOOR_TABLE
    if seconds <= table[0][0]:
        return table[0][1]
    for index in range(1, len(table)):
        left = table[index - 1]
        right = table[index]
        if seconds <= right[0]:
            return left[1] + (right[1] - left[1]) * (seconds - left[0]) / (right[0] - left[0])
    return table[-1][1]


def enemy_memory_value(state, seconds):
    """S06 E_mem: resource value of distinct remembered enemy mobile combat tags seen <= seconds ago.
    Workers, Overlords/Overseers, Changelings, larvae and eggs have weight 0 and are excluded; Queens count half."""
    now = state['now']
    total = 0
    for e in state['enemy_mobile'].values():
        if now - e['seen'] > seconds or e['is_structure'] or e['unit_type'] in WORKERS or e['unit_type'] in HARMLESS:
            continue
        total += unit_value(e['unit_type']) * (0.5 if e['unit_type'] == 126 else 1)
    return total


def army_value(rows):
    return sum(unit_value(u['unit_type']) for u in rows)


def home_defense_value(obs, state):
    """C05/E05 V_own_home: mobile army value + 0.5 x Queens x 150 + 0.5 x Spines x 100 (completed units)."""
    return army_value(ready(obs, MOBILE)) + 0.5 * 150 * len(ready(obs, [126])) + 0.5 * 100 * len(ready(obs, [98]))


def update_army_estimate(obs, state):
    """C02/S06: E_mem, E_floor, E_est = max(E_mem, 0.8 x E_floor) and V_own (main-eligible mobile army value),
    computed once per tick after roles are assigned. A single scalar record (bounded)."""
    now = state['now']
    e_mem = enemy_memory_value(state, 120)
    e_floor = enemy_floor_value(now)
    e_est = max(e_mem, 0.8 * e_floor)
    eligible = main_eligible(obs, state)
    # gen5 C06: the recovery estimate trusts memory more than the time table.
    state['army_estimate'] = {'at': now, 'e_mem': e_mem, 'e_floor': e_floor, 'e_est': e_est,
                              'e_est_rec': max(e_mem, 0.5 * e_floor),
                              'v_own': army_value(eligible), 'army_supply': combat_supply(eligible),
                              'v_home': home_defense_value(obs, state)}
    return state['army_estimate']


def army_floor_status(obs, state):
    """C05/E05: from 300 s in the standard branch, 'severe' below 0.4 x E_est, 'deficit' below 0.6 x E_est.
    gen5 C06: in recovery E_est_rec = max(E_mem, 0.5 x E_floor) is used, and 'severe' is downgraded to
    'deficit' unless an enemy army >= 4 supply was seen within 40 of a townhall in the last 20 s."""
    if state['now'] < 300 or allin_active(state) or not tech(obs, 97):
        return 'ok'
    estimate = state.get('army_estimate') or update_army_estimate(obs, state)
    recovery = recovery_active(state)
    e_est = estimate.get('e_est_rec', estimate['e_est']) if recovery else estimate['e_est']
    status = 'ok'
    if estimate['v_home'] < 0.4 * e_est:
        status = 'severe'
    elif estimate['v_home'] < 0.6 * e_est:
        status = 'deficit'
    if recovery and status == 'severe' and remembered_enemy_army_near_bases(obs, state, 40, 20) < 4:
        status = 'deficit'
    return status


# ---------------------------------------------------------------------------
# gen5 C06: base-loss memory, recovery economy, priority rebuild and recovery spines.
# ---------------------------------------------------------------------------

def record_base_losses(obs, state):
    """Called before mining_capacity rebuilds state['bases']: a resource-capable townhall of the previous tick
    that is no longer an own unit was lost. Only the latest loss and a count are kept (scalar record)."""
    alive = [u['tag'] for u in obs['own_units'] if u['unit_type'] in TOWNS]
    for b in state['bases']:
        if b['resource_capable'] and b['tag'] not in alive:
            total = (state['base_lost'] or {}).get('count', 0) + 1
            state['base_lost'] = {'at': state['now'], 'x': b['x'], 'y': b['y'], 'tag': b['tag'], 'count': total}
            milestone(state, 'resource_base_lost_' + str(min(total, 6)), {'tag': b['tag'], 'at': state['now']})


def recovery_active(state):
    return bool(state.get('recovery_economy', {}).get('active'))


def update_recovery_economy(obs, state):
    """gen5 C06 trigger: before 720 s, a resource base lost before 720 s, or (from 300 s) fewer than 30
    effective workers with at most one mining base. Milestones recovery_enter_<n>/recovery_exit_<n>."""
    now = state['now']
    record = state['recovery_economy']
    workers = effective_workers(obs, state, False)
    lost = state['base_lost'] is not None and state['base_lost']['at'] < RECOVERY_END_SECONDS
    thin = now >= 300 and workers < 30 and state['mining_bases'] <= 1
    reason = 'resource_base_lost' if lost else 'thin_economy' if thin else None
    active = now < RECOVERY_END_SECONDS and reason is not None and bool(operational_townhalls(obs, state))
    if active and not record['active']:
        record.update(active=True, since=now, reason=reason, entries=record['entries'] + 1)
        milestone(state, 'recovery_enter_' + str(min(record['entries'], 4)), {'reason': reason, 'workers': workers})
    elif not active and record['active']:
        record.update(active=False, reason=None)
        milestone(state, 'recovery_exit_' + str(min(record['entries'], 4)), {'workers': workers})
    elif active:
        record['reason'] = reason
    return record['active']


def recovery_split_active(obs, state):
    """C06: the 2 drones : 1 army split applies in recovery while no enemy army >= 4 supply is visible within
    40 of a townhall and workers are below the worker target."""
    return (recovery_active(state) and not allin_active(state) and visible_enemy_army_near_towns(obs, state, 40) < 4
            and effective_workers(obs, state, True) < state['worker_target'])


def structure_was_ready(state, typ):
    return ('ready_' + str(typ)) in state['milestones']


def rebuild_site_clear(obs, state, typ, site):
    """C06: a rebuild site with a visible enemy (weight > 0) within 12 backs off for 30 s."""
    key = str(typ)
    if state['now'] < state['rebuild_backoff'].get(key, -999):
        return False
    if any(weight(e) > 0 and distance2(e, site) <= 144 for e in obs['enemy_units']):
        state['rebuild_backoff'][key] = state['now'] + 30
        return False
    return True


def claim_priority_reservation(state, name, minerals, gas):
    """Rebuilds outrank army-floor and tech reservations (not supply)."""
    if state['ledger']['reservation'] not in [None, 'supply', name]:
        release_reservation(state)
    return reserve_item(state, name, minerals, gas)


def priority_rebuild(obs, state, out):
    """gen5 C06 obligation order: once home_quiet >= 20, a destroyed Spawning Pool, then Roach Warren, and in
    recovery the replacement natural (300 minerals) are funded before army-floor production (army_production
    runs later and respects the reservation). Returns an outcome string for diagnostics."""
    if state.get('home_quiet', 0) < 20:
        return 'waiting_quiet'
    for typ in [89, 97]:
        if not structure_was_ready(state, typ) or planned_structure_count(obs, state, typ) > 0:
            continue
        if typ == 97 and not tech(obs, 89):
            continue
        bases = [b for b in operational_townhalls(obs, state) if safe(state, b, 20)]
        if not bases:
            return 'no_safe_base'
        key = 'tech_' + str(typ) + '_0'
        old = state['builds'].get(key)
        site = home_placement(obs, state, bases[0], typ, old['attempt'] if old else 0)
        if not rebuild_site_clear(obs, state, typ, site):
            continue
        name = 'rebuild_' + str(typ)
        protected = state['ledger']['reservation'] in [None, name]
        if ensure_building(obs, state, out, typ, 1, protected):
            milestone(state, 'priority_rebuild_' + str(typ), {'at': state['now']})
            if state['ledger']['reservation'] == name:
                release_reservation(state)
            return 'submitted_' + str(typ)
        if construction_workers(obs, state):
            claim_priority_reservation(state, name, production_cost(obs, typ)[0], 0)
        return 'waiting_' + str(typ)
    if recovery_active(state) and state['usable_bases'] < 2 and state['natural_wait'] is not None and not state['pressure']:
        outcome = manage_expansion(obs, state, out, state['ledger']['reservation'] in [None, 'natural'])
        state['task_outcomes']['natural'] = outcome
        if outcome == 'submitted':
            milestone(state, 'priority_rebuild_86', {'at': state['now']})
            if state['ledger']['reservation'] == 'natural':
                release_reservation(state)
        elif outcome == 'waiting_resources':
            claim_priority_reservation(state, 'natural', 300, 0)
        return 'natural_' + str(outcome)
    return 'none'


def recovery_static_defense(obs, state, out):
    """gen5 C06: in recovery, when remembered enemy army value exceeds own home value by >= 1500, one spine at
    the most exposed remaining resource base (nearest the enemy start), at most 3 in total. A spine counts once
    its record reaches a foundation; failed placements retry 2 cells closer (bank_static_defense placement)."""
    if not recovery_active(state) or not tech(obs, 89) or state['recovery_spines'] >= RECOVERY_SPINE_LIMIT:
        return 'inactive'
    key = 'recovery_spine_' + str(state['recovery_spines'])
    old = state['builds'].get(key)
    if old and old['status'] in ['foundation', 'complete']:
        state['recovery_spines'] += 1
        milestone(state, 'recovery_spine_' + str(state['recovery_spines']), {'at': state['now']})
        return 'counted'
    if old and old['status'] in ['submitted', 'ordered', 'placeholder_or_pending']:
        return 'in_flight'
    estimate = state.get('army_estimate') or update_army_estimate(obs, state)
    if estimate['e_mem'] - estimate['v_home'] < RECOVERY_SPINE_GAP:
        return 'no_gap'
    enemy = enemy_start_point(obs)
    towns = operational_townhalls(obs, state)
    bases = sorted([b for b in state['bases'] if b['resource_capable'] and next_row(towns, b['tag'])
                    and next_row(towns, b['tag'])['build_progress'] >= 1], key=lambda b: (distance2(b, enemy), b['tag']))
    if not bases:
        return 'no_base'
    base = bases[0]
    closer = 2 if old and old.get('outcome') == 'no_effect' and old['attempt'] >= 2 else 0
    loc = toward(obs, base, obs['map']['center'], 5.5 - closer, 2.5 if state['recovery_spines'] % 2 == 0 else -2.5)
    outcome = build_structure(obs, state, out, 98, loc, key, 'near', None, state['ledger']['reservation'] in [None, 'recovery_spine'])
    if outcome == 'submitted' and state['ledger']['reservation'] == 'recovery_spine':
        release_reservation(state)
    elif outcome == 'waiting_resources' and construction_workers(obs, state) and state['ledger']['reservation'] is None:
        reserve_item(state, 'recovery_spine', production_cost(obs, 98)[0], 0)
    state['task_outcomes']['recovery_spine'] = outcome
    return outcome


# ---------------------------------------------------------------------------
# C04: opening facts, the latched all-in read, its defense, release and punish.
# ---------------------------------------------------------------------------

def allin_active(state):
    return bool(state.get('allin', {}).get('read'))


def allin_released_burst(obs, state):
    """C04/A01-release: for 120 s after release, drones get 2 of every 3 larvae until the target is met."""
    released = state['allin'].get('released_at')
    return released is not None and state['now'] - released <= 120 and effective_workers(obs, state, True) < state['worker_target']


def allin_hold_point(obs, state):
    """C04/AL4: 5 from the natural Hatchery toward the enemy approach (the enemy natural), on creep. After the
    concede rule fires, or without a ready natural, the hold point is the main ramp proxy."""
    nat = own_natural_town(obs, state)
    if state.get('allin', {}).get('conceded') or not nat or nat['build_progress'] < 1:
        return main_ramp_point(obs, state)
    return toward(obs, nat, allin_approach_point(obs, state), 5, 0)


def allin_approach_point(obs, state):
    """Direction the all-in arrives from: the public enemy natural (map centre if it equals our natural)."""
    approach = enemy_natural_point(obs, state)
    nat = own_natural_town(obs, state)
    if nat and distance2(nat, approach) < 25:
        return position(obs['map']['center'])
    return approach


def allin_enemy_supply_near_natural(obs, state, radius):
    """Visible enemy army supply within radius of our natural Hatchery (0 without a natural)."""
    nat = own_natural_town(obs, state)
    if not nat:
        return 0
    return enemy_army_supply([e for e in nearby(obs['enemy_units'], nat, radius) if not e['is_structure']])


def allin_fight_active(obs, state):
    """C04/M09: a latched natural fight is on when >= 6 enemy army supply is within 15 of the natural Hatchery
    (or of the hold point after a concede)."""
    if not allin_active(state):
        return False
    if state['allin'].get('conceded'):
        hold = allin_hold_point(obs, state)
        return enemy_army_supply([e for e in nearby(obs['enemy_units'], hold, 15) if not e['is_structure']]) >= 6
    return allin_enemy_supply_near_natural(obs, state, 15) >= 6


def allin_leash_anchors(obs, state):
    """M09 anchors: the natural Hatchery (unless conceded), own Spine Crawlers and the hold point."""
    anchors = [allin_hold_point(obs, state)]
    nat = own_natural_town(obs, state)
    if nat and not state['allin'].get('conceded'):
        anchors.append(position(nat))
    anchors.extend([position(s) for s in units(obs, 98)])
    return anchors


def record_allin_damage_points(obs, state):
    """M09 generalized by gen5 C03 to every game: own units/structures that lost health in the last 3 s (from
    record_damage events). 'stake' marks damaged structures and drones (doubles a threat cluster's score). The
    list is a 3 s time window rebuilt each tick, so it is bounded by recent events."""
    now = state['now']
    points = [p for p in state['damage_points'] if now - p['at'] <= 3]
    structures = [u['tag'] for u in obs['own_units'] if u['is_structure']]
    towns = [u for u in obs['own_units'] if u['unit_type'] in TOWNS and u['tag'] > 0]
    for event in state['damage_events']:
        # Only damage in the home area (within 30 of an own townhall) defines home threats; a scout hit at the
        # enemy base must not create a defend target there.
        if 'loss' in event and any(distance2(event, t) <= 900 for t in towns):
            stake = event['unit_type'] in WORKERS or event['tag'] in structures
            points.append({'x': event['x'], 'y': event['y'], 'at': now, 'stake': stake})
    state['damage_points'] = points


def allin_leash_enemies(obs, state, unit):
    """M09: enemies this unit can hit that are within 9 of an anchor, or that are close enough to have damaged
    one of our units/structures in the last 3 s (threat range + 2 of a damaged point)."""
    anchors = allin_leash_anchors(obs, state)
    damaged = state['damage_points']
    rows = []
    for e in obs['enemy_units']:
        if not can_hit(unit, e) or weight(e) <= 0 and e['unit_type'] not in WORKERS:
            continue
        if any(distance2(e, a) <= 81 for a in anchors):
            rows.append(e)
            continue
        reach = max(GROUND_RANGE.get(str(e['unit_type']), 1), AIR_RANGE.get(str(e['unit_type']), 0)) + 2
        if any(distance2(e, p) <= reach * reach for p in damaged):
            rows.append(e)
    return rows


def update_allin_concede(obs, state):
    """C04/AL4 concede rule: natural Hatchery health < 25% with a local ratio < 0.6 -> hold point becomes the
    main ramp, natural mineral patches stop being valid targets (workers transfer to the main) and the
    milestone 'allin_concede_natural' is written. Reset when the latch releases (update_allin_read)."""
    facts = state['allin']
    if not allin_active(state) or facts.get('conceded'):
        return
    nat = own_natural_town(obs, state)
    if not nat or nat['build_progress'] < 1 or health(nat) >= 0.25:
        return
    enemies = [e for e in nearby(obs['enemy_units'], nat, 12) if weight(e) > 0]
    if not enemies:
        return
    # The Hatchery and natural drones are protected allies (weight 0): they make attacking enemies relevant
    # to score_force even when no defender is left, as in home_assessment.
    allies = nearby(ready(obs, list(MOBILE) + [126, 98]), nat, 12) + [nat] + nearby(units(obs, 104), nat, 12)
    assessment = score_force(allies, enemies, 1.0)
    ratio = min(assessment['ground_ratio'], assessment['air_ratio'])
    if ratio < 0.6:
        facts.update(conceded=True, conceded_tag=nat['tag'], conceded_at=state['now'])
        milestone(state, 'allin_concede_natural', {'health': health(nat), 'ratio': ratio})


def opening_fact(enemy, now):
    progress = min(1, enemy['build_progress'])
    seconds = BUILD_SECONDS.get(str(enemy['unit_type']), 60)
    return {'tag': enemy['tag'], 'seen_at': now, 'progress': progress, 'complete': progress >= 1,
            'inferred_start': now - seconds * progress if progress < 1 else now - seconds}


def record_opening_facts(obs, state):
    """C04/S01: facts only. Natural presence/absence and progress, Roach Warren progress, first Roach,
    distinct Zerglings before 200 s and reactive enemy supply near our bases."""
    now = state['now']
    facts = state['allin']
    nat = enemy_natural_point(obs, state)
    for e in obs['enemy_units']:
        typ = e['unit_type']
        if typ in TOWNS and distance2(e, nat) <= 36 and facts['natural'] is None:
            facts['natural'] = opening_fact(e, now)
        elif typ == 97 and facts['warren'] is None:
            facts['warren'] = opening_fact(e, now)
        elif typ == 110 and facts['first_roach_at'] is None:
            facts['first_roach_at'] = now
        elif typ == 105 and now <= 200 and e['tag'] not in facts['ling_tags']:
            facts['ling_tags'].append(e['tag'])
    if now > 200 and facts['ling_tags']:
        # Only the count is read after 200 s; the tag list is dropped (bounded state).
        facts['ling_count'] = max(facts['ling_count'], len(facts['ling_tags']))
        facts['ling_tags'] = []
    elif now <= 200:
        facts['ling_count'] = max(facts['ling_count'], len(facts['ling_tags']))
    if facts['natural'] is None and facts['natural_absent_at'] is None and 120 <= now <= 175:
        watchers = [u for u in obs['own_units'] if u['tag'] > 0 and not u['is_structure'] and distance2(u, nat) <= 100]
        if watchers and not any(e['unit_type'] in TOWNS and distance2(e, nat) <= 36 for e in obs['enemy_units']):
            facts['natural_absent_at'] = now
    towns = [u for u in obs['own_units'] if u['unit_type'] in TOWNS and u['tag'] > 0]
    near = [e for e in obs['enemy_units'] if any(distance2(e, b) <= 1600 for b in towns)]
    supply = enemy_army_supply(near)
    facts['near_supply'] = supply
    if supply >= 6:
        facts['army_near_at'] = now
        if now < 360:
            facts['reactive_at'] = now


def allin_evidence(state):
    """C04/A01 (a)-(e). A natural later seen with an inferred start <= 150 s clears (a) only."""
    facts = state['allin']
    evidence = []
    natural = facts['natural']
    if facts['natural_absent_at'] is not None and not (natural and natural['inferred_start'] <= 150):
        evidence.append('a_natural_absent')
    warren = facts['warren']
    if warren and (not warren['complete'] and warren['inferred_start'] <= 165 or warren['complete'] and warren['seen_at'] <= 240):
        evidence.append('b_early_roach_warren')
    if facts['first_roach_at'] is not None and facts['first_roach_at'] <= 240:
        evidence.append('c_early_roach')
    if facts['ling_count'] >= 8:
        evidence.append('d_early_lings')
    if facts['reactive_at'] is not None:
        evidence.append('e_reactive_army')
    return evidence


def update_allin_read(obs, state):
    """C04/A01 latch: set on evidence, release only on positive evidence (A01-release), re-arm only via (e)."""
    now = state['now']
    facts = state['allin']
    evidence = allin_evidence(state)
    if not facts['read']:
        if facts['released_at'] is None:
            allowed = evidence
        else:
            allowed = ['e_reactive_army'] if 'e_reactive_army' in evidence and facts['reactive_at'] > facts['released_at'] else []
        if allowed and now < 420:
            # gen5 C02: each read episode starts with an open drone window, no cut, no throttle, no Queen peak.
            facts.update(read=True, set_at=now, evidence=allowed, army_near_since_set=False, sets=facts['sets'] + 1,
                         conceded=False, conceded_tag=None, cut_at=None, cut_reason=None, window_end_at=None,
                         queen_peak=0, gas_throttle=False)
            milestone(state, 'allin_read_' + str(facts['sets']), {'evidence': allowed})
        return
    facts['evidence'] = evidence
    if facts['near_supply'] >= 6:
        facts['army_near_since_set'] = True
    if not evidence:
        # Contrary evidence (natural started <= 150 s) withdraws (a); this is not a release, so (b)-(e) can still set it.
        facts.update(read=False, cleared_at=now, release_reason='evidence_a_withdrawn_by_natural_timing',
                     conceded=False, conceded_tag=None)
        return
    roaches = len(ready(obs, [110]))
    episode = state.get('last_defend_episode')
    reason = None
    if episode and episode['ended_at'] >= facts['set_at'] and episode['killed'] >= 600 and state.get('home_quiet', 0) >= 25:
        reason = 'i_attack_repelled'
    elif now >= 345 and not facts['army_near_since_set'] and facts['natural'] is not None and roaches >= 8:
        reason = 'ii_quiet_natural_seen_roaches'
    elif now >= 420 and not facts['army_near_since_set']:
        reason = 'iii_no_army_sighting'
    elif now >= 480 and state.get('home_quiet', 0) >= 30 and roaches >= 8:
        # Implementation fallback (not in the plan text): avoids a permanent latch after an indecisive attack.
        reason = 'iv_quiet_fallback'
    if reason:
        facts.update(read=False, released_at=now, release_reason=reason, conceded=False, conceded_tag=None)
        milestone(state, 'allin_release_' + str(facts['sets']), {'reason': reason})
        if reason == 'i_attack_repelled':
            schedule_allin_punish(obs, state, episode)


def schedule_allin_punish(obs, state, episode):
    """C04/A01-punish: after a repelled attack with >= 10 roaches and killed >= 1.5 x lost, and no remembered
    enemy army near our bases, all roaches launch at the enemy natural."""
    now = state['now']
    towns = operational_townhalls(obs, state)
    remaining = [e for e in state['enemy_mobile'].values() if now - e['seen'] <= 10 and weight(e) > 0
                 and any(distance2(e, b) <= 1600 for b in towns)]
    if len(ready(obs, [110])) >= 10 and episode['killed'] >= 1.5 * max(1, episode['lost']) and not remaining:
        state['counter_launch_due'] = {'at': now, 'kind': 'punish', 'objective': enemy_natural_point(obs, state),
                                       'objective_id': 'enemy_natural_punish'}


def visible_enemy_army_near_towns(obs, state, radius):
    """Army supply of currently visible enemy units within radius of any own townhall (any build progress)."""
    towns = [u for u in obs['own_units'] if u['unit_type'] in TOWNS and u['tag'] > 0]
    rows = [e for e in obs['enemy_units'] if not e['is_structure'] and weight(e) > 0
            and any(distance2(e, t) <= radius * radius for t in towns)]
    return enemy_army_supply(rows)


def recent_enemy_army_supply(state, seconds):
    """Army supply of distinct remembered enemy mobile tags seen <= seconds ago (anywhere)."""
    now = state['now']
    return enemy_army_supply([e for e in state['enemy_mobile'].values() if now - e['seen'] <= seconds])


def read_cut_active(obs, state):
    """gen5 C02/R1-R3: the read's drone window ends at 225 s or as soon as a visible enemy army of >= 4 supply
    is within 40 of any own townhall. The cut is latched per read episode (facts.cut_at, reset when the read is
    set again) so a brief sighting cannot flip larvae between drones and roaches. Milestone read_cut_<n>."""
    facts = state['allin']
    if not allin_active(state):
        return False
    if facts.get('cut_at') is not None:
        return True
    reason = None
    if state['now'] >= READ_CUT_SECONDS:
        reason = 'time_' + str(READ_CUT_SECONDS)
    elif visible_enemy_army_near_towns(obs, state, 40) >= 4:
        reason = 'enemy_army_within_40'
    if reason is None:
        return False
    facts.update(cut_at=state['now'], cut_reason=reason)
    milestone(state, 'read_cut_' + str(facts['sets']), {'reason': reason, 'workers': effective_workers(obs, state, False)})
    record_read_window_end(obs, state, 'cut')
    return True


def record_read_window_end(obs, state, reason):
    """C07 milestone read_drone_window_end_<n> {workers, at, reason}, once per read episode."""
    facts = state['allin']
    if facts.get('window_end_at') is None:
        facts['window_end_at'] = state['now']
        milestone(state, 'read_drone_window_end_' + str(facts['sets']),
                  {'workers': effective_workers(obs, state, False), 'at': state['now'], 'reason': reason})


def read_larva_choice(obs, state, cut, warren, workers, roaches):
    """gen5 C02 larva rule while the read is latched. Returns [unit type, purpose] or None (keep the larva).
    Before the cut: drones to 20 until the Warren is ready (then up to 6 lings); with the Warren the first 4
    roaches, then drone/roach 1:1 (larva_cycle) while workers < 22. After the cut: 1 of every 3 larvae is a drone
    while workers < 16, otherwise roaches (gas >= 25, cap 16), lings only from mineral surplus without gas."""
    gas_ok = state['ledger']['gas'] >= 25
    free_minerals = state['ledger']['minerals'] - state['ledger']['reserved_minerals']
    cycle = state['larva_cycle']
    if not cut:
        if not warren:
            if workers < READ_DRONE_WINDOW:
                return [104, 'read_drone_window']
            if count(obs, state, 105) < 6 and tech(obs, 89):
                return [105, 'read_opening_lings']
            return None
        if roaches < READ_FIRST_ROACHES:
            if gas_ok:
                return [110, 'read_first_roaches']
            return [104, 'read_drone_window'] if workers < READ_DRONE_CAP else None
        if workers < READ_DRONE_CAP and cycle % 2 == 0:
            return [104, 'read_drone_window']
        if roaches < ALLIN_ROACH_CAP and gas_ok:
            return [110, 'allin_roach']
        return [104, 'read_drone_window'] if workers < READ_DRONE_CAP else None
    if workers < READ_DRONE_FLOOR and cycle % 3 == 0:
        return [104, 'read_drone_floor']
    if warren:
        if roaches < ALLIN_ROACH_CAP and gas_ok:
            return [110, 'read_first_roaches' if roaches < READ_FIRST_ROACHES else 'allin_roach']
        if not gas_ok and free_minerals >= 175:
            return [105, 'read_surplus_lings']
    elif tech(obs, 89) and count(obs, state, 105) < 8:
        return [105, 'read_pre_warren_lings']
    if workers < READ_DRONE_FLOOR:
        return [104, 'read_drone_floor']
    return None


def allin_defense_production(obs, state, out):
    """gen5 C02/R1/R3: owns every larva while the read is latched (army_production skips the read). The gen4
    rule that blocked drones whenever gas >= 25 is gone: read_larva_choice decides drone, roach or ling per larva.
    Roaches use fund_production (reserving when short); drones and lings never displace a reservation."""
    cut = read_cut_active(obs, state)
    warren = tech(obs, 97)
    if obs['supply_cap'] <= 12 and obs['supply_left'] <= 2 and pending(obs, state, 106):
        return 'opening_supply_packet'
    outcome = 'no_larva'
    for larva in units(obs, 151):
        if not available_actor(state, larva):
            continue
        workers = effective_workers(obs, state, True)
        roaches = count(obs, state, 110)
        if not cut and workers >= READ_DRONE_CAP:
            record_read_window_end(obs, state, 'drone_cap')
        choice = read_larva_choice(obs, state, cut, warren, workers, roaches)
        if choice is None:
            outcome = 'kept_larvae'
            break
        typ, purpose = choice
        if typ == 110:
            done = fund_production(obs, state, out, 110, purpose)
        else:
            done = produce(obs, state, out, typ, False)
        if not done:
            outcome = 'waiting_' + purpose
            break
        state['larva_cycle'] += 1
        outcome = 'produced'
    state['task_outcomes']['read_production'] = outcome
    return outcome


def allin_spine_site(obs, state, anchor, index, failures, natural_ready):
    """C04/AL2 placement: 5 toward the approach (4 while the natural is still finishing), lateral +/-2.5.
    After one no_effect the distance drops to 3; after two the site moves to the main-ward side at 3."""
    lateral = 2.5 if index % 2 == 0 else -2.5
    if failures >= 2:
        return toward(obs, anchor, obs['map']['start'], 3, lateral)
    distance = 3 if failures == 1 else 5 if natural_ready else 4
    return toward(obs, anchor, allin_approach_point(obs, state), distance, lateral)


def read_spine_goal(obs, state):
    """gen5 C02/R2: natural spines wanted under the read. One by default (ling-only evidence); a second only
    with roach or no-natural evidence (a/b/c) or an enemy army of >= 8 supply remembered within 30 s, and it may
    not be started after 250 s unless a visible enemy army is within 40 of a townhall."""
    evidence = state['allin'].get('evidence', [])
    strong = any(item in evidence for item in ['a_natural_absent', 'b_early_roach_warren', 'c_early_roach'])
    if not strong and recent_enemy_army_supply(state, 30) < 8:
        return 1
    if state['now'] <= 250 or visible_enemy_army_near_towns(obs, state, 40) > 0:
        return 2
    return 1


def allin_static_defense(obs, state, out):
    """Records the outcome of read_static_defense in task_outcomes (diagnostic for traces)."""
    outcome = read_static_defense(obs, state, out)
    state['task_outcomes']['allin_spine'] = outcome
    return outcome


def read_static_defense(obs, state, out):
    """gen5 C02/R2 (replaces gen4's two immediate spines). Spine 1 at the natural requires a ready natural,
    >= 18 effective workers, >= 190 s and >= 2 roaches queued or ready; spine 2 per read_spine_goal. A spine never
    displaces the Warren, supply or the first 4 roaches (their reservations are not in the outrank list until 4
    roaches exist). After a concede the retained 2 main-ramp spines apply. Returns the build outcome string."""
    if not allin_active(state) or not tech(obs, 89):
        return 'inactive'
    if not tech(obs, 97) and planned_structure_count(obs, state, 97) <= 0:
        return 'waiting_warren'
    nat = own_natural_town(obs, state)
    conceded = bool(state['allin'].get('conceded'))
    if not conceded:
        if not nat or nat['build_progress'] < 1:
            return 'waiting_natural'
        if effective_workers(obs, state, False) < 18 or state['now'] < 190 or count(obs, state, 110) < 2:
            return 'waiting_workers_time_or_roaches'
        anchor = position(nat)
        prefix = 'allin_spine_'
        goal = read_spine_goal(obs, state)
    else:
        anchor = main_ramp_point(obs, state)
        prefix = 'allin_ramp_spine_'
        goal = ALLIN_SPINES
    # 15 rather than 12: near-placement may shift a foundation a few cells from the requested point.
    existing = len(nearby(units(obs, 98), anchor, 15))
    requests = sum(r['type'] == 98 and r['status'] in ['submitted', 'ordered', 'placeholder_or_pending'] and distance2(r['point'], anchor) <= 225
                   for r in state['builds'].values())
    if existing + requests >= goal:
        return 'satisfied'
    index = existing + requests
    key = prefix + str(index)
    old = state['builds'].get(key)
    failures = min(2, old['attempt']) if old and old.get('outcome') == 'no_effect' else 0
    loc = allin_spine_site(obs, state, anchor, index, failures, True)
    outranks = [name for name in ALLIN_SPINE_OUTRANKS if name != 'allin_roach' or count(obs, state, 110) >= READ_FIRST_ROACHES]
    reservation = state['ledger']['reservation']
    if reservation in outranks and reservation != 'allin_spine':
        release_reservation(state)
        reservation = None
    owned = reservation in [None, 'allin_spine']
    outcome = build_structure(obs, state, out, 98, loc, key, 'near', None, owned)
    if outcome == 'submitted':
        milestone(state, 'allin_spine_intent_' + str(index), {'point': loc, 'attempt': state['builds'][key]['attempt'], 'goal': goal})
        if state['ledger']['reservation'] == 'allin_spine':
            release_reservation(state)
    elif outcome == 'waiting_resources' and owned and construction_workers(obs, state):
        reserve_item(state, 'allin_spine', production_cost(obs, 98)[0], 0)
    return outcome


# ---------------------------------------------------------------------------
# C04/C05: Overlord #1 natural read (S01), own-half Overlord posts (S02) and Zergling scouting cadence (S03).
# ---------------------------------------------------------------------------

def overlord_natural_scout(obs, state, out):
    """S01: the starting Overlord watches the enemy natural (9 toward our start), then the enemy main edge
    until 3:30, and returns to an own-half lane post; any anti-air within 11 sends it home at once."""
    s01 = state['s01']
    if s01.get('stage') == 'done':
        return
    now = state['now']
    if s01.get('tag') is None:
        overlords = ready(obs, [106])
        if not overlords:
            return
        s01.update(tag=overlords[0]['tag'], stage='natural', at=now)
    overlord = own_unit(obs, s01['tag'])
    if overlord is None:
        s01.update(stage='done', lost_at=now)
        return
    state['roles'][str(overlord['tag'])] = 'scout'
    nat = enemy_natural_point(obs, state)
    home_post = lane_point(obs, 0.35, 0)
    danger = [e for e in nearby(obs['enemy_units'], overlord, 11) if e['unit_type'] in ANTI_AIR]
    if danger and s01['stage'] in ['natural', 'main']:
        s01.update(stage='return', danger_at=now, danger_type=danger[0]['unit_type'])
    if s01['stage'] == 'natural':
        if state['allin']['natural'] is not None or now >= 175:
            s01.update(stage='main', at=now)
        else:
            command(obs, state, out, overlord, 'move', toward(obs, nat, obs['map']['start'], 9, 0), False)
            return
    if s01['stage'] == 'main':
        if now >= 210:
            s01.update(stage='return', at=now)
        else:
            enemy = enemy_start_point(obs)
            command(obs, state, out, overlord, 'move', toward(obs, enemy, obs['map']['start'], 10, 0), False)
            return
    if s01['stage'] == 'return':
        if distance2(overlord, home_post) <= 9:
            s01.update(stage='done', at=now)
            return
        command(obs, state, out, overlord, 'move', home_post, bool(danger))


def overlord_posts(obs, state):
    """S02: posts above each own base, our natural choke, third/fourth approaches and two lane points at 40%."""
    middle = obs['map']['center']
    posts = []
    towns = sorted(operational_townhalls(obs, state), key=lambda b: (distance2(b, obs['map']['start']), b['tag']))
    for index, base in enumerate(towns):
        posts.append({'key': 'base_' + str(base['tag']), 'point': toward(obs, base, middle, 2, 0)})
        if index == 1:
            posts.append({'key': 'choke_' + str(base['tag']), 'point': toward(obs, base, middle, 10, 0)})
        elif index >= 2:
            posts.append({'key': 'approach_' + str(base['tag']), 'point': toward(obs, base, middle, 12, 0)})
    for side in [-1, 1]:
        posts.append({'key': 'lane_' + str(side), 'point': lane_point(obs, 0.4, 12 * side)})
    return [p for p in posts if lane_projection(obs, p['point']) <= 0.45]


def overlord_post_actions(obs, state, out):
    """S02: after 4:00 untasked Overlords hold own-half posts; a post with anti-air within 11 is abandoned
    for 60 s; spare Overlords stay where they are when safe, else return above the nearest own base."""
    now = state['now']
    if now < 240:
        return
    tasked = [t['actor'] for t in state['tasks'].values() if t['status'] == 'traveling' and t.get('actor')]
    if state['s01'].get('stage') not in [None, 'done']:
        tasked.append(state['s01'].get('tag'))
    overlords = [u for u in ready(obs, [106]) if u['tag'] not in tasked and available_actor(state, u)]
    posts = [p for p in overlord_posts(obs, state) if state['post_backoff'].get(p['key'], 0) <= now]
    keys = [p['key'] for p in posts]
    assigned = state['overlord_posts']
    for tag_key in list(assigned.keys()):
        if assigned[tag_key] not in keys or not any(str(u['tag']) == tag_key for u in overlords):
            assigned.pop(tag_key)
    taken = list(assigned.values())
    for post in posts:
        if post['key'] in taken:
            continue
        free = [u for u in overlords if str(u['tag']) not in assigned]
        chosen = nearest(free, post['point'])
        if chosen:
            assigned[str(chosen['tag'])] = post['key']
            taken.append(post['key'])
    towns = operational_townhalls(obs, state)
    for overlord in overlords:
        key = str(overlord['tag'])
        danger = [e for e in nearby(obs['enemy_units'], overlord, 11) if e['unit_type'] in ANTI_AIR]
        post_key = assigned.get(key)
        if danger:
            if post_key:
                state['post_backoff'][post_key] = now + 60
                assigned.pop(key)
            retreat = position(nearest(towns, overlord)) if towns else position(obs['map']['start'])
            command(obs, state, out, overlord, 'move', toward(obs, retreat, nearest(danger, overlord), -3, 0), True)
            continue
        if post_key:
            goal = [p for p in posts if p['key'] == post_key][0]['point']
            if distance2(overlord, goal) > 4:
                command(obs, state, out, overlord, 'move', goal, False)
            continue
        if lane_projection(obs, overlord) > 0.45 and towns:
            base = nearest(towns, overlord)
            command(obs, state, out, overlord, 'move', toward(obs, base, obs['map']['start'], 3, (overlord['tag'] % 7) - 3), False)


def schedule_ling_scouting(obs, state):
    """S03: from 3:00 a Zergling visits the enemy natural/third (60 s revisit); from 6:00 one Zergling task
    rotates through enemy-half expansions not inspected for 90 s."""
    now = state['now']
    for index, base in enumerate(obs['map']['expansions']):
        if any(distance2(u, base) <= 64 for u in obs['own_units'] if not u['is_structure'] and u['tag'] > 0):
            state['expansion_seen'][str(index)] = now
    if allin_active(state) or now < 180:
        return
    add_scout_task(state, 'ling_natural', [enemy_natural_point(obs, state), enemy_third_point(obs, state)], 3, 'ground')
    if now < 360:
        return
    if any(t['purpose'].startswith('ling_rotation_') and t['status'] in ['requested', 'traveling', 'suspended'] for t in state['tasks'].values()):
        return
    enemy = enemy_start_point(obs)
    start = obs['map']['start']
    rows = [[index, base] for index, base in enumerate(obs['map']['expansions'])
            if distance2(base, enemy) < distance2(base, start) and now - state['expansion_seen'].get(str(index), -999) >= 90]
    if rows:
        index, base = min(rows, key=lambda r: (state['expansion_seen'].get(str(r[0]), -999), distance2(r[1], enemy), r[0]))
        add_scout_task(state, 'ling_rotation_' + str(index), [base], 4, 'ground')


# ---------------------------------------------------------------------------
# C03/C08: kill/loss accounting, defend episodes, remax and trade-based commit/disengage.
# ---------------------------------------------------------------------------

def record_combat_exchange(obs, state):
    """Per-tick resource value of enemy tags that vanished within 10 of our units (inferred kills) and of our
    own non-worker tags that vanished (losses). Both snapshots are rebuilt from current units every tick."""
    now = state['now']
    visible = [e['tag'] for e in obs['enemy_units']]
    own_tags = [u['tag'] for u in obs['own_units']]
    fighters = [u for u in obs['own_units'] if not u['is_structure'] and u['tag'] > 0]
    killed = 0
    for key, row in state['exchange_enemy'].items():
        if row['tag'] in visible:
            continue
        if any(distance2(u, row) <= 100 for u in fighters):
            killed += unit_value(row['unit_type'])
    lost = 0
    for key, row in state['exchange_own'].items():
        if row['tag'] not in own_tags:
            lost += unit_value(row['unit_type'])
    state['exchange'] = {'at': now, 'killed': killed, 'lost': lost}
    state['exchange_enemy'] = {str(e['tag']): {'tag': e['tag'], 'unit_type': e['unit_type'], 'x': e['x'], 'y': e['y']}
                               for e in obs['enemy_units'] if e['unit_type'] not in HARMLESS or e['unit_type'] == 106}
    counted = list(MOBILE) + [126, 106, 129, 98, 99] + list(BUILDINGS)
    state['exchange_own'] = {str(u['tag']): {'tag': u['tag'], 'unit_type': u['unit_type']}
                             for u in obs['own_units'] if u['tag'] > 0 and u['unit_type'] in counted and u['build_progress'] >= 1}
    if state['offense_cycles'] and state['mode'] in ['recon', 'advance', 'engage', 'contact_rendezvous', 'navigation_recovery', 'retreat']:
        cycle = state['offense_cycles'][-1]
        cycle['killed'] = cycle.get('killed', 0) + killed
        cycle['lost'] = cycle.get('lost', 0) + lost


def update_defend_episode(obs, state):
    """C03/M07: a defend episode spans home threats (>= 4 supply within 30 of a townhall, or defend mode) and
    ends after 5 s without any enemy army within 30. A won episode (killed >= 1.3 x lost, own army >= 60
    supply) schedules an immediate counter-launch."""
    now = state['now']
    episode = state['defend_episode']
    threat = state['home_defense'] or state['mode'] == 'defend'
    if threat and episode is None:
        episode = {'started_at': now, 'killed': 0, 'lost': 0, 'quiet_since': None, 'peak_threat': 0}
        state['defend_episode'] = episode
    if episode is None:
        return
    episode['killed'] += state['exchange']['killed']
    episode['lost'] += state['exchange']['lost']
    episode['peak_threat'] = max(episode['peak_threat'], state['home_threat_supply'])
    if threat or state['home_threat_supply'] > 0:
        episode['quiet_since'] = None
        return
    if episode['quiet_since'] is None:
        episode['quiet_since'] = now
    if now - episode['quiet_since'] < 5:
        return
    summary = dict(episode, ended_at=now)
    state['last_defend_episode'] = summary
    state['defend_episode'] = None
    army = combat_supply(ready(obs, MOBILE))
    if summary['killed'] > 0 and summary['killed'] >= 1.3 * summary['lost'] and army >= 60 and not allin_active(state):
        state['counter_launch_due'] = {'at': now, 'kind': 'counter', 'objective': None, 'objective_id': None}
        milestone(state, 'first_counter_launch_due', {'killed': summary['killed'], 'lost': summary['lost']})


def track_army_peak(obs, state):
    """C08/E03 remax bookkeeping: peak army supply since the last time we were maxed, and the worker count
    at the start of a remax (drones only replace losses during a remax)."""
    army = combat_supply(ready(obs, MOBILE))
    workers = effective_workers(obs, state, False)
    if obs['supply_used'] >= 180:
        state['army_peak'] = army
    else:
        state['army_peak'] = max(state['army_peak'], army)
    if not remax_active(obs, state):
        state['worker_peak'] = workers


def remax_active(obs, state):
    """C08/E03 rule 4: after a trade (army < 70% of its peak >= 60) with >= 600 minerals, until supply 180."""
    army = combat_supply(ready(obs, MOBILE))
    return state['army_peak'] >= 60 and army < 0.7 * state['army_peak'] and obs['minerals'] >= 600 and obs['supply_used'] < 180


def army_self_defense_threat(obs, state):
    """C03/M05: a relevant enemy group (>= 2 supply) within 12 of any army unit or within 20 of the rally, or
    any enemy army >= 4 supply within 30 of a townhall. Returns the enemy centre or None."""
    if state['home_defense'] and state.get('defend_target'):
        # gen5 C03: defend the attacked structure cluster, not the centre of every enemy near any townhall.
        return state['defend_target']['point']
    if state['home_defense'] and state.get('home_threat_point'):
        return state['home_threat_point']
    army = [u for u in ready(obs, MOBILE) if state['roles'].get(str(u['tag'])) in ['main', 'reinforcement']]
    enemies = [e for e in obs['enemy_units'] if not e['is_structure'] and weight(e) > 0]
    if not enemies:
        return None
    close = [e for e in enemies if any(distance2(e, u) <= 144 for u in army) or state['rally'] and distance2(e, state['rally']) <= 400]
    if enemy_army_supply(close) >= 2:
        return center(close, state['rally'])
    return None


def reset_engagement_record(state):
    state['engagement'] = {'committed': False, 'committed_at': None, 'entry_supply': 0, 'entry_ratio': None,
                           'low_ratio_since': None, 'hold_since': None, 'contact_at': None}


def engagement_committed(state):
    return bool(state['engagement'].get('committed'))


def local_engagement_metrics(obs, state, core, assessment):
    """C03/M04: local force ratio (allies within 12 of the contact, reinforcements within 20, Queens and statics
    near home) against the relevant contact enemies, and the engaged fraction of core supply."""
    contact = assessment['contact_point']
    relevant = assessment['relevant_enemy_tags']
    visible = [e for e in obs['enemy_units'] if e['tag'] in relevant]
    seen = [e['tag'] for e in visible]
    # C03/M03: remembered enemy mobile units within 18 of the contact seen <= 30 s ago (deduplicated by tag)
    # replace gen3's 'relevant tag, 10 s' memory filter. Relevant remembered structures (statics) stay 10 s.
    remembered = [e for e in state['enemy_mobile'].values()
                  if e['tag'] not in seen and state['now'] - e['seen'] <= 30 and weight(e) > 0 and distance2(e, contact) <= 324]
    remembered += [e for e in state['enemy_buildings'].values()
                   if e['tag'] in relevant and e['tag'] not in seen and state['now'] - e['seen'] <= 10]
    enemies = visible + remembered
    pool = [u for u in ready(obs, MOBILE) if str(u['tag']) not in state['injured'] and not is_morphing(u, state)]
    allies = [u for u in pool if distance2(u, contact) <= 144 and state['roles'].get(str(u['tag'])) in ['main', 'home', 'reinforcement']]
    allies += [u for u in pool if u not in allies and state['roles'].get(str(u['tag'])) == 'reinforcement' and distance2(u, contact) <= 400]
    towns = operational_townhalls(obs, state)
    near_home = any(distance2(contact, b) <= 900 for b in towns)
    close_home = any(distance2(contact, b) <= 625 for b in towns)
    if near_home:
        allies += nearby(ready(obs, [126, 98, 99]), contact, 14)
    score = score_force(allies, enemies, 1.0)
    reserve = unseen_enemy_reserve(obs, state, contact, visible, near_home)
    reserve_weight = reserve / VALUE_PER_WEIGHT
    ground_ratio = score['own_ground'] / (score['ground'] + reserve_weight) if score['ground'] + reserve_weight > 0 else 999
    ratio = min(ground_ratio, score['air_ratio'])
    supply = combat_supply(core)
    engaged = [u for u in core if any(distance2(u, e) <= (enemy_threat_range(e, u) + 2) * (enemy_threat_range(e, u) + 2) for e in visible)]
    return {'ratio': ratio, 'engaged_fraction': combat_supply(engaged) / max(1, supply), 'near_home': near_home,
            'close_home': close_home, 'supply': supply, 'enemy_value': score['enemy_total'] + reserve_weight,
            'own_value': score['own_total'], 'reserve': reserve, 'remembered': len(remembered)}


def unseen_enemy_reserve(obs, state, contact, visible, near_home):
    """C03/M03 unseen reserve R = max(0, 0.6 x E_floor(now) - visible enemy value), in resource value. Applied
    only for non-max launches (not max_trade / max_and_trade), away from our townhalls (> 30) and when the
    contact is within 25 of a remembered enemy townhall or the public enemy natural/start."""
    if near_home or state.get('launch_origin') == 'max_trade' or state.get('launch_reason') == 'max_and_trade':
        return 0
    sites = [enemy_natural_point(obs, state), enemy_start_point(obs)]
    sites += [e for e in state['enemy_buildings'].values() if e['unit_type'] in TOWNS]
    if not any(distance2(contact, s) <= 625 for s in sites):
        return 0
    visible_value = sum(unit_value(e['unit_type']) for e in visible if weight(e) > 0)
    return max(0, 0.6 * enemy_floor_value(state['now']) - visible_value)


def engagement_decision(obs, state, core, assessment):
    """C03/M04. Pre-commit (engaged < 25%): commit at ratio >= 1.0 (0.8 when maxed with a 1500/500 bank or
    within 25 of a townhall), hold <= 8 s at 0.7-1.0, disengage below 0.7. Committed: no retreat for 4 s,
    then retreat only after 3 s below 0.5 or below 30% of entry supply with ratio < 0.8. Never retreat
    within 30 of our townhalls. Returns 'clear', 'commit', 'hold' or 'retreat'."""
    now = state['now']
    record = state['engagement']
    if assessment['enemy_total'] <= 0:
        record['hold_since'] = None
        if record['committed'] and now - (record['contact_at'] if record['contact_at'] is not None else now) >= 5:
            reset_engagement_record(state)
        return 'clear'
    record['contact_at'] = now
    metrics = local_engagement_metrics(obs, state, core, assessment)
    record.update(ratio=metrics['ratio'], engaged_fraction=metrics['engaged_fraction'], near_home=metrics['near_home'],
                  reserve=metrics['reserve'])
    ratio = metrics['ratio']
    if not record['committed']:
        maxed = obs['supply_used'] >= 180 and obs['minerals'] >= 1500 and obs['vespene'] >= 500
        threshold = 0.8 if maxed or metrics['close_home'] else 1.0
        # C03/M03: the engaged-fraction commit needs ratio >= 0.7 unless near home; otherwise hold/disengage.
        engaged = metrics['engaged_fraction'] >= 0.25 and (ratio >= 0.7 or metrics['near_home'])
        if engaged or ratio >= threshold or metrics['near_home'] and ratio >= 0.7:
            record.update(committed=True, committed_at=now, entry_supply=metrics['supply'], entry_ratio=ratio,
                          low_ratio_since=None, hold_since=None, decision_reason='commit_engaged' if engaged else 'commit_ratio')
            return 'commit'
        if ratio >= 0.7:
            if record['hold_since'] is None:
                record['hold_since'] = now
            if now - record['hold_since'] < 8:
                record['decision_reason'] = 'precommit_hold'
                return 'hold'
            record['decision_reason'] = 'hold_expired_without_reinforcement'
        else:
            record['decision_reason'] = 'precommit_ratio_below_0_7'
        if metrics['near_home']:
            record.update(committed=True, committed_at=now, entry_supply=metrics['supply'], entry_ratio=ratio,
                          low_ratio_since=None, hold_since=None, decision_reason='near_home_no_retreat')
            return 'commit'
        record['hold_since'] = None
        return 'retreat'
    if ratio < 0.5:
        if record['low_ratio_since'] is None:
            record['low_ratio_since'] = now
    else:
        record['low_ratio_since'] = None
    if metrics['near_home'] or now - record['committed_at'] < 4:
        return 'commit'
    if record['low_ratio_since'] is not None and now - record['low_ratio_since'] >= 3:
        record['decision_reason'] = 'committed_ratio_below_0_5_for_3s'
        return 'retreat'
    if metrics['supply'] < 0.3 * max(1, record['entry_supply']) and ratio < 0.8:
        record['decision_reason'] = 'committed_core_below_30pct'
        return 'retreat'
    return 'commit'


def retreat_conversion(obs, state, core, loc):
    """C03/M06: a retreat moves for at most 8 s. After 4 s, enemies within 8 of >= 25% of the retreating
    supply turn it into a defend fight; after 8 s it becomes defend (threat present near home) or regroup."""
    now = state['now']
    elapsed = now - state['mode_at']
    rows = [u for u in ready(obs, MOBILE) if u['tag'] in state['core']]
    supply = combat_supply(rows)
    if elapsed >= 4 and rows:
        chased = [u for u in rows if any(weight(e) > 0 and distance2(e, u) <= 64 for e in obs['enemy_units'])]
        if combat_supply(chased) >= 0.25 * max(1, supply):
            enemies = [e for e in obs['enemy_units'] if weight(e) > 0 and any(distance2(e, u) <= 64 for u in chased)]
            state['defend_point'] = center(enemies, loc)
            state['home_point'] = state['defend_point']
            enter_mode(state, 'defend', 'retreat_chased_fight')
            return True
    if elapsed >= 8:
        destination = state.get('retreat_point', state['rally'])
        home = any(distance2(destination, b) <= 900 for b in operational_townhalls(obs, state))
        threat = army_self_defense_threat(obs, state)
        if threat and home:
            state['defend_point'] = threat
            state['home_point'] = threat
            enter_mode(state, 'defend', 'retreat_time_limit_home_fight')
            return True
        state['rally'] = loc if rows and safe(state, loc, 10) else destination
        state['rally_version'] += 1
        state['regroup_coherent_since'] = None
        if state['offense_cycles']:
            state['offense_cycles'][-1]['retreat_arrived_at'] = now
        enter_mode(state, 'regroup', 'retreat_time_limit')
        return True
    return False


# ---------------------------------------------------------------------------
# C03/C04/C08: launches (counter, punish, max-and-trade, anti-stall) and their guards.
# ---------------------------------------------------------------------------

def set_objective(state, identity, loc, origin):
    state['objective'] = {'id': identity, 'point': position(loc), 'origin': origin, 'selected_at': state['now']}
    state['waypoint'] = None
    state['objective_staged'] = False
    state['waypoint_reached_at'] = None
    state['hold_since'] = None
    state['march_progress'] = None
    state['cohesion_episode'] = None


def nearest_enemy_base_objective(obs, state):
    """M07/C08: the remembered enemy townhall nearest our forward base, else the enemy natural, else its start."""
    forward = forward_base_point(obs, state)
    towns = [e for e in state['enemy_buildings'].values() if e['unit_type'] in TOWNS]
    if towns:
        e = min(towns, key=lambda r: (distance2(r, forward), r['tag']))
        return {'id': 'building_' + str(e['tag']), 'point': position(e), 'origin': 'memory'}
    if state['now'] - state['searched'].get('enemy_natural', {}).get('at', -999) >= 60:
        return {'id': 'enemy_natural', 'point': enemy_natural_point(obs, state), 'origin': 'public_map'}
    return {'id': 'public_0', 'point': enemy_start_point(obs), 'origin': 'public'}


def launch_army(obs, state, core, kind, reason):
    """Shared launch transition (parent launch block plus C08 launch bookkeeping)."""
    now = state['now']
    finish_engagement(obs, state, 'new_launch')
    suspend_detection_contact(state, 'new_launch')
    reset_engagement_record(state)
    state['core'] = [u['tag'] for u in core]
    for unit in core:
        state['roles'][str(unit['tag'])] = 'main'
    state['launch_kind'] = 'assault' if kind in ['counter', 'punish', 'max_trade'] else kind
    # C02/C03: the origin kind/reason gate the unseen reserve (not applied to max-and-trade launches).
    state['launch_origin'] = kind
    state['launch_reason'] = reason
    record_launch(obs, state, core, kind, reason)
    state['offense']['launches'] += 1
    state['offense']['last_effect'] = now
    state['route_version'] += 1
    state['last_launch_at'] = now
    state.update(waypoint=None, core_samples=[], cohesion_episode=None, contact_rendezvous=None,
                 air_rendezvous=None, bad_ratio_since=None, hold_since=None)
    start_march_progress(state, core)
    enter_mode(state, 'advance' if state['launch_kind'] == 'assault' else 'recon', reason)
    state['offense_cycles'].append({'launch_at': now, 'launch_kind': kind, 'tags': list(state['core']),
        'objective': state['objective']['id'], 'epoch': state['route_version'], 'killed': 0, 'lost': 0})


def record_launch(obs, state, core, kind, reason):
    """C02: every launch writes {kind, reason, supply, v_own, e_est, objective}. The first launch is a milestone;
    later ones are kept in launch_records, a recent window of 8 (older entries are never read)."""
    estimate = state.get('army_estimate') or {}
    detail = {'at': state['now'], 'kind': kind, 'reason': reason, 'supply': combat_supply(core),
              'v_own': army_value(core), 'e_est': estimate.get('e_est', 0), 'e_mem': estimate.get('e_mem', 0),
              'objective': state['objective']['id'] if state['objective'] else None}
    milestone(state, 'launch', detail)
    records = state.setdefault('launch_records', [])
    records.append(detail)
    state['launch_records'] = records[-8:]


def launch_blocked(state):
    """A05/C08 guards: no launch within 20 s of a retreat, during rebuild_until, or for 60 s after two
    consecutive launches that lost more than 1.5x what they killed (phase fallback)."""
    now = state['now']
    if now - state['last_retreat_at'] < 20 or now < state['rebuild_until'] or now < state['launch_hold_until']:
        return True
    cycles = [c for c in state['offense_cycles'] if c.get('retreat_at') is not None or c.get('retreat_arrived_at') is not None]
    if len(cycles) >= 2:
        last = cycles[-2:]
        if all(c.get('lost', 0) > 1.5 * max(1, c.get('killed', 0)) and c.get('lost', 0) >= 500 for c in last):
            if state.get('failed_trade_epoch') != last[-1]['epoch']:
                state['failed_trade_epoch'] = last[-1]['epoch']
                state['launch_hold_until'] = now + 60
                return True
    return False


def counter_launch(obs, state):
    """M07 counter-launch / A01-punish: skip home_cover, regroup timers and rebuild_until; valid for 20 s."""
    due = state.get('counter_launch_due')
    if not due:
        return False
    now = state['now']
    if now - due['at'] > 20:
        state['counter_launch_due'] = None
        return False
    army = main_eligible(obs, state)
    if due['kind'] == 'punish':
        army = [u for u in ready(obs, [110]) if not is_morphing(u, state) and str(u['tag']) not in state['injured']]
        needed = 20
    else:
        needed = 40
    if combat_supply(army) < needed:
        return False
    if due.get('objective') is not None:
        set_objective(state, due['objective_id'], due['objective'], 'public_map')
    else:
        choice = nearest_enemy_base_objective(obs, state)
        set_objective(state, choice['id'], choice['point'], choice['origin'])
    state['counter_launch_due'] = None
    launch_army(obs, state, army, due['kind'], due['kind'] + '_launch_after_defense')
    return True


def max_trade_launch(obs, state):
    """C08: at >= 180 supply (>= 170 with 1500 minerals), >= 100 eligible army supply, home quiet >= 10 s,
    cohesion >= 0.6 and mean HP >= 0.7 -> assault without the home-cover rule. Anti-stall: >= 150 supply,
    no launch for 150 s and home quiet >= 20 s -> recon toward the nearest remembered enemy base."""
    now = state['now']
    army = main_eligible(obs, state)
    ground = [u for u in army if not u['is_flying']]
    supply = combat_supply(army)
    if not ground or supply <= 0:
        return None
    anchor = occupied_anchor(ground, state['rally'])
    group = nearby(army, anchor, 20)
    cohesion = combat_supply(nearby(army, anchor, 16)) / max(1, supply)
    mean_hp = sum(health(u) * SUPPLY.get(str(u['unit_type']), 0) for u in army) / max(1, supply)
    maxed = obs['supply_used'] >= 180 or obs['supply_used'] >= 170 and obs['minerals'] >= 1500
    state['max_trade_metrics'] = {'supply': supply, 'cohesion': cohesion, 'health': mean_hp, 'maxed': maxed}
    if maxed and supply >= 100 and state['home_quiet'] >= 10 and cohesion >= 0.6 and mean_hp >= 0.7:
        choice = nearest_enemy_base_objective(obs, state)
        set_objective(state, choice['id'], choice['point'], choice['origin'])
        return {'kind': 'max_trade', 'core': group, 'reason': 'max_and_trade'}
    # C02/M02(f): anti-stall now needs a 60-supply group (gen3 used 24).
    if obs['supply_used'] >= 150 and now - state['last_launch_at'] >= 150 and state['home_quiet'] >= 20 and combat_supply(group) >= 60:
        choice = nearest_enemy_base_objective(obs, state)
        set_objective(state, choice['id'], choice['point'], choice['origin'])
        return {'kind': 'recon', 'core': group, 'reason': 'anti_stall_150s'}
    # C02/M02(g): time guarantee from 15:00, 180 s after the last launch, with >= 80 army supply and 20 s quiet.
    if now >= 900 and now - state['last_launch_at'] >= 180 and supply >= 80 and state['home_quiet'] >= 20:
        choice = nearest_enemy_base_objective(obs, state)
        set_objective(state, choice['id'], choice['point'], choice['origin'])
        # A spread-out army launches as a whole rather than as a small anchor group.
        return {'kind': 'assault', 'core': group if combat_supply(group) >= 60 else army, 'reason': 'time_guarantee'}
    return None


# ---------------------------------------------------------------------------
# C06/E07: bank-driven spending ladder (static defense per base, macro Hatchery, third Evolution Chamber).
# ---------------------------------------------------------------------------

def bank_spending(obs, state, out):
    """E07 ladder when minerals > 1000 and supply >= 180 (expansion is handled by growth_expansion_due/E05):
    statics per mining base, one extra macro Hatchery at >= 1500 with < 3 larvae, a third Evolution Chamber
    for melee upgrades at > 1000 gas. Statics also go up at a newly completed base when the bank is >= 400."""
    if state['pressure'] or allin_active(state) or not tech(obs, 89):
        return
    now = state['now']
    for town in operational_townhalls(obs, state):
        state['base_completed_at'].setdefault(str(town['tag']), now)
    if bank_static_defense(obs, state, out):
        return
    ladder = obs['minerals'] > 1000 and obs['supply_used'] >= 180
    if ladder and obs['minerals'] >= 1500 and len(units(obs, 151)) < 3 and now - state['bank_macro_at'] > 60 and state['bank_macro_count'] < 2:
        bases = operational_townhalls(obs, state)
        if bases:
            key = 'macro_hatch_bank_' + str(state['bank_macro_count'])
            old = state['builds'].get(key)
            loc = home_placement(obs, state, bases[0], 86, old['attempt'] if old else 0)
            if build_structure(obs, state, out, 86, loc, key, 'near', None, False) == 'submitted':
                state['builds'][key]['macro'] = True
                state['bank_macro_at'] = now
                state['bank_macro_count'] += 1
                return
    if ladder and obs['vespene'] > 1000 and tech(obs, 93):
        ensure_building(obs, state, out, 90, 3, False)


def bank_static_defense(obs, state, out):
    """E07(2)/K02: 1 Spore + 1 Spine per mining base, 2 Spines at the two bases nearest the enemy start.
    Spines 5.5 toward the map centre, Spores 3 toward the minerals, only at completed townhalls (creep);
    after 2 placement failures the point moves 2 cells closer. One build per tick."""
    now = state['now']
    ladder = obs['minerals'] > 1000 and obs['supply_used'] >= 180
    enemy = enemy_start_point(obs)
    bases = sorted([b for b in state['bases'] if b['resource_capable'] and b['safe']], key=lambda b: (distance2(b, enemy), b['tag']))
    front = [b['tag'] for b in bases[:2]]
    towns = operational_townhalls(obs, state)
    for base in bases:
        town = own_unit(obs, base['tag'])
        if not town or town['build_progress'] < 1:
            continue
        fresh = now - state['base_completed_at'].get(str(base['tag']), -999) <= 90 and len(towns) >= 3 and obs['minerals'] >= 400
        if not ladder and not fresh:
            continue
        for typ in [99, 98]:
            wanted = (2 if base['tag'] in front else 1) if typ == 98 else 1
            existing = len(nearby(units(obs, typ), base, 12))
            requests = sum(r['type'] == typ and distance2(r['point'], base) <= 144 and r['status'] in ['submitted', 'ordered', 'placeholder_or_pending']
                           for r in state['builds'].values())
            if existing + requests >= wanted:
                continue
            key = 'bank_static_' + str(base['tag']) + '_' + str(typ) + '_' + str(existing)
            old = state['builds'].get(key)
            closer = 2 if old and old.get('outcome') == 'no_effect' and old['attempt'] >= 2 else 0
            patches = [p for p in obs['neutral_units'] if p['tag'] in base['patches']]
            goal = obs['map']['center'] if typ == 98 else center(patches, base)
            loc = toward(obs, base, goal, (5.5 if typ == 98 else 3) - closer, 2.5 if existing % 2 == 0 else -2.5)
            if build_structure(obs, state, out, typ, loc, key, 'near', None, False) == 'submitted':
                return True
    return False


# ---------------------------------------------------------------------------
# gen5 C03: defend target (M-DEFEND), grouped reinforcements (M-GROUP), leash (M-LEASH), Queens (M-QUEEN).
# ---------------------------------------------------------------------------

def enemy_reach(enemy):
    return max(GROUND_RANGE.get(str(enemy['unit_type']), 1), AIR_RANGE.get(str(enemy['unit_type']), 0))


def threat_clusters(obs, state):
    """M-DEFEND clusters (single link, radius 8) of visible weight>0 enemies within 25 of an own townhall or 12
    of an own structure, or within reach + 2 of an own point damaged in the last 3 s. Score = enemy weight sum x
    (2 when damaging a structure or drone) + stake (townhall 4, Pool/Warren/Hydra Den 3 within 10, 0.5 per drone
    within 8). Computed from the current observation only (nothing stored)."""
    own = [u for u in obs['own_units'] if u['tag'] > 0]
    towns = [u for u in own if u['unit_type'] in TOWNS and u['build_progress'] > 0]
    structures = [u for u in own if u['is_structure']]
    drones = [u for u in own if u['unit_type'] == 104]
    points = state['damage_points']
    rows = []
    for e in obs['enemy_units']:
        if weight(e) <= 0:
            continue
        reach = enemy_reach(e) + 2
        damaged = [p for p in points if distance2(e, p) <= reach * reach]
        near = any(distance2(e, t) <= 625 for t in towns) or any(distance2(e, u) <= 144 for u in structures)
        if near or damaged:
            rows.append({'unit': e, 'damaging': any(p.get('stake') for p in damaged)})
    clusters = []
    for row in sorted(rows, key=lambda r: r['unit']['tag']):
        e = row['unit']
        matching = [c for c in clusters if any(distance2(e, m) <= 64 for m in c['members'])]
        if matching:
            first = matching[0]
            first['members'].append(e)
            first['damaging'] = first['damaging'] or row['damaging']
            for other in matching[1:]:
                first['members'].extend(other['members'])
                first['damaging'] = first['damaging'] or other['damaging']
                clusters.remove(other)
        else:
            clusters.append({'members': [e], 'damaging': row['damaging']})
    result_rows = []
    for c in clusters:
        middle = center(c['members'], obs['map']['start'])
        stake = 0
        for u in structures:
            if distance2(u, middle) <= 100:
                stake += 4 if u['unit_type'] in TOWNS else 3 if u['unit_type'] in TECH_STAKE_TYPES else 0
        stake += 0.5 * len(nearby(drones, middle, 8))
        threat = sum(weight(m) for m in c['members'])
        result_rows.append({'x': middle['x'], 'y': middle['y'], 'tags': sorted(m['tag'] for m in c['members']),
                            'members': c['members'], 'damaging': c['damaging'], 'threat': threat,
                            'score': threat * (2 if c['damaging'] else 1) + stake})
    return result_rows


def update_defend_target(obs, state):
    """M-DEFEND with hysteresis. state['defend_target'] = {x, y, point, cluster_tags, chosen_at, score,
    clear_since} or None. The chosen cluster is tracked by members within 10 of the stored point (the point
    follows it only after it moved > 3, so orders do not jitter). The choice is kept >= 8 s unless the cluster
    has had no enemy within 10 for 2 s or another cluster scores >= 2x; after 8 s a strictly higher score wins.
    The 2x override also needs a score gap >= 2 (calibration against single-ling flicker).
    Milestones defend_target_switch_<n> (first 6) record {from, to, score}."""
    now = state['now']
    clusters = threat_clusters(obs, state)
    current = state['defend_target']
    best = max(clusters, key=lambda c: (c['score'], -c['tags'][0])) if clusters else None
    match = None
    if current:
        # Identity first (most shared enemy tags), else the cluster nearest the stored point within 10.
        shared = [[sum(tag in current['cluster_tags'] for tag in c['tags']), c] for c in clusters]
        shared = [row for row in shared if row[0] > 0]
        if shared:
            match = max(shared, key=lambda row: (row[0], row[1]['score'], -row[1]['tags'][0]))[1]
        else:
            close = [c for c in clusters if any(distance2(m, current) <= 100 for m in c['members'])]
            match = min(close, key=lambda c: (distance2(c, current), c['tags'][0])) if close else None
        if match:
            if distance2(match, current) > 9:
                current.update(x=match['x'], y=match['y'], point=point(obs, match['x'], match['y']))
            current.update(cluster_tags=match['tags'], score=match['score'], threat=match['threat'], clear_since=None)
        else:
            if current['clear_since'] is None:
                current['clear_since'] = now
            if now - current['clear_since'] >= DEFEND_CLEAR_SECONDS:
                state['defend_target'] = None
                state['defend_join'] = {}
                current = None
    if current and best and best is not match:
        held = now - current['chosen_at'] >= DEFEND_HOLD_SECONDS
        doubled = best['score'] >= DEFEND_SWITCH_FACTOR * max(0.01, current['score']) and best['score'] - current['score'] >= DEFEND_SWITCH_GAP
        if doubled or held and best['score'] > (match['score'] if match else 0):
            switch_defend_target(obs, state, current, best)
            return state['defend_target']
    if current is None and best:
        switch_defend_target(obs, state, None, best)
    return state['defend_target']


def switch_defend_target(obs, state, previous, cluster):
    state['defend_switch_count'] += 1
    record = {'x': cluster['x'], 'y': cluster['y'], 'point': point(obs, cluster['x'], cluster['y']),
              'cluster_tags': cluster['tags'], 'chosen_at': state['now'], 'score': cluster['score'],
              'threat': cluster['threat'], 'clear_since': None, 'local': None, 'engageable': None}
    if previous:
        milestone(state, 'defend_target_switch_' + str(min(state['defend_switch_count'], 6)),
                  {'from': [round(previous['x'], 1), round(previous['y'], 1)], 'to': [round(cluster['x'], 1), round(cluster['y'], 1)], 'score': cluster['score']})
        state['defend_join'] = {}
    else:
        milestone(state, 'defend_target_first', {'to': [round(cluster['x'], 1), round(cluster['y'], 1)], 'score': cluster['score']})
    state['defend_target'] = record


def defend_enemies(obs, state):
    """Visible enemies (weight > 0) within 12 of the defend point."""
    goal = state['defend_target']
    return [e for e in obs['enemy_units'] if weight(e) > 0 and distance2(e, goal) <= 144]


def defend_local_assessment(obs, state):
    """Force at the defend point (own army, Queens and spines within 12, with structures and drones there as
    protected allies), margin 1.0; cached in the defend record for the current tick."""
    goal = state['defend_target']
    cached = goal.get('local')
    if cached and cached['at'] == state['now']:
        return cached
    allies = nearby(ready(obs, list(MOBILE) + [126, 98, 99]), goal, 12)
    protected = nearby([u for u in obs['own_units'] if u['tag'] > 0 and (u['is_structure'] or u['unit_type'] == 104)], goal, 12)
    enemies = defend_enemies(obs, state)
    assessment = score_force(allies + protected, enemies, 1.0)
    ratio = min(assessment['ground_ratio'], assessment['air_ratio'])
    goal['local'] = {'at': state['now'], 'favorable': assessment['favorable'], 'ratio': ratio}
    return goal['local']


def defend_staging_point(obs, state):
    """M-GROUP staging: the own townhall nearest the defend point that is more than 12 from it (own-base side).
    None when no such townhall exists (one-base game): units then join directly."""
    goal = state['defend_target']
    towns = [t for t in operational_townhalls(obs, state) if distance2(t, goal) > 144]
    town = nearest(towns, goal)
    return toward(obs, town, goal, 3, 0) if town else None


def defend_engageable(obs, state, unit):
    """M-LEASH engagement set: enemies this unit can hit within 12 of the defend point, within 9 of any own
    structure, or within reach + 2 of an own point damaged in the last 3 s. The unit-independent part is
    computed once per tick and cached (as enemy tags) in the defend record."""
    record = state['defend_target']
    cache = record.get('engageable')
    if not cache or cache['at'] != state['now']:
        structures = [u for u in obs['own_units'] if u['is_structure'] and u['tag'] > 0]
        tags = []
        for e in obs['enemy_units']:
            if weight(e) <= 0 and e['unit_type'] not in WORKERS:
                continue
            reach = enemy_reach(e) + 2
            if (distance2(e, record) <= 144 or any(distance2(e, u) <= 81 for u in structures)
                    or any(distance2(e, p) <= reach * reach for p in state['damage_points'])):
                tags.append(e['tag'])
        cache = {'at': state['now'], 'tags': tags}
        record['engageable'] = cache
    return [e for e in obs['enemy_units'] if e['tag'] in cache['tags'] and can_hit(unit, e)]


def enemies_retreating(state, enemies):
    """Every listed enemy moved since its previous sighting and not toward our start (memory rows)."""
    rows = [state['enemy_mobile'].get(str(e['tag'])) for e in enemies]
    return bool(rows) and all(r and not r.get('toward_home') and r.get('stationary_since') == state['now'] for r in rows)


def defend_group_gate(obs, state, out, unit, goal, distance):
    """M-GROUP: True when the unit must keep gathering (it already received its staging order). A unit within
    12, already joined, or facing a favorable local assessment joins directly; otherwise it waits at the
    staging point (within 10) until >= 4 combat units or 6 supply are there, then the whole group joins (defend_join)."""
    key = str(unit['tag'])
    if distance <= 12:
        state['defend_join'].pop(key, None)
        return False
    if distance <= 15 or key in state['defend_join']:
        return False
    if defend_local_assessment(obs, state)['favorable']:
        return False
    staging = defend_staging_point(obs, state)
    if staging is None:
        return False
    gathered = [u for u in ready(obs, MOBILE) if distance2(u, staging) <= 100 and distance2(u, goal) > 225
                and state['roles'].get(str(u['tag'])) not in ['scout', 'raid', 'escort', 'morph', 'injured']]
    if (len(gathered) >= 4 or combat_supply(gathered) >= 6) and distance2(unit, staging) <= 100:
        for member in gathered:
            state['defend_join'][str(member['tag'])] = state['now']
        return False
    if distance2(unit, staging) > 9:
        attack_move(obs, state, out, unit, staging)
    return True


def defend_control(obs, state, out, unit, packets, core_center):
    """gen5 C03 control of home defenders while a defend target exists (standard and read branches):
    group before joining a losing fight, never chase beyond 12 of the nearest own structure toward the enemy
    (unless local ratio >= 1.5 and the enemy retreats), shoot in range, else attack-move to the nearest
    engageable enemy, else to the defend point."""
    goal = state['defend_target']['point']
    distance = square_root(distance2(unit, goal))
    engageable = defend_engageable(obs, state, unit)
    close = nearby(engageable, unit, 12)
    if not close and defend_group_gate(obs, state, out, unit, goal, distance):
        return
    structures = [u for u in obs['own_units'] if u['is_structure'] and u['tag'] > 0]
    anchor = nearest(structures, unit)
    if anchor and distance2(unit, anchor) > 144 and lane_projection(obs, unit) > lane_projection(obs, anchor) and distance > 12:
        local = defend_local_assessment(obs, state)
        if not (local['ratio'] >= 1.5 and enemies_retreating(state, close)):
            command(obs, state, out, unit, 'move', goal, False)
            return
    if close:
        if ling_surround(obs, state, out, unit, close, core_center):
            return
        victim = choose_weapon_target(obs, state, unit, close, packets)
        if victim:
            command(obs, state, out, unit, 'attack', target(victim), False)
            return
        attack_move(obs, state, out, unit, position(nearest(close, unit)))
        return
    if engageable and distance <= 12:
        attack_move(obs, state, out, unit, position(nearest(engageable, unit)))
        return
    if distance > 4:
        attack_move(obs, state, out, unit, goal)


def defend_injectors(obs, state):
    """M-QUEEN: one injector per townhall not under threat (more than 15 from the defend point) stays home."""
    goal = state['defend_target']
    keep = []
    for key, base_tag in state['queen_roles'].items():
        base = own_unit(obs, base_tag)
        if base and distance2(base, goal) > 225:
            keep.append(int(key))
    return keep


def defend_queen_control(obs, state, out, queen, packets):
    """gen5 C03/M-QUEEN, in every game. With a defend point within 30 every Queen except the untouched-base
    injectors joins: she engages when the local assessment (spines included) is favorable or the threat is on
    her own Hatchery; otherwise she shoots only what is in range and waits within 3 of a spine at the point or
    at the staging townhall (transfusion runs first in queen_actions). Without a defend target the read's
    spare-Queen hold (allin_queen_control) applies. Returns True when it issued or kept control."""
    record = state.get('defend_target')
    if record and distance2(queen, record) <= 900 and queen['tag'] not in defend_injectors(obs, state):
        goal = record['point']
        own_base = own_unit(obs, state['queen_roles'].get(str(queen['tag'])))
        on_own = bool(own_base and distance2(own_base, goal) <= 225)
        local = defend_local_assessment(obs, state)
        near = [e for e in nearby(obs['enemy_units'], queen, 10) if can_hit(queen, e) and weight(e) > 0]
        group = [e for e in defend_enemies(obs, state) if can_hit(queen, e)]
        if on_own or local['favorable']:
            victim = choose_weapon_target(obs, state, queen, near + [e for e in group if e not in near], packets)
            if victim:
                command(obs, state, out, queen, 'attack', target(victim), False)
            else:
                attack_move(obs, state, out, queen, center(group, goal) if group else goal)
            return True
        victim = choose_weapon_target(obs, state, queen, near, packets) if near else None
        if victim:
            command(obs, state, out, queen, 'attack', target(victim), False)
            return True
        spines = nearby(ready(obs, [98]), goal, 12)
        wait = position(nearest(spines, queen)) if spines else defend_staging_point(obs, state)
        if wait is None:
            attack_move(obs, state, out, queen, goal)
        elif distance2(queen, wait) > 9:
            command(obs, state, out, queen, 'move', wait, False)
        return True
    return allin_queen_control(obs, state, out, queen, packets)


# ---------------------------------------------------------------------------
# C09: relevance-based state pruning (ported from gen2). Each rule deletes only records no branch reads.
# ---------------------------------------------------------------------------

def prune_own_unit_records(obs, state):
    """Own-unit records: SC2 never reuses tags. A unit counts as gone after 30 s unseen (gas workers vanish briefly)."""
    now = state['now']
    alive = [str(u['tag']) for u in obs['own_units']]
    seen = state['own_last_seen']
    for key in alive:
        seen[key] = now
    for key, at in list(seen.items()):
        if now - at > 30:
            seen.pop(key)
    for collection in ['worker_history', 'inject_locks', 'heal_locks', 'morph_lineage', 'damage_accumulators',
                       'builder_recovery', 'detector_orders', 'reinforcement_history', 'transit_members',
                       'structure_damage', 'spacing_steps', 'ling_flanks', 'base_initial_minerals', 'base_completed_at']:
        rows = state.get(collection, {})
        for key in list(rows.keys()):
            if key not in seen:
                rows.pop(key)
    # gen5 C03: join marks only matter while a defend target exists; otherwise they are never read again.
    if not state.get('defend_target'):
        state['defend_join'] = {}
    for collection in ['gas_staffing', 'gas_discrepancy', 'gas_targets', 'overlord_posts', 'defend_join']:
        rows = state.get(collection, {})
        for key in list(rows.keys()):
            if key not in alive:
                rows.pop(key)
    for key, held in list(state['attack_targets'].items()):
        if key not in alive or now - held.get('checked_at', held['at']) > 10:
            state['attack_targets'].pop(key)
    for key, flank in list(state.get('ling_flanks', {}).items()):
        if now - flank['at'] > 30:
            state['ling_flanks'].pop(key)
    for key, at in list(state.get('spacing_steps', {}).items()):
        if now - at > 30:
            state['spacing_steps'].pop(key)
    for key in list(state['creep_connections'].keys()):
        if key.startswith('connection_') and key[11:] not in seen:
            state['creep_connections'].pop(key)
    for key, wave in list(state['waves'].items()):
        for tag_key in list(wave['members'].keys()):
            if tag_key not in alive or int(tag_key) not in wave['tags']:
                wave['members'].pop(tag_key)
        wave['tags'] = [t for t in wave['tags'] if str(t) in wave['members']]
        if not wave['tags']:
            state['waves'].pop(key)


def prune_scout_tasks(obs, state):
    """Keep live tasks and the latest record of each purpose while its revisit/backoff timer can still gate re-adding."""
    now = state['now']
    for task in state['tasks'].values():
        if task['purpose'] == 'local_discovery' and task['status'] == 'reached':
            state['scout_done']['local_discovery'] = True
    latest = {}
    for task in state['tasks'].values():
        if task['purpose'] not in latest or task['at'] > latest[task['purpose']]['at']:
            latest[task['purpose']] = task
    for key, task in list(state['tasks'].items()):
        if task['status'] in ['traveling', 'suspended']:
            continue
        newest = latest.get(task['purpose']) is task
        timer = max(task.get('revisit_at', 0), task.get('backoff_until', 0))
        if newest and task['status'] == 'requested' and now - task['at'] <= 180:
            continue
        if newest and task['status'] != 'requested' and now <= timer + 30:
            continue
        state['tasks'].pop(key)
    if state.get('local_discovery_task') and state['local_discovery_task'] not in state['tasks']:
        state['local_discovery_task'] = None
    state['scout_failures'] = [f for f in state['scout_failures'] if now - f['at'] <= 180]
    for key, crumb in list(state['breadcrumbs'].items()):
        if now - crumb['at'] > 180:
            state['breadcrumbs'].pop(key)
    cluster_ids = [c['id'] for c in state['clusters']]
    task_clusters = [t.get('resource_cluster') for t in state['tasks'].values()]
    for key, record in list(state['resource_inspections'].items()):
        if key not in cluster_ids and key not in task_clusters and now > record.get('reinspect_at', 0) + 60:
            state['resource_inspections'].pop(key)
    for key, until in list(state['post_backoff'].items()):
        if now >= until:
            state['post_backoff'].pop(key)


def prune_histories_and_timers(obs, state):
    """History windows no decision reads beyond these horizons, expired timers and stale version caches."""
    now = state['now']
    alive_ints = [u['tag'] for u in obs['own_units']]
    state['engagement_history'] = [e for e in state['engagement_history'] if now - e.get('ended_at', now) <= 300]
    state['detector_assignment_history'] = [e for e in state['detector_assignment_history'] if now - e.get('at', now) <= 120]
    state['obligation_history'] = [e for e in state['obligation_history'] if now - e.get('released_at', now) <= 60]
    state['construction_outcomes'] = [e for e in state['construction_outcomes'] if now - e.get('at', now) <= 120]
    state['navigation_history'] = [e for e in state['navigation_history'] if now - e.get('at', now) <= 120]
    state['offense_cycles'] = state['offense_cycles'][-5:]
    state['safe_army_points'] = [p for p in state['safe_army_points'] if now - p['at'] <= 240]
    state['stealth_points'] = [p for p in state['stealth_points'] if p['status'] != 'expired_caution' or now - p['last_evidence'] <= 300]
    for key, fact in list(state['confirmed_stealth'].items()):
        if now - fact['seen'] > 180:
            state['confirmed_stealth'].pop(key)
    marker_ids = [p['id'] for p in state['stealth_points']] + ['known_' + key for key in state['confirmed_stealth']]
    for key in list(state['marker_inspections'].keys()):
        if key not in marker_ids:
            state['marker_inspections'].pop(key)
    for key, cast in list(state['casts'].items()):
        if cast['caster'] not in alive_ints and now - cast['at'] > 10 or now - cast['at'] > 120:
            state['casts'].pop(key)
    for key, backoff in list(state['cast_backoff'].items()):
        if now >= backoff.get('until', 0) + 30 and key not in state['casts']:
            state['cast_backoff'].pop(key)
    suffix = '_' + str(state['route_version']) + '_' + str(state['rally_version'])
    # gen4 C06: a geometry no live unit slot refers to is only ever recomputed, never read (home defense
    # points move every tick while the army waits for a launch rule), so it is dropped as well.
    referenced = {slot['goal']: True for slot in state['slots'].values()}
    for key in list(state['formation_geometry'].keys()):
        if not key.endswith(suffix) or key not in referenced:
            state['formation_geometry'].pop(key)
    for key, row in list(state['construction_backoff'].items()):
        if now >= row.get('until', 0) + 60:
            state['construction_backoff'].pop(key)
    for key, row in list(state['site_failures'].items()):
        if now >= row.get('until', 0) + 90 and now - row.get('last_at', -999) > 90:
            state['site_failures'].pop(key)
    for key, at in list(state['failed_points'].items()):
        if now - at > 60:
            state['failed_points'].pop(key)
    for key, until in list(state['objective_backoff'].items()):
        if now >= until:
            state['objective_backoff'].pop(key)
    for key, row in list(state['navigation_failures'].items()):
        if now - row.get('first_at', now) > 180:
            state['navigation_failures'].pop(key)
    for key, caution in list(state['combat_caution'].items()):
        if not caution.get('active') and now - caution.get('reset_at', caution.get('at', now)) > 300:
            state['combat_caution'].pop(key)
    for key in list(state['research_attempts'].keys()):
        if int(key) in obs['upgrades']:
            state['research_attempts'].pop(key)


def prune_memory_and_builds(obs, state):
    """S05 building memory (forgotten only after a visited, observed absence), stale search records and
    finished construction records."""
    now = state['now']
    alive = [str(u['tag']) for u in obs['own_units']]
    visible = [e['tag'] for e in obs['enemy_units']]
    ground = [u for u in obs['own_units'] if not u['is_flying'] and not u['is_structure']]
    for key, building in list(state['enemy_buildings'].items()):
        if building['tag'] in visible or now - building['seen'] < 2:
            continue
        if any(distance2(u, building) <= 36 for u in ground):
            state['enemy_buildings'].pop(key)
    for key in list(state['searched'].keys()):
        record = state['searched'][key]
        if key.startswith('building_') and key[9:] not in state['enemy_buildings'] and now - record['at'] > 120 and not record.get('enemy_resource_objective'):
            state['searched'].pop(key)
        elif key.startswith('point_') and now - record['at'] > 300:
            state['searched'].pop(key)
    for key, rec in list(state['builds'].items()):
        if rec.get('status') in ['submitted', 'ordered', 'placeholder_or_pending']:
            continue
        standing = rec.get('tag') is not None and str(rec['tag']) in alive
        if standing and (rec.get('status') == 'foundation' or rec['type'] == 86):
            continue
        if now - max(rec.get('at', now), rec.get('completed_at', -999), rec.get('failed_at', -999)) > 120:
            state['builds'].pop(key)


def prune_zerg5_records(obs, state):
    """gen5 C07: own-tag keyed worker records die with the unit; timers are dropped once expired; townhall
    keyed records die with the townhall. (defend_join is pruned in prune_own_unit_records.)"""
    now = state['now']
    alive = [str(u['tag']) for u in obs['own_units']]
    for key, until in list(state['worker_steps'].items()):
        if until <= now or key not in alive:
            state['worker_steps'].pop(key)
    for key in list(state['worker_defense'].keys()):
        if key not in alive:
            state['worker_defense'].pop(key)
    for key, until in list(state['rebuild_backoff'].items()):
        if until <= now:
            state['rebuild_backoff'].pop(key)
    for collection in ['worker_evacuations', 'base_contested_since', 'worker_damage']:
        rows = state[collection]
        for key in list(rows.keys()):
            if key not in alive:
                rows.pop(key)


def prune_state(obs, state):
    prune_zerg5_records(obs, state)
    prune_own_unit_records(obs, state)
    prune_scout_tasks(obs, state)
    prune_histories_and_timers(obs, state)
    prune_memory_and_builds(obs, state)
