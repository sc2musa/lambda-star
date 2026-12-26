"""adaptive-zerg-2: injected ranged economy and persistent reconnaissance.

Editing base: hatchery-build-retry. Parent metadata and pure intents retained.
Geometry, timings and force weights are heuristics, not hidden engine queries.
SUCCESS describes scheduling, never command acceptance or a completed effect.
"""
POLICY_API_VERSION = 1
UNIT_TYPES = [104, 105, 106, 89, 86, 151, 103, 116, 100, 101, 88, 97, 91, 90, 126, 110, 107, 688, 687, 129, 128, 99, 98, 94, 92, 112, 87, 138, 137]
TOWNS = [86, 100, 101]
BUILDINGS = [86, 88, 89, 90, 91, 92, 94, 97, 98, 99]
MOBILE = [105, 110, 107, 688, 112]
AIR_WEAPONS = [107, 126, 112, 99, 108]
HARMLESS = [103, 151, 106, 129, 128, 687, 113, 501, 1912, 12, 13, 14, 15, 16, 17]
WORKERS = [104, 116, 45, 84]
WEIGHTS = {'105': 0.5, '9': 1.5, '110': 2, '107': 2.2, '688': 3, '126': 2, '108': 2.5, '112': 2.5, '502': 6, '503': 6, '109': 7, '114': 6, '98': 4, '99': 4, '118': 2, '117': 2.2, '289': 0.5}
SUPPLY = {'105': 0.5, '110': 2, '107': 2, '688': 3, '112': 2}
MORPHS = {'100': [150, 100, 0], '101': [200, 150, 0], '688': [25, 75, 1], '129': [50, 50, 0]}
MORPH_ABILITIES = [1216, 1218, 2330, 1448]
UPGRADES = [[2, 97, 216, 100, 100, 0, 100], [59, 90, 1192, 100, 100, 0, 89], [134, 91, 1282, 100, 100, 0, 100], [135, 91, 1283, 100, 100, 134, 100], [56, 90, 1189, 150, 150, 0, 89], [60, 90, 1193, 150, 150, 59, 100], [57, 90, 1190, 225, 225, 56, 100], [61, 90, 1194, 200, 200, 60, 101], [58, 90, 1191, 300, 300, 57, 101]]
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


def pending(obs, state, typ):
    # Pending, orders and cocoons overlap; unacknowledged actors fill only gaps.
    ability = creation(obs, typ)
    packet = 2 if typ == 105 else 1
    orders = sum(has_order(u, ability) for u in obs['own_units'])
    cocoon = {688: 687, 129: 128}.get(typ)
    unfinished = sum((u['unit_type'] == typ and u['build_progress'] < 1)
                     or u['unit_type'] == cocoon for u in obs['own_units'])
    provisional = sum(r.get('type') == typ for r in state['requests'].values())
    return max(obs['unit_data'].get(str(typ), {}).get('pending', 0),
               max(orders, unfinished) + provisional) * packet


def count(obs, state, typ):
    return len([u for u in ready(obs, [typ]) if not is_morphing(u, state)]) + pending(obs, state, typ)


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
    if weight(unit) <= 0:
        return False
    return unit['unit_type'] in AIR_WEAPONS if enemy['is_flying'] else unit['unit_type'] not in [99, 112]


def safe(state, loc, radius):
    sightings = list(state['enemy_mobile'].values()) + list(state['enemy_buildings'].values())
    return not any(state['now'] - e['seen'] <= 30 and weight(e) > 0
                   and distance2(e, loc) < radius * radius for e in sightings)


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
        if acknowledged or not actor or now >= rec['until']:
            state['requests'].pop(key)
    old_towns = state['town_memory']
    state['town_memory'] = {str(u['tag']): {'x': u['x'], 'y': u['y'], 'type': u['unit_type'],
        'operational': u['build_progress'] >= 1 or old_towns.get(str(u['tag']), {}).get('operational', False)}
        for u in obs['own_units'] if u['tag'] > 0 and u['build_progress'] > 0 and u['unit_type'] in TOWNS}
    for key, rec in state['builds'].items():
        family = TOWNS if rec['type'] == 86 else [rec['type']]
        candidates = [u for u in obs['own_units'] if u['unit_type'] in family
                      and u['tag'] not in rec['existing'] and distance2(u, rec['point']) <= 400]
        real = [u for u in candidates if u['tag'] > 0 and u['build_progress'] > 0]
        found = next_row(real, rec.get('tag')) or nearest(real, rec['point'])
        builder = own_unit(obs, rec['worker'])
        if found:
            rec.update(tag=found['tag'], actual=position(found),
                       status='complete' if found['build_progress'] >= 1 else 'foundation')
            milestone(state, key + '_foundation', {'tag': found['tag'], 'actual': position(found)})
            if found['build_progress'] >= 1:
                rec.setdefault('completed_at', now)
        elif rec.get('tag'):
            rec['status'] = 'lost'
        elif builder and has_order(builder, creation(obs, rec['type'])):
            rec['status'] = 'ordered'
        elif candidates or pending(obs, state, rec['type']) > 0:
            rec['status'] = 'placeholder_or_pending'
        elif now - rec['at'] >= 12:
            rec['status'] = 'absent'
        if builder and distance2(builder, rec['anchor']) >= 1:
            rec.update(anchor=position(builder), progress_at=now)
        rec['stalled'] = now - rec['progress_at'] >= 8 and rec['status'] in ['submitted', 'ordered', 'placeholder_or_pending']
    alive = [str(u['tag']) for u in obs['own_units'] if u['tag'] > 0]
    for field in ['commands', 'roles', 'injured', 'queen_roles', 'worker_idle', 'slots']:
        state[field] = {k: v for k, v in state[field].items() if k in alive}


def add_stealth_point(state, loc, reason):
    prior = nearest(state['stealth_points'], loc)
    if prior and distance2(prior, loc) <= 100:
        prior.update(at=state['now'], reason=reason)
    else:
        state['stealth_points'].append({'x': loc['x'], 'y': loc['y'], 'at': state['now'], 'reason': reason})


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
            if memory and memory['health'] > e['health'] and state['offense']['building_target_at'] is not None:
                state['offense']['building_hp_loss'] += memory['health'] - e['health']
                state['offense']['last_effect'] = now
            state['enemy_buildings'][key] = row
        else:
            state['enemy_mobile'][key] = row
        if e['unit_type'] in [92, 102, 108, 114]:
            state.update(air=True, air_at=now)
        if e['unit_type'] in [89, 97, 91, 100, 101, 92, 94, 102]:
            state['tech_seen'] = True
        if e['unit_type'] in [502, 503, 118, 117]:
            add_stealth_point(state, e, 'visible_burrow_family')
        previous[key] = row
    state['enemy_mobile'] = {k: e for k, e in state['enemy_mobile'].items() if now - e['seen'] <= 120}
    state['enemy_previous'] = {k: e for k, e in previous.items() if now - e['seen'] <= 120}
    recent = [e for e in state['enemy_mobile'].values() if now - e['seen'] <= 30]
    ground = sum(weight(e) for e in obs['enemy_units'] if not e['is_flying'])
    flying = [e for e in recent if e['is_flying'] and weight(e) > 0]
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
    wanted = 'air' if state['air'] else 'swarm' if ground and sum(weight(e) for e in obs['enemy_units'] if e['unit_type'] in [9, 105]) >= ground / 2 else 'ranged' if ground else 'default'
    if wanted == 'air' or now - state['composition_at'] >= 30:
        if wanted != state['composition']:
            state.update(composition=wanted, composition_at=now)
    state['economic'] = sum(e['unit_type'] in TOWNS and now - e['seen'] <= 30 for e in state['enemy_buildings'].values()) >= 2


def record_damage(obs, state):
    now = state['now']
    damage = []
    for u in obs['own_units']:
        old = state['own_previous'].get(str(u['tag']))
        if old and old['health'] - u['health'] > 2:
            if u['unit_type'] in WORKERS or u['is_structure']:
                damage.append(position(u))
            if not any(can_hit(e, u) for e in nearby(obs['enemy_units'], u, 14)):
                hits = [d for d in state.get('unexplained_damage', []) if now - d['at'] <= 8 and distance2(d, u) < 100]
                if hits:
                    add_stealth_point(state, u, 'repeated_unexplained_damage')
                state.setdefault('unexplained_damage', []).append({'x': u['x'], 'y': u['y'], 'at': now})
    state['unexplained_damage'] = [d for d in state.get('unexplained_damage', []) if now - d['at'] <= 8]
    state['home_damage'] = damage
    state['own_previous'] = {str(u['tag']): {'health': u['health'], 'x': u['x'], 'y': u['y']} for u in obs['own_units']}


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
    clusters = []
    for r in sorted(state['resources'].values(), key=lambda r: r['tag']):
        if r['minerals'] <= 0:
            continue
        matching = [c for c in clusters if any(distance2(r, p) <= 100 for p in c['patches'])
                    and all(distance2(r, p) <= 324 for p in c['patches'])]
        if matching:
            matching[0]['patches'].append(r)
        else:
            clusters.append({'patches': [r]})
    for c in clusters:
        c.update(center(c['patches'], obs['map']['start']))
        c['id'] = 'cluster_' + str(min(p['tag'] for p in c['patches']))
        c['visited'] = max([b['at'] for b in state['breadcrumbs'].values() if distance2(b, c) <= 144] + [-999])
    state['clusters'] = clusters


def gas_supported(obs, state, gas):
    return (gas['build_progress'] >= 1 and gas['vespene_contents'] > 0 and safe(state, gas, 15)
            and bool(nearby(operational_townhalls(obs, state), gas, 12)))


def operating_extractors(obs, state):
    return [g for g in units(obs, 88) if gas_supported(obs, state, g)]


