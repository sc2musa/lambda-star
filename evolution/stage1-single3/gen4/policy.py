"""stage1-single3-gen4: safe roach opening, roach/ravager/hydra middle game,
hive/ultralisk late game, value-based attack and retreat, expansion hunting to finish.

Changes from stage1-single3-gen2 (8/8 wins vs Harder Zerg, retained otherwise):
- C1 caster focus fire: every first big fight met 2-6 Infestors, 2 Vipers and/or 2 Lurkers
  that the a-move never prioritised. Hydras, roaches and ravagers in range now focus
  Infestors, Vipers, Lurkers, Swarm Hosts and Banelings with a per-target damage budget
  (no overkill) and drop a target that runs out of reach (assign_focus_fire).
- Everything else (opening, economy, tech, composition, floors, defence, attack timing,
  hunt finish, scouting, abilities, state pruning) is stage1-single3-gen2 unchanged.

Changes in stage1-single3-gen2 from stage1-single3-gen1 (seeds 700400001/700400004):
unfinished hatcheries no longer count as supply (60 s supply block before 5:00), gas
workers follow the gas bank with hysteresis, the army floor continues through 10:00 to
meet the Harder 8:20-9:30 roach/hydra attack, the defence masses at a hold point instead
of feeding units one by one, and a watch zergling observes the enemy attack path.

Pure behavior-tree leaves that emit intents; PolicyZerg submits them through python-sc2.
SUCCESS only means that intents were proposed, never that the engine accepted them.
State collections are keyed by live unit tags or by a fixed, finite set of keys and are
pruned every tick in prune_state / reconcile_* functions.
"""
POLICY_API_VERSION = 1
UNIT_TYPES = [104, 105, 106, 89, 86, 151, 103, 116, 100, 101, 88, 97, 91, 90, 126, 110, 107, 688, 687, 129, 128, 99, 98, 94, 92, 112, 87, 138, 137, 502, 503, 114, 108, 9, 118, 117, 109, 102, 8, 111, 499, 93, 504, 96]

HATCH = 86
LAIR = 100
HIVE = 101
DRONE = 104
OVERLORD = 106
OVERSEER = 129
QUEEN = 126
LING = 105
ROACH = 110
RAVAGER = 688
HYDRA = 107
ULTRA = 109
CORRUPTOR = 112
LARVA = 151
EGG = 103
POOL = 89
EXTRACTOR = 88
WARREN = 97
EVO = 90
DEN = 91
PIT = 94
SPIRE = 92
CAVERN = 93
SPINE = 98
SPORE = 99
TUMOR_BURROWED = 137

TOWNHALLS = [86, 100, 101]
ARMY_TYPES = [105, 110, 688, 107, 109, 112]
LARVA_ABILITY = {104: 1342, 105: 1343, 106: 1344, 107: 1345, 108: 1346, 109: 1348, 110: 1351, 111: 1352, 112: 1353}
BUILD_ABILITY = {86: 1152, 88: 1154, 89: 1155, 90: 1156, 91: 1157, 92: 1158, 93: 1159, 94: 1160, 97: 1165, 98: 1166, 99: 1167}
STRUCTURE_COST = {86: [300, 0], 88: [25, 0], 89: [200, 0], 90: [75, 0], 91: [100, 100], 92: [200, 200], 93: [150, 200], 94: [100, 100], 97: [150, 0], 98: [100, 0], 99: [75, 0]}
UNIT_COST = {104: [50, 0, 1], 105: [50, 0, 1], 106: [100, 0, 0], 107: [100, 50, 2], 109: [275, 200, 6], 110: [75, 25, 2], 112: [150, 100, 2], 126: [150, 0, 2]}
SUPPLY_OF = {104: 1, 105: 0.5, 126: 2, 110: 2, 688: 3, 107: 2, 109: 6, 112: 2, 108: 2, 114: 4, 9: 0.5, 111: 2, 502: 3, 503: 3, 494: 3, 499: 3, 118: 2, 117: 2, 119: 0.5, 125: 2, 131: 6, 690: 3, 127: 2, 115: 0.5, 493: 3}
POWER = {105: 25, 9: 45, 110: 100, 688: 180, 107: 140, 109: 520, 112: 200, 108: 180, 114: 450, 111: 220, 502: 300, 503: 330, 494: 200, 499: 250, 126: 150, 98: 170, 99: 110, 489: 15, 693: 15, 289: 8, 898: 25, 118: 100, 117: 140, 119: 25, 125: 150, 131: 520, 690: 180, 127: 220, 115: 45, 493: 200, 139: 110, 140: 70}
HITS_GROUND = [105, 9, 110, 688, 107, 109, 108, 114, 111, 502, 503, 494, 499, 126, 98, 489, 693, 289, 898, 118, 117, 119, 125, 131, 690, 127, 115, 493, 139]
HITS_AIR = [107, 108, 112, 111, 499, 126, 99, 898, 117, 125]
ANTI_AIR_THREATS = [107, 108, 112, 126, 99, 499, 111, 117, 125]
ENEMY_IGNORE = [103, 151, 87, 137, 138, 12, 13, 14, 15, 16, 17, 8, 113, 128, 687, 501, 892, 150, 824]
STATIC_TARGETS = [98, 99, 139, 140, 503, 493, 494, 114]
AIR_TARGETS = [108, 112, 114, 499, 106, 129, 893, 1912]
MOVE_ABILITIES = [16, 3794]
ATTACK_ABILITIES = [23, 3674]
GATHER_ABILITIES = [1183, 3666]
RETURN_ABILITIES = [1184, 3667]
INJECT = 251
CREEP_QUEEN = 1694
CREEP_TUMOR = 1733
TRANSFUSE = 1664
BILE = 2338
# Focus-fire priorities for visible enemy casters and splash/siege units (higher first):
# Infestor 111, Viper 499, burrowed Lurker 503, Lurker 502, Swarm Host 494, Baneling 9.
FOCUS_PRIORITY = {111: 3.0, 499: 3.0, 503: 2.8, 502: 2.6, 494: 2.2, 9: 2.0}
# Damage of one attack of each focusing shooter (hydra 12, roach 16, ravager 16) and its
# base range; the budget assumes two attacks per shooter before the target dies or moves.
FOCUS_DAMAGE = {107: 12, 110: 16, 688: 16}
FOCUS_RANGE = {107: 5.0, 110: 4.0, 688: 6.0}
GROOVED_SPINES = 134
MISSILE_UPGRADES = [59, 60, 61]
# [upgrade id, producer types, minerals, gas, required town tier (0 none, 1 lair, 2 hive), prerequisite upgrade, earliest second]
RESEARCH_PLAN = [[2, [97], 100, 100, 1, 0, 0], [59, [90], 100, 100, 0, 0, 0], [56, [90], 150, 150, 0, 0, 0],
                 [134, [91], 100, 100, 0, 0, 0], [135, [91], 100, 100, 0, 0, 0], [66, [89], 100, 100, 0, 0, 480],
                 [62, [86], 100, 100, 0, 0, 540], [60, [90], 150, 150, 1, 59, 0], [57, [90], 225, 225, 1, 56, 0],
                 [4, [93], 150, 150, 0, 0, 0], [88, [93], 150, 150, 0, 0, 0], [61, [90], 200, 200, 2, 60, 0],
                 [58, [90], 300, 300, 2, 57, 0], [53, [90], 100, 100, 0, 0, 0], [54, [90], 150, 150, 1, 53, 0],
                 [55, [90], 200, 200, 2, 54, 0]]
MELEE_UPGRADES = [53, 54, 55]
# [game second, army value] prior for the unseen Harder Zerg army (calibrate from new replays).
ENEMY_ARMY_PRIOR = [[180, 0], [240, 600], [360, 1500], [480, 2800], [600, 4200], [720, 5600], [900, 6500], [1200, 7000]]
# [until game second, army supply] floor excluding queens; the last row applies afterwards.
# Harder army supply was 27-35 at 7:00, 39-50 at 8:00 and 54-63 at 9:00 in the replays;
# it attacked our natural at 8:22-9:30 in four of eight games.
ARMY_FLOOR_SCHEDULE = [[200, 0], [240, 8], [270, 14], [330, 20], [360, 24], [420, 30], [450, 36], [480, 42],
                       [510, 48], [540, 54], [600, 60], [660, 66], [99999, 72]]
DIRECTIONS = [[1, 0], [0.7071, 0.7071], [0, 1], [-0.7071, 0.7071], [-1, 0], [-0.7071, -0.7071], [0, -1], [0.7071, -0.7071]]


def initial_state():
    return {'now': 0.0, 'tick': 0, 'phase': 'opening',
            'mode': 'gather', 'mode_since': 0.0, 'mode_reason': 'start',
            'attack_supply': 0.0, 'retreat_until': -999.0, 'objective': None,
            'enemy': {}, 'enemy_losses': [], 'expo_seen': {}, 'expo_enemy': {}, 'cells': {}, 'hunt_target': None,
            'builds': {}, 'build_fail': {}, 'research': {},
            'roles': {}, 'queen_home': {}, 'casts': {}, 'injects': {}, 'tumors': {}, 'creep_attempts': {},
            'cmds': {}, 'posts': {}, 'post_danger': {}, 'flee': {}, 'gas_assign': {}, 'scout_route': {},
            'flags': {'early_pressure': False, 'pressure_at': -999.0, 'air_threat': False, 'air_at': -999.0,
                      'lurkers': False, 'lurker_at': -999.0, 'starve_since': None, 'scout_pairs': 0,
                      'enemy_air_share': 0.0, 'mutas': 0, 'broodlords': 0},
            'last_threat_at': -999.0, 'last_transfer_at': -999.0,
            'gas_level': 3, 'defend_commit_until': -999.0,
            'map_ready': False, 'natural_index': -1, 'enemy_natural_index': -1, 'start_index': -1,
            'enemy_start_index': -1, 'expansion_order': [], 'posts_plan': [],
            'ledger': {}, 'plan': {}}


def done(state, out):
    return {'status': 'SUCCESS', 'state': state, 'intents': out}


# ---------------------------------------------------------------- geometry

def d2(a, b):
    dx = a['x'] - b['x']
    dy = a['y'] - b['y']
    return dx * dx + dy * dy


def sqrt(value):
    if value <= 0:
        return 0.0
    guess = 1.0
    for step in range(40):
        if guess * guess >= value:
            break
        guess = guess * 2.0
    for step in range(7):
        guess = 0.5 * (guess + value / guess)
    return guess


def dist(a, b):
    return sqrt(d2(a, b))


def clamp_point(obs, x, y):
    width = obs['map']['width']
    height = obs['map']['height']
    return {'kind': 'point', 'x': float(max(1.0, min(width - 1.5, x))), 'y': float(max(1.0, min(height - 1.5, y)))}


def toward(obs, a, b, amount):
    dx = b['x'] - a['x']
    dy = b['y'] - a['y']
    length = sqrt(dx * dx + dy * dy)
    if length < 0.01:
        return clamp_point(obs, a['x'], a['y'])
    return clamp_point(obs, a['x'] + dx * amount / length, a['y'] + dy * amount / length)


def offset_point(obs, a, b, amount, lateral):
    dx = b['x'] - a['x']
    dy = b['y'] - a['y']
    length = max(0.01, sqrt(dx * dx + dy * dy))
    ux = dx / length
    uy = dy / length
    return clamp_point(obs, a['x'] + ux * amount - uy * lateral, a['y'] + uy * amount + ux * lateral)


def centroid(rows, fallback):
    if not rows:
        return {'x': fallback['x'], 'y': fallback['y']}
    return {'x': sum(r['x'] for r in rows) / len(rows), 'y': sum(r['y'] for r in rows) / len(rows)}


def nearest(rows, p):
    if not rows:
        return None
    return min(rows, key=lambda r: (d2(r, p), r.get('tag', 0)))


def within(rows, p, radius):
    limit = radius * radius
    return [r for r in rows if d2(r, p) <= limit]


def health_fraction(unit):
    return (unit['health'] + unit['shield']) / max(1.0, unit['health_max'] + (unit['shield'] if unit['shield'] > 0 else 0.0))


def unit_target(tag):
    return {'kind': 'unit', 'tag': tag}


def is_scout_role(role):
    # Route scouts and the attack-path watcher never join the main army.
    return role == 'scout' or role == 'watch'


def interpolate(schedule, x):
    # schedule: ascending [[x, y], ...]; linear between points, clamped at both ends.
    if x <= schedule[0][0]:
        return schedule[0][1]
    for i in range(1, len(schedule)):
        if x <= schedule[i][0]:
            x0 = schedule[i - 1][0]
            y0 = schedule[i - 1][1]
            x1 = schedule[i][0]
            y1 = schedule[i][1]
            return y0 + (y1 - y0) * (x - x0) / max(0.001, x1 - x0)
    return schedule[-1][1]


# ---------------------------------------------------------------- observation index

def grid_key(x, y):
    return str(int(x / 8)) + ':' + str(int(y / 8))


