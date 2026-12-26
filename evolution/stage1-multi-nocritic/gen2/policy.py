"""stage1-multi-nocritic-gen2: timing-based all-in read, bounded tier defense and long-game leak fixes.

Editing base: initial (pool-first two-base Roach/Hydra macro, retained). Added by plan
stage1-multi-nocritic-gen2: C02 opening read + tier A/B defense/release/rebound, C03 ling scouts,
Overlord confinement and one-alternate scout chains, C04 two early Evolution Chambers and relaxed
research gates, C05 rally self-defense and target priority, C06 counter-launch and fortified-objective
scoring, C07 bank bases/replacement/static defense, C08 relevance-based state pruning.
Geometry, timings (Hatchery 71 s, Roach Warren 39 s, Baneling Nest 43 s build times) and force
weights are calibration assumptions, not hidden engine queries.
SUCCESS describes scheduling, never command acceptance or a completed effect.
"""
POLICY_API_VERSION = 1
UNIT_TYPES = [104, 105, 106, 89, 86, 151, 103, 116, 100, 101, 88, 97, 91, 90, 126, 110, 107, 688, 687, 129, 128, 99, 98, 94, 92, 112, 87, 138, 137, 502, 503, 114, 108, 9, 118, 117, 109, 102, 8, 111, 499]
TOWNS = [86, 100, 101]
BUILDINGS = [86, 88, 89, 90, 91, 92, 94, 97, 98, 99]
MOBILE = [105, 110, 107, 688, 112]
AIR_WEAPONS = [107, 126, 112, 99, 108]
HARMLESS = [103, 151, 106, 129, 128, 687, 113, 501, 1912, 892, 893, 12, 13, 14, 15, 16, 17]
WORKERS = [104, 116, 45, 84]
WEIGHTS = {'105': 0.5, '9': 1.5, '110': 2, '107': 2.2, '688': 3, '126': 2, '108': 2.5, '112': 2.5, '502': 6, '503': 6, '109': 7, '114': 6, '98': 4, '99': 4, '118': 2, '117': 2.2, '289': 0.5}
SUPPLY = {'105': 0.5, '110': 2, '107': 2, '688': 3, '112': 2}
MORPHS = {'100': [150, 100, 0], '101': [200, 150, 0], '688': [25, 75, 1], '129': [50, 50, 0]}
MORPH_ABILITIES = [1216, 1218, 2330, 1448]
# Row: upgrade, producer, research ability, minerals, gas, prior upgrade, prerequisite structure.
# C04: Evolution Chamber upgrades are listed (and therefore reserved) before Hydralisk Den upgrades.
UPGRADES = [[59, 90, 1192, 100, 100, 0, 89], [56, 90, 1189, 150, 150, 0, 89], [2, 97, 216, 100, 100, 0, 100], [60, 90, 1193, 150, 150, 59, 100], [57, 90, 1190, 225, 225, 56, 100], [61, 90, 1194, 200, 200, 60, 101], [58, 90, 1191, 300, 300, 57, 101], [134, 91, 1282, 100, 100, 0, 100], [135, 91, 1283, 100, 100, 134, 100]]
DIRECTIONS = [[1, 0], [0.70710678, 0.70710678], [0, 1], [-0.70710678, 0.70710678], [-1, 0], [-0.70710678, -0.70710678], [0, -1], [0.70710678, -0.70710678]]
# C02 read: LotV build times (seconds) used to infer a start time from build_progress (assumption).
BUILD_SECONDS = {'86': 71, '97': 39, '96': 43}
# C02 P_army: enemy army supply by type (Queen counted as off creep near our bases).
ARMY_SUPPLY = {'105': 0.5, '9': 0.5, '110': 2, '688': 3, '126': 2, '107': 2, '108': 2, '112': 2, '111': 2, '494': 3, '502': 3, '503': 3, '109': 6, '114': 4, '499': 3, '118': 2, '117': 2}
# C02 tier B own defensive strength weights.
DEFENSE_WEIGHTS = {'110': 2, '126': 2, '98': 4, '105': 0.5, '688': 3, '107': 2}
# C06 kill/loss valuation fallback when unit_data has no cost row (minerals + gas, single unit).
UNIT_VALUES = {'105': 25, '9': 50, '110': 100, '688': 200, '107': 150, '126': 150, '108': 200, '112': 250, '111': 250, '494': 175, '502': 300, '503': 300, '109': 500, '114': 550, '499': 300, '98': 100, '99': 75}
# C03/K11: anti-air threats to Overlords.
ANTI_AIR = [126, 107, 99, 108, 112]
# K03 target priority tiers.
TARGET_TIERS = {'9': 0, '111': 1, '688': 2, '502': 2, '503': 2, '494': 2, '107': 3, '126': 3}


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
    """Per-tick index of the immutable observation (performance only; same results as full scans).

    Keyed by (game_loop, game_seconds, own unit count). observe_world drops it at its start and end, so it never
    outlives the tick or sees enemy memory that observe_world is still updating. It holds only ints and
    small threat points, never references to observation rows."""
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


def mining_capacity(obs, state):
    patches = [u for u in obs['neutral_units'] if u['mineral_contents'] > 0]
    bases = []
    ownership = mineral_base_assignments(obs, state)
    for b in operational_townhalls(obs, state):
        local = [p for p in patches if ownership.get(str(p['tag'])) == b['tag']]
        patch_tags = [p['tag'] for p in local]
        miners = [w for w in units(obs, 104) if any(t in patch_tags for t in order_tags(w))]
        cycles = [w for w in units(obs, 104) if state['worker_history'].get(str(w['tag']), {}).get('cycle_base') == b['tag']
                  and state['now'] - state['worker_history'].get(str(w['tag']), {}).get('cycle_at', -999) < 30]
        good = safe(state, b, 25)
        bases.append({'tag': b['tag'], 'x': b['x'], 'y': b['y'], 'patches': patch_tags,
                      'minerals': sum(p['mineral_contents'] for p in local), 'safe': good,
                      'capacity': 2 * len(local) if len(local) > 2 and good else 0,
                      'resource_capable': len(local) >= 4, 'miners': len(miners),
                      'cycling': len(cycles), 'mining': len(local) >= 4 and len(miners) + len([w for w in cycles if w['tag'] not in [m['tag'] for m in miners]]) >= 8 and bool(cycles)})
    state['bases'] = bases
    state['usable_bases'] = sum(b['resource_capable'] and b['safe'] for b in bases)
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
    reconcile_abilities(obs, state)
    for u in obs['own_units']:
        if u['tag'] > 0 and (state['roles'].get(str(u['tag'])) in ['scout', 'builder'] or u['unit_type'] in MOBILE):
            record_breadcrumb(state, u, 'flying' if u['is_flying'] else 'ground')
    remember_resources(obs, state)
    reconcile_workers(obs, state)
    mining_capacity(obs, state)
    reconcile_scout_tasks(obs, state)
    reconcile_resource_tasks(obs, state)
    if units(obs, 89) and effective_workers(obs, state, True) >= 16 and state['natural_wait'] is None:
        state['natural_wait'] = state['now']
    for typ in [89, 126, 88, 97, 110, 100, 91, 107, 129]:
        if ready(obs, [typ]):
            milestone(state, 'ready_' + str(typ), len(ready(obs, [typ])))
    if obs['vespene'] > 0:
        milestone(state, 'gas_bank_positive', obs['vespene'])
    starved = bool(tech(obs, 89) and operational_townhalls(obs, state) and obs['minerals'] >= 150 and not units(obs, 151))
    elapsed = max(0, state['now'] - state['previous_tick'])
    state['starved_samples'].append({'at': state['now'], 'duration': elapsed if starved else 0})
    state['starved_samples'] = [r for r in state['starved_samples'] if state['now'] - r['at'] <= 60]
    state['previous_tick'] = state['now']
    record_opening_facts(obs, state)
    update_early_read(obs, state)
    update_tier(obs, state)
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
                91: 100, 92: 100, 94: 100}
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
              and state['now']>=state['site_failures'].get(c['id'],{}).get('until',0)]
    bases=[b for b in state['bases'] if b['safe']] or [obs['map']['start']]
    local=[c for c in clusters if not remote_cluster(obs,state,c)]
    if local:
        return min(local,key=lambda c:(min(distance2(c,b) for b in bases),c['x'],c['y']))
    if local_partial_clusters(obs,state):
        state['blockers']['expansion']='local_partial_cluster_inspection_before_remote_trip'
        return None
    remote=[c for c in clusters if remote_inspected(obs,state,c)]
    escorts=[u for u in ready(obs,[110]) if state['roles'].get(str(u['tag'])) in ['reinforcement','escort'] and health(u)>=0.8 and u['tag'] not in state['core']]
    if len(escorts)<2:
        state['blockers']['remote_expansion']='two_roach_escort_unavailable'
        return None
    return min(remote,key=lambda c:(min(distance2(c,b) for b in bases),c['id'])) if remote else None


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
    state['replacement'] = state['critical_replacement'] or depleted and state['capacity'] < workers + 8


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
        state['builder_recovery'][str(worker['tag'])] = {'point': safe_home_point(obs, state, worker), 'at': now}
        state['roles'][str(worker['tag'])] = 'evacuating'
        command(obs, state, out, worker, 'move', safe_home_point(obs, state, worker), True)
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
            state['builder_recovery'][str(worker['tag'])] = {'point': safe_home_point(obs, state, worker), 'at': now}
            state['construction_backoff'][cluster['id']] = {'failures': 0, 'until': now + 20}
            state['roles'][str(worker['tag'])] = 'evacuating'
            command(obs, state, out, worker, 'move', safe_home_point(obs, state, worker), True)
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
    if resource_base_in_flight(obs, state):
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


def safe_home_point(obs, state, loc):
    bases = [b for b in state['bases'] if b['safe']]
    return position(nearest(bases, loc)) if bases else toward(obs, obs['map']['start'], obs['map']['center'], -5, 0)


def valid_mineral_targets(obs, state):
    bases = [b for b in operational_townhalls(obs, state) if safe(state, b, 25)]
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
    emergency_worker_surround(obs, state, out)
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
        if not safe(state, worker, 10):
            state['roles'][key] = 'evacuating'
            command(obs, state, out, worker, 'move', safe_home_point(obs, state, worker), True)
            state['claims'].pop(key, None)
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
    local=nearby(ready(obs,list(MOBILE)+[126,98,99]),location,14)
    protected=nearby(ready(obs,[104]+list(TOWNS)),location,14)
    assessment=assess_force(state, local+protected,home)
    state['home_force']=assessment
    state['home_point']=location
    unsafe=bool(state['home_damage'] or home and not assessment['favorable'])
    if unsafe:
        state['unsafe_home_at']=state['now']
    state['pressure']=unsafe or state['now']-state.get('unsafe_home_at',-999)<15
    state['home_recall']=bool(home and not assessment['favorable'])
    state['home_recalled_tags']=[]
    state['full_home_recall']=False
    if state['home_recall']:
        defenders=list(local)+protected
        choices=sorted([u for u in ready(obs,MOBILE) if u not in local and health(u)>=0.7
                        and state['roles'].get(str(u['tag'])) not in ['scout','injured','morph']],key=lambda u:distance2(u,location))
        for unit in choices:
            state['home_recalled_tags'].append(unit['tag'])
            # Hypothetical detachment capacity is explicitly a planning estimate, not arrived defense.
            defenders.append(dict(unit,x=location['x'],y=location['y']))
            if assess_force(state, defenders,home)['favorable']:
                break
        state['full_home_recall']=not assess_force(state, defenders,home)['favorable'] or bool(state['home_damage'] and len([b for b in state['bases'] if b.get('mining')])<=1)
    state['early_pressure']=state['pressure'] or state['now']<150 and sum(e['unit_type']==105 for e in home)>=6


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
    if resource_base_in_flight(obs, state):
        target_count = 22
    if state['usable_bases'] >= 2:
        target_count = 28
    if tech(obs, 100):
        target_count = max(target_count, 32)
    if state['usable_bases'] >= 2 and (len(operating_extractors(obs, state)) >= 4 or tech(obs, 100) and planned_structure_count(obs, state, 91) > 0):
        target_count = 44
    if state['usable_bases'] >= 3:
        target_count = 60 if len(operating_extractors(obs, state)) < 6 else 66
    if state['usable_bases'] >= 4 and state['phase'] in ['late_game', 'end_game']:
        target_count = 66
    if state['natural_wait'] is not None and state['now'] - state['natural_wait'] >= 20:
        target_count = max(target_count, min(24, state['capacity']))
    if state['early_pressure']:
        target_count = min(target_count, 22 if state['usable_bases'] >= 2 else 16)
    level = state['tier']['level']
    if level == 2:
        # BO-D1 (4): hold drones at clamp(living, 16, 22) while tier B is active.
        target_count = min(22, max(16, effective_workers(obs, state, False)))
    elif level == 1 and (count(obs, state, 110) < 6 or not planned_structure_count(obs, state, 98)):
        # BO-A1: no drones beyond 22 until 6 Roaches and a Spine are started.
        target_count = min(target_count, 22)
    headroom = 8 if any(r['type'] == 86 and r.get('resource') and r['status'] == 'foundation'
                       and (own_unit(obs, r.get('tag')) or {}).get('build_progress', 0) >= 0.5
                       and safe(state, r['point'], 25) for r in state['builds'].values()) else 0
    if not workers and (units(obs, 151) or operational_townhalls(obs, state)):
        return 1
    builders = sum(state['roles'].get(str(w['tag'])) == 'builder' for w in units(obs, 104))
    return min(target_count, state['capacity'] + headroom + builders)


