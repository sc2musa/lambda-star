"""stage1-single2-gen2: hatch-first Roach/Ravager/Hydra macro with a
whole-army gather/attack/retreat/defend doctrine.

Editing parent: initial (UNIT_TYPES metadata, placement geometry,
overkill focus fire, bile rules, ranged spacing, upgrade table retained).
Code base: the evaluated stage1-single2-gen1 candidate, adopted with
evidence (4 wins / 0 time limits vs the parent's 2 / 2 on the same seeds).
Round-2 repairs (plan change IDs in brackets):
  [R1] supply lead works from the observed 12-cap start (the previous rule
       waited for used >= 13 and stayed 12/12 for ~2 minutes every game);
  [R2] a minimum Drone curve keeps the economy growing under threat;
  [R3] critical structures (Pool, Warren, threat Spines) reserve money ahead
       of the army floor so they cannot be starved by larva spending;
  [R4] earlier/clearer early-threat inference and response;
  [R5] gas staffing follows the gas bank;
  [R6] larger mid-game supply lead;
  [R7] Overseers follow the fight; lurker-aware detection;
  [R8] launches need a real economy unless maxed;
  [R9] contact at the gather point is fought by the whole army or avoided.

Pure intents only. SUCCESS describes a proposal, never engine acceptance; all
effects are confirmed from later observations (orders, eggs, foundations,
unit_data pending, upgrades, buffs).
"""
POLICY_API_VERSION = 1
UNIT_TYPES = [104, 105, 106, 89, 86, 151, 103, 116, 100, 101, 88, 97, 91, 90, 126, 110, 107, 688, 687, 129, 128, 99, 98, 94, 92, 112, 87, 138, 137, 502, 503, 114, 108, 9, 118, 117, 109, 102, 8, 111, 499, 1995, 96, 93, 113, 494, 504]

TOWNS = [86, 100, 101]
GAS_BUILDINGS = [88, 1995]
FIELD_TYPES = [105, 110, 688, 107, 112]
WORKERS = [104, 45, 84, 116]
SUPPLY = {105: 0.5, 110: 2, 688: 3, 107: 2, 112: 2, 9: 0.5}
ENEMY_SUPPLY = {105: 0.5, 9: 0.5, 110: 2, 118: 2, 688: 3, 107: 2, 117: 2, 126: 2, 108: 2, 112: 2,
                114: 4, 502: 3, 503: 3, 109: 6, 111: 2, 127: 2, 494: 3, 493: 3, 499: 3, 289: 0}
# Parent force weights (resource/effectiveness proxy), corrected IDs.
WEIGHTS = {105: 0.5, 9: 1.5, 110: 2.0, 118: 2.0, 688: 3.0, 107: 2.2, 117: 2.2, 126: 2.0, 108: 2.5,
           112: 2.5, 114: 6.0, 502: 4.0, 503: 6.0, 109: 7.0, 111: 3.0, 127: 3.0, 494: 2.0, 493: 2.0,
           489: 0.6, 693: 0.6, 499: 3.0, 289: 0.4, 98: 4.0, 99: 4.0}
NO_WEIGHT = [104, 45, 84, 116, 106, 129, 151, 103, 113, 501, 128, 687, 892, 893, 12, 13, 14, 15, 16, 17,
             8, 87, 137, 138]
GROUND_ONLY = [104, 45, 84, 105, 9, 110, 688, 109, 98, 114, 503, 289, 489, 693]
DUAL = [107, 126, 108]
AIR_ONLY = [112, 99]
SPELL = [111, 499]
HARMLESS = [106, 129, 151, 103, 113, 501, 502, 494, 493, 128, 687, 116, 117, 118, 119, 115, 127, 892,
            893, 12, 13, 14, 15, 16, 17, 87, 137, 138, 8]
MELEE = [105, 9, 109]
CREEP_TUMORS = [87, 137, 138]
# Morph costs (the SDK reports cumulative costs for morphs).
MORPHS = {100: [150, 100, 0], 101: [200, 150, 0], 688: [25, 75, 1], 129: [50, 50, 0]}
REQUIRES = {105: 89, 126: 89, 110: 97, 688: 97, 107: 91, 112: 92, 129: 100, 100: 89, 101: 94,
            97: 89, 90: 89, 98: 89, 99: 89, 91: 100, 94: 100, 92: 100}
# [upgrade, producer types, research ability, minerals, gas, prior upgrade, tech level]
UPGRADES = [[2, [97], 216, 100, 100, 0, 'lair'], [59, [90], 1192, 100, 100, 0, 'none'],
            [56, [90], 1189, 150, 150, 0, 'none'], [134, [91], 1282, 100, 100, 0, 'none'],
            [135, [91], 1283, 100, 100, 0, 'lair'], [60, [90], 1193, 150, 150, 59, 'lair'],
            [57, [90], 1190, 225, 225, 56, 'lair'], [61, [90], 1194, 200, 200, 60, 'hive'],
            [58, [90], 1191, 300, 300, 57, 'hive'], [62, [86, 100, 101], 1223, 100, 100, 0, 'lair']]
SHARES = {'default': {110: 0.55, 107: 0.35, 688: 0.10}, 'swarm': {110: 0.65, 107: 0.25, 688: 0.10},
          'air': {110: 0.30, 107: 0.60, 688: 0.10}, 'ultra': {110: 0.35, 107: 0.50, 688: 0.15},
          'lurker': {110: 0.45, 107: 0.35, 688: 0.20}}
DIRECTIONS = [[1, 0], [0.70710678, 0.70710678], [0, 1], [-0.70710678, 0.70710678], [-1, 0],
              [-0.70710678, -0.70710678], [0, -1], [0.70710678, -0.70710678]]
LATERALS = [0, 3, -3, 5, -5, 7, -7, 2, -2]
WORKER_CURVE = [[120, 20], [240, 32], [330, 40], [420, 48], [540, 60], [99999, 74]]
# [R2] Drones that are made even while the army floor is unmet (unless the home
# fight is being lost right now). Calibration values.
MIN_DRONE_CURVE = [[100, 13], [150, 16], [200, 19], [250, 22], [300, 26], [360, 30], [420, 34],
                   [480, 38], [600, 44], [99999, 50]]
THREAT_FLOOR_CURVE = [[200, 0], [230, 6], [260, 12], [285, 20], [99999, 26]]
# [R8] Economy a non-maxed launch requires.
LAUNCH_MIN_WORKERS = 36
FLOOR_CURVE = [[150, 0], [240, 2], [270, 4], [300, 8], [360, 12], [420, 18], [480, 24], [540, 32],
               [600, 40], [720, 50], [840, 70], [960, 90], [99999, 110]]
GATHER_ABILITIES = [1183, 3666]
RETURN_ABILITIES = [1184, 3667]
MOVE_ABILITIES = [16, 3794]
ATTACK_ABILITIES = [23, 3674]
BUILD_ABILITIES = [1152, 1154, 1155, 1156, 1157, 1158, 1160, 1165, 1166, 1167]
INJECT_BUFF = 11
CARRY_BUFFS = [271, 275]


def initial_state():
    return {'now': 0, 'tick': 0, 'map': None, 'ledger': None, 'phase': 'opening', 'plan': {},
            'cmd': {}, 'builds': {}, 'builders': {}, 'exp': None, 'failed_sites': {},
            'moved': {}, 'evac': {}, 'gas_pending': {}, 'research': {}, 'bhp': {}, 'th_hp': {},
            'queens': {}, 'inject_at': {}, 'heal_lock': {}, 'tumors': {}, 'queen_tumor': {},
            'ovl': {}, 'slot_back': {}, 'lings': {}, 'ling_req_at': -999, 'bile': {}, 'bile_points': [],
            'supply_history': [], 'inject_buff_seen': False, 'first_scout_sent': False,
            'enemy_buildings': {}, 'enemy_units': {}, 'seen_types': {}, 'visits': [],
            'memory_check_at': -999, 'home': None, 'home_threat_at': -999,
            'intel': {'early_threat': False, 'threat_at': None, 'resolved_at': None, 'reason': None,
                      'air': False, 'lurker': False, 'ultra': False, 'warren_start': None,
                      'profile': 'default', 'profile_at': -999},
            'enemy_est': {'value': 0, 'supply': 0, 'counts': {}},
            'army': {'mode': 'gather', 'mode_at': 0, 'reason': 'start', 'main': [], 'joining': [],
                     'split': [], 'launch_value': 0, 'peak_value': 0, 'commit_at': None,
                     'last_contact': -999, 'bad_since': None, 'block_until': 0, 'obj': None,
                     'obj_at': -999, 'obj_best': None, 'obj_progress_at': 0, 'obj_backoff': {},
                     'split_obj': None, 'wait_since': None, 'launches': 0, 'retreats': 0},
            'stats': {'max_supply_at': None}}


def ok(state, intents):
    return {'status': 'SUCCESS', 'state': state, 'intents': intents}


# ---------------------------------------------------------------- geometry

def distance2(a, b):
    dx = a['x'] - b['x']
    dy = a['y'] - b['y']
    return dx * dx + dy * dy


def square_root(value):
    if value <= 0:
        return 0
    estimate = value if value > 1 else 1
    for step in range(18):
        estimate = (estimate + value / estimate) / 2
    return estimate


def dist(a, b):
    return square_root(distance2(a, b))


def point(obs, x, y):
    return {'kind': 'point', 'x': max(1, min(obs['map']['width'] - 1.5, x)),
            'y': max(1, min(obs['map']['height'] - 1.5, y))}


def position(unit):
    return {'kind': 'point', 'x': unit['x'], 'y': unit['y']}


def target(unit):
    return {'kind': 'unit', 'tag': unit['tag']}


def toward(obs, start, end, amount, lateral):
    dx = end['x'] - start['x']
    dy = end['y'] - start['y']
    length = square_root(dx * dx + dy * dy)
    if length < 0.01:
        dx, dy, length = 1, 0, 1
    return point(obs, start['x'] + (amount * dx - lateral * dy) / length,
                 start['y'] + (amount * dy + lateral * dx) / length)


def nearest(rows, loc):
    best = None
    best_d = 0
    for row in rows:
        d = distance2(row, loc)
        if best is None or d < best_d:
            best = row
            best_d = d
    return best


def nearby(rows, loc, radius):
    limit = radius * radius
    return [u for u in rows if distance2(u, loc) <= limit]


def mean_point(rows, fallback):
    if not rows:
        return {'kind': 'point', 'x': fallback['x'], 'y': fallback['y']}
    return {'kind': 'point', 'x': sum(u['x'] for u in rows) / len(rows),
            'y': sum(u['y'] for u in rows) / len(rows)}


def cluster_center(rows, fallback):
    """Robust group centre: unit nearest the mean of the densest neighbourhood."""
    if not rows:
        return {'kind': 'point', 'x': fallback['x'], 'y': fallback['y']}
    anchor = nearest(rows, mean_point(rows, fallback))
    core = nearby(rows, anchor, 14)
    if len(core) * 2 < len(rows):
        sample = rows[:40]
        anchor = max(sample, key=lambda u: (len(nearby(sample, u, 12)), -u['tag']))
        core = nearby(rows, anchor, 14)
    return position(nearest(core, mean_point(core, anchor)))


def health(unit):
    return unit['health'] / max(1, unit['health_max'])


# ---------------------------------------------------------------- observation index

def build_index(obs):
    by_type = {}
    tags = {}
    for unit in obs['own_units']:
        by_type.setdefault(unit['unit_type'], []).append(unit)
        tags[unit['tag']] = unit
    enemy_tags = {}
    for unit in obs['enemy_units']:
        enemy_tags[unit['tag']] = unit
    minerals = [n for n in obs['neutral_units'] if n['mineral_contents'] > 0]
    geysers = [n for n in obs['neutral_units'] if n['vespene_contents'] > 0]
    index = {'by_type': by_type, 'tags': tags, 'enemy_tags': enemy_tags, 'minerals': minerals,
             'geysers': geysers}
    obs['ix'] = index
    index['bases'] = base_infos(obs)
    return index


def units_of(obs, typ):
    return obs['ix']['by_type'].get(typ, [])


def ready(obs, types):
    rows = []
    for typ in types:
        for unit in obs['ix']['by_type'].get(typ, []):
            if unit['build_progress'] >= 1:
                rows.append(unit)
    return rows


def all_of(obs, types):
    rows = []
    for typ in types:
        rows.extend(obs['ix']['by_type'].get(typ, []))
    return rows


def own_unit(obs, tag):
    return obs['ix']['tags'].get(tag)


def pending(obs, typ):
    value = obs['unit_data'].get(str(typ), {}).get('pending', 0)
    if typ == 688:
        value = max(value, len(units_of(obs, 687)))
    if typ == 129:
        value = max(value, len([u for u in units_of(obs, 128)]))
    return int(value + 0.5)


def count(obs, typ):
    """Ready + in production. A Zergling egg (one creation order) hatches two Zerglings."""
    if typ == 105:
        return len(ready(obs, [105])) + 2 * pending(obs, 105)
    return len(ready(obs, [typ])) + pending(obs, typ)


def has_tech(obs, typ):
    family = {86: TOWNS, 100: [100, 101], 101: [101], 92: [92, 102]}.get(typ, [typ])
    return bool(ready(obs, family))


def prerequisite_met(obs, typ):
    need = REQUIRES.get(typ)
    return need is None or has_tech(obs, need)


def cost_of(obs, typ):
    if typ in MORPHS:
        return MORPHS[typ]
    if typ == 105:
        return [50, 0, 1]
    data = obs['unit_data'].get(str(typ), {})
    return [data.get('minerals', 0), data.get('vespene', 0), max(0, data.get('supply', 0))]


def is_idle_producer(unit):
    return unit['build_progress'] >= 1 and not unit['orders']


def has_order(unit, abilities):
    return any(o['ability_id'] in abilities for o in unit['orders'])


def order_target_tag(unit):
    for order in unit['orders']:
        tgt = order.get('target')
        if tgt and tgt.get('kind') == 'unit':
            return tgt['tag']
    return None