def build_index(obs, state):
    # Placeholder rows (tag 0) are planned structures, not commandable units.
    own = [u for u in obs['own_units'] if u['tag'] > 0]
    by_type = {}
    structures = []
    grid = {}
    egg_orders = {}
    town_orders = {}
    for u in own:
        by_type.setdefault(u['unit_type'], []).append(u)
        if u['is_structure']:
            structures.append(u)
        if u['unit_type'] not in (LARVA, EGG):
            grid.setdefault(grid_key(u['x'], u['y']), []).append(u)
        if u['unit_type'] == EGG:
            for order in u['orders'][:1]:
                egg_orders[order['ability_id']] = egg_orders.get(order['ability_id'], 0) + 1
        if u['unit_type'] in TOWNHALLS:
            for order in u['orders']:
                town_orders[order['ability_id']] = town_orders.get(order['ability_id'], 0) + 1
    towns = [u for u in own if u['unit_type'] in TOWNHALLS]
    towns_ready = [u for u in towns if u['build_progress'] >= 1]
    minerals = [n for n in obs['neutral_units'] if n['mineral_contents'] > 0 and n['tag'] > 0]
    geysers = [n for n in obs['neutral_units'] if n['vespene_contents'] > 0 and n['tag'] > 0]
    enemies = [e for e in obs['enemy_units'] if e['unit_type'] not in ENEMY_IGNORE and e['tag'] > 0]
    enemy_combat = [e for e in enemies if e['unit_type'] in POWER]
    index = {'by_type': by_type, 'structures': structures, 'grid': grid, 'egg_orders': egg_orders,
             'town_orders': town_orders, 'towns': towns, 'towns_ready': towns_ready,
             'larva': by_type.get(LARVA, []), 'drones': by_type.get(DRONE, []),
             'army': [u for u in own if u['unit_type'] in ARMY_TYPES],
             'queens': by_type.get(QUEEN, []), 'overlords': by_type.get(OVERLORD, []),
             'overseers': by_type.get(OVERSEER, []) + by_type.get(1912, []),
             'minerals': minerals, 'geysers': geysers, 'enemies': enemies, 'enemy_combat': enemy_combat,
             'enemy_structures': [e for e in enemies if e['is_structure']],
             'own_tags': {str(u['tag']): True for u in own}}
    index['town_minerals'] = {}
    for town in towns:
        patches = within(minerals, town, 10)
        index['town_minerals'][str(town['tag'])] = patches
    obs['index'] = index
    return index


def sees(index, p, radius):
    cx = int(p['x'] / 8)
    cy = int(p['y'] / 8)
    limit = radius * radius
    for gx in (cx - 1, cx, cx + 1):
        for gy in (cy - 1, cy, cy + 1):
            for u in index['grid'].get(str(gx) + ':' + str(gy), []):
                if d2(u, p) <= limit:
                    return True
    return False


def units_of(index, unit_type):
    return index['by_type'].get(unit_type, [])


def ready_of(index, unit_type):
    return [u for u in index['by_type'].get(unit_type, []) if u['build_progress'] >= 1]


def unit_count(index, unit_type):
    count = len(index['by_type'].get(unit_type, []))
    ability = LARVA_ABILITY.get(unit_type)
    if ability:
        count += index['egg_orders'].get(ability, 0) * (2 if unit_type == LING else 1)
    if unit_type == QUEEN:
        count += index['town_orders'].get(1632, 0)
    if unit_type == RAVAGER:
        count += len(index['by_type'].get(687, []))
    if unit_type == OVERSEER:
        count += len(index['by_type'].get(128, [])) + len(index['by_type'].get(1912, []))
    return count


def structure_count(state, index, unit_type):
    if unit_type == HATCH:
        count = len(index['towns'])
    elif unit_type == LAIR:
        count = len(index['by_type'].get(LAIR, [])) + len(index['by_type'].get(HIVE, [])) + index['town_orders'].get(1216, 0)
    elif unit_type == HIVE:
        count = len(index['by_type'].get(HIVE, [])) + index['town_orders'].get(1218, 0)
    else:
        count = len(index['by_type'].get(unit_type, []))
    for rec in state['builds'].values():
        if rec['type'] == unit_type and rec['status'] == 'issued':
            count += 1
    return count


def tech_ready(index, unit_type):
    if unit_type == LAIR:
        return bool(ready_of(index, LAIR) or ready_of(index, HIVE))
    return bool(ready_of(index, unit_type))


def town_tier(index):
    if ready_of(index, HIVE):
        return 2
    if ready_of(index, LAIR) or ready_of(index, HIVE):
        return 1
    return 0


def has_order(unit, ability):
    for order in unit['orders']:
        if order['ability_id'] == ability:
            return True
    return False


def army_supply_of(rows):
    return sum(SUPPLY_OF.get(u['unit_type'], 0) for u in rows)


def unit_power(unit):
    return POWER.get(unit['unit_type'], 0) * (0.35 + 0.65 * health_fraction(unit))


# ---------------------------------------------------------------- ledger and intents

def reset_ledger(obs, state):
    # Per-tick budget; leaves run in priority order, so earlier reservations bind later spending.
    state['ledger'] = {'m': float(obs['minerals']), 'g': float(obs['vespene']), 's': float(obs['supply_left']),
                       'used': {}, 'reserves': []}


def is_free(state, tag):
    return str(tag) not in state['ledger']['used']


def claim(state, tag):
    state['ledger']['used'][str(tag)] = True


def reserved_against(state, owner):
    rm = 0.0
    rg = 0.0
    for row in state['ledger']['reserves']:
        if row[0] != owner:
            rm += row[1]
            rg += row[2]
    return rm, rg


def can_afford(state, minerals, gas, supply, owner):
    ledger = state['ledger']
    rm, rg = reserved_against(state, owner)
    # supply_left is negative after overlord losses; zero-supply items (overlords) stay allowed.
    return ledger['m'] - rm >= minerals and ledger['g'] - rg >= gas and (supply <= 0 or ledger['s'] >= supply)


def spend(state, minerals, gas, supply):
    ledger = state['ledger']
    ledger['m'] -= minerals
    ledger['g'] -= gas
    ledger['s'] -= supply


def reserve(state, owner, minerals, gas):
    # At most two reservations per tick so saving never freezes all larva spending.
    ledger = state['ledger']
    if len(ledger['reserves']) >= 2 or any(row[0] == owner for row in ledger['reserves']):
        return False
    if gas > 0 and ledger['g'] < gas and state['plan'].get('gas_workers', 0) == 0:
        return False
    ledger['reserves'].append([owner, float(minerals), float(gas)])
    return True


def release_reserve(state, owner):
    ledger = state['ledger']
    ledger['reserves'] = [row for row in ledger['reserves'] if row[0] != owner]


def issue_train(state, out, actor, unit_type, cost, owner):
    if not is_free(state, actor['tag']) or not can_afford(state, cost[0], cost[1], cost[2], owner):
        return False
    out.append({'kind': 'train', 'unit_tag': actor['tag'], 'unit_type': unit_type})
    claim(state, actor['tag'])
    spend(state, cost[0], cost[1], cost[2])
    return True


def issue_research(state, out, actor, upgrade, minerals, gas, owner):
    if not is_free(state, actor['tag']) or not can_afford(state, minerals, gas, 0, owner):
        return False
    out.append({'kind': 'research', 'unit_tag': actor['tag'], 'upgrade_id': upgrade})
    claim(state, actor['tag'])
    spend(state, minerals, gas, 0)
    return True


def issue_cast(state, out, unit, ability, target):
    if not is_free(state, unit['tag']):
        return False
    intent = {'kind': 'cast', 'unit_tag': unit['tag'], 'ability_id': ability}
    if target is not None:
        intent['target'] = target
    out.append(intent)
    claim(state, unit['tag'])
    state['casts'][str(unit['tag'])] = state['now']
    return True


def current_order_matches(unit, abilities, p, tolerance):
    for order in unit['orders'][:1]:
        target = order['target']
        if order['ability_id'] in abilities and target and target['kind'] == 'point' and d2(target, p) <= tolerance * tolerance:
            return True
    return False


def issue_point(obs, state, out, unit, kind, p, tolerance):
    tag = unit['tag']
    if not is_free(state, tag):
        return False
    abilities = MOVE_ABILITIES if kind == 'move' else ATTACK_ABILITIES
    if current_order_matches(unit, abilities, p, tolerance):
        return False
    if unit['is_idle'] and d2(unit, p) <= tolerance * tolerance:
        return False
    record = state['cmds'].get(str(tag))
    if record and record['k'] == kind and state['now'] - record['at'] < 1.0 and d2(record, p) <= tolerance * tolerance:
        return False
    target = clamp_point(obs, p['x'], p['y'])
    out.append({'kind': kind, 'unit_tag': tag, 'target': target})
    claim(state, tag)
    state['cmds'][str(tag)] = {'k': kind, 'x': target['x'], 'y': target['y'], 'at': state['now']}
    return True


def issue_unit_command(state, out, unit, kind, target_tag):
    tag = unit['tag']
    if not is_free(state, tag):
        return False
    for order in unit['orders'][:1]:
        if order['target'] and order['target']['kind'] == 'unit' and order['target']['tag'] == target_tag:
            if kind == 'attack' and order['ability_id'] in ATTACK_ABILITIES:
                return False
            if kind == 'gather' and order['ability_id'] in GATHER_ABILITIES:
                return False
    out.append({'kind': kind, 'unit_tag': tag, 'target': unit_target(target_tag)})
    claim(state, tag)
    state['cmds'][str(tag)] = {'k': kind, 'x': unit['x'], 'y': unit['y'], 'at': state['now'], 't': target_tag}
    return True


# ---------------------------------------------------------------- world model

def init_map_plan(obs, state):
    if state['map_ready']:
        return
    state['map_ready'] = True
    start = obs['map']['start']
    enemy = obs['map']['enemy_starts'][0] if obs['map']['enemy_starts'] else {'x': 2 * obs['map']['center']['x'] - start['x'], 'y': 2 * obs['map']['center']['y'] - start['y']}
    state['enemy_start'] = {'x': enemy['x'], 'y': enemy['y']}
    expansions = obs['map']['expansions']
    if not expansions:
        state['expansion_order'] = []
        state['posts_plan'] = []
        return
    own_index = min(range(len(expansions)), key=lambda i: d2(expansions[i], start))
    enemy_index = min(range(len(expansions)), key=lambda i: d2(expansions[i], enemy))
    state['start_index'] = own_index
    state['enemy_start_index'] = enemy_index
    others = [i for i in range(len(expansions)) if i != own_index and i != enemy_index]
    near_own = [i for i in others if d2(expansions[i], start) <= 2500] or others
    natural = min(near_own, key=lambda i: dist(expansions[i], start) + dist(expansions[i], enemy)) if near_own else -1
    near_enemy = [i for i in others if d2(expansions[i], enemy) <= 2500] or others
    enemy_natural = min(near_enemy, key=lambda i: dist(expansions[i], enemy) + dist(expansions[i], start)) if near_enemy else -1
    state['natural_index'] = natural
    state['enemy_natural_index'] = enemy_natural
    nat = expansions[natural] if natural >= 0 else start
    rest = [i for i in others if i != natural]
    rest.sort(key=lambda i: (dist(expansions[i], start) + 0.5 * dist(expansions[i], nat) - 0.35 * dist(expansions[i], enemy), i))
    state['expansion_order'] = ([natural] if natural >= 0 else []) + rest
    posts = []
    if enemy_natural >= 0:
        posts.append({'name': 'enemy_natural_watch', 'x': 0.0, 'y': 0.0, 'kind': 'enemy_natural'})
    posts.append({'name': 'natural_front', 'x': 0.0, 'y': 0.0, 'kind': 'natural_front'})
    for i in rest:
        if i != enemy_natural:
            posts.append({'name': 'expansion_' + str(i), 'x': expansions[i]['x'], 'y': expansions[i]['y'], 'kind': 'expansion'})
    center = obs['map']['center']
    for post in posts:
        if post['kind'] == 'enemy_natural':
            p = toward(obs, expansions[enemy_natural], center, 13)
            post['x'] = p['x']
            post['y'] = p['y']
        if post['kind'] == 'natural_front':
            p = toward(obs, nat, enemy, 12)
            post['x'] = p['x']
            post['y'] = p['y']
    state['posts_plan'] = posts[:14]


def prune_state(obs, state, index):
    live = index['own_tags']
    for field in ['roles', 'queen_home', 'casts', 'cmds', 'posts', 'flee', 'scout_route', 'tumors', 'creep_attempts', 'injects', 'gas_assign']:
        state[field] = {k: v for k, v in state[field].items() if k in live}
    now = state['now']
    state['post_danger'] = {k: v for k, v in state['post_danger'].items() if now - v < 90}
    state['build_fail'] = {k: v for k, v in state['build_fail'].items() if now - v['at'] < 240}
    state['enemy_losses'] = [r for r in state['enemy_losses'] if now - r[0] <= 30]


def enemy_record(e, now):
    return {'t': e['unit_type'], 'x': e['x'], 'y': e['y'], 'hp': health_fraction(e), 's': e['is_structure'],
            'f': e['is_flying'], 'seen': now}


def update_enemy_memory(obs, state, index):
    now = state['now']
    memory = state['enemy']
    visible = {}
    for e in index['enemies']:
        key = str(e['tag'])
        visible[key] = True
        memory[key] = enemy_record(e, now)
    for key in list(memory.keys()):
        if key in visible:
            continue
        rec = memory[key]
        age = now - rec['seen']
        if not rec['s'] and age > 75:
            memory.pop(key)
        elif age > 0.6 and sees(index, rec, 6.5 if rec['s'] else 5.0):
            if not rec['s'] and rec['t'] in POWER and age < 3:
                state['enemy_losses'].append([now, POWER.get(rec['t'], 0)])
            memory.pop(key)


def update_expansion_vision(obs, state, index):
    now = state['now']
    expansions = obs['map']['expansions']
    enemy_towns = [r for r in state['enemy'].values() if r['s'] and r['t'] in TOWNHALLS]
    for i in range(len(expansions)):
        e = expansions[i]
        key = str(i)
        if sees(index, e, 7.5):
            state['expo_seen'][key] = now
        if any(d2(r, e) <= 64 for r in enemy_towns):
            state['expo_enemy'][key] = now
        elif key in state['expo_enemy'] and state['expo_seen'].get(key, -999) >= state['expo_enemy'][key]:
            state['expo_enemy'].pop(key)


