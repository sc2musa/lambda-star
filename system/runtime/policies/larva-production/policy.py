"""The sole initial seed: mine, make 16 drones/pool/lings, attack at 8 lings.

No historical tactics, expansions, queens, injections, opponent identity or RNG.
All choices live here and may be replaced by reviewed LLM-generated code later.
"""
POLICY_API_VERSION = 1
DRONE = 104
ZERGLING = 105
OVERLORD = 106
LARVA = 151
SPAWNINGPOOL = 89
HATCHERY = 86
UNIT_TYPES = [104, 105, 106, 89, 86]


def initial_state():
    return {'attack_started': False, 'extra_hatch_observed': False,
            'extra_hatch_next_attempt_seconds': 0,
            'production_hatch_baseline_tags': [], 'production_hatch_observed': False,
            'production_hatch_next_attempt_seconds': 0}


def result(status, state, intents):
    return {'status': status, 'state': state, 'intents': intents}


def units(obs, unit_type):
    return [unit for unit in obs['own_units'] if unit['unit_type'] == unit_type]


def distance2(left, right):
    dx = left['x'] - right['x']
    dy = left['y'] - right['y']
    return dx * dx + dy * dy


def affordable(obs, unit_type):
    cost = obs['unit_data'][str(unit_type)]
    return (obs['minerals'] >= cost['minerals'] and obs['vespene'] >= cost['vespene']
            and obs['supply_left'] >= cost['supply'])


def pending(obs, unit_type):
    return obs['unit_data'][str(unit_type)]['pending']


def needs_supply(obs, state):
    return obs['supply_left'] <= 2 and pending(obs, OVERLORD) == 0 and len(units(obs, LARVA)) > 0


def needs_pool(obs, state):
    return (len(units(obs, DRONE)) >= 14 and len(units(obs, SPAWNINGPOOL)) == 0
            and pending(obs, SPAWNINGPOOL) == 0)


def needs_workers(obs, state):
    return len(units(obs, DRONE)) + pending(obs, DRONE) < 16 and len(units(obs, LARVA)) > 0


def can_make_lings(obs, state):
    return (any(pool['build_progress'] >= 1 for pool in units(obs, SPAWNINGPOOL))
            and len(units(obs, LARVA)) > 0)


def train_one(obs, state, unit_type):
    larvae = units(obs, LARVA)
    if not larvae or not affordable(obs, unit_type):
        return result('RUNNING', state, [])
    return result('SUCCESS', state, [{'kind': 'train', 'unit_tag': larvae[0]['tag'], 'unit_type': unit_type}])


def supply(obs, state):
    return train_one(obs, state, OVERLORD)


def workers(obs, state):
    return train_one(obs, state, DRONE)


def lings(obs, state):
    return train_one(obs, state, ZERGLING)


def pool(obs, state):
    if not affordable(obs, SPAWNINGPOOL):
        return result('RUNNING', state, [])
    start = obs['map']['start']
    center = obs['map']['center']
    dx = center['x'] - start['x']
    dy = center['y'] - start['y']
    scale = max(abs(dx), abs(dy), 1)
    point = {'kind': 'point', 'x': start['x'] + 5 * dx / scale, 'y': start['y'] + 5 * dy / scale}
    drones = units(obs, DRONE)
    worker = min(drones, key=lambda unit: (distance2(unit, point), unit['tag']))
    return result('SUCCESS', state, [{'kind': 'build', 'unit_tag': worker['tag'],
                                     'unit_type': SPAWNINGPOOL, 'target': point, 'placement': 'near'}])


def macro_hatch(obs, state):
    hatcheries = [unit for unit in units(obs, HATCHERY) if unit['is_structure']]
    confirmed_hatcheries = [unit for unit in hatcheries
                           if unit['tag'] > 0 and unit['build_progress'] > 0]
    if len(confirmed_hatcheries) >= 2:
        state['extra_hatch_observed'] = True
    if state['extra_hatch_observed']:
        return result('FAILURE', state, [])
    drones = units(obs, DRONE)
    if (not state['attack_started']
            or not any(pool['build_progress'] >= 1 for pool in units(obs, SPAWNINGPOOL))
            or len(drones) < 16
            or len(hatcheries) != 1 or hatcheries[0]['build_progress'] < 1
            or pending(obs, HATCHERY) != 0
            or obs['minerals'] < 500 or not affordable(obs, HATCHERY)
            or obs['game_seconds'] < state['extra_hatch_next_attempt_seconds']):
        return result('FAILURE', state, [])
    hatch_ability = obs['unit_data'][str(HATCHERY)]['creation_ability_id']
    pool_ability = obs['unit_data'][str(SPAWNINGPOOL)]['creation_ability_id']
    if any(order['ability_id'] == hatch_ability for drone in drones for order in drone['orders']):
        return result('FAILURE', state, [])
    builders = [drone for drone in drones if not drone['is_structure']
                and not any(order['ability_id'] in (pool_ability, hatch_ability)
                            for order in drone['orders'])]
    if not builders:
        return result('FAILURE', state, [])
    start = obs['map']['start']
    center = obs['map']['center']
    dx = center['x'] - start['x']
    dy = center['y'] - start['y']
    scale = max(abs(dx), abs(dy), 1)
    point = {'kind': 'point',
             'x': max(1, min(obs['map']['width'] - 1, start['x'] - 10 * dy / scale)),
             'y': max(1, min(obs['map']['height'] - 1, start['y'] + 10 * dx / scale))}
    worker = min(builders, key=lambda unit: (distance2(unit, point), unit['tag']))
    state['extra_hatch_next_attempt_seconds'] = obs['game_seconds'] + 5
    return result('SUCCESS', state, [{'kind': 'build', 'unit_tag': worker['tag'],
                                     'unit_type': HATCHERY, 'target': point, 'placement': 'near'}])