def mining_capacity(obs, state):
    patches = [u for u in obs['neutral_units'] if u['mineral_contents'] > 0]
    bases = []
    used = []
    for b in operational_townhalls(obs, state):
        local = [p for p in nearby(patches, b, 10) if p['tag'] not in used]
        used.extend([p['tag'] for p in local])
        patch_tags = [p['tag'] for p in local]
        miners = [w for w in units(obs, 104) if any(t in patch_tags for t in order_tags(w))]
        cycles = [w for w in units(obs, 104) if state['worker_history'].get(str(w['tag']), {}).get('cycle_base') == b['tag']
                  and state['now'] - state['worker_history'].get(str(w['tag']), {}).get('cycle_at', -999) < 30]
        good = safe(state, b, 25)
        bases.append({'tag': b['tag'], 'x': b['x'], 'y': b['y'], 'patches': patch_tags,
                      'minerals': sum(p['mineral_contents'] for p in local), 'safe': good,
                      'capacity': 2 * len(local) if len(local) > 2 and good else 0,
                      'resource_capable': len(local) >= 5, 'miners': len(miners),
                      'cycling': len(cycles), 'mining': len(local) >= 5 and bool(cycles)})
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
    state['ledger'] = {'minerals': obs['minerals'], 'gas': obs['vespene'], 'supply': max(0, obs['supply_left']),
                       'actors': [], 'reserved_minerals': 0, 'reserved_gas': 0, 'reservation': None}
    state['task_outcomes'] = {}
    state['blockers'] = {}
    reconcile_requests(obs, state)
    assess_enemy(obs, state)
    record_damage(obs, state)
    reconcile_abilities(obs, state)
    for u in obs['own_units']:
        if u['tag'] > 0 and (state['roles'].get(str(u['tag'])) in ['scout', 'builder'] or u['unit_type'] in MOBILE):
            record_breadcrumb(state, u, 'flying' if u['is_flying'] else 'ground')
    remember_resources(obs, state)
    reconcile_workers(obs, state)
    mining_capacity(obs, state)
    reconcile_scout_tasks(obs, state)
    if units(obs, 89) and count(obs, state, 104) >= 16 and state['natural_wait'] is None:
        state['natural_wait'] = state['now']
    for typ in [89, 126, 88, 97, 110, 100, 91, 107, 129]:
        if ready(obs, [typ]):
            milestone(state, 'ready_' + str(typ), len(ready(obs, [typ])))
    if obs['vespene'] > 0:
        milestone(state, 'gas_bank_positive', obs['vespene'])
    starved = bool(tech(obs, 89) and operational_townhalls(obs, state) and obs['minerals'] >= 150 and not units(obs, 151))
    elapsed = max(0, state['now'] - state['previous_tick'])
    state['starved_samples'].append({'at': state['now'], 'duration': elapsed if starved else 0})
    state['starved_samples'] = [r for r in state['starved_samples'] if state['now'] - r['at'] <= 20]
    state['previous_tick'] = state['now']
    return result(state, [])


def production_cost(obs, typ):
    data = obs['unit_data'].get(str(typ), {})
    if typ == 92:
        return [max(200, data.get('minerals', 0)), max(200, data.get('vespene', 0)), 0]
    if typ == 105:
        return [50, 0, 1]
    if str(typ) in MORPHS:
        cost = MORPHS[str(typ)]
        return [max(cost[0], data.get('minerals', cost[0])),
                max(cost[1], data.get('vespene', cost[1])), cost[2]]
    return [data.get('minerals', 0), data.get('vespene', 0), max(0, data.get('supply', 0))]


def emit(obs, state, out, actor, kind, payload, costs, protected):
    ledger = state['ledger']
    if not actor or actor['tag'] <= 0 or actor['tag'] in ledger['actors']:
        return False
    reserve_m = 0 if protected else ledger['reserved_minerals']
    reserve_g = 0 if protected else ledger['reserved_gas']
    if ledger['minerals'] - reserve_m < costs[0] or ledger['gas'] - reserve_g < costs[1] or ledger['supply'] < costs[2]:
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
    state['ledger'].update(reservation=name, reserved_minerals=minerals, reserved_gas=gas)


def release_reservation(state):
    state['ledger'].update(reservation=None, reserved_minerals=0, reserved_gas=0)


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
        floor = 6 if state['air'] else 12
        actors = actors if count(obs, state, 110) > floor else []
    actors.sort(key=lambda u: (state['roles'].get(str(u['tag'])) == 'scout', u['tag']))
    if not actors:
        return False
    cost = production_cost(obs, typ)
    # The adapter checks ability affordability. Conservatively honor DTO supply
    # as well when it exceeds the incremental morph supply (e.g. Ravager).
    if str(typ) in MORPHS and obs['unit_data'].get(str(typ), {}).get('supply', 0) > state['ledger']['supply']:
        state['blockers']['produce_' + str(typ)] = 'adapter_conservative_morph_supply'
        return False
    actor = actors[0]
    if emit(obs, state, out, actor, 'train', {'unit_type': typ}, cost, protected):
        state['requests'][str(actor['tag'])] = {'type': typ, 'source': actor['unit_type'], 'until': state['now'] + 5}
        state['task_outcomes']['train_' + str(typ)] = 'proposed'
        return True
    return False


def command(obs, state, out, unit, kind, loc, emergency):
    if not available_actor(state, unit) or is_morphing(unit, state):
        return False
    previous = state['commands'].get(str(unit['tag']))
    same = previous and previous['kind'] == kind and previous['target'] == loc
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
            and u['tag'] not in busy and state['roles'].get(str(u['tag'])) not in ['scout', 'evacuating']
            and not any(o['ability_id'] in building_abilities for o in u['orders'])]


def build_structure(obs, state, out, typ, loc, key, placement, preferred, protected):
    old = state['builds'].get(key)
    if old and (old['status'] in ['submitted', 'ordered', 'placeholder_or_pending', 'foundation']
                or state['now'] - old['at'] < 5):
        return 'in_flight'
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
    for radius in [5, 7, 8]:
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
    return any(b['resource_capable'] and sum(t in tags for t in b['patches']) >= 5 for b in state['bases'])


def expansion_candidates(obs, state, cluster):
    structures = [u for u in obs['own_units'] if u['is_structure'] and u['build_progress'] > 0]
    choices = []
    for radius in [5, 7, 9]:
        for direction in DIRECTIONS:
            loc = point(obs, cluster['x'] + radius * direction[0], cluster['y'] + radius * direction[1])
            if sum(distance2(loc, p) <= 100 for p in cluster['patches']) < 5:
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
    clusters = [c for c in state['clusters'] if len(c['patches']) >= 5 and not cluster_served(state, c)
                and safe(state, c, 25) and expansion_candidates(obs, state, c)]
    bases = [b for b in state['bases'] if b['safe']] or [obs['map']['start']]
    dangers = [e for e in state['enemy_mobile'].values() if state['now'] - e['seen'] <= 30 and weight(e) > 0]
    clusters.sort(key=lambda c: (min(distance2(c, b) for b in bases),
                                 -min([distance2(c, e) for e in dangers] + [999999]), c['x'], c['y']))
    return clusters[0] if clusters else None


def resource_base_in_flight(obs, state):
    if any(u['unit_type'] == 86 and u['build_progress'] < 1 for u in obs['own_units']) or obs['unit_data'].get('86', {}).get('pending', 0) > 0:
        return True
    for rec in state['builds'].values():
        if rec['type'] == 86 and rec.get('resource', False) and rec['status'] in ['submitted', 'ordered', 'placeholder_or_pending', 'foundation']:
            return True
    trip = state['expansion_trip']
    return bool(trip and own_unit(obs, trip['worker']) and state['now'] - trip['progress_at'] < 20
                and trip['status'] in ['travel', 'waiting_route'])


def evaluate_replacement(obs, state):
    if state['now'] < state['next_replacement_check']:
        return
    state['next_replacement_check'] = state['now'] + 10
    workers = len(units(obs, 104))
    bases = state['bases']
    state['critical_replacement'] = bool(workers and (not bases or state['capacity'] < workers
        or any(len(b['patches']) <= 2 or b['minerals'] < 1500 for b in bases)))
    state['replacement'] = state['critical_replacement'] or any(len(b['patches']) <= 6 or b['minerals'] < 3000 for b in bases)
    if workers >= 24 and state['capacity'] - workers <= 8:
        state['replacement'] = True


def inspected(state, loc):
    return any(state['now'] - b['at'] <= 30 and distance2(b, loc) <= 100 for b in state['breadcrumbs'].values())


def route_builder(obs, state, out, cluster, loc):
    trip = state['expansion_trip']
    now = state['now']
    if not trip or trip['cluster'] != cluster['id'] or not own_unit(obs, trip['worker']):
        worker = nearest(construction_workers(obs, state), loc)
        if not worker:
            return 'waiting_builder'
        trip = {'worker': worker['tag'], 'cluster': cluster['id'], 'destination': position(loc),
                'waypoint': None, 'anchor': position(worker), 'progress_at': now, 'at': now,
                'stalls': 0, 'blocked_until': 0, 'status': 'travel'}
        state['expansion_trip'] = trip
    worker = own_unit(obs, trip['worker'])
    if not safe(state, worker, 15) or not safe(state, loc, 25):
        trip.update(status='unsafe', blocked_until=now + 30)
        state['roles'][str(worker['tag'])] = 'evacuating'
        command(obs, state, out, worker, 'move', safe_home_point(obs, state, worker), True)
        return 'unsafe'
    if now < trip['blocked_until']:
        return 'blocked'
    if distance2(worker, trip['anchor']) >= 1:
        trip.update(anchor=position(worker), progress_at=now)
    if distance2(worker, loc) <= 36:
        trip['status'] = 'arrived'
        state['roles'][str(worker['tag'])] = 'builder'
        return 'arrived'
    if trip['waypoint'] is None or distance2(worker, trip['waypoint']) <= 9:
        trip['waypoint'] = toward(obs, worker, loc, min(12, square_root(distance2(worker, loc))), 0)
    waypoint = trip['waypoint']
    if now - trip['progress_at'] >= 8 and distance2(worker, waypoint) > 9:
        if trip['stalls'] >= 2:
            trip.update(status='blocked', blocked_until=now + 45)
            state['roles'][str(worker['tag'])] = 'miner'
            state['route_request'] = {'point': position(loc), 'purpose': 'alternate_builder_route'}
            return 'blocked'
        trip['stalls'] += 1
        trip.update(waypoint=toward(obs, worker, waypoint, 0, 6 if trip['stalls'] == 1 else -6), progress_at=now)
        waypoint = trip['waypoint']
    if not inspected(state, waypoint):
        trip['status'] = 'waiting_route'
        state['route_request'] = {'point': position(waypoint), 'purpose': 'builder_route'}
        if now - trip['at'] >= 20:
            state['roles'][str(worker['tag'])] = 'miner'
            return 'waiting_route_released'
        state['roles'][str(worker['tag'])] = 'builder'
        return 'waiting_route'
    trip['status'] = 'travel'
    state['roles'][str(worker['tag'])] = 'builder'
    command(obs, state, out, worker, 'move', waypoint, False)
    # An inspected flying route is only a threat check; actual worker movement
    # remains the ground reachability test. Escort only after the Roach floor.
    if len(ready(obs, [110])) >= 8:
        escort = sorted([u for u in ready(obs, [110]) if state['roles'].get(str(u['tag'])) not in ['scout', 'raid']
                         and u['tag'] not in state['core']], key=lambda u: distance2(u, worker))[:4]
        for u in escort:
            state['roles'][str(u['tag'])] = 'escort'
            command(obs, state, out, u, 'attack', waypoint, False)
    return 'travel'