def reconcile_builds(obs, state, index):
    now = state['now']
    for key in list(state['builds'].keys()):
        rec = state['builds'][key]
        family = TOWNHALLS if rec['type'] == HATCH else [rec['type']]
        radius = 3.0 if rec['type'] == EXTRACTOR else (7.0 if rec['placement'] == 'exact' else 16.0)
        found = [u for u in index['structures'] if u['unit_type'] in family and str(u['tag']) not in rec['before']
                 and d2(u, rec) <= radius * radius]
        worker = None
        for u in index['drones']:
            if u['tag'] == rec['worker']:
                worker = u
        if found:
            state['builds'].pop(key)
            state['build_fail'].pop(key, None)
            continue
        age = now - rec['at']
        if rec['status'] == 'moving':
            if worker is None or age > 45:
                state['builds'].pop(key)
            continue
        ordered = worker is not None and has_order(worker, BUILD_ABILITY.get(rec['type'], -1))
        if ordered and age < 120:
            continue
        if worker is None and age < 1.5:
            continue
        if age > 2.5:
            state['builds'].pop(key)
            fail = state['build_fail'].get(key, {'n': 0, 'at': now})
            state['build_fail'][key] = {'n': fail['n'] + 1, 'at': now}
            state['roles'].pop(str(rec['worker']), None)


def reconcile_research(obs, state, index):
    now = state['now']
    for key in list(state['research'].keys()):
        rec = state['research'][key]
        if int(key) in obs['upgrades']:
            state['research'].pop(key)
            continue
        producer = None
        for u in index['structures']:
            if u['tag'] == rec['producer']:
                producer = u
        if producer is None:
            state['research'].pop(key)
        elif not producer['orders'] and now - rec['at'] > 3:
            state['research'].pop(key)


def observe_world(obs, state):
    state['now'] = obs['game_seconds']
    state['tick'] = state['tick'] + 1
    index = build_index(obs, state)
    reset_ledger(obs, state)
    init_map_plan(obs, state)
    prune_state(obs, state, index)
    update_enemy_memory(obs, state, index)
    update_expansion_vision(obs, state, index)
    update_cell_vision(obs, state, index)
    reconcile_builds(obs, state, index)
    reconcile_research(obs, state, index)
    return done(state, [])


# ---------------------------------------------------------------- strategic assessment

def recent_enemy_army(state, horizon):
    now = state['now']
    return [r for r in state['enemy'].values() if not r['s'] and r['t'] in POWER and now - r['seen'] <= horizon]


def memory_power(rows):
    return sum(POWER.get(r['t'], 0) * (0.35 + 0.65 * r['hp']) for r in rows)


def prior_enemy_army(now):
    # Harder Zerg army value (incl. queens) from the 16 recorded replays: ~600 at 4:00,
    # 1100-2100 at 6:00, 1500-3400 at 8:00, 1600-5700 at 10:00, 5900-9700 when maxed.
    return interpolate(ENEMY_ARMY_PRIOR, now)


def enemy_army_estimate(state):
    # A single fresh sighting (a scouting ling, a queen) must not collapse the estimate,
    # as in stage1-single3-gen1 where it fell to 0.4x prior right before 8:20 attacks.
    now = state['now']
    fresh = recent_enemy_army(state, 30)
    older = [r for r in recent_enemy_army(state, 90) if now - r['seen'] > 30]
    seen = memory_power(fresh) + 0.7 * memory_power(older)
    return max(seen, 0.75 * prior_enemy_army(now))


def update_flags(obs, state, index):
    now = state['now']
    flags = state['flags']
    army = recent_enemy_army(state, 45)
    supply = sum(SUPPLY_OF.get(r['t'], 1) for r in army)
    structures = [r for r in state['enemy'].values() if r['s']]
    early_tech = any((r['t'] == WARREN and now < 210) or (r['t'] == 96 and now < 260) for r in structures)
    threat_value = state['plan'].get('threat', {}).get('value', 0)
    early_mass = supply >= (5 if now < 240 else 8)
    if now < 420 and (early_mass or threat_value >= 150 or early_tech):
        flags['early_pressure'] = True
        flags['pressure_at'] = now
    if flags['early_pressure'] and (now - flags['pressure_at'] > 60 or now > 480):
        flags['early_pressure'] = False
    recent = recent_enemy_army(state, 120)
    mutas = sum(1 for r in recent if r['t'] == 108)
    broods = sum(1 for r in recent if r['t'] in (114, 113))
    corruptors = sum(1 for r in recent if r['t'] == 112)
    spire = any(r['t'] in (SPIRE, 102) for r in structures)
    if mutas >= 3 or broods >= 1 or corruptors >= 3 or spire:
        flags['air_threat'] = True
        flags['air_at'] = now
    if flags['air_threat'] and now - flags['air_at'] > 180:
        flags['air_threat'] = False
    flags['mutas'] = mutas
    flags['broodlords'] = broods
    total = memory_power(recent)
    air = memory_power([r for r in recent if r['f']])
    flags['enemy_air_share'] = air / total if total > 0 else 0.0
    if any(r['t'] in (502, 503, 504) for r in state['enemy'].values()):
        flags['lurkers'] = True
        flags['lurker_at'] = now
    if flags['lurkers'] and now - flags['lurker_at'] > 240:
        flags['lurkers'] = False
    larva = len(index['larva'])
    if larva == 0 and obs['minerals'] >= 600 and tech_ready(index, POOL):
        if flags['starve_since'] is None:
            flags['starve_since'] = now
    else:
        flags['starve_since'] = None


def select_phase(obs, state, index):
    now = state['now']
    known_towns = [r for r in state['enemy'].values() if r['s'] and r['t'] in TOWNHALLS]
    if now >= 1200 and (len(known_towns) <= 1 or now >= 1680):
        return 'end_game'
    if tech_ready(index, HIVE) or now >= 960:
        return 'late_game'
    if tech_ready(index, LAIR) or now >= 420:
        return 'mid_game'
    if tech_ready(index, WARREN) or now >= 210:
        return 'early_game'
    return 'opening'


def home_threat(obs, state, index):
    towns = index['towns']
    structures = [s for s in index['structures'] if s['unit_type'] not in (87, 137, 138)]
    threats = []
    for e in index['enemy_combat']:
        if e['unit_type'] in (98, 99) and e['is_structure']:
            continue
        if any(d2(e, t) <= 484 for t in towns) or any(d2(e, s) <= 144 for s in structures):
            threats.append(e)
    value = sum(unit_power(e) for e in threats)
    center = centroid(threats, obs['map']['start'])
    defenders = within(index['queens'] + ready_of(index, SPINE) + ready_of(index, SPORE), center, 16)
    defense = sum(unit_power(u) for u in defenders)
    army_near = within(index['army'], center, 30)
    return {'value': value, 'count': len(threats), 'x': center['x'], 'y': center['y'],
            'defense': defense, 'army_near': sum(unit_power(u) for u in army_near),
            'air': sum(unit_power(e) for e in threats if e['is_flying'])}


def mining_towns(index):
    return [t for t in index['towns'] if len(index['town_minerals'].get(str(t['tag']), [])) >= 3]


def resource_town_count(obs, state, index):
    expansions = obs['map']['expansions']
    count = 0
    for t in index['towns']:
        if not expansions or any(d2(t, e) <= 36 for e in expansions):
            count += 1
    for rec in state['builds'].values():
        if rec['type'] == HATCH and rec['status'] == 'issued' and rec.get('resource'):
            count += 1
    return count


def healthy_mining_count(state, index):
    # Towns under construction count too, so a new base satisfies the replacement need.
    count = 0
    for t in index['towns']:
        patches = index['town_minerals'].get(str(t['tag']), [])
        if len(patches) >= 5 and sum(p['mineral_contents'] for p in patches) >= 4000:
            count += 1
    for rec in state['builds'].values():
        if rec['type'] == HATCH and rec['status'] == 'issued' and rec.get('resource'):
            count += 1
    return count


def drone_target(obs, state, index):
    now = state['now']
    towns = mining_towns(index)
    extractors = active_extractor_count(state, index)
    capacity = 16 * len(towns) + 3 * extractors + 2
    if now < 240:
        cap = 32
    elif now < 330:
        cap = 38
    elif now < 420:
        cap = 48
    elif now < 540:
        cap = 60
    elif now < 660:
        cap = 70
    else:
        cap = 76
    return max(14, min(capacity, cap, 76))


def safety_floor(now):
    # Army supply (queens excluded, eggs included) that must exist regardless of scouting.
    # The early rows answer the 4:00-5:00 ling/bane and roach/ling pressure; the later rows
    # answer the 8:20-9:30 roach/hydra attack that killed stage1-single3-gen1 twice
    # while its army stayed at 26 supply from 6:00 to 8:30.
    for row in ARMY_FLOOR_SCHEDULE:
        if now < row[0]:
            return row[1]
    return ARMY_FLOOR_SCHEDULE[-1][1]


def seen_enemy_army_supply(state, horizon):
    return sum(SUPPLY_OF.get(r['t'], 1) for r in recent_enemy_army(state, horizon) if r['t'] != QUEEN)


def army_floor(obs, state, index, drones_wanted):
    now = state['now']
    floor = safety_floor(now)
    enemy_supply = seen_enemy_army_supply(state, 90)
    threat_floor = int(1.2 * enemy_supply)
    if state['flags']['early_pressure']:
        floor = max(floor, 14, int(1.5 * enemy_supply))
    room = 200 - drones_wanted - 2 * len(index['queens'])
    return max(0, min(floor, room)), max(0, min(max(floor, threat_floor), room))


def queen_target(obs, state, index):
    now = state['now']
    if not tech_ready(index, POOL):
        return 0
    towns = len(index['towns_ready'])
    target = max(2, min(towns, 6))
    if now >= 200:
        target += 1
    if now >= 330:
        target += 1
    if state['flags']['air_threat']:
        target += 2
    if obs['minerals'] >= 1500 and now >= 720:
        target += 2
    return min(target, 10)


def composition(obs, state, index, phase):
    flags = state['flags']
    shares = {ROACH: 1.0}
    if tech_ready(index, DEN):
        shares = {ROACH: 0.5, HYDRA: 0.4, RAVAGER: 0.1}
    if tech_ready(index, CAVERN):
        shares = {ULTRA: 0.3, HYDRA: 0.35, ROACH: 0.25, RAVAGER: 0.1}
    if tech_ready(index, DEN) and (flags['air_threat'] or flags['enemy_air_share'] >= 0.2):
        shift = 0.2
        if ROACH in shares:
            moved = min(shift, shares[ROACH] - 0.1)
            shares[ROACH] -= moved
            shares[HYDRA] = shares.get(HYDRA, 0) + moved
    if tech_ready(index, SPIRE) and (flags['broodlords'] >= 2 or flags['enemy_air_share'] >= 0.35 or flags['mutas'] >= 8):
        shares[CORRUPTOR] = 0.25
        for key in list(shares.keys()):
            if key != CORRUPTOR:
                shares[key] = shares[key] * 0.75
    return shares


def gas_per_extractor(obs, state):
    # stage1-single3-gen1 banked 600-1250 gas from 6:00 on while minerals stayed
    # below 120, so roach/drone production was mineral-starved. Workers per extractor now
    # follow the bank with hysteresis (drop at 400/700, restore below 250) so that staffing
    # does not flap every tick. Calibration: thresholds untested live.
    gas = obs['vespene']
    minerals = obs['minerals']
    level = state.get('gas_level', 3)
    if gas >= 700 and minerals < 600:
        level = 1
    elif gas >= 400 and minerals < gas:
        level = min(level, 2)
    elif gas < 250 or minerals >= 1200:
        level = 3
    state['gas_level'] = level
    return level


def army_power(units):
    return sum(unit_power(u) for u in units)


def upgrade_bonus(obs):
    levels = sum(1 for up in [59, 60, 61, 56, 57, 58] if up in obs['upgrades'])
    return 1.0 + 0.04 * levels


def army_center(units, fallback):
    if not units:
        return {'x': fallback['x'], 'y': fallback['y']}
    cells = {}
    for u in units:
        key = grid_key(u['x'], u['y'])
        cells[key] = cells.get(key, 0) + SUPPLY_OF.get(u['unit_type'], 1)
    best = None
    best_score = -1
    for key in cells.keys():
        parts = key.split(':')
        cx = int(parts[0])
        cy = int(parts[1])
        score = 0
        for gx in (cx - 1, cx, cx + 1):
            for gy in (cy - 1, cy, cy + 1):
                score += cells.get(str(gx) + ':' + str(gy), 0)
        if score > best_score or (score == best_score and key < best):
            best_score = score
            best = key
    parts = best.split(':')
    anchor = {'x': int(parts[0]) * 8 + 4.0, 'y': int(parts[1]) * 8 + 4.0}
    core = within(units, anchor, 14)
    return centroid(core, anchor)


def forward_town(obs, state, index):
    enemy = state.get('enemy_start', obs['map']['center'])
    towns = index['towns_ready'] or index['towns']
    if not towns:
        return obs['map']['start']
    expansions = obs['map']['expansions']
    if state['now'] < 420 and state['natural_index'] >= 0 and expansions:
        nat = expansions[state['natural_index']]
        natural_towns = [t for t in index['towns'] if d2(t, nat) <= 64]
        if natural_towns:
            return natural_towns[0]
    return min(towns, key=lambda t: (d2(t, enemy), t['tag']))


def rally_point(obs, state, index):
    town = forward_town(obs, state, index)
    target = state.get('enemy_start', obs['map']['center'])
    return toward(obs, town, target, 7)