def observe_production_hatch(obs, state):
    baseline = state['production_hatch_baseline_tags']
    if baseline and any(unit['unit_type'] == HATCHERY and unit['is_structure']
                        and unit['tag'] > 0 and unit['build_progress'] > 0
                        and unit['tag'] not in baseline for unit in obs['own_units']):
        state['production_hatch_observed'] = True
    return result('SUCCESS', state, [])


def production_hatch(obs, state):
    hatcheries = [unit for unit in units(obs, HATCHERY) if unit['is_structure']]
    baseline = state['production_hatch_baseline_tags']
    if state['production_hatch_observed']:
        return result('FAILURE', state, [])
    drones = units(obs, DRONE)
    if (not state['attack_started']
            or not any(pool['build_progress'] >= 1 for pool in units(obs, SPAWNINGPOOL))
            or len(drones) < 16 or len(units(obs, LARVA)) > 0
            or len(hatcheries) != 2
            or any(hatch['tag'] <= 0 or hatch['build_progress'] < 1 for hatch in hatcheries)
            or hatcheries[0]['tag'] == hatcheries[1]['tag']
            or (baseline and any(hatch['tag'] not in baseline for hatch in hatcheries))
            or pending(obs, HATCHERY) != 0
            or obs['minerals'] < 500 or not affordable(obs, HATCHERY)
            or obs['game_seconds'] < state['production_hatch_next_attempt_seconds']):
        return result('FAILURE', state, [])
    hatch_ability = obs['unit_data'][str(HATCHERY)]['creation_ability_id']
    pool_ability = obs['unit_data'][str(SPAWNINGPOOL)]['creation_ability_id']
    if any(order['ability_id'] == hatch_ability for drone in drones for order in drone['orders']):
        return result('FAILURE', state, [])
    builders = [drone for drone in drones if not drone['is_structure']
                and not any(order['ability_id'] in (pool_ability, hatch_ability)
                            for order in drone['orders'])]
    if not builders:
        return result('FAILURE', state, [])
    start = obs['map']['start']
    center = obs['map']['center']
    dx = center['x'] - start['x']
    dy = center['y'] - start['y']
    scale = max(abs(dx), abs(dy), 1)
    point = {'kind': 'point',
             'x': max(1, min(obs['map']['width'] - 1, start['x'] - 10 * dy / scale)),
             'y': max(1, min(obs['map']['height'] - 1, start['y'] + 10 * dx / scale))}
    worker = min(builders, key=lambda unit: (distance2(unit, point), unit['tag']))
    if not baseline:
        state['production_hatch_baseline_tags'] = [hatch['tag'] for hatch in hatcheries]
    state['production_hatch_next_attempt_seconds'] = obs['game_seconds'] + 5
    return result('SUCCESS', state, [{'kind': 'build', 'unit_tag': worker['tag'],
                                     'unit_type': HATCHERY, 'target': point,
                                     'placement': 'near', 'queue': False}])


def harvest(obs, state):
    intents = []
    minerals = [unit for unit in obs['neutral_units'] if unit['mineral_contents'] > 0]
    if obs['iteration'] % 16 == 0 and minerals:
        for worker in units(obs, DRONE):
            if worker['is_idle']:
                target = min(minerals, key=lambda unit: (distance2(worker, unit), unit['tag']))
                intents.append({'kind': 'gather', 'unit_tag': worker['tag'],
                                'target': {'kind': 'unit', 'tag': target['tag']}})
    return result('SUCCESS', state, intents)


def combat(obs, state):
    army = units(obs, ZERGLING)
    if len(army) >= 8:
        state['attack_started'] = True
    intents = []
    if state['attack_started'] and obs['iteration'] % 8 == 0:
        enemies = [unit for unit in obs['enemy_units'] if not unit['is_flying']]
        for ling in army:
            if enemies:
                enemy = min(enemies, key=lambda unit: (distance2(ling, unit), unit['tag']))
                target = {'kind': 'unit', 'tag': enemy['tag']}
            else:
                start = obs['map']['enemy_starts'][0]
                target = {'kind': 'point', 'x': start['x'], 'y': start['y']}
            intents.append({'kind': 'attack', 'unit_tag': ling['tag'], 'target': target})
    return result('SUCCESS', state, intents)


CONDITIONS = {'needs_supply': needs_supply, 'needs_pool': needs_pool,
              'needs_workers': needs_workers, 'can_make_lings': can_make_lings}
ACTIONS = {'harvest': harvest, 'supply': supply, 'pool': pool,
           'workers': workers, 'macro_hatch': macro_hatch, 'lings': lings, 'combat': combat,
           'observe_production_hatch': observe_production_hatch,
           'production_hatch': production_hatch}