def base_infos(obs):
    rows = []
    minerals = obs['ix']['minerals']
    for town in all_of(obs, TOWNS):
        fields = nearby(minerals, town, 10)
        rows.append({'tag': town['tag'], 'x': town['x'], 'y': town['y'], 'ready': town['build_progress'] >= 1,
                     'progress': town['build_progress'], 'fields': fields,
                     'assigned': town['assigned_harvesters'], 'ideal': town['ideal_harvesters']})
    return rows


def mining_bases(obs):
    return [b for b in obs['ix']['bases'] if b['ready'] and len(b['fields']) >= 1]


def main_town(obs, state):
    towns = ready(obs, TOWNS) or all_of(obs, TOWNS)
    return nearest(towns, state['map']['start']) if towns else None


# ---------------------------------------------------------------- weights and domains

def unit_weight(unit):
    typ = unit['unit_type']
    if typ in NO_WEIGHT:
        return 0
    if unit.get('is_structure') and typ not in [98, 99]:
        return 0
    return WEIGHTS.get(typ, 2.0) * max(0.3, health(unit))


def domains(unit):
    typ = unit['unit_type']
    if typ in GROUND_ONLY:
        return [True, False, False]
    if typ in DUAL:
        return [True, True, False]
    if typ in AIR_ONLY:
        return [False, True, False]
    if typ in SPELL:
        return [False, False, True]
    if typ in HARMLESS or unit.get('is_structure'):
        return [False, False, False]
    return [True, True, False]


def can_hit(attacker, victim):
    d = domains(attacker)
    return d[1] if victim['is_flying'] else d[0]


def threatens(attacker, victim):
    d = domains(attacker)
    return (d[1] if victim['is_flying'] else d[0]) or d[2]


def force_value(rows):
    return sum(unit_weight(u) for u in rows)


def relevant_value(enemies, allies):
    """Enemy value that can actually hurt the allied group (spores ignore ground)."""
    ground = any(not a['is_flying'] for a in allies)
    air = any(a['is_flying'] for a in allies)
    total = 0
    for e in enemies:
        d = domains(e)
        if (ground and d[0]) or (air and d[1]) or d[2]:
            total += unit_weight(e)
    return total


def useful_value(allies, enemies):
    """Allied value that can hit the observed enemies."""
    has_ground = any(not e['is_flying'] for e in enemies)
    has_air = any(e['is_flying'] for e in enemies)
    total = 0
    for a in allies:
        d = domains(a)
        if (has_ground and d[0]) or (has_air and d[1]):
            total += unit_weight(a)
    return total


def army_supply(rows):
    return sum(SUPPLY.get(u['unit_type'], 0) for u in rows)


# ---------------------------------------------------------------- ledger and commands

def new_ledger(obs):
    return {'m': obs['minerals'], 'g': obs['vespene'], 's': max(0, obs['supply_left']),
            'actors': {}, 'rm': 0, 'rg': 0, 'cm': 0, 'cg': 0, 'critical': [], 'notes': []}


def can_pay(state, cost, protected):
    """Spending levels: False/0 normal (respects every reservation), True/1 protected
    (ignores ordinary saving but respects critical reservations), 2 critical (ignores both).
    A critical structure spends its own reservation, so it releases it when paying."""
    if cost[0] <= 0 and cost[1] <= 0 and cost[2] <= 0:
        # Movement, gathering and casts never compete for money. (Round-1 code let a negative
        # ledger, e.g. a Drone walking to a 300-mineral build, silently drop every command.)
        return True
    ledger = state['ledger']
    level = 2 if protected == 2 else (1 if protected else 0)
    rm = ledger['rm'] if level == 0 else 0
    rg = ledger['rg'] if level == 0 else 0
    cm = ledger['cm'] if level < 2 else 0
    cg = ledger['cg'] if level < 2 else 0
    return ledger['m'] - rm - cm >= cost[0] and ledger['g'] - rg - cg >= cost[1] and ledger['s'] >= cost[2]


def reserve(state, minerals, gas, why):
    ledger = state['ledger']
    ledger['rm'] += max(0, minerals)
    ledger['rg'] += max(0, gas)
    if len(ledger['notes']) < 8:
        ledger['notes'].append(why)


def reserve_critical(state, key, minerals, gas):
    """[R3] Money held for a structure the strategy cannot wait for (Pool, Warren, threat Spines)."""
    ledger = state['ledger']
    if key in ledger['critical']:
        return
    ledger['critical'].append(key)
    ledger['cm'] += max(0, minerals)
    ledger['cg'] += max(0, gas)


def release_critical(state, key, minerals, gas):
    ledger = state['ledger']
    if key not in ledger['critical']:
        return
    ledger['critical'] = [k for k in ledger['critical'] if k != key]
    ledger['cm'] = max(0, ledger['cm'] - max(0, minerals))
    ledger['cg'] = max(0, ledger['cg'] - max(0, gas))


def busy(state, unit):
    return unit is None or str(unit['tag']) in state['ledger']['actors']


def emit(state, out, unit, kind, payload, cost, protected):
    if busy(state, unit) or not can_pay(state, cost, protected):
        return False
    intent = {'kind': kind, 'unit_tag': unit['tag']}
    intent.update(payload)
    out.append(intent)
    ledger = state['ledger']
    ledger['actors'][str(unit['tag'])] = kind
    ledger['m'] -= cost[0]
    ledger['g'] -= cost[1]
    ledger['s'] -= cost[2]
    return True


def same_target(a, b, tolerance):
    if not a or not b or a.get('kind') != b.get('kind'):
        return False
    if a['kind'] == 'unit':
        return a['tag'] == b['tag']
    return distance2(a, b) <= tolerance * tolerance


def command(state, out, unit, kind, tgt, force):
    """Move/attack/gather with duplicate suppression; never cancels an identical order."""
    if busy(state, unit):
        return False
    abilities = MOVE_ABILITIES if kind == 'move' else ATTACK_ABILITIES if kind == 'attack' else GATHER_ABILITIES
    first = unit['orders'][0] if unit['orders'] else None
    if first and first['ability_id'] in abilities and same_target(first.get('target'), tgt, 1.5):
        return False
    if kind != 'gather' and tgt['kind'] == 'point' and not unit['orders'] and distance2(unit, tgt) <= 6.25:
        return False
    key = str(unit['tag'])
    record = state['cmd'].get(key)
    if not force and record and record['k'] == kind and state['now'] - record['at'] < 1.2 \
            and same_target(record['t'], tgt, 3):
        return False
    if not emit(state, out, unit, kind, {'target': tgt}, [0, 0, 0], True):
        return False
    state['cmd'][key] = {'k': kind, 't': tgt, 'at': state['now']}
    return True


def cast(state, out, unit, ability, tgt):
    payload = {'ability_id': ability}
    if tgt is not None:
        payload['target'] = tgt
    return emit(state, out, unit, 'cast', payload, [0, 0, 0], True)


# ---------------------------------------------------------------- state lifecycle

def ensure_state(state):
    defaults = initial_state()
    for key, value in defaults.items():
        if key not in state:
            state[key] = value
    for key, value in defaults['army'].items():
        if key not in state['army']:
            state['army'][key] = value
    for key, value in defaults['intel'].items():
        if key not in state['intel']:
            state['intel'][key] = value


def prune_state(obs, state):
    """Delete every record that can never be read again (dead tags, expired locks)."""
    tags = obs['ix']['tags']
    now = state['now']
    alive = {}
    for tag in tags:
        alive[str(tag)] = True
    for field in ['cmd', 'builders', 'moved', 'evac', 'heal_lock', 'tumors', 'queen_tumor', 'ovl',
                  'lings', 'bile', 'bhp', 'th_hp', 'inject_at']:
        collection = state[field]
        for key in list(collection.keys()):
            if key not in alive:
                collection.pop(key)
    for key in list(state['queens'].keys()):
        if key not in alive or str(state['queens'][key]) not in alive:
            state['queens'].pop(key)
    for field in ['moved', 'evac', 'heal_lock', 'builders']:
        collection = state[field]
        for key in list(collection.keys()):
            if collection[key] < now:
                collection.pop(key)
    for key in list(state['gas_pending'].keys()):
        if key not in alive or now - state['gas_pending'][key] > 4:
            state['gas_pending'].pop(key)
    for key in list(state['failed_sites'].keys()):
        if state['failed_sites'][key] < now:
            state['failed_sites'].pop(key)
    for key in list(state['slot_back'].keys()):
        if state['slot_back'][key] < now:
            state['slot_back'].pop(key)
    for key in list(state['research'].keys()):
        if int(key) in obs['upgrades'] or state['research'][key] < now:
            state['research'].pop(key)
    army = state['army']
    for field in ['main', 'joining', 'split']:
        army[field] = [tag for tag in army[field] if tag in tags]
    for key in list(army['obj_backoff'].keys()):
        if army['obj_backoff'][key] < now:
            army['obj_backoff'].pop(key)
    for key in list(state['builds'].keys()):
        if now - state['builds'][key]['at'] > 120:
            state['builds'].pop(key)


# ---------------------------------------------------------------- map memory

def initialize_map(obs, state):
    if state['map'] is not None:
        return
    start = obs['map']['start']
    enemy = obs['map']['enemy_starts'][0] if obs['map']['enemy_starts'] else obs['map']['center']
    sites = [{'x': p['x'], 'y': p['y']} for p in obs['map']['expansions']]
    if not sites or distance2(sites[0], start) > 36:
        sites = [{'x': start['x'], 'y': start['y']}] + sites
    others = [i for i in range(len(sites)) if distance2(sites[i], start) > 36]
    natural = min(others, key=lambda i: distance2(sites[i], start)) if others else 0
    enemy_others = [i for i in range(len(sites)) if distance2(sites[i], enemy) > 36]
    enemy_natural = min(enemy_others, key=lambda i: distance2(sites[i], enemy)) if enemy_others else 0
    nat = sites[natural]
    enat = sites[enemy_natural]
    center = obs['map']['center']
    slots = [toward(obs, enat, start, 9, 0), toward(obs, nat, center, 12, 0)]
    third_candidates = [i for i in range(len(sites)) if i not in [0, natural]
                        and distance2(sites[i], start) < distance2(sites[i], enemy)]
    for i in sorted(third_candidates, key=lambda i: distance2(sites[i], start))[:3]:
        slots.append(point(obs, sites[i]['x'], sites[i]['y']))
    slots.append(point(obs, center['x'], center['y']))
    for i in sorted(range(len(sites)), key=lambda i: distance2(sites[i], start)):
        if i not in [0, natural, enemy_natural] and distance2(sites[i], enemy) > 400:
            loc = point(obs, sites[i]['x'], sites[i]['y'])
            if not any(distance2(loc, s) < 100 for s in slots):
                slots.append(loc)
    state['map'] = {'start': {'x': start['x'], 'y': start['y']}, 'enemy': {'x': enemy['x'], 'y': enemy['y']},
                    'sites': sites, 'natural': natural, 'enemy_natural': enemy_natural, 'slots': slots}
    state['visits'] = [-999 for site in sites]


def remember_enemies(obs, state):
    now = state['now']
    buildings = state['enemy_buildings']
    mobiles = state['enemy_units']
    for e in obs['enemy_units']:
        key = str(e['tag'])
        typ = e['unit_type']
        if str(typ) not in state['seen_types']:
            state['seen_types'][str(typ)] = now
        if e['is_structure']:
            if typ in CREEP_TUMORS:
                continue
            buildings[key] = {'t': typ, 'x': e['x'], 'y': e['y'], 'seen': now, 'p': e['build_progress']}
            if typ == 97:
                start = now - e['build_progress'] * 39 if e['build_progress'] < 1 else now - 39
                prior = state['intel']['warren_start']
                if e['build_progress'] < 1 or prior is None:
                    state['intel']['warren_start'] = start if prior is None else min(prior, start)
        else:
            old = mobiles.get(key)
            still = old['ss'] if old and abs(old['x'] - e['x']) + abs(old['y'] - e['y']) < 0.5 else now
            mobiles[key] = {'t': typ, 'x': e['x'], 'y': e['y'], 'seen': now, 'hp': health(e),
                            'fly': e['is_flying'], 'ss': still}
    for key in list(mobiles.keys()):
        if now - mobiles[key]['seen'] > 90:
            mobiles.pop(key)
    if now - state['memory_check_at'] < 1:
        return
    state['memory_check_at'] = now
    watchers = [u for u in obs['own_units'] if not u['is_structure']]
    visible = obs['ix']['enemy_tags']
    for key in list(buildings.keys()):
        if int(key) in visible:
            continue
        if nearby(watchers, buildings[key], 6):
            buildings.pop(key)
    lookouts = watchers + [u for u in obs['own_units'] if u['is_structure'] and u['build_progress'] >= 1]
    for key in list(mobiles.keys()):
        row = mobiles[key]
        if int(key) in visible or now - row['seen'] < 1:
            continue
        if nearby(lookouts, row, 5):
            mobiles.pop(key)
    sites = state['map']['sites']
    for i in range(len(sites)):
        if nearby(watchers, sites[i], 7):
            state['visits'][i] = now


def enemy_estimate(state):
    now = state['now']
    value = 0
    supply = 0
    counts = {}
    for row in state['enemy_units'].values():
        typ = row['t']
        if typ in NO_WEIGHT or typ in WORKERS:
            continue
        weight = WEIGHTS.get(typ, 2.0) * max(0.3, row['hp'])
        value += weight
        supply += ENEMY_SUPPLY.get(typ, 2)
        counts[str(typ)] = counts.get(str(typ), 0) + 1
    state['enemy_est'] = {'value': value, 'supply': supply, 'counts': counts}