def choose_objective(obs, state, center):
    now = state['now']
    structures = [r for r in state['enemy'].values() if r['s']]
    towns = [r for r in structures if r['t'] in TOWNHALLS]
    pool = towns or [r for r in structures if r['t'] not in (98, 99)] or structures
    if pool:
        best = min(pool, key=lambda r: (d2(r, center), r['x'], r['y']))
        return {'x': best['x'], 'y': best['y'], 'kind': 'structure'}
    expansions = obs['map']['expansions']
    enemy_start = state.get('enemy_start', obs['map']['center'])
    start_key = str(state['enemy_start_index'])
    if now - state['expo_seen'].get(start_key, -999) > 90:
        return {'x': enemy_start['x'], 'y': enemy_start['y'], 'kind': 'enemy_start'}
    nat_key = str(state['enemy_natural_index'])
    if state['enemy_natural_index'] >= 0 and now - state['expo_seen'].get(nat_key, -999) > 90:
        e = expansions[state['enemy_natural_index']]
        return {'x': e['x'], 'y': e['y'], 'kind': 'enemy_natural'}
    candidates = hunt_candidates(obs, state, center)
    if candidates:
        e = expansions[candidates[0]]
        return {'x': e['x'], 'y': e['y'], 'kind': 'hunt'}
    cell = hunt_cell_objective(obs, state, center)
    if cell is not None:
        return cell
    return {'x': enemy_start['x'], 'y': enemy_start['y'], 'kind': 'hunt'}


def cell_key(x, y):
    return str(int(x / 16)) + ':' + str(int(y / 16))


def update_cell_vision(obs, state, index):
    now = state['now']
    cells = state['cells']
    for u in obs['own_units']:
        if u['tag'] > 0 and u['unit_type'] not in (LARVA, EGG):
            cells[cell_key(u['x'], u['y'])] = now
    target = state['hunt_target']
    if target is not None and now - target['since'] > 45:
        cells[target['key']] = now
        state['hunt_target'] = None


def hunt_cells(obs, state, center):
    now = state['now']
    width = obs['map']['width']
    height = obs['map']['height']
    rows = []
    for cx in range(int(width / 16) + 1):
        for cy in range(int(height / 16) + 1):
            key = str(cx) + ':' + str(cy)
            age = now - state['cells'].get(key, -999)
            if age < 150:
                continue
            p = {'x': min(width - 2.0, cx * 16 + 8.0), 'y': min(height - 2.0, cy * 16 + 8.0)}
            rows.append([-min(age, 900), d2(p, center), key, p])
    rows.sort(key=lambda r: (r[0], r[1], r[2]))
    return [[r[2], r[3]] for r in rows]


def hunt_cell_objective(obs, state, center):
    cells = hunt_cells(obs, state, center)
    if not cells:
        return None
    key = cells[0][0]
    target = state['hunt_target']
    if target is None or target['key'] != key:
        state['hunt_target'] = {'key': key, 'since': state['now']}
    p = cells[0][1]
    return {'x': p['x'], 'y': p['y'], 'kind': 'hunt'}


def hunt_candidates(obs, state, center):
    now = state['now']
    expansions = obs['map']['expansions']
    index = obs['index']
    rows = []
    for i in range(len(expansions)):
        e = expansions[i]
        if any(d2(t, e) <= 49 for t in index['towns']):
            continue
        age = now - state['expo_seen'].get(str(i), -999)
        if age < 45:
            continue
        rows.append([-min(age, 600), d2(e, center), i])
    rows.sort()
    return [r[2] for r in rows]


def set_mode(state, mode, reason):
    if state['mode'] != mode:
        state['mode'] = mode
        state['mode_since'] = state['now']
    state['mode_reason'] = reason


def decide_army_mode(obs, state, index, plan):
    now = state['now']
    army = [u for u in index['army'] if not is_scout_role(state['roles'].get(str(u['tag'])))]
    bonus = upgrade_bonus(obs)
    value = army_power(army) * bonus
    supply = army_supply_of(army)
    estimate = enemy_army_estimate(state)
    center = army_center(army, rally_point(obs, state, index))
    plan['army_value'] = value
    plan['army_supply'] = supply
    plan['enemy_estimate'] = estimate
    plan['army_center'] = center
    threat = plan['threat']
    maxed = obs['supply_used'] >= 180
    if threat['value'] > 0:
        # A far attacking army is recalled only by a big threat; small raids are left to
        # queens, spines and emergency production so the attack is not abandoned.
        distance = dist(center, threat)
        big = threat['value'] >= max(300.0, 0.3 * value)
        unhandled = threat['value'] > threat['defense'] * 0.8
        attacking = state['mode'] in ('attack', 'hunt')
        if big or (unhandled and distance < 45) or (unhandled and not attacking and threat['value'] >= 100):
            state['last_threat_at'] = now
            set_mode(state, 'defend', 'home_threat')
            state['objective'] = {'x': threat['x'], 'y': threat['y'], 'kind': 'defend'}
            plan_defense(obs, state, index, plan, army)
            return
    if now < state['retreat_until']:
        set_mode(state, 'retreat', 'local_retreat')
        return
    if state['mode'] in ('attack', 'hunt'):
        if supply < max(10.0, 0.3 * state['attack_supply']) and not maxed:
            set_mode(state, 'gather', 'army_depleted')
            return
        objective = choose_objective(obs, state, center)
        state['objective'] = objective
        set_mode(state, 'hunt' if objective['kind'] == 'hunt' else 'attack', 'continue_' + objective['kind'])
        return
    losses = sum(r[1] for r in state['enemy_losses'])
    counter = losses >= 1200 and supply >= 30 and value >= memory_power(recent_enemy_army(state, 60))
    # Before 9:30 the Harder army is usually about to attack us; leaving early needs a
    # clearer margin so the fight happens at home with queens and spines instead.
    strong_margin = 1.6 if now < 570 else 1.35
    strong = now >= 390 and supply >= 40 and value >= strong_margin * estimate
    timing = now >= 600 and supply >= 80 and value >= estimate
    full = maxed and supply >= 70
    if supply >= 16 and (full or strong or timing or counter):
        objective = choose_objective(obs, state, center)
        state['objective'] = objective
        state['attack_supply'] = supply
        reason = 'maxed' if full else 'strength' if strong else 'timing' if timing else 'counterattack'
        set_mode(state, 'hunt' if objective['kind'] == 'hunt' else 'attack', reason)
        return
    set_mode(state, 'gather', 'building_army')
    state['objective'] = None


def assess_strategy(obs, state):
    index = obs['index']
    plan = {}
    state['plan']['threat'] = state['plan'].get('threat', {'value': 0})
    update_flags(obs, state, index)
    phase = select_phase(obs, state, index)
    state['phase'] = phase
    plan['phase'] = phase
    threat = home_threat(obs, state, index)
    plan['threat'] = threat
    drones_wanted = drone_target(obs, state, index)
    plan['drone_target'] = drones_wanted
    floors = army_floor(obs, state, index, drones_wanted)
    plan['army_floor'] = floors[0]
    plan['army_match'] = floors[1]
    plan['queen_target'] = queen_target(obs, state, index)
    plan['composition'] = composition(obs, state, index, phase)
    plan['gas_per_extractor'] = gas_per_extractor(obs, state)
    plan['gas_workers'] = sum(g['assigned_harvesters'] for g in ready_of(index, EXTRACTOR))
    plan['emergency'] = bool(threat['value'] >= 100 and threat['value'] > 0.8 * (threat['defense'] + threat['army_near']))
    plan['rally'] = rally_point(obs, state, index)
    state['plan'] = plan
    decide_army_mode(obs, state, index, plan)
    plan['mode'] = state['mode']
    return done(state, [])


# ---------------------------------------------------------------- macro: supply

def queens_about_to_start(state, index):
    # Supply the queen step will take soon: one queen per idle ready town while below target,
    # counted from the moment the pool is nearly finished.
    pools = units_of(index, POOL)
    if not pools or max(p['build_progress'] for p in pools) < 0.75:
        return 0
    wanted = state['plan'].get('queen_target', 2) if tech_ready(index, POOL) else 2
    missing = max(0, wanted - unit_count(index, QUEEN))
    idle_towns = len([t for t in index['towns_ready'] if not t['orders']])
    return 2 * min(missing, idle_towns)


def supply_buffer(obs, state, index, used):
    if used < 20:
        buffer = 3
    elif used < 30:
        buffer = 5
    elif used < 50:
        buffer = 8
    elif used < 90:
        buffer = 12
    else:
        buffer = 16
    larva = len(index['larva'])
    towns = len(index['towns_ready'])
    # Larva on hand plus queen-supported hatcheries can spend this much supply within one overlord build.
    if used >= 30:
        buffer = max(buffer, min(26, 2 * larva + 3 * towns))
    elif used >= 20:
        buffer = max(buffer, min(12, larva + 2 * towns))
    return buffer + queens_about_to_start(state, index)


def macro_supply(obs, state):
    out = []
    index = obs['index']
    if obs['supply_cap'] >= 200:
        return done(state, out)
    # Only overlord eggs count as pending supply. An unfinished hatchery was counted as +6
    # in stage1-single3-gen1, which left every game supply blocked at 20/20-24/24
    # from about 2:10 to 2:53 (supply_blocked_seconds_at_300 ~60 in all eight games).
    pending = 8 * unit_count(index, OVERLORD) - 8 * len(index['overlords'])
    used = obs['supply_used']
    left = obs['supply_cap'] - used + pending
    buffer = supply_buffer(obs, state, index, used)
    projected = obs['supply_cap'] + pending
    for larva in index['larva']:
        if left >= buffer or projected >= 208:
            break
        if issue_train(state, out, larva, OVERLORD, [100, 0, 0], 'supply'):
            left += 8
            projected += 8
        else:
            break
    if left < buffer and projected < 208 and index['larva']:
        # Supply comes first: hold minerals so larva are not spent on units we cannot house.
        reserve(state, 'supply', 100, 0)
    return done(state, out)


# ---------------------------------------------------------------- macro: placement helpers

def mineral_center(index, town):
    patches = index['town_minerals'].get(str(town['tag']), [])
    if not patches:
        return None
    return centroid(patches, town)


def main_town(obs, index):
    start = obs['map']['start']
    towns = [t for t in index['towns'] if d2(t, start) <= 36]
    if towns:
        return towns[0]
    if index['towns_ready']:
        return index['towns_ready'][0]
    return None


def home_build_point(obs, state, index, key):
    town = main_town(obs, index)
    if town is None:
        return None
    resources = index['minerals'] + index['geysers']
    structures = index['structures']
    choices = []
    for radius in [7, 9, 11]:
        for direction in DIRECTIONS:
            p = clamp_point(obs, town['x'] + radius * direction[0], town['y'] + radius * direction[1])
            if any(d2(p, r) < 25 for r in resources):
                continue
            if any(d2(p, s) < 12 for s in structures):
                continue
            mc = mineral_center(index, town)
            if mc and d2(p, mc) < d2(town, mc):
                continue
            choices.append(p)
    if not choices:
        return toward(obs, town, obs['map']['center'], -8)
    center = obs['map']['center']
    choices.sort(key=lambda p: (-d2(p, center), p['x'], p['y']))
    attempt = state['build_fail'].get(key, {'n': 0})['n']
    return choices[attempt % len(choices)]


def spine_point(obs, state, index, town, number):
    enemy = state.get('enemy_start', obs['map']['center'])
    lateral = [0, 3, -3, 6, -6][number % 5]
    return offset_point(obs, town, enemy, 6.5, lateral)


def spore_point(obs, state, index, town):
    mc = mineral_center(index, town)
    if mc is None:
        return toward(obs, town, obs['map']['start'], 3)
    return toward(obs, town, mc, 3.5)


def builder_candidates(state, index):
    busy = {str(rec['worker']): True for rec in state['builds'].values()}
    rows = []
    for d in index['drones']:
        key = str(d['tag'])
        if key in busy or not is_free(state, d['tag']) or state['roles'].get(key) in ('scout', 'builder'):
            continue
        if any(o['ability_id'] in BUILD_ABILITY.values() for o in d['orders']):
            continue
        if key in state['flee']:
            continue
        rows.append(d)
    return rows


def pick_builder(state, index, p):
    rows = builder_candidates(state, index)
    carrying = [d for d in rows if not any(o['ability_id'] in RETURN_ABILITIES for o in d['orders'])]
    return nearest(carrying or rows, p)


def try_build(obs, state, out, index, key, unit_type, p, placement, critical):
    if p is None:
        return 'no_location'
    rec = state['builds'].get(key)
    if rec and rec['status'] == 'issued':
        return 'in_flight'
    fail = state['build_fail'].get(key)
    if fail and state['now'] - fail['at'] < 3 + 2 * fail['n']:
        return 'backoff'
    cost = STRUCTURE_COST[unit_type]
    if not can_afford(state, cost[0], cost[1], 0, key):
        if critical:
            reserve(state, key, cost[0], cost[1])
        return 'saving'
    worker = None
    if rec and rec['status'] == 'moving':
        for d in index['drones']:
            if d['tag'] == rec['worker'] and is_free(state, d['tag']):
                worker = d
    if worker is None:
        worker = pick_builder(state, index, p)
    if worker is None:
        return 'no_builder'
    intent = {'kind': 'build', 'unit_tag': worker['tag'], 'unit_type': unit_type}
    if unit_type == EXTRACTOR:
        intent['target'] = unit_target(p['tag'])
    else:
        intent['target'] = clamp_point(obs, p['x'], p['y'])
        intent['placement'] = placement
    out.append(intent)
    claim(state, worker['tag'])
    spend(state, cost[0], cost[1], 0)
    release_reserve(state, key)
    family = TOWNHALLS if unit_type == HATCH else [unit_type]
    before = [str(u['tag']) for u in index['structures'] if u['unit_type'] in family]
    state['builds'][key] = {'type': unit_type, 'worker': worker['tag'], 'x': p['x'], 'y': p['y'], 'at': state['now'],
                            'status': 'issued', 'placement': placement, 'before': before,
                            'resource': key.startswith('town_')}
    state['roles'][str(worker['tag'])] = 'builder'
    return 'issued'


