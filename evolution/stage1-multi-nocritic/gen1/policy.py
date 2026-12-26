"""stage1-multi-nocritic-gen1: latched early defense, fast third base, double-Evo upgrades,
committed combat with supply/maxed/counter-attack launches and a speedling base-denial squad.

Editing parent: initial (its metadata, ledger, construction, harvesting, injects,
reinforcement waves and detection code are retained). Planner changes C01-C10 are
implemented here; C11 (Brood Lords) is deliberately deferred by the plan.
Geometry, timings and force weights are heuristics, not hidden engine queries.
Enemy upgrade levels are a labelled time-based assumption (plan U06/G04).
SUCCESS describes scheduling, never command acceptance or a completed effect.
"""
POLICY_API_VERSION = 1
UNIT_TYPES = [104, 105, 106, 89, 86, 151, 103, 116, 100, 101, 88, 97, 91, 90, 126, 110, 107, 688, 687, 129, 128, 99, 98, 94, 92, 112, 87, 138, 137, 502, 503, 114, 108, 9, 118, 117, 109, 102, 8, 111, 499]
TOWNS = [86, 100, 101]
BUILDINGS = [86, 88, 89, 90, 91, 92, 94, 97, 98, 99]
MOBILE = [105, 110, 107, 688, 112]
AIR_WEAPONS = [107, 126, 112, 99, 108]
ANTI_AIR = [126, 99, 107, 108, 112]
HARMLESS = [103, 151, 106, 129, 128, 687, 113, 501, 1912, 892, 893, 12, 13, 14, 15, 16, 17]
WORKERS = [104, 116, 45, 84]
WEIGHTS = {'105': 0.5, '9': 1.5, '110': 2, '107': 2.2, '688': 3, '126': 2, '108': 2.5, '112': 2.5, '502': 6, '503': 6, '109': 7, '114': 6, '98': 4, '99': 4, '118': 2, '117': 2.2, '289': 0.5}
SUPPLY = {'105': 0.5, '110': 2, '107': 2, '688': 3, '112': 2}
ENEMY_SUPPLY = {'105': 0.5, '9': 0.5, '110': 2, '688': 3, '107': 2, '126': 2, '108': 2, '112': 2, '114': 4, '111': 2, '494': 3, '109': 6, '502': 3, '503': 3, '499': 3, '289': 0, '118': 2, '117': 2}
VALUE = {'105': 25, '9': 50, '110': 100, '688': 200, '107': 150, '126': 150, '108': 200, '112': 250, '114': 550, '111': 250, '494': 175, '109': 475, '502': 300, '503': 300, '499': 300, '104': 50, '98': 150, '99': 125, '118': 100, '117': 150, '289': 0}
DEFENSE_WEIGHTS = {'110': 2.0, '105': 0.5, '126': 2.0, '98': 4.0, '688': 3.0, '107': 2.2}
MORPHS = {'100': [150, 100, 0], '101': [200, 150, 0], '688': [25, 75, 1], '129': [50, 50, 0]}
MORPH_ABILITIES = [1216, 1218, 2330, 1448]
# [upgrade, producer type (86 = any hatchery/hive), research ability, minerals, gas, prior level, prerequisite tech]
UPGRADES = [[59, 90, 1192, 100, 100, 0, 89], [56, 90, 1189, 150, 150, 0, 89], [2, 97, 216, 100, 100, 0, 100], [134, 91, 1282, 100, 100, 0, 100], [135, 91, 1283, 100, 100, 134, 100], [60, 90, 1193, 150, 150, 59, 100], [57, 90, 1190, 225, 225, 56, 100], [62, 86, 1223, 100, 100, 0, 89], [61, 90, 1194, 200, 200, 60, 101], [58, 90, 1191, 300, 300, 57, 101], [66, 89, 1253, 100, 100, 0, 89]]
SPLASH = [9, 111, 494, 502, 503, 688]
TARGET_PRIORITY = [9, 111, 503, 502, 499, 688, 107, 126, 110]
ARMY_FLOOR_POINTS = [[300, 12], [390, 24], [450, 40], [510, 56]]
DIRECTIONS = [[1, 0], [0.70710678, 0.70710678], [0, 1], [-0.70710678, 0.70710678], [-1, 0], [-0.70710678, -0.70710678], [0, -1], [0.70710678, -0.70710678]]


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
            'core_samples': [], 'safe_army_points': [],
            'larva_cycle': 0, 'next_transfer': 0, 'gas_imbalance_since': None,
            'next_replacement_check': 0, 'replacement': False, 'critical_replacement': False,
            'expansion_trip': None, 'route_request': None, 'starved_samples': [],
            'milestones': {}, 'offense': {'launches': 0, 'departed': False, 'enemy_half': False,
            'max_forward_distance': 0, 'contact_at': None, 'building_target_at': None,
            'building_hp_loss': 0, 'last_effect': 0}, 'task_outcomes': {}, 'blockers': {},
            # Plan C02/C09: inferred opening read and the latched early-threat branch (separate from seen facts).
            'opening_read': {'value': None, 'at': None, 'evidence_tags': []},
            'latch': {'active': False, 'set_at': None, 'reason': None, 'kind': None, 'repelled_at': None,
                      'enemy_attack_value_peak': 0, 'enemy_lost': 0, 'attack_seen_at': None,
                      'repel_since': None, 'released_at': None, 'sets': 0, 'counter_launched': False},
            'threat_evidence': {}, 'last_threat_near_bases': -999,
            # Plan C06: casualty ledger (60 s window) and the current home-defense episode.
            'casualties': [], 'defense': None, 'counter_until': None, 'favorable_trade_at': 0, 'maxed_since': None,
            # Plan E02 remax rule, K02/K03 contact and commit tracking, K05 staging, M01 regroup bound.
            'army_supply_history': [], 'remax': None, 'contact_hp_marks': {}, 'recent_core_damage_at': -999,
            'commit_bad_since': None, 'staging': None, 'staging_done': {}, 'regroup_left_at': -999,
            # Plan C07/C09: base-denial squad, overlord pickets/posts, ling scouts and the expansion sweep.
            'denial': {'status': 'idle', 'target': None, 'next_at': 0, 'at': 0, 'refill': False}, 'pickets': {}, 'overlord_posts': {},
            'picket_state': {}, 'own_last_seen': {}, 'last_defense_won': None,
            'post_danger': {}, 'ling_scouts': {}, 'ling_scout_state': {}, 'expansion_seen': {}, 'expansion_danger': {},
            'expansion_rank': None, 'visits_at': -999, 'picket_losses': 0,
            'scout_failure_count': 0, 'base_initial_minerals': {}, 'base_attacked_at': {}}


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


def tick_index(obs, state):
    """Per-tick lookup tables over obs['own_units'] (positions by tag, distinct order abilities, unfinished types)
    plus a count cache. Rebuilt whenever the observation changes and cleared by the last leaf, so it never grows."""
    stamp = [obs.get('game_loop'), obs['game_seconds'], len(obs['own_units'])]
    index = state.get('tick_index')
    if index and index['stamp'] == stamp:
        return index
    rows = {}
    orders = {}
    unfinished = {}
    for u in obs['own_units']:
        rows[str(u['tag'])] = u['unit_type']
        distinct = []
        for o in u['orders']:
            if o['ability_id'] not in distinct:
                distinct.append(o['ability_id'])
        for ability in distinct:
            orders[str(ability)] = orders.get(str(ability), 0) + 1
        if u['build_progress'] < 1:
            unfinished[str(u['unit_type'])] = unfinished.get(str(u['unit_type']), 0) + 1
        if u['unit_type'] in [687, 128]:
            unfinished['cocoon_' + str(u['unit_type'])] = unfinished.get('cocoon_' + str(u['unit_type']), 0) + 1
    index = {'stamp': stamp, 'rows': rows, 'orders': orders, 'unfinished': unfinished, 'counts': {}}
    state['tick_index'] = index
    return index


def own_unit(obs, tag):
    return next_row(obs['own_units'], tag)


def is_morphing(unit, state):
    req = state['requests'].get(str(unit['tag']))
    return (unit['unit_type'] in [128, 687] or unit['build_progress'] < 1
            or any(has_order(unit, a) for a in MORPH_ABILITIES)
            or bool(req and str(req.get('type')) in MORPHS))


def pending(obs, state, typ):
    ability = creation(obs, typ)
    packet = 2 if typ == 105 else 1
    index = tick_index(obs, state)
    orders = index['orders'].get(str(ability), 0) if ability is not None else 0
    cocoon = {688: 687, 129: 128}.get(typ)
    unfinished = index['unfinished'].get(str(typ), 0) + (index['unfinished'].get('cocoon_' + str(cocoon), 0) if cocoon else 0)
    provisional = 0
    for key, r in state['requests'].items():
        if r.get('type') != typ or index['rows'].get(key) != r['source']:
            continue
        actor = own_unit(obs, int(key))
        if actor is not None and not has_order(actor, ability):
            provisional += 1
    # SDK pending and actual orders/cocoons overlap. Newly proposed actors do not.
    return (max(obs['unit_data'].get(str(typ), {}).get('pending', 0), orders, unfinished) + provisional) * packet


def count(obs, state, typ):
    """Ready (not morphing) plus pending; cached per tick, keyed by request and committed-actor counts (both change on every produce)."""
    index = tick_index(obs, state)
    key = str(typ) + '_' + str(len(state['requests'])) + '_' + str(len(state['ledger']['actors']))
    if key not in index['counts']:
        index['counts'][key] = len([u for u in ready(obs, [typ]) if not is_morphing(u, state)]) + pending(obs, state, typ)
    return index['counts'][key]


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
    """No ground-threatening enemy sighting in the last 10 s within radius (workers only within 3).
    The filtered sighting list is cached per tick in state['safe_cache'] (replaced every tick, reset after assess_enemy)."""
    cache = state.get('safe_cache')
    if not cache or cache['now'] != state['now']:
        ground = {'is_flying': False}
        sightings = list(state['enemy_mobile'].values()) + list(state['enemy_buildings'].values())
        rows = [[e['x'], e['y'], e['unit_type'] in WORKERS] for e in sightings
                if state['now'] - e['seen'] <= 10 and potential_harm(e, ground)]
        cache = {'now': state['now'], 'rows': rows}
        state['safe_cache'] = cache
    for row in cache['rows']:
        reach = min(radius, 3) if row[2] else radius
        dx = row[0] - loc['x']
        dy = row[1] - loc['y']
        if dx * dx + dy * dy < reach * reach:
            return False
    return True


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
            if not key.startswith('static_') and not key.startswith('gas_') and not key.startswith('latch_spine'):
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
    greater_spire = any(e['unit_type'] == 102 and now - e['seen'] <= 180 for e in state['enemy_buildings'].values())
    # Plan A06/T07: Spire + Corruptors when >= 2 Brood Lords or a Greater Spire is seen.
    if state['broodlords'] >= 2 or greater_spire or len(flying) >= 12 and len(state['air_retreats']) >= 2:
        state.update(heavy_air=True, heavy_at=now)
    if ground >= 10 and not flying:
        if now - state['air_at'] >= 120:
            state['air'] = False
        if now - state['heavy_at'] >= 120:
            state['heavy_air'] = False
    # Plan U04: the 'air' share table needs >= 5 Mutalisks or Brood Lords; a lone flyer keeps spores/queens only.
    air_shares = state['air'] and (state['mutalisks'] >= 5 or state['broodlords'] >= 1 or state['heavy_air'])
    wanted = 'air' if air_shares else 'swarm' if ground and sum(weight(e) for e in recent if e['unit_type'] in [9, 105]) >= ground / 2 else 'ranged' if ground else 'default'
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
    initialize_revision_state(state)
    state['ledger'] = {'minerals': obs['minerals'], 'gas': obs['vespene'], 'supply': max(0, obs['supply_left']),
                       'actors': [], 'reserved_minerals': 0, 'reserved_gas': 0, 'reservation': None, 'reserved_supply': 0}
    state['obligation_queue'] = []
    state['task_outcomes'] = {}
    state['blockers'] = {}
    reconcile_morph_roles(obs, state)
    record_casualties(obs, state)
    reconcile_requests(obs, state)
    state['tick_index'] = None
    assess_enemy(obs, state)
    state['safe_cache'] = None
    record_damage(obs, state)
    state['own_upgrade_levels'] = sum(u in obs['upgrades'] for u in [56, 57, 58, 59, 60, 61])
    record_expansion_visits(obs, state)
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
    record_army_supply(obs, state)
    prune_state(obs, state)
    state['previous_tick'] = state['now']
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
    cost = production_cost(obs, typ)
    ledger = state['ledger']
    if (ledger['minerals'] - (0 if protected else ledger['reserved_minerals']) < cost[0]
            or ledger['gas'] - (0 if protected else ledger['reserved_gas']) < cost[1]):
        # Same affordability test emit() applies; checked first so unaffordable morphs skip the producer scan.
        state['blockers']['produce_' + str(typ)] = 'waiting_resources'
        return False
    producer_types = {126: TOWNS, 100: [86], 101: [100], 688: [110], 129: [106]}.get(typ, [151])
    actors = [u for u in ready(obs, producer_types) if available_actor(state, u) and not u['orders'] and not is_morphing(u, state)]
    if typ == 100:
        actors = [u for u in actors if nearby(ready(obs, [126]), u, 12)]
    actors.sort(key=lambda u: (state['roles'].get(str(u['tag'])) == 'scout', u['tag']))
    if typ in [688, 129]:
        # Only the first acceptable producer is used, so stop at the first one passing the checks.
        chosen = None
        for u in actors:
            if health(u) >= 0.8 and (typ != 688 or elective_morph_actor(obs, state, u)) and safe(state, u, 15):
                chosen = u
                break
        actors = [chosen] if chosen else []
    if not actors:
        state['blockers']['produce_' + str(typ)] = 'no_idle_safe_current_producer'
        return False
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
    # E05: public map.expansions sites first; the parent's resource-cluster discovery stays as fallback.
    cluster = select_expansion_site(obs, state) or select_expansion(obs, state)
    if not cluster:
        schedule_resource_discovery(obs, state)
        state['route_request'] = {'point': toward(obs, obs['map']['start'], obs['map']['center'], 24, 14), 'purpose': 'resource_discovery'}
        return 'waiting_discovery'
    if state['now'] - cluster['visited'] > 30 and not cluster.get('public_site'):
        state['route_request'] = {'point': position(cluster), 'purpose': 'resource_revisit'}
    candidates = cluster.get('candidates') or expansion_candidates(obs, state, cluster)
    state['expansion_target'] = {'id': cluster['id'], 'x': cluster['x'], 'y': cluster['y']}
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
    for b in bases:
        if any(weight(e)>0 and distance2(e,b)<=625 for e in home) or any(distance2(d,b)<=225 for d in state['home_damage']):
            state['base_attacked_at'][str(b['tag'])]=state['now']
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