def gas_demand(obs, state):
    workers = effective_workers(obs, state, False)
    eligible = state['natural_wait'] is not None and (state['now'] - state['natural_wait'] >= 20 or any(r['type'] == 86 and r.get('resource') and r['status'] in ['foundation', 'complete', 'mining'] for r in state['builds'].values()))
    demand = 1 if eligible and workers >= 16 else 0
    if workers >= 24 and workers - 6 >= 18 and (count(obs, state, 110) >= 4 or state['air']):
        demand = 2
    if workers >= 32 and workers - 9 >= 22 and (tech(obs, 100) or state['air']):
        demand = 3
    if workers >= 40 and workers - 12 >= 26 and planned_structure_count(obs, state, 91):
        demand = 4
    if workers >= 52 and state['usable_bases'] >= 3:
        demand = 5
    if workers >= 60 and state['mining_bases'] >= 3:
        demand = 6
    if state['pressure']:
        demand = max(1 if eligible else 0, min(demand, len(operating_extractors(obs, state))))
    if tier_b_active(state):
        # BO-D1 (5): one Extractor during tier B (Roach gas only).
        demand = min(demand, 1) if demand else int(bool(eligible or tech(obs, 89)))
    return demand


def queen_target(obs, state):
    operating = base_queen_coverage(obs, state)
    spare = 2 if operating >= 3 or state['air'] else 1 if effective_workers(obs, state, True) >= 28 else 0
    if state.get('unknown_insurance') or state['early_pressure']:
        spare = max(spare, 1)
    if not operating:
        return 0
    desired = operating + spare
    if state['tier']['level'] == 2:
        # E06/BO-D1 (2): 3 Queens, 4 once the Roach floor is met and minerals allow.
        desired = max(desired, 4 if count(obs, state, 110) >= 8 and obs['minerals'] >= 150 else 3)
    elif state['tier']['level'] == 1:
        desired = max(desired, 3)
    return desired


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
    active_scouts.extend(ling_scout_tags(state))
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
        # S04: an Overseer staffing an enemy-half flying task keeps the scout role (not detector control).
        state['roles'][str(u['tag'])] = 'scout' if u['tag'] in active_scouts else 'detector'
    state['core'] = [tag for tag in state['core'] if state['roles'].get(str(tag)) == 'main'
                     and own_unit(obs, tag) and not is_morphing(own_unit(obs, tag), state)]


def select_phase(obs, state):
    supply = combat_supply(ready(obs, MOBILE))
    workers = effective_workers(obs, state, False)
    state['recovery'] = workers < 24 or not tech(obs, 89) or not tech(obs, 97)
    developed = state['mining_bases'] >= 3 and workers >= 60 and supply >= 80
    depleted = state['now'] >= 500 and (state['mining_bases'] <= 1 or sum(b['minerals'] for b in state['bases'] if b['safe']) < 6000) and state['replacement']
    cleaned = sum(r.get('reason') == 'visited_repeated_absence_not_global_elimination' and r.get('enemy_resource_objective', False) for r in state['searched'].values()) >= 2 and not any(weight(e) > 0 for e in obs['enemy_units'])
    if depleted or cleaned:
        state['phase'] = 'end_game'
    elif developed or state['now'] >= 900:
        state['phase'] = 'late_game'
    elif tech(obs, 91) and len(ready(obs, [107])) >= 6 and supply >= 40 or state.get('launch_kind') == 'assault' and state['offense']['departed']:
        state['phase'] = 'mid_game'
    elif tech(obs, 89) and tech(obs, 97) and ready(obs, [126]) and (state['mining_bases'] >= 2 or state['natural_wait'] is not None and state['now'] - state['natural_wait'] >= 30):
        state['phase'] = 'early_game'
    else:
        state['phase'] = 'opening'
    if not operational_townhalls(obs, state) and not units(obs, 104) and not units(obs, 151):
        state['blockers']['economic_recovery'] = 'no_worker_no_base_no_larva'


def choose_plan(obs, state):
    home_assessment(obs, state)
    update_defense_episode(obs, state)
    if tier_b_active(state):
        update_tier_fallback(obs, state)
    evaluate_replacement(obs, state)
    select_phase(obs, state)
    selected_gas_targets(obs, state, operating_extractors(obs, state))
    state['worker_target'] = worker_target(obs, state)
    state['gas_demand'] = gas_demand(obs, state)
    state['queen_target'] = queen_target(obs, state)
    assign_ling_scouts(obs, state)
    scout_schedule(obs, state)
    assign_roles(obs, state)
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
        if purpose == 'spare_queen' and count(obs, state, 110) < 4 and not state['air'] and not state.get('unknown_insurance') and not state['tier']['level']:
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
    early_threat = state['early_pressure'] or state['tier']['level'] > 0
    if tech(obs, 89) and (units(obs, 88) and workers >= 18 or early_threat and workers >= 16 or state['now'] >= 300 and workers >= 12):
        if not planned_structure_count(obs, state, 97):
            if not ensure_building(obs, state, out, 97, 1, False) and construction_workers(obs, state):
                reserve_item(state, 'warren', 150, 0)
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
    bank_static_defense(obs, state, out)


def next_army_type(obs, state):
    roaches = count(obs, state, 110)
    hydras = count(obs, state, 107)
    ravagers = count(obs, state, 688)
    corruptors = count(obs, state, 112)
    if not tech(obs, 97):
        return 105 if count(obs, state, 105) < (12 if state['pressure'] else 6) else None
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
    shares = {'default': [0.60, 0.30, 0.10], 'ranged': [0.60, 0.25, 0.15], 'swarm': [0.75, 0.15, 0.10], 'air': [0.35, 0.60, 0.05], 'ultra': [0.40, 0.50, 0.10]}[state['composition']]
    total = 2 * roaches + 2 * hydras + 3 * ravagers
    target_supply = max(54, total + 4)
    deficits = [[110, (shares[0] * target_supply - 2 * roaches) / shares[0]],
                [107, (shares[1] * target_supply - 2 * hydras) / shares[1]],
                [688, (shares[2] * target_supply - 3 * ravagers) / shares[2]]]
    if ravagers >= (2 if state['air'] else 6) or roaches <= (6 if state['air'] else 12):
        deficits = [d for d in deficits if d[0] != 688]
    return max(deficits, key=lambda d: d[1])[0]


def scout_replacement_due(obs, state):
    losses = [t for t in state['scout_losses'] if state['now'] - t <= 60]
    scouts = [u for u in ready(obs, [105]) if state['roles'].get(str(u['tag'])) == 'scout']
    return (len(scouts) < 2 and len(losses) <= 2 and state['home_quiet'] >= 15
            and count(obs, state, 110) >= 4 and (not losses or state['now'] - losses[-1] >= 10)
            and count(obs, state, 105) < 2)


def rebound_worker_turn(obs, state):
    """BO-D3 rebound: 2 drones per army larva while army supply (no Queens) >= max(12, 0.8 x enemy army seen in 60 s)."""
    floor = max(12, 0.8 * recent_enemy_army_supply(state, 60))
    if combat_supply(ready(obs, MOBILE)) < floor:
        return False
    return state['larva_cycle'] % 3 < 2


def army_production(obs, state, out):
    if scout_replacement_due(obs, state):
        produce(obs, state, out, 105, False)
    ling_scout_replacement(obs, state, out)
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
        worker_due = workers < state['worker_target'] and (not state['pressure'] or workers < 12)
        if count(obs, state, 110) < 4 and tech(obs, 97):
            worker_turn = False
        elif state['rebound']['active']:
            worker_turn = rebound_worker_turn(obs, state)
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
        elif worker_due and state['ledger']['reservation'] != 'first_six_hydras' and produce(obs, state, out, 104, False):
            state['larva_cycle'] += 1


def next_technology(obs, state):
    workers = effective_workers(obs, state, True)
    roaches = count(obs, state, 110)
    hydras = count(obs, state, 107)
    if not tech(obs, 97) or tier_b_active(state):
        # T01/BO-D1 (5): Lair, Evolution Chambers, Den and Hive wait while tier B is active.
        return None
    drones = effective_workers(obs, state, False)
    can_lair = workers >= 24 and len(ready(obs, [110])) >= 4 and count(obs, state, 126) >= base_queen_coverage(obs, state) and (state['usable_bases'] >= 2 or state['capacity'] >= 24)
    if state['air'] and workers >= 18 and roaches >= 6 and count(obs, state, 126) >= base_queen_coverage(obs, state):
        can_lair = True
    if state['rebound']['active'] and drones < 26:
        can_lair = False
    if not tech(obs, 100) and count(obs, state, 100) + count(obs, state, 101) == 0 and can_lair and state['home_quiet'] >= 15:
        return {'kind': 'train', 'type': 100, 'cost': production_cost(obs, 100)}
    lair_started = tech(obs, 100) or count(obs, state, 100) + count(obs, state, 101) > 0
    if (lair_started or drones >= 28 and state['now'] >= 360) and not planned_structure_count(obs, state, 90):
        # T02: Evolution Chamber #1 with the Lair (or at 28 drones by 6:00 if the Lair is delayed).
        return {'kind': 'build', 'type': 90, 'cost': production_cost(obs, 90)}
    if tech(obs, 100) and not planned_structure_count(obs, state, 91) and (roaches >= 8 and workers >= 28 or state['air']):
        return {'kind': 'build', 'type': 91, 'cost': production_cost(obs, 91)}
    if tech(obs, 100) and (hydras >= 4 or detection_needed(state)) and count(obs, state, 129) < (2 if combat_supply(ready(obs, MOBILE)) >= 80 or detection_needed(state) and state['pressure'] else 1):
        return {'kind': 'train', 'type': 129, 'cost': production_cost(obs, 129)}
    if state['heavy_air'] and hydras >= 6 and tech(obs, 100) and not planned_structure_count(obs, state, 92):
        return {'kind': 'build', 'type': 92, 'cost': production_cost(obs, 92)}
    if drones >= 38 and planned_structure_count(obs, state, 90) < 2 and not evo_two_deferred(obs, state):
        # T02: Evolution Chamber #2 at 38 drones (T07: deferred while a home attack outnumbers our army).
        return {'kind': 'build', 'type': 90, 'cost': production_cost(obs, 90), 'desired': 2}
    if not tech(obs, 101) and not count(obs, state, 101):
        missile_two = 60 in obs['upgrades'] or any(has_order(u, 1193) for u in ready(obs, [90]))
        if not planned_structure_count(obs, state, 94):
            # T04: Infestation Pit at 50 drones, 3 mining bases, Missile 2 started, quiet home.
            if drones >= 50 and state['mining_bases'] >= 3 and missile_two and state['home_quiet'] >= 20:
                return {'kind': 'build', 'type': 94, 'cost': production_cost(obs, 94)}
        elif tech(obs, 94) and tech(obs, 100) and combat_supply(ready(obs, MOBILE)) >= 60:
            # T04: Hive when the Pit is ready and 60 combat supply exist (no surplus requirement).
            return {'kind': 'train', 'type': 101, 'cost': production_cost(obs, 101)}
    return None


def evo_two_deferred(obs, state):
    """T07: delay Evolution Chamber #2 while home is under attack and army supply < 0.9 x remembered enemy army."""
    return state['home_quiet'] < 10 and combat_supply(ready(obs, MOBILE)) < 0.9 * recent_enemy_army_supply(state, 30)