# ---------------------------------------------------------------- macro: expansions

def expansion_site(obs, state, index):
    expansions = obs['map']['expansions']
    now = state['now']
    for i in state['expansion_order']:
        e = expansions[i]
        if any(d2(t, e) <= 49 for t in index['towns']):
            continue
        key = 'town_' + str(i)
        rec = state['builds'].get(key)
        if rec and rec['status'] == 'issued':
            continue
        fail = state['build_fail'].get(key)
        if fail and fail['n'] >= 3 and now - fail['at'] < 120:
            continue
        if any(r['s'] and d2(r, e) <= 144 for r in state['enemy'].values()):
            continue
        if any((not r['s']) and r['t'] in POWER and now - r['seen'] <= 20 and d2(r, e) <= 225 for r in state['enemy'].values()):
            continue
        return i
    return -1


def expansion_in_flight(state):
    return any(rec['type'] == HATCH and rec.get('resource') and rec['status'] == 'issued' for rec in state['builds'].values())


def try_expand(obs, state, out, index, critical):
    if expansion_in_flight(state):
        return 'in_flight'
    site_index = expansion_site(obs, state, index)
    if site_index < 0:
        return 'no_site'
    site = obs['map']['expansions'][site_index]
    key = 'town_' + str(site_index)
    fail = state['build_fail'].get(key, {'n': 0})
    placement = 'exact' if fail['n'] == 0 else 'near'
    if not can_afford(state, 300, 0, 0, key):
        rec = state['builds'].get(key)
        mineral_workers = max(1, len(index['drones']) - state['plan'].get('gas_workers', 0))
        income = 0.9 * mineral_workers
        if rec is None and not state['plan'].get('emergency'):
            worker = pick_builder(state, index, site)
            if worker is not None:
                travel = dist(worker, site) / 3.9
                if obs['minerals'] + income * travel >= 300:
                    if issue_point(obs, state, out, worker, 'move', site, 2.0):
                        state['builds'][key] = {'type': HATCH, 'worker': worker['tag'], 'x': site['x'], 'y': site['y'],
                                                'at': state['now'], 'status': 'moving', 'placement': placement,
                                                'before': [], 'resource': True}
                        state['roles'][str(worker['tag'])] = 'builder'
        elif rec is not None and rec['status'] == 'moving':
            for d in index['drones']:
                if d['tag'] == rec['worker'] and d2(d, site) > 9:
                    issue_point(obs, state, out, d, 'move', site, 2.0)
        if critical:
            reserve(state, key, 300, 0)
        return 'saving'
    return try_build(obs, state, out, index, key, HATCH, site, placement, critical)


# ---------------------------------------------------------------- macro: structures

def free_geysers(obs, state, index):
    extractors = index['by_type'].get(EXTRACTOR, []) + index['by_type'].get(1995, [])
    rows = []
    for g in index['geysers']:
        if any(d2(g, x) <= 4 for x in extractors):
            continue
        towns = [t for t in index['towns'] if d2(t, g) <= 144 and t['build_progress'] >= 0.5]
        if not towns:
            continue
        if any(rec['type'] == EXTRACTOR and d2(rec, g) <= 4 for rec in state['builds'].values()):
            continue
        rows.append(g)
    rows.sort(key=lambda g: (d2(g, obs['map']['start']), g['tag']))
    return rows


def active_extractor_count(state, index):
    # Depleted extractors do not count, so replacement bases get new gas.
    count = len([x for x in index['by_type'].get(EXTRACTOR, []) if x['vespene_contents'] > 0 or x['build_progress'] < 1])
    for rec in state['builds'].values():
        if rec['type'] == EXTRACTOR and rec['status'] == 'issued':
            count += 1
    return count


def want_extractors(obs, state, index):
    now = state['now']
    drones = unit_count(index, DRONE)
    target = 0
    if structure_count(state, index, HATCH) >= 2 and (drones >= 17 or now >= 90):
        target = 1
    if drones >= 27 and structure_count(state, index, WARREN) > 0:
        target = 2
    if drones >= 34 and structure_count(state, index, LAIR) > 0:
        target = 3
    if drones >= 38 and structure_count(state, index, LAIR) > 0:
        target = 4
    if drones >= 46:
        target = 5
    if drones >= 52:
        target = 6
    if drones >= 60:
        target = 7
    if drones >= 66:
        target = 8
    if obs['vespene'] > 350 and target > 2:
        # Beyond the first two, a new extractor waits until the bank is being spent.
        target = min(target, max(2, active_extractor_count(state, index)))
    return target


def build_extractors(obs, state, out, index):
    target = want_extractors(obs, state, index)
    current = active_extractor_count(state, index)
    if current >= target:
        return
    for g in free_geysers(obs, state, index)[:1]:
        try_build(obs, state, out, index, 'gas_' + str(g['tag']), EXTRACTOR, g, 'exact', False)


def build_tech_structure(obs, state, out, index, unit_type, desired, critical):
    if structure_count(state, index, unit_type) >= desired:
        return 'satisfied'
    key = 'tech_' + str(unit_type) + '_' + str(structure_count(state, index, unit_type))
    p = home_build_point(obs, state, index, key)
    return try_build(obs, state, out, index, key, unit_type, p, 'near', critical)


def build_spines(obs, state, out, index, town, desired, label):
    existing = [s for s in index['by_type'].get(SPINE, []) if d2(s, town) <= 225]
    in_flight = [r for r in state['builds'].values() if r['type'] == SPINE and d2(r, town) <= 225]
    count = len(existing) + len(in_flight)
    if count >= desired or town['build_progress'] < 1:
        return
    key = 'spine_' + label + '_' + str(count)
    try_build(obs, state, out, index, key, SPINE, spine_point(obs, state, index, town, count), 'near', state['flags']['early_pressure'])


def build_spores(obs, state, out, index, desired_per_town):
    for town in index['towns_ready']:
        if len(index['town_minerals'].get(str(town['tag']), [])) < 3:
            continue
        existing = [s for s in index['by_type'].get(SPORE, []) if d2(s, town) <= 100]
        in_flight = [r for r in state['builds'].values() if r['type'] == SPORE and d2(r, town) <= 100]
        if len(existing) + len(in_flight) >= desired_per_town:
            continue
        key = 'spore_' + str(town['tag'])
        try_build(obs, state, out, index, key, SPORE, spore_point(obs, state, index, town), 'near', state['flags']['air_threat'])
        return


def desired_resource_towns(obs, state, index):
    now = state['now']
    drones = unit_count(index, DRONE)
    desired = 1
    if drones >= 16 or now >= 75:
        desired = 2
    if drones >= 30 and now >= 240:
        desired = 3
    if drones >= 44 and now >= 420:
        desired = 4
    if drones >= 56 and now >= 600:
        desired = 5
    healthy = healthy_mining_count(state, index)
    resource = resource_town_count(obs, state, index)
    if now >= 600 and healthy < (5 if now >= 900 else 4):
        desired = max(desired, resource + 1)
    return min(desired, 9, resource + 1)


def macro_structures(obs, state):
    out = []
    index = obs['index']
    plan = state['plan']
    now = state['now']
    flags = state['flags']
    drones = unit_count(index, DRONE)
    emergency = plan.get('emergency', False)
    expansions = obs['map']['expansions']
    natural = None
    if state['natural_index'] >= 0 and expansions:
        nat_point = expansions[state['natural_index']]
        natural_towns = [t for t in index['towns'] if d2(t, nat_point) <= 64]
        natural = natural_towns[0] if natural_towns else None
    front = natural or main_town(obs, index)
    # Static defense first: it is the only spending allowed during an emergency besides army.
    if front is not None and tech_ready(index, POOL):
        spines = 0
        if structure_count(state, index, WARREN) > 0 and now >= 180:
            spines = 1
        if flags['early_pressure'] or now >= 360:
            spines = 2
        if 420 <= now < 660 and seen_enemy_army_supply(state, 120) >= 40:
            spines = 3
        if obs['minerals'] >= 1500 and now >= 720:
            spines = 3
        if spines:
            build_spines(obs, state, out, index, front, spines, 'front')
    if emergency:
        return done(state, out)
    pool_count = structure_count(state, index, POOL)
    towns_now = resource_town_count(obs, state, index)
    natural_attempts = state['build_fail'].get('town_' + str(state['natural_index']), {'n': 0})['n']
    early_rush = flags['early_pressure'] and now < 200
    # 16 hatch, 18 gas, 17 pool.
    if towns_now < 2 and drones >= 16 and not early_rush:
        try_expand(obs, state, out, index, True)
    if pool_count == 0 and (drones >= 17 or early_rush or now >= 100) and (towns_now >= 2 or natural_attempts >= 2 or early_rush or now >= 100):
        build_tech_structure(obs, state, out, index, POOL, 1, True)
    build_extractors(obs, state, out, index)
    if tech_ready(index, POOL) and (drones >= 21 or flags['early_pressure'] or now >= 165):
        build_tech_structure(obs, state, out, index, WARREN, 1, True)
    desired_towns = desired_resource_towns(obs, state, index)
    # New bases wait for the army floor until 11:00; the 7:37 fourth hatchery of the lost
    # games was paid for while the army stayed at 26 supply.
    floor_met = army_supply_with_pending(index) >= 0.85 * plan.get('army_floor', 0) or now >= 660
    if towns_now >= 2 and towns_now < desired_towns and not flags['early_pressure'] and floor_met:
        try_expand(obs, state, out, index, True)
    if structure_count(state, index, LAIR) > 0 and drones >= 36:
        build_tech_structure(obs, state, out, index, EVO, 2 if drones >= 40 else 1, False)
    if tech_ready(index, LAIR):
        build_tech_structure(obs, state, out, index, DEN, 1, True)
    if flags['air_threat']:
        build_spores(obs, state, out, index, 2 if flags['mutas'] >= 6 else 1)
    elif now >= 390:
        build_spores(obs, state, out, index, 1)
    if tech_ready(index, DEN) and drones >= 56 and resource_town_count(obs, state, index) >= 4 and now >= 540:
        build_tech_structure(obs, state, out, index, PIT, 1, True)
    if tech_ready(index, HIVE):
        build_tech_structure(obs, state, out, index, CAVERN, 1, True)
    if tech_ready(index, LAIR) and flags['air_threat'] and (flags['broodlords'] >= 1 or flags['mutas'] >= 6 or flags['enemy_air_share'] >= 0.3):
        build_tech_structure(obs, state, out, index, SPIRE, 1, False)
    starve = flags['starve_since']
    if starve is not None and now - starve >= 15 and len(index['towns']) < 10 and now >= 300:
        if expansion_site(obs, state, index) >= 0 and resource_town_count(obs, state, index) < 9:
            try_expand(obs, state, out, index, False)
        else:
            key = 'macro_hatch_' + str(len(index['towns']))
            try_build(obs, state, out, index, key, HATCH, home_build_point(obs, state, index, key), 'near', False)
    return done(state, out)


# ---------------------------------------------------------------- macro: tech and research

def lair_due(obs, state, index):
    now = state['now']
    if structure_count(state, index, LAIR) > 0 or structure_count(state, index, WARREN) == 0:
        return False
    roaches = unit_count(index, ROACH) + unit_count(index, RAVAGER)
    if state['flags']['early_pressure'] and roaches < 8:
        return False
    return (unit_count(index, DRONE) >= 28 and roaches >= 6) or now >= 300


def morph_town(obs, state, out, index, source_type, result_type, cost, owner):
    candidates = [t for t in ready_of(index, source_type) if not t['orders'] and is_free(state, t['tag'])]
    if source_type == HATCH:
        main = main_town(obs, index)
        candidates.sort(key=lambda t: (0 if main is not None and t['tag'] == main['tag'] else 1, t['tag']))
    if not candidates:
        return 'no_producer'
    if issue_train(state, out, candidates[0], result_type, [cost[0], cost[1], 0], owner):
        return 'issued'
    reserve(state, owner, cost[0], cost[1])
    return 'saving'


def research_requirement_met(obs, index, row):
    if row[4] > town_tier(index):
        return False
    if row[5] and row[5] not in obs['upgrades']:
        return False
    if row[0] in MELEE_UPGRADES and not tech_ready(index, CAVERN):
        return False
    return True


def macro_tech(obs, state):
    out = []
    index = obs['index']
    plan = state['plan']
    now = state['now']
    if plan.get('emergency'):
        return done(state, out)
    if lair_due(obs, state, index):
        morph_town(obs, state, out, index, HATCH, LAIR, [150, 100], 'lair')
    if tech_ready(index, PIT) and tech_ready(index, LAIR) and structure_count(state, index, HIVE) == 0:
        morph_town(obs, state, out, index, LAIR, HIVE, [200, 150], 'hive')
    reserved_once = False
    for row in RESEARCH_PLAN:
        upgrade = row[0]
        if upgrade in obs['upgrades'] or str(upgrade) in state['research']:
            continue
        if now < row[6] or not research_requirement_met(obs, index, row):
            continue
        producers = [u for u in index['structures'] if u['unit_type'] in row[1] and u['build_progress'] >= 1
                     and not u['orders'] and is_free(state, u['tag'])]
        if not producers:
            continue
        owner = 'research_' + str(upgrade)
        if issue_research(state, out, producers[0], upgrade, row[2], row[3], owner):
            state['research'][str(upgrade)] = {'producer': producers[0]['tag'], 'at': now}
            release_reserve(state, owner)
        elif not reserved_once and plan['phase'] != 'opening' and obs['vespene'] >= row[3]:
            reserve(state, owner, row[2], row[3])
            reserved_once = True
    return done(state, out)