def force_assessment(allies, enemies, factor):
    relevant = [e for e in enemies if relevant_enemy_value(e, allies) > 0]
    margin = 1.5 if any(e['unit_type'] in [9, 503] for e in relevant) or sum(e['unit_type'] == 98 for e in relevant) >= 2 else 1.2
    return score_force(allies, relevant, margin, factor)


def score_force(allies, relevant, margin, factor):
    # U06: own weights carry the upgrade factor (time-assumed enemy upgrade levels, not observed).
    enemy_ground = sum(relevant_enemy_value(e, allies) for e in relevant if not e['is_flying'])
    enemy_air = sum(relevant_enemy_value(e, allies) for e in relevant if e['is_flying'])
    ground_only = factor * sum(weight(a) for a in allies if attack_domains(a)['ground'] and not attack_domains(a)['air'])
    air_only = factor * sum(weight(a) for a in allies if attack_domains(a)['air'] and not attack_domains(a)['ground'])
    dual = factor * sum(weight(a) for a in allies if attack_domains(a)['air'] and attack_domains(a)['ground'])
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
    # Plan E01 stage targets: opening 17, two bases 30, third base started 44, three mining 55, four 66.
    towns = resource_townhall_count(obs, state)
    target_count = 17
    if resource_base_in_flight(obs, state):
        target_count = 22
    if state['usable_bases'] >= 2:
        target_count = 30
    if towns >= 3:
        target_count = 44
    if state['usable_bases'] >= 3:
        target_count = 55
    if state['usable_bases'] >= 4:
        target_count = 66
    if state['natural_wait'] is not None and state['now'] - state['natural_wait'] >= 20:
        target_count = max(target_count, min(24, state['capacity']))
    if latch_active(state):
        living = effective_workers(obs, state, False)
        target_count = min(target_count, min(26, max(living, 20)))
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
    # Plan E03: 1 at 16 drones, 2 at 30, 3-4 at 38, 5-6 at 50 with a third base, 7-8 at Hive/air tech.
    demand = 1 if eligible and workers >= 16 else 0
    if workers >= 30:
        demand = 2
    if workers >= 38:
        demand = 4
    if workers >= 50 and (state['usable_bases'] >= 3 or resource_townhall_count(obs, state) >= 3):
        demand = 6
    if workers >= 50 and (count(obs, state, 101) > 0 or planned_structure_count(obs, state, 92) > 0):
        demand = 8
    if latch_active(state):
        demand = min(demand, 2)
    elif state['home_recall']:
        demand = max(1 if eligible else 0, min(demand, len(operating_extractors(obs, state))))
    return demand


def queen_target(obs, state):
    # Plan E10/BO-D3: 1 inject queen per townhall plus 2 spare from 3 bases (max 10); latch 3-4 total.
    operating = base_queen_coverage(obs, state)
    spare = 2 if operating >= 3 or state['air'] else 1 if effective_workers(obs, state, True) >= 28 else 0
    if state.get('unknown_insurance'):
        spare = max(spare, 1)
    desired = min(10, operating + spare) if operating else 0
    if latch_active(state) and operating:
        lings = sum(e['unit_type'] == 105 for e in state['enemy_mobile'].values())
        desired = max(desired, 4 if lings >= 10 else 3)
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
    active_scouts.extend(state['ling_scouts'].values())
    raid_tags = denial_squad_tags(obs, state)
    traveling = state['mode'] not in ['assemble', 'regroup', 'defend']
    protected_core = list(state['core']) if traveling else []
    home_hydras = sorted([u for u in ready(obs, [107]) if u['tag'] not in raid_tags and u['tag'] not in recovering and u['tag'] not in protected_core and health(u) >= 0.7],
                         key=lambda u: (state['roles'].get(str(u['tag'])) != 'home', distance2(u, obs['map']['start']), u['tag']))[:2] if state['air'] and (len(ready(obs, [107])) >= 8 or state['home_force']['air'] > 0 and state['home_force']['air_ratio'] < 1.2) else []
    home_tags = [u['tag'] for u in home_hydras]
    lings = [u for u in ready(obs, [105]) if u['tag'] not in active_scouts and u['tag'] not in raid_tags and u['tag'] not in protected_core and health(u) >= 0.7]
    # Plan K01: home squad of 2 lings + 2 roaches (4 roaches without lings) plus queens.
    home_tags.extend([u['tag'] for u in sorted(lings, key=lambda u: u['tag'])[:2]])
    if len(ready(obs, [110])) >= 4:
        reserves = sorted([u for u in ready(obs, [110]) if u['tag'] not in raid_tags and u['tag'] not in recovering and u['tag'] not in protected_core and not is_morphing(u,state) and health(u) >= 0.7], key=lambda u: (state['roles'].get(str(u['tag'])) != 'home', distance2(u, obs['map']['start']), u['tag']))[:(4 if len(lings) < 2 else 2)]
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
            role = 'denial'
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


def select_phase(obs, state):
    # Plan phases: opening -> early_game -> mid_game -> late_game -> end_game (observable triggers only).
    workers = effective_workers(obs, state, False)
    now = state['now']
    state['recovery'] = workers < 24 or not tech(obs, 89) or not tech(obs, 97)
    towns = resource_townhall_count(obs, state)
    if obs['supply_used'] >= 186:
        if state['maxed_since'] is None:
            state['maxed_since'] = now
    else:
        state['maxed_since'] = None
    initial = sum(state['base_initial_minerals'].values())
    remaining = sum(b['minerals'] for b in state['bases'] if str(b['tag']) in state['base_initial_minerals'])
    mined_out = initial > 0 and remaining < 0.3 * initial and now >= 600
    enemy_towns = [e for e in state['enemy_buildings'].values() if e['unit_type'] in TOWNS]
    hunted = now >= 900 and len(enemy_towns) <= 1
    stalemate = state['maxed_since'] is not None and now - state['maxed_since'] >= 300 and now - state['favorable_trade_at'] >= 300
    if mined_out or hunted or now >= 1800 or stalemate:
        state['phase'] = 'end_game'
    elif tech(obs, 101) or now >= 780:
        state['phase'] = 'late_game'
    elif tech(obs, 100) and (towns >= 3 or state['latch']['released_at'] is not None and towns >= 2):
        state['phase'] = 'mid_game'
    elif tech(obs, 89) and (towns >= 2 or resource_base_in_flight(obs, state)):
        state['phase'] = 'early_game'
    else:
        state['phase'] = 'opening'
    if not operational_townhalls(obs, state) and not units(obs, 104) and not units(obs, 151):
        state['blockers']['economic_recovery'] = 'no_worker_no_base_no_larva'


def choose_plan(obs, state):
    home_assessment(obs, state)
    update_opening_read(obs, state)
    update_early_threat_latch(obs, state)
    update_defense_episode(obs, state)
    evaluate_replacement(obs, state)
    select_phase(obs, state)
    selected_gas_targets(obs, state, operating_extractors(obs, state))
    state['worker_target'] = worker_target(obs, state)
    state['gas_demand'] = gas_demand(obs, state)
    state['queen_target'] = queen_target(obs, state)
    assign_ling_scouts(obs, state)
    assign_overlord_pickets(obs, state)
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
    # Plan E09: add 2 supply of lead per townhall with an inject running.
    injecting = sum(state['inject_locks'].get(str(b['tag']), 0) > now for b in operational_townhalls(obs, state))
    lead = max(6 if used < 40 else 10 if used < 100 else 16, 2 * injecting, growth * 25)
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
    # Plan E11: with a 3000+ bank at the 200 cap keep one spare Overlord pair against overlord losses.
    if obs['minerals'] >= 3000 and obs['supply_cap'] >= 200 and not pending(obs, state, 106):
        provided = 8 * len(ready(obs, [106])) + 6 * len(operational_townhalls(obs, state))
        if provided < 216:
            produce(obs, state, out, 106, False)


def manage_queens(obs, state, out):
    coverage = base_queen_coverage(obs, state)
    desired = state['queen_target']
    for packet in range(max(0, int(desired - count(obs, state, 126)))):
        purpose = 'base_inject_queen' if count(obs, state, 126) < coverage else 'spare_queen'
        if purpose == 'spare_queen' and count(obs, state, 110) < 4 and not state['air'] and not state.get('unknown_insurance') and not latch_active(state):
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
    latched = latch_active(state)
    # BO03: pool at 14 drones (any drone after 3:00); rebuilt at top priority if destroyed.
    if not planned_structure_count(obs, state, 89) and living >= (1 if state['now'] >= 180 or latched else 14):
        if not ensure_building(obs, state, out, 89, 1, state['ledger']['reservation'] is None):
            if construction_workers(obs, state):
                reserve_item(state, 'pool', 200, 0)
    if tech(obs, 89):
        manage_queens(obs, state, out)
    # BO04: natural hatchery; an enemy force at home delays it (BO04 recovery), visibility flicker does not.
    if state['natural_wait'] is not None and state['usable_bases'] < 2 and resource_townhall_count(obs, state) < 2 and not state['home_recall']:
        outcome = manage_expansion(obs, state, out, state['ledger']['reservation'] is None)
        state['task_outcomes']['natural'] = outcome
        if outcome == 'waiting_resources':
            reserve_item(state, 'natural', 300, 0)
    manage_gas(obs, state, out)
    # BO08 / BO-D1: Roach Warren after the first extractor at 18 drones, at once when latched.
    if tech(obs, 89) and (units(obs, 88) and workers >= 18 or latched or state['now'] >= 300 and workers >= 12):
        if not planned_structure_count(obs, state, 97):
            if not ensure_building(obs, state, out, 97, 1, latched) and construction_workers(obs, state):
                reserve_item(state, 'warren', 150, 0)
    # BO07: four opening lings (two scouts, two home watchers) once the first queen is queued.
    if tech(obs, 89) and count(obs, state, 126) > 0 and not tech(obs, 97):
        for larva in units(obs, 151):
            if count(obs, state, 105) >= 4:
                break
            if not fund_production(obs, state, out, 105, 'opening_lings'):
                break
    # BO12: roach floor 4 (6 for an unknown read or seen lings/banes) before further drones.
    floor = roach_floor(obs, state)
    if tech(obs, 97) and count(obs, state, 110) < floor:
        for larva in units(obs, 151):
            if count(obs, state, 110) >= floor or not fund_production(obs, state, out, 110, 'roach_defense_floor'):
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


def next_army_type(obs, state):
    """Plan U01-U04: roach floor, roach fill before the Den, then supply-share deficits by composition."""
    roaches = count(obs, state, 110)
    hydras = count(obs, state, 107)
    ravagers = count(obs, state, 688)
    corruptors = count(obs, state, 112)
    if not tech(obs, 97):
        return 105 if tech(obs, 89) and count(obs, state, 105) < 4 else None
    if roaches < roach_floor(obs, state):
        return 110
    if state['heavy_air'] and tech(obs, 92):
        goal = max(6, 2 * state['broodlords'])
        if corruptors < goal:
            return 112
    if not tech(obs, 91):
        spines = sum(e['unit_type'] == 98 for e in state['enemy_buildings'].values())
        if spines >= 2 and ravagers < 2 and roaches > roach_floor(obs, state) + 2:
            return 688
        return 110
    shares = {'default': [0.45, 0.40, 0.10], 'ranged': [0.45, 0.40, 0.10], 'swarm': [0.60, 0.30, 0.10],
              'air': [0.30, 0.60, 0.05], 'ultra': [0.55, 0.30, 0.15]}[state['composition']]
    total = 2 * roaches + 2 * hydras + 3 * ravagers
    target_supply = max(54, total + 4)
    deficits = [[110, (shares[0] * target_supply - 2 * roaches) / shares[0]],
                [107, (shares[1] * target_supply - 2 * hydras) / shares[1]],
                [688, (shares[2] * target_supply - 3 * ravagers) / shares[2]]]
    if ravagers >= ravager_cap(state) or roaches <= (6 if state['air'] else 12):
        deficits = [d for d in deficits if d[0] != 688]
    return max(deficits, key=lambda d: d[1])[0]


def ravager_cap(state):
    casters = any(e['unit_type'] in [111, 502, 503] for e in state['enemy_mobile'].values())
    casters = casters or any(e['unit_type'] == 504 for e in state['enemy_buildings'].values())
    return 8 if casters else 6


def roach_floor(obs, state):
    """BO12/U01: 4 roaches, 6 for an unknown read or seen lings/banes; latch kind sets 8 (6 ling/bane)."""
    floor = 4
    lings = sum(e['unit_type'] in [105, 9] for e in state['enemy_mobile'].values())
    if state['opening_read']['value'] == 'unknown' or lings >= 4:
        floor = 6
    if latch_active(state):
        floor = 6 if state['latch']['kind'] == 'lingbane' else 8
    return floor


def army_supply_count(obs, state):
    """Army supply excluding queens, counting eggs/cocoons already paid for."""
    return (2 * count(obs, state, 110) + 2 * count(obs, state, 107) + 3 * count(obs, state, 688)
            + 0.5 * count(obs, state, 105) + 2 * count(obs, state, 112))


def remembered_enemy_supply(state):
    """S06: enemy army memory, full weight for 60 s and half weight to 120 s."""
    now = state['now']
    total = 0
    for e in state['enemy_mobile'].values():
        if e['unit_type'] in WORKERS or e['is_structure']:
            continue
        factor = 1 if now - e['seen'] <= 60 else 0.5
        total += ENEMY_SUPPLY.get(str(e['unit_type']), 2 if weight(e) > 0 else 0) * factor
    return total


def army_floor(obs, state):
    """U02: time-scaled army supply floor (12 at 5:00 ... 56 at 8:30) or 1.2x remembered enemy supply."""
    now = state['now']
    floor = 0
    for index, row in enumerate(ARMY_FLOOR_POINTS):
        if now >= row[0]:
            floor = row[1]
            if index + 1 < len(ARMY_FLOOR_POINTS):
                upper = ARMY_FLOOR_POINTS[index + 1]
                floor = row[1] + (upper[1] - row[1]) * (now - row[0]) / (upper[0] - row[0])
    if now < ARMY_FLOOR_POINTS[0][0]:
        return 0
    return max(floor, 1.2 * remembered_enemy_supply(state))


def army_floor_deficit(obs, state):
    return army_floor(obs, state) - army_supply_count(obs, state)


def scout_replacement_due(obs, state):
    """S05/S07: replace a dead scout ling at most once per 30 s while home is quiet."""
    scouts = [tag for tag in state['ling_scouts'].values() if own_unit(obs, tag)]
    losses = [t for t in state['scout_losses'] if state['now'] - t <= 60]
    recent = state.get('scout_replacement_at', -999)
    return (tech(obs, 89) and len(scouts) < 2 and state['home_quiet'] >= 15 and state['now'] - recent >= 30
            and len(losses) <= 2 and count(obs, state, 105) - len(denial_squad_tags(obs, state)) < 4)