def assess_home(obs, state):
    towns = all_of(obs, TOWNS)
    structures = [u for u in obs['own_units'] if u['is_structure']]
    threats = []
    for e in obs['enemy_units']:
        if e['is_structure'] or unit_weight(e) <= 0:
            continue
        if nearby(towns, e, 22) or nearby(structures, e, 12):
            threats.append(e)
    damaged = False
    for town in towns:
        key = str(town['tag'])
        old = state['th_hp'].get(key)
        if old is not None and town['health'] < old - 1:
            damaged = True
        state['th_hp'][key] = town['health']
    if not threats:
        state['home'] = None
        return
    state['home_threat_at'] = state['now']
    loc = mean_point(threats, state['map']['start'])
    base = nearest(towns, loc) if towns else None
    state['home'] = {'x': loc['x'], 'y': loc['y'], 'value': force_value(threats),
                     'air': force_value([e for e in threats if e['is_flying']]),
                     'supply': sum(ENEMY_SUPPLY.get(e['unit_type'], 2) for e in threats),
                     'n': len(threats), 'base': base['tag'] if base else None, 'damaged': damaged,
                     'tags': [e['tag'] for e in threats]}


def infer_enemy(obs, state):
    intel = state['intel']
    now = state['now']
    est = state['enemy_est']
    seen = state['seen_types']
    counts = est['counts']
    reason = None
    if now <= 345 and not intel['early_threat'] and intel['resolved_at'] is None:
        enat = state['map']['sites'][state['map']['enemy_natural']]
        looking = [u for u in obs['own_units'] if not u['is_structure'] and distance2(u, enat) <= 100]
        enemy_towns = [b for b in state['enemy_buildings'].values() if b['t'] in TOWNS]
        visible_towns = [e for e in obs['enemy_units'] if e['unit_type'] in TOWNS]
        warren_start = intel['warren_start']
        nat_start = enemy_natural_start(obs, state, enat)
        if nat_start is not None and nat_start >= 125 and now <= 240:
            # Round-1 evidence: macro P2 naturals started 1:37-1:50; the Roach/Baneling
            # aggression builds (seeds 5-7) started theirs at 2:20-2:29.
            reason = 'late_enemy_natural'
        elif now >= 130 and now <= 200 and looking and not nearby(enemy_towns + visible_towns, enat, 8):
            reason = 'no_enemy_natural_at_scout'
        elif warren_start is not None and warren_start <= 150:
            reason = 'warren_started_before_2_30'
        elif seen.get('97', 9999) < 170 or seen.get('96', 9999) < 240:
            reason = 'early_warren_or_nest'
        elif now < 270 and (counts.get('105', 0) >= 8 or counts.get('110', 0) >= 3 or counts.get('9', 0) >= 2):
            reason = 'early_lings_roaches_or_banes'
        elif now < 300 and est['supply'] >= 16:
            reason = 'early_enemy_army_supply'
    if reason:
        intel.update(early_threat=True, threat_at=now, reason=reason)
    if intel['early_threat']:
        quiet = now - state['home_threat_at']
        if (now >= 360 and quiet >= 60) or now >= 450:
            intel.update(early_threat=False, resolved_at=now)
    intel['air'] = any(str(t) in seen for t in [92, 102, 108, 113, 114])
    intel['lurker'] = any(str(t) in seen for t in [504, 501, 502, 503])
    intel['ultra'] = any(str(t) in seen for t in [93, 109])
    total = max(1, est['value'])
    lingbane = counts.get('105', 0) * 0.5 + counts.get('9', 0) * 1.5
    air_ground = counts.get('108', 0) * 2.5 + counts.get('114', 0) * 6
    if air_ground >= 0.25 * total or counts.get('114', 0) >= 2:
        wanted = 'air'
    elif counts.get('109', 0) >= 2:
        wanted = 'ultra'
    elif counts.get('502', 0) + counts.get('503', 0) >= 2 or counts.get('494', 0) + counts.get('493', 0) >= 3:
        wanted = 'lurker'
    elif est['value'] >= 6 and lingbane >= 0.5 * total:
        wanted = 'swarm'
    else:
        wanted = 'default'
    if wanted != intel['profile'] and now - intel['profile_at'] >= 30:
        intel.update(profile=wanted, profile_at=now)


def enemy_natural_start(obs, state, enat):
    """Estimated start time of a visible enemy Hatchery at the enemy natural (71 s build).
    A completed one only proves it started at least 71 s ago, so it returns None."""
    for e in obs['enemy_units']:
        if e['unit_type'] == 86 and distance2(e, enat) <= 64 and e['build_progress'] < 1:
            return state['now'] - e['build_progress'] * 71
    return None


def observe_world(obs, state):
    ensure_state(state)
    state['now'] = obs['game_seconds']
    state['tick'] += 1
    build_index(obs)
    initialize_map(obs, state)
    state['ledger'] = new_ledger(obs)
    prune_state(obs, state)
    remember_enemies(obs, state)
    enemy_estimate(state)
    assess_home(obs, state)
    infer_enemy(obs, state)
    return ok(state, [])


# ---------------------------------------------------------------- strategic plan

def curve_value(curve, now):
    for row in curve:
        if now < row[0]:
            return row[1]
    return curve[-1][1]


def worker_count(obs):
    return len(units_of(obs, 104)) + pending(obs, 104)


def extractors_ready(obs):
    return [g for g in ready(obs, GAS_BUILDINGS) if g['vespene_contents'] > 0]


def mining_capacity(obs):
    capacity = 0
    for base in obs['ix']['bases']:
        if base['ready']:
            capacity += min(16, 2 * len(base['fields']))
        elif base['progress'] >= 0.5:
            capacity += 12
    return capacity + 3 * len(extractors_ready(obs)) + 4


def field_units(obs, state):
    rows = []
    for unit in ready(obs, FIELD_TYPES):
        if str(unit['tag']) in state['lings']:
            continue
        if unit['unit_type'] == 110 and has_order(unit, [2330]):
            continue
        rows.append(unit)
    return rows


def army_pending_supply(obs):
    return (pending(obs, 105) * 1 + pending(obs, 110) * 2 + pending(obs, 107) * 2 +
            pending(obs, 112) * 2 + len(units_of(obs, 687)) * 1)


def bases_taken(obs, state):
    sites = state['map']['sites']
    towns = all_of(obs, TOWNS)
    taken = 0
    for site in sites:
        if nearby(towns, site, 8):
            taken += 1
    return taken


def productive_bases(obs):
    return len([b for b in obs['ix']['bases'] if b['ready'] and len(b['fields']) >= 4])


def select_phase(obs, state, field_supply):
    now = state['now']
    est = state['enemy_est']
    if state['phase'] == 'end_game':
        return 'end_game'
    enemy_towns = [b for b in state['enemy_buildings'].values() if b['t'] in TOWNS]
    weak_enemy = now >= 900 and est['value'] < 0.25 * max(1, force_value(field_units(obs, state))) and len(enemy_towns) <= 3
    depleted = now >= 900 and productive_bases(obs) <= 2
    if now >= 1500 or weak_enemy or depleted:
        return 'end_game'
    if has_tech(obs, 101) or pending(obs, 101) or obs['supply_used'] >= 180 or now >= 720 \
            or state['phase'] == 'late_game':
        return 'late_game'
    if (has_tech(obs, 100) and field_supply >= 30) or now >= 480 or state['phase'] == 'mid_game':
        return 'mid_game'
    if (has_tech(obs, 89) and len(ready(obs, TOWNS)) >= 2) or now >= 200 or state['phase'] == 'early_game':
        return 'early_game'
    return 'opening'


def plan_strategy(obs, state):
    now = state['now']
    intel = state['intel']
    est = state['enemy_est']
    field = field_units(obs, state)
    field_supply = army_supply(field)
    state['phase'] = select_phase(obs, state, field_supply)
    workers = worker_count(obs)
    worker_target = min(curve_value(WORKER_CURVE, now), mining_capacity(obs))
    worker_target = max(worker_target, 14 if now < 200 else 16)
    floor = curve_value(FLOOR_CURVE, now)
    home = state['home']
    if intel['early_threat']:
        # [R4] Roach floor ramp ahead of the observed ~4:50-5:00 Roach/Zergling arrival
        # (round-1 seeds 6/7); calibration values.
        floor = max(floor, int(1.25 * est['supply'] + 0.99), curve_value(THREAT_FLOOR_CURVE, now))
    if home:
        floor = max(floor, int(1.25 * home['supply'] + 0.99))
    if state['phase'] in ['mid_game', 'late_game', 'end_game']:
        floor = max(floor, int(0.8 * est['supply']))
    floor = min(floor, 150)
    towns_ready = len(ready(obs, TOWNS))
    imminent = len([u for u in units_of(obs, 86) if 0.7 <= u['build_progress'] < 1])
    extra_queens = 0
    if has_tech(obs, 89):
        extra_queens = 1
        if (intel['early_threat'] or intel['air']) and now >= 200:
            extra_queens = 2
        if now >= 420:
            extra_queens = 2
    queen_target = min(8, towns_ready + imminent + extra_queens) if has_tech(obs, 89) else 0
    gas_target = 0
    if bases_taken(obs, state) >= 2 or now >= 85:
        gas_target = 1
    if workers >= 28:
        gas_target = 2
    if intel['early_threat'] and workers < 28:
        gas_target = min(gas_target, 1)
    if (workers >= 36 and not intel['early_threat']) or has_tech(obs, 100):
        gas_target = max(gas_target, 3)
    if workers >= 42 and bases_taken(obs, state) >= 3:
        gas_target = 4
    if workers >= 52:
        gas_target = 6
    if workers >= 64 and productive_bases(obs) >= 4:
        gas_target = 8
    # [R5] No new Extractor while gas is already piling up.
    if obs['vespene'] >= 350 and gas_target > count(obs, 88) + count(obs, 1995):
        gas_target = count(obs, 88) + count(obs, 1995)
    gas_per = gas_staffing(obs, state)
    base_target = 1
    if workers >= 13 or now >= 55:
        base_target = 2
    threat_free = home is None and not intel['early_threat']
    if (workers >= 30 and now >= 270 and threat_free and field_supply >= floor - 2) or \
            (now >= 360 and field_supply >= floor and home is None):
        base_target = 3
    if workers >= 50 and now >= 450 and home is None:
        base_target = 4
    if workers >= 62 and now >= 630 and home is None:
        base_target = 5
    if now >= 600:
        productive = productive_bases(obs)
        if productive < 4:
            base_target = max(base_target, bases_taken(obs, state) + (4 - productive))
        if obs['minerals'] >= 1200:
            base_target = max(base_target, bases_taken(obs, state) + 1)
    base_target = min(base_target, 9)
    shares = dict(SHARES[intel['profile']])
    min_drones = min(curve_value(MIN_DRONE_CURVE, now), worker_target)
    state['plan'] = {'workers': workers, 'worker_target': worker_target, 'floor': floor,
                     'field_supply': field_supply, 'field_value': force_value(field),
                     'queen_target': queen_target, 'gas_target': gas_target, 'base_target': base_target,
                     'shares': shares, 'profile': intel['profile'], 'gas_per_extractor': gas_per,
                     'min_drones': min_drones, 'home_emergency': home_emergency(obs, state, field)}
    if obs['supply_used'] >= 190 and state['stats']['max_supply_at'] is None:
        state['stats']['max_supply_at'] = now
    reserve_inflight_builds(obs, state)
    critical_reservations(obs, state)
    return ok(state, [])


def gas_staffing(obs, state):
    """[R5] Drones per Extractor follow the bank: gas piles up while minerals are short
    (the previous candidate banked 300-1000 gas with <100 minerals). Hysteresis avoids
    moving Drones back and forth every tick."""
    gas_per = state['plan'].get('gas_per_extractor', 3)
    gas = obs['vespene']
    minerals = obs['minerals']
    if gas >= 600 and minerals < 300:
        return 1
    if gas >= 300 and minerals < 250:
        return min(gas_per, 2)
    if gas < 150 or (gas < 300 and minerals >= 400):
        return 3
    if gas_per == 1 and gas < 400:
        return 2
    return gas_per


def home_emergency(obs, state, field):
    """True only while ground enemies at a base outvalue the defenders that can hit them;
    then larvae go to army even below the minimum Drone curve."""
    home = state['home']
    if not home or home['supply'] < 3:
        return False
    loc = {'x': home['x'], 'y': home['y']}
    threats = [e for e in obs['enemy_units'] if e['tag'] in home['tags']]
    defenders = nearby(field + ready(obs, [126, 98]), loc, 18)
    return useful_value(defenders, threats) < 1.1 * relevant_value(threats, defenders or field)


def structure_started(obs, typ):
    """A structure is started once a foundation exists, the SDK counts it pending, or a
    Drone carries its build order (travel time has not been paid yet)."""
    if all_of(obs, [typ]) or pending(obs, typ) > 0:
        return True
    ability = obs['unit_data'].get(str(typ), {}).get('creation_ability_id')
    if not ability:
        return False
    return any(has_order(drone, [ability]) for drone in units_of(obs, 104))


def pool_due(obs, state):
    """Hatch first: the Pool follows the natural foundation (not the Drone's walk), with a
    1:45 safety net if the natural is delayed."""
    natural_started = bases_taken(obs, state) >= 2 or pending(obs, 86) > 0
    now = state['now']
    return (natural_started and (state['plan']['workers'] >= 14 or now >= 80)) or now >= 105


def warren_due(obs, state):
    if not has_tech(obs, 89):
        return False
    return state['intel']['early_threat'] or state['plan']['workers'] >= 24 or state['now'] >= 180


def threat_spines_wanted(obs, state):
    """[R4] Natural Spine count: 1 by default, 2-3 when an early attack is inferred. Threat
    Spines wait for the first Queen (or 3:20) so the Queen is not starved by them."""
    if not state['intel']['early_threat']:
        return 1
    if count(obs, 126) < 1 and state['now'] < 200:
        return 1
    return 2 if state['enemy_est']['supply'] < 20 else 3