# ---------------------------------------------------------------- macro: queens

def macro_queens(obs, state):
    out = []
    index = obs['index']
    if not tech_ready(index, POOL):
        return done(state, out)
    target = state['plan']['queen_target']
    count = unit_count(index, QUEEN)
    idle = [t for t in index['towns_ready'] if not t['orders'] and is_free(state, t['tag'])]
    for town in idle:
        if count >= target:
            break
        if issue_train(state, out, town, QUEEN, [150, 0, 2], 'queen'):
            count += 1
        else:
            break
    inject_short = count < min(target, len(index['towns_ready']) + 1)
    if count < target and idle and (inject_short or state['now'] < 300) and not state['plan'].get('emergency'):
        reserve(state, 'queen', 150, 0)
    return done(state, out)


# ---------------------------------------------------------------- macro: larva units

def army_supply_with_pending(index):
    supply = army_supply_of(index['army'])
    for unit_type in [LING, ROACH, HYDRA, ULTRA, CORRUPTOR]:
        ability = LARVA_ABILITY[unit_type]
        eggs = index['egg_orders'].get(ability, 0)
        supply += eggs * (1 if unit_type == LING else SUPPLY_OF[unit_type])
    supply += len(index['by_type'].get(687, [])) * 3
    return supply


def type_supply(index, unit_type):
    if unit_type == ROACH:
        return 2 * unit_count(index, ROACH) + 3 * unit_count(index, RAVAGER)
    return SUPPLY_OF.get(unit_type, 1) * unit_count(index, unit_type)


def larva_unit_available(index, unit_type):
    requirement = {LING: POOL, ROACH: WARREN, HYDRA: DEN, ULTRA: CAVERN, CORRUPTOR: SPIRE}
    return tech_ready(index, requirement[unit_type])


def pick_army_unit(obs, state, index, plan):
    shares = plan['composition']
    total = army_supply_with_pending(index) + 4
    rows = []
    for unit_type in [ROACH, HYDRA, ULTRA, CORRUPTOR]:
        share = shares.get(unit_type, 0)
        if unit_type == ROACH:
            share += shares.get(RAVAGER, 0)
        if share <= 0 or not larva_unit_available(index, unit_type):
            continue
        current = type_supply(index, unit_type)
        rows.append([-(share * total - current), unit_type])
    rows.sort()
    for row in rows:
        unit_type = row[1]
        cost = UNIT_COST[unit_type]
        if can_afford(state, cost[0], cost[1], cost[2], 'army'):
            return unit_type
        ledger = state['ledger']
        if ledger['m'] < cost[0]:
            return None
    if larva_unit_available(index, LING) and can_afford(state, 50, 0, 1, 'army'):
        if not rows or state['ledger']['g'] < 25 or plan.get('emergency') or state['ledger']['m'] >= 400:
            return LING
    return None


def larva_choice(obs, state, index, plan, drones, army_supply, army_tech):
    # Emergency and the safety floor take every larva; a larger observed enemy army is
    # matched by interleaving with drones so scouting their army never freezes the economy.
    if plan.get('emergency') or (army_tech and army_supply < plan['army_floor']):
        return 'army'
    target = plan['drone_target']
    match = plan['army_match']
    if army_tech and army_supply < match and drones < target:
        army_gap = (match - army_supply) / max(1.0, match)
        drone_gap = (target - drones) / max(1.0, target)
        return 'army' if army_gap >= drone_gap else DRONE
    if drones < target:
        return DRONE
    if obs['supply_used'] < 199:
        return 'army'
    return None


def macro_units(obs, state):
    out = []
    index = obs['index']
    plan = state['plan']
    now = state['now']
    drones = unit_count(index, DRONE)
    army_supply = army_supply_with_pending(index)
    flags = state['flags']
    larva_rows = [l for l in index['larva'] if is_free(state, l['tag'])]
    # One zergling pair for the opening scout; later pairs replace dead scouts.
    roles = state['roles']
    scouts_alive = any(v == 'scout' for k, v in roles.items() if k in index['own_tags'])
    watch_alive = any(v == 'watch' for k, v in roles.items() if k in index['own_tags'])
    free_lings = [l for l in units_of(index, LING) if not is_scout_role(roles.get(str(l['tag'])))]
    ling_eggs = index['egg_orders'].get(LARVA_ABILITY[LING], 0)
    first_pair = flags['scout_pairs'] == 0
    missing_role = (not scouts_alive) or (not watch_alive)
    replacement = now >= 300 and flags['scout_pairs'] < 10 and obs['minerals'] >= 100 and missing_role
    if tech_ready(index, POOL) and not free_lings and ling_eggs == 0 and (first_pair or replacement) and larva_rows:
        if issue_train(state, out, larva_rows[0], LING, [50, 0, 1], 'scout'):
            flags['scout_pairs'] += 1
            larva_rows = larva_rows[1:]
    army_tech = tech_ready(index, WARREN) or flags['early_pressure']
    for larva in larva_rows:
        choice = larva_choice(obs, state, index, plan, drones, army_supply, army_tech)
        if choice == 'army':
            choice = pick_army_unit(obs, state, index, plan)
            if choice is None and drones < 13:
                choice = DRONE
        if choice is None:
            break
        cost = UNIT_COST[choice]
        if not issue_train(state, out, larva, choice, cost, 'larva'):
            break
        if choice == DRONE:
            drones += 1
        else:
            army_supply += SUPPLY_OF.get(choice, 1) * (2 if choice == LING else 1)
    return done(state, out)


# ---------------------------------------------------------------- macro: unit morphs

def macro_morphs(obs, state):
    out = []
    index = obs['index']
    plan = state['plan']
    now = state['now']
    if plan.get('emergency'):
        return done(state, out)
    enemies = index['enemy_combat']
    rally = plan['rally']
    if tech_ready(index, WARREN) and plan['phase'] != 'opening':
        share = plan['composition'].get(RAVAGER, 0)
        ravagers = unit_count(index, RAVAGER)
        roaches = units_of(index, ROACH)
        target = int(share * plan.get('army_supply', 0) / 3)
        if tech_ready(index, LAIR) and len(roaches) >= 6:
            target = max(target, 2)
        if obs['vespene'] >= 500 and len(roaches) >= 6:
            # Gas sink: banked gas becomes ravagers (25/75) instead of idling.
            target += 2
        target = min(target, 8)
        if ravagers < target and obs['supply_left'] >= 1:
            calm = [r for r in roaches if is_free(state, r['tag']) and health_fraction(r) >= 0.8
                    and not within(enemies, r, 12) and d2(r, rally) <= 900]
            calm.sort(key=lambda r: (d2(r, rally), r['tag']))
            if calm:
                issue_train(state, out, calm[0], RAVAGER, [25, 75, 1], 'morph')
    if tech_ready(index, LAIR):
        wanted = 1
        if now >= 600 or state['flags']['lurkers']:
            wanted = 2
        if unit_count(index, OVERSEER) < wanted:
            posted = state['posts']
            candidates = [o for o in index['overlords'] if is_free(state, o['tag']) and not within(enemies, o, 12)]
            candidates.sort(key=lambda o: (1 if str(o['tag']) in posted else 0, d2(o, rally), o['tag']))
            if candidates:
                issue_train(state, out, candidates[0], OVERSEER, [50, 50, 0], 'morph')
    return done(state, out)


# ---------------------------------------------------------------- workers

def worker_order_target(drone):
    for order in drone['orders'][:1]:
        if order['ability_id'] in GATHER_ABILITIES and order['target'] and order['target']['kind'] == 'unit':
            return order['target']['tag']
    return None


def worker_safety(obs, state, out, index, drones):
    now = state['now']
    handled = {}
    towns = index['towns_ready']
    enemies = [e for e in index['enemy_combat'] if e['unit_type'] in HITS_GROUND and not e['is_structure']]
    if not enemies:
        return handled
    safe_towns = [t for t in towns if not within(enemies, t, 20)]
    for town in towns:
        local = within(enemies, town, 13)
        if not local:
            continue
        threat = sum(unit_power(e) for e in local)
        defenders = within(index['army'] + index['queens'] + ready_of(index, SPINE), town, 15)
        defense = sum(unit_power(u) for u in defenders)
        nearby = within(drones, town, 14)
        lings_only = all(e['unit_type'] in (LING, 104) for e in local) and len(local) <= 6
        if lings_only and defense < threat and now < 360:
            for e in local:
                attackers = sorted(within(nearby, e, 6), key=lambda d: (d2(d, e), d['tag']))[:3]
                for d in attackers:
                    if str(d['tag']) not in handled and is_free(state, d['tag']):
                        issue_unit_command(state, out, d, 'attack', e['tag'])
                        handled[str(d['tag'])] = True
            continue
        if threat >= 100 and threat > 1.2 * defense:
            refuge = nearest([t for t in safe_towns if t['tag'] != town['tag']], town)
            for d in nearby:
                if str(d['tag']) in handled or not is_free(state, d['tag']):
                    continue
                if refuge is not None:
                    patches = index['town_minerals'].get(str(refuge['tag']), [])
                    patch = nearest(patches, refuge)
                    if patch is not None:
                        issue_unit_command(state, out, d, 'gather', patch['tag'])
                    else:
                        issue_point(obs, state, out, d, 'move', refuge, 4)
                else:
                    center = centroid(local, town)
                    issue_point(obs, state, out, d, 'move', toward(obs, center, d, 18), 4)
                state['flee'][str(d['tag'])] = now + 10
                handled[str(d['tag'])] = True
    return handled


def worker_actions(obs, state):
    out = []
    index = obs['index']
    now = state['now']
    plan = state['plan']
    busy = {str(rec['worker']): True for rec in state['builds'].values()}
    drones = [d for d in index['drones'] if str(d['tag']) not in busy and state['roles'].get(str(d['tag'])) not in ('scout', 'builder')
              and not any(o['ability_id'] in BUILD_ABILITY.values() for o in d['orders'])]
    handled = worker_safety(obs, state, out, index, drones)
    for key in list(state['flee'].keys()):
        if state['flee'][key] < now:
            state['flee'].pop(key)
    drones = [d for d in drones if str(d['tag']) not in handled and str(d['tag']) not in state['flee'] and is_free(state, d['tag'])]
    towns = [t for t in index['towns_ready'] if len(index['town_minerals'].get(str(t['tag']), [])) > 0]
    if not towns:
        return done(state, out)
    patch_owner = {}
    for t in towns:
        for p in index['town_minerals'].get(str(t['tag']), []):
            patch_owner[str(p['tag'])] = t['tag']
    patch_load = {}
    town_load = {str(t['tag']): 0 for t in towns}
    extractor_tags = {}
    extractors = [x for x in ready_of(index, EXTRACTOR) if x['vespene_contents'] > 0 and any(d2(x, t) <= 144 for t in index['towns_ready'])]
    for x in extractors:
        extractor_tags[str(x['tag'])] = x
    for d in index['drones']:
        tag = worker_order_target(d)
        if tag is None:
            continue
        patch_load[str(tag)] = patch_load.get(str(tag), 0) + 1
        owner = patch_owner.get(str(tag))
        if owner is not None:
            town_load[str(owner)] = town_load.get(str(owner), 0) + 1
    capacity = {str(t['tag']): 2 * len(index['town_minerals'].get(str(t['tag']), [])) for t in towns}
    # gas staffing
    desired = plan.get('gas_per_extractor', 3)
    mineral_drones = [d for d in drones if worker_order_target(d) is not None and str(worker_order_target(d)) in patch_owner
                      and not any(o['ability_id'] in RETURN_ABILITIES for o in d['orders'])]
    for x in extractors:
        key = str(x['tag'])
        assigned = x['assigned_harvesters']
        if assigned < desired and now - state['gas_assign'].get(key, -999) >= 2.0:
            candidate = nearest([d for d in mineral_drones if is_free(state, d['tag'])], x)
            if candidate is not None and issue_unit_command(state, out, candidate, 'gather', x['tag']):
                state['gas_assign'][key] = now
                owner = patch_owner.get(str(worker_order_target(candidate)))
                if owner is not None:
                    town_load[str(owner)] -= 1
        elif assigned > desired and now - state['gas_assign'].get(key, -999) >= 2.0:
            gas_drones = [d for d in drones if worker_order_target(d) == x['tag'] and is_free(state, d['tag'])]
            town = nearest(towns, x)
            patch = nearest(index['town_minerals'].get(str(town['tag']), []), x) if town else None
            if gas_drones and patch is not None:
                if issue_unit_command(state, out, gas_drones[0], 'gather', patch['tag']):
                    state['gas_assign'][key] = now
    # idle or orphaned drones
    for d in drones:
        if not is_free(state, d['tag']):
            continue
        target = worker_order_target(d)
        returning = any(o['ability_id'] in RETURN_ABILITIES for o in d['orders'])
        valid = target is not None and (str(target) in patch_owner or str(target) in extractor_tags)
        if returning or valid:
            continue
        if d['orders'] and not d['is_idle'] and target is None:
            moving = any(o['ability_id'] in MOVE_ABILITIES for o in d['orders'])
            if not moving:
                continue
        town = choose_mining_town(towns, town_load, capacity, d)
        patch = choose_patch(index, town, patch_load, d)
        if patch is not None and issue_unit_command(state, out, d, 'gather', patch['tag']):
            town_load[str(town['tag'])] = town_load.get(str(town['tag']), 0) + 1
            patch_load[str(patch['tag'])] = patch_load.get(str(patch['tag']), 0) + 1
    # saturation balancing
    if now - state['last_transfer_at'] >= 4:
        moved = 0
        for town in towns:
            key = str(town['tag'])
            extra = town_load.get(key, 0) - capacity[key]
            if extra <= 1:
                continue
            receivers = [t for t in towns if town_load.get(str(t['tag']), 0) < capacity[str(t['tag'])] - 1 and t['tag'] != town['tag']]
            if not receivers:
                continue
            movers = [d for d in drones if is_free(state, d['tag']) and patch_owner.get(str(worker_order_target(d))) == town['tag']
                      and not any(o['ability_id'] in RETURN_ABILITIES for o in d['orders'])]
            for d in movers[:min(extra, 4)]:
                receiver = min(receivers, key=lambda t: (town_load.get(str(t['tag']), 0) - capacity[str(t['tag'])], d2(t, town)))
                patch = choose_patch(index, receiver, patch_load, receiver)
                if patch is not None and issue_unit_command(state, out, d, 'gather', patch['tag']):
                    town_load[str(receiver['tag'])] = town_load.get(str(receiver['tag']), 0) + 1
                    town_load[key] -= 1
                    moved += 1
        if moved:
            state['last_transfer_at'] = now
    return done(state, out)