def research_eligible(obs, state, row):
    upgrade, producer, ability, minerals, gas, prior, prerequisite = row
    if state['now'] < state['research_attempts'].get(str(upgrade), {}).get('retry_at', 0):
        return False
    if upgrade in obs['upgrades'] or prior and prior not in obs['upgrades'] or not tech(obs, prerequisite):
        return False
    if any(has_order(u, ability) for u in obs['own_units']) or any(r.get('upgrade') == upgrade for r in state['requests'].values()):
        return False
    # T02/T03: hydra-count, 44-worker, 4-gas and 40-supply gates removed; only unit-specific floors remain.
    if upgrade == 2 and (not tech(obs, 100) or count(obs, state, 110) < 6):
        return False
    if upgrade in [134, 135] and (not tech(obs, 91) or count(obs, state, 107) < 4):
        return False
    return bool([u for u in ready(obs, [producer]) if not u['orders'] and available_actor(state, u)])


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
    # T06: new research waits only for tier B, home recall, critical replacement or recovery; plain pressure
    # blocks it only while minerals are below 300. Research already in progress is never cancelled.
    if tier_b_active(state) or state['home_recall'] or state['critical_replacement'] or state['recovery']:
        return
    if state['pressure'] and obs['minerals'] < 300:
        return
    for row in UPGRADES:
        if not research_eligible(obs, state, row):
            continue
        upgrade, producer, ability, minerals, gas, prior, prerequisite = row
        actors = [u for u in ready(obs, [producer]) if not u['orders'] and available_actor(state, u)]
        owned = state['ledger']['reservation'] == 'upgrade_' + str(upgrade)
        if emit(obs, state, out, actors[0], 'research', {'upgrade_id': upgrade}, [minerals, gas, 0], owned):
            if owned:
                release_reservation(state)
            state['requests'][str(actors[0]['tag'])] = {'upgrade': upgrade, 'source': producer, 'ability': ability, 'until': state['now'] + 5}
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
                command(obs, state, out, worker, 'move', safe_home_point(obs, state, worker), True)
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
    if state['critical_replacement'] and not state['pressure']:
        outcome = manage_expansion(obs, state, out, state['ledger']['reservation'] is None)
        state['task_outcomes']['critical_replacement'] = outcome
        if outcome == 'waiting_resources':
            reserve_item(state, 'critical_minerals', 300, 0)
    emergency_defense(obs, state, out)
    tier_defense_production(obs, state, out)
    picket_warning_defense(obs, state, out)
    execute_opening(obs, state, out)
    defensive_structures(obs, state, out)
    first_hydra_support(obs, state, out)
    expanding = growth_expansion_due(obs, state) or state['replacement'] and state['home_quiet'] >= 15 and not tier_b_active(state)
    if expanding:
        outcome = manage_expansion(obs, state, out, state['ledger']['reservation'] is None)
        state['task_outcomes']['growth_base'] = outcome
        if outcome == 'waiting_resources':
            reserve_item(state, 'resource_expansion', 300, 0)
        bank_second_expansion(obs, state, out)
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
    if state['now'] < state['scout_area_backoff'].get(scout_task_root(purpose), -999):
        # S04: a task area whose scout died is not re-staffed for 120 s (its alternate shares the root).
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
    if not any(t['purpose'] == 'local_discovery' for t in state['tasks'].values()):
        points = [toward(obs, start, middle, 18, 0), toward(obs, start, middle, 18, 14),
                  toward(obs, start, middle, 18, -14), toward(obs, start, middle, 30, 14), toward(obs, start, middle, 30, -14)]
        add_scout_task(state, 'local_discovery', points, 3, 'flying')
    request = state['route_request']
    if request:
        purpose = request['purpose'] + '_' + str(round(request['point']['x'], 1)) + '_' + str(round(request['point']['y'], 1))
        add_scout_task(state, purpose, [request['point']], 1, 'ground' if request['purpose'] == 'independent_ground_route' else 'either')
    discovered = any(len(c['patches']) >= 5 and not cluster_served(state, c) and state['now'] - c['visited'] <= 30 for c in state['clusters'])
    local_done = any(t['purpose'] == 'local_discovery' and t['status'] == 'reached' for t in state['tasks'].values())
    if local_done or discovered or state['now'] >= 180:
        side = -1 if len(state['scout_failures']) % 2 else 1
        route = enemy_route(obs, side)
        add_scout_task(state, 'enemy_tech', route, 2 if state['now'] >= 180 and not state['tech_seen'] else 4, 'flying')
        add_scout_task(state, 'enemy_ground', enemy_route(obs, 0), 4, 'ground')
        add_scout_task(state, 'enemy_ground_lateral', enemy_route(obs, -side), 4, 'ground')
    if state['home_quiet'] >= 15:
        candidates = search_candidates(obs, state)
        if candidates:
            candidate = candidates[0]
            add_scout_task(state, 'resource_search_' + candidate['id'], [candidate['point']], 5, 'ground')
    if len(ready(obs, [106])) >= 2:
        latest = state['bases'][-1] if state['bases'] else start
        add_scout_task(state, 'approach_watch', [toward(obs, latest, middle, 18, 0)], 6, 'flying')
    if state['home_damage']:
        add_scout_task(state, 'home_damage_inspection', state['home_damage'], 0, 'either')
    for task in state['tasks'].values():
        actor = own_unit(obs, task.get('actor'))
        if task['status'] == 'suspended' and actor is None:
            task.update(status='requested', actor=None)
    used = []
    active = sorted([t for t in state['tasks'].values() if t['status'] in ['requested', 'traveling', 'suspended']
                     and state['now'] >= t['backoff_until']], key=lambda t: (t['priority'], t['at'], t['id']))
    confined = state['now'] >= 240
    dedicated = ling_scout_tags(state)
    opening = state['opening_overlord']['tag'] if state['opening_overlord']['stage'] == 'watch' else None
    available = [u for u in ready(obs, [106, 105]) if not is_morphing(u, state) and u['tag'] not in dedicated and u['tag'] != opening]
    ground = sorted([u for u in available if u['unit_type'] == 105], key=lambda u: (state['roles'].get(str(u['tag'])) != 'scout', u['tag']))
    # S02/U01: dedicated ling scouts run their own routes; task lings come only from lings beyond the 4-ling home reserve.
    ground = ground[:min(2, max(0, len(ground) - 4))] if len(ready(obs, [105])) >= 6 or count(obs, state, 110) >= 4 else []
    if state['home_quiet'] < 15:
        ground = [u for u in ground if state['roles'].get(str(u['tag'])) == 'scout' and not nearby(state['bases'], u, 25)]
    overseers = sorted(ready(obs, [129]), key=lambda u: u['tag'])
    spare_overseers = overseers[1:] if len(overseers) >= 2 else []
    available = [u for u in available if u['unit_type'] == 106] + ground + spare_overseers
    for task in active:
        existing = own_unit(obs, task.get('actor'))
        enemy_side = confined and task_in_enemy_half(obs, task)
        choices = [u for u in available if u['tag'] not in used and (task['family'] == 'either'
                   or task['family'] == 'flying' and u['is_flying'] or task['family'] == 'ground' and not u['is_flying'])]
        # S04: after 4:00 enemy-half flying work goes to a spare Overseer (or a ground ling), never an Overlord.
        choices = [u for u in choices if not (enemy_side and u['unit_type'] == 106)]
        choices = [u for u in choices if u['unit_type'] != 129 or enemy_side and task['family'] in ['flying', 'either']]
        if enemy_side and task['family'] == 'flying' and not choices:
            choices = [u for u in ground if u['tag'] not in used]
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
            # S04: no re-staffing of this task's area for 120 s after a scout death.
            task.update(status='lost', actor=None, backoff_until=now + 120, revisit_at=now + 120)
            state['scout_area_backoff'][scout_task_root(task['purpose'])] = now + 120
            state['scout_deaths_total'] += 1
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
                task.update(status='reached', revisit_at=now + (75 if task['purpose'] == 'enemy_tech' else 60 if task['purpose'].startswith('resource') else 45))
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
    opening_overlord_actions(obs, state, out)
    ling_scout_actions(obs, state, out)
    overlord_safety_and_spread(obs, state, out)
    for task in sorted(state['tasks'].values(), key=lambda t: (t['priority'], t['id'])):
        if task['status'] != 'traveling':
            continue
        actor = own_unit(obs, task['actor'])
        if not actor or not available_actor(state, actor):
            continue
        enemies = [e for e in nearby(obs['enemy_units'], actor, 12 if actor['is_flying'] else 10) if can_hit(e, actor)]
        if actor['unit_type'] == 129:
            # S04: Overseers keep at least 11 from visible anti-air.
            enemies.extend([e for e in nearby(obs['enemy_units'], actor, 11) if e['unit_type'] in ANTI_AIR and e not in enemies])
        if enemies or health(actor) < 0.6:
            danger = nearest(enemies, actor)
            destination = toward(obs, actor, danger, -8, 0) if danger else safe_home_point(obs, state, actor)
            command(obs, state, out, actor, 'move', destination, True)
            # The blocked task retains its own route/index. An alternate edge is a new task (at most one per root).
            block_scout_task(obs, state, task, actor, 'visible_danger_or_low_hp')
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
    eligible = [u for u in nearby(obs['own_units'], queen, 6) if u['tag'] != queen['tag'] and not u['is_flying']
                and u['build_progress'] >= 1 and health(u) < 0.5 and u['health_max'] - u['health'] >= 75
                and any(distance2(u, b) <= 25 for b in bases)
                and state['heal_locks'].get(str(u['tag']), 0) <= state['now']]
    if state['tier']['level'] == 2:
        # AB02: tier B also transfuses Spines standing 5-8 from a townhall.
        eligible.extend([u for u in nearby(ready(obs, [98]), queen, 6) if health(u) < 0.5 and u['health_max'] - u['health'] >= 75
                         and any(distance2(u, b) <= 64 for b in bases) and u not in eligible
                         and state['heal_locks'].get(str(u['tag']), 0) <= state['now']])
    eligible.sort(key=lambda u: (u['unit_type'] != 126, u['unit_type'] not in [110, 107], u['unit_type'] != 98, health(u), u['tag']))
    return eligible[0] if eligible else None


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
        if heal and cast_ability(obs, state, out, queen, 1664, target(heal), 50, 5, 'heal_' + str(heal['tag'])):
            state['heal_locks'][str(heal['tag'])] = now + 2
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
            command(obs, state, out, queen, 'attack', target(nearest(enemies, queen)), False)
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
    # K07: score by distance from our army plus remembered fortification; skip fortified targets unless we are
    # at 150+ combat supply or the target is the only known one. Building memory never blocks a launch.
    core = objective_core(obs, state)
    army_loc = occupied_anchor([u for u in core if not u['is_flying']], state['rally'] or obs['map']['start'])
    core_weight = sum(weight(u) for u in core)
    strong = combat_supply(ready(obs, MOBILE)) >= 150
    if len(memories) > 1 and not strong:
        memories = [e for e in memories if fortification_weight(state, e) < 0.3 * max(1, core_weight)] or []
    if memories:
        candidates = sorted(memories, key=lambda e: (e['unit_type'] not in TOWNS,
            square_root(distance2(e, army_loc)) + fortification_weight(state, e), -e['seen'], e['tag']))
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
    supply=combat_supply(core)
    roaches=sum(u['unit_type']==110 for u in core)
    hydras=sum(u['unit_type']==107 for u in core)
    mean_hp=sum(health(u)*SUPPLY.get(str(u['unit_type']),0) for u in core)/max(1,supply)
    anchor=occupied_anchor(core,state['rally'])
    cohesion=combat_supply(nearby(core,anchor,12))/max(1,supply)
    cover=home_cover(obs,state)
    home_safe=state['home_quiet']>=15 or state['home_force']['favorable'] and not state['home_damage']
    assessment=encounter_geometry(obs,state,core)
    state['encounter']=assessment
    common=supported_recon_floor(obs,state,core) and mean_hp>=0.8 and home_safe and cover and cohesion>=0.75 and assessment['favorable']
    state['launch_metrics']={'supply':supply,'roaches':roaches,'hydras':hydras,'screen_credit':ground_screen_credit(core),
        'health':mean_hp,'cohesion':cohesion,'home_cover':cover,'anchor':anchor,'hazard':False}
    if common and state['ready_since'] is None:
        state['ready_since']=state['now']
    elif not common:
        state['ready_since']=None
    assault=common and supply>=44 and ground_screen_credit(core)>=(6 if state['air'] else 12) and roaches>=(4 if state['air'] else 6) and hydras>=(8 if state['air'] else 6)
    recon=common and (state['now']>=360 or state['ready_since'] is not None and state['now']-state['ready_since']>=20)
    return 'assault' if assault else 'recon' if recon else None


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


def home_fight_precedence(obs, state):
    """K05: within 20 of an own townhall under attack, defend (attack orders) instead of starting a retreat."""
    if not state.get('home_enemies'):
        return False
    core = [u for u in ready(obs, MOBILE) if u['tag'] in state['core'] and not u['is_flying']]
    loc = occupied_anchor(core, state['rally'])
    return any(distance2(loc, b) <= 400 for b in operational_townhalls(obs, state))