def drone_turn(obs, state, workers, typ):
    """E02 larva allocation after supply/emergency/queen/floor branches: stage ratios and the remax rule."""
    if workers >= state['worker_target'] or state['home_recall']:
        return False
    if workers < 10 or typ is None:
        return True
    if tech(obs, 97) and count(obs, state, 110) < roach_floor(obs, state):
        return False
    if state['remax']:
        return False
    if army_floor_deficit(obs, state) > 0 and (workers >= 44 or state['now'] >= 390):
        return False
    if workers >= 66:
        return False
    if state['now'] < 360 and not latch_active(state):
        return state['larva_cycle'] % 4 != 3
    return state['larva_cycle'] % 2 == 0


def drone_fallback_allowed(obs, state, workers, typ):
    """A Drone may take a larva the army item could not use only when the army item is gas-blocked, or when
    no army-first rule (latch, E02 remax, U02 floor deficit) is active."""
    if workers >= state['worker_target'] or state['home_recall'] or latch_active(state):
        return False
    gas_blocked = typ is not None and state['ledger']['gas'] < production_cost(obs, typ)[1]
    army_first = state['remax'] is not None or army_floor_deficit(obs, state) > 0 and (workers >= 44 or state['now'] >= 390)
    return gas_blocked or not army_first


def army_production(obs, state, out):
    if scout_replacement_due(obs, state) and produce(obs, state, out, 105, False):
        state['scout_replacement_at'] = state['now']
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
        if drone_turn(obs, state, workers, typ):
            if produce(obs, state, out, 104, False):
                state['larva_cycle'] += 1
                state['task_outcomes']['larva'] = 'drone'
                continue
        if typ is not None and produce(obs, state, out, typ, False):
            state['larva_cycle'] += 1
            state['task_outcomes']['larva'] = 'army_' + str(typ)
        elif drone_fallback_allowed(obs, state, workers, typ) and produce(obs, state, out, 104, False):
            state['larva_cycle'] += 1
        else:
            # produce() picks any idle larva, so an iteration that spent nothing cannot succeed for the next larva.
            break


def next_technology(obs, state):
    """Plan T01/BO13-BO20: Lair -> 2 Evolution Chambers -> Den -> Overseer -> (Spire) -> Pit -> Hive."""
    workers = effective_workers(obs, state, True)
    if not tech(obs, 97):
        return None
    latched = latch_active(state)
    lair_started = count(obs, state, 100) + count(obs, state, 101) > 0
    if not lair_started and not latched:
        drones = 38 if state['opening_read']['value'] == 'unknown' else 34
        queens = len(ready(obs, [126])) >= 2
        floor = count(obs, state, 110) >= roach_floor(obs, state)
        early_air = state['air'] and workers >= 18 and queens
        if (workers >= drones and queens and floor or early_air) and state['home_quiet'] >= 15:
            return {'kind': 'train', 'type': 100, 'cost': production_cost(obs, 100)}
    if lair_started and workers >= 38 and planned_structure_count(obs, state, 90) < 2:
        return {'kind': 'build', 'type': 90, 'cost': production_cost(obs, 90), 'desired': 2}
    if tech(obs, 100) and not planned_structure_count(obs, state, 91):
        return {'kind': 'build', 'type': 91, 'cost': production_cost(obs, 91)}
    if tech(obs, 100) and count(obs, state, 129) < overseer_target(obs, state):
        return {'kind': 'train', 'type': 129, 'cost': production_cost(obs, 129)}
    if state['heavy_air'] and tech(obs, 100) and not planned_structure_count(obs, state, 92):
        return {'kind': 'build', 'type': 92, 'cost': production_cost(obs, 92)}
    missile_started = 59 in obs['upgrades'] or any(has_order(u, 1192) for u in units(obs, 90))
    if tech(obs, 100) and missile_started and workers >= 50 and not planned_structure_count(obs, state, 94):
        return {'kind': 'build', 'type': 94, 'cost': production_cost(obs, 94)}
    if tech(obs, 94) and tech(obs, 100) and not count(obs, state, 101):
        return {'kind': 'train', 'type': 101, 'cost': production_cost(obs, 101)}
    return None


def overseer_target(obs, state):
    """T06/A09: one Overseer with the army; two when stealth units/Lurker Den are known or the army is far away."""
    lurkers = any(e['unit_type'] in [502, 503] for e in state['enemy_mobile'].values())
    lurkers = lurkers or any(e['unit_type'] == 504 for e in state['enemy_buildings'].values())
    core = [u for u in ready(obs, MOBILE) if u['tag'] in state['core']]
    far = bool(core) and all(distance2(u, obs['map']['start']) > 1600 for u in core[:3])
    return 2 if detection_needed(state) or lurkers or far else 1


def research_producers(obs, state, row):
    """Idle producers for one UPGRADES row; Overlord speed uses a Hatchery (Hive last, never the Lair)."""
    producer = row[1]
    types = [86] if producer == 86 else [producer]
    actors = [u for u in ready(obs, types) if not u['orders'] and available_actor(state, u) and not is_morphing(u, state)]
    if producer == 86 and not actors:
        actors = [u for u in ready(obs, [101]) if not u['orders'] and available_actor(state, u)]
    return actors


def research_eligible(obs, state, row):
    """T03: producer idle, prerequisite ready, prior level done; no hydra/worker/supply gates."""
    upgrade, producer, ability, minerals, gas, prior, prerequisite = row
    if state['now'] < state['research_attempts'].get(str(upgrade), {}).get('retry_at', 0):
        return False
    if upgrade in obs['upgrades'] or prior and prior not in obs['upgrades'] or not tech(obs, prerequisite):
        return False
    if any(has_order(u, ability) for u in obs['own_units']) or any(r.get('upgrade') == upgrade for r in state['requests'].values()):
        return False
    if producer == 90 and latch_active(state) and obs['minerals'] < 300:
        return False
    if upgrade == 62:
        glial = 2 in obs['upgrades'] or any(has_order(u, 216) for u in units(obs, 97))
        if not glial or not planned_structure_count(obs, state, 91):
            return False
    if upgrade == 66 and not (count(obs, state, 101) > 0 or state['now'] >= 600 and obs['vespene'] >= 300):
        return False
    return bool(research_producers(obs, state, row))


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
    if state['home_recall'] or state['critical_replacement'] or state['recovery']:
        return
    workers = effective_workers(obs, state, True)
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
            state['task_outcomes']['research_' + str(upgrade)] = 'proposed'
        elif not item and state['ledger']['reservation'] is None and workers >= 50:
            # T05: beyond 50 drones research outranks further drones when both cannot be afforded.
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
    if effective_workers(obs, state, True) < 44 or state['mining_bases'] < 2 or obs['minerals'] < 400 or state['critical_replacement']:
        return False
    if sum(r['duration'] for r in state['starved_samples']) < 20 or state['ledger']['supply'] < 4:
        return False
    bases = operational_townhalls(obs, state)
    if not all(state['inject_locks'].get(str(b['tag']), 0) > state['now'] for b in bases):
        return False
    return not any(r.get('macro') and (r['status'] in ['submitted', 'ordered', 'placeholder_or_pending', 'foundation'] or state['now'] - r.get('completed_at', -999) < 60) for r in state['builds'].values())


def macro_actions(obs, state):
    """Macro priority order (plan E02/T05): supply, recovery, emergency and latch defense, opening,
    army floors, static defense, expansions, tech/research, base-denial lings, drones/army, macro hatch."""
    out = []
    recover_expansion_workers(obs, state, out)
    manage_supply(obs, state, out)
    recovery_actions(obs, state, out)
    cancel_exposed_third_on_latch(obs, state, out)
    if state['critical_replacement'] and not state['home_recall']:
        outcome = manage_expansion(obs, state, out, state['ledger']['reservation'] is None)
        state['task_outcomes']['critical_replacement'] = outcome
        if outcome == 'waiting_resources':
            reserve_item(state, 'critical_minerals', 300, 0)
    emergency_defense(obs, state, out)
    latch_defense_production(obs, state, out)
    execute_opening(obs, state, out)
    army_floor_production(obs, state, out)
    defensive_structures(obs, state, out)
    bank_static_defense(obs, state, out)
    expanding = growth_expansion_due(obs, state) or state['replacement'] and state['home_quiet'] >= 15
    if expanding:
        outcome = manage_expansion(obs, state, out, state['ledger']['reservation'] is None)
        state['task_outcomes']['growth_base'] = outcome
        if outcome == 'waiting_resources':
            reserve_item(state, 'resource_expansion', 300, 0)
    item = next_technology(obs, state)
    if item and not state['home_recall']:
        actionable = bool(construction_workers(obs, state)) if item['kind'] == 'build' else bool(production_actor(obs, state, item['type']))
        if actionable and prerequisites(obs, item['type']):
            reserve_item(state, 'tech_' + str(item['type']), item['cost'][0], item['cost'][1])
        else:
            state['blockers']['tech_' + str(item['type'])] = 'no_current_producer_or_prerequisite'
    tech_and_research(obs, state, out, item if not state['home_recall'] else None)
    denial_squad_production(obs, state, out)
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
        side = -1 if state['scout_failure_count'] % 2 else 1
        route = enemy_route(obs, side)
        add_scout_task(state, 'enemy_tech', route, 2 if state['now'] >= 180 and not state['tech_seen'] else 4, 'flying')
        # S03: ground enemy scouting is owned by the dedicated ling scouts (ling_scout_actions).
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
    # S01-S03: picket/post overlords and the dedicated ling scouts are never taken by generic tasks.
    reserved = list(state['pickets'].values()) + list(state['overlord_posts'].values()) + list(state['ling_scouts'].values())
    available = [u for u in ready(obs, [106]) if not is_morphing(u, state) and u['tag'] not in reserved]
    for task in active:
        existing = own_unit(obs, task.get('actor'))
        choices = [u for u in available if u['tag'] not in used and (task['family'] == 'either'
                   or task['family'] == 'flying' and u['is_flying'] or task['family'] == 'ground' and not u['is_flying'])]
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
            note_scout_failure(state, task, 'disappeared_unknown_cause')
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
                    note_scout_failure(state, task, 'route_completed_no_tech_seen')
        else:
            fixed_goal = task['points'][task['index']]
            distance = square_root(distance2(actor, fixed_goal))
            if task.get('progress_goal') != objective_key(fixed_goal):
                task.update(progress_goal=objective_key(fixed_goal), best_distance=distance, progress_at=now)
            elif distance <= task.get('best_distance', distance) - 2:
                task.update(anchor=position(actor), progress_at=now, best_distance=distance)
    state['scout_losses'] = [t for t in state['scout_losses'] if now - t <= 60]


def note_scout_failure(state, task, reason):
    """C10: keep a running count plus a 180 s window (pruned in prune_state) instead of one record per attempt forever."""
    state['scout_failure_count'] += 1
    state['scout_failures'].append({'at': state['now'], 'task': task['id'], 'reason': reason})


def scout_actions(obs, state):
    out = []
    ling_scout_actions(obs, state, out)
    overlord_picket_actions(obs, state, out)
    for task in sorted(state['tasks'].values(), key=lambda t: (t['priority'], t['id'])):
        if task['status'] != 'traveling':
            continue
        actor = own_unit(obs, task['actor'])
        if not actor or not available_actor(state, actor):
            continue
        enemies = [e for e in nearby(obs['enemy_units'], actor, 12 if actor['is_flying'] else 10) if can_hit(e, actor)]
        if enemies or health(actor) < 0.6:
            danger = nearest(enemies, actor)
            destination = toward(obs, actor, danger, -8, 0) if danger else safe_home_point(obs, state, actor)
            command(obs, state, out, actor, 'move', destination, True)
            task.update(status='blocked', backoff_until=state['now'] + 30, revisit_at=state['now'] + 45)
            note_scout_failure(state, task, 'visible_danger_or_low_hp')
            # The blocked task retains its own route/index. An alternate edge
            # is a new task, never a reinterpretation of that saved index.
            if task.get('local_resource'):
                state['resource_inspections'][task['resource_cluster']].update(status='unsafe_approach', reinspect_at=state['now'] + 45)
            elif not task['purpose'].endswith('_alternate'):
                # C10: one alternate per purpose; nested alternates created unbounded unique tasks in the parent.
                add_scout_task(state, task['purpose'] + '_alternate', enemy_route(obs, -1 if actor['tag'] % 2 else 1), task['priority'] + 1, task['family'])
            continue
        destination = task['detour'] or task['points'][task['index']]
        if state['now'] - task['progress_at'] >= 12 and distance2(actor, destination) > 36:
            task['stalls'] += 1
            if task['stalls'] > 1:
                task.update(status='blocked', backoff_until=state['now'] + 45, revisit_at=state['now'] + 45)
                note_scout_failure(state, task, 'no_position_progress')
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
    eligible.sort(key=lambda u: (u['unit_type'] != 126, u['unit_type'] not in [110, 107], health(u), u['tag']))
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
    if memories:
        candidates = sorted(memories, key=lambda e: (e['unit_type'] not in TOWNS,
            sum(weight(d) for d in state['enemy_mobile'].values() if now - d['seen'] <= 30 and distance2(d, e) <= 400),
            -e['seen'], e['tag']))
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


def launch_kind_due(obs, state, eligible):
    """M03 launch rules (any): L1 assault supply, L2 maxed, L3 counter after a won home defense, L4 latch counter."""
    now = state['now']
    supply = combat_supply(eligible)
    enemy = remembered_enemy_supply(state)
    fortified = objective_fortification(state)
    state['launch_metrics'] = {'supply': supply, 'enemy_supply_memory': enemy, 'supply_used': obs['supply_used'],
        'fortified_statics': fortified, 'counter_until': state['counter_until'], 'latch': state['latch']['active']}
    if state['latch']['active']:
        return 'latch_counter' if latch_counter_due(obs, state, eligible) else None
    if state['counter_until'] is not None and now <= state['counter_until'] and supply >= 40:
        return 'counter'
    if obs['supply_used'] >= 180 and supply >= 20:
        return 'maxed'
    if supply >= max(50, 1.2 * enemy) and not state['home_recall'] and now >= 420 and fortified < 3:
        return 'assault'
    return None