def choose_mining_town(towns, town_load, capacity, drone):
    open_towns = [t for t in towns if town_load.get(str(t['tag']), 0) < capacity[str(t['tag'])]]
    pool = open_towns or towns
    return min(pool, key=lambda t: (d2(t, drone), t['tag']))


def choose_patch(index, town, patch_load, origin):
    patches = index['town_minerals'].get(str(town['tag']), [])
    if not patches:
        return None
    return min(patches, key=lambda p: (patch_load.get(str(p['tag']), 0), d2(p, town), p['tag']))


# ---------------------------------------------------------------- queens and abilities

def assign_queens(obs, state, index):
    homes = state['queen_home']
    towns = {str(t['tag']): t for t in index['towns_ready']}
    for key in list(homes.keys()):
        if homes[key] != 'creep' and homes[key] != 'defense' and str(homes[key]) not in towns:
            homes.pop(key)
    claimed = {str(v): True for v in homes.values()}
    queens = sorted(index['queens'], key=lambda q: q['tag'])
    for town in sorted(index['towns_ready'], key=lambda t: t['tag']):
        if str(town['tag']) in claimed:
            continue
        free = [q for q in queens if str(q['tag']) not in homes]
        candidate = nearest(free, town)
        if candidate is None:
            break
        homes[str(candidate['tag'])] = town['tag']
        claimed[str(town['tag'])] = True
    creep_assigned = any(v == 'creep' for v in homes.values())
    for q in queens:
        if str(q['tag']) not in homes:
            if not creep_assigned:
                homes[str(q['tag'])] = 'creep'
                creep_assigned = True
            else:
                homes[str(q['tag'])] = 'defense'


def try_transfuse(obs, state, out, index, queen):
    if queen['energy'] < 50 or state['now'] - state['casts'].get(str(queen['tag']), -999) < 1.0:
        return False
    candidates = [u for u in index['army'] + index['queens'] if u['tag'] != queen['tag'] and not u['is_flying']
                  and u['health_max'] - u['health'] >= 75 and u['health'] / max(1.0, u['health_max']) < 0.5
                  and d2(u, queen) <= 64]
    if not candidates:
        return False
    best = max(candidates, key=lambda u: (POWER.get(u['unit_type'], 0), -u['health'], -u['tag']))
    return issue_cast(state, out, queen, TRANSFUSE, unit_target(best['tag']))


def creep_target(obs, state, index, queen, home):
    enemy = state.get('enemy_start', obs['map']['center'])
    attempts = state['creep_attempts'].get(str(queen['tag']), 0)
    lateral = [0, 4, -4, 7, -7, 2, -2][attempts % 7]
    return offset_point(obs, home, enemy, 8 + (attempts % 3), lateral)


def queen_actions(obs, state):
    out = []
    index = obs['index']
    now = state['now']
    assign_queens(obs, state, index)
    towns = {str(t['tag']): t for t in index['towns_ready']}
    front = forward_town(obs, state, index)
    threat = state['plan']['threat']
    enemies = index['enemy_combat']
    for queen in index['queens']:
        if not is_free(state, queen['tag']):
            continue
        role = state['queen_home'].get(str(queen['tag']))
        home = towns.get(str(role)) if role not in ('creep', 'defense') else front
        if home is None:
            home = front
        if try_transfuse(obs, state, out, index, queen):
            continue
        hold = state['plan'].get('hold_point')
        if state['plan'].get('defend_stance') == 'hold' and hold is not None and d2(queen, threat) <= 484 and d2(queen, hold) > 36:
            # Outmatched defence: queens fall back with the army instead of dying alone.
            issue_point(obs, state, out, queen, 'move', hold, 4)
            continue
        local = within(enemies, home, 20)
        if local and threat['value'] > 0:
            target = nearest(local, queen)
            if target is not None and d2(target, queen) <= 400:
                issue_point(obs, state, out, queen, 'attack', target, 3)
                continue
        recent_cast = now - state['casts'].get(str(queen['tag']), -999) < 3.0
        if role not in ('creep', 'defense') and queen['energy'] >= 25 and not recent_cast and home['build_progress'] >= 1:
            issue_cast(state, out, queen, INJECT, unit_target(home['tag']))
            state['injects'][str(home['tag'])] = now
            continue
        if role == 'creep' and queen['energy'] >= 25 and not recent_cast and tech_ready(index, POOL):
            p = creep_target(obs, state, index, queen, home)
            issue_cast(state, out, queen, CREEP_QUEEN, p)
            state['creep_attempts'][str(queen['tag'])] = state['creep_attempts'].get(str(queen['tag']), 0) + 1
            continue
        post = toward(obs, home, obs['map']['center'], 3) if role in ('creep', 'defense') else home
        if d2(queen, post) > 36:
            issue_point(obs, state, out, queen, 'move', post, 3)
    spread_creep_tumors(obs, state, out, index)
    return done(state, out)


def spread_creep_tumors(obs, state, out, index):
    # A tumor can spread once, about 11 s after it burrows; observation exposes no cooldown,
    # so wait 13 s after first sighting, try twice at most, and keep creep near our bases.
    enemy = state.get('enemy_start', obs['map']['center'])
    now = state['now']
    towns = index['towns']
    for tumor in units_of(index, TUMOR_BURROWED) + units_of(index, 138):
        key = str(tumor['tag'])
        record = state['tumors'].get(key)
        if record is None:
            record = {'seen': now, 'tries': 0}
            state['tumors'][key] = record
        if record['tries'] >= 2 or now - record['seen'] < 13:
            continue
        if record['tries'] == 1 and now - state['casts'].get(key, -999) < 20:
            continue
        if not any(d2(tumor, t) <= 1600 for t in towns):
            record['tries'] = 2
            continue
        lateral = 3 if tumor['tag'] % 2 == 0 else -3
        p = offset_point(obs, tumor, enemy, 8, lateral)
        if issue_cast(state, out, tumor, CREEP_TUMOR, p):
            record['tries'] += 1


# ---------------------------------------------------------------- scouting

def scout_actions(obs, state):
    out = []
    index = obs['index']
    manage_overlord_posts(obs, state, out, index)
    manage_ling_scouts(obs, state, out, index)
    return done(state, out)


def manage_overlord_posts(obs, state, out, index):
    now = state['now']
    posts = state['posts_plan']
    occupied = {}
    for tag, post in state['posts'].items():
        occupied[str(post)] = tag
    anti_air = [e for e in index['enemies'] if e['unit_type'] in ANTI_AIR_THREATS]
    home = obs['map']['start']
    for overlord in sorted(index['overlords'], key=lambda o: o['tag']):
        key = str(overlord['tag'])
        if not is_free(state, overlord['tag']):
            continue
        if key not in state['posts']:
            for i in range(len(posts)):
                if str(i) in occupied or str(i) in state['post_danger']:
                    continue
                state['posts'][key] = i
                occupied[str(i)] = key
                break
        post_index = state['posts'].get(key)
        danger = within(anti_air, overlord, 11)
        if danger or health_fraction(overlord) < 0.6:
            if post_index is not None:
                state['post_danger'][str(post_index)] = now
                state['posts'].pop(key)
            retreat = toward(obs, overlord, home, 14)
            issue_point(obs, state, out, overlord, 'move', retreat, 3)
            continue
        if post_index is None:
            continue
        post = posts[post_index]
        if d2(overlord, post) > 9:
            issue_point(obs, state, out, overlord, 'move', post, 2.5)


def scout_route_points(obs, state, step):
    expansions = obs['map']['expansions']
    enemy = state.get('enemy_start', obs['map']['center'])
    route = []
    if state['enemy_natural_index'] >= 0 and expansions:
        route.append(expansions[state['enemy_natural_index']])
    route.append(enemy)
    route.append(obs['map']['center'])
    return route


def watch_post(obs, state):
    # A point on the enemy's attack path, 35% of the way from their natural to ours.
    expansions = obs['map']['expansions']
    enemy_side = state.get('enemy_start', obs['map']['center'])
    if state['enemy_natural_index'] >= 0 and expansions:
        enemy_side = expansions[state['enemy_natural_index']]
    our_side = obs['map']['start']
    if state['natural_index'] >= 0 and expansions:
        our_side = expansions[state['natural_index']]
    return toward(obs, enemy_side, our_side, 0.35 * dist(enemy_side, our_side)), our_side


def assign_ling_scout_roles(state, lings, now):
    # Opening: one route scout. From 5:00: also one watcher on the attack path.
    roles = state['roles']
    scouts = [l for l in lings if roles.get(str(l['tag'])) == 'scout']
    watchers = [l for l in lings if roles.get(str(l['tag'])) == 'watch']
    if state['mode'] == 'hunt':
        return scouts, watchers
    want_watch = 1 if now >= 300 else 0
    free = sorted([l for l in lings if not is_scout_role(roles.get(str(l['tag'])))], key=lambda l: l['tag'])
    for l in free:
        if len(watchers) < want_watch:
            roles[str(l['tag'])] = 'watch'
            watchers.append(l)
        elif len(scouts) < 1:
            roles[str(l['tag'])] = 'scout'
            state['scout_route'][str(l['tag'])] = 0
            scouts.append(l)
        else:
            break
    return scouts, watchers


def manage_watch_lings(obs, state, out, index, watchers):
    enemies = index['enemy_combat']
    post_and_home = watch_post(obs, state)
    post = post_and_home[0]
    home = post_and_home[1]
    for ling in watchers:
        danger = [e for e in within(enemies, ling, 8) if e['unit_type'] in HITS_GROUND]
        if danger:
            # Seen units are already in enemy memory; back off along the path and keep watching.
            issue_point(obs, state, out, ling, 'move', toward(obs, ling, home, 10), 3)
            continue
        if d2(ling, post) > 9:
            issue_point(obs, state, out, ling, 'move', post, 2.5)


def manage_ling_scouts(obs, state, out, index):
    now = state['now']
    lings = units_of(index, LING)
    groups = assign_ling_scout_roles(state, lings, now)
    scouts = groups[0]
    manage_watch_lings(obs, state, out, index, groups[1])
    enemies = index['enemy_combat']
    expansions = obs['map']['expansions']
    for ling in scouts:
        key = str(ling['tag'])
        step = state['scout_route'].get(key, 0)
        route = scout_route_points(obs, state, step)
        if step < len(route):
            goal = route[step]
        else:
            candidates = hunt_candidates(obs, state, ling)
            if candidates:
                goal = expansions[candidates[0]]
            else:
                goal = obs['map']['center']
        danger = [e for e in within(enemies, ling, 7) if e['unit_type'] in HITS_GROUND]
        if d2(ling, goal) <= 16 or (danger and health_fraction(ling) < 0.7 and step < len(route)):
            state['scout_route'][key] = step + 1
            continue
        if danger and health_fraction(ling) < 0.5:
            issue_point(obs, state, out, ling, 'move', toward(obs, ling, obs['map']['start'], 12), 3)
            continue
        issue_point(obs, state, out, ling, 'move', goal, 3)


# ---------------------------------------------------------------- army control

def our_effectiveness(ours, theirs):
    total = sum(unit_power(e) for e in theirs)
    if total <= 0:
        return sum(unit_power(u) for u in ours)
    air = sum(unit_power(e) for e in theirs if e['is_flying'])
    ground = total - air
    value = 0.0
    for u in ours:
        reach = (ground if u['unit_type'] in HITS_GROUND else 0) + (air if u['unit_type'] in HITS_AIR else 0)
        value += unit_power(u) * reach / total
    return value


def engagement_ratio(obs, ours, theirs):
    mine = our_effectiveness(ours, theirs) * upgrade_bonus(obs)
    enemy = our_effectiveness(theirs, ours)
    return mine / max(1.0, enemy), enemy


def bile_priority(enemy):
    score = 1.0
    if enemy['unit_type'] in STATIC_TARGETS:
        score = 4.0
    elif enemy['unit_type'] in (111, 502, 688, 107):
        score = 2.5
    return (-score, health_fraction(enemy), enemy['tag'])