def begin_retreat(obs, state, reason, air):
    if home_fight_precedence(obs, state):
        finish_engagement(obs, state, 'home_precedence_' + reason)
        enter_mode(state, 'defend', 'home_precedence_no_retreat')
        return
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
    if tier_b_active(state):
        # BO-D2/K10: the whole army holds the natural (or main ramp) during tier B; no cross-map movement.
        finish_engagement(obs, state, 'tier_b_hold')
        state['tier_hold_point']=tier_hold_point(obs,state)
        enter_mode(state,'defend','tier_b_hold')
        return
    state['tier_hold_point']=None
    if try_counter_launch(obs,state):
        return
    if state['home_recall'] and state.get('full_home_recall',True):
        finish_engagement(obs, state, 'home_defense_reassignment')
        enter_mode(state,'defend','home_relevant_defense_shortfall')
        return
    if state['mode']=='defend':
        if state['pressure']:
            return
        enter_mode(state,'regroup','home_quiet_again')
    if state['mode'] in ['assemble','regroup']:
        suspend_detection_contact(state, 'stationary_' + state['mode'])
        core=dense_core(obs,state)
        kind=launch_readiness(obs,state,core)
        if core and not operational_townhalls(obs,state) and not units(obs,104) and not units(obs,151):
            kind='last_force' if encounter_geometry(obs,state,core)['favorable'] else None
        if state['mode']=='regroup':
            coherent=combat_supply(nearby(core,occupied_anchor(core,state['rally']),12))>=0.75*max(1,combat_supply(core))
            if coherent and state['regroup_coherent_since'] is None:
                state['regroup_coherent_since']=now
            elif not coherent:
                state['regroup_coherent_since']=None
            if now-state['mode_at']<10 or state['regroup_coherent_since'] is None or now-state['regroup_coherent_since']<5:
                kind=None
        if kind and now>=state['rebuild_until']:
            begin_launch(obs,state,core,kind,'healthy_core_'+kind)
        else:
            state['reason']='launch_floor_health_cohesion_or_home_cover'
        return
    if state['mode']=='retreat':
        suspend_detection_contact(state, 'retreat_continuation')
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
    mean_hp=sum(health(u)*SUPPLY.get(str(u['unit_type']),0) for u in core)/max(1,combat_supply(core))
    continuing_loss=any(e.get('classification')=='unexplained' and e.get('tag') in state['core'] for e in state['damage_events'])
    if mean_hp<0.5 or hp_drop>=0.2 and (threats or continuing_loss):
        begin_retreat(obs,state,'observed_stable_cohort_damage',assessment['air']>0)
        return
    if air_support_rendezvous(obs,state,core):
        return
    ratio=min(assessment['ground_ratio'],assessment['air_ratio'])
    if ratio<0.85:
        if state['bad_ratio_since'] is None:
            state['bad_ratio_since']=now
        if now-state['bad_ratio_since']>=2:
            begin_retreat(obs,state,'unfavorable_exposed_front',assessment['air']>0)
            return
    else:
        state['bad_ratio_since']=None
    if detection_rendezvous(obs,state,core,assessment):
        return
    if state.get('contact_rendezvous') and state['contact_rendezvous']['reason']=='protected_detection_inspection':
        state['contact_rendezvous']=None
    if recover_cohesion(obs,state,core):
        return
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
        return state['tier_hold_point'] if tier_b_active(state) and state.get('tier_hold_point') else state['home_point']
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
        # K08: splash/spell casters seen within 60 s (memory, not only current vision) widen spacing.
        splash = any(e['unit_type'] in [9, 688, 502, 503, 111] and state['now'] - e['seen'] <= 60 for e in state['enemy_mobile'].values())
        spacing = 2.2 if splash or any(e['unit_type'] in [9, 688, 502, 503, 111] for e in obs['enemy_units']) else 1.8
        rows = int((size + columns - 1) // columns)
        geometry = {'columns': columns, 'rows': rows, 'spacing': spacing,
                    'direction': position(state['objective']['point'] if state['objective'] else obs['map']['center'])}
        state['formation_geometry'][goal] = geometry
    occupied = [v['index'] for k, v in state['slots'].items() if k != key and v['goal'] == goal]
    capacity = geometry['columns'] * geometry['rows']
    # K08: Roaches take the forward rows (lowest free index); Hydralisks take the rear (highest free index).
    order = list(reversed(range(capacity))) if unit['unit_type'] == 107 else list(range(capacity))
    free = [candidate for candidate in order if candidate not in occupied]
    if free:
        index = free[0]
    else:
        index = capacity
        for candidate in range(capacity, capacity + len(occupied) + 1):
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
        stationary = e['is_structure'] or state['now'] - memory.get('stationary_since', state['now']) >= 1
        cluster = nearby(enemies, e, 2)
        if stationary and (e['unit_type'] in [503, 98, 126] or e['is_structure'] or len(cluster) >= 3):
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
    candidates.sort(key=lambda e: (e['unit_type'] != 503, e['unit_type'] != 98, not e['is_structure'], e['tag']))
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
    if state['mode'] == 'defend' and state['now'] - state['injured'][key] >= 15:
        return False
    allies = [u for u in nearby(ready(obs, list(MOBILE) + [126]), unit, 10) if u['tag'] != unit['tag'] and health(u) > 0.6]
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
    candidates.sort(key=lambda e: (target_priority(unit, e), e['health'] + e.get('shield', 0), distance2(unit, e), e['tag']))
    for enemy in candidates:
        key = str(enemy['tag'])
        budget = 1.25 * (enemy['health'] + enemy.get('shield', 0))
        if packets.get(key, 0) >= budget:
            continue
        packets[key] = packets.get(key, 0) + {105: 5, 110: 16, 107: 12, 688: 16, 126: 8, 112: 14}.get(unit['unit_type'], 8)
        return enemy
    return None


def ling_surround(obs, state, out, unit, enemies, core_center):
    if state['roles'].get(str(unit['tag'])) != 'home':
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
        command(obs, state, out, unit, 'attack', target(enemy), False)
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
            workers = [e for e in enemies if e['unit_type'] in WORKERS]
            victim = nearest(workers, u)
            command(obs, state, out, u, 'attack', target(victim) if victim else raid['point'], False)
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
    update_rally_engagement(obs, state)
    holding = tier_b_active(state) and state['mode'] == 'defend' and state.get('tier_hold_point')
    hold = state['tier_hold_point'] if holding else None
    hold_zone = tier_hold_zone(obs, state, hold) if holding else []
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
        if holding:
            tier_hold_unit_control(obs, state, out, unit, packets, hold, hold_zone)
            continue
        home_air_recall = unit['tag'] in state.get('home_recalled_tags', [])
        if home_air_recall or role == 'home':
            home_enemies = [e for e in obs['enemy_units'] if e['tag'] in state['home_enemies'] and can_hit(unit, e)]
            if ling_surround(obs, state, out, unit, home_enemies, core_center):
                continue
            victim = choose_weapon_target(obs, state, unit, home_enemies, packets)
            goal = target(victim) if victim else state['home_point'] if state['pressure'] else toward(obs, safe_home_point(obs, state, unit), obs['map']['center'], 6, 0)
            command(obs, state, out, unit, 'attack', goal, False)
            continue
        if role == 'reinforcement' and state['mode'] in ['recon', 'advance', 'engage', 'retreat', 'contact_rendezvous', 'navigation_recovery']:
            continue
        enemies = nearby(obs['enemy_units'], unit, 10)
        if unit['unit_type'] == 688 and ravager_bile(obs, state, out, unit, enemies):
            continue
        if unit['unit_type'] == 105 and any(e['unit_type'] == 9 for e in nearby(enemies, unit, 8)):
            command(obs, state, out, unit, 'move', safe_home_point(obs, state, unit), True)
            continue
        if state['mode'] in ['assemble', 'regroup'] and rally_self_defense(obs, state, out, unit, packets, destination):
            continue
        if state['mode'] in ['retreat', 'regroup']:
            command(obs, state, out, unit, 'move', formation_slot(obs, state, unit, destination), state['mode'] == 'retreat')
            continue
        if state['mode'] == 'contact_rendezvous' or state['reason'] in ['bounded_encounter_hold', 'air_support_rendezvous']:
            command(obs, state, out, unit, 'attack', formation_slot(obs, state, unit, destination), False)
            continue
        if state['reason'] == 'bounded_cohesion_hold' and state['cohesion_episode']:
            goal = state['cohesion_episode']['front_holds'].get(str(unit['tag'])) or formation_slot(obs, state, unit, destination)
            command(obs, state, out, unit, 'attack', goal, False)
            continue
        if ranged_spacing_control(obs, state, out, unit, enemies, core):
            continue
        victim = choose_weapon_target(obs, state, unit, enemies, packets)
        if victim and (state['mode'] in ['engage', 'defend'] or weight(victim) == 0):
            if command(obs, state, out, unit, 'attack', target(victim), False) and victim['is_structure']:
                state['offense']['building_target_at'] = state['now']
                milestone(state, 'enemy_building_target_proposed', {'tag': victim['tag'], 'hp': victim['health']})
            continue
        kind = 'attack' if state['mode'] in ['recon', 'advance', 'engage', 'defend', 'navigation_recovery'] else 'move'
        goal = formation_slot(obs, state, unit, destination)
        command(obs, state, out, unit, kind, goal, False)
    return result(state, out)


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
    # stage1-multi-nocritic-gen2 state. Removal points: see prune_state (C08) and each owner function.
    defaults.update(map_cache={}, own_last_seen={},
        opening_facts={'natural': None, 'warren': None, 'bane_nest': None, 'ling_tags': [],
                       'natural_absent_at': None, 'main_seen_at': None},
        early_read={'value': 'unknown', 'set_at': None, 'signals': []},
        tier={'level': 0, 'set_at': None, 'sets': 0, 'set_reason': None, 'rearmed': False, 'peak_enemy_supply': 0,
              'quiet_since': None, 'released_at': None, 'release_reason': None, 'natural_lost': False,
              'fallback': False, 'a_set_at': None, 'a_expired_at': None, 'spine_failures': {},
              'skipped_spines': [], 'extra_roaches': 0},
        rebound={'active': False, 'started_at': None, 'ended_at': None}, near_enemy_supply=0, tier_hold_point=None,
        opening_overlord={'tag': None, 'stage': 'unassigned'}, ling_scouts={}, ling_scout_state={},
        ling_replacement_done=False, scout_facts={'army_moving': None}, expansion_seen={},
        scout_area_backoff={}, scout_deaths_total=0,
        defense_episode={'active': False, 'started_at': None, 'enemy_killed_value': 0, 'own_lost_value': 0, 'kills': 0,
                         'last_threat_at': None, 'enemy_tracked': {}, 'own_tracked': {}, 'peak_enemy_supply': 0},
        last_defense_episode=None, counter_launch=None, counter_launches=0, base_initial_minerals={},
        rally_engagement=None, structure_damage={}, spacing_steps={}, ling_flanks={})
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
    state['gas_targets'] = {str(g['tag']): targets[str(g['tag'])] for g in selected}
    state['gas_capacity'] = sum(state['gas_targets'].values())
    state['capacity'] = state['mineral_capacity'] + state['gas_capacity']
    return state['gas_targets']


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
    if tier_b_active(state):
        return False
    if bank_expansion_due(obs, state):
        # E04: spend a late bank on the next resource base (including replacements for depleting bases).
        return True
    if state['home_quiet'] < 20:
        return False
    if state['usable_bases'] < 3:
        hydras = count(obs, state, 107)
        funded = hydras >= 6 or workers >= 40 and hydras >= 2 and not state['air']
        return workers >= 34 and count(obs, state, 110) >= 8 and planned_structure_count(obs, state, 91) > 0 and len(ready(obs, [107])) >= 2 and funded
    return state['usable_bases'] < 4 and workers >= 60 and combat_supply(ready(obs, MOBILE)) >= 90


def first_hydra_support(obs, state, out):
    if not tech(obs, 91) or count(obs, state, 110) < 4:
        return
    if count(obs, state, 107) >= 2 and not state['air']:
        row = upgrade_row(2)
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
                actors = [u for u in ready(obs, [rows[0][1]]) if available_actor(state, u) and not u['orders']]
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


def emergency_worker_surround(obs, state, out):
    enemies = [e for e in nearby(obs['enemy_units'], state['home_point'], 10) if not e['is_flying'] and weight(e) > 0]
    if not state['home_damage'] or not 1 <= len(enemies) <= 2 or any(e['unit_type'] not in [105] for e in enemies):
        return
    if any(e['unit_type'] in [9, 688, 502, 503] for e in nearby(obs['enemy_units'], state['home_point'], 14)):
        return
    workers = [u for u in nearby(ready(obs, [104]), state['home_point'], 8) if state['roles'].get(str(u['tag'])) == 'miner'
               and health(u) >= 0.7 and available_actor(state, u) and not any(o['ability_id'] in [1184, 3667] for o in u['orders'])]
    if len(workers) < 2 * len(enemies) or not operational_townhalls(obs, state):
        return
    for worker in sorted(workers, key=lambda u: distance2(u, state['home_point']))[:6]:
        enemy = nearest(enemies, worker)
        command(obs, state, out, worker, 'attack', target(enemy), False)
        state['roles'][str(worker['tag'])] = 'worker_defense'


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
        identity=add_scout_task(state,'remote_'+family+'_'+cluster['id'],points,2,'flying' if family=='flying' else 'ground')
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
    ground=any(t['family']=='ground' and t['status']=='reached' for t in tasks)
    site=any(t['family']=='flying' and t['status']=='reached' and state['now']-t.get('arrival_at',-999)<=30 for t in tasks)
    approaches=[p for t in tasks if t['family']=='ground' and t['status']=='reached' for p in t['points']]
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
        goal=toward(obs,cover,state['objective']['point'],4,0) if cover else state['rally']
        command(obs,state,out,unit,'attack',goal,False)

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
    state['engagement_history'].append(episode)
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
# Shared map geometry (static public map facts) for the read, defense and scouting.
# ---------------------------------------------------------------------------

def enemy_start_point(obs):
    return position(obs['map']['enemy_starts'][0]) if obs['map']['enemy_starts'] else position(obs['map']['center'])


def enemy_natural_point(obs, state):
    """C02: map.expansions entry nearest the public enemy start, excluding entries within 3 of it."""
    cache = state['map_cache']
    if cache.get('enemy_natural') is None:
        enemy = enemy_start_point(obs)
        rows = [p for p in obs['map']['expansions'] if distance2(p, enemy) > 9]
        best = min(rows, key=lambda p: (distance2(p, enemy), p['x'], p['y'])) if rows else obs['map']['center']
        cache['enemy_natural'] = position(best)
    return cache['enemy_natural']


def in_enemy_half(obs, loc):
    return distance2(loc, enemy_start_point(obs)) < distance2(loc, obs['map']['start'])


def main_town(obs, state):
    towns = [u for u in operational_townhalls(obs, state) if distance2(u, obs['map']['start']) <= 36]
    return towns[0] if towns else None


def own_natural_town(obs, state):
    """Our second resource townhall: the own townhall nearest the start outside the main (any build progress).

    Macro Hatcheries are placed 6-9 from the main townhall, so the 15-distance floor excludes them."""
    start = obs['map']['start']
    macro = [r.get('tag') for r in state['builds'].values() if r.get('macro')]
    towns = [u for u in obs['own_units'] if u['unit_type'] in TOWNS and u['tag'] > 0 and u['build_progress'] > 0
             and distance2(u, start) > 225 and u['tag'] not in macro]
    return nearest(towns, start)


def main_ramp_point(obs, state):
    """No ramp data exists in the observation: 10 from the main start toward our natural (or the map centre)."""
    nat = own_natural_town(obs, state)
    return toward(obs, obs['map']['start'], nat if nat else obs['map']['center'], 10, 0)


def threat_approach_point(obs, state):
    """Observed attacker centroid near our bases (30 s memory), else the map centre."""
    now = state['now']
    bases = operational_townhalls(obs, state)
    attackers = [e for e in state['enemy_mobile'].values() if now - e['seen'] <= 30 and weight(e) > 0
                 and not e['is_flying'] and any(distance2(e, b) <= 1600 for b in bases)]
    return center(attackers, obs['map']['center']) if attackers else position(obs['map']['center'])


def enemy_army_supply(rows):
    return sum(0 if e['is_structure'] or weight(e) <= 0 else ARMY_SUPPLY.get(str(e['unit_type']), 2) for e in rows)


def enemy_supply_near_bases(obs, state):
    """C02 P_army: visible enemy army supply within 40 of any own townhall (any build progress)."""
    towns = [u for u in obs['own_units'] if u['unit_type'] in TOWNS and u['tag'] > 0]
    return enemy_army_supply([e for e in obs['enemy_units'] if any(distance2(e, b) <= 1600 for b in towns)])


def recent_enemy_army_supply(state, seconds):
    now = state['now']
    return enemy_army_supply([e for e in state['enemy_mobile'].values() if now - e['seen'] <= seconds])


def remembered_enemy_ground_strength(state):
    """BO-D1: full weights of distinct enemy ground combat units seen within 60 s."""
    now = state['now']
    return sum(WEIGHTS.get(str(e['unit_type']), 3) for e in state['enemy_mobile'].values()
               if now - e['seen'] <= 60 and not e['is_flying'] and weight(e) > 0)


def own_defense_strength(obs, state):
    """BO-D1 weights: Roach 2, Queen 2, Spine 4, Ling 0.5 (paid eggs count for Roaches/Lings)."""
    return (2 * count(obs, state, 110) + 0.5 * count(obs, state, 105) + 2 * len(ready(obs, [126]))
            + 4 * len(units(obs, 98)) + 3 * len(ready(obs, [688])) + 2 * len(ready(obs, [107])))


def upgrade_row(upgrade):
    rows = [r for r in UPGRADES if r[0] == upgrade]
    return rows[0] if rows else None


def tier_b_active(state):
    return state['tier']['level'] == 2


# ---------------------------------------------------------------------------
# C02 / BO06 / BO08: opening facts and the timing-based all-in read.
# ---------------------------------------------------------------------------

def opening_fact(enemy, now):
    progress = min(1, enemy['build_progress'])
    return {'tag': enemy['tag'], 'seen_at': now, 'progress': progress, 'complete': progress >= 1,
            'x': enemy['x'], 'y': enemy['y'],
            'inferred_start': now - BUILD_SECONDS[str(enemy['unit_type'])] * progress}


def record_opening_facts(obs, state):
    """Facts only: first sightings with build_progress and time, distinct early Zerglings, natural absence."""
    now = state['now']
    if now > 420:
        return
    facts = state['opening_facts']
    nat = enemy_natural_point(obs, state)
    enemy = enemy_start_point(obs)
    for e in obs['enemy_units']:
        typ = e['unit_type']
        if typ == 86 and distance2(e, nat) <= 64 and facts['natural'] is None:
            facts['natural'] = opening_fact(e, now)
        elif typ == 97 and facts['warren'] is None:
            facts['warren'] = opening_fact(e, now)
        elif typ == 96 and facts['bane_nest'] is None:
            facts['bane_nest'] = opening_fact(e, now)
        if e['is_structure'] and distance2(e, enemy) <= 225 and facts['main_seen_at'] is None:
            facts['main_seen_at'] = now
        if typ == 105 and now < 210 and e['tag'] not in facts['ling_tags']:
            facts['ling_tags'].append(e['tag'])
    scouts = [u for u in obs['own_units'] if u['tag'] > 0 and not u['is_structure']]
    if facts['natural'] is None and any(distance2(u, nat) <= 36 for u in scouts):
        if not any(e['unit_type'] in TOWNS and distance2(e, nat) <= 64 for e in obs['enemy_units']):
            # Latest time a unit stood within 6 of the natural point and saw no Hatchery: the start is later.
            facts['natural_absent_at'] = now
    if facts['main_seen_at'] is None and any(distance2(u, enemy) <= 64 for u in scouts):
        facts['main_seen_at'] = now


def opening_signals(obs, state):
    now = state['now']
    facts = state['opening_facts']
    nat = facts['natural']
    warren = facts['warren']
    nest = facts['bane_nest']
    signals = []
    # A Hatchery already complete when first seen only bounds its start from above: never N_late.
    if nat and not nat['complete'] and nat['inferred_start'] >= 125:
        signals.append({'signal': 'N_late', 'seen_at': nat['seen_at'], 'progress': nat['progress'], 'inferred_start': nat['inferred_start']})
    elif nat is None and facts['natural_absent_at'] is not None and facts['natural_absent_at'] >= 150:
        signals.append({'signal': 'N_late', 'seen_at': facts['natural_absent_at'], 'absent': True})
    if warren and (not warren['complete'] and warren['inferred_start'] <= 150 or warren['complete'] and warren['seen_at'] < 205):
        signals.append({'signal': 'W_early', 'seen_at': warren['seen_at'], 'progress': warren['progress'], 'inferred_start': warren['inferred_start']})
    if nest and nest['inferred_start'] <= 210:
        signals.append({'signal': 'B_early', 'seen_at': nest['seen_at'], 'progress': nest['progress'], 'inferred_start': nest['inferred_start']})
    if len(facts['ling_tags']) >= 12:
        signals.append({'signal': 'L_mass', 'distinct_lings': len(facts['ling_tags'])})
    supply = enemy_supply_near_bases(obs, state)
    state['near_enemy_supply'] = supply
    if now < 390 and supply >= 6:
        signals.append({'signal': 'P_army', 'seen_at': now, 'supply': supply})
    return signals


def classify_opening(names, unread):
    weak = [n for n in ['N_late', 'L_mass', 'B_early'] if n in names]
    allin = ('W_early' in names or 'P_army' in names or 'N_late' in names and ('L_mass' in names or 'B_early' in names)
             or 'B_early' in names and 'L_mass' in names)
    if allin:
        return 'allin'
    if len(weak) == 1 or unread:
        return 'suspect'
    return 'standard'


def update_early_read(obs, state):
    """BO08: escalate-only read (unknown -> standard -> suspect -> allin) before 6:30; inference kept apart from facts."""
    now = state['now']
    read = state['early_read']
    signals = opening_signals(obs, state)
    if now >= 390:
        return
    facts = state['opening_facts']
    observed = facts['natural'] is not None or facts['natural_absent_at'] is not None or facts['main_seen_at'] is not None
    unread = now >= 210 and not observed
    names = [s['signal'] for s in signals]
    value = classify_opening(names, unread)
    if value == 'standard' and not observed:
        value = 'unknown'
    rank = {'unknown': 0, 'standard': 1, 'suspect': 2, 'allin': 3}
    if rank[value] > rank[read['value']]:
        read.update(value=value, set_at=now, signals=signals)
        milestone(state, 'early_read_' + value, {'signals': signals})


def update_tier(obs, state):
    """BO-D1/D3/A1: set, hold, release (R1 repelled / R2 quiet / R3 hard cap), one re-arm, tier A expiry, rebound."""
    now = state['now']
    tier = state['tier']
    read = state['early_read']
    supply = state.get('near_enemy_supply', 0)
    if tier['level'] == 2:
        tier['peak_enemy_supply'] = max(tier['peak_enemy_supply'], supply)
        if supply < 2:
            if tier['quiet_since'] is None:
                tier['quiet_since'] = now
        else:
            tier['quiet_since'] = None
        quiet = now - tier['quiet_since'] if tier['quiet_since'] is not None else 0
        own_army = combat_supply(ready(obs, MOBILE))
        reason = None
        if tier['peak_enemy_supply'] >= 6 and quiet >= 25 and own_army >= 8:
            reason = 'R1_repelled'
        elif now >= 390 and quiet >= 30:
            reason = 'R2_quiet'
        elif now >= 450:
            reason = 'R3_hard_cap'
        if reason:
            tier.update(level=0, released_at=now, release_reason=reason, fallback=False, spine_failures={})
            state['rebound'] = {'active': True, 'started_at': now, 'ended_at': None}
            milestone(state, 'early_defense_release_' + str(tier['sets']), {'reason': reason, 'peak_enemy_supply': tier['peak_enemy_supply']})
        return
    arm = None
    if tier['sets'] == 0 and read['value'] == 'allin' and now < 390:
        arm = 'read_allin'
    elif tier['sets'] == 1 and tier['released_at'] is not None and now < 450 and supply >= 6:
        arm = 'P_army_rearm'
    if arm:
        tier.update(level=2, set_at=now, sets=tier['sets'] + 1, peak_enemy_supply=supply, quiet_since=None,
                    rearmed=tier['sets'] >= 1, set_reason=arm, fallback=False)
        state['rebound'] = {'active': False, 'started_at': None, 'ended_at': None}
        milestone(state, 'early_defense_set_' + str(tier['sets']), {'reason': arm, 'signals': read['signals']})
        return
    if tier['level'] == 0 and tier['a_set_at'] is None and read['value'] == 'suspect' and now < 285:
        tier.update(level=1, a_set_at=now)
        milestone(state, 'early_defense_tier_a', {'signals': read['signals']})
    if tier['level'] == 1 and now >= 285:
        tier.update(level=0, a_expired_at=now)
    rebound = state['rebound']
    if rebound['active'] and (now >= 570 or effective_workers(obs, state, False) >= 38):
        rebound.update(active=False, ended_at=now)
        milestone(state, 'rebound_end', {'drones': effective_workers(obs, state, False)})


def tier_hold_point(obs, state):
    """BO-D2: natural Hatchery shifted 4 toward the main; the main ramp if the natural is dead/incomplete or overrun."""
    nat = own_natural_town(obs, state)
    if nat and nat['build_progress'] >= 1 and not state['tier']['fallback']:
        return toward(obs, nat, obs['map']['start'], 4, 0)
    return main_ramp_point(obs, state)


def update_tier_fallback(obs, state):
    """BO-D2 recovery: fall back to the main ramp when own strength < 0.7 x enemy near the natural; return at 1.0 x."""
    tier = state['tier']
    nat = own_natural_town(obs, state)
    if not nat or nat['build_progress'] < 1:
        tier['natural_lost'] = tier['natural_lost'] or bool(tier['set_at'] is not None and not nat)
        return
    hold = toward(obs, nat, obs['map']['start'], 4, 0)
    enemy = sum(weight(e) for e in nearby(obs['enemy_units'], nat, 20) if not e['is_flying'])
    own = sum(weight(u) for u in nearby(ready(obs, list(MOBILE) + [126, 98]), hold, 15))
    if enemy > 0 and own < 0.7 * enemy:
        tier['fallback'] = True
    elif tier['fallback'] and own >= enemy:
        tier['fallback'] = False


def tier_spines(obs, state, out, wanted):
    """BO-D1/BO-A1: Spines 5-6 from the natural toward the approach (1 near the main if the natural is not ready).

    Two placement failures move the request 3-4 toward our main; a third skips it and adds 2 Roaches."""
    tier = state['tier']
    nat = own_natural_town(obs, state)
    natural_ready = bool(nat and nat['build_progress'] >= 1)
    base = nat if natural_ready else main_town(obs, state)
    if not base or not tech(obs, 89):
        return
    if not natural_ready:
        wanted = 1
    approach = threat_approach_point(obs, state)
    existing = len(nearby(units(obs, 98), base, 14))
    inflight = sum(r['type'] == 98 and r['status'] in ['submitted', 'ordered', 'placeholder_or_pending'] and distance2(r['point'], base) <= 196
                   for r in state['builds'].values())
    for index in range(wanted):
        if existing + inflight >= wanted:
            return
        key = 'tier_spine_' + str(base['tag']) + '_' + str(index)
        old = state['builds'].get(key)
        if old and (old['status'] in ['submitted', 'ordered', 'placeholder_or_pending', 'foundation'] or own_unit(obs, old.get('tag'))):
            continue
        if old and old.get('outcome') == 'no_effect' and not old.get('failure_counted'):
            old['failure_counted'] = True
            tier['spine_failures'][key] = tier['spine_failures'].get(key, 0) + 1
        failures = tier['spine_failures'].get(key, 0)
        if failures >= 3:
            if key not in tier['skipped_spines']:
                tier['skipped_spines'].append(key)
                tier['extra_roaches'] += 2
            continue
        side = 2.5 if index % 2 == 0 else -2.5
        loc = toward(obs, base, approach, 5.5, side) if failures < 2 else toward(obs, base, obs['map']['start'], 3.5, side)
        if any(weight(e) > 0 and distance2(e, loc) <= 64 for e in obs['enemy_units']):
            continue
        protected = state['ledger']['reservation'] not in ['supply']
        outcome = build_structure(obs, state, out, 98, loc, key, 'near', None, protected)
        state['task_outcomes'][key] = outcome
        if outcome == 'submitted':
            inflight += 1
        elif outcome == 'waiting_resources' and construction_workers(obs, state):
            reserve_item(state, 'tier_spine', 100, 0)
            return


def cancel_exposed_third(obs, state, out):
    """BO-D1 (6): cancel a third Hatchery under 40% built while enemy ground units are within 20 of it."""
    nat = own_natural_town(obs, state)
    for unit in units(obs, 86):
        if unit['build_progress'] >= 0.4 or nat and unit['tag'] == nat['tag'] or distance2(unit, obs['map']['start']) <= 36:
            continue
        if any(not e['is_flying'] and weight(e) > 0 for e in nearby(obs['enemy_units'], unit, 20)):
            cast_ability(obs, state, out, unit, 314, None, 0, 3, 'cancel_tier_third_' + str(unit['tag']))


def tier_defense_production(obs, state, out):
    """BO-D1 / BO-A1 production: Spines, Queens and Roaches (Zerglings before the Warren) ahead of drones."""
    level = state['tier']['level']
    if level == 0 or not tech(obs, 89):
        return
    if level == 2:
        cancel_exposed_third(obs, state, out)
        tier_spines(obs, state, out, 2)
        for packet in range(max(0, int(3 - count(obs, state, 126)))):
            if not fund_production(obs, state, out, 126, 'tier_queen'):
                break
        roach_goal = 8 + state['tier']['extra_roaches']
        enemy = remembered_enemy_ground_strength(state)
        for larva in units(obs, 151):
            enough = own_defense_strength(obs, state) >= 1.3 * enemy
            if tech(obs, 97):
                if count(obs, state, 110) >= roach_goal and enough or not fund_production(obs, state, out, 110, 'tier_roaches'):
                    break
            elif enough or count(obs, state, 105) >= 16 or not fund_production(obs, state, out, 105, 'tier_lings'):
                break
        if count(obs, state, 110) >= roach_goal and count(obs, state, 126) < 4 and state['ledger']['minerals'] >= 150:
            fund_production(obs, state, out, 126, 'tier_fourth_queen')
        return
    tier_spines(obs, state, out, 1)
    if count(obs, state, 126) < 3:
        fund_production(obs, state, out, 126, 'tier_a_queen')
    if tech(obs, 97):
        for larva in units(obs, 151):
            if count(obs, state, 110) >= 6 or not fund_production(obs, state, out, 110, 'tier_a_roaches'):
                break


def tier_hold_zone(obs, state, hold):
    """BO-D2/K10: enemies within 12 of the hold point or 20 of the natural Hatchery; plus raiders inside the main."""
    nat = own_natural_town(obs, state)
    main = main_town(obs, state)
    return [e for e in obs['enemy_units'] if weight(e) > 0 and (distance2(e, hold) <= 144
            or nat and distance2(e, nat) <= 400 or main and distance2(e, main) <= 100)]


def tier_hold_unit_control(obs, state, out, unit, packets, hold, zone):
    """K10: attack zone enemies with a 15 leash around the hold point; injured Roaches step behind the Spines."""
    targets = [e for e in zone if can_hit(unit, e)]
    if unit['unit_type'] == 110 and health(unit) < 0.3 and targets:
        command(obs, state, out, unit, 'move', toward(obs, hold, obs['map']['start'], 4, 0), True)
        return
    close = [e for e in targets if distance2(e, unit) <= 49]
    if targets and (distance2(unit, hold) <= 225 or close):
        victim = choose_weapon_target(obs, state, unit, targets, packets)
        if victim:
            command(obs, state, out, unit, 'attack', target(victim), False)
            return
        enemy = nearest(targets, unit)
        main = main_town(obs, state)
        if main and distance2(enemy, main) <= 100:
            goal = position(enemy)
        else:
            goal = position(enemy) if distance2(enemy, hold) <= 225 else toward(obs, hold, enemy, 15, 0)
        command(obs, state, out, unit, 'attack', goal, False)
        return
    slot = formation_slot(obs, state, unit, hold)
    command(obs, state, out, unit, 'move' if distance2(unit, hold) > 225 else 'attack', slot, False)


# ---------------------------------------------------------------------------
# C03 / S01 / S02 / S04 / S05 / K11: scouting carriers and Overlord safety.
# ---------------------------------------------------------------------------

def opening_overlord_actions(obs, state, out):
    """S01: Overlord #1 watches the enemy natural from 10 toward the map centre; released at 4:00 or on anti-air."""
    record = state['opening_overlord']
    now = state['now']
    if record['stage'] == 'done':
        return
    if record['tag'] is None:
        overlords = ready(obs, [106])
        if not overlords or now > 60:
            record['stage'] = 'done'
            return
        record.update(tag=overlords[0]['tag'], stage='watch', at=now)
    unit = own_unit(obs, record['tag'])
    if unit is None:
        record.update(stage='done', ended_at=now, end_reason='lost')
        return
    if not available_actor(state, unit):
        return
    state['roles'][str(unit['tag'])] = 'scout'
    watch = toward(obs, enemy_natural_point(obs, state), obs['map']['center'], 10, 0)
    danger = [e for e in obs['enemy_units'] if e['unit_type'] in ANTI_AIR and distance2(e, unit) <= 81]
    if now >= 240 or danger:
        record.update(stage='done', ended_at=now, end_reason='anti_air_within_9' if danger else 'own_half_after_240')
        state['roles'][str(unit['tag'])] = 'overlord'
        post = toward(obs, own_natural_town(obs, state) or obs['map']['start'], obs['map']['center'], 18, 0)
        command(obs, state, out, unit, 'move', post, True)
        return
    if distance2(unit, watch) > 4:
        command(obs, state, out, unit, 'move', watch, False)


def overlord_safety_and_spread(obs, state, out):
    """K11/S04: Overlords with visible anti-air within 9 flee to the nearest townhall; untasked Overlords in the
    enemy half, far from our bases, or stacked on a townhall move to spread posts over our bases."""
    start = obs['map']['start']
    towns = operational_townhalls(obs, state) or [dict(start, tag=0)]
    actors = {}
    for task in state['tasks'].values():
        if task['status'] == 'traveling' and task.get('actor'):
            actors[str(task['actor'])] = task
    opening = state['opening_overlord']['tag'] if state['opening_overlord']['stage'] == 'watch' else None
    overlords = sorted(ready(obs, [106]), key=lambda u: u['tag'])
    for index, unit in enumerate(overlords):
        if unit['tag'] == opening or not available_actor(state, unit):
            continue
        danger = [e for e in obs['enemy_units'] if e['unit_type'] in ANTI_AIR and distance2(e, unit) <= 81]
        if danger:
            home = nearest(towns, unit)
            command(obs, state, out, unit, 'move', position(home), True)
            task = actors.get(str(unit['tag']))
            if task:
                block_scout_task(obs, state, task, unit, 'overlord_anti_air_within_9')
            continue
        if str(unit['tag']) in actors:
            continue
        base = towns[index % len(towns)]
        direction = DIRECTIONS[(index // len(towns)) % 8]
        post = point(obs, base['x'] + 6 * direction[0], base['y'] + 6 * direction[1])
        far = all(distance2(unit, b) > 1600 for b in towns)
        stacked = unit['is_idle'] and any(distance2(unit, b) <= 9 for b in towns) and distance2(unit, post) > 9
        if in_enemy_half(obs, unit) or unit['is_idle'] and far or stacked:
            command(obs, state, out, unit, 'move', post, False)


def scout_task_root(purpose):
    return purpose[:-10] if purpose.endswith('_alternate') else purpose


def task_in_enemy_half(obs, task):
    return any(in_enemy_half(obs, p) for p in task['points'])


def block_scout_task(obs, state, task, actor, reason):
    """Blocked task: backoff, one failure record and at most one alternate per root (no alternate recursion)."""
    now = state['now']
    task.update(status='blocked', backoff_until=now + 30, revisit_at=now + 45, actor=None)
    state['scout_failures'].append({'at': now, 'task': task['id'], 'reason': reason})
    if task.get('local_resource'):
        state['resource_inspections'].setdefault(task['resource_cluster'], {'at': now}).update(status='unsafe_approach', reinspect_at=now + 45)
        return
    if task.get('alternate') or task['purpose'].endswith('_alternate'):
        return
    identity = add_scout_task(state, scout_task_root(task['purpose']) + '_alternate',
                              enemy_route(obs, -1 if actor['tag'] % 2 else 1), task['priority'] + 1, task['family'])
    if identity:
        state['tasks'][identity].update(alternate=True, root=scout_task_root(task['purpose']))


def ling_scout_refill_allowed(state):
    now = state['now']
    losses = [t for t in state['scout_losses'] if now - t <= 60]
    return len(losses) <= 2 and (not losses or now - losses[-1] >= 10)


def assign_ling_scouts(obs, state):
    """S02: slots a (enemy natural -> main -> picket) and b (centre watch + S05 expansion sweep)."""
    if not tech(obs, 89):
        return
    now = state['now']
    taken = []
    for slot in ['a', 'b']:
        tag = state['ling_scouts'].get(slot)
        if tag is not None and own_unit(obs, tag):
            taken.append(tag)
            continue
        if tag is not None:
            state['ling_scouts'].pop(slot)
            state['ling_scout_state'].pop(slot, None)
            state['scout_losses'].append(now)
            state['scout_deaths_total'] += 1
    for slot in ['a', 'b']:
        if slot in state['ling_scouts'] or not ling_scout_refill_allowed(state):
            continue
        free = [u for u in ready(obs, [105]) if u['tag'] not in taken and u['tag'] not in state['core']
                and state['roles'].get(str(u['tag'])) not in ['raid', 'scout'] and health(u) >= 0.7]
        unit = nearest(free, obs['map']['start'])
        if not unit:
            continue
        state['ling_scouts'][slot] = unit['tag']
        state['ling_scout_state'][slot] = {'stage': 'natural' if slot == 'a' else 'center', 'route': [], 'indices': [],
                                           'index': 0, 'next_sweep_at': 300, 'at': now, 'arrived_at': None}
        state['roles'][str(unit['tag'])] = 'scout'
        taken.append(unit['tag'])


def ling_scout_tags(state):
    return list(state['ling_scouts'].values())


def picket_point(obs, state):
    """S02 ling A: 20 outside the enemy natural toward the map centre."""
    return toward(obs, enemy_natural_point(obs, state), obs['map']['center'], 20, 0)


def sweep_route(obs, state):
    """S05: enemy-side expansions not visited in the last 120 s, nearest the enemy start first (no own townhall)."""
    now = state['now']
    enemy = enemy_start_point(obs)
    towns = [u for u in obs['own_units'] if u['unit_type'] in TOWNS]
    rows = []
    for index, p in enumerate(obs['map']['expansions']):
        if not in_enemy_half(obs, p) or any(distance2(t, p) <= 64 for t in towns):
            continue
        if now - state['expansion_seen'].get(str(index), -999) < 120:
            continue
        rows.append({'index': index, 'x': p['x'], 'y': p['y']})
    rows.sort(key=lambda r: (distance2(r, enemy), r['index']))
    return rows


def ling_a_goal(obs, state, unit, record, threats):
    now = state['now']
    nat = enemy_natural_point(obs, state)
    if record['stage'] == 'natural':
        if distance2(unit, nat) <= 25 or threats and now >= 200:
            record['stage'] = 'main'
        elif threats:
            return toward(obs, unit, nearest(threats, unit), -8, 0)
        else:
            return position(nat)
    if record['stage'] == 'main':
        main = enemy_start_point(obs)
        # The ramp is unknown: the candidate's proven route to the main start, stopping short on contact.
        if now >= 210 or distance2(unit, main) <= 25 or threats:
            record.update(stage='picket', at=now)
        else:
            return main
    picket = picket_point(obs, state)
    army = [e for e in obs['enemy_units'] if distance2(e, unit) <= 144]
    supply = enemy_army_supply(army)
    if supply >= 6:
        state['scout_facts']['army_moving'] = {'at': now, 'x': unit['x'], 'y': unit['y'], 'supply': supply,
            'toward_home': sum(1 for e in army if state['enemy_previous'].get(str(e['tag']), {}).get('toward_home'))}
    if threats:
        return toward(obs, unit, nearest(threats, unit), -8, 0)
    return picket if distance2(unit, picket) > 9 else None


def ling_b_goal(obs, state, unit, record, threats):
    now = state['now']
    if record['stage'] == 'center':
        if now >= 300 and now >= record['next_sweep_at']:
            route = sweep_route(obs, state)
            if route:
                record.update(stage='sweep', route=[point(obs, r['x'], r['y']) for r in route],
                              indices=[r['index'] for r in route], index=0, at=now, arrived_at=None)
            else:
                record['next_sweep_at'] = now + 15
        if record['stage'] == 'center':
            if threats:
                return toward(obs, unit, nearest(threats, unit), -8, 0)
            watch = toward(obs, obs['map']['center'], obs['map']['start'], 6, 0)
            return watch if distance2(unit, watch) > 9 else None
    if record['index'] >= len(record['route']) or now - record['at'] >= 150:
        record.update(stage='center', route=[], indices=[], index=0, arrived_at=None,
                      next_sweep_at=now + (90 if now >= 900 else 60))
        return None
    goal = record['route'][record['index']]
    if threats:
        state['expansion_seen'][str(record['indices'][record['index']])] = now
        record.update(index=record['index'] + 1, arrived_at=None)
        return toward(obs, unit, nearest(threats, unit), -8, 0)
    if distance2(unit, goal) <= 36:
        if record['arrived_at'] is None:
            record['arrived_at'] = now
        if now - record['arrived_at'] >= 2:
            # Absence is recorded only after 2 s within 6; enemy_buildings pruning applies the same rule.
            state['expansion_seen'][str(record['indices'][record['index']])] = now
            record.update(index=record['index'] + 1, arrived_at=None)
        return None
    return goal


def ling_scout_actions(obs, state, out):
    for slot in ['a', 'b']:
        unit = own_unit(obs, state['ling_scouts'].get(slot))
        record = state['ling_scout_state'].get(slot)
        if not unit or not record or not available_actor(state, unit):
            continue
        threats = [e for e in obs['enemy_units'] if weight(e) > 0 and can_hit(e, unit) and distance2(e, unit) <= 49]
        goal = ling_a_goal(obs, state, unit, record, threats) if slot == 'a' else ling_b_goal(obs, state, unit, record, threats)
        if goal:
            command(obs, state, out, unit, 'move', goal, bool(threats))


def ling_scout_replacement(obs, state, out):
    """BO05: one paid replacement ling before 3:30 when a scout slot is empty, no ling is free and the read is unknown."""
    if state['now'] >= 210 or state['ling_replacement_done'] or state['early_read']['value'] != 'unknown':
        return
    if len(state['ling_scouts']) >= 2 or not state['scout_deaths_total']:
        return
    free = [u for u in ready(obs, [105]) if u['tag'] not in ling_scout_tags(state)]
    if not free and produce(obs, state, out, 105, False):
        state['ling_replacement_done'] = True


def picket_warning_defense(obs, state, out):
    """AD04: a picket report of >= 6 enemy army supply within 30 s raises the Roach floor to 8 (parent emergency size)."""
    fact = state['scout_facts'].get('army_moving')
    if not fact or state['now'] - fact['at'] > 30 or state['now'] < 300 or not tech(obs, 97) or tier_b_active(state):
        return
    for larva in units(obs, 151):
        if count(obs, state, 110) >= 8 or not fund_production(obs, state, out, 110, 'picket_warning_roaches'):
            break


# ---------------------------------------------------------------------------
# C06 / K06 / K07: home-defense episode, counter-launch and fortified-objective scoring.
# ---------------------------------------------------------------------------

def unit_value(obs, unit):
    if str(unit['unit_type']) in UNIT_VALUES:
        return UNIT_VALUES[str(unit['unit_type'])]
    data = obs['unit_data'].get(str(unit['unit_type']))
    if data and data.get('minerals', 0) + data.get('vespene', 0) > 0:
        return data['minerals'] + data['vespene']
    return WEIGHTS.get(str(unit['unit_type']), 3) * 50


def update_defense_episode(obs, state):
    """K06: open on home enemies, count conservative kills/losses each tick, close after 5 quiet seconds."""
    now = state['now']
    episode = state['defense_episode']
    towns = [u for u in obs['own_units'] if u['unit_type'] in TOWNS and u['tag'] > 0]
    fighters = ready(obs, list(MOBILE) + [126, 98, 99])
    if episode['active']:
        visible = [e['tag'] for e in obs['enemy_units']]
        for key, rec in episode['enemy_tracked'].items():
            # Conservative kill: visible near our units last tick, gone now while our units still cover the spot.
            if rec['tag'] not in visible and any(distance2(u, rec) <= 64 for u in fighters):
                episode['enemy_killed_value'] += rec['value']
                episode['kills'] += 1
        for key, rec in episode['own_tracked'].items():
            if own_unit(obs, int(key)) is None:
                episode['own_lost_value'] += rec['value']
    if state['home_enemies'] and not episode['active']:
        episode.update(active=True, started_at=now, enemy_killed_value=0, own_lost_value=0, kills=0,
                       enemy_tracked={}, own_tracked={}, peak_enemy_supply=0)
    if not episode['active']:
        return
    if state['home_enemies']:
        episode['last_threat_at'] = now
    episode['enemy_tracked'] = {str(e['tag']): {'tag': e['tag'], 'x': e['x'], 'y': e['y'], 'value': unit_value(obs, e)}
        for e in obs['enemy_units'] if weight(e) > 0 and not e['is_structure']
        and any(distance2(e, b) <= 900 for b in towns) and any(distance2(e, u) <= 100 for u in fighters)}
    episode['own_tracked'] = {str(u['tag']): {'value': unit_value(obs, u)} for u in fighters
                              if any(distance2(u, b) <= 900 for b in towns)}
    home = [e for e in obs['enemy_units'] if e['tag'] in state['home_enemies']]
    episode['peak_enemy_supply'] = max(episode['peak_enemy_supply'], enemy_army_supply(home))
    if state['home_quiet'] >= 5:
        close_defense_episode(obs, state)


def counter_core(obs, state):
    """K06 core: healthy (>= 50% HP) army units not scouting/raiding/morphing/injured."""
    recovering = recovering_wave_tags(state)
    return [u for u in ready(obs, MOBILE) if health(u) >= 0.5 and not is_morphing(u, state)
            and str(u['tag']) not in state['injured'] and u['tag'] not in recovering
            and state['roles'].get(str(u['tag'])) not in ['scout', 'raid', 'escort', 'morph', 'injured']]


def close_defense_episode(obs, state):
    episode = state['defense_episode']
    killed = episode['enemy_killed_value']
    lost = episode['own_lost_value']
    core = counter_core(obs, state)
    supply = combat_supply(core)
    hydras = sum(u['unit_type'] == 107 for u in core)
    due = killed >= 1500 and killed >= 1.5 * lost and supply >= 60 and hydras >= 6 and not tier_b_active(state)
    state['last_defense_episode'] = {'started_at': episode['started_at'], 'closed_at': state['now'], 'killed_value': killed,
        'lost_value': lost, 'kills': episode['kills'], 'peak_enemy_supply': episode['peak_enemy_supply'],
        'core_supply': supply, 'hydras': hydras, 'counter_due': due}
    if due:
        state['counter_launch'] = {'due_until': state['now'] + 15, 'at': state['now'], 'killed': killed, 'lost': lost}
    episode.update(active=False, enemy_tracked={}, own_tracked={})


def fortification_weight(state, loc):
    """K07: remembered Spines/Spores within 10 (4 each), Brood Lords within 15 (6 each), army weight within 20 (30 s)."""
    now = state['now']
    statics = sum(1 for e in state['enemy_buildings'].values() if e['unit_type'] in [98, 99] and distance2(e, loc) <= 100)
    brood = sum(1 for e in state['enemy_mobile'].values() if e['unit_type'] == 114 and now - e['seen'] <= 30 and distance2(e, loc) <= 225)
    army = sum(weight(e) for e in state['enemy_mobile'].values() if e['unit_type'] != 114 and now - e['seen'] <= 30
               and not e['is_structure'] and distance2(e, loc) <= 400)
    return 4 * statics + 6 * brood + army


def objective_core(obs, state):
    core = [u for u in ready(obs, MOBILE) if u['tag'] in state['core']]
    return core or main_eligible(obs, state)


def set_objective(state, chosen):
    state['objective'] = {'id': chosen['id'], 'point': chosen['point'], 'origin': chosen['origin'], 'selected_at': state['now']}
    state['waypoint'] = None
    state['objective_staged'] = False
    state['waypoint_reached_at'] = None
    state['hold_since'] = None
    state['march_progress'] = None
    state['cohesion_episode'] = None


def counter_objective(obs, state, core):
    """K06: nearest remembered enemy townhall that is not the enemy main and not fortified (main if none other)."""
    enemy = enemy_start_point(obs)
    loc = occupied_anchor([u for u in core if not u['is_flying']], state['rally'])
    core_weight = sum(weight(u) for u in core)
    towns = [e for e in state['enemy_buildings'].values() if e['unit_type'] in TOWNS]
    others = [e for e in towns if distance2(e, enemy) > 225]
    pool = others or towns
    open_targets = [e for e in pool if fortification_weight(state, e) < 0.3 * core_weight]
    pool = open_targets or ([] if len(pool) > 1 else pool)
    if not pool:
        return False
    e = min(pool, key=lambda r: (distance2(r, loc), r['tag']))
    set_objective(state, {'id': 'building_' + str(e['tag']), 'point': position(e), 'origin': 'counter_memory'})
    return True


def begin_launch(obs, state, core, kind, reason):
    """Shared launch transition (parent launch body), used by launch_readiness and the K06 counter-launch."""
    now = state['now']
    finish_engagement(obs, state, 'new_launch')
    suspend_detection_contact(state, 'new_launch')
    state['core'] = [u['tag'] for u in core]
    for unit in core:
        state['roles'][str(unit['tag'])] = 'main'
    state['launch_kind'] = kind
    state['offense']['launches'] += 1
    state['offense']['last_effect'] = now
    state['route_version'] += 1
    state.update(waypoint=None, core_samples=[], cohesion_episode=None, contact_rendezvous=None,
                 air_rendezvous=None, bad_ratio_since=None, hold_since=None)
    start_march_progress(state, core)
    enter_mode(state, 'advance' if kind == 'assault' else 'recon', reason)
    state['offense_cycles'].append({'launch_at': now, 'launch_kind': kind, 'tags': list(state['core']),
                                    'objective': state['objective']['id'], 'epoch': state['route_version']})


def try_counter_launch(obs, state):
    """K06: launch an assault within 15 s of a won home defense, skipping home_cover/mean_hp/cohesion gates."""
    plan = state.get('counter_launch')
    if not plan:
        return False
    if state['now'] > plan['due_until'] or tier_b_active(state):
        state['counter_launch'] = None
        return False
    if state['home_recall'] or state['mode'] not in ['assemble', 'regroup', 'defend']:
        return False
    core = counter_core(obs, state)
    if combat_supply(core) < 60 or sum(u['unit_type'] == 107 for u in core) < 6:
        return False
    if not counter_objective(obs, state, core):
        select_objective(obs, state, True)
    state['counter_launch'] = None
    state['counter_launches'] += 1
    milestone(state, 'counter_launch_' + str(state['counter_launches']), {'killed': plan['killed'], 'lost': plan['lost'],
              'supply': combat_supply(core), 'objective': state['objective']['id']})
    begin_launch(obs, state, core, 'assault', 'counter_after_home_defense')
    return True


# ---------------------------------------------------------------------------
# C05 / K02 / K03: rally self-defense and target priority.
# ---------------------------------------------------------------------------

def update_rally_engagement(obs, state):
    """K02: whole-core attack-move when visible enemy weight >= 4 within 14 of the rally and the local fight is favorable."""
    state['rally_engagement'] = None
    if state['mode'] not in ['assemble', 'regroup'] or not state['rally']:
        return
    anchor = state['rally']
    hostiles = [e for e in nearby(obs['enemy_units'], anchor, 14) if weight(e) > 0]
    if sum(weight(e) for e in hostiles) < 4:
        return
    allies = [u for u in nearby(ready(obs, MOBILE), anchor, 16) if state['roles'].get(str(u['tag'])) in ['main', 'reinforcement', 'home']]
    if not assess_force(state, allies, hostiles)['favorable']:
        return
    middle = center(hostiles, anchor)
    goal = position(middle) if distance2(middle, anchor) <= 256 else toward(obs, anchor, middle, 16, 0)
    state['rally_engagement'] = {'point': goal, 'at': state['now'], 'enemy_weight': sum(weight(e) for e in hostiles)}


def rally_self_defense(obs, state, out, unit, packets, anchor):
    """K02: in assemble/regroup, shoot back at visible enemies within 10 while leashed to 16 of the rally."""
    engagement = state.get('rally_engagement')
    leashed = distance2(unit, anchor) <= 256
    hostile = [e for e in nearby(obs['enemy_units'], unit, 10) if weight(e) > 0 and can_hit(unit, e)]
    if engagement and leashed:
        victim = choose_weapon_target(obs, state, unit, hostile, packets) if hostile else None
        command(obs, state, out, unit, 'attack', target(victim) if victim else engagement['point'], False)
        return True
    if not hostile:
        return False
    if not leashed:
        command(obs, state, out, unit, 'move', formation_slot(obs, state, unit, anchor), False)
        return True
    victim = choose_weapon_target(obs, state, unit, hostile, packets)
    command(obs, state, out, unit, 'attack', target(victim) if victim else position(nearest(hostile, unit)), False)
    return True


def target_priority(unit, enemy):
    """K03: Baneling, Infestor, Ravager/Lurker/Swarm Host, Hydra/Queen(/Viper), Brood Lord (anti-air units),
    other combat, workers, other zero-weight units, townhalls."""
    if weight(enemy) > 0:
        tier = TARGET_TIERS.get(str(enemy['unit_type']))
        if tier is not None:
            return tier
        if enemy['unit_type'] == 499:
            return 3
        if enemy['unit_type'] == 114 and attack_domains(unit)['air']:
            return 4
        return 5
    if enemy['unit_type'] in WORKERS:
        return 6
    return 8 if enemy['unit_type'] in TOWNS else 7


# ---------------------------------------------------------------------------
# C07 / E04 / B02: bank-driven resource bases, replacement and static defense.
# ---------------------------------------------------------------------------

def base_depleting(state, base):
    initial = state['base_initial_minerals'].get(str(base['tag']), base['minerals'])
    return len(base['patches']) < 4 or base['minerals'] < 0.3 * max(1, initial)


def resource_bases_in_flight_count(obs, state):
    tags = []
    for rec in state['builds'].values():
        if rec['type'] == 86 and rec.get('resource') and not rec.get('macro'):
            unit = own_unit(obs, rec.get('tag'))
            if rec['status'] in ['submitted', 'ordered', 'placeholder_or_pending'] or unit and unit['build_progress'] < 1:
                tags.append(rec.get('tag') or -rec['worker'])
    macro = [r.get('tag') for r in state['builds'].values() if r.get('macro')]
    for unit in units(obs, 86):
        if unit['build_progress'] < 1 and unit['tag'] not in tags and unit['tag'] not in macro and distance2(unit, obs['map']['start']) > 225:
            tags.append(unit['tag'])
    return len(tags)


def bank_expansion_due(obs, state):
    """E04: supply >= 170 and >= 800 minerals request bases until 5 healthy mining bases (in-flight counted)."""
    if obs['supply_used'] < 170 or obs['minerals'] < 800 or tier_b_active(state) or state['home_quiet'] < 10:
        return False
    healthy = sum(1 for b in state['bases'] if b['resource_capable'] and b['safe'] and not base_depleting(state, b))
    return healthy + resource_bases_in_flight_count(obs, state) < 5


def bank_second_expansion(obs, state, out):
    """E04: a second base in flight at >= 2000 minerals, built directly at the nearest other safe local cluster."""
    if obs['minerals'] < 2000 or not bank_expansion_due(obs, state) or resource_bases_in_flight_count(obs, state) != 1:
        return
    busy = [r.get('cluster') for r in state['builds'].values() if r['type'] == 86 and r.get('resource')
            and r['status'] in ['submitted', 'ordered', 'placeholder_or_pending', 'foundation']]
    if state['expansion_trip']:
        busy.append(state['expansion_trip']['cluster'])
    now = state['now']
    clusters = [c for c in state['clusters'] if c['id'] not in busy and len(c['patches']) >= 4
                and sum(p['minerals'] for p in c['patches']) >= 2000 and not cluster_served(state, c)
                and safe(state, c, 25) and not remote_cluster(obs, state, c)
                and now >= state['construction_backoff'].get(c['id'], {}).get('until', 0)
                and now >= state['site_failures'].get(c['id'], {}).get('until', 0)
                and not any(u['build_progress'] < 1 and distance2(u, c) <= 225 for u in units(obs, 86))]
    bases = [b for b in state['bases'] if b['safe']] or [obs['map']['start']]
    clusters = [c for c in clusters if expansion_candidates(obs, state, c)]
    if not clusters:
        return
    cluster = min(clusters, key=lambda c: (min(distance2(c, b) for b in bases), c['id']))
    key = 'bank_' + cluster['id']
    old = state['builds'].get(key)
    candidates = expansion_candidates(obs, state, cluster)
    loc = candidates[(old['attempt'] if old else 0) % len(candidates)]
    if build_structure(obs, state, out, 86, loc, key, 'near', None, False) == 'submitted':
        state['builds'][key].update(resource=True, cluster=cluster['id'])


def bank_static_defense(obs, state, out):
    """B02: from 12:00 with >= 1000 minerals, 1 Spine + 1 Spore at each non-main mining base and 2 Spines at the
    base nearest the enemy start (Spines 6 toward the enemy start, Spores 3 toward the minerals); rebuilt when lost."""
    if state['now'] < 720 or obs['minerals'] < 1000 or not tech(obs, 89) or state['ledger']['minerals'] < 1000:
        return
    start = obs['map']['start']
    enemy = enemy_start_point(obs)
    bases = [b for b in state['bases'] if b['resource_capable'] and b['safe'] and distance2(b, start) > 36]
    if not bases:
        return
    front = min(bases, key=lambda b: (distance2(b, enemy), b['tag']))
    for base in bases:
        for typ in [98, 99]:
            wanted = (2 if base['tag'] == front['tag'] else 1) if typ == 98 else 1
            existing = len(nearby(units(obs, typ), base, 12))
            requests = sum(r['type'] == typ and distance2(r['point'], base) <= 144 and r['status'] in ['submitted', 'ordered', 'placeholder_or_pending']
                           for r in state['builds'].values())
            if existing + requests >= wanted:
                continue
            patches = [p for p in obs['neutral_units'] if p['tag'] in base['patches']]
            goal = enemy if typ == 98 else center(patches, base)
            loc = toward(obs, base, goal, 6 if typ == 98 else 3, 2.5 if existing % 2 == 0 else -2.5)
            key = 'bank_static_' + str(base['tag']) + '_' + str(typ) + '_' + str(existing)
            if build_structure(obs, state, out, typ, loc, key, 'near', None, False) == 'submitted':
                return


# ---------------------------------------------------------------------------
# C08: relevance-based state pruning. Each rule deletes only records no later branch can read.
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
                       'structure_damage', 'spacing_steps', 'ling_flanks', 'base_initial_minerals']:
        rows = state.get(collection, {})
        for key in list(rows.keys()):
            if key not in seen:
                rows.pop(key)
    for collection in ['gas_staffing', 'gas_discrepancy', 'gas_targets']:
        rows = state.get(collection, {})
        for key in list(rows.keys()):
            if key not in alive:
                rows.pop(key)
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
    for base in state['bases']:
        key = str(base['tag'])
        state['base_initial_minerals'][key] = max(state['base_initial_minerals'].get(key, 0), base['minerals'])
    for slot in list(state['ling_scout_state'].keys()):
        if slot not in state['ling_scouts']:
            state['ling_scout_state'].pop(slot)


def prune_scout_tasks(obs, state):
    """Keep live tasks and the latest record of each purpose while its revisit/backoff timer can still gate re-adding."""
    now = state['now']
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
    for key, until in list(state['scout_area_backoff'].items()):
        if now >= until:
            state['scout_area_backoff'].pop(key)
    state['scout_failures'] = [f for f in state['scout_failures'] if now - f['at'] <= 180]
    for key, crumb in list(state['breadcrumbs'].items()):
        if now - crumb['at'] > 180:
            state['breadcrumbs'].pop(key)
    cluster_ids = [c['id'] for c in state['clusters']]
    task_clusters = [t.get('resource_cluster') for t in state['tasks'].values()]
    for key, record in list(state['resource_inspections'].items()):
        if key not in cluster_ids and key not in task_clusters and now > record.get('reinspect_at', 0) + 60:
            state['resource_inspections'].pop(key)
    for key in list(state['expansion_seen'].keys()):
        if now - state['expansion_seen'][key] > 600:
            state['expansion_seen'].pop(key)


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
    for key in list(state['formation_geometry'].keys()):
        if not key.endswith(suffix):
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
    """S06 building memory (forgotten only after a visited, observed absence) and finished construction records."""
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
        if key.startswith('building_') and key[9:] not in state['enemy_buildings'] and now - state['searched'][key]['at'] > 120:
            state['searched'].pop(key)
    for key, rec in list(state['builds'].items()):
        if rec.get('status') in ['submitted', 'ordered', 'placeholder_or_pending']:
            continue
        standing = rec.get('tag') is not None and str(rec['tag']) in alive
        if standing and (rec.get('status') == 'foundation' or rec['type'] == 86):
            continue
        if now - max(rec.get('at', now), rec.get('completed_at', -999), rec.get('failed_at', -999)) > 120:
            state['builds'].pop(key)


def prune_state(obs, state):
    prune_own_unit_records(obs, state)
    prune_scout_tasks(obs, state)
    prune_histories_and_timers(obs, state)
    prune_memory_and_builds(obs, state)