def critical_reservations(obs, state):
    """[R3] Reserve for the Pool, the Roach Warren and early-threat Spines before Queens/army
    floor production can spend the minerals. Reserved only when the prerequisite is met, the
    structure is not started and nothing is already walking to build it."""
    if not structure_started(obs, 89) and pool_due(obs, state):
        reserve_critical(state, 'pool', 200, 0)
    if not structure_started(obs, 97) and warren_due(obs, state):
        reserve_critical(state, 'warren', 150, 0)
    nat = natural_town(obs, state)
    if state['intel']['early_threat'] and has_tech(obs, 89) and nat and nat['build_progress'] >= 1 \
            and state['now'] < 600 and (count(obs, 126) >= 1 or state['now'] >= 200):
        existing = len(nearby(all_of(obs, [98]), nat, 12))
        walking = any(has_order(d, [1166]) for d in units_of(obs, 104))
        if existing < threat_spines_wanted(obs, state) and not walking:
            reserve_critical(state, 'spine_nat', 100, 0)


def reserve_inflight_builds(obs, state):
    """A Drone walking to a site has not paid yet: hold its cost so larvae do not spend it."""
    by_ability = {}
    for typ in [86, 88, 89, 90, 91, 92, 94, 97, 98, 99]:
        ability = obs['unit_data'].get(str(typ), {}).get('creation_ability_id')
        if ability:
            by_ability[ability] = typ
    for drone in units_of(obs, 104):
        for order in drone['orders'][:1]:
            typ = by_ability.get(order['ability_id'])
            if typ is not None:
                cost = cost_of(obs, typ)
                state['ledger']['m'] -= cost[0]
                state['ledger']['g'] -= cost[1]


# ---------------------------------------------------------------- supply

def supply_lead(obs, state):
    """[R1][R6] Free supply wanted (current + pending Overlords). Works from any start cap:
    the observed start is 9/12, so no rule may wait for a specific cap or used value."""
    used = obs['supply_used']
    towns = len(ready(obs, TOWNS))
    history = state['supply_history']
    history.append({'at': state['now'], 'used': used})
    state['supply_history'] = [h for h in history if state['now'] - h['at'] <= 30]
    first = state['supply_history'][0]
    growth = max(0, used - first['used']) / max(1, state['now'] - first['at'])
    if used < 14:
        return 2
    if used < 24:
        return 3
    if used < 40:
        return 8
    return max(8, min(24, max(3 + 2 * towns, growth * 26)))