def ravager_bile(obs, state, out, unit, enemies, used_points):
    now = state['now']
    if now - state['casts'].get(str(unit['tag']), -999) < 7.5:
        return False
    targets = within(enemies, unit, 9)
    if not targets:
        return False
    targets.sort(key=bile_priority)
    for e in targets:
        if any(d2(p, e) <= 1.5 for p in used_points):
            continue
        if issue_cast(state, out, unit, BILE, clamp_point(obs, e['x'], e['y'])):
            used_points.append({'x': e['x'], 'y': e['y']})
            return True
    return False


def hydra_air_focus(state, out, unit, enemies):
    air = [e for e in within(enemies, unit, 7) if e['is_flying'] and e['unit_type'] in AIR_TARGETS]
    if not air:
        return False
    target = min(air, key=lambda e: (health_fraction(e), d2(e, unit), e['tag']))
    return issue_unit_command(state, out, unit, 'attack', target['tag'])


def fighting(unit, enemies, reach):
    if not unit['orders']:
        return False
    if unit['orders'][0]['ability_id'] not in ATTACK_ABILITIES:
        return False
    return bool(within(enemies, unit, reach))


def focus_reach(obs, unit):
    reach = FOCUS_RANGE.get(unit['unit_type'], 0.0) + 1.5
    if unit['unit_type'] == HYDRA and GROOVED_SPINES in obs['upgrades']:
        reach += 1.0
    return reach


def focus_damage(obs, unit):
    levels = sum(1 for up in MISSILE_UPGRADES if up in obs['upgrades'])
    return 2.0 * (FOCUS_DAMAGE.get(unit['unit_type'], 0) + levels)


def can_shoot(unit, enemy):
    if enemy['is_flying']:
        return unit['unit_type'] in HITS_AIR
    return unit['unit_type'] in HITS_GROUND


def current_attack_tag(unit):
    for order in unit['orders'][:1]:
        target = order['target']
        if order['ability_id'] in ATTACK_ABILITIES and target and target['kind'] == 'unit':
            return target['tag']
    return None


def assign_focus_fire(obs, state, out, units, enemies):
    # Every first big fight of stage1-single3-gen2 met 2-6 Infestors, 2 Vipers and/or
    # 2 Lurkers. Shooters already in reach focus them, highest priority and lowest health
    # first, until two attacks of the assigned shooters cover the target's health and shield.
    # Returns the tags that hold a focus target this tick (claimed in the ledger).
    targets = [e for e in enemies if e['unit_type'] in FOCUS_PRIORITY]
    focused = {}
    if not targets:
        return focused
    targets.sort(key=lambda e: (-FOCUS_PRIORITY[e['unit_type']], e['health'] + e['shield'], e['tag']))
    shooters = [u for u in units if u['unit_type'] in FOCUS_DAMAGE and is_free(state, u['tag'])]
    for e in targets:
        need = e['health'] + e['shield'] + 2.0
        candidates = []
        for u in shooters:
            if str(u['tag']) in focused or not can_shoot(u, e):
                continue
            reach = focus_reach(obs, u)
            if d2(u, e) <= reach * reach:
                candidates.append(u)
        # Shooters already on this target keep it first, so the assignment does not churn.
        candidates.sort(key=lambda u: (0 if current_attack_tag(u) == e['tag'] else 1, d2(u, e), u['tag']))
        for u in candidates:
            if need <= 0:
                break
            if not is_free(state, u['tag']):
                continue
            if current_attack_tag(u) != e['tag']:
                if not issue_unit_command(state, out, u, 'attack', e['tag']):
                    continue
            else:
                claim(state, u['tag'])
            focused[str(u['tag'])] = e['tag']
            need -= focus_damage(obs, u)
    return focused


def chasing_far_target(obs, unit, enemies_by_tag):
    # A unit-targeted attack makes the unit follow its target; once a focus target is out of
    # reach + 3 (retreating Infestor, Viper flying back) the unit returns to the group order.
    tag = current_attack_tag(unit)
    if tag is None:
        return False
    target = enemies_by_tag.get(str(tag))
    if target is None or target['unit_type'] not in FOCUS_PRIORITY:
        return False
    reach = focus_reach(obs, unit) + 3.0
    return d2(unit, target) > reach * reach


def engage_group(obs, state, out, units, enemies, origin):
    center = centroid(enemies, origin)
    used_points = []
    for unit in units:
        if unit['unit_type'] == RAVAGER and is_free(state, unit['tag']):
            ravager_bile(obs, state, out, unit, enemies, used_points)
    assign_focus_fire(obs, state, out, units, enemies)
    visible = obs['index']['enemies'] if 'index' in obs else enemies
    enemies_by_tag = {str(e['tag']): e for e in visible}
    for unit in units:
        if not is_free(state, unit['tag']):
            continue
        if unit['unit_type'] in (HYDRA, CORRUPTOR) and hydra_air_focus(state, out, unit, enemies):
            continue
        if fighting(unit, enemies, 8) and not chasing_far_target(obs, unit, enemies_by_tag):
            continue
        if unit['unit_type'] == LING and d2(unit, center) > 25:
            wrap = offset_point(obs, origin, center, dist(origin, center) + 3, 4 if unit['tag'] % 2 == 0 else -4)
            issue_point(obs, state, out, unit, 'attack', wrap, 3)
            continue
        issue_point(obs, state, out, unit, 'attack', center, 4)


def move_overseers(obs, state, out, index, center, rally):
    lurker_spots = [r for r in state['enemy'].values() if r['t'] in (502, 503) and state['now'] - r['seen'] < 30]
    overseers = sorted(index['overseers'], key=lambda o: o['tag'])
    anti_air = [e for e in index['enemies'] if e['unit_type'] in ANTI_AIR_THREATS]
    for i in range(len(overseers)):
        o = overseers[i]
        if not is_free(state, o['tag']):
            continue
        if health_fraction(o) < 0.45:
            issue_point(obs, state, out, o, 'move', rally, 3)
            continue
        if i == 0:
            goal = center
            near_lurker = nearest(lurker_spots, center)
            if near_lurker is not None and d2(near_lurker, center) <= 400:
                goal = toward(obs, center, near_lurker, 4)
            elif within(anti_air, o, 9) and not within(index['army'], o, 6):
                goal = toward(obs, center, rally, 3)
            issue_point(obs, state, out, o, 'move', goal, 2.5)
        else:
            issue_point(obs, state, out, o, 'move', rally, 4)


def local_retreat_check(obs, state, index, core, center):
    enemies = within(index['enemy_combat'], center, 15)
    if not enemies:
        return False
    ratio, enemy_value = engagement_ratio(obs, core, enemies)
    committed = obs['supply_used'] >= 170 and obs['minerals'] >= 600
    threshold = 0.35 if committed else 0.6
    state['plan']['local_ratio'] = ratio
    if enemy_value >= 250 and ratio < threshold:
        state['retreat_until'] = state['now'] + 18
        set_mode(state, 'retreat', 'local_ratio_' + str(round(ratio, 2)))
        return True
    return False


def army_actions(obs, state):
    out = []
    index = obs['index']
    plan = state['plan']
    rally = plan['rally']
    army = [u for u in index['army'] if not is_scout_role(state['roles'].get(str(u['tag']))) and is_free(state, u['tag'])]
    center = plan.get('army_center', rally)
    move_overseers(obs, state, out, index, center, rally)
    if not army:
        return done(state, out)
    mode = state['mode']
    enemies = index['enemy_combat']
    if mode in ('attack', 'hunt'):
        core = within(army, center, 16)
        if local_retreat_check(obs, state, index, core, center):
            mode = 'retreat'
    if mode == 'defend':
        defend_actions(obs, state, out, index, army, rally)
        return done(state, out)
    if mode == 'retreat':
        for unit in army:
            if d2(unit, rally) > 64:
                issue_point(obs, state, out, unit, 'move', rally, 4)
        return done(state, out)
    if mode == 'gather':
        for unit in army:
            near = within(enemies, unit, 9)
            if near and d2(unit, rally) <= 400:
                engage_group(obs, state, out, [unit], near, rally)
            elif d2(unit, rally) > 36:
                issue_point(obs, state, out, unit, 'attack', rally, 4)
        return done(state, out)
    attack_actions(obs, state, out, index, army, center, rally)
    return done(state, out)


def defense_hold_point(obs, state, index, threat_point):
    # Fallback position between the main hatchery and the threat. None means the threat is
    # already at the main, where everything must fight.
    main = main_town(obs, index)
    anchor = main if main is not None else obs['map']['start']
    distance = dist(anchor, threat_point)
    if distance <= 30:
        return None
    return toward(obs, anchor, threat_point, min(10.0, 0.3 * distance))


def plan_defense(obs, state, index, plan, army):
    # stage1-single3-gen1 sent every unit at the threat wherever it was, so a 2,700-4,000
    # value attack destroyed reinforcements in groups of 2-10 supply (25 roaches + 10 hydras
    # lost for 4 roaches + 2 hydras in seed 700400001). Now the army commits only when the whole
    # force plus static defence can contest the threat; otherwise it masses at a hold point.
    # Decided here (before queen and army leaves) so both read the same stance.
    now = state['now']
    threat = plan['threat']
    objective = state['objective'] or {'x': threat['x'], 'y': threat['y']}
    bonus = upgrade_bonus(obs)
    total = army_power(army) * bonus + threat['defense']
    engaged_power = army_power(within(army, objective, 16)) * bonus + threat['defense']
    hold = defense_hold_point(obs, state, index, objective)
    strong_enough = total >= 0.85 * threat['value']
    if strong_enough or hold is None:
        state['defend_commit_until'] = now + 5
    commit = threat['value'] < 300 or strong_enough or hold is None or now < state['defend_commit_until']
    plan['defend_power'] = round(total)
    plan['defend_stance'] = 'commit' if commit else 'hold'
    plan['hold_point'] = hold
    plan['front_holds'] = engaged_power >= 0.6 * threat['value']


def defend_actions(obs, state, out, index, army, rally):
    plan = state['plan']
    threat = plan['threat']
    objective = state['objective'] or {'x': threat['x'], 'y': threat['y']}
    enemies = index['enemy_combat']
    hold = plan.get('hold_point')
    if plan.get('defend_stance', 'commit') == 'commit' or hold is None:
        local = within(enemies, objective, 18)
        if local:
            engage_group(obs, state, out, army, local, rally)
        else:
            for unit in army:
                issue_point(obs, state, out, unit, 'attack', objective, 4)
        return
    front_holds = plan.get('front_holds', False)
    for unit in army:
        if not is_free(state, unit['tag']):
            continue
        near_enemies = within(enemies, unit, 7)
        at_hold = d2(unit, hold) <= 100
        if near_enemies and (at_hold or front_holds):
            engage_group(obs, state, out, [unit], near_enemies, hold)
            continue
        if d2(unit, hold) > 36:
            issue_point(obs, state, out, unit, 'move', hold, 4)


def attack_actions(obs, state, out, index, army, center, rally):
    objective = state['objective'] or {'x': rally['x'], 'y': rally['y'], 'kind': 'rally'}
    enemies = index['enemy_combat']
    targets_near = within(enemies + [e for e in index['enemy_structures'] if e['unit_type'] not in (98, 99)], center, 14)
    engaged = within(enemies, center, 14)
    main = []
    reinforcements = []
    for unit in army:
        if d2(unit, center) <= 22 * 22:
            main.append(unit)
        else:
            reinforcements.append(unit)
    if engaged:
        engage_group(obs, state, out, main, engaged, center)
    elif targets_near:
        for unit in main:
            if fighting(unit, targets_near, 8):
                continue
            issue_point(obs, state, out, unit, 'attack', centroid(targets_near, objective), 4)
    else:
        # Engine pathing goes to the objective itself (no straight-line waypoints into cliffs);
        # units far ahead of the army center are leashed back so the army arrives together.
        goal = clamp_point(obs, objective['x'], objective['y'])
        center_distance = dist(center, objective)
        for unit in main:
            if len(main) >= 6 and dist(unit, objective) < center_distance - 9:
                issue_point(obs, state, out, unit, 'attack', center, 4)
            else:
                issue_point(obs, state, out, unit, 'attack', goal, 4)
    if state['mode'] == 'hunt':
        hunters = [u for u in main if u['unit_type'] == LING]
        expansions = obs['map']['expansions']
        goals = [expansions[i] for i in hunt_candidates(obs, state, center)]
        goals = goals + [row[1] for row in hunt_cells(obs, state, center)[:6]]
        for i in range(len(hunters)):
            if goals:
                issue_point(obs, state, out, hunters[i], 'attack', goals[i % len(goals)], 4)
    waiting = [u for u in reinforcements if d2(u, rally) <= 225]
    waiting_supply = army_supply_of(waiting)
    close = dist(center, rally) <= 45
    threat = state['plan']['threat']
    for unit in reinforcements:
        if not is_free(state, unit['tag']):
            continue
        local = within(enemies, unit, 9)
        if local:
            engage_group(obs, state, out, [unit], local, unit)
            continue
        if threat['value'] > 0 and d2(unit, threat) <= 1600:
            issue_point(obs, state, out, unit, 'attack', threat, 4)
            continue
        at_rally = d2(unit, rally) <= 225
        if at_rally and not close and waiting_supply < 10:
            if d2(unit, rally) > 36:
                issue_point(obs, state, out, unit, 'attack', rally, 4)
            continue
        issue_point(obs, state, out, unit, 'attack', center, 5)


CONDITIONS = {}
ACTIONS = {'observe_world': observe_world, 'assess_strategy': assess_strategy, 'macro_supply': macro_supply,
           'macro_structures': macro_structures, 'macro_tech': macro_tech, 'macro_queens': macro_queens,
           'macro_units': macro_units, 'macro_morphs': macro_morphs, 'worker_actions': worker_actions,
           'queen_actions': queen_actions, 'scout_actions': scout_actions, 'army_actions': army_actions}