def launch_army(obs, state, core, kind):
    """Commit every eligible healthy army unit; staging (K05) gathers stragglers before contact."""
    now = state['now']
    finish_engagement(obs, state, 'new_launch')
    suspend_detection_contact(state, 'new_launch')
    state['core'] = [u['tag'] for u in core]
    for unit in core:
        state['roles'][str(unit['tag'])] = 'main'
    if kind == 'latch_counter':
        state['latch']['counter_launched'] = True
        natural = enemy_natural_point(obs, state)
        state['objective'] = {'id': 'enemy_natural', 'point': position(natural), 'origin': 'public', 'selected_at': now}
    if kind == 'counter':
        state['counter_until'] = None
    state['launch_kind'] = kind
    state['offense']['launches'] += 1
    state['offense']['last_effect'] = now
    state['route_version'] += 1
    state.update(waypoint=None, core_samples=[], contact_rendezvous=None, bad_ratio_since=None, hold_since=None,
                 commit_bad_since=None, staging=None)
    start_march_progress(state, core)
    enter_mode(state, 'advance', 'launch_' + kind)
    state['offense_cycles'].append({'launch_at': now, 'launch_kind': kind, 'tags': list(state['core']),
        'objective': state['objective']['id'], 'epoch': state['route_version']})
    state['offense_cycles'] = state['offense_cycles'][-5:]
    milestone(state, 'launch_' + kind, {'supply': combat_supply(core), 'objective': state['objective']['id']})


def objective_fortification(state):
    """A10: remembered enemy Spine/Spore crawlers within 10 of the current objective."""
    if not state['objective']:
        return 0
    return sum(e['unit_type'] in [98, 99] and distance2(e, state['objective']['point']) <= 100
               for e in state['enemy_buildings'].values())


def upgrade_factor(state):
    """U06: 1 + 0.08 x (own missile+carapace levels - assumed enemy levels); enemy levels are a time assumption."""
    now = state['now']
    assumed = 0 if now < 525 else 1 if now < 710 else 2 if now < 890 else 3
    factor = 1 + 0.08 * (state.get('own_upgrade_levels', 0) - 2 * assumed)
    return max(0.6, min(1.5, factor))


def army_contact(obs, state, core):
    """K02: >= 25% of core supply has a visible enemy combat unit within 7, or recent core damage with enemies within 12."""
    enemies = [e for e in obs['enemy_units'] if weight(e) > 0]
    if not enemies or not core:
        return False
    touching = [u for u in core if any(distance2(u, e) <= 49 for e in enemies)]
    if combat_supply(touching) >= 0.25 * max(1, combat_supply(core)):
        return True
    if state['now'] - state['recent_core_damage_at'] <= 2:
        return any(distance2(u, e) <= 144 for u in core for e in enemies)
    return False


def record_core_damage(obs, state, core):
    """K02 helper: a core unit losing >= 15% HP within a 2 s mark window counts as contact evidence."""
    now = state['now']
    marks = state['contact_hp_marks']
    for unit in core:
        key = str(unit['tag'])
        mark = marks.get(key)
        if not mark or mark['type'] != unit['unit_type']:
            marks[key] = {'at': now, 'hp': unit['health'], 'type': unit['unit_type']}
            continue
        if mark['hp'] - unit['health'] >= 0.15 * max(1, unit['health_max']):
            state['recent_core_damage_at'] = now
            marks[key] = {'at': now, 'hp': unit['health'], 'type': unit['unit_type']}
        elif now - mark['at'] >= 2:
            marks[key] = {'at': now, 'hp': unit['health'], 'type': unit['unit_type']}
    tags = [str(u['tag']) for u in core]
    state['contact_hp_marks'] = {k: v for k, v in marks.items() if k in tags}


def commit_ratio(obs, state, core):
    """K03 local ratio: own weight x upgrade factor against visible plus remembered enemies near the army front."""
    ground = [u for u in core if not u['is_flying']] or core
    loc = occupied_anchor(ground, state['rally'])
    allies = [u for u in core if distance2(u, loc) <= 400]
    if any(distance2(loc, b) <= 400 for b in operational_townhalls(obs, state)):
        allies = allies + nearby(ready(obs, [126, 98, 99]), loc, 20)
    visible = [e for e in obs['enemy_units'] if distance2(e, loc) <= 400 or any(distance2(e, u) <= 144 for u in core)]
    tags = [e['tag'] for e in visible]
    now = state['now']
    probes = [{'is_flying': False}] if any(not a['is_flying'] for a in allies) else []
    if any(a['is_flying'] for a in allies):
        probes.append({'is_flying': True})
    enemy = 0
    for e in visible:
        if any(potential_harm(e, probe) for probe in probes):
            enemy += weight(e)
    for e in list(state['enemy_mobile'].values()) + list(state['enemy_buildings'].values()):
        if e['tag'] in tags or now - e['seen'] > 120 or distance2(e, loc) > 400:
            continue
        if any(potential_harm(e, probe) for probe in probes):
            enemy += weight(e) * (1 if now - e['seen'] <= 60 else 0.5)
    own = sum(weight(a) for a in allies) * upgrade_factor(state)
    return own / enemy if enemy > 0 else 999


def pre_contact_enemies(obs, state, core):
    """K03 pre-contact band: enemy combat units (visible or seen in the last 10 s) within 16 of the army."""
    rows = [e for e in obs['enemy_units'] if weight(e) > 0]
    tags = [e['tag'] for e in rows]
    rows.extend([e for e in state['enemy_mobile'].values() if e['tag'] not in tags and state['now'] - e['seen'] <= 10 and weight(e) > 0])
    return [e for e in rows if any(distance2(e, u) <= 256 for u in core)]


def brood_lord_block(obs, state, core):
    """A08: engage Brood Lords only with own anti-air weight >= their weight within 16; otherwise go elsewhere."""
    loc = occupied_anchor(core, state['rally'])
    lords = [e for e in obs['enemy_units'] if e['unit_type'] == 114 and distance2(e, loc) <= 256]
    if not lords:
        return None
    anti_air = sum(weight(u) for u in nearby(ready(obs, [107, 112, 126]), loc, 16))
    return center(lords, loc) if anti_air < sum(weight(e) for e in lords) else None


def staging_point(obs, state, loc, objective):
    """K05: last safe army point 18-22 short of the objective, else a straight-line point 20 short (G01 fallback)."""
    band = [p for p in state['safe_army_points'] if 324 <= distance2(p, objective) <= 484 and safe(state, p, 10)]
    if band:
        return position(nearest(band, loc))
    return toward(obs, objective, loc, 20, 0)


def staging_step(obs, state, core):
    """K05: stop 18-22 short, wait for 70% cohesion within 10 or 12 s, at most once per objective per 60 s."""
    now = state['now']
    objective = state['objective']
    ground = [u for u in core if not u['is_flying']] or core
    loc = occupied_anchor(ground, state['rally'])
    episode = state['staging']
    if episode and episode['objective_id'] != objective['id']:
        episode = None
        state['staging'] = None
    if episode is None:
        distance = square_root(distance2(loc, objective['point']))
        done = state['staging_done'].get(objective['id'], -999)
        if distance <= 22 or distance > 45 or now - done < 60:
            return False
        episode = {'objective_id': objective['id'], 'point': staging_point(obs, state, loc, objective['point']),
                   'at': now, 'reason': 'objective_staging'}
        state['staging'] = episode
    enemies = [e for e in obs['enemy_units'] if weight(e) > 0]
    fight = any(distance2(u, e) <= 100 for u in core for e in enemies)
    cohesion = combat_supply(nearby(core, episode['point'], 10)) / max(1, combat_supply(core))
    if fight or cohesion >= 0.7 or now - episode['at'] >= 12:
        state['staging_done'][objective['id']] = now
        state['staging'] = None
        return False
    enter_mode(state, 'stage', episode['reason'])
    return True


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
    finish_engagement(obs, state, reason)
    suspend_detection_contact(state, reason)
    if state['mode'] not in ['retreat', 'regroup']:
        state['failures'].append(state['now'])
        state['failures'] = [t for t in state['failures'] if state['now'] - t <= 180]
        if air:
            state['air_retreats'].append(state['now'])
        if len(state['failures']) >= 2:
            # A11: two failed engagements -> hold at home at most 60 s while remaxing, then relaunch by M03.
            state['rebuild_until'] = state['now'] + 60
            select_objective(obs, state, True)
    core = [u for u in ready(obs, MOBILE) if u['tag'] in state['core']]
    loc = center(core, state['rally'])
    points = [p for p in state['safe_army_points'] if distance2(p, loc) >= 64 and distance2(p, loc) <= 225 and safe(state, p, 14)]
    state['retreat_point'] = position(nearest(points, obs['map']['start'])) if points else safe_home_point(obs, state, loc)
    state['retreat_quiet_at'] = state['now']
    state['contact_rendezvous'] = None
    state['staging'] = None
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
    """Army phase machine (plan M01-M06, K02-K05, BO-D5/D6, A08)."""
    now = state['now']
    eligible = main_eligible(obs, state)
    core = [u for u in eligible if u['tag'] in state['core']]
    loc = occupied_anchor(core, state['rally'])
    active = state['mode'] in ['advance', 'stage', 'engage', 'contact_rendezvous', 'navigation_recovery']
    if state['latch']['active'] and not active and state['mode'] != 'retreat':
        kind = launch_kind_due(obs, state, eligible)
        if kind:
            launch_army(obs, state, eligible, kind)
            return
        finish_engagement(obs, state, 'latched_early_defense')
        enter_mode(state, 'defend', 'latched_early_defense')
        return
    if state['home_recall'] and state.get('full_home_recall', True):
        finish_engagement(obs, state, 'home_defense_reassignment')
        enter_mode(state, 'defend', 'home_relevant_defense_shortfall')
        return
    if state['mode'] == 'defend':
        # K12: the counter-attack rule (M03 L3) is evaluated before any regroup.
        kind = launch_kind_due(obs, state, eligible)
        if kind in ['counter', 'maxed'] and not state['home_recall']:
            launch_army(obs, state, eligible, kind)
            return
        if state['pressure']:
            return
        enter_mode(state, 'regroup', 'home_quiet_again')
    if state['mode'] in ['assemble', 'regroup']:
        suspend_detection_contact(state, 'stationary_' + state['mode'])
        if state['mode'] == 'regroup':
            gathered = combat_supply(nearby(eligible, state['rally'], 12)) >= 0.75 * max(1, combat_supply(eligible))
            if now - state['mode_at'] >= 20 or gathered:
                state['regroup_left_at'] = now
                enter_mode(state, 'assemble', 'regroup_bounded_20s_or_cohesive')
        kind = launch_kind_due(obs, state, eligible)
        if eligible and not operational_townhalls(obs, state) and not units(obs, 104) and not units(obs, 151):
            kind = 'last_force'
        if kind and (now >= state['rebuild_until'] or kind in ['counter', 'maxed', 'last_force']):
            launch_army(obs, state, eligible, kind)
        else:
            state['reason'] = 'waiting_for_launch_rule_M03'
        return
    if state['mode'] == 'retreat':
        suspend_detection_contact(state, 'retreat_continuation')
        destination = state.get('retreat_point', state['rally'])
        if not safe(state, destination, 14):
            state['retreat_quiet_at'] = now
        else:
            state.setdefault('retreat_quiet_at', now)
        arrived = combat_supply(nearby(core, destination, 12)) >= 0.75 * max(1, combat_supply(core))
        if not core or arrived and now - state['retreat_quiet_at'] >= 5:
            state['rally'] = destination
            state['rally_version'] += 1
            state['regroup_coherent_since'] = None
            if state['offense_cycles']:
                state['offense_cycles'][-1]['retreat_arrived_at'] = now
            enter_mode(state, 'regroup', 'observed_retreat_arrival_and_quiet')
        elif not safe(state, destination, 14):
            alternative = safe_home_point(obs, state, loc)
            if distance2(alternative, destination) >= 36:
                state['retreat_point'] = alternative
                state['reason'] = 'retreat_endpoint_under_observed_threat'
        return
    if not core:
        state['regroup_left_at'] = now
        enter_mode(state, 'regroup', 'core_unavailable_or_injured')
        return
    record_offensive_progress(obs, state, core)
    update_march_progress(state, core)
    record_core_damage(obs, state, core)
    assessment = encounter_geometry(obs, state, core)
    state['encounter'] = assessment
    observe_engagement(obs, state, core, assessment)
    ratio = commit_ratio(obs, state, core)
    contact = army_contact(obs, state, core)
    near_home = any(distance2(loc, b) <= 900 for b in operational_townhalls(obs, state))
    # K03 uses the HP of every live core unit; `core` itself only keeps units at >= 70% HP (main_eligible).
    tagged = [u for u in ready(obs, MOBILE) if u['tag'] in state['core']]
    mean_hp = sum(health(u) * SUPPLY.get(str(u['unit_type']), 0) for u in tagged) / max(1, combat_supply(tagged))
    state['commit'] = {'at': now, 'ratio': ratio, 'contact': contact, 'mean_hp': mean_hp, 'near_home': near_home}
    if contact:
        # K03 in contact: retreat only at ratio < 0.45 AND mean HP < 0.5 for 3 s, never within 30 of a townhall.
        if ratio < 0.45 and mean_hp < 0.5 and not near_home:
            if state['commit_bad_since'] is None:
                state['commit_bad_since'] = now
            if now - state['commit_bad_since'] >= 3:
                begin_retreat(obs, state, 'catastrophic_commit_failure', assessment['air'] > 0)
                return
        else:
            state['commit_bad_since'] = None
        state['staging'] = None
        begin_supported_engagement(obs, state, core, assessment)
        enter_mode(state, 'engage', 'committed_contact')
        if now - state['offense']['last_effect'] >= 20:
            select_objective(obs, state, True)
            state['reason'] = 'combat_no_effect_alternate_target'
        return
    state['commit_bad_since'] = None
    hostile = pre_contact_enemies(obs, state, core)
    if hostile:
        lords = brood_lord_block(obs, state, core)
        if lords and not near_home:
            choose_navigation_alternative(obs, state, core, 'brood_lords_without_anti_air', lords)
            return
        threshold = 0.8 if state['launch_kind'] == 'latch_counter' else 0.9
        maxed_bank = obs['supply_used'] >= 180 and obs['minerals'] >= 1500
        if ratio >= threshold or near_home or maxed_bank:
            state['staging'] = None
            begin_supported_engagement(obs, state, core, assessment)
            enter_mode(state, 'engage', 'pre_contact_favorable')
            return
        if state['launch_kind'] == 'latch_counter':
            begin_retreat(obs, state, 'counter_meets_superior_force', assessment['air'] > 0)
            return
        episode = state['staging']
        if not episode or episode['reason'] != 'pre_contact_back_off':
            state['staging'] = {'objective_id': state['objective']['id'], 'at': now, 'reason': 'pre_contact_back_off',
                                'point': toward(obs, center(hostile, loc), loc, 20, 0)}
        elif now - episode['at'] >= 15:
            state['staging'] = None
            choose_navigation_alternative(obs, state, core, 'pre_contact_unfavorable_timeout', center(hostile, loc))
            return
        enter_mode(state, 'stage', 'pre_contact_back_off')
        return
    if state['staging'] and state['staging']['reason'] == 'pre_contact_back_off':
        state['staging'] = None
    if detection_rendezvous(obs, state, core, assessment):
        return
    if state.get('contact_rendezvous') and state['contact_rendezvous']['reason'] == 'protected_detection_inspection':
        state['contact_rendezvous'] = None
    if staging_step(obs, state, core):
        return
    state['contact_rendezvous'] = None
    transit_member_recovery(obs, state, core)
    enter_mode(state, 'advance', 'clear_common_ground_transit')
    if now - state['offense']['last_effect'] >= 30 and distance2(loc, state['objective']['point']) <= 400:
        select_objective(obs, state, True)
        state['reason'] = 'rotate_after_no_effect'