def manage_expansion(obs, state, out, critical):
    if resource_base_in_flight(obs, state):
        trip = state['expansion_trip']
        if not trip or any(u['unit_type'] == 86 and u['build_progress'] < 1 for u in obs['own_units']) or obs['unit_data'].get('86', {}).get('pending', 0) > 0 or any(r['type'] == 86 and r.get('resource') and r['status'] in ['submitted', 'ordered', 'placeholder_or_pending', 'foundation'] for r in state['builds'].values()):
            return 'in_flight'
    cluster = select_expansion(obs, state)
    if not cluster:
        state['route_request'] = {'point': toward(obs, obs['map']['start'], obs['map']['center'], 30, 14), 'purpose': 'resource_discovery'}
        return 'waiting_discovery'
    if state['now'] - cluster['visited'] > 30:
        state['route_request'] = {'point': position(cluster), 'purpose': 'resource_revisit'}
        return 'waiting_discovery'
    candidates = expansion_candidates(obs, state, cluster)
    key = 'resource_' + cluster['id']
    old = state['builds'].get(key)
    attempt = old['attempt'] if old else 0
    loc = candidates[min(attempt // 2, len(candidates) - 1)]
    placement = 'near' if attempt >= 2 * len(candidates) else 'exact'
    if old and old['status'] == 'ready_nonmining':
        # The same cluster may still need a noncolliding mineral base.
        loc = candidates[0]
        key += '_replacement_' + str(old.get('tag', 0))
    route = route_builder(obs, state, out, cluster, loc)
    if route != 'arrived':
        return route
    trip = state['expansion_trip']
    status = build_structure(obs, state, out, 86, loc, key, placement, trip['worker'], critical)
    if status == 'submitted':
        state['builds'][key]['resource'] = True
        state['builds'][key]['cluster'] = cluster['id']
        state['expansion_trip'] = None
        state['route_request'] = None
    return status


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
    valid = valid_mineral_targets(obs, state) + operating_extractors(obs, state)
    valid_tags = [p['tag'] for p in valid]
    worker_tags = [str(w['tag']) for w in units(obs, 104)]
    state['claims'] = {k: v for k, v in state['claims'].items() if k in worker_tags and v['target'] in valid_tags}
    for w in units(obs, 104):
        key = str(w['tag'])
        claim = state['claims'].get(key)
        history = state['worker_history'].setdefault(key, {})
        gather = [o for o in w['orders'] if o['ability_id'] in [1183, 3666] and o.get('target') and o['target']['kind'] == 'unit'
                  and o['target']['tag'] in valid_tags]
        returning = any(o['ability_id'] in [1184, 3667] for o in w['orders'])
        if gather:
            resource = next_row(valid, gather[0]['target']['tag'])
            state['claims'][key] = {'target': resource['tag'], 'at': now, 'progress_at': now, 'anchor': position(w), 'confirmed': True}
            history.update(last_target=resource['tag'], last_gather=now)
            if resource['unit_type'] != 88:
                base = nearest(operational_townhalls(obs, state), resource)
                history['gather_base'] = base['tag'] if base else None
        elif returning:
            if history.get('gather_base') and now - history.get('last_gather', -999) < 30:
                history.update(cycle_base=history['gather_base'], cycle_at=now)
            if claim:
                claim.update(progress_at=now, anchor=position(w), confirmed=True)
        elif claim:
            if distance2(w, claim['anchor']) >= 1:
                claim.update(progress_at=now, anchor=position(w))
            if now - claim['progress_at'] >= 8:
                history['failed_target'] = claim['target']
                state['claims'].pop(key)
        if w['is_idle']:
            state['worker_idle'].setdefault(key, now)
        else:
            state['worker_idle'].pop(key, None)
    state['worker_history'] = {k: v for k, v in state['worker_history'].items() if k in worker_tags}


def refill_selected_gas(obs, state, out, minerals, gases, loads, gas_targets, transferred):
    # Idle/displaced workers have already had their turn. A valid mineral
    # assignment is not a permanent veto on refilling a selected Extractor.
    mineral_tags = [p['tag'] for p in minerals]
    miners = [w for w in units(obs, 104) if state['roles'].get(str(w['tag'])) == 'miner'
              and state['claims'].get(str(w['tag']), {}).get('target') in mineral_tags
              and safe(state, w, 10)]
    mineral_workers = len(miners)
    for gas in gases:
        gas_key = str(gas['tag'])
        donors = sorted(miners, key=lambda w: (distance2(w, gas), w['tag']))
        for worker in donors:
            if len(loads[gas_key]) >= gas_targets[gas_key] or mineral_workers <= 12:
                break
            key = str(worker['tag'])
            claim = state['claims'].get(key)
            if not claim or claim['target'] not in mineral_tags or not available_actor(state, worker):
                continue
            # No cargo flag is exposed; preserve the observed return order.
            if worker['is_idle'] or not any(o['ability_id'] in [1183, 3666] for o in worker['orders']):
                continue
            if any(o['ability_id'] in [1184, 3667] for o in worker['orders']):
                continue
            long_transfer = distance2(worker, gas) > 225
            if long_transfer and (state['now'] < state['next_transfer'] or transferred >= 4):
                continue
            if command(obs, state, out, worker, 'gather', target(gas), False):
                loads[str(claim['target'])].remove(key)
                loads[gas_key].append(key)
                state['claims'][key] = {'target': gas['tag'], 'at': state['now'],
                    'progress_at': state['now'], 'anchor': position(worker), 'confirmed': False}
                mineral_workers -= 1
                if long_transfer:
                    transferred += 1
    return transferred


def harvest_actions(obs, state):
    out = []
    minerals = valid_mineral_targets(obs, state)
    gases = operating_extractors(obs, state)
    resources = minerals + gases
    loads = {str(p['tag']): [] for p in resources}
    for key, claim in state['claims'].items():
        if str(claim['target']) in loads and key not in loads[str(claim['target'])]:
            loads[str(claim['target'])].append(key)
    now = state['now']
    if obs['vespene'] > 400 and obs['minerals'] < 200 and not state['ledger']['reserved_gas']:
        if state['gas_imbalance_since'] is None:
            state['gas_imbalance_since'] = now
    elif obs['vespene'] < 200 or state['ledger']['reserved_gas']:
        state['gas_imbalance_since'] = None
    throttle = state['gas_imbalance_since'] is not None and now - state['gas_imbalance_since'] >= 10
    gas_slots = 1 if throttle else 3
    # Exhausted mineral lines do not make otherwise operational gas unusable.
    gas_budget = min(gas_slots * len(gases), max(0, len(units(obs, 104)) - 12)) if minerals else gas_slots * len(gases)
    gas_targets = {}
    for gas in gases:
        gas_targets[str(gas['tag'])] = min(gas_slots, gas_budget)
        gas_budget -= gas_targets[str(gas['tag'])]
    workers = sorted(units(obs, 104), key=lambda w: (not w['is_idle'], state['worker_idle'].get(str(w['tag']), now), w['tag']))
    transferred = 0
    for w in workers:
        key = str(w['tag'])
        role = state['roles'].get(key)
        if role in ['builder', 'scout'] or not available_actor(state, w):
            continue
        if not safe(state, w, 10):
            state['roles'][key] = 'evacuating'
            command(obs, state, out, w, 'move', safe_home_point(obs, state, w), True)
            state['claims'].pop(key, None)
            continue
        state['roles'][key] = 'miner'
        if any(o['ability_id'] in [1184, 3667] for o in w['orders']):
            continue
        claim = state['claims'].get(key)
        assigned = next_row(resources, claim['target']) if claim else None
        own_load = len(loads.get(str(assigned['tag']), [])) if assigned else 0
        limit = gas_targets.get(str(assigned['tag']), 2) if assigned else 0
        keep = assigned and own_load <= limit
        if keep and not w['is_idle']:
            continue
        # Idle workers resume their own valid slot, excluding their own claim.
        choices = [assigned] if keep else []
        if not choices:
            gas_deficit = [g for g in gases if len(loads[str(g['tag'])]) < gas_targets[str(g['tag'])]]
            patch_deficit = [p for p in minerals if len(loads[str(p['tag'])]) - int(key in loads[str(p['tag'])]) < 2]
            choices = gas_deficit or patch_deficit
            if not choices and w['is_idle']:
                choices = [p for p in minerals if len(loads[str(p['tag'])]) - int(key in loads[str(p['tag'])]) < 3]
        if not choices:
            continue
        failed = state['worker_history'].get(key, {}).get('failed_target')
        choices.sort(key=lambda p: (p['tag'] == failed, distance2(w, p), p['tag']))
        chosen = choices[0]
        long_transfer = distance2(w, chosen) > 225
        if long_transfer and (now < state['next_transfer'] or transferred >= 4):
            continue
        if command(obs, state, out, w, 'gather', target(chosen), False):
            if claim and str(claim['target']) in loads and key in loads[str(claim['target'])]:
                loads[str(claim['target'])].remove(key)
            if key not in loads[str(chosen['tag'])]:
                loads[str(chosen['tag'])].append(key)
            state['claims'][key] = {'target': chosen['tag'], 'at': now, 'progress_at': now,
                                    'anchor': position(w), 'confirmed': False}
            if long_transfer:
                transferred += 1
    transferred = refill_selected_gas(obs, state, out, minerals, gases, loads, gas_targets, transferred)
    if transferred:
        state['next_transfer'] = now + 4
    state['harvest_loads'] = {key: len(tags) for key, tags in loads.items()}
    return result(state, out)


def home_assessment(obs, state):
    bases = operational_townhalls(obs, state)
    home = []
    for e in obs['enemy_units']:
        radius = 12 if e['is_flying'] else 25
        if weight(e) > 0 and any(distance2(e, b) <= radius * radius for b in bases):
            home.append(e)
        elif e['unit_type'] in WORKERS and any(distance2(e, w) <= 9 for w in units(obs, 104)):
            home.append(e)
    state['home_enemies'] = [e['tag'] for e in home]
    if home or state['home_damage']:
        state['home_last_threat'] = state['now']
    state['home_quiet'] = state['now'] - state['home_last_threat']
    location = center(home, bases[0] if bases else obs['map']['start'])
    local = nearby(ready(obs, list(MOBILE) + [126, 98, 99]), location, 12)
    assessment = force_assessment(local, home)
    state['home_force'] = assessment
    state['home_point'] = location
    state['pressure'] = bool(home or state['home_damage'] or state['home_quiet'] < 15)
    state['home_recall'] = bool(home and (assessment['ground_ratio'] < 1.2 or assessment['air_ratio'] < 1.2))
    state['early_pressure'] = (state['pressure'] or state['now'] < 150 and sum(e['unit_type'] == 105 for e in obs['enemy_units']) >= 8
        or sum(weight(e) for e in obs['enemy_units'] if not e['is_flying'] and any(distance2(e, b) <= 1225 for b in bases)) >= 6)


def force_assessment(allies, enemies):
    ground = [e for e in enemies if not e['is_flying'] and e['unit_type'] != 99 and weight(e) > 0]
    air = [e for e in enemies if e['is_flying'] and weight(e) > 0]
    enemy_ground = sum(weight(e) for e in ground)
    enemy_ground += 0.4 * sum(e['unit_type'] in WORKERS and any(distance2(e, a) <= 9 for a in allies) for e in enemies)
    enemy_air = sum(weight(e) for e in air)
    own_ground = sum(weight(a) for a in allies if a['unit_type'] not in [99, 112])
    own_air = sum(weight(a) for a in allies if a['unit_type'] in AIR_WEAPONS)
    margin = 1.6 if any(e['unit_type'] in [9, 502, 503, 109] for e in enemies) or sum(e['unit_type'] == 98 for e in enemies) >= 2 else 1.35
    if enemy_air > 0 and enemy_ground >= 20:
        margin = 1.6
    return {'ground': enemy_ground, 'air': enemy_air, 'own_ground': own_ground, 'own_air': own_air,
            'ground_ratio': own_ground / enemy_ground if enemy_ground else 999,
            'air_ratio': own_air / enemy_air if enemy_air else 999, 'margin': margin,
            'favorable': (not enemy_ground or own_ground >= margin * enemy_ground) and (not enemy_air or own_air >= 1.2 * enemy_air)}


def worker_target(obs, state):
    workers = count(obs, state, 104)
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
        target_count = 72
    if state['natural_wait'] is not None and state['now'] - state['natural_wait'] >= 20:
        target_count = max(target_count, min(24, state['capacity']))
    if state['early_pressure']:
        target_count = min(target_count, 22 if state['usable_bases'] >= 2 else 16)
    headroom = 8 if any(r['type'] == 86 and r.get('resource') and r['status'] == 'foundation'
                       and (own_unit(obs, r.get('tag')) or {}).get('build_progress', 0) >= 0.5
                       and safe(state, r['point'], 25) for r in state['builds'].values()) else 0
    if not workers and (units(obs, 151) or operational_townhalls(obs, state)):
        return 1
    return min(target_count, state['capacity'] + headroom)


def gas_demand(obs, state):
    n = count(obs, state, 104)
    eligible = state['natural_wait'] is not None and (state['now'] - state['natural_wait'] >= 20 or any(r['type'] == 86 and r.get('resource') and r['status'] in ['foundation', 'complete', 'mining'] for r in state['builds'].values()))
    demand = 1 if eligible and n >= 16 else 0
    if n >= 24 and (count(obs, state, 110) >= 4 or state['air']):
        demand = 2
    if n >= 32 and (tech(obs, 100) or state['air']):
        demand = 3
    if n >= 38 and (tech(obs, 91) or count(obs, state, 91)):
        demand = 4
    if n >= 54 and state['usable_bases'] >= 3:
        demand = 6
    if n >= 66 and state['usable_bases'] >= 4 and (tech(obs, 101) or state['heavy_air']):
        demand = 8
    if state['early_pressure']:
        demand = max(1 if eligible else 0, min(demand, len(operating_extractors(obs, state))))
    return demand


def queen_target(obs, state):
    operating = len(operational_townhalls(obs, state))
    desired = min(4, operating) + int(count(obs, state, 104) >= 28)
    if state['early_pressure']:
        desired = max(desired, 2)
    if not state['tech_seen'] and state['now'] >= 300:
        desired = max(desired, 3)
    if state['air']:
        threatened = sum(any(e['is_flying'] and weight(e) > 0 and distance2(e, b) <= 625 for e in obs['enemy_units']) for b in state['bases'])
        desired = max(desired, min(8, max(4, 2 * threatened + 1)))
    return max(1, desired) if operating else 0


def assign_roles(obs, state):
    active_builders = [r['worker'] for r in state['builds'].values() if r['status'] in ['submitted', 'ordered', 'placeholder_or_pending']]
    trip = state['expansion_trip']
    if trip and trip['status'] in ['travel', 'waiting_route', 'arrived'] and state['now'] - trip['at'] < 20:
        active_builders.append(trip['worker'])
    for w in units(obs, 104):
        key = str(w['tag'])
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
    home_hydras = sorted([u for u in ready(obs, [107]) if u['tag'] not in raid_tags],
                         key=lambda u: (state['roles'].get(str(u['tag'])) != 'home', distance2(u, obs['map']['start']), u['tag']))[:4] if state['air'] else []
    home_tags = [u['tag'] for u in home_hydras]
    lings = [u for u in ready(obs, [105]) if u['tag'] not in active_scouts and u['tag'] not in raid_tags]
    home_tags.extend([u['tag'] for u in sorted(lings, key=lambda u: u['tag'])[:4]])
    if len(lings) < 4 and len(ready(obs, [110])) >= 4:
        reserves = sorted([u for u in ready(obs, [110]) if u['tag'] not in raid_tags], key=lambda u: (state['roles'].get(str(u['tag'])) != 'home', distance2(u, obs['map']['start']), u['tag']))[:2]
        home_tags.extend([u['tag'] for u in reserves])
    for u in ready(obs, MOBILE):
        key = str(u['tag'])
        if u['tag'] in active_scouts:
            role = 'scout'
        elif u['tag'] in raid_tags:
            role = 'raid'
        elif u['tag'] in home_tags:
            role = 'home'
        elif key in state['injured']:
            role = 'injured'
        else:
            role = 'main' if u['tag'] in state['core'] or state['mode'] in ['assemble', 'regroup'] else 'reinforcement'
        state['roles'][key] = role
    for u in ready(obs, [129]):
        state['roles'][str(u['tag'])] = 'detector'
    state['core'] = [tag for tag in state['core'] if state['roles'].get(str(tag)) == 'main'
                     and own_unit(obs, tag) and not is_morphing(own_unit(obs, tag), state)]


def select_phase(obs, state):
    army_supply = combat_supply(ready(obs, MOBILE))
    workers = len(units(obs, 104))
    state['recovery'] = workers < 24 or not tech(obs, 89) or not tech(obs, 97)
    if state['now'] >= 900 or any(len(b['patches']) <= 2 for b in state['bases']):
        state['phase'] = 'end_game'
    elif state['phase'] == 'late_game' and sum(b['minerals'] for b in state['bases'] if b['safe']) < 5000:
        state['phase'] = 'end_game'
    elif state['phase'] != 'end_game':
        if state['usable_bases'] >= 3 and army_supply >= 80 or len(state['failures']) >= 2:
            state['phase'] = 'late_game'
        elif state['offense']['enemy_half'] or tech(obs, 100) and tech(obs, 91) and army_supply >= 40:
            if state['phase'] != 'late_game':
                state['phase'] = 'mid_game'
        elif tech(obs, 89) and tech(obs, 97) and ready(obs, [126]) and (state['mining_bases'] >= 2 or len(ready(obs, [110])) >= 4):
            if state['phase'] == 'opening':
                state['phase'] = 'early_game'
    if not operational_townhalls(obs, state) and not units(obs, 104) and not units(obs, 151):
        state['blockers']['economic_recovery'] = 'no_worker_no_base_no_larva'


def choose_plan(obs, state):
    home_assessment(obs, state)
    evaluate_replacement(obs, state)
    select_phase(obs, state)
    state['worker_target'] = worker_target(obs, state)
    state['gas_demand'] = gas_demand(obs, state)
    state['queen_target'] = queen_target(obs, state)
    scout_schedule(obs, state)
    assign_roles(obs, state)
    select_objective(obs, state, False)
    manage_rally(obs, state)
    select_army_mode(obs, state)
    return result(state, [])


def manage_supply(obs, state, out):
    used = obs['supply_used']
    headroom = 4 if used < 30 else 8 if used < 80 else 16
    planned = 2 if tech(obs, 89) and count(obs, state, 126) < state['queen_target'] else 0
    headroom += planned
    prospective = obs['supply_left'] + 8 * pending(obs, state, 106)
    first = obs['supply_cap'] <= 12 and count(obs, state, 104) >= 10
    needed = max(0, int((headroom - prospective + 7) // 8))
    if first and pending(obs, state, 106) == 0:
        needed = max(needed, 1)
    if count(obs, state, 104) < 10 and obs['supply_left'] >= 2:
        needed = 0
    for packet in range(needed):
        if obs['supply_cap'] + 8 * pending(obs, state, 106) >= 200:
            break
        if not produce(obs, state, out, 106, True):
            if units(obs, 151) and obs['supply_cap'] < 200:
                reserve_item(state, 'supply', 100, 0)
            break


def manage_queens(obs, state, out):
    deficit = max(0, int(state['queen_target'] - count(obs, state, 126)))
    for queen in range(deficit):
        if not produce(obs, state, out, 126, True):
            if tech(obs, 89) and count(obs, state, 126) == 0:
                reserve_item(state, 'first_queen', production_cost(obs, 126)[0], 0)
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
    n = count(obs, state, 104)
    living = len(units(obs, 104))
    if not planned_structure_count(obs, state, 89) and living >= (10 if state['early_pressure'] else 14):
        if not ensure_building(obs, state, out, 89, 1, True):
            reserve_item(state, 'pool', 200, 0)
    if tech(obs, 89):
        manage_queens(obs, state, out)
    if state['natural_wait'] is not None and state['usable_bases'] < 2 and not state['early_pressure']:
        status = manage_expansion(obs, state, out, True)
        state['task_outcomes']['natural'] = status
        if status == 'waiting_resources' and state['now'] - state['natural_wait'] < 20:
            reserve_item(state, 'natural', 300, 0)
    manage_gas(obs, state, out)
    if tech(obs, 89) and (units(obs, 88) and n >= 18 or state['early_pressure'] and n >= 16):
        ensure_building(obs, state, out, 97, 1, False)
    ling_goal = 12 if state['early_pressure'] and count(obs, state, 110) < 4 else 6
    if tech(obs, 89) and count(obs, state, 110) < 4 and count(obs, state, 105) < ling_goal:
        for larva in units(obs, 151):
            if count(obs, state, 105) >= ling_goal or not produce(obs, state, out, 105, True):
                break
    if tech(obs, 97) and count(obs, state, 110) < 4:
        for larva in units(obs, 151):
            if count(obs, state, 110) >= 4 or not produce(obs, state, out, 110, True):
                break


def defensive_structures(obs, state, out):
    if not tech(obs, 89):
        return
    for base in state['bases']:
        ground = [e for e in nearby(obs['enemy_units'], base, 25) if not e['is_flying'] and weight(e) > 0]
        air = [e for e in nearby(obs['enemy_units'], base, 25) if e['is_flying'] and weight(e) > 0]
        for typ in [98, 99]:
            wanted = 1 if (bool(ground) if typ == 98 else (state['air'] or state['stealth_points'] or state['now'] >= 300 and not state['tech_seen']) and len(base['patches']) > 2) else 0
            if typ == 99 and air and state['mutalisks'] >= 6:
                wanted = 2
            if typ == 98 and ground and not force_assessment(nearby(ready(obs, list(MOBILE) + [126, 98]), base, 12), ground)['favorable']:
                wanted = 2 if len([b for b in state['bases'] if any(distance2(e, b) < 625 for e in ground)]) >= 2 or nearby(ready(obs, [98]), base, 12) else 1
            existing = len(nearby(units(obs, typ), base, 12))
            requests = sum(r['type'] == typ and distance2(r['point'], base) <= 144 and r['status'] in ['submitted', 'ordered', 'placeholder_or_pending'] for r in state['builds'].values())
            if existing + requests >= wanted:
                continue
            loc = toward(obs, base, center(ground + air, obs['map']['center']), 7 if typ == 98 else 3, 3 if typ == 98 else 5)
            key = 'static_' + str(base['tag']) + '_' + str(typ) + '_' + str(existing)
            build_structure(obs, state, out, typ, loc, key, 'near', None, True)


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
    if tech(obs, 91) and hydras < hydra_floor:
        return 107
    if state['heavy_air'] and tech(obs, 92):
        goal = max(6, min(14, 2 * state['broodlords'] + 4))
        if corruptors < 6 or corruptors < goal and state['larva_cycle'] % 2 == 0:
            return 112
    if not tech(obs, 91):
        return 110
    shares = {'default': [0.60, 0.30, 0.10], 'ranged': [0.60, 0.25, 0.15], 'swarm': [0.75, 0.15, 0.10], 'air': [0.35, 0.60, 0.05]}[state['composition']]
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


def army_production(obs, state, out):
    larvae = units(obs, 151)
    if scout_replacement_due(obs, state):
        produce(obs, state, out, 105, False)
    for larva in larvae:
        if not available_actor(state, larva):
            continue
        workers = count(obs, state, 104)
        typ = next_army_type(obs, state)
        worker_turns = 3 if state['economic'] and not state['pressure'] and workers < 38 and count(obs, state, 110) >= 8 else 2
        worker_due = workers < state['worker_target'] and (not state['pressure'] or workers < 12 and state['larva_cycle'] % 2 == 0)
        if worker_due and (typ is None or state['larva_cycle'] % (worker_turns + 1) < worker_turns or workers < 10):
            if produce(obs, state, out, 104, False):
                state['larva_cycle'] += 1
                continue
        if typ is not None and produce(obs, state, out, typ, False):
            state['larva_cycle'] += 1
        elif typ in [107, 688, 112] and count(obs, state, 110) < 24 and produce(obs, state, out, 110, False):
            state['larva_cycle'] += 1
        elif worker_due and produce(obs, state, out, 104, False):
            state['larva_cycle'] += 1


def next_technology(obs, state):
    workers = count(obs, state, 104)
    roaches = count(obs, state, 110)
    hydras = count(obs, state, 107)
    if not tech(obs, 97):
        return None
    can_lair = workers >= 24 and roaches >= 4 and (state['usable_bases'] >= 2 or state['capacity'] >= 24)
    if state['air'] and workers >= 18 and roaches >= 6:
        can_lair = True
    if not tech(obs, 100) and count(obs, state, 100) + count(obs, state, 101) == 0 and can_lair and state['home_quiet'] >= 15:
        return {'kind': 'train', 'type': 100, 'cost': production_cost(obs, 100)}
    if tech(obs, 100) and not planned_structure_count(obs, state, 91) and (roaches >= 8 or state['air']):
        return {'kind': 'build', 'type': 91, 'cost': production_cost(obs, 91)}
    if tech(obs, 100) and count(obs, state, 129) < (2 if combat_supply(ready(obs, MOBILE)) >= 80 or state['stealth_points'] and state['pressure'] else 1):
        return {'kind': 'train', 'type': 129, 'cost': production_cost(obs, 129)}
    if state['heavy_air'] and hydras >= 6 and tech(obs, 100) and not planned_structure_count(obs, state, 92):
        return {'kind': 'build', 'type': 92, 'cost': production_cost(obs, 92)}
    if workers >= 24 and roaches >= 4 and not planned_structure_count(obs, state, 90):
        return {'kind': 'build', 'type': 90, 'cost': production_cost(obs, 90)}
    if workers >= 44 and len(operating_extractors(obs, state)) >= 4 and combat_supply(ready(obs, MOBILE)) >= 40 and planned_structure_count(obs, state, 90) < 2:
        return {'kind': 'build', 'type': 90, 'cost': production_cost(obs, 90), 'desired': 2}
    hive_economy = workers >= 60 and state['usable_bases'] >= 3 and combat_supply(ready(obs, MOBILE)) >= 80 and state['home_quiet'] >= 20
    if hive_economy and not tech(obs, 101):
        typ = 94 if not planned_structure_count(obs, state, 94) else 101 if tech(obs, 94) and not count(obs, state, 101) else None
        if typ and obs['minerals'] >= production_cost(obs, typ)[0] + 300 and obs['vespene'] >= production_cost(obs, typ)[1] + 100:
            return {'kind': 'build' if typ == 94 else 'train', 'type': typ, 'cost': production_cost(obs, typ)}
    return None


def research_eligible(obs, state, row):
    upgrade, producer, ability, minerals, gas, prior, prerequisite = row
    if upgrade in obs['upgrades'] or prior and prior not in obs['upgrades'] or not tech(obs, prerequisite):
        return False
    if any(has_order(u, ability) for u in obs['own_units']) or any(r.get('upgrade') == upgrade for r in state['requests'].values()):
        return False
    if upgrade in [2, 59] and count(obs, state, 110) < 8:
        return False
    if upgrade in [134, 135] and count(obs, state, 107) < 6:
        return False
    if upgrade == 59 and (2 not in obs['upgrades'] or not tech(obs, 91) or count(obs, state, 107) < 4):
        return False
    if upgrade == 2 and state['air'] and count(obs, state, 107) < 6:
        return False
    if upgrade in [56, 60, 57, 61, 58] and (count(obs, state, 104) < 44 or len(operating_extractors(obs, state)) < 4 or combat_supply(ready(obs, MOBILE)) < 40):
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
        if done:
            release_reservation(state)
            state.pop('tech_reservation', None)
    if state['pressure'] or state['critical_replacement'] or state['recovery']:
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
        elif not item:
            reserve_item(state, 'upgrade_' + str(upgrade), minerals, gas)
            break


def recovery_actions(obs, state, out):
    if not units(obs, 104) and units(obs, 151) and not state['home_force']['air']:
        produce(obs, state, out, 104, True)
    if not operational_townhalls(obs, state) and units(obs, 104) and not resource_base_in_flight(obs, state):
        status = manage_expansion(obs, state, out, True)
        if status in ['waiting_discovery', 'waiting_builder'] and safe(state, obs['map']['start'], 25):
            build_structure(obs, state, out, 86, obs['map']['start'], 'restart', 'near', None, True)
    for rec in state['builds'].values():
        if rec.get('stalled') and state['now'] - rec['at'] >= 12:
            worker = own_unit(obs, rec['worker'])
            if worker and has_order(worker, creation(obs, rec['type'])):
                command(obs, state, out, worker, 'move', safe_home_point(obs, state, worker), True)
                rec['status'] = 'cancelling_stale_order'
    for u in obs['own_units']:
        if u['unit_type'] not in BUILDINGS or u['unit_type'] in TOWNS or u['build_progress'] >= 1 or health(u) >= 0.25:
            continue
        if u['unit_type'] == 89 and u['build_progress'] > 0.8:
            continue
        enemies = [e for e in nearby(obs['enemy_units'], u, 8) if weight(e) > 0]
        ratio = force_assessment(nearby(ready(obs, list(MOBILE) + [126]), u, 12), enemies)
        if enemies and min(ratio['ground_ratio'], ratio['air_ratio']) < 0.7:
            cast_ability(obs, state, out, u, 314, None, 0, 999999, 'cancel_' + str(u['tag']))


def macro_hatchery_due(obs, state):
    if count(obs, state, 104) < 44 or state['mining_bases'] < 2 or obs['minerals'] < 700 or state['critical_replacement']:
        return False
    if sum(r['duration'] for r in state['starved_samples']) < 12 or state['ledger']['supply'] < 4:
        return False
    bases = operational_townhalls(obs, state)
    if not all(state['inject_locks'].get(str(b['tag']), 0) > state['now'] for b in bases):
        return False
    return not any(r.get('macro') and (r['status'] in ['submitted', 'ordered', 'placeholder_or_pending', 'foundation'] or state['now'] - r.get('completed_at', -999) < 60) for r in state['builds'].values())


def macro_actions(obs, state):
    out = []
    manage_supply(obs, state, out)
    recovery_actions(obs, state, out)
    execute_opening(obs, state, out)
    defensive_structures(obs, state, out)
    if state['replacement'] and not state['early_pressure']:
        outcome = manage_expansion(obs, state, out, True)
        state['task_outcomes']['replacement'] = outcome
        if outcome == 'waiting_resources' and state['critical_replacement']:
            reserve_item(state, 'critical_minerals', 300, 0)
    item = next_technology(obs, state)
    if item and state['ledger']['reservation'] is None and not state['critical_replacement']:
        reservation = state.get('tech_reservation')
        name = 'tech_' + str(item['type'])
        if not reservation or reservation['name'] != name:
            reservation = {'name': name, 'at': state['now'], 'released_until': 0}
            state['tech_reservation'] = reservation
        if state['now'] - reservation['at'] >= 20:
            reservation.update(at=state['now'] + 5, released_until=state['now'] + 5)
        if state['now'] >= reservation['released_until']:
            reserve_item(state, name, item['cost'][0], item['cost'][1])
    if not item and state['ledger']['reservation'] is None and not state['pressure'] and not state['critical_replacement'] and not state['recovery']:
        eligible_upgrades = [r for r in UPGRADES if research_eligible(obs, state, r)]
        if eligible_upgrades:
            r = eligible_upgrades[0]
            reserve_item(state, 'upgrade_' + str(r[0]), r[3], r[4])
    army_production(obs, state, out)
    tech_and_research(obs, state, out, item)
    discretionary = (count(obs, state, 104) >= 34 and count(obs, state, 110) >= 8
        and (count(obs, state, 107) >= 4 or tech(obs, 100) and count(obs, state, 91) > 0)
        and state['home_quiet'] >= 20 and state['usable_bases'] < (4 if state['phase'] in ['late_game', 'end_game'] else 3))
    if discretionary and not state['replacement']:
        state['task_outcomes']['growth_base'] = manage_expansion(obs, state, out, False)
    if macro_hatchery_due(obs, state):
        bases = operational_townhalls(obs, state)
        if bases:
            loc = home_placement(obs, state, bases[0], 86, 0)
            key = 'macro_hatch_' + str(len(operational_townhalls(obs, state)))
            if build_structure(obs, state, out, 86, loc, key, 'near', None, False) == 'submitted':
                state['builds'][key]['macro'] = True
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
    for x in range(10, obs['map']['width'], 20):
        for y in range(10, obs['map']['height'], 20):
            candidates.append({'id': 'grid_' + str(x) + '_' + str(y), 'point': point(obs, x, y), 'origin': 'public_grid'})
    enemy = obs['map']['enemy_starts'][0] if obs['map']['enemy_starts'] else obs['map']['center']
    candidates.sort(key=lambda c: (state['searched'].get(c['id'], {}).get('at', -999),
                                   c['origin'] == 'public_grid', distance2(c['point'], enemy), c['id']))
    return candidates


def scout_schedule(obs, state):
    start = obs['map']['start']
    middle = obs['map']['center']
    if not any(t['purpose'] == 'local_discovery' for t in state['tasks'].values()):
        points = [toward(obs, start, middle, 18, 0), toward(obs, start, middle, 18, 14),
                  toward(obs, start, middle, 18, -14), toward(obs, start, middle, 30, 14), toward(obs, start, middle, 30, -14)]
        add_scout_task(state, 'local_discovery', points, 3, 'flying')
    request = state['route_request']
    if request:
        purpose = request['purpose'] + '_' + str(round(request['point']['x'], 1)) + '_' + str(round(request['point']['y'], 1))
        add_scout_task(state, purpose, [request['point']], 1, 'either')
    discovered = any(len(c['patches']) >= 5 and not cluster_served(state, c) and state['now'] - c['visited'] <= 30 for c in state['clusters'])
    local_done = any(t['purpose'] == 'local_discovery' and t['status'] == 'reached' for t in state['tasks'].values())
    if local_done or discovered or state['now'] >= 180:
        side = -1 if len(state['scout_failures']) % 2 else 1
        route = enemy_route(obs, side)
        add_scout_task(state, 'enemy_tech', route, 2 if state['now'] >= 180 and not state['tech_seen'] else 4, 'flying')
        add_scout_task(state, 'enemy_ground', route, 4, 'ground')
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
    available = [u for u in ready(obs, [106, 105]) if not is_morphing(u, state)]
    ground = sorted([u for u in available if u['unit_type'] == 105], key=lambda u: (state['roles'].get(str(u['tag'])) != 'scout', u['tag']))
    ground = ground[:2] if len(ready(obs, [105])) >= 6 or count(obs, state, 110) >= 4 else []
    if state['home_quiet'] < 15:
        ground = [u for u in ground if state['roles'].get(str(u['tag'])) == 'scout' and not nearby(state['bases'], u, 25)]
    available = [u for u in available if u['unit_type'] == 106] + ground
    for task in active:
        existing = own_unit(obs, task.get('actor'))
        choices = [u for u in available if u['tag'] not in used and (task['family'] == 'either'
                   or task['family'] == 'flying' and u['is_flying'] or task['family'] == 'ground' and not u['is_flying'])]
        if existing and existing in choices:
            actor = existing
        else:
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
            task['status'] = 'suspended'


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
        arrival = 5 if actor['is_flying'] else 3
        if distance2(actor, destination) <= arrival * arrival:
            record_breadcrumb(state, actor, 'flying' if actor['is_flying'] else 'ground')
            task.update(arrival_at=now, anchor=position(actor), progress_at=now, stalls=0)
            if task['detour']:
                task['detour'] = None
            elif task['index'] + 1 < len(task['points']):
                task['index'] += 1
            else:
                task.update(status='reached', revisit_at=now + 45)
                if task['purpose'] in ['enemy_tech', 'enemy_ground'] and not state['tech_seen']:
                    state['scout_failures'].append({'at': now, 'task': task['id'], 'reason': 'route_completed_no_tech_seen'})
        elif task['anchor'] is None or distance2(actor, task['anchor']) >= 1:
            task.update(anchor=position(actor), progress_at=now)
    state['scout_losses'] = [t for t in state['scout_losses'] if now - t <= 60]


def scout_actions(obs, state):
    out = []
    for task in sorted(state['tasks'].values(), key=lambda t: (t['priority'], t['id'])):
        if task['status'] != 'traveling':
            continue
        actor = own_unit(obs, task['actor'])
        if not actor or not available_actor(state, actor):
            continue
        enemies = [e for e in nearby(obs['enemy_units'], actor, 10) if can_hit(e, actor)]
        if enemies or health(actor) < 0.6:
            danger = nearest(enemies, actor)
            destination = toward(obs, actor, danger, -8, 0) if danger else safe_home_point(obs, state, actor)
            command(obs, state, out, actor, 'move', destination, True)
            task.update(status='blocked', backoff_until=state['now'] + 30, revisit_at=state['now'] + 45)
            state['scout_failures'].append({'at': state['now'], 'task': task['id'], 'reason': 'visible_danger_or_low_hp'})
            # The blocked task retains its own route/index. An alternate edge
            # is a new task, never a reinterpretation of that saved index.
            add_scout_task(state, task['purpose'] + '_alternate', enemy_route(obs, -1 if actor['tag'] % 2 else 1), task['priority'] + 1, task['family'])
            continue
        destination = task['detour'] or task['points'][task['index']]
        if state['now'] - task['progress_at'] >= 8 and distance2(actor, destination) > 36:
            task['stalls'] += 1
            if task['stalls'] > 2:
                task.update(status='blocked', backoff_until=state['now'] + 45, revisit_at=state['now'] + 45)
                state['scout_failures'].append({'at': state['now'], 'task': task['id'], 'reason': 'no_position_progress'})
                continue
            task.update(detour=toward(obs, actor, destination, 0, 6 if task['stalls'] == 1 else -6), progress_at=state['now'])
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
            delay = 10 if failures >= 3 else 5
            if rec['ability'] == 2338:
                delay = 2 if failures == 1 else 8
            if rec['ability'] == 1694:
                delay = 30 if failures >= 2 else 10
            if rec['ability'] == 314:
                delay = 999999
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
        visitors = nearby(obs['own_units'], current['point'], 6)
        if visitors and not seen_buildings:
            current.setdefault('absence_since', now)
            if now - current['absence_since'] >= 5:
                state['searched'][current['id']] = {'at': now, 'reason': 'visited_repeated_absence_not_global_elimination'}
                rotate = True
        else:
            current.pop('absence_since', None)
        if not rotate:
            return
        state['searched'][current['id']] = {'at': now, 'reason': 'rotate' if seen_buildings else 'searched'}
    memories = [e for e in state['enemy_buildings'].values() if now - state['searched'].get('building_' + str(e['tag']), {}).get('at', -999) >= 45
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
                  if now - state['searched'].get('public_' + str(i), {}).get('at', -999) >= 45]
        candidates = public or search_candidates(obs, state)
        if candidates:
            chosen = candidates[0]
            state['objective'] = {'id': chosen['id'], 'point': chosen['point'], 'origin': chosen['origin'], 'selected_at': now}
        else:
            state['objective'] = {'id': 'public_center', 'point': position(obs['map']['center']), 'origin': 'public', 'selected_at': now}
    state['waypoint'] = None
    state['objective_staged'] = False
    state['waypoint_reached_at'] = None
    state['hold_since'] = None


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
        for radius in [8, 10, 12]:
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
    return [u for u in ready(obs, MOBILE) if state['roles'].get(str(u['tag'])) in ['main', 'reinforcement']
            and str(u['tag']) not in state['injured'] and not is_morphing(u, state) and health(u) >= 0.7]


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
    ground_cover = sum(u['unit_type'] == 105 for u in home) >= 4 or sum(u['unit_type'] == 110 for u in home) >= 2
    anti_air = bool(local_queens) and (not state['air'] or len(ready(obs, [99])) >= max(1, state['usable_bases']) or sum(u['unit_type'] == 107 for u in home) >= 4)
    return bool(local_queens) and ground_cover and anti_air


def launch_readiness(obs, state, core):
    supply = combat_supply(core)
    roaches = sum(u['unit_type'] == 110 for u in core)
    hydras = sum(u['unit_type'] == 107 for u in core)
    mean_hp = sum(health(u) for u in core) / max(1, len(core))
    cohesion = combat_supply(nearby(core, state['rally'], 12)) / max(1, supply)
    common = supply >= 24 and roaches >= 12 and mean_hp >= 0.8 and state['home_quiet'] >= 15 and home_cover(obs, state)
    if state['air'] and hydras < 6:
        common = False
    objective = state['objective']['point']
    hazardous = any(distance2(p, objective) <= 625 or any(distance2(p, u) <= 400 for u in core) for p in state['stealth_points'])
    detectors = [u for u in ready(obs, [129]) if distance2(u, center(core, state['rally'])) <= 225]
    if hazardous and not detectors:
        common = False
    state['launch_metrics'] = {'supply': supply, 'roaches': roaches, 'hydras': hydras, 'health': mean_hp,
                              'cohesion': cohesion, 'home_cover': home_cover(obs, state), 'hazard': hazardous}
    if common:
        if state['ready_since'] is None:
            state['ready_since'] = state['now']
    else:
        state['ready_since'] = None
    assault = common and supply >= 44 and hydras >= (8 if state['air'] else 6) and cohesion >= 0.8
    trigger = bool(state['scout_failures']) or state['now'] >= 360 or state['ready_since'] is not None and state['now'] - state['ready_since'] >= 30
    recon = common and cohesion >= 0.7 and trigger
    return 'assault' if assault else 'recon' if recon else None


def encounter_enemies(obs, state, loc):
    visible = nearby(obs['enemy_units'], loc, 14)
    tags = [e['tag'] for e in visible]
    recent = [e for e in list(state['enemy_mobile'].values()) + list(state['enemy_buildings'].values())
              if state['now'] - e['seen'] <= 10 and e['tag'] not in tags and distance2(e, loc) <= 196]
    return visible + recent


def enter_mode(state, mode, reason):
    if state['mode'] != mode:
        state.update(mode=mode, mode_at=state['now'], hold_since=None, bad_ratio_since=None)
    state['reason'] = reason


def begin_retreat(obs, state, reason, air):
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
    enter_mode(state, 'retreat', reason)


def record_offensive_progress(obs, state, core):
    if not core:
        return
    loc = center(core, obs['map']['start'])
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
    if safe(state, loc, 14):
        if not state['safe_army_points'] or distance2(loc, state['safe_army_points'][-1]) >= 36:
            state['safe_army_points'].append({'x': loc['x'], 'y': loc['y'], 'at': state['now']})


def select_army_mode(obs, state):
    now = state['now']
    core = [u for u in ready(obs, MOBILE) if u['tag'] in state['core'] and not is_morphing(u, state)]
    loc = center(core, state['rally'])
    air_only_home = state['home_force']['air'] > 0 and state['home_force']['ground'] == 0
    if state['home_recall'] and not air_only_home:
        enter_mode(state, 'defend', 'home_relevant_defense_shortfall')
        return
    if state['mode'] == 'defend':
        if state['home_quiet'] < 15:
            return
        enter_mode(state, 'regroup', 'home_quiet_again')
    if state['mode'] in ['assemble', 'regroup']:
        core = dense_core(obs, state)
        kind = launch_readiness(obs, state, core)
        if state['mode'] == 'regroup':
            coherent = combat_supply(nearby(core, center(core, state['rally']), 12)) >= 0.7 * max(1, combat_supply(core))
            if coherent:
                if state['regroup_coherent_since'] is None:
                    state['regroup_coherent_since'] = now
            else:
                state['regroup_coherent_since'] = None
            if now - state['mode_at'] < 10 or state['regroup_coherent_since'] is None or now - state['regroup_coherent_since'] < 5:
                kind = None
        if kind and now >= state['rebuild_until']:
            state['core'] = [u['tag'] for u in core]
            for u in core:
                state['roles'][str(u['tag'])] = 'main'
            state['launch_kind'] = kind
            state['offense']['launches'] += 1
            state['offense']['last_effect'] = now
            state.update(waypoint=None, advance_anchor=center(core, state['rally']), advance_at=now, core_samples=[])
            enter_mode(state, 'advance' if kind == 'assault' else 'recon', 'healthy_core_' + kind)
        else:
            state['reason'] = 'launch_floor_health_cohesion_or_home_cover'
        return
    if state['mode'] == 'retreat':
        destination = state.get('retreat_point', state['rally'])
        if not core or distance2(loc, destination) <= 144 or now - state['mode_at'] >= 20:
            state['rally'] = destination
            state['rally_version'] += 1
            state['regroup_coherent_since'] = None
            enter_mode(state, 'regroup', 'retreat_complete_or_timeout')
        return
    if not core:
        enter_mode(state, 'regroup', 'core_lost')
        return
    record_offensive_progress(obs, state, core)
    coherent_supply = combat_supply(nearby(core, loc, 12))
    spread = max([distance2(u, loc) for u in core] + [0]) > 225
    if coherent_supply < 0.65 * max(1, combat_supply(core)) or spread:
        if state.get('cohesion_hold_at') is None:
            state['cohesion_hold_at'] = now
            state['cohesion_hold_point'] = position(loc)
        if now - state['cohesion_hold_at'] < 8:
            state['reason'] = 'bounded_cohesion_hold'
            return
        anchor = max(core, key=lambda u: combat_supply(nearby(core, u, 12)))
        subset = nearby(core, anchor, 12)
        if combat_supply(subset) >= 24 and sum(u['unit_type'] == 110 for u in subset) >= 12:
            state['core'] = [u['tag'] for u in subset]
            for u in core:
                if u['tag'] not in state['core']:
                    state['roles'][str(u['tag'])] = 'reinforcement'
            core = subset
            loc = center(core, loc)
        else:
            begin_retreat(obs, state, 'core_cannot_regather_floor', False)
            return
    else:
        state['cohesion_hold_at'] = None
    samples = [s for s in state['core_samples'] if now - s['at'] <= 5]
    previous_supply = max([s['supply'] for s in samples] + [combat_supply(core)])
    samples.append({'at': now, 'supply': combat_supply(core)})
    state['core_samples'] = samples
    enemies = encounter_enemies(obs, state, loc)
    local_allies = nearby(ready(obs, list(MOBILE) + [126, 98, 99]), loc, 12)
    assessment = force_assessment(local_allies, enemies)
    state['encounter'] = assessment
    mean_hp = sum(health(u) for u in core) / max(1, len(core))
    detectors = nearby(ready(obs, [129]), loc, 10)
    stealth = any(distance2(p, loc) <= 225 for p in state['stealth_points']) and not detectors
    if assessment['air'] > 0 and assessment['own_air'] <= 0 or mean_hp < 0.5 or combat_supply(core) <= 0.8 * previous_supply or stealth:
        begin_retreat(obs, state, 'unanswerable_air_health_loss_or_detection', assessment['air'] > 0)
        return
    ratio = min(assessment['ground_ratio'], assessment['air_ratio'])
    if ratio < 0.85:
        if state['bad_ratio_since'] is None:
            state['bad_ratio_since'] = now
        if now - state['bad_ratio_since'] >= 2:
            begin_retreat(obs, state, 'unfavorable_encounter', assessment['air'] > 0)
            return
    else:
        state['bad_ratio_since'] = None
    threats = assessment['ground'] > 0 or assessment['air'] > 0
    if threats and assessment['favorable']:
        enter_mode(state, 'engage', 'local_relevant_advantage')
    elif threats:
        if state['hold_since'] is None:
            state['hold_since'] = now
        state['reason'] = 'bounded_encounter_hold'
        if now - state['hold_since'] >= 8:
            begin_retreat(obs, state, 'no_favorable_encounter_after_hold', assessment['air'] > 0)
    else:
        enter_mode(state, 'advance' if state['launch_kind'] == 'assault' else 'recon', 'local_threat_clear')
    if now - state['offense']['last_effect'] >= 30 and distance2(loc, state['objective']['point']) <= 400:
        select_objective(obs, state, True)
        state['offense']['last_effect'] = now
        state['reason'] = 'rotate_after_no_effect'


def waypoint_arrival_fraction(state, core, waypoint):
    # Rear ranks deliberately stand outside the old central radius-six test.
    # Measure physical arrival at slots assigned to this waypoint, weighted
    # by combat supply. Stale slots and distant stragglers do not qualify.
    arrived = []
    for unit in core:
        key = str(unit['tag'])
        slot = state['slots'].get(key)
        goal = objective_key(waypoint) + '_' + state['roles'].get(key, 'main')
        if slot and slot['goal'] == goal and distance2(unit, slot['point']) <= 9:
            arrived.append(unit)
    return combat_supply(arrived) / max(1, combat_supply(core))


def movement_destination(obs, state, core):
    loc = center(core, state['rally'])
    if state['mode'] == 'retreat':
        return state.get('retreat_point', state['rally'])
    if state['mode'] == 'defend':
        return state['home_point']
    if state['mode'] in ['assemble', 'regroup']:
        return state['rally']
    objective = state['objective']['point']
    if state['reason'] == 'bounded_cohesion_hold':
        return state['cohesion_hold_point']
    if state['hold_since'] is not None and state['reason'] == 'bounded_encounter_hold':
        enemies = [e for e in nearby(obs['enemy_units'], loc, 14) if weight(e) > 0]
        return toward(obs, loc, center(enemies, objective), -6, 0)
    waypoint = state['waypoint']
    if waypoint is None:
        waypoint = toward(obs, loc, objective, min(12, square_root(distance2(loc, objective))), 0)
        state.update(waypoint=waypoint, waypoint_at=state['now'], waypoint_reached_at=None,
                     advance_anchor=position(loc), advance_at=state['now'])
    reached = waypoint_arrival_fraction(state, core, waypoint) >= 0.65
    if reached:
        if state.get('waypoint_reached_at') is None:
            state['waypoint_reached_at'] = state['now']
        if state['now'] - state['waypoint_reached_at'] >= (8 if distance2(loc, objective) <= 324 and not state.get('objective_staged') else 5):
            state['objective_staged'] = distance2(loc, objective) <= 324
            waypoint = toward(obs, loc, objective, min(12, square_root(distance2(loc, objective))), 0)
            state.update(waypoint=waypoint, waypoint_at=state['now'], waypoint_reached_at=None,
                         advance_anchor=position(loc), advance_at=state['now'])
    else:
        state['waypoint_reached_at'] = None
    if distance2(loc, state['advance_anchor']) >= 1:
        state.update(advance_anchor=position(loc), advance_at=state['now'])
        state['offense']['last_effect'] = state['now']
    elif not reached and state['now'] - state['advance_at'] >= 12:
        state['advance_stalls'] += 1
        if state['advance_stalls'] % 2:
            waypoint = toward(obs, loc, objective, 6, 6)
            state['waypoint'] = waypoint
        else:
            select_objective(obs, state, True)
            waypoint = toward(obs, loc, state['objective']['point'], 10, -6)
            state['waypoint'] = waypoint
        state['advance_at'] = state['now']
        state['waypoint_reached_at'] = None
        state['reason'] = 'observed_march_stall_alternate'
    return waypoint


def formation_slot(obs, state, unit, destination):
    key = str(unit['tag'])
    stored = state['slots'].get(key)
    role = state['roles'].get(key, 'main')
    goal = objective_key(destination) + '_' + role
    if stored and stored['goal'] == goal:
        return stored['point']
    occupied = [v['index'] for k, v in state['slots'].items() if k != key and v['goal'] == goal]
    slot_index = 0
    for candidate in range(len(occupied) + 1):
        if candidate not in occupied:
            slot_index = candidate
            break
    objective = state['objective']['point'] if state['objective'] else obs['map']['center']
    lateral = (slot_index % 7 - 3) * 2.2
    rank = slot_index // 7
    forward = 2.5 if unit['unit_type'] == 110 else -2 if unit['unit_type'] in [107, 688] else 0
    if unit['unit_type'] == 129:
        forward = -4
    slot = toward(obs, destination, objective, forward - rank * 2.2, lateral)
    state['slots'][key] = {'goal': goal, 'point': slot, 'index': slot_index}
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
    threshold = 0.35 if unit['unit_type'] == 110 else 0.45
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
    enemies = [e for e in nearby(obs['enemy_units'], unit, 9) if can_hit(e, unit)]
    if enemies:
        command(obs, state, out, unit, 'move', toward(obs, unit, nearest(enemies, unit), -8, 0), True)
    else:
        goal = toward(obs, core_center, state['objective']['point'], -4, 0)
        command(obs, state, out, unit, 'move', goal, False)


def choose_weapon_target(obs, state, unit, enemies, packets):
    candidates = [e for e in nearby(enemies, unit, 10) if can_hit(unit, e)]
    if unit['unit_type'] == 112:
        allies = nearby(ready(obs, [107, 126, 112]), unit, 12)
        enemies_air = [e for e in nearby(obs['enemy_units'], unit, 14) if e['unit_type'] in AIR_WEAPONS]
        if sum(weight(e) for e in enemies_air) > sum(weight(a) for a in allies) / 1.2:
            return None
    candidates.sort(key=lambda e: (weight(e) <= 0, e['unit_type'] not in [107, 126, 114],
                                   e['unit_type'] not in WORKERS, not e['is_structure'], distance2(unit, e), e['tag']))
    for e in candidates:
        if e['unit_type'] in [107, 126] and any(weight(d) > 0 and d['tag'] != e['tag'] and distance2(unit, d) + 4 < distance2(unit, e) for d in candidates):
            continue
        packet = {110: 3, 107: 2, 688: 1}.get(unit['unit_type'], 4)
        if e['health'] > 100:
            packet *= 2
        key = str(e['tag']) + '_' + str(unit['unit_type'])
        if not e['is_structure'] and e['health'] <= 250 and packets.get(key, 0) >= packet:
            continue
        packets[key] = packets.get(key, 0) + 1
        return e
    return None


def ling_surround(obs, state, out, unit, enemies, core_center):
    if state['roles'].get(str(unit['tag'])) != 'home':
        return False
    ground = [e for e in nearby(enemies, unit, 10) if not e['is_flying'] and weight(e) > 0]
    if not ground or len(ground) > 6 or any(e['unit_type'] == 9 for e in nearby(enemies, unit, 8)):
        return False
    if state['mode'] not in ['engage', 'defend'] or distance2(unit, core_center) > 225:
        return False
    enemy = nearest(ground, unit)
    key = str(unit['tag'])
    flank = state.setdefault('ling_flanks', {}).get(key)
    if not flank or flank['enemy'] != enemy['tag']:
        flank = {'enemy': enemy['tag'], 'point': toward(obs, enemy, core_center, 0, 3 if unit['tag'] % 2 else -3), 'at': state['now']}
        state['ling_flanks'][key] = flank
    if distance2(unit, flank['point']) <= 9 or state['now'] - flank['at'] >= 8:
        return command(obs, state, out, unit, 'attack', target(enemy), False)
    return command(obs, state, out, unit, 'move', flank['point'], False)


def raid_actions(obs, state, out):
    raid = state['raid']
    army = main_eligible(obs, state)
    if raid is None and state['now'] >= state['raid_after'] and combat_supply(army) >= 70 and not state['home_recall']:
        targets = [e for e in state['enemy_buildings'].values() if e['unit_type'] in TOWNS and state['now'] - e['seen'] <= 30
                   and state['objective'] and distance2(e, state['objective']['point']) > 625
                   and sum(weight(d) for d in state['enemy_mobile'].values() if state['now'] - d['seen'] <= 30 and distance2(d, e) <= 400) < 4]
        members = [u for u in army if u['unit_type'] == 110 and health(u) >= 0.8 and u['tag'] not in state['core']]
        if targets and len(members) >= 6 and combat_supply(army) - 12 >= 54:
            state['raid'] = {'tags': [u['tag'] for u in members[:6]], 'point': position(targets[0]), 'at': state['now']}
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
    score = force_assessment(members, enemies)
    retreat = (len(fighters) >= 2 or any(e['unit_type'] in [9, 503, 502] for e in fighters)) and min(score['ground_ratio'], score['air_ratio']) < 1.6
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


def reinforcement_actions(obs, state, out, core, destination):
    core_center = center(core, state['rally'])
    reinforcements = [u for u in ready(obs, MOBILE) if state['roles'].get(str(u['tag'])) == 'reinforcement'
                      and str(u['tag']) not in state['injured'] and not is_morphing(u, state)]
    arriving = nearby(reinforcements, core_center, 12)
    for u in arriving:
        state['core'].append(u['tag'])
        state['roles'][str(u['tag'])] = 'main'
    distant = [u for u in reinforcements if u['tag'] not in [a['tag'] for a in arriving]]
    cohort = [u for u in distant if u['tag'] in state['reinforcement']]
    if not cohort and distant:
        anchor = max(distant, key=lambda u: combat_supply(nearby(distant, u, 12)))
        gathered = nearby(distant, anchor, 12)
        if combat_supply(gathered) >= 8:
            state['reinforcement'] = [u['tag'] for u in gathered]
            cohort = gathered
    route = state['safe_army_points']
    for u in distant:
        goal = state['rally']
        if u in cohort:
            forward_points = [p for p in route if distance2(p, core_center) < distance2(u, core_center) and distance2(p, u) >= 9]
            goal = position(nearest(forward_points, u)) if forward_points else toward(obs, u, core_center, min(12, square_root(distance2(u, core_center))), 0)
        command(obs, state, out, u, 'attack', goal, False)
    state['reinforcement'] = [u['tag'] for u in cohort]


def combat_actions(obs, state):
    out = []
    core = [u for u in ready(obs, MOBILE) if u['tag'] in state['core'] and not is_morphing(u, state)]
    core_center = center(core, state['rally'])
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
    if state['mode'] in ['recon', 'advance', 'engage']:
        reinforcement_actions(obs, state, out, core, destination)
    packets = {}
    for unit in ready(obs, list(MOBILE) + [129]):
        role = state['roles'].get(str(unit['tag']))
        if role in ['scout', 'raid', 'escort'] or not available_actor(state, unit) or is_morphing(unit, state):
            continue
        if unit['unit_type'] == 129:
            detector_control(obs, state, out, unit, core_center)
            continue
        if unit['tag'] in withdrawing:
            continue
        home_air_recall = state['home_recall'] and state['home_force']['air'] > 0 and unit['unit_type'] in [107, 112]
        if home_air_recall or role == 'home':
            home_enemies = [e for e in obs['enemy_units'] if e['tag'] in state['home_enemies'] and can_hit(unit, e)]
            if ling_surround(obs, state, out, unit, home_enemies, core_center):
                continue
            victim = choose_weapon_target(obs, state, unit, home_enemies, packets)
            goal = target(victim) if victim else state['home_point'] if state['pressure'] else state['rally']
            command(obs, state, out, unit, 'attack', goal, False)
            continue
        if role == 'reinforcement' and state['mode'] in ['recon', 'advance', 'engage']:
            continue
        enemies = nearby(obs['enemy_units'], unit, 10)
        if unit['unit_type'] == 688 and ravager_bile(obs, state, out, unit, enemies):
            continue
        if unit['unit_type'] == 105 and any(e['unit_type'] == 9 for e in nearby(enemies, unit, 8)):
            command(obs, state, out, unit, 'move', safe_home_point(obs, state, unit), True)
            continue
        if state['mode'] in ['retreat', 'regroup']:
            command(obs, state, out, unit, 'move', formation_slot(obs, state, unit, destination), state['mode'] == 'retreat')
            continue
        if state['reason'] == 'bounded_encounter_hold':
            command(obs, state, out, unit, 'move', destination, False)
            continue
        victim = choose_weapon_target(obs, state, unit, enemies, packets)
        if victim and (state['mode'] in ['engage', 'defend'] or weight(victim) == 0):
            if command(obs, state, out, unit, 'attack', target(victim), False) and victim['is_structure']:
                state['offense']['building_target_at'] = state['now']
                milestone(state, 'enemy_building_target_proposed', {'tag': victim['tag'], 'hp': victim['health']})
            continue
        kind = 'attack' if state['mode'] in ['recon', 'advance', 'engage', 'defend'] else 'move'
        goal = formation_slot(obs, state, unit, destination)
        command(obs, state, out, unit, kind, goal, False)
    return result(state, out)


CONDITIONS = {}
ACTIONS = {'observe_world': observe_world, 'choose_plan': choose_plan, 'macro_actions': macro_actions,
           'queen_actions': queen_actions, 'scout_actions': scout_actions,
           'harvest_actions': harvest_actions, 'combat_actions': combat_actions}