def overlords_needed(obs, state):
    if obs['supply_cap'] >= 200:
        return 0
    lead = supply_lead(obs, state)
    in_production = pending(obs, 106)
    if obs['supply_cap'] + 8 * in_production >= 200:
        return 0
    prospective = obs['supply_left'] + 8 * in_production
    if prospective > lead:
        return 0
    return max(0, min(int((lead - prospective + 8) // 8), 4))


def supply_actions(obs, state):
    """Overlords outrank every other purchase (critical level); an unaffordable Overlord
    holds a critical reservation so the army floor cannot spend its minerals."""
    out = []
    needed = overlords_needed(obs, state)
    state['plan']['overlords_needed'] = needed
    larvae = [u for u in units_of(obs, 151) if not busy(state, u)]
    made = 0
    for larva in larvae[:needed]:
        if not emit(state, out, larva, 'train', {'unit_type': 106}, cost_of(obs, 106), 2):
            break
        made += 1
    if made < needed and larvae:
        reserve_critical(state, 'overlord', 100, 0)
    return ok(state, out)


# ---------------------------------------------------------------- production

def choose_army_type(obs, state, counts, emergency):
    """Composition by supply share. Zerglings only in a floor emergency (pre-Warren or no gas)."""
    plan = state['plan']
    ledger = state['ledger']
    filler = 105 if emergency else None
    if not has_tech(obs, 97):
        return filler if has_tech(obs, 89) else None
    roach = counts.get(110, 0)
    hydra = counts.get(107, 0)
    ravager = counts.get(688, 0)
    corruptor = counts.get(112, 0)
    est_counts = state['enemy_est']['counts']
    broods = est_counts.get('114', 0) + est_counts.get('113', 0)
    if has_tech(obs, 92) and (broods >= 1 or plan['profile'] == 'air' and est_counts.get('108', 0) >= 8):
        goal = max(4, 2 * broods + 2)
        if corruptor < goal and ledger['g'] >= 100:
            return 112
    if not has_tech(obs, 91):
        return 110 if ledger['g'] >= 25 else filler
    shares = plan['shares']
    total = 2 * roach + 2 * hydra + 3 * ravager + 2
    roach_deficit = shares[110] * total - 2 * roach
    hydra_deficit = shares[107] * total - 2 * hydra
    if hydra_deficit > roach_deficit and ledger['g'] >= 50:
        return 107
    if hydra_deficit > roach_deficit and ledger['g'] < 50 and ledger['g'] >= 25 and roach_deficit < -6:
        return None
    return 110 if ledger['g'] >= 25 else filler


def army_counts(obs):
    return {105: count(obs, 105), 110: count(obs, 110), 107: count(obs, 107), 688: count(obs, 688),
            112: count(obs, 112)}


def train_from_larva(obs, state, out, typ, protected):
    for larva in units_of(obs, 151):
        if busy(state, larva):
            continue
        if not prerequisite_met(obs, typ):
            return False
        return emit(state, out, larva, 'train', {'unit_type': typ}, cost_of(obs, typ), protected)
    return False


def queen_production(obs, state, out):
    plan = state['plan']
    if not has_tech(obs, 89):
        return
    have = count(obs, 126)
    cost = cost_of(obs, 126)
    for town in ready(obs, TOWNS):
        if have >= plan['queen_target']:
            break
        if not is_idle_producer(town) or busy(state, town):
            continue
        # [R3][R4] The first two Queens (inject + mineral-only defence) are critical purchases.
        level = 2 if have < 2 else True
        if emit(state, out, town, 'train', {'unit_type': 126}, cost, level):
            have += 1
        else:
            if level == 2:
                reserve_critical(state, 'queen', cost[0], 0)
            else:
                reserve(state, cost[0], 0, 'queen')
            break


def drone_quota_open(state, workers):
    """[R2] Drones below the minimum curve are made even while the army floor is unmet,
    except while the home fight is being lost (plan.home_emergency)."""
    plan = state['plan']
    return workers < plan['min_drones'] and not plan['home_emergency']


def safety_production(obs, state):
    """Queens and the army floor outrank expansions and tech. Larvae alternate between the
    floor and Drones while the Drone count is below the minimum curve, so an early-threat
    floor can no longer freeze the economy at 12-17 Drones (seeds 5-7 of round 1)."""
    out = []
    queen_production(obs, state, out)
    plan = state['plan']
    current = plan['field_supply'] + army_pending_supply(obs)
    counts = army_counts(obs)
    emergency = state['intel']['early_threat'] or state['home'] is not None or not has_tech(obs, 97)
    workers = plan['workers']
    drones_made = 0
    army_made = 0
    for step in range(len(units_of(obs, 151))):
        if current >= plan['floor']:
            break
        if drone_quota_open(state, workers) and drones_made <= army_made:
            if train_from_larva(obs, state, out, 104, True):
                workers += 1
                drones_made += 1
                continue
            break
        typ = choose_army_type(obs, state, counts, emergency)
        if typ is None:
            break
        if not train_from_larva(obs, state, out, typ, True):
            reserve(state, cost_of(obs, typ)[0], cost_of(obs, typ)[1], 'army_floor')
            break
        army_made += 1
        counts[typ] = counts.get(typ, 0) + (2 if typ == 105 else 1)
        current += 1 if typ == 105 else 2
    plan['workers'] = workers
    return ok(state, out)


def scout_ling_request(obs, state, out):
    now = state['now']
    if not has_tech(obs, 89) or now - state['ling_req_at'] < 60:
        return
    wanted = 1 if now < 300 else 2
    if state['phase'] == 'end_game':
        wanted = 4
    have = len(state['lings']) + len([u for u in ready(obs, [105]) if str(u['tag']) not in state['lings']])
    if have + pending(obs, 105) * 2 >= wanted:
        return
    if train_from_larva(obs, state, out, 105, False):
        state['ling_req_at'] = now


def ravager_morph(obs, state, out, counts):
    plan = state['plan']
    if not has_tech(obs, 97) or counts.get(110, 0) < 8 or state['ledger']['g'] < 75:
        return
    total = 2 * counts.get(110, 0) + 2 * counts.get(107, 0) + 3 * counts.get(688, 0)
    goal = min(8, int(plan['shares'][688] * total / 3) + 1)
    if counts.get(688, 0) >= goal:
        return
    army = state['army']
    gather = gather_point(obs, state)
    for roach in ready(obs, [110]):
        if busy(state, roach) or health(roach) < 0.8 or has_order(roach, [2330]):
            continue
        if army['mode'] == 'attack' and army['commit_at'] is not None and roach['tag'] in army['main']:
            continue
        if nearby([e for e in obs['enemy_units'] if unit_weight(e) > 0], roach, 12):
            continue
        if army['mode'] != 'gather' and distance2(roach, gather) > 400:
            continue
        if emit(state, out, roach, 'train', {'unit_type': 688}, cost_of(obs, 688), False):
            counts[688] = counts.get(688, 0) + 1
        return


def production_actions(obs, state):
    out = []
    plan = state['plan']
    scout_ling_request(obs, state, out)
    counts = army_counts(obs)
    ravager_morph(obs, state, out, counts)
    workers = plan['workers']
    current = plan['field_supply'] + army_pending_supply(obs)
    for larva in units_of(obs, 151):
        if busy(state, larva):
            continue
        if obs['supply_used'] >= 199.5 and state['ledger']['s'] < 1:
            break
        drone_due = workers < plan['worker_target'] and (current >= plan['floor'] or workers < 13
                                                         or drone_quota_open(state, workers))
        if drone_due:
            if emit(state, out, larva, 'train', {'unit_type': 104}, cost_of(obs, 104), False):
                workers += 1
                continue
            break
        typ = choose_army_type(obs, state, counts, False)
        if typ is None:
            break
        if not emit(state, out, larva, 'train', {'unit_type': typ}, cost_of(obs, typ), False):
            break
        counts[typ] = counts.get(typ, 0) + (2 if typ == 105 else 1)
        current += 1 if typ == 105 else 2
    return ok(state, out)


# ---------------------------------------------------------------- construction

def corridor_clear(loc, base, patches):
    for p in patches:
        dx = p['x'] - base['x']
        dy = p['y'] - base['y']
        length2 = dx * dx + dy * dy
        projection = ((loc['x'] - base['x']) * dx + (loc['y'] - base['y']) * dy) / max(0.01, length2)
        if 0 < projection < 1:
            closest = {'x': base['x'] + projection * dx, 'y': base['y'] + projection * dy}
            if distance2(loc, closest) < 9:
                return False
    return True


def home_placement(obs, state, base, attempt):
    """Parent geometry: ring around the main avoiding resources and the mining corridor."""
    patches = obs['ix']['minerals'] + obs['ix']['geysers']
    structures = [u for u in obs['own_units'] if u['is_structure']]
    local = nearby(patches, base, 12)
    choices = []
    for radius in [6, 7, 9]:
        for direction in DIRECTIONS:
            loc = point(obs, base['x'] + radius * direction[0], base['y'] + radius * direction[1])
            if any(distance2(loc, r) < 16 for r in patches) or any(distance2(loc, b) < 12 for b in structures):
                continue
            if not corridor_clear(loc, base, local):
                continue
            choices.append(loc)
    choices.sort(key=lambda p: (-distance2(p, obs['map']['center']), p['x'], p['y']))
    if choices:
        return choices[attempt % len(choices)]
    return toward(obs, base, obs['map']['center'], -7, LATERALS[attempt % len(LATERALS)])


def pick_builder(obs, state, loc):
    best = None
    best_score = 0
    for drone in units_of(obs, 104):
        if busy(state, drone) or str(drone['tag']) in state['builders'] or str(drone['tag']) in state['evac']:
            continue
        if has_order(drone, BUILD_ABILITIES):
            continue
        carrying = any(b in CARRY_BUFFS for b in drone['buff_ids'])
        score = distance2(drone, loc) + (100 if carrying else 0) + (400 if health(drone) < 0.5 else 0)
        if best is None or score < best_score:
            best = drone
            best_score = score
    return best


def structure_family(typ):
    return GAS_BUILDINGS if typ == 88 else [typ]


def ensure_structure(obs, state, out, key, typ, desired, loc_fn, protected):
    """Issue one build at a time per key. Foundations confirm; a Drone en route is in flight;
    a vanished order without a foundation retries at the next placement candidate after 6 s."""
    family = structure_family(typ)
    built = len(all_of(obs, family))
    have = sum(count(obs, t) for t in family)
    record = state['builds'].get(key)
    if built >= desired:
        if record:
            state['builds'].pop(key)
        return 'done'
    if have >= desired:
        return 'in_flight'
    if not prerequisite_met(obs, typ):
        return 'prerequisite'
    if record and state['now'] - record['at'] < 6:
        return 'in_flight'
    attempt = record['n'] if record else 0
    loc = loc_fn(obs, state, attempt)
    if loc is None:
        return 'no_site'
    anchor = loc
    if loc['kind'] == 'unit':
        anchor = None
        for geyser in obs['ix']['geysers']:
            if geyser['tag'] == loc['tag']:
                anchor = geyser
        if anchor is None:
            return 'no_site'
    cost = cost_of(obs, typ)
    worker = pick_builder(obs, state, anchor)
    if worker is None:
        return 'no_worker'
    if not can_pay(state, cost, protected):
        if state['ledger']['g'] >= cost[1]:
            reserve(state, cost[0], 0, 'saving_' + key)
        return 'short'
    if typ in GAS_BUILDINGS:
        payload = {'unit_type': typ, 'target': loc}
    else:
        payload = {'unit_type': typ, 'target': loc, 'placement': 'near'}
    if emit(state, out, worker, 'build', payload, cost, protected):
        state['builds'][key] = {'at': state['now'], 'n': attempt + 1, 'w': worker['tag'], 't': typ}
        state['builders'][str(worker['tag'])] = state['now'] + 20
        return 'submitted'
    return 'short'


def home_spot(obs, state, attempt):
    base = main_town(obs, state)
    return home_placement(obs, state, base, attempt) if base else None


def defense_direction(obs, state, base):
    center = obs['map']['center']
    enemy = state['map']['enemy']
    return {'x': (center['x'] + enemy['x']) / 2, 'y': (center['y'] + enemy['y']) / 2}


def natural_town(obs, state):
    nat = state['map']['sites'][state['map']['natural']]
    towns = [u for u in all_of(obs, TOWNS) if distance2(u, nat) <= 64]
    return towns[0] if towns else None


def spine_spot_for(base_tag):
    def spot(obs, state, attempt):
        base = own_unit(obs, base_tag)
        if base is None:
            return None
        return toward(obs, base, defense_direction(obs, state, base), 6, LATERALS[attempt % len(LATERALS)])
    return spot


def spore_spot_for(base_tag):
    def spot(obs, state, attempt):
        base = own_unit(obs, base_tag)
        if base is None:
            return None
        fields = nearby(obs['ix']['minerals'], base, 10)
        goal = mean_point(fields, obs['map']['center']) if fields else obs['map']['center']
        return toward(obs, base, goal, 3.5, LATERALS[attempt % len(LATERALS)])
    return spot


def free_geyser(obs, state, attempt):
    towns = ready(obs, TOWNS)
    extractors = all_of(obs, GAS_BUILDINGS)
    choices = []
    for geyser in obs['ix']['geysers']:
        if not nearby(towns, geyser, 10) or nearby(extractors, geyser, 1.5):
            continue
        choices.append(geyser)
    if not choices:
        return None
    start = state['map']['start']
    choices.sort(key=lambda g: (distance2(g, start), g['tag']))
    return target(choices[attempt % len(choices)])


def defense_structures(obs, state, out):
    intel = state['intel']
    now = state['now']
    if not has_tech(obs, 89):
        return
    nat = natural_town(obs, state)
    if nat and nat['build_progress'] >= 1:
        wanted = threat_spines_wanted(obs, state)
        existing = nearby(all_of(obs, [98]), nat, 12)
        if len(existing) < wanted and now < 600:
            queen_first = count(obs, 126) >= 1 or now >= 200
            if intel['early_threat'] and queen_first:
                level = 2
            else:
                level = True if (intel['early_threat'] or state['home'] is not None) else False
            if ensure_local_static(obs, state, out, 'spine_nat', 98, nat, wanted, spine_spot_for(nat['tag']), level):
                release_critical(state, 'spine_nat', 100, 0)
        else:
            release_critical(state, 'spine_nat', 100, 0)
    air = intel['air'] or now >= 510
    mutas = state['enemy_est']['counts'].get('108', 0)
    for base in mining_bases(obs):
        if len(base['fields']) < 4:
            continue
        town = own_unit(obs, base['tag'])
        if air:
            wanted = 2 if mutas >= 8 else 1
            ensure_local_static(obs, state, out, 'spore_' + str(base['tag']), 99, town, wanted,
                                spore_spot_for(base['tag']), intel['air'])
    if now >= 600 and obs['minerals'] >= 800:
        start = state['map']['start']
        for base in mining_bases(obs):
            if distance2(base, start) <= 100:
                continue
            town = own_unit(obs, base['tag'])
            wanted = 2 if obs['minerals'] >= 1500 else 1
            ensure_local_static(obs, state, out, 'spine_' + str(base['tag']), 98, town, wanted,
                                spine_spot_for(base['tag']), False)


def ensure_local_static(obs, state, out, key, typ, town, wanted, loc_fn, protected):
    """Returns True when a build intent was emitted this tick (or one is in flight)."""
    existing = len(nearby(all_of(obs, [typ]), town, 12))
    record = state['builds'].get(key)
    if existing >= wanted:
        if record:
            state['builds'].pop(key)
        return True
    if record and state['now'] - record['at'] < 8:
        return True
    attempt = record['n'] if record else 0
    loc = loc_fn(obs, state, attempt)
    worker = pick_builder(obs, state, loc) if loc else None
    if worker is None:
        return False
    cost = cost_of(obs, typ)
    if not can_pay(state, cost, protected):
        if protected:
            reserve(state, cost[0], 0, key)
        return False
    if emit(state, out, worker, 'build', {'unit_type': typ, 'target': loc, 'placement': 'near'}, cost, protected):
        state['builds'][key] = {'at': state['now'], 'n': attempt + 1, 'w': worker['tag'], 't': typ}
        state['builders'][str(worker['tag'])] = state['now'] + 15
        return True
    return False


def site_score(state, i):
    sites = state['map']['sites']
    start = state['map']['start']
    enemy = state['map']['enemy']
    d_start = dist(sites[i], start)
    d_enemy = dist(sites[i], enemy)
    return d_start + 1.5 * max(0, d_start - d_enemy)


def choose_site(obs, state):
    sites = state['map']['sites']
    towns = all_of(obs, TOWNS)
    now = state['now']
    enemy_structures = list(state['enemy_buildings'].values())
    recent_army = [e for e in state['enemy_units'].values() if now - e['seen'] <= 20
                   and e['t'] not in NO_WEIGHT and e['t'] not in WORKERS]
    choices = []
    for i in range(len(sites)):
        site = sites[i]
        if nearby(towns, site, 8) or str(i) in state['failed_sites']:
            continue
        if nearby(enemy_structures, site, 12) or nearby(recent_army, site, 15):
            continue
        if state['visits'][i] > 0 and not nearby(obs['ix']['minerals'], site, 12):
            continue
        choices.append(i)
    if not choices:
        return None
    if not towns:
        return min(choices, key=lambda i: distance2(sites[i], state['map']['start']))
    return min(choices, key=lambda i: (site_score(state, i), i))


def expansion_actions(obs, state, out):
    plan = state['plan']
    now = state['now']
    record = state['exp']
    sites = state['map']['sites']
    taken = bases_taken(obs, state)
    if record:
        site = sites[record['i']]
        if nearby(units_of(obs, 86), site, 6):
            state['exp'] = None
            state['builders'].pop(str(record['w']), None)
            return
        unsafe = [e for e in obs['enemy_units'] if unit_weight(e) > 0 and distance2(e, site) <= 225]
        if now - record['at'] > 45 or unsafe:
            state['failed_sites'][str(record['i'])] = now + 90
            state['exp'] = None
            state['builders'].pop(str(record['w']), None)
            return
    elif taken < plan['base_target'] and (state['home'] is None or taken == 0):
        if state['ledger']['m'] < 180:
            if choose_site(obs, state) is not None:
                reserve(state, 180, 0, 'expansion_saving')
            return
        index = choose_site(obs, state)
        if index is None:
            return
        worker = pick_builder(obs, state, sites[index])
        if worker is None:
            return
        state['exp'] = {'i': index, 'w': worker['tag'], 'at': now, 'issued': -999}
        record = state['exp']
    else:
        return
    site = sites[record['i']]
    worker = own_unit(obs, record['w'])
    if worker is None or worker['unit_type'] != 104:
        worker = pick_builder(obs, state, site)
        if worker is None:
            return
        record['w'] = worker['tag']
    state['builders'][str(worker['tag'])] = now + 10
    distance = dist(worker, site)
    workers = max(1, plan['workers'])
    income_until_arrival = workers * 0.9 * max(0, distance - 4) / 3.9
    if has_order(worker, [1152]):
        return
    if distance > 10 or state['ledger']['m'] < 300:
        reserve(state, max(0, 300 - income_until_arrival), 0, 'expansion_travel')
        command(state, out, worker, 'move', point(obs, site['x'], site['y']), False)
        return
    if now - record['issued'] < 2:
        reserve(state, 300, 0, 'expansion_issued')
        return
    payload = {'unit_type': 86, 'target': point(obs, site['x'], site['y']), 'placement': 'near'}
    if emit(state, out, worker, 'build', payload, cost_of(obs, 86), True):
        record['issued'] = now


def tech_actions(obs, state, out):
    plan = state['plan']
    intel = state['intel']
    now = state['now']
    workers = plan['workers']
    home_quiet = state['home'] is None
    counts = army_counts(obs)
    natural_started = bases_taken(obs, state) >= 2 or pending(obs, 86) > 0
    if pool_due(obs, state):
        critical_structure(obs, state, out, 'pool', 89, home_spot, 200)
    pool_started = structure_started(obs, 89)
    for index in range(plan['gas_target']):
        if count(obs, 88) + count(obs, 1995) >= plan['gas_target']:
            break
        if not pool_started and now < 100:
            break
        status = ensure_structure(obs, state, out, 'gas', 88, plan['gas_target'], free_geyser, False)
        break
    if warren_due(obs, state):
        critical_structure(obs, state, out, 'warren', 97, home_spot, 150)
    lair_ok = (has_tech(obs, 97) and counts[110] >= 5 and workers >= 28 and home_quiet
               and not intel['early_threat'])
    if count(obs, 100) + len(ready(obs, [101])) == 0 and lair_ok:
        morph_town(obs, state, out, 100, [86], 'lair')
    if workers >= 34 and now >= 300 and home_quiet:
        evos = 2 if workers >= 40 else 1
        ensure_structure(obs, state, out, 'evo', 90, evos, home_spot, False)
    if has_tech(obs, 100) and workers >= 36:
        ensure_structure(obs, state, out, 'den', 91, 1, home_spot, False)
    overseer_goal = 0
    if has_tech(obs, 100) and (now >= 390 or intel['lurker']):
        overseer_goal = 1
        if plan['field_supply'] >= 60 or intel['lurker']:
            overseer_goal = 2
    if count(obs, 129) < overseer_goal:
        morph_overseer(obs, state, out)
    missile_started = 59 in obs['upgrades'] or any(has_order(u, [1192]) for u in units_of(obs, 90))
    if has_tech(obs, 100) and workers >= 55 and now >= 540 and missile_started:
        ensure_structure(obs, state, out, 'pit', 94, 1, home_spot, False)
        if has_tech(obs, 94) and count(obs, 101) == 0:
            morph_town(obs, state, out, 101, [100], 'hive')
    broods = state['enemy_est']['counts'].get('114', 0) + state['enemy_est']['counts'].get('113', 0)
    spire_due = has_tech(obs, 100) and (broods >= 1 or '102' in state['seen_types']
                                         or state['enemy_est']['counts'].get('108', 0) >= 8)
    if spire_due:
        ensure_structure(obs, state, out, 'spire', 92, 1, home_spot, False)
    macro_hatchery(obs, state, out)


def critical_structure(obs, state, out, key, typ, loc_fn, minerals):
    """[R3] Build at the critical spending level; the reservation made in plan_strategy is
    released once the build intent is emitted (the walking Drone is then reserved by
    reserve_inflight_builds on later ticks) or once the structure exists."""
    status = ensure_structure(obs, state, out, key, typ, 1, loc_fn, 2)
    if status in ['submitted', 'done', 'in_flight']:
        release_critical(state, key, minerals, 0)
    return status


def morph_town(obs, state, out, typ, sources, key):
    cost = cost_of(obs, typ)
    start = state['map']['start']
    towns = sorted([u for u in ready(obs, sources) if is_idle_producer(u) and not busy(state, u)],
                   key=lambda u: distance2(u, start))
    if not towns:
        return
    if not emit(state, out, towns[0], 'train', {'unit_type': typ}, cost, False):
        if state['ledger']['g'] >= cost[1] - 50:
            reserve(state, cost[0], cost[1], key)


def morph_overseer(obs, state, out):
    start = state['map']['start']
    slots = state['ovl']
    overlords = sorted([u for u in ready(obs, [106]) if not busy(state, u) and not u['orders']],
                       key=lambda u: (str(u['tag']) in slots and slots[str(u['tag'])] == 0, distance2(u, start)))
    if overlords:
        emit(state, out, overlords[0], 'train', {'unit_type': 129}, cost_of(obs, 129), False)


def macro_hatchery(obs, state, out):
    plan = state['plan']
    if obs['minerals'] < 700 or plan['workers'] < 44 or obs['supply_used'] >= 185:
        return
    if len([u for u in units_of(obs, 151)]) > 1:
        return
    hatcheries = len(all_of(obs, TOWNS))
    if hatcheries >= productive_bases(obs) + 2 or state['exp'] is not None:
        return
    if pending(obs, 86) > 0:
        return
    key = 'macro_' + str(hatcheries)
    ensure_structure(obs, state, out, key, 86, len(units_of(obs, 86)) + len(ready(obs, [100, 101])) + 1,
                     home_spot, False)


def cancel_dying_structures(obs, state, out):
    hostile = [e for e in obs['enemy_units'] if unit_weight(e) > 0]
    for unit in obs['own_units']:
        if not unit['is_structure'] or unit['build_progress'] >= 1:
            continue
        key = str(unit['tag'])
        old = state['bhp'].get(key)
        state['bhp'][key] = unit['health']
        if old is None or unit['health'] >= old:
            continue
        if health(unit) < 0.3 and nearby(hostile, unit, 10):
            defenders = nearby(field_units(obs, state) + ready(obs, [126]), unit, 12)
            if useful_value(defenders, nearby(hostile, unit, 10)) < force_value(nearby(hostile, unit, 10)):
                cast(state, out, unit, 314, None)


def build_actions(obs, state):
    out = []
    cancel_dying_structures(obs, state, out)
    defense_structures(obs, state, out)
    expansion_actions(obs, state, out)
    tech_actions(obs, state, out)
    return ok(state, out)


# ---------------------------------------------------------------- research

def research_actions(obs, state):
    out = []
    plan = state['plan']
    if state['intel']['early_threat'] and state['now'] < 420:
        return ok(state, out)
    if plan['field_supply'] + army_pending_supply(obs) < plan['floor'] * 0.8:
        return ok(state, out)
    for row in UPGRADES:
        upgrade, producers, ability, minerals, gas, prior, level = row
        if upgrade in obs['upgrades'] or str(upgrade) in state['research']:
            continue
        if prior and prior not in obs['upgrades']:
            continue
        if level == 'lair' and not has_tech(obs, 100):
            continue
        if level == 'hive' and not has_tech(obs, 101):
            continue
        if any(has_order(u, [ability]) for u in all_of(obs, producers)):
            continue
        if upgrade == 62 and (state['now'] < 480 or obs['minerals'] < 300 or obs['vespene'] < 150):
            continue
        actors = [u for u in ready(obs, producers) if is_idle_producer(u) and not busy(state, u)]
        if not actors:
            continue
        if emit(state, out, actors[0], 'research', {'upgrade_id': upgrade}, [minerals, gas, 0], False):
            state['research'][str(upgrade)] = state['now'] + 8
        elif upgrade in [59, 56, 60, 57, 61, 58, 2] and state['ledger']['g'] >= gas:
            reserve(state, minerals, 0, 'upgrade_' + str(upgrade))
    return ok(state, out)


# ---------------------------------------------------------------- queens

def assign_queens(obs, state):
    queens = ready(obs, [126])
    towns = ready(obs, TOWNS)
    owned = {}
    for key, town_tag in state['queens'].items():
        owned[str(town_tag)] = key
    for town in towns:
        if str(town['tag']) in owned:
            continue
        free = [q for q in queens if str(q['tag']) not in state['queens']]
        queen = nearest(free, town)
        if queen:
            state['queens'][str(queen['tag'])] = town['tag']
            owned[str(town['tag'])] = str(queen['tag'])


def transfuse(obs, state, out, queen):
    if queen['energy'] < 50:
        return False
    hostile = [e for e in obs['enemy_units'] if unit_weight(e) > 0]
    best = None
    for ally in nearby(obs['own_units'], queen, 7):
        if ally['tag'] == queen['tag'] or ally['is_flying'] or ally['is_structure']:
            continue
        if health(ally) >= 0.45 or ally['health_max'] - ally['health'] < 70:
            continue
        if state['heal_lock'].get(str(ally['tag']), 0) > state['now'] or not nearby(hostile, ally, 10):
            continue
        if best is None or health(ally) < health(best):
            best = ally
    if best and cast(state, out, queen, 1664, target(best)):
        state['heal_lock'][str(best['tag'])] = state['now'] + 3
        return True
    return False


def inject(obs, state, out, queen, town):
    if town is None or town['build_progress'] < 1 or queen['energy'] < 25:
        return False
    if INJECT_BUFF in town['buff_ids']:
        state['inject_buff_seen'] = True
        return False
    lock = 4 if state.get('inject_buff_seen') else 30
    if state['now'] - state['inject_at'].get(str(town['tag']), -999) < lock:
        return False
    if has_order(queen, [251]):
        return True
    if distance2(queen, town) > 144:
        command(state, out, queen, 'move', toward(obs, town, queen, 3, 0), False)
        return True
    if cast(state, out, queen, 251, target(town)):
        state['inject_at'][str(town['tag'])] = state['now']
        return True
    return False


def creep_tumor(obs, state, out, queen):
    if queen['energy'] < 50 or has_order(queen, [1694]):
        return False
    towns = ready(obs, TOWNS)
    home = nearest(towns, queen)
    if home is None or distance2(queen, home) > 225:
        return False
    key = str(queen['tag'])
    attempts = state['queen_tumor'].get(key, 0)
    goal = toward(obs, home, defense_direction(obs, state, home), 7 + (attempts % 3), LATERALS[attempts % len(LATERALS)])
    if any(u['is_structure'] and distance2(u, goal) < 6 for u in obs['own_units']):
        state['queen_tumor'][key] = attempts + 1
        return False
    if cast(state, out, queen, 1694, goal):
        state['queen_tumor'][key] = attempts + 1
        return True
    return False


def spread_tumors(obs, state, out):
    """Each burrowed tumor spreads once. A cast is confirmed when the tumor total grows;
    otherwise it is retried at 6 and then 4 range before the tumor is marked done."""
    now = state['now']
    enemy = state['map']['enemy']
    total = len(all_of(obs, CREEP_TUMORS))
    for tumor in units_of(obs, 137):
        key = str(tumor['tag'])
        record = state['tumors'].get(key)
        if record is None:
            state['tumors'][key] = {'n': 0, 'at': now, 'total': total}
            continue
        if record == 0 or now - record['at'] < 12:
            continue
        if (record['n'] > 0 and total > record['total']) or record['n'] >= 3:
            state['tumors'][key] = 0
            continue
        distance = [8, 6, 4][record['n']]
        goal = toward(obs, tumor, enemy, distance, LATERALS[record['n']])
        if cast(state, out, tumor, 1733, goal):
            record['n'] += 1
            record['at'] = now
            record['total'] = total


def queen_actions(obs, state):
    out = []
    assign_queens(obs, state)
    if any(INJECT_BUFF in t['buff_ids'] for t in ready(obs, TOWNS)):
        state['inject_buff_seen'] = True
    hostile =[e for e in obs['enemy_units'] if unit_weight(e) > 0 or (e['unit_type'] in WORKERS and not e['is_flying'])]
    towns = ready(obs, TOWNS)
    for queen in ready(obs, [126]):
        if busy(state, queen):
            continue
        threats = [e for e in nearby(hostile, queen, 10) if threatens(e, queen)]
        if health(queen) < 0.3 and threats:
            home = nearest(towns, queen)
            if home:
                command(state, out, queen, 'move', toward(obs, home, nearest(threats, queen), -4, 0), True)
            continue
        if transfuse(obs, state, out, queen):
            continue
        town = own_unit(obs, state['queens'].get(str(queen['tag'])))
        if inject(obs, state, out, queen, town):
            continue
        anchor = town or nearest(towns, queen)
        local = [e for e in nearby(hostile, anchor or queen, 14) if can_hit(queen, e)] if anchor else []
        if local:
            command(state, out, queen, 'attack', target(nearest(local, queen)), False)
            continue
        if town is None and not threats and creep_tumor(obs, state, out, queen):
            continue
        if anchor and distance2(queen, anchor) > 64 and not queen['orders']:
            command(state, out, queen, 'move', toward(obs, anchor, obs['map']['center'], 3, 0), False)
    spread_tumors(obs, state, out)
    return ok(state, out)


# ---------------------------------------------------------------- harvesting

def gas_targets(obs, state):
    per = state['plan']['gas_per_extractor']
    targets = {}
    towns = ready(obs, TOWNS)
    for gas in extractors_ready(obs):
        if nearby(towns, gas, 12):
            targets[gas['tag']] = per
    return targets


def mineral_for_base(obs, base, loads):
    fields = base['fields']
    if not fields:
        return None
    return min(fields, key=lambda f: (loads.get(f['tag'], 0), distance2(f, base), f['tag']))


def evacuate_workers(obs, state, out, drones):
    home = state['home']
    if not home or home['value'] < 2:
        return
    bases = mining_bases(obs)
    if len(bases) < 2:
        return
    threat_point = {'x': home['x'], 'y': home['y']}
    defenders = nearby(field_units(obs, state) + ready(obs, [126, 98]), threat_point, 14)
    threats = [e for e in obs['enemy_units'] if e['tag'] in home['tags']]
    ground_threat = sum(unit_weight(e) for e in threats if domains(e)[0] or domains(e)[2])
    if ground_threat <= 0 or useful_value(defenders, threats) >= ground_threat * 1.1:
        return
    danger = [b for b in bases if distance2(b, threat_point) <= 225]
    if not danger:
        return
    safest = max(bases, key=lambda b: distance2(b, threat_point))
    if distance2(safest, threat_point) <= 400:
        return
    fields = safest['fields']
    if not fields:
        return
    for drone in drones:
        if busy(state, drone) or str(drone['tag']) in state['evac']:
            continue
        if any(distance2(drone, b) <= 144 for b in danger) and nearby(threats, drone, 9):
            if command(state, out, drone, 'gather', target(fields[drone['tag'] % len(fields)]), True):
                state['evac'][str(drone['tag'])] = state['now'] + 15


def harvest_actions(obs, state):
    out = []
    now = state['now']
    drones = [d for d in units_of(obs, 104) if str(d['tag']) not in state['builders']]
    evacuate_workers(obs, state, out, drones)
    bases = [b for b in mining_bases(obs) if b['fields']]
    if not bases:
        return ok(state, out)
    home = state['home']
    if home:
        threat_point = {'x': home['x'], 'y': home['y']}
        safe_bases = [b for b in bases if distance2(b, threat_point) > 144] or bases
    else:
        safe_bases = bases
    gas = gas_targets(obs, state)
    gas_units = {g['tag']: g for g in extractors_ready(obs) if g['tag'] in gas}
    loads = {}
    mineral_tags = {}
    field_base = {}
    for base in bases:
        for field in base['fields']:
            mineral_tags[field['tag']] = True
            field_base[field['tag']] = base['tag']
    gathering_minerals = []
    for drone in drones:
        tag = order_target_tag(drone)
        if tag is not None:
            loads[tag] = loads.get(tag, 0) + 1
            if tag in mineral_tags and has_order(drone, GATHER_ABILITIES):
                gathering_minerals.append(drone)
    deficit = {}
    for base in bases:
        deficit[base['tag']] = base['ideal'] - base['assigned']
    # 1. Idle Drones always get work.
    for drone in drones:
        if drone['orders'] or busy(state, drone) or str(drone['tag']) in state['evac']:
            continue
        open_bases = [b for b in safe_bases if deficit.get(b['tag'], 0) > 0] or safe_bases
        base = nearest(open_bases, drone)
        field = mineral_for_base(obs, base, loads)
        if field and command(state, out, drone, 'gather', target(field), True):
            loads[field['tag']] = loads.get(field['tag'], 0) + 1
            deficit[base['tag']] = deficit.get(base['tag'], 0) - 1
    # 2. Gas staffing (one change per extractor per tick).
    for gas_tag, wanted in gas.items():
        extractor = gas_units[gas_tag]
        assigned = extractor['assigned_harvesters'] + (1 if str(gas_tag) in state['gas_pending'] else 0)
        if assigned < wanted:
            choices = [d for d in gathering_minerals if not busy(state, d) and str(d['tag']) not in state['moved']
                       and not any(b in CARRY_BUFFS for b in d['buff_ids'])]
            drone = nearest(choices, extractor)
            if drone and distance2(drone, extractor) <= 900 and command(state, out, drone, 'gather', target(extractor), True):
                state['gas_pending'][str(gas_tag)] = now
                state['moved'][str(drone['tag'])] = now + 8
                gathering_minerals = [d for d in gathering_minerals if d['tag'] != drone['tag']]
        elif extractor['assigned_harvesters'] > wanted:
            on_gas = [d for d in drones if order_target_tag(d) == gas_tag and not busy(state, d)
                      and 275 not in d['buff_ids'] and str(d['tag']) not in state['moved']]
            if on_gas:
                drone = on_gas[0]
                base = nearest(safe_bases, drone)
                field = mineral_for_base(obs, base, loads)
                if field and command(state, out, drone, 'gather', target(field), True):
                    state['moved'][str(drone['tag'])] = now + 8
                    loads[field['tag']] = loads.get(field['tag'], 0) + 1
    # 3. Saturation balance between bases.
    surplus = [b for b in bases if deficit.get(b['tag'], 0) < -2]
    needy = [b for b in safe_bases if deficit.get(b['tag'], 0) > 1]
    moves = 0
    for source in surplus:
        if not needy:
            break
        candidates = [d for d in gathering_minerals if field_base.get(order_target_tag(d)) == source['tag']
                      and not busy(state, d) and str(d['tag']) not in state['moved']
                      and 271 not in d['buff_ids']]
        for drone in candidates:
            if moves >= 2 or deficit.get(source['tag'], 0) >= -2 or not needy:
                break
            base = nearest(needy, drone)
            field = mineral_for_base(obs, base, loads)
            if field and command(state, out, drone, 'gather', target(field), True):
                state['moved'][str(drone['tag'])] = now + 10
                loads[field['tag']] = loads.get(field['tag'], 0) + 1
                deficit[source['tag']] += 1
                deficit[base['tag']] -= 1
                moves += 1
                needy = [b for b in needy if deficit.get(b['tag'], 0) > 1]
    return ok(state, out)


# ---------------------------------------------------------------- scouting

def air_danger(obs, unit, radius):
    return [e for e in nearby(obs['enemy_units'], unit, radius) if domains(e)[1]]


def overlord_scouting(obs, state, out):
    now = state['now']
    slots = state['map']['slots']
    start = state['map']['start']
    taken = {}
    for key, slot in state['ovl'].items():
        taken[str(slot)] = key
    overlords = [u for u in ready(obs, [106]) if not busy(state, u) and not has_order(u, [1448])]
    for unit in overlords:
        key = str(unit['tag'])
        danger = air_danger(obs, unit, 11)
        if danger:
            slot = state['ovl'].pop(key, None)
            if slot is not None:
                state['slot_back'][str(slot)] = now + 60
                taken.pop(str(slot), None)
            command(state, out, unit, 'move', toward(obs, unit, nearest(danger, unit), -10, 0), True)
            continue
        if key not in state['ovl']:
            free = [i for i in range(len(slots)) if str(i) not in taken and str(i) not in state['slot_back']]
            if not free:
                continue
            choice = free[0] if free[0] <= 1 else min(free[:4], key=lambda i: distance2(slots[i], unit))
            state['ovl'][key] = choice
            taken[str(choice)] = key
        goal = slots[state['ovl'][key]]
        if distance2(unit, goal) > 4:
            command(state, out, unit, 'move', goal, False)


def next_patrol_site(obs, state, unit):
    sites = state['map']['sites']
    towns = all_of(obs, TOWNS)
    candidates = [i for i in range(len(sites)) if not nearby(towns, sites[i], 8)]
    if not candidates:
        return None
    return min(candidates, key=lambda i: (state['visits'][i], distance2(sites[i], unit)))


def ling_scouting(obs, state, out):
    now = state['now']
    sites = state['map']['sites']
    hostile = [e for e in obs['enemy_units'] if unit_weight(e) > 0 and can_hit(e, {'is_flying': False})]
    wanted = 1 if now < 300 else 2
    if state['phase'] == 'end_game':
        wanted = 4
    lings = ready(obs, [105])
    for unit in lings:
        if len(state['lings']) >= wanted:
            break
        key = str(unit['tag'])
        if key in state['lings']:
            continue
        first = not state.get('first_scout_sent')
        route = []
        if first:
            enat = sites[state['map']['enemy_natural']]
            route = [[enat['x'], enat['y']], [state['map']['enemy']['x'], state['map']['enemy']['y']]]
            state['first_scout_sent'] = True
        state['lings'][key] = {'r': route, 'i': 0, 'site': None, 'at': now}
    for key, record in list(state['lings'].items()):
        unit = own_unit(obs, int(key))
        if unit is None:
            state['lings'].pop(key)
            continue
        if busy(state, unit):
            continue
        danger = nearby(hostile, unit, 8)
        if danger:
            if record['site'] is not None:
                state['visits'][record['site']] = now
                record['site'] = None
            if record['i'] < len(record['r']):
                record['i'] += 1
            command(state, out, unit, 'move', toward(obs, unit, nearest(danger, unit), -9, 0), True)
            continue
        if record['i'] < len(record['r']):
            goal = point(obs, record['r'][record['i']][0], record['r'][record['i']][1])
            if distance2(unit, goal) <= 16:
                record['i'] += 1
            else:
                command(state, out, unit, 'move', goal, False)
            continue
        if record['site'] is None or distance2(unit, sites[record['site']]) <= 25:
            if record['site'] is not None:
                state['visits'][record['site']] = now
            record['site'] = next_patrol_site(obs, state, unit)
        if record['site'] is not None:
            command(state, out, unit, 'move', point(obs, sites[record['site']]['x'], sites[record['site']]['y']), False)


def scout_actions(obs, state):
    out = []
    overlord_scouting(obs, state, out)
    ling_scouting(obs, state, out)
    return ok(state, out)


# ---------------------------------------------------------------- army doctrine

def gather_point(obs, state):
    towns = ready(obs, TOWNS) or all_of(obs, TOWNS)
    enemy = state['map']['enemy']
    if not towns:
        return point(obs, state['map']['start']['x'], state['map']['start']['y'])
    front = min(towns, key=lambda t: (distance2(t, enemy), t['tag']))
    return toward(obs, front, obs['map']['center'], 7, 0)


def set_mode(state, mode, reason):
    army = state['army']
    if army['mode'] != mode:
        army['mode'] = mode
        army['mode_at'] = state['now']
        if mode == 'retreat':
            army['retreats'] += 1
    army['reason'] = reason


def launch_ready(obs, state, field_value, field_supply):
    now = state['now']
    army = state['army']
    est = state['enemy_est']['value']
    if now < army['block_until'] or state['home'] is not None:
        return None
    if obs['supply_used'] >= 180 and field_supply >= 40:
        return 'maxed'
    if state['intel']['early_threat']:
        return None
    stale = est < 4
    economy = state['plan']['workers'] >= LAUNCH_MIN_WORKERS
    if now >= 330 and economy and field_supply >= 36 and not stale and field_value >= 1.35 * est:
        return 'stronger_than_remembered'
    if now >= 330 and economy and stale and field_supply >= 60:
        return 'no_information_supply_floor'
    if now >= 540 and field_supply >= 70 and field_value >= 0.8 * est:
        return 'timing_supply'
    if now >= 900 and field_supply >= 50 and field_value >= 1.1 * est:
        return 'late_stronger_than_remembered'
    return None


def objective_candidates(obs, state, origin):
    now = state['now']
    army = state['army']
    rows = []
    for key, b in state['enemy_buildings'].items():
        if 'b' + key in army['obj_backoff']:
            continue
        factor = 0.7 if b['t'] in TOWNS else 1.0
        rows.append({'key': 'b' + key, 'x': b['x'], 'y': b['y'], 'score': dist(b, origin) * factor, 'kind': 'building'})
    if rows:
        return sorted(rows, key=lambda r: (r['score'], r['key']))
    sites = state['map']['sites']
    enemy = state['map']['enemy']
    towns = all_of(obs, TOWNS)
    for i in range(len(sites)):
        key = 's' + str(i)
        if key in army['obj_backoff'] or nearby(towns, sites[i], 8):
            continue
        recent = now - state['visits'][i] < 90
        rows.append({'key': key, 'x': sites[i]['x'], 'y': sites[i]['y'],
                     'score': (1000 if recent else 0) + dist(sites[i], enemy), 'kind': 'site'})
    return sorted(rows, key=lambda r: (r['score'], r['key']))


def choose_objective(obs, state, origin, force):
    army = state['army']
    now = state['now']
    current = army['obj']
    if current and not force and now - army['obj_at'] < 4:
        return current
    candidates = objective_candidates(obs, state, origin)
    if not candidates:
        enemy = state['map']['enemy']
        candidates = [{'key': 'enemy_start', 'x': enemy['x'], 'y': enemy['y'], 'score': 0, 'kind': 'site'}]
    best = candidates[0]
    if current and not force and current['key'] != best['key']:
        still = [c for c in candidates if c['key'] == current['key']]
        if still and still[0]['score'] <= best['score'] * 1.3:
            best = still[0]
    if not current or current['key'] != best['key']:
        army['obj_best'] = None
        army['obj_progress_at'] = now
    army['obj'] = {'key': best['key'], 'x': best['x'], 'y': best['y'], 'kind': best['kind']}
    army['obj_at'] = now
    return army['obj']


def objective_progress(obs, state, center):
    army = state['army']
    obj = army['obj']
    if obj is None:
        return
    now = state['now']
    d = dist(center, obj)
    if army['obj_best'] is None or d < army['obj_best'] - 3:
        army['obj_best'] = d
        army['obj_progress_at'] = now
    reached = d <= 7
    nothing = not [e for e in obs['enemy_units'] if e['is_structure'] and distance2(e, obj) <= 144]
    if reached and nothing and obj['kind'] == 'site':
        army['obj_backoff'][obj['key']] = now + 60
        choose_objective(obs, state, center, True)
    elif now - army['obj_progress_at'] > 25:
        army['obj_backoff'][obj['key']] = now + 60
        choose_objective(obs, state, center, True)


def contact_enemies(obs, state, units, center):
    if not units:
        return []
    spread = max([dist(u, center) for u in units] + [0])
    candidates = nearby([e for e in obs['enemy_units'] if unit_weight(e) > 0], center, spread + 13)
    rows = [e for e in candidates if any(distance2(e, u) <= 169 for u in units)]
    tags = {}
    for e in rows:
        tags[e['tag']] = True
    now = state['now']
    for key, m in state['enemy_units'].items():
        if int(key) in tags or now - m['seen'] > 5 or m['t'] in NO_WEIGHT or m['t'] in WORKERS:
            continue
        if distance2(m, center) <= 196 and int(key) not in obs['ix']['enemy_tags']:
            rows.append({'tag': int(key), 'unit_type': m['t'], 'x': m['x'], 'y': m['y'],
                         'health': m['hp'], 'health_max': 1, 'is_flying': m['fly'], 'is_structure': False,
                         'remembered': True})
    return rows


def local_ratio(own_units, enemies):
    if not enemies:
        return 999
    centroid = mean_point(enemies, enemies[0])
    allies = nearby(own_units, centroid, 16)
    enemy_value = relevant_value(nearby(enemies, centroid, 16) or enemies, allies or own_units)
    own_value = useful_value(allies, enemies)
    if enemy_value <= 0:
        return 999
    return own_value / enemy_value


def choose_weapon_target(unit, enemies, packets):
    """Parent overkill-budget focus fire: Banelings, dangerous casters/ranged, then weak targets."""
    candidates = [e for e in enemies if can_hit(unit, e) and not e.get('remembered')]
    candidates.sort(key=lambda e: (e['unit_type'] != 9, unit_weight(e) <= 0,
                                   e['unit_type'] not in [107, 126, 114, 111, 499, 503, 108, 688],
                                   e['unit_type'] in WORKERS, e['health'] + e.get('shield', 0),
                                   distance2(unit, e), e['tag']))
    for enemy in candidates:
        key = enemy['tag']
        budget = 1.25 * (enemy['health'] + enemy.get('shield', 0))
        if packets.get(key, 0) >= budget:
            continue
        packets[key] = packets.get(key, 0) + {105: 5, 110: 16, 107: 12, 688: 16, 126: 8, 112: 14}.get(unit['unit_type'], 8)
        return enemy
    return None


def ravager_bile(obs, state, out, unit, enemies):
    """Parent bile rules: stationary/structure/burrowed or clumped targets, own units clear."""
    if state['now'] - state['bile'].get(str(unit['tag']), -999) < 7:
        return False
    recent = [p for p in state.setdefault('bile_points', []) if state['now'] - p['at'] < 2]
    state['bile_points'] = recent
    memory = state['enemy_units']
    candidates = []
    for e in nearby(enemies, unit, 9):
        if e.get('remembered') or len(nearby(recent, e, 1.5)) >= 2:
            continue
        row = memory.get(str(e['tag']), {})
        stationary = e['is_structure'] or state['now'] - row.get('ss', state['now']) >= 1
        clump = len(nearby(enemies, e, 2)) >= 3
        if not (stationary and (e['unit_type'] in [503, 98, 126, 493, 494] or e['is_structure'] or clump)):
            continue
        if any(distance2(u, e) < 6.25 for u in obs['own_units'] if not u['is_flying']):
            continue
        candidates.append(e)
    if not candidates:
        return False
    candidates.sort(key=lambda e: (e['unit_type'] != 503, e['unit_type'] != 98, not e['is_structure'], e['tag']))
    if cast(state, out, unit, 2338, position(candidates[0])):
        state['bile'][str(unit['tag'])] = state['now']
        state['bile_points'].append({'x': candidates[0]['x'], 'y': candidates[0]['y'], 'at': state['now']})
        return True
    return False


def ranged_spacing(obs, state, out, unit, enemies, allies):
    if unit['unit_type'] not in [107, 688]:
        return False
    melee = [e for e in nearby(enemies, unit, 2.5) if e['unit_type'] in MELEE]
    screen = [u for u in nearby(allies, unit, 8) if u['unit_type'] == 110 and health(u) >= 0.4]
    if melee and screen:
        goal = toward(obs, unit, mean_point(melee, unit), -3, 0)
        return command(state, out, unit, 'move', goal, True)
    return False


def ranged_leading(obs, state, out, unit, roaches, centroid):
    """Hydralisks/Ravagers do not lead the Roach line toward the enemy by more than 3."""
    if unit['unit_type'] not in [107, 688] or len(roaches) < 3:
        return False
    front = min(dist(r, centroid) for r in roaches)
    if dist(unit, centroid) < front - 3:
        anchor = mean_point(roaches, unit)
        return command(state, out, unit, 'move', point(obs, anchor['x'], anchor['y']), False)
    return False


def corruptor_control(obs, state, out, unit, enemies, units, fallback, packets):
    """Corruptors only engage air targets covered by Hydralisks/Queens; otherwise stay with the army."""
    cover = [u for u in units if u['unit_type'] in [107, 126]] + ready(obs, [126])
    air = [e for e in enemies if e['is_flying'] and not e.get('remembered') and nearby(cover, e, 8)]
    victim = choose_weapon_target(unit, air, packets)
    if victim:
        return command(state, out, unit, 'attack', target(victim), False)
    anchor = mean_point([u for u in units if u['unit_type'] != 112], fallback)
    return command(state, out, unit, 'move', point(obs, anchor['x'], anchor['y']), False)


def fight_control(obs, state, out, units, enemies, fallback):
    packets = {}
    if not enemies:
        for unit in units:
            command(state, out, unit, 'attack', fallback, False)
        return
    centroid = mean_point(enemies, fallback)
    roaches = [u for u in units if u['unit_type'] == 110]
    ordered = sorted(units, key=lambda u: (u['unit_type'] not in [110, 105], u['tag']))
    for unit in ordered:
        if busy(state, unit):
            continue
        local = nearby(enemies, unit, 11)
        if unit['unit_type'] == 112:
            corruptor_control(obs, state, out, unit, enemies, units, fallback, packets)
            continue
        if unit['unit_type'] == 688 and ravager_bile(obs, state, out, unit, local):
            continue
        if unit['unit_type'] == 105:
            banes = [e for e in nearby(enemies, unit, 8) if e['unit_type'] == 9]
            if banes:
                command(state, out, unit, 'move', toward(obs, unit, nearest(banes, unit), -6, 0), True)
                continue
        if ranged_spacing(obs, state, out, unit, local, units):
            continue
        if not local and ranged_leading(obs, state, out, unit, roaches, centroid):
            continue
        victim = choose_weapon_target(unit, local, packets)
        if victim:
            command(state, out, unit, 'attack', target(victim), False)
        else:
            command(state, out, unit, 'attack', point(obs, centroid['x'], centroid['y']), False)


def advance_control(obs, state, out, units, center, objective):
    total = max(1, army_supply(units))
    near = army_supply(nearby(units, center, 12))
    compact = near >= 0.65 * total
    goal = point(obs, objective['x'], objective['y'])
    center_d = dist(center, objective)
    for unit in units:
        if busy(state, unit):
            continue
        if unit['unit_type'] == 112:
            command(state, out, unit, 'move', center, False)
            continue
        if not compact and dist(unit, objective) < center_d - 8:
            command(state, out, unit, 'attack', center, False)
        else:
            command(state, out, unit, 'attack', goal, False)


def static_defense_value(obs, loc):
    return force_value(nearby(ready(obs, [126]), loc, 15)) + force_value(nearby(ready(obs, [98]), loc, 11))


def defend_control(obs, state, out, units):
    home = state['home']
    loc = point(obs, home['x'], home['y'])
    threats = [e for e in obs['enemy_units'] if e['tag'] in home['tags']]
    statics = nearby(ready(obs, [98, 126]), loc, 15)
    ratio = (useful_value(units + statics, threats) / max(0.1, relevant_value(threats, units + statics)))
    if ratio >= 0.8 or not units:
        fight_control(obs, state, out, units, threats, loc)
        return
    base = own_unit(obs, home['base'])
    spines = ready(obs, [98])
    anchor_source = nearest(spines, base) if base and spines and distance2(nearest(spines, base), base) < 225 else base
    anchor = toward(obs, anchor_source, loc, -2, 0) if anchor_source else loc
    for unit in units:
        local = nearby(threats, unit, 7)
        if local:
            fight_control(obs, state, out, [unit], local, anchor)
        else:
            command(state, out, unit, 'attack', anchor, False)


def detection_points(obs, state, focus):
    """[R7] Where Overseers are needed: the main fight focus first, then the split squad and a
    home fight while the army is away. A known burrowed Lurker (503) near a point pulls the
    detector onto it (detection range 11)."""
    points = [focus]
    army = state['army']
    if army['split']:
        squad = [u for u in ready(obs, FIELD_TYPES) if u['tag'] in army['split']]
        if squad:
            points.append(mean_point(squad, focus))
    if state['home'] and army['mode'] == 'attack':
        points.append(point(obs, state['home']['x'], state['home']['y']))
    lurkers = [m for m in state['enemy_units'].values() if m['t'] in [502, 503]]
    lurkers += [e for e in obs['enemy_units'] if e['unit_type'] in [502, 503]]
    result = []
    for p in points:
        close = nearby(lurkers, p, 16)
        if close:
            spot = nearest(close, p)
            result.append(toward(obs, {'x': spot['x'], 'y': spot['y']}, p, 4, 0))
        else:
            result.append(toward(obs, p, state['map']['start'], 3, 0))
    return result


def overseer_control(obs, state, out, focus):
    goals = detection_points(obs, state, focus)
    overseers = sorted(ready(obs, [129]), key=lambda u: u['tag'])
    for i in range(len(overseers)):
        unit = overseers[i]
        if busy(state, unit):
            continue
        danger = air_danger(obs, unit, 7)
        if danger and (health(unit) < 0.7 or len(danger) >= 3):
            command(state, out, unit, 'move', toward(obs, unit, nearest(danger, unit), -6, 0), True)
            continue
        goal = goals[i % len(goals)]
        if distance2(unit, goal) > 9:
            command(state, out, unit, 'move', goal, False)


def manage_waves(obs, state, out, field, main_tags, center, gather):
    """Reinforcements gather, depart as waves, join on arrival."""
    army = state['army']
    now = state['now']
    joining = [u for u in field if u['tag'] in army['joining']]
    waiting = [u for u in field if u['tag'] not in main_tags and u['tag'] not in army['joining']
               and u['tag'] not in army['split']]
    for unit in joining:
        if distance2(unit, center) <= 196:
            army['joining'] = [t for t in army['joining'] if t != unit['tag']]
            army['main'].append(unit['tag'])
    joining = [u for u in joining if u['tag'] in army['joining']]
    if joining:
        wave_center = mean_point(joining, center)
        threats = contact_enemies(obs, state, joining, wave_center)
        if threats and local_ratio(joining, threats) < 0.8:
            army['joining'] = []
            for unit in joining:
                command(state, out, unit, 'move', gather, True)
        else:
            for unit in joining:
                local = nearby(threats, unit, 10)
                if local:
                    fight_control(obs, state, out, [unit], local, center)
                else:
                    command(state, out, unit, 'attack', center, False)
    if not waiting:
        army['wait_since'] = None
        return
    if army['wait_since'] is None:
        army['wait_since'] = now
    gathered = nearby(waiting, gather, 12)
    release = army_supply(gathered) >= 8 or (gathered and now - army['wait_since'] >= 25)
    if release and dist(center, gather) > 25:
        for unit in gathered:
            army['joining'].append(unit['tag'])
            command(state, out, unit, 'attack', center, False)
        army['wait_since'] = None
        waiting = [u for u in waiting if u['tag'] not in army['joining']]
    home = state['home']
    for unit in waiting:
        if home and distance2(unit, home) <= 900:
            threats = [e for e in obs['enemy_units'] if e['tag'] in home['tags']]
            fight_control(obs, state, out, [unit], nearby(threats, unit, 10), point(obs, home['x'], home['y']))
        else:
            command(state, out, unit, 'attack', gather, False)


def manage_split(obs, state, out, main, center, field_value):
    """End-game second prong toward a distant objective."""
    army = state['army']
    est = state['enemy_est']['value']
    split_units = [u for u in ready(obs, FIELD_TYPES) if u['tag'] in army['split']]
    supply_total = army_supply(main) + army_supply(split_units)
    eligible = state['phase'] in ['late_game', 'end_game'] and field_value >= 2.5 * max(est, 1) \
        and supply_total >= 60
    keep = field_value >= 1.8 * max(est, 1)
    if split_units and (not keep or army_supply(split_units) < 8):
        for unit in split_units:
            army['main'].append(unit['tag'])
        army['split'] = []
        army['split_obj'] = None
        return main + split_units
    if not split_units and eligible and army['obj']:
        candidates = [c for c in objective_candidates(obs, state, center)
                      if distance2(c, army['obj']) >= 900]
        if not candidates:
            return main
        goal = candidates[0]
        quota = 0.35 * army_supply(main)
        chosen = []
        for unit in sorted(main, key=lambda u: (u['unit_type'] != 110, distance2(u, goal), u['tag'])):
            if army_supply(chosen) >= quota:
                break
            chosen.append(unit)
        army['split'] = [u['tag'] for u in chosen]
        army['split_obj'] = {'key': goal['key'], 'x': goal['x'], 'y': goal['y'], 'kind': goal['kind']}
        army['main'] = [t for t in army['main'] if t not in army['split']]
        split_units = chosen
        main = [u for u in main if u['tag'] not in army['split']]
    if split_units:
        obj = army['split_obj']
        squad_center = cluster_center(split_units, obj)
        if obj and distance2(squad_center, obj) <= 49 and not [e for e in obs['enemy_units']
                                                               if e['is_structure'] and distance2(e, obj) <= 144]:
            army['obj_backoff'][obj['key']] = state['now'] + 60
            options = [c for c in objective_candidates(obs, state, squad_center)
                       if not army['obj'] or distance2(c, army['obj']) >= 400]
            army['split_obj'] = {'key': options[0]['key'], 'x': options[0]['x'], 'y': options[0]['y'],
                                 'kind': options[0]['kind']} if options else None
            obj = army['split_obj']
        threats = contact_enemies(obs, state, split_units, squad_center)
        if threats and local_ratio(split_units, threats) < 1.0:
            for unit in split_units:
                army['main'].append(unit['tag'])
                command(state, out, unit, 'move', center, True)
            army['split'] = []
            army['split_obj'] = None
        elif threats:
            fight_control(obs, state, out, split_units, threats, squad_center)
        elif obj:
            advance_control(obs, state, out, split_units, squad_center, obj)
    return main


def army_actions(obs, state):
    out = []
    army = state['army']
    now = state['now']
    field = field_units(obs, state)
    field_value = force_value(field)
    field_supply = army_supply(field)
    gather = gather_point(obs, state)
    home = state['home']
    mode = army['mode']
    if home:
        loc = point(obs, home['x'], home['y'])
        static_value = static_defense_value(obs, loc)
        defend_needed = home['value'] > 0.6 * static_value
        if defend_needed and mode in ['gather', 'retreat', 'defend']:
            set_mode(state, 'defend', 'home_threat')
        elif defend_needed and mode == 'attack':
            recall = home['value'] >= 0.25 * max(1, field_value) or home['damaged']
            if recall:
                set_mode(state, 'defend', 'home_threat_recall')
                army['joining'] = []
                army['split'] = []
                army['commit_at'] = None
    elif mode == 'defend' and now - state['home_threat_at'] >= 8:
        set_mode(state, 'gather', 'home_quiet')
    mode = army['mode']
    if mode == 'gather':
        kind = launch_ready(obs, state, field_value, field_supply)
        if kind:
            army['main'] = [u['tag'] for u in field]
            army['joining'] = []
            army['launch_value'] = field_value
            army['peak_value'] = field_value
            army['commit_at'] = None
            army['bad_since'] = None
            army['launches'] += 1
            army['obj'] = None
            set_mode(state, 'attack', 'launch_' + kind)
            mode = 'attack'
    if mode == 'attack':
        attack_control(obs, state, out, field, field_value, gather)
    elif mode == 'retreat':
        main = [u for u in field if u['tag'] in army['main'] or u['tag'] in army['joining']]
        arrived = army_supply(nearby(main, gather, 15)) >= 0.6 * max(1, army_supply(main))
        if not main or arrived or now - army['mode_at'] >= 30:
            army['main'] = []
            army['joining'] = []
            army['split'] = []
            set_mode(state, 'gather', 'retreat_complete')
        for unit in field:
            command(state, out, unit, 'move', gather, False)
    elif mode == 'defend':
        army['main'] = [u['tag'] for u in field]
        if state['home']:
            defend_control(obs, state, out, field)
        else:
            for unit in field:
                command(state, out, unit, 'attack', gather, False)
    focus = gather
    if army['mode'] == 'gather':
        army['main'] = [u['tag'] for u in field]
        contact_point = gather_contact(obs, state, out, field, gather)
        if contact_point is not None:
            focus = contact_point
    if army['mode'] == 'attack':
        main_units = [u for u in field if u['tag'] in army['main']]
        if main_units:
            focus = cluster_center([u for u in main_units if not u['is_flying']] or main_units, gather)
    elif army['mode'] == 'defend' and state['home']:
        focus = point(obs, state['home']['x'], state['home']['y'])
    overseer_control(obs, state, out, focus)
    return ok(state, out)


def gather_contact(obs, state, out, field, gather):
    """[R9] Enemies reaching the gather point are fought by the whole gathered army when it
    is not outmatched (queens and spines nearby count); otherwise the army falls back toward
    the main so reinforcements are not fed one by one. Returns the contact point or None."""
    hostile = [e for e in obs['enemy_units'] if unit_weight(e) > 0]
    near_gather = nearby(hostile, gather, 16)
    if not near_gather:
        for unit in field:
            local = nearby(hostile, unit, 9)
            if local:
                fight_control(obs, state, out, [unit], local, gather)
            else:
                command(state, out, unit, 'attack', gather, False)
        return None
    contact_center = mean_point(near_gather, gather)
    support = nearby(ready(obs, [126, 98]), contact_center, 15)
    defenders = field + support
    ratio = useful_value(defenders, near_gather) / max(0.1, relevant_value(near_gather, defenders))
    if ratio >= 0.75:
        fight_control(obs, state, out, field, near_gather, contact_center)
        return contact_center
    start = state['map']['start']
    fallback = toward(obs, gather, start, min(14, dist(gather, start)), 0)
    for unit in field:
        command(state, out, unit, 'move', fallback, False)
    return contact_center


def attack_control(obs, state, out, field, field_value, gather):
    army = state['army']
    now = state['now']
    main = [u for u in field if u['tag'] in army['main']]
    if not main:
        set_mode(state, 'gather', 'main_group_empty')
        return
    ground = [u for u in main if not u['is_flying']] or main
    center = cluster_center(ground, gather)
    main = manage_split(obs, state, out, main, center, field_value)
    ground = [u for u in main if not u['is_flying']] or main
    center = cluster_center(ground, gather)
    value = force_value(main)
    army['peak_value'] = max(army['peak_value'], value)
    choose_objective(obs, state, center, army['obj'] is None)
    enemies = contact_enemies(obs, state, main, center)
    trading = obs['supply_used'] >= 170 and obs['minerals'] >= 1000
    commit_threshold = 0.8 if trading else 1.0
    abort_threshold = 0.45 if trading else 0.55
    if enemies:
        ratio = local_ratio(main, enemies)
        army['last_contact'] = now
        army['last_ratio'] = ratio
        if army['commit_at'] is None:
            if ratio >= commit_threshold:
                army['commit_at'] = now
                army['bad_since'] = None
            else:
                retreat(state, 'uncommitted_contact_unfavorable')
                return
        if ratio < abort_threshold:
            if army['bad_since'] is None:
                army['bad_since'] = now
            if now - army['bad_since'] >= 2:
                retreat(state, 'committed_fight_lost')
                return
        else:
            army['bad_since'] = None
        set_mode(state, 'attack', 'engage')
        fight_control(obs, state, out, main, enemies, point(obs, army['obj']['x'], army['obj']['y']))
    else:
        if army['commit_at'] is not None and now - army['last_contact'] > 4:
            army['commit_at'] = None
            army['bad_since'] = None
        weak = value < 0.45 * army['launch_value']
        if weak and not trading:
            retreat(state, 'main_group_depleted')
            return
        objective_progress(obs, state, center)
        set_mode(state, 'attack', 'advance')
        advance_control(obs, state, out, main, center, army['obj'])
    manage_waves(obs, state, out, field, army['main'], center, gather)


def retreat(state, reason):
    army = state['army']
    army['commit_at'] = None
    army['bad_since'] = None
    army['block_until'] = state['now'] + 20
    set_mode(state, 'retreat', reason)


CONDITIONS = {}
ACTIONS = {'observe_world': observe_world, 'plan_strategy': plan_strategy, 'supply_actions': supply_actions,
           'safety_production': safety_production, 'build_actions': build_actions,
           'research_actions': research_actions, 'production_actions': production_actions,
           'queen_actions': queen_actions, 'harvest_actions': harvest_actions,
           'scout_actions': scout_actions, 'army_actions': army_actions}