def waypoint_arrival_fraction(state, core, waypoint):
    return combat_supply(nearby(core,waypoint,4))/max(1,combat_supply(core))


def movement_destination(obs, state, core):
    if state['mode']=='retreat':
        return state.get('retreat_point',state['rally'])
    if state['mode']=='defend':
        return latch_hold_point(obs,state) if state['latch']['active'] and not state['home_enemies'] else state['home_point']
    if state['mode'] in ['assemble','regroup']:
        return state['rally']
    if state['mode']=='stage' and state.get('staging'):
        return state['staging']['point']
    if state.get('contact_rendezvous'):
        return state['contact_rendezvous']['point']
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
    if state['mode'] in ['advance', 'navigation_recovery', 'contact_rendezvous', 'retreat']:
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
        spacing = 2.4 if any(e['unit_type'] in SPLASH for e in list(obs['enemy_units']) + list(state['enemy_mobile'].values())) else 1.8
        rows = int((size + columns - 1) // columns)
        geometry = {'columns': columns, 'rows': rows, 'spacing': spacing,
                    'direction': position(state['objective']['point'] if state['objective'] else obs['map']['center'])}
        state['formation_geometry'][goal] = geometry
    # K07: roaches/ravagers/lings fill rows from the front, hydras and corruptors from the rear.
    rank = 'front' if unit['unit_type'] in [110, 688, 105] else 'rear'
    occupied = [v['index'] for k, v in state['slots'].items() if k != key and v['goal'] == goal and v.get('rank', 'front') == rank]
    index = 0
    for candidate in range(len(occupied) + 1):
        if candidate not in occupied:
            index = candidate
            break
    columns = geometry['columns']
    lateral = (index % columns - (columns - 1) / 2) * geometry['spacing']
    row = index // columns
    forward = (geometry['rows'] / 2 - row) * geometry['spacing'] if rank == 'front' else (-1 - row) * geometry['spacing']
    if unit['unit_type'] == 129:
        forward = -4
    slot = toward(obs, destination, geometry['direction'], forward, lateral)
    state['slots'][key] = {'goal': goal, 'point': slot, 'index': index, 'rank': rank}
    return slot


def ravager_bile(obs, state, out, unit, enemies):
    candidates = []
    for e in nearby(enemies, unit, 9):
        memory = state['enemy_previous'].get(str(e['tag']), {})
        stationary = e['is_structure'] or state['now'] - memory.get('stationary_since', state['now']) >= 1
        cluster = nearby(enemies, e, 2)
        if stationary and (e['unit_type'] in [503, 98, 99, 126, 494, 114, 109] or e['is_structure'] or len(cluster) >= 3):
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
    candidates.sort(key=lambda e: (e['unit_type'] != 503, e['unit_type'] != 98, e['unit_type'] not in [99, 114, 494], not e['is_structure'], e['tag']))
    if candidates:
        return cast_ability(obs, state, out, unit, 2338, position(candidates[0]), 0, 7, 'bile')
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
    candidates.sort(key=lambda e: (target_rank(unit, e), e['health'] + e.get('shield', 0), distance2(unit, e), e['tag']))
    for enemy in candidates:
        key = str(enemy['tag'])
        budget = 1.25 * (enemy['health'] + enemy.get('shield', 0))
        if packets.get(key, 0) >= budget:
            continue
        packets[key] = packets.get(key, 0) + {105: 5, 110: 16, 107: 12, 688: 16, 126: 8, 112: 14}.get(unit['unit_type'], 8)
        return enemy
    return None


def target_rank(unit, enemy):
    """K06: Baneling > Infestor > Lurker > Viper > Ravager > Hydra > Queen > Roach > (Brood Lord for anti-air)
    > other combat > Spine within 7 > workers > townhalls > other structures."""
    typ = enemy['unit_type']
    if typ in TARGET_PRIORITY:
        return TARGET_PRIORITY.index(typ)
    if typ == 114 and unit['unit_type'] in [107, 112, 126]:
        return 9
    if typ == 98 and distance2(unit, enemy) <= 49:
        return 10.5
    if weight(enemy) > 0:
        return 10
    if typ in WORKERS:
        return 11
    if typ in TOWNS:
        return 12
    if enemy['is_structure']:
        return 13
    return 14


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
            elif goal and not fire_under_contact(obs, state, out, unit, {}):
                command(obs, state, out, unit, 'move', goal, False)
    state['reinforcement'] = [tag for wave in state['waves'].values() for tag in wave['tags']]


def reinforcement_actions(obs, state, out, core, destination):
    core_center = occupied_anchor([u for u in core if not u['is_flying']], state['rally'])
    snapshot = toward(obs, core_center, state['objective']['point'], -4, 0)
    if state['mode'] == 'retreat':
        snapshot = state.get('retreat_point', state['rally'])
    elif state['mode'] == 'stage' and state.get('staging'):
        snapshot = state['staging']['point']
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
                if member['status'] == 'recover':
                    # K04: a recovering member under fire shoots back instead of moving away.
                    if not fire_under_contact(obs, state, out, unit, {}):
                        command(obs, state, out, unit, 'move', goal, False)
                else:
                    command(obs, state, out, unit, 'attack', goal, False)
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


def fire_under_contact(obs, state, out, unit, packets):
    """K04: a unit with a visible enemy combat unit within 7 that it can hit attacks instead of moving."""
    threats = [e for e in nearby(obs['enemy_units'], unit, 7) if weight(e) > 0 and can_hit(unit, e)]
    if not threats:
        return False
    victim = choose_weapon_target(obs, state, unit, nearby(obs['enemy_units'], unit, 10), packets)
    command(obs, state, out, unit, 'attack', target(victim) if victim else position(nearest(threats, unit)), False)
    return True


def retreat_unit_control(obs, state, out, unit, destination):
    """K04 exception for an approved K03 retreat: units within 5 of an enemy attack-move toward the retreat point."""
    threats = [e for e in nearby(obs['enemy_units'], unit, 5) if weight(e) > 0 and can_hit(unit, e)]
    if threats:
        command(obs, state, out, unit, 'attack', position(destination), True)
    else:
        command(obs, state, out, unit, 'move', formation_slot(obs, state, unit, destination), True)


def latch_defense_zone(obs, state, hold):
    """BO-D5 engagement zone: enemy combat units within 15 of the hold point or within 8 of our structures/drones."""
    structures = [u for u in obs['own_units'] if u['is_structure'] and u['build_progress'] > 0 or u['unit_type'] == 104]
    return [e for e in obs['enemy_units'] if weight(e) > 0
            and (distance2(e, hold) <= 225 or any(distance2(e, s) <= 64 for s in structures))]


def latched_defense_unit_control(obs, state, out, unit, packets, hold, threats):
    """BO-D5: defend between the natural spines and hatchery; engage threats near our structures, no chase beyond 15."""
    zone = [e for e in threats if can_hit(unit, e)]
    if zone and distance2(unit, hold) <= 400 or zone and any(distance2(e, unit) <= 49 for e in zone):
        victim = choose_weapon_target(obs, state, unit, zone, packets) or nearest(zone, unit)
        command(obs, state, out, unit, 'attack', target(victim), False)
        return
    if zone:
        command(obs, state, out, unit, 'attack', position(nearest(zone, unit)), False)
        return
    if fire_under_contact(obs, state, out, unit, packets):
        return
    command(obs, state, out, unit, 'attack', formation_slot(obs, state, unit, hold), False)


def combat_actions(obs, state):
    out = []
    core = [u for u in ready(obs, MOBILE) if u['tag'] in state['core'] and not is_morphing(u, state)]
    core_center = occupied_anchor([u for u in core if not u['is_flying']], state['rally'])
    # Establish withdrawal ownership (K08, individuals only) before reinforcement movement can claim it.
    withdrawing = []
    for unit in ready(obs, MOBILE):
        role = state['roles'].get(str(unit['tag']))
        if role in ['scout', 'denial', 'escort'] or not available_actor(state, unit) or is_morphing(unit, state):
            continue
        if damaged_unit_control(obs, state, out, unit, core_center):
            withdrawing.append(unit['tag'])
    destination = movement_destination(obs, state, core)
    denial_actions(obs, state, out)
    marching = ['advance', 'stage', 'engage', 'retreat', 'contact_rendezvous', 'navigation_recovery']
    if state['mode'] in marching:
        reinforcement_actions(obs, state, out, core, destination)
    else:
        recovering_reinforcement_actions(obs, state, out)
    recovering = recovering_wave_tags(state)
    packets = {}
    latched = state['latch']['active'] and state['mode'] == 'defend'
    hold = latch_hold_point(obs, state) if latched else None
    latch_threats = latch_defense_zone(obs, state, hold) if latched else []
    for unit in sorted(ready(obs, list(MOBILE) + [129]), key=lambda u: (u['unit_type'] not in [110, 105], u['unit_type'] == 129, u['tag'])):
        role = state['roles'].get(str(unit['tag']))
        if role in ['scout', 'denial', 'escort'] or not available_actor(state, unit) or is_morphing(unit, state):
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
            home_enemies = [e for e in obs['enemy_units'] if e['tag'] in state['home_enemies'] and can_hit(unit, e)]
            if ling_surround(obs, state, out, unit, home_enemies, core_center):
                continue
            victim = choose_weapon_target(obs, state, unit, home_enemies, packets)
            goal = target(victim) if victim else state['home_point'] if state['pressure'] else toward(obs, safe_home_point(obs, state, unit), obs['map']['center'], 6, 0)
            command(obs, state, out, unit, 'attack', goal, False)
            continue
        if latched and role in ['main', 'reinforcement']:
            latched_defense_unit_control(obs, state, out, unit, packets, hold, latch_threats)
            continue
        if role == 'reinforcement' and state['mode'] in marching:
            continue
        enemies = nearby(obs['enemy_units'], unit, 10)
        if unit['unit_type'] == 688 and ravager_bile(obs, state, out, unit, enemies):
            continue
        if unit['unit_type'] == 105 and any(e['unit_type'] == 9 for e in nearby(enemies, unit, 8)):
            command(obs, state, out, unit, 'move', safe_home_point(obs, state, unit), True)
            continue
        if state['mode'] == 'retreat':
            retreat_unit_control(obs, state, out, unit, destination)
            continue
        if state['mode'] in ['regroup', 'assemble', 'stage', 'contact_rendezvous', 'navigation_recovery'] and fire_under_contact(obs, state, out, unit, packets):
            continue
        if state['mode'] in ['regroup', 'assemble']:
            command(obs, state, out, unit, 'move', formation_slot(obs, state, unit, destination), False)
            continue
        if state['mode'] in ['stage', 'contact_rendezvous']:
            command(obs, state, out, unit, 'attack', formation_slot(obs, state, unit, destination), False)
            continue
        if ranged_spacing_control(obs, state, out, unit, enemies, core):
            continue
        victim = choose_weapon_target(obs, state, unit, enemies, packets)
        if victim and (state['mode'] in ['engage', 'defend'] or weight(victim) == 0):
            if command(obs, state, out, unit, 'attack', target(victim), False) and victim['is_structure']:
                state['offense']['building_target_at'] = state['now']
                milestone(state, 'enemy_building_target_proposed', {'tag': victim['tag'], 'hp': victim['health']})
            continue
        goal = formation_slot(obs, state, unit, destination)
        command(obs, state, out, unit, 'attack', goal, False)
    state['tick_index'] = None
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
    """E06/BO10/BO18/E11: third base by the opening read, fourth at 54 (48 economic), fifth by 12:00 or depletion,
    then keep four mining bases; the maxed bank adds bases up to five."""
    if state['home_recall'] or latch_active(state):
        return False
    towns = resource_townhall_count(obs, state)
    workers = effective_workers(obs, state, True)
    read = state['opening_read']['value']
    now = state['now']
    if towns < 2:
        return False
    if towns < 3:
        released = state['latch']['released_at'] is not None
        due_at = 255 if read == 'unknown' else 225
        return (read in ['standard', 'economic', 'unknown'] or released) and now >= due_at
    if towns < 4:
        return workers >= (48 if read == 'economic' else 54)
    depleting = any(b['minerals'] < 0.35 * state['base_initial_minerals'].get(str(b['tag']), b['minerals'] + 1) for b in state['bases'] if b['resource_capable'])
    if towns < 5:
        return now >= 720 or depleting
    healthy = [b for b in state['bases'] if b['resource_capable'] and b['safe'] and b['minerals'] >= 0.3 * state['base_initial_minerals'].get(str(b['tag']), 0)]
    if len(healthy) < 4:
        return True
    return obs['supply_used'] >= 186 and obs['minerals'] >= 1500 and len(healthy) < 5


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
    if role in ['home','scout','escort','injured','denial'] or is_morphing(unit,state) or health(unit)<0.8 or not safe(state,unit,15):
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
    factor = upgrade_factor(state)
    base = force_assessment(allies, enemies, factor)
    relevant = [e for e in enemies if e['tag'] in base['relevant_enemy_tags']]
    composition = observed_composition(relevant)
    caution = state.get('combat_caution', {}).get(composition)
    if caution and caution['active']:
        base = score_force(allies, relevant, max(1.5, base['margin']), factor)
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
    actual_retreat = reason in ['catastrophic_commit_failure', 'counter_meets_superior_force']
    loss_fraction = episode['stable_observed_hp_loss'] / max(1, episode['baseline_hp'])
    qualifies = actual_retreat and episode['entry_favorable'] and episode['supported'] and loss_fraction >= 0.2 and state['now'] - episode['last_contact'] <= 10
    episode.update(ended_at=state['now'], end_reason=reason, observed_loss_fraction=loss_fraction, qualifying_loss=qualifies)
    # The only reader (the A05 caution count below) needs these fields; per-unit samples stay out of history.
    state['engagement_history'].append({'id': episode['id'], 'composition': episode['composition'], 'ended_at': state['now'],
                                        'end_reason': reason, 'qualifying_loss': qualifies, 'observed_loss_fraction': loss_fraction})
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
# Map geometry shared by expansion, scouting and defense (plan E05, S01-S03, G01).
# ---------------------------------------------------------------------------

def expansion_rank(obs, state):
    """map.expansions ordered for our side and the enemy side, cached once (static public map data).

    G01: no pathing query exists. Distance from the start plus distance to the map centre stands in for
    ground distance; on Acropolis it reproduces the natural that the parent and the built-in AI actually took."""
    if state['expansion_rank'] is None:
        middle = obs['map']['center']
        enemy = obs['map']['enemy_starts'][0] if obs['map']['enemy_starts'] else middle
        ranks = {}
        for side, origin in [['own', obs['map']['start']], ['enemy', enemy]]:
            rows = []
            for index, p in enumerate(obs['map']['expansions']):
                if distance2(p, origin) <= 16:
                    continue
                score = square_root(distance2(p, origin)) + square_root(distance2(p, middle))
                rows.append({'index': index, 'x': p['x'], 'y': p['y'], 'score': score})
            rows.sort(key=lambda r: (r['score'], r['index']))
            ranks[side] = rows
        state['expansion_rank'] = ranks
    return state['expansion_rank']


def natural_point(obs, state):
    rows = expansion_rank(obs, state)['own']
    return position(rows[0]) if rows else position(obs['map']['start'])


def enemy_natural_point(obs, state):
    rows = expansion_rank(obs, state)['enemy']
    return position(rows[0]) if rows else position(obs['map']['center'])


def enemy_start_point(obs):
    return position(obs['map']['enemy_starts'][0]) if obs['map']['enemy_starts'] else position(obs['map']['center'])


def resource_townhall_count(obs, state):
    """Own townhalls (any build progress) standing on a public expansion point; a macro hatch is not a base (E07)."""
    points = obs['map']['expansions']
    return sum(1 for u in obs['own_units'] if u['unit_type'] in TOWNS and u['build_progress'] > 0
               and any(distance2(u, p) <= 16 for p in points))


def own_natural_town(obs, state):
    nat = natural_point(obs, state)
    towns = [u for u in obs['own_units'] if u['unit_type'] in TOWNS and u['build_progress'] >= 1 and distance2(u, nat) <= 36]
    return towns[0] if towns else None


def main_town(obs, state):
    towns = [u for u in obs['own_units'] if u['unit_type'] in TOWNS and u['build_progress'] >= 1]
    return nearest(towns, obs['map']['start'])


def threat_approach_point(obs, state):
    """B03: observed attacker centroid near our bases, else the public enemy start."""
    now = state['now']
    bases = operational_townhalls(obs, state)
    attackers = [e for e in state['enemy_mobile'].values() if now - e['seen'] <= 30 and weight(e) > 0
                 and any(distance2(e, b) <= 1600 for b in bases)]
    return center(attackers, enemy_start_point(obs)) if attackers else enemy_start_point(obs)


def site_quiet(state, loc, radius, seconds):
    """E05 site safety: no enemy combat unit seen within radius during the last seconds."""
    now = state['now']
    return not any(now - e['seen'] <= seconds and weight(e) > 0 and distance2(e, loc) <= radius * radius
                   for e in state['enemy_mobile'].values())


def select_expansion_site(obs, state):
    """E05: next public expansion by the G01 ranking; skip occupied, enemy-held, unsafe, backed-off or mined-out
    sites and, until the fifth base, sites nearer the enemy start than ours."""
    now = state['now']
    start = obs['map']['start']
    enemy = obs['map']['enemy_starts'][0] if obs['map']['enemy_starts'] else None
    towns = [u for u in obs['own_units'] if u['unit_type'] in TOWNS]
    enemy_towns = [e for e in state['enemy_buildings'].values() if e['unit_type'] in TOWNS]
    owned = resource_townhall_count(obs, state)
    for row in expansion_rank(obs, state)['own']:
        site_id = 'expansion_' + str(row['index'])
        if any(distance2(t, row) <= 64 for t in towns) or any(distance2(e, row) <= 100 for e in enemy_towns):
            continue
        if enemy and distance2(row, enemy) <= 100:
            continue
        if owned < 4 and enemy and distance2(row, enemy) < distance2(row, start):
            continue
        if now < state['construction_backoff'].get(site_id, {}).get('until', 0) or now < state['site_failures'].get(site_id, {}).get('until', 0):
            continue
        if not site_quiet(state, row, 15, 20):
            continue
        known = [r for r in state['resources'].values() if distance2(r, row) <= 144 and r['gas'] <= 0]
        patches = [r for r in known if r['minerals'] > 0]
        if len(known) >= 4 and sum(r['minerals'] for r in patches) < 1000:
            continue
        candidates = [point(obs, row['x'] + d[0], row['y'] + d[1]) for d in [[0, 0], [1, 0], [-1, 0], [0, 1], [0, -1]]]
        return {'id': site_id, 'x': row['x'], 'y': row['y'], 'patches': patches, 'public_site': True,
                'visited': state['expansion_seen'].get(str(row['index']), -999), 'candidates': candidates}
    return None


def record_expansion_visits(obs, state):
    """S04/S05: last time any own unit stood within 9 of each public expansion (bounded by the map's site count)."""
    now = state['now']
    if now - state['visits_at'] < 1:
        return
    state['visits_at'] = now
    viewers = [u for u in obs['own_units'] if not u['is_structure'] and u['unit_type'] not in [151, 103] or u['unit_type'] in TOWNS]
    for index, p in enumerate(obs['map']['expansions']):
        if any(distance2(u, p) <= 81 for u in viewers):
            state['expansion_seen'][str(index)] = now


# ---------------------------------------------------------------------------
# Plan C02/C09: opening read and the latched early-threat branch.
# ---------------------------------------------------------------------------

def latch_active(state):
    return bool(state['latch']['active'])


def update_opening_read(obs, state):
    """BO09/A02-A04: inferred opening read from remembered enemy townhalls; facts stay in enemy_buildings."""
    read = state['opening_read']
    now = state['now']
    nat = enemy_natural_point(obs, state)
    start = enemy_start_point(obs)
    towns = [e for e in state['enemy_buildings'].values() if e['unit_type'] in TOWNS]
    at_natural = any(distance2(e, nat) <= 64 for e in towns)
    extra = [e for e in towns if distance2(e, nat) > 64 and distance2(e, start) > 64]
    value = read['value']
    if latch_active(state):
        if value != 'threat':
            read.update(value='threat', at=now, evidence_tags=['latch_' + str(state['latch']['reason'])])
        return
    if value in [None, 'unknown', 'standard'] and now < 270 and extra:
        read.update(value='economic', at=now, evidence_tags=['enemy_third_townhall_' + str(extra[0]['tag'])])
    elif value in [None, 'unknown'] and at_natural:
        read.update(value='standard', at=now, evidence_tags=['enemy_natural_townhall'])
    elif value is None and now >= 195:
        read.update(value='unknown', at=now, evidence_tags=['no_enemy_natural_observation_by_3_15'])


def update_early_threat_latch(obs, state):
    """A01 set/release rules. Evidence timestamps are kept per trigger; visibility alone never clears the latch."""
    now = state['now']
    latch = state['latch']
    evidence = state['threat_evidence']
    mobile = list(state['enemy_mobile'].values())
    buildings = list(state['enemy_buildings'].values())
    if now < 270:
        if any(e['unit_type'] == 97 for e in buildings) or any(e['unit_type'] == 110 for e in mobile):
            evidence.setdefault('roach', now)
        if now < 240 and any(e['unit_type'] == 96 for e in buildings):
            evidence.setdefault('baneling_nest', now)
        if now < 210 and sum(e['unit_type'] == 105 for e in mobile) >= 8:
            evidence.setdefault('lings', now)
    nat = enemy_natural_point(obs, state)
    viewing = any(not u['is_structure'] and distance2(u, nat) <= 64 for u in obs['own_units'])
    if 160 <= now <= 200 and viewing and not any(e['unit_type'] in TOWNS and distance2(e, nat) <= 64 for e in buildings):
        gas = any(e['unit_type'] == 88 for e in buildings)
        if gas or sum(e['unit_type'] == 105 for e in mobile) >= 6:
            evidence.setdefault('one_base', now)
    own_nat = natural_point(obs, state)
    near = [e for e in obs['enemy_units'] if weight(e) > 0 and not e['is_structure'] and distance2(e, own_nat) <= 1600]
    if now < 390 and len(near) >= 4:
        evidence['proximity'] = now
    towns = operational_townhalls(obs, state)
    if any(weight(e) > 0 and not e['is_structure'] and any(distance2(e, b) <= 2500 for b in towns) for e in obs['enemy_units']):
        state['last_threat_near_bases'] = now
    if not latch['active']:
        trigger = None
        if latch['released_at'] is None:
            for key, kind in [['roach', 'roach'], ['baneling_nest', 'lingbane'], ['lings', 'lingbane'], ['one_base', 'onebase']]:
                if key in evidence:
                    trigger = [key, kind]
                    break
            if trigger is None and evidence.get('proximity', -999) >= now - 1 and now < 360:
                trigger = ['proximity', 'proximity']
        elif now < 390 and evidence.get('proximity', -999) > latch['released_at']:
            trigger = ['proximity', 'proximity']
        if trigger:
            latch.update(active=True, set_at=now, reason=trigger[0], kind=trigger[1], repelled_at=None,
                         enemy_attack_value_peak=0, enemy_lost=0, attack_seen_at=None, repel_since=None,
                         counter_launched=False, sets=latch['sets'] + 1)
            milestone(state, 'latch_set_' + str(latch['sets']), {'reason': trigger[0], 'kind': trigger[1]})
        return
    hold = latch_hold_point(obs, state)
    main = obs['map']['start']
    local = [e for e in obs['enemy_units'] if weight(e) > 0 and not e['is_structure']
             and (distance2(e, own_nat) <= 900 or distance2(e, main) <= 900)]
    value = sum(VALUE.get(str(e['unit_type']), 100) for e in local)
    if value > 0:
        latch['attack_seen_at'] = now
        latch['enemy_attack_value_peak'] = max(latch['enemy_attack_value_peak'], value)
    own = sum(DEFENSE_WEIGHTS.get(str(u['unit_type']), 0) for u in obs['own_units']
              if u['build_progress'] >= 1 and distance2(u, hold) <= 900)
    if latch['attack_seen_at'] is not None and latch['repelled_at'] is None:
        if sum(weight(e) for e in local) < 0.2 * own:
            if latch['repel_since'] is None:
                latch['repel_since'] = now
            if now - latch['repel_since'] >= 10:
                latch['repelled_at'] = now
                milestone(state, 'latch_repelled_' + str(latch['sets']), {'enemy_lost': latch['enemy_lost'], 'peak': latch['enemy_attack_value_peak']})
        else:
            latch['repel_since'] = None
    timing = now >= (330 if latch['kind'] == 'lingbane' else 360)
    quiet = now - state['last_threat_near_bases'] >= 45
    roaches = len(ready(obs, [110])) >= 8
    weaker = remembered_enemy_ground_strength(state) <= 0.7 * own_defense_strength(obs, state)
    if timing and quiet and roaches and (latch['repelled_at'] is not None or weaker):
        latch.update(active=False, released_at=now)
        milestone(state, 'latch_release_' + str(latch['sets']), {'repelled': latch['repelled_at'] is not None, 'weaker': weaker})


def own_defense_strength(obs, state):
    """BO-D4 weights (roach 2, ling 0.5, queen 2, spine 4; upgrades ignored), counting paid eggs."""
    return (2 * count(obs, state, 110) + 0.5 * count(obs, state, 105) + 2 * len(ready(obs, [126]))
            + 4 * len(units(obs, 98)) + 3 * count(obs, state, 688))


def remembered_enemy_ground_strength(state):
    """BO-D4: distinct enemy ground combat units seen in the last 120 s (full weights)."""
    now = state['now']
    return sum(WEIGHTS.get(str(e['unit_type']), 2) for e in state['enemy_mobile'].values()
               if now - e['seen'] <= 120 and not e['is_flying'] and weight(e) > 0)


def latch_hold_point(obs, state):
    """BO-D5: between the natural spines and hatchery (main hatchery toward the threat if the natural is absent)."""
    base = own_natural_town(obs, state) or main_town(obs, state) or obs['map']['start']
    return toward(obs, base, threat_approach_point(obs, state), 4, 0)


def latch_counter_due(obs, state, eligible):
    """BO-D6: repelled, enemy lost >= 70% of the attack value (or >= 1000) and >= 10 roaches available."""
    latch = state['latch']
    if latch['counter_launched'] or latch['repelled_at'] is None or state['now'] - latch['repelled_at'] > 60:
        return False
    lost = latch['enemy_lost']
    heavy = lost >= 1000 or latch['enemy_attack_value_peak'] > 0 and lost >= 0.7 * latch['enemy_attack_value_peak']
    return heavy and sum(u['unit_type'] == 110 for u in eligible) >= 10


def latch_spines(obs, state, out, wanted):
    """BO-D2: Spine Crawlers 5-6 from the natural (main if the natural is not complete) toward the approach."""
    base = own_natural_town(obs, state) or main_town(obs, state)
    if not base or not tech(obs, 89):
        return
    approach = threat_approach_point(obs, state)
    existing = len(nearby(units(obs, 98), base, 12))
    inflight = sum(r['type'] == 98 and r['status'] in ['submitted', 'ordered', 'placeholder_or_pending'] and distance2(r['point'], base) <= 196
                   for r in state['builds'].values())
    for index in range(wanted):
        if existing + inflight >= wanted:
            return
        key = 'latch_spine_' + str(index)
        old = state['builds'].get(key)
        if old and (old['status'] in ['submitted', 'ordered', 'placeholder_or_pending'] or own_unit(obs, old.get('tag'))):
            continue
        loc = toward(obs, base, approach, 5.5, 2.5 if index % 2 == 0 else -2.5)
        protected = state['ledger']['reservation'] not in ['supply']
        outcome = build_structure(obs, state, out, 98, loc, key, 'near', None, protected)
        state['task_outcomes'][key] = outcome
        if outcome == 'submitted':
            inflight += 1
        elif outcome == 'waiting_resources' and construction_workers(obs, state):
            reserve_item(state, 'latch_spine', 100, 0)
            return


def latch_defense_production(obs, state, out):
    """BO-D2..D4: spines (funded before the 5th roach) and continuous roaches until 1.3x remembered strength."""
    if not latch_active(state):
        return
    wanted_spines = 1 if state['latch']['kind'] == 'lingbane' else 2
    minimum = 6 if state['latch']['kind'] == 'lingbane' else 8
    if count(obs, state, 110) >= 4:
        latch_spines(obs, state, out, wanted_spines)
    if tech(obs, 97):
        for larva in units(obs, 151):
            enough = own_defense_strength(obs, state) >= 1.3 * remembered_enemy_ground_strength(state) and count(obs, state, 110) >= minimum
            if enough or not fund_production(obs, state, out, 110, 'latch_roaches'):
                break
    if count(obs, state, 110) < 4:
        latch_spines(obs, state, out, wanted_spines)


def cancel_exposed_third_on_latch(obs, state, out):
    """B06: cancel a third Hatchery under 40% while latched with enemy ground units within 20."""
    if not latch_active(state):
        return
    nat = natural_point(obs, state)
    for unit in units(obs, 86):
        if unit['build_progress'] >= 0.4 or distance2(unit, nat) <= 36 or distance2(unit, obs['map']['start']) <= 36:
            continue
        if any(not e['is_flying'] and weight(e) > 0 for e in nearby(obs['enemy_units'], unit, 20)):
            cast_ability(obs, state, out, unit, 314, None, 0, 3, 'cancel_latched_third_' + str(unit['tag']))


def army_floor_production(obs, state, out):
    """U02: army supply floor before drones beyond 44 (or after 6:30)."""
    if latch_active(state) or not tech(obs, 97):
        return
    if army_floor_deficit(obs, state) <= 0:
        return
    if effective_workers(obs, state, True) < 44 and state['now'] < 390:
        return
    for larva in units(obs, 151):
        if army_floor_deficit(obs, state) <= 0:
            break
        typ = next_army_type(obs, state)
        if typ is None or not produce(obs, state, out, typ, False):
            break


def bank_static_defense(obs, state, out):
    """E11/C08: maxed with 1500+ minerals -> up to 2 Spines + 1 Spore at exposed mining bases."""
    if obs['supply_used'] < 186 or obs['minerals'] < 1500 or not tech(obs, 89):
        return
    bases = [b for b in state['bases'] if b['resource_capable']]
    if not bases:
        return
    enemy = enemy_start_point(obs)
    exposed = [nearest(bases, enemy)]
    exposed.extend([b for b in bases if state['now'] - state['base_attacked_at'].get(str(b['tag']), -999) <= 120 and b not in exposed])
    for base in exposed:
        for typ, wanted in [[98, 2], [99, 1]]:
            existing = len(nearby(units(obs, typ), base, 12))
            requests = sum(r['type'] == typ and distance2(r['point'], base) <= 144 and r['status'] in ['submitted', 'ordered', 'placeholder_or_pending']
                           for r in state['builds'].values())
            if existing + requests >= wanted:
                continue
            patches = [p for p in state['resources'].values() if p['tag'] in base['patches']]
            goal = threat_approach_point(obs, state) if typ == 98 else center(patches, base)
            loc = toward(obs, base, goal, 5.5 if typ == 98 else 3, 2.5 if existing % 2 == 0 else -2.5)
            key = 'bank_' + str(base['tag']) + '_' + str(typ) + '_' + str(existing)
            state['task_outcomes'][key] = build_structure(obs, state, out, typ, loc, key, 'near', None, False)


# ---------------------------------------------------------------------------
# Plan C06/E02: casualty ledger, home-defense episodes and the remax rule.
# ---------------------------------------------------------------------------

def record_casualties(obs, state):
    """Probable kills: an enemy unit seen last tick within 8 of our units that is not visible now (G06 inference),
    and own army/queens whose tags disappeared. Window 60 s; aggregates feed L3, BO-D6 and end_game."""
    now = state['now']
    last = state['previous_tick']
    visible = [e['tag'] for e in obs['enemy_units']]
    alive = [str(u['tag']) for u in obs['own_units']]
    towns = operational_townhalls(obs, state)
    fighters = [u for u in obs['own_units'] if u['unit_type'] in MOBILE or u['unit_type'] in [126, 98, 99]]
    events = []
    for e in state['enemy_previous'].values():
        if e['seen'] != last or e['tag'] in visible or e['is_structure'] or now == last:
            continue
        if weight(e) <= 0 and e['unit_type'] not in WORKERS:
            continue
        if any(distance2(e, u) <= 64 for u in fighters):
            events.append({'at': now, 'side': 'enemy', 'value': VALUE.get(str(e['unit_type']), 100),
                           'home': any(distance2(e, b) <= 900 for b in towns)})
    for key, snap in state['own_previous'].items():
        if key in alive or snap.get('unit_type') not in list(MOBILE) + [126]:
            continue
        events.append({'at': now, 'side': 'own', 'value': VALUE.get(str(snap['unit_type']), 100),
                       'home': any(distance2(snap, b) <= 900 for b in towns)})
    episode = state['defense']
    for event in events:
        if episode and event['home']:
            episode['enemy_lost' if event['side'] == 'enemy' else 'own_lost'] += event['value']
        if state['latch']['active'] and event['home'] and event['side'] == 'enemy':
            state['latch']['enemy_lost'] += event['value']
    state['casualties'] = [c for c in state['casualties'] if now - c['at'] <= 60] + events
    enemy_lost = sum(c['value'] for c in state['casualties'] if c['side'] == 'enemy')
    own_lost = sum(c['value'] for c in state['casualties'] if c['side'] == 'own')
    if enemy_lost > 0 and enemy_lost >= own_lost:
        state['favorable_trade_at'] = now


def update_defense_episode(obs, state):
    """M03 L3: a home defense that ends with enemy losses >= 1.5x ours opens a 30 s counter-attack window."""
    now = state['now']
    home = [e for e in obs['enemy_units'] if e['tag'] in state['home_enemies'] and weight(e) > 0]
    episode = state['defense']
    if home:
        if episode is None:
            episode = {'started_at': now, 'enemy_lost': 0, 'own_lost': 0, 'last_threat': now}
            state['defense'] = episode
        episode['last_threat'] = now
    elif episode and now - episode['last_threat'] >= 5:
        if episode['enemy_lost'] >= 1.5 * episode['own_lost'] and episode['enemy_lost'] >= 300:
            state['counter_until'] = now + 30
            state['last_defense_won'] = {'at': now, 'enemy_lost': episode['enemy_lost'], 'own_lost': episode['own_lost']}
        state['defense'] = None
    if state['counter_until'] is not None and now > state['counter_until']:
        state['counter_until'] = None


def record_army_supply(obs, state):
    """E02 remax: army supply dropping >= 30 within 20 s -> army first until 80% of the pre-trade supply."""
    now = state['now']
    supply = combat_supply(ready(obs, MOBILE))
    history = [h for h in state['army_supply_history'] if now - h['at'] <= 20]
    history.append({'at': now, 'supply': supply})
    state['army_supply_history'] = history
    peak = max(h['supply'] for h in history)
    if peak - supply >= 30 and state['remax'] is None:
        state['remax'] = {'at': now, 'target': 0.8 * peak, 'peak': peak}
    remax = state['remax']
    if remax and (supply >= remax['target'] or now - remax['at'] >= 120):
        state['remax'] = None


# ---------------------------------------------------------------------------
# Plan C07/K10: speedling base-denial squad (replaces the parent's 4-roach raid).
# ---------------------------------------------------------------------------

def denial_squad_tags(obs, state):
    """Lings beyond the two home lings and the ling scouts, once Metabolic Boost is done."""
    if 66 not in obs['upgrades']:
        return []
    scouts = list(state['ling_scouts'].values())
    lings = sorted([u for u in ready(obs, [105]) if u['tag'] not in scouts], key=lambda u: u['tag'])
    return [u['tag'] for u in lings[2:]]


def denial_squad_production(obs, state, out):
    """C07: 16 speedlings at supply >= 170 or 1500 minerals; refill once the squad drops below 8."""
    denial = state['denial']
    if 66 not in obs['upgrades'] or latch_active(state) or state['home_recall']:
        return
    if obs['supply_used'] < 170 and obs['minerals'] < 1500:
        return
    planned = count(obs, state, 105) - 2 - len(state['ling_scouts'])
    if planned < 8:
        denial['refill'] = True
    if planned >= 16:
        denial['refill'] = False
    if not denial.get('refill'):
        return
    for larva in units(obs, 151):
        if count(obs, state, 105) - 2 - len(state['ling_scouts']) >= 16:
            denial['refill'] = False
            break
        if not produce(obs, state, out, 105, False):
            break
        state['task_outcomes']['denial_lings'] = 'train'


def stale_enemy_sites(obs, state, age):
    """S05: enemy-side public expansions (closer to the enemy start than ours) not seen for `age` seconds,
    ordered by distance from the enemy start; sites marked dangerous in the last 60 s are skipped."""
    now = state['now']
    enemy = enemy_start_point(obs)
    start = obs['map']['start']
    rows = []
    for index, p in enumerate(obs['map']['expansions']):
        if distance2(p, enemy) >= distance2(p, start):
            continue
        if now - state['expansion_seen'].get(str(index), -999) < age:
            continue
        if now < state['expansion_danger'].get(str(index), -999):
            continue
        rows.append({'index': index, 'x': p['x'], 'y': p['y'], 'd': distance2(p, enemy)})
    rows.sort(key=lambda r: (r['d'], r['index']))
    return rows


def denial_target(obs, state):
    """K10: the remembered enemy townhall with the least enemy army and static defense within 20,
    preferring the one farthest from the enemy main army's last position (or the enemy start)."""
    now = state['now']
    towns = [e for e in state['enemy_buildings'].values() if e['unit_type'] in TOWNS]
    if not towns:
        return None
    army = [e for e in state['enemy_mobile'].values() if now - e['seen'] <= 60 and weight(e) > 0 and not e['is_flying']]
    army_center = center(army, enemy_start_point(obs)) if army else enemy_start_point(obs)
    statics = [e for e in state['enemy_buildings'].values() if e['unit_type'] in [98, 99] or weight(e) > 0]
    best = None
    best_key = None
    for town in towns:
        threat = sum(weight(e) for e in army if distance2(e, town) <= 400) + sum(4 for s in statics if distance2(s, town) <= 400)
        key = (threat, -distance2(town, army_center), town['tag'])
        if best_key is None or key < best_key:
            best = town
            best_key = key
    return best


def denial_actions(obs, state, out):
    """K10 squad control: gather at the rally, raid while the main army is engaged or every 60 s,
    drones first then the townhall, leave when local enemy value exceeds 0.7x the squad."""
    now = state['now']
    denial = state['denial']
    squad = [u for u in ready(obs, [105]) if state['roles'].get(str(u['tag'])) == 'denial' and available_actor(state, u)]
    if not squad:
        denial.update(status='idle', target=None)
        return
    home = state['rally'] or natural_point(obs, state)
    squad_center = center(squad, home)
    if denial['status'] in ['idle', 'gather']:
        denial['status'] = 'gather'
        engaged = state['mode'] in ['engage'] or state['offense'].get('contact_at') is not None and now - state['offense']['contact_at'] <= 10 and state['mode'] not in ['defend', 'retreat']
        town = denial_target(obs, state)
        if town and len(squad) >= 8 and (engaged or now >= denial['next_at']):
            denial.update(status='attack', target={'tag': town['tag'], 'x': town['x'], 'y': town['y']}, at=now)
            milestone(state, 'denial_launch_' + str(len(state['milestones'])), {'target': town['tag'], 'squad': len(squad)})
        else:
            for unit in squad:
                if distance2(unit, home) > 64:
                    command(obs, state, out, unit, 'move', position(home), False)
            return
    if denial['status'] == 'attack':
        goal = denial['target']
        if goal and str(goal['tag']) not in state['enemy_buildings']:
            town = denial_target(obs, state)
            goal = {'tag': town['tag'], 'x': town['x'], 'y': town['y']} if town else None
            denial['target'] = goal
        local = [e for e in obs['enemy_units'] if weight(e) > 0 and distance2(e, squad_center) <= 144]
        enemy_value = sum(VALUE.get(str(e['unit_type']), 100) for e in local)
        squad_value = 25 * len(squad)
        if goal is None or enemy_value > 0.7 * squad_value or now - denial['at'] >= 120:
            denial.update(status='retreat', at=now)
        else:
            workers = [e for e in obs['enemy_units'] if e['unit_type'] in WORKERS and distance2(e, goal) <= 144]
            building = next_row(obs['enemy_units'], goal['tag'])
            for unit in squad:
                victim = nearest(workers, unit)
                if victim:
                    command(obs, state, out, unit, 'attack', target(victim), False)
                elif building:
                    command(obs, state, out, unit, 'attack', target(building), False)
                else:
                    command(obs, state, out, unit, 'attack', position(goal), False)
            return
    if denial['status'] == 'retreat':
        if distance2(squad_center, home) <= 225 or now - denial['at'] >= 40:
            denial.update(status='gather', target=None, next_at=now + 60)
        for unit in squad:
            command(obs, state, out, unit, 'move', position(home), False)


# ---------------------------------------------------------------------------
# Plan C09/S03/S05: dedicated ling scouts (A: enemy main peek then expansion sweep; B: attack-warning picket).
# ---------------------------------------------------------------------------

def assign_ling_scouts(obs, state):
    """Slots 'a'/'b' from pool completion; a dead slot is refilled from free lings (scout_replacement_due produces them)."""
    if not tech(obs, 89):
        return
    taken = []
    for slot in ['a', 'b']:
        tag = state['ling_scouts'].get(slot)
        if tag is not None and own_unit(obs, tag):
            taken.append(tag)
            continue
        if tag is not None:
            state['ling_scouts'].pop(slot)
            state['ling_scout_state'].pop(slot, None)
            state['scout_losses'].append(state['now'])
    for slot in ['a', 'b']:
        if slot in state['ling_scouts']:
            continue
        free = [u for u in ready(obs, [105]) if u['tag'] not in taken and u['tag'] not in state['core']
                and state['roles'].get(str(u['tag'])) not in ['denial'] and health(u) >= 0.7]
        unit = nearest(free, obs['map']['start'])
        if not unit:
            continue
        state['ling_scouts'][slot] = unit['tag']
        state['ling_scout_state'][slot] = {'stage': 'natural', 'route': [], 'index': 0, 'next_sweep_at': 300, 'at': state['now']}
        state['roles'][str(unit['tag'])] = 'scout'
        taken.append(unit['tag'])


def sweep_goal(obs, state, record):
    """Current sweep waypoint or None when the sweep is complete."""
    while_index = record['index']
    if while_index < len(record['route']):
        return record['route'][while_index]
    return None


def picket_point(obs, state):
    """S03 ling B: 20 outside the enemy natural on our side."""
    return toward(obs, enemy_natural_point(obs, state), obs['map']['start'], 20, 0)


def ling_scout_actions(obs, state, out):
    now = state['now']
    nat = enemy_natural_point(obs, state)
    for slot in ['a', 'b']:
        unit = own_unit(obs, state['ling_scouts'].get(slot))
        record = state['ling_scout_state'].get(slot)
        if not unit or not record or not available_actor(state, unit):
            continue
        threats = [e for e in obs['enemy_units'] if can_hit(e, unit) and weight(e) > 0 and distance2(e, unit) <= 49]
        if slot == 'b':
            if record['stage'] == 'natural' and distance2(unit, nat) <= 64:
                record['stage'] = 'picket'
            goal = position(nat) if record['stage'] == 'natural' else picket_point(obs, state)
            if threats and record['stage'] == 'picket':
                goal = toward(obs, unit, nearest(threats, unit), -8, 0)
            command(obs, state, out, unit, 'move', goal, bool(threats))
            continue
        if record['stage'] == 'natural':
            if distance2(unit, nat) <= 64:
                record['stage'] = 'main'
            command(obs, state, out, unit, 'move', position(nat), False)
            continue
        if record['stage'] == 'main':
            main = enemy_start_point(obs)
            if now >= 210 or distance2(unit, main) <= 25:
                record.update(stage='wait', at=now)
            else:
                command(obs, state, out, unit, 'move', main, False)
                continue
        if record['stage'] == 'wait':
            if now >= record['next_sweep_at'] and now >= 300:
                route = [point(obs, r['x'], r['y']) for r in stale_enemy_sites(obs, state, 180)]
                if route:
                    record.update(stage='sweep', route=route, index=0, at=now)
                else:
                    record['next_sweep_at'] = now + 15
            if record['stage'] == 'wait':
                goal = toward(obs, natural_point(obs, state), obs['map']['center'], 8, 0)
                if distance2(unit, goal) > 36:
                    command(obs, state, out, unit, 'move', goal, False)
                continue
        if record['stage'] == 'sweep':
            goal = sweep_goal(obs, state, record)
            if goal is not None and distance2(unit, goal) <= 36:
                record['index'] += 1
                goal = sweep_goal(obs, state, record)
            if goal is not None and threats:
                index = nearest([{'x': p['x'], 'y': p['y'], 'i': i} for i, p in enumerate(obs['map']['expansions'])], goal)
                if index:
                    state['expansion_danger'][str(index['i'])] = now + 60
                record['index'] += 1
                goal = sweep_goal(obs, state, record)
            if goal is None or now - record['at'] >= 150:
                record.update(stage='wait', route=[], index=0, next_sweep_at=now + (90 if now >= 900 else 60), at=now)
                continue
            command(obs, state, out, unit, 'move', goal, bool(threats))


# ---------------------------------------------------------------------------
# Plan C09/S01/S02: overlord pickets (enemy natural park, our third, attack route) and later posts.
# ---------------------------------------------------------------------------

def picket_goal(obs, state, slot):
    if slot == 'natural':
        nat = enemy_natural_point(obs, state)
        if state['picket_state'].get('natural', {}).get('retreated'):
            return toward(obs, nat, obs['map']['start'], 30, 0)
        return toward(obs, nat, enemy_start_point(obs), -12, 0)
    if slot == 'third':
        rows = expansion_rank(obs, state)['own']
        return point(obs, rows[1]['x'], rows[1]['y']) if len(rows) > 1 else natural_point(obs, state)
    if slot == 'route':
        nat = natural_point(obs, state)
        middle = obs['map']['center']
        return point(obs, (nat['x'] + middle['x']) / 2, (nat['y'] + middle['y']) / 2)
    index = int(slot.split('_')[1])
    p = obs['map']['expansions'][index]
    return point(obs, p['x'], p['y'])


def anti_air_near(obs, state, loc, radius):
    now = state['now']
    rows = [e for e in state['enemy_mobile'].values() if now - e['seen'] <= 60] + list(state['enemy_buildings'].values())
    return [e for e in rows if e['unit_type'] in ANTI_AIR and distance2(e, loc) <= radius * radius]


def assign_overlord_pickets(obs, state):
    """S01/S02: overlords 1-3 take natural/third/route pickets; later spare overlords post over
    unclaimed public expansions on our half (skipping posts with anti-air seen within 11 in the last 60 s)."""
    now = state['now']
    for collection in ['pickets', 'overlord_posts']:
        for slot, tag in list(state[collection].items()):
            if not own_unit(obs, tag):
                state[collection].pop(slot)
                state['picket_state'].pop(slot, None)
                state['picket_losses'] += 1
    taken = list(state['pickets'].values()) + list(state['overlord_posts'].values()) + list(state['ling_scouts'].values())
    task_actors = [t['actor'] for t in state['tasks'].values() if t['status'] == 'traveling' and t.get('actor')]
    overlords = sorted([u for u in ready(obs, [106]) if not is_morphing(u, state) and u['tag'] not in taken],
                       key=lambda u: u['tag'])
    for slot in ['natural', 'third', 'route']:
        if slot in state['pickets'] or state['picket_state'].get(slot, {}).get('lost'):
            continue
        free = [u for u in overlords if u['tag'] not in taken and u['tag'] not in task_actors] or [u for u in overlords if u['tag'] not in taken]
        unit = nearest(free, picket_goal(obs, state, slot))
        if not unit:
            break
        state['pickets'][slot] = unit['tag']
        state['picket_state'].setdefault(slot, {'retreated': False, 'lost': False})
        taken.append(unit['tag'])
    spare = [u for u in overlords if u['tag'] not in taken and u['tag'] not in task_actors]
    if len(spare) <= 2:
        return
    start = obs['map']['start']
    enemy = enemy_start_point(obs)
    own_towns = [u for u in obs['own_units'] if u['unit_type'] in TOWNS]
    claimed = list(state['overlord_posts'].keys())
    third = picket_goal(obs, state, 'third')
    for index, p in enumerate(obs['map']['expansions']):
        slot = 'post_' + str(index)
        if len(spare) <= 2:
            break
        if slot in claimed or distance2(p, start) <= 100 or distance2(p, enemy) <= distance2(p, start):
            continue
        if any(distance2(t, p) <= 64 for t in own_towns) or distance2(p, third) <= 16:
            continue
        if now < state['post_danger'].get(slot, -999) or anti_air_near(obs, state, p, 11):
            continue
        unit = nearest(spare, p)
        state['overlord_posts'][slot] = unit['tag']
        spare = [u for u in spare if u['tag'] != unit['tag']]


def overlord_picket_actions(obs, state, out):
    now = state['now']
    for collection in ['pickets', 'overlord_posts']:
        for slot, tag in list(state[collection].items()):
            unit = own_unit(obs, tag)
            if not unit or not available_actor(state, unit):
                continue
            danger = anti_air_near(obs, state, unit, 11) + [e for e in obs['enemy_units'] if can_hit(e, unit) and distance2(e, unit) <= 121]
            if danger:
                state['post_danger'][slot] = now + 60
                if slot == 'natural':
                    state['picket_state'].setdefault('natural', {'retreated': False, 'lost': False})['retreated'] = True
                command(obs, state, out, unit, 'move', toward(obs, unit, obs['map']['start'], 12, 0), True)
                if collection == 'overlord_posts':
                    state['overlord_posts'].pop(slot)
                continue
            if now < state['post_danger'].get(slot, -999) and slot != 'natural':
                goal = safe_home_point(obs, state, unit)
            else:
                goal = picket_goal(obs, state, slot)
            if distance2(unit, goal) > 4:
                command(obs, state, out, unit, 'move', goal, False)


# ---------------------------------------------------------------------------
# Plan C10: relevance-based pruning. Each rule deletes only records no later branch can read.
# ---------------------------------------------------------------------------

def prune_state(obs, state):
    now = state['now']
    alive = [str(u['tag']) for u in obs['own_units']]
    alive_ints = [u['tag'] for u in obs['own_units']]
    # Scout tasks: keep live tasks, the latest finished record of each fixed purpose (it gates re-adding and
    # revisit timing), and drop finished, failed or never-served requests once their timers can no longer matter.
    fixed = ['local_discovery', 'enemy_tech', 'enemy_tech_alternate', 'approach_watch', 'approach_watch_alternate',
             'home_damage_inspection', 'home_damage_inspection_alternate', 'local_discovery_alternate']
    latest = {}
    for task in state['tasks'].values():
        if task['purpose'] in fixed and (task['purpose'] not in latest or task['at'] > latest[task['purpose']]['at']):
            latest[task['purpose']] = task
    for key, task in list(state['tasks'].items()):
        if task['status'] in ['traveling', 'suspended']:
            continue
        if latest.get(task['purpose']) is task:
            continue
        stale = (task['status'] == 'reached' and now > task.get('revisit_at', 0) + 30
                 or task['status'] == 'requested' and now - task['at'] > 180
                 or task['status'] in ['blocked', 'lost'] and now - task['at'] > 120 and now > task.get('revisit_at', 0))
        if stale:
            state['tasks'].pop(key)
    state['scout_failures'] = [f for f in state['scout_failures'] if now - f['at'] <= 180]
    for key, crumb in list(state['breadcrumbs'].items()):
        if now - crumb['at'] > 180:
            state['breadcrumbs'].pop(key)
    # History windows.
    state['engagement_history'] = [e for e in state['engagement_history'] if now - e.get('ended_at', now) <= 300]
    state['detector_assignment_history'] = [e for e in state['detector_assignment_history'] if now - e.get('at', now) <= 120]
    state['obligation_history'] = [e for e in state['obligation_history'] if now - e.get('released_at', now) <= 120]
    state['construction_outcomes'] = [e for e in state['construction_outcomes'] if now - e.get('at', now) <= 120]
    state['navigation_history'] = [e for e in state['navigation_history'] if now - e.get('at', now) <= 120]
    state['safe_army_points'] = [p for p in state['safe_army_points'] if now - p['at'] <= 240]
    state['damage_events'] = [e for e in state['damage_events'] if now - e.get('at', now) <= 10]
    state['stealth_points'] = [p for p in state['stealth_points'] if p['status'] != 'expired_caution' or now - p['last_evidence'] <= 300]
    for key, fact in list(state['confirmed_stealth'].items()):
        if now - fact['seen'] > 180:
            state['confirmed_stealth'].pop(key)
    marker_ids = [p['id'] for p in state['stealth_points'] if 'id' in p]
    for key in list(state['marker_inspections'].keys()):
        if key not in marker_ids:
            state['marker_inspections'].pop(key)
    # Records keyed by own unit tag: SC2 never reuses tags, so a dead unit's record is never read again.
    # A unit counts as gone after 30 s unseen (workers inside an extractor vanish for about a second).
    seen = state['own_last_seen']
    for key in alive:
        seen[key] = now
    for key, at in list(seen.items()):
        if now - at > 30:
            seen.pop(key)
    for collection in ['roles', 'queen_roles', 'commands', 'worker_idle', 'worker_history', 'injured', 'slots',
                       'inject_locks', 'heal_locks', 'contact_hp_marks', 'morph_lineage', 'damage_accumulators',
                       'builder_recovery', 'detector_orders', 'reinforcement_history', 'transit_members',
                       'gas_staffing', 'gas_departures', 'gas_discrepancy', 'town_memory', 'claims']:
        rows = state.get(collection, {})
        for key in list(rows.keys()):
            if key not in seen:
                rows.pop(key)
    for key, cast in list(state['casts'].items()):
        if cast['caster'] not in alive_ints and now - cast['at'] > 10 or now - cast['at'] > 120:
            state['casts'].pop(key)
    for key, backoff in list(state['cast_backoff'].items()):
        if now >= backoff.get('until', 0) + 30:
            state['cast_backoff'].pop(key)
    for key, wave in list(state['waves'].items()):
        for tag_key in list(wave['members'].keys()):
            if tag_key not in alive:
                wave['members'].pop(tag_key)
        wave['tags'] = [t for t in wave['tags'] if str(t) in wave['members']]
        if not wave['members']:
            state['waves'].pop(key)
    # Version caches: formation geometry for an older route/rally version can never be hit again.
    suffix = '_' + str(state['route_version']) + '_' + str(state['rally_version'])
    for key in list(state['formation_geometry'].keys()):
        if not key.endswith(suffix):
            state['formation_geometry'].pop(key)
    # Expired timers.
    for key, row in list(state['construction_backoff'].items()):
        if now >= row.get('until', 0) + 60:
            state['construction_backoff'].pop(key)
    for key, row in list(state['site_failures'].items()):
        if now >= row.get('until', 0) + 60:
            state['site_failures'].pop(key)
    for key, at in list(state['failed_points'].items()):
        if now - at > 60:
            state['failed_points'].pop(key)
    for key, until in list(state['objective_backoff'].items()):
        if now >= until + 60:
            state['objective_backoff'].pop(key)
    for key, row in list(state['navigation_failures'].items()):
        if now - row.get('first_at', now) > 180:
            state['navigation_failures'].pop(key)
    for collection in ['post_danger', 'expansion_danger']:
        for key, until in list(state[collection].items()):
            if now >= until:
                state[collection].pop(key)
    for key, at in list(state['staging_done'].items()):
        if now - at > 120:
            state['staging_done'].pop(key)
    for key, caution in list(state['combat_caution'].items()):
        if not caution.get('active') and now - caution.get('reset_at', caution.get('at', now)) > 300:
            state['combat_caution'].pop(key)
    # Enemy building memory (S06): forget a building once a ground unit stood within 6 with nothing visible for 2 s.
    visible = [e['tag'] for e in obs['enemy_units']]
    ground = [u for u in obs['own_units'] if not u['is_flying'] and not u['is_structure']]
    for key, building in list(state['enemy_buildings'].items()):
        if building['tag'] in visible or now - building['seen'] < 2:
            continue
        if any(distance2(u, building) <= 36 for u in ground):
            state['enemy_buildings'].pop(key)
    for key in list(state['searched'].keys()):
        if key.startswith('building_') and key.split('_')[1] not in state['enemy_buildings'] and now - state['searched'][key]['at'] > 120:
            state['searched'].pop(key)
    # Construction records: finished/failed builds older than 120 s are never consulted again.
    for key, rec in list(state['builds'].items()):
        if rec.get('status') not in ['submitted', 'ordered', 'placeholder_or_pending'] and now - rec.get('at', now) > 120:
            state['builds'].pop(key)
    for base in state['bases']:
        key = str(base['tag'])
        state['base_initial_minerals'][key] = max(state['base_initial_minerals'].get(key, 0), base['minerals'])
    for key in list(state['base_initial_minerals'].keys()):
        if key not in seen:
            state['base_initial_minerals'].pop(key)
    for key, at in list(state['base_attacked_at'].items()):
        if key not in seen or now - at > 300:
            state['base_attacked_at'].pop(key)
    for slot in list(state['ling_scout_state'].keys()):
        if slot not in state['ling_scouts']:
            state['ling_scout_state'].pop(slot)
