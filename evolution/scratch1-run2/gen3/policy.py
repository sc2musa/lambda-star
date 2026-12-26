"""scratch1-run2-gen3: drone-first pool/hatch/gas opening into a two-then-three
base roach/ravager wave (forced by 6:00), then roach/ravager/hydra macro with queens,
injects, creep, scouting memory, assessed attack waves and end-game base hunting.

Changes over scratch1-run2-gen2 (plan.json C1-C9):
C1 economic recovery leaf + drone-gated time fallbacks; C2 returning drones are never
re-tasked; C3 roach-prepare on scouted early roaches; C4 hold-or-engage home defense at the
threatened hatchery; C5 forward spines vs a large remembered enemy army; C6 earlier Hydra Den,
50/50 roach/hydra and gas spending; C7 overseer count/front placement and lurker bile
priority; C8 wave cohesion; C9 precise end-game hunt (unit-proximity visits, geyser points,
overlord net).

Pure behaviour-tree leaves: every leaf reads the observation and the persistent state
and returns intents; PolicyZerg submits them through python-sc2. The first leaf builds
a per-tick context (obs['ctx']) that later leaves share: unit indexes, a spending budget
(minerals/gas/supply consumed in leaf order), and a claim table so one unit receives at
most one command per tick.

Robustness (plan C1): observation rows with tag <= 0 are build/tumor placeholders and are
dropped from the context; every emitted intent passes sanitize_intents() so a malformed
intent is discarded instead of failing the game.
"""
POLICY_API_VERSION = 1

# ---------------------------------------------------------------- unit type ids (ids.json)
BANELING = 9
HATCHERY = 86
CREEPTUMOR = 87
EXTRACTOR = 88
SPAWNINGPOOL = 89
EVOLUTIONCHAMBER = 90
HYDRALISKDEN = 91
INFESTATIONPIT = 94
ROACHWARREN = 97
SPINECRAWLER = 98
SPORECRAWLER = 99
LAIR = 100
HIVE = 101
EGG = 103
DRONE = 104
ZERGLING = 105
OVERLORD = 106
HYDRALISK = 107
ROACH = 110
QUEEN = 126
OVERLORDCOCOON = 128
OVERSEER = 129
CREEPTUMORBURROWED = 137
CREEPTUMORQUEEN = 138
LARVA = 151
RAVAGERCOCOON = 687
RAVAGER = 688
EXTRACTORRICH = 1995

# Parent metadata (104, 105, 106, 89) retained first; further produced types follow.
UNIT_TYPES = [104, 105, 106, 89, 86, 100, 101, 88, 126, 110, 688, 107, 97, 90, 91, 94, 98, 99, 129]

# ---------------------------------------------------------------- ability ids (ids.json AbilityId)
AB_MOVE = 16
AB_ATTACK = 23
AB_INJECT = 251
AB_GATHER = 1183
AB_RETURN = 1184
AB_LAIR = 1216
AB_HIVE = 1218
AB_TRAIN_QUEEN = 1632
AB_TRANSFUSION = 1664
AB_TUMOR_QUEEN = 1694
AB_TUMOR_SPREAD = 1733
AB_OVERSEER = 1448
AB_RAVAGER = 2330
AB_BILE = 2338
CAST_ABILITIES = {251: True, 1664: True, 1694: True, 1733: True, 2338: True}

# Larva train abilities (orders on EGG units) by produced unit type.
TRAIN_ABILITY = {104: 1342, 105: 1343, 106: 1344, 107: 1345, 110: 1351}
# Drone build abilities by structure type, and the reverse map.
BUILD_ABILITY = {86: 1152, 88: 1154, 89: 1155, 90: 1156, 91: 1157, 94: 1160, 97: 1165, 98: 1166, 99: 1167}
BUILD_ABILITY_TYPE = {1152: 86, 1154: 88, 1155: 89, 1156: 90, 1157: 91, 1160: 94, 1165: 97, 1166: 98, 1167: 99}

# [minerals, vespene, supply] used for the policy's own budget (adapter re-checks resources).
COST = {104: [50, 0, 1], 105: [50, 0, 1], 106: [100, 0, 0], 107: [100, 50, 2], 110: [75, 25, 2],
        126: [150, 0, 2], 86: [300, 0, 0], 88: [25, 0, 0], 89: [200, 0, 0], 90: [75, 0, 0],
        91: [100, 100, 0], 94: [100, 100, 0], 97: [150, 0, 0], 98: [100, 0, 0], 99: [75, 0, 0],
        100: [150, 100, 0], 101: [200, 150, 0], 688: [25, 75, 1], 129: [50, 50, 0]}

TOWNHALL_TYPES = [86, 100, 101]
ARMY_TYPES = {105: True, 9: True, 110: True, 688: True, 107: True, 108: True, 502: True, 111: True,
              109: True, 112: True, 114: True}
WORKER_TYPES = {104: True, 45: True, 84: True}
NEVER_TARGET = {151: True, 103: True, 8: True, 113: True, 687: True, 128: True, 501: True}
STATIC_DEFENSE = {98: True, 99: True, 139: True, 140: True}
TUMOR_TYPES = [87, 137, 138]
GEYSER_TYPES = {342: True, 343: True, 344: True, 608: True, 880: True, 881: True}  # every *GEYSER UnitTypeId in ids.json

# Supply per unit (zergling = half of the 1-supply pair).
SUPPLY = {104: 1, 105: 0.5, 9: 0.5, 110: 2, 688: 3, 107: 2, 108: 2, 126: 2, 502: 3, 503: 3,
          111: 2, 109: 6, 112: 2, 114: 4, 494: 3, 499: 3, 118: 2, 117: 2, 119: 0.5, 115: 0.5}

# Combat power per unit at full health (Zerg mirror table, calibration needed).
POWER = {105: 0.55, 119: 0.55, 9: 1.0, 115: 1.0, 110: 2.0, 118: 2.0, 688: 3.0, 107: 2.2, 117: 2.2,
         126: 2.0, 125: 2.0, 108: 2.4, 112: 0.0, 502: 4.5, 503: 4.5, 111: 2.0, 127: 2.0, 109: 7.0,
         114: 7.0, 494: 2.0, 499: 2.0, 289: 0.3, 489: 0.8, 98: 3.0, 99: 0.0}
# Power counted only against air targets (spore crawler, corruptor).
AIR_ONLY_POWER = {99: 2.5, 112: 2.0}
# Units of ours that can shoot air.
CAN_HIT_AIR = {107: True, 126: True}
# Enemy anti-air units (threat to overseers/overlords).
ANTI_AIR = {107: True, 126: True, 108: True, 112: True, 99: True, 117: True}

TARGET_PRIORITY = {9: 10, 115: 10, 503: 9, 502: 9, 111: 9, 127: 9, 499: 9, 114: 9, 688: 8, 107: 8,
                   108: 8, 494: 8, 112: 7, 110: 6, 126: 6, 109: 6, 105: 5, 98: 4, 99: 3, 104: 3,
                   289: 3, 489: 4, 106: 2, 129: 2}
RANGE = {110: 4.0, 688: 6.0, 107: 5.0, 126: 5.0, 105: 0.2}
RANGE_AIR = {107: 5.0, 126: 7.0}
DAMAGE = {110: 16, 688: 16, 107: 12, 126: 8, 105: 5}

# Enemy intel flags by observed unit type.
INTEL_TYPES = {96: 'bane_nest', 97: 'roach_warren', 100: 'lair', 101: 'hive', 91: 'hydra_den',
               92: 'spire', 102: 'spire', 504: 'lurker_den', 94: 'infest_pit', 93: 'ultra_cavern',
               108: 'mutalisk', 112: 'corruptor', 114: 'broodlord', 502: 'lurker', 503: 'lurker',
               9: 'banelings', 115: 'banelings', 109: 'ultralisk', 499: 'viper', 111: 'infestor'}
AIR_FLAGS = ['spire', 'mutalisk', 'corruptor', 'broodlord']
LURKER_FLAGS = ['lurker_den', 'lurker']

# Army floor (army supply excluding queens) by game second; linear interpolation (plan C3).
# Drones are the default spend until ~4:30; the floor then rises to the first-wave size.
ARMY_FLOOR = [[0, 0], [150, 0], [165, 2], [240, 2], [270, 4], [300, 12], [330, 20], [360, 28],
              [420, 40], [480, 52], [600, 66], [840, 96], [1200, 120]]

# Ordered opening (B1-B12 of plan.json, plan C2).
OPENING = [['B1', 'drones', 9], ['B2', 'overlords', 2], ['B3', 'drones', 14], ['B4', 'pool', 1],
           ['B5', 'drones', 15], ['B6', 'natural', 2], ['B7', 'drones', 16], ['B8', 'extractor', 1],
           ['B9', 'overlords', 3], ['B10', 'queen', 1], ['B11', 'lings', 4], ['B12', 'queen', 2]]
# The opening ends at this game second even if a step is still waiting.
OPENING_TIMEOUT = 180.0

# [upgrade_id, research ability, producer types, minerals, gas, requirement tokens]
RESEARCH = [[66, 1253, [89], 100, 100, []],
            [2, 216, [97], 100, 100, ['lair']],
            [59, 1192, [90], 100, 100, []],
            [56, 1189, [90], 150, 150, []],
            [135, 1283, [91], 100, 100, ['hydras']],
            [134, 1282, [91], 100, 100, ['hydras']],
            [60, 1193, [90], 150, 150, ['lair', 59]],
            [57, 1190, [90], 225, 225, ['lair', 56]],
            [61, 1194, [90], 200, 200, ['hive', 60]],
            [58, 1191, [90], 300, 300, ['hive', 57]],
            [62, 1223, [100, 101], 100, 100, ['late', 'rich_gas']]]

# Unit vectors for rotating placements / creep candidates: 0, +-45, +-90, +-135, 180 degrees.
ROTATIONS = [[1.0, 0.0], [0.7071, 0.7071], [0.7071, -0.7071], [0.0, 1.0], [0.0, -1.0],
             [-0.7071, 0.7071], [-0.7071, -0.7071], [-1.0, 0.0]]
# Base offsets for tech structures away from the main mineral line: [rotation index, distance].
TECH_SPOT = {89: [0, 6.0], 97: [1, 7.0], 90: [2, 7.0], 91: [3, 8.0], 94: [4, 8.0], 86: [0, 11.0]}


# ================================================================ generic helpers
def initial_state():
    return {'phase': 'opening', 'opening_done': False, 'opening_step': '', 'map_info': None,
            'roles': {}, 'rally_since': {}, 'queen_home': {}, 'inject': {}, 'tumors': {},
            'bile': {}, 'transfuse': {}, 'stuck': {}, 'ovi_spot': {}, 'scouts': {}, 'pulled': {},
            'premove': None, 'enemy_structures': {}, 'enemy_army': {}, 'intel': {},
            'cooldowns': {}, 'place_try': {}, 'visited': {}, 'blocked_sites': {}, 'site_fail': {},
            'pressure_until': -1.0, 'last_scout': -999.0, 'want_scout_ling': False, 'creep_idx': 0,
            'last_transfer': -99.0, 'nat_checked': -1.0,
            # C9: geyser positions seen (tag -> [x, y]); bounded by the map's geysers.
            'geysers': {}, 'hunt_sweeps': 0, 'hunt_target': None,
            'army': {'mode': 'gather', 'since': 0.0, 'wave': 0, 'gather_start': -1.0,
                     'wave_supply': 0.0, 'last_retreat': -999.0, 'wave_start_count': 0,
                     'last_threat': -999.0, 'threat_start': -1.0, 'target': None, 'retreats': 0,
                     'hold': False, 'hold_until': -1.0, 'hold_point': None}}


def result(status, state, intents):
    return {'status': status, 'state': state, 'intents': sanitize_intents(intents)}


def positive_id(value):
    """True only for a positive integer (not bool, not float, not NaN)."""
    if value is None or value is True or value is False or value != value:
        return False
    if not (0 < value < 10000000000000000000):
        return False
    return str(int(value)) == str(value)


def valid_number(value):
    if value is None or value is True or value is False:
        return False
    return value == value and -100000.0 < value < 100000.0


def valid_target(target):
    if target is None:
        return True
    kind = target.get('kind')
    if kind == 'unit':
        return len(target) == 2 and positive_id(target.get('tag'))
    if kind == 'point':
        return len(target) == 3 and valid_number(target.get('x')) and valid_number(target.get('y'))
    return False


def sanitize_intents(intents):
    """Drop malformed intents (non-positive tags, bad ids, bad points) instead of raising."""
    clean = []
    for intent in intents:
        if not positive_id(intent.get('unit_tag')):
            continue
        kind = intent.get('kind')
        if kind in ('train', 'build') and not positive_id(intent.get('unit_type')):
            continue
        if kind == 'cast' and not positive_id(intent.get('ability_id')):
            continue
        if kind == 'research' and not positive_id(intent.get('upgrade_id')):
            continue
        target = intent.get('target')
        if kind in ('move', 'attack', 'gather') and target is None:
            continue
        if not valid_target(target):
            continue
        if kind == 'gather' and target.get('kind') != 'unit':
            continue
        if intent.get('placement') == 'near' and (target is None or target.get('kind') != 'point'):
            continue
        clean.append(intent)
    return clean


def sqrt(value):
    if value <= 0:
        return 0.0
    guess = value if value > 1.0 else 1.0
    for step in range(30):
        guess = 0.5 * (guess + value / guess)
    return guess


def dist2(left, right):
    dx = left['x'] - right['x']
    dy = left['y'] - right['y']
    return dx * dx + dy * dy


def dist(left, right):
    return sqrt(dist2(left, right))


def xy(x, y):
    return {'x': x, 'y': y}


def toward(origin, goal, amount):
    dx = goal['x'] - origin['x']
    dy = goal['y'] - origin['y']
    length = sqrt(dx * dx + dy * dy)
    if length < 0.001:
        return {'x': origin['x'], 'y': origin['y']}
    return {'x': origin['x'] + dx / length * amount, 'y': origin['y'] + dy / length * amount}


def unit_vector(origin, goal):
    dx = goal['x'] - origin['x']
    dy = goal['y'] - origin['y']
    length = sqrt(dx * dx + dy * dy)
    if length < 0.001:
        return [1.0, 0.0]
    return [dx / length, dy / length]


def rotate(vector, rotation):
    cos_a = rotation[0]
    sin_a = rotation[1]
    return [vector[0] * cos_a - vector[1] * sin_a, vector[0] * sin_a + vector[1] * cos_a]


def offset(origin, vector, amount):
    return {'x': origin['x'] + vector[0] * amount, 'y': origin['y'] + vector[1] * amount}


def centroid(units):
    if not units:
        return None
    return {'x': sum(unit['x'] for unit in units) / len(units),
            'y': sum(unit['y'] for unit in units) / len(units)}


def point_target(ctx, pos):
    width = ctx['width']
    height = ctx['height']
    x = min(max(float(pos['x']), 0.5), width - 0.5)
    y = min(max(float(pos['y']), 0.5), height - 0.5)
    return {'kind': 'point', 'x': x, 'y': y}


def unit_target(unit):
    return {'kind': 'unit', 'tag': unit['tag']}


def health_fraction(unit):
    total = unit['health_max'] + (unit['shield'] if unit['shield'] > 0 else 0.0)
    if total <= 0:
        return 1.0
    return (unit['health'] + unit['shield']) / total


def nearest(units, pos):
    best = None
    best_d = 0.0
    for unit in units:
        value = dist2(unit, pos)
        if best is None or value < best_d or (value == best_d and unit['tag'] < best['tag']):
            best = unit
            best_d = value
    return best


def interpolate(table, x):
    if x <= table[0][0]:
        return table[0][1]
    for index in range(1, len(table)):
        if x <= table[index][0]:
            x0 = table[index - 1][0]
            y0 = table[index - 1][1]
            x1 = table[index][0]
            y1 = table[index][1]
            return y0 + (y1 - y0) * (x - x0) / (x1 - x0)
    return table[len(table) - 1][1]


def grid_build(units, cell):
    grid = {}
    for unit in units:
        key = (int(unit['x'] // cell), int(unit['y'] // cell))
        grid.setdefault(key, []).append(unit)
    return grid


def grid_near(grid, cell, pos, radius):
    found = []
    limit = radius * radius
    cx = int(pos['x'] // cell)
    cy = int(pos['y'] // cell)
    span = int(radius // cell) + 1
    for gx in range(cx - span, cx + span + 1):
        for gy in range(cy - span, cy + span + 1):
            bucket = grid.get((gx, gy))
            if bucket is None:
                continue
            for unit in bucket:
                if dist2(unit, pos) <= limit:
                    found.append(unit)
    return found


# ================================================================ per-tick context
def ctx_of(obs, state):
    ctx = obs.get('ctx')
    if ctx is None:
        ctx = build_context(obs, state)
        obs['ctx'] = ctx
    return ctx


def real_units(rows):
    """Rows with a positive tag. Tag-0 rows are build/tumor placeholders (no health, no orders)
    and must never be counted, commanded or targeted (crash of scratch1-run2-gen1)."""
    return [unit for unit in rows if positive_id(unit.get('tag'))]


def cost_table(obs):
    """Static COST with minerals/gas replaced by the engine-derived unit_data (Queen is 175)."""
    table = {}
    data = obs.get('unit_data') or {}
    for utype in COST:
        base = COST[utype]
        entry = data.get(str(utype))
        minerals = base[0]
        gas = base[1]
        if entry is not None and entry.get('minerals') is not None and entry.get('vespene') is not None:
            if entry['minerals'] >= 0 and entry['vespene'] >= 0:
                minerals = entry['minerals']
                gas = entry['vespene']
        table[utype] = [minerals, gas, base[2]]
    return table


def build_context(obs, state):
    now = obs['game_seconds']
    by_type = {}
    own = {}
    orders = {}
    own_units = real_units(obs['own_units'])
    enemy_units = real_units(obs['enemy_units'])
    neutral_units = real_units(obs['neutral_units'])
    for unit in own_units:
        by_type.setdefault(unit['unit_type'], []).append(unit)
        own[unit['tag']] = unit
        for order in unit['orders']:
            orders[order['ability_id']] = orders.get(order['ability_id'], 0) + 1
    townhalls = []
    for utype in TOWNHALL_TYPES:
        townhalls.extend(by_type.get(utype, []))
    ready_townhalls = [unit for unit in townhalls if unit['build_progress'] >= 1.0]
    minerals = [unit for unit in neutral_units if unit['mineral_contents'] > 0]
    geysers = [unit for unit in neutral_units
               if unit['vespene_contents'] > 0 and GEYSER_TYPES.get(unit['unit_type'], False)]
    enemy = [unit for unit in enemy_units if not NEVER_TARGET.get(unit['unit_type'], False)]
    costs = cost_table(obs)
    enemy_tags = {}
    enemy_combat = []
    enemy_static = []
    for unit in enemy:
        enemy_tags[unit['tag']] = unit
        if unit['is_structure']:
            if STATIC_DEFENSE.get(unit['unit_type'], False) and unit['build_progress'] >= 1.0:
                enemy_static.append(unit)
        elif not WORKER_TYPES.get(unit['unit_type'], False) and POWER.get(unit['unit_type'], 0) + AIR_ONLY_POWER.get(unit['unit_type'], 0) > 0:
            enemy_combat.append(unit)
    reserved = 0
    for drone in by_type.get(DRONE, []):
        if drone['orders']:
            planned = BUILD_ABILITY_TYPE.get(drone['orders'][0]['ability_id'])
            if planned is not None:
                reserved += costs[planned][0]
    army = []
    for utype in ARMY_TYPES:
        for unit in by_type.get(utype, []):
            army.append(unit)
    army.sort(key=lambda unit: unit['tag'])
    upgrades = {}
    for value in obs['upgrades']:
        upgrades[value] = True
    missile = 3 if upgrades.get(61) else 2 if upgrades.get(60) else 1 if upgrades.get(59) else 0
    armor = 3 if upgrades.get(58) else 2 if upgrades.get(57) else 1 if upgrades.get(56) else 0
    ctx = {'now': now, 'obs': obs, 'by_type': by_type, 'own': own, 'orders': orders,
           'townhalls': townhalls, 'ready_townhalls': ready_townhalls, 'minerals': minerals,
           'geysers': geysers, 'enemy': enemy, 'enemy_tags': enemy_tags,
           'enemy_combat': enemy_combat, 'enemy_static': enemy_static,
           'enemy_grid': grid_build(enemy, 8.0), 'own_grid': grid_build(own_units, 8.0),
           'own_units': own_units, 'cost': costs,
           'army': army, 'upgrades': upgrades, 'power_bonus': 1.0 + 0.1 * missile + 0.05 * armor,
           'width': obs['map']['width'], 'height': obs['map']['height'],
           'budget': {'m': obs['minerals'] - reserved, 'g': obs['vespene'], 's': obs['supply_left']},
           'claimed': {}, 'larvae': list(by_type.get(LARVA, [])), 'supply_used': obs['supply_used'],
           'supply_cap': obs['supply_cap']}
    ctx['extractor_tags'] = {unit['tag']: True for unit in by_type.get(EXTRACTOR, []) + by_type.get(EXTRACTORRICH, [])}
    ctx['supply_now'] = obs['supply_used']
    ctx['have_roach'] = bool(by_type.get(ROACH))
    ctx['drones_total'] = len(by_type.get(DRONE, [])) + orders.get(TRAIN_ABILITY[DRONE], 0)
    ctx['army_supply'] = army_supply_total(ctx)
    return ctx


def own_list(ctx, utype):
    return ctx['by_type'].get(utype, [])


def ready_list(ctx, utype):
    return [unit for unit in ctx['by_type'].get(utype, []) if unit['build_progress'] >= 1.0]


def has_ready(ctx, utype):
    for unit in ctx['by_type'].get(utype, []):
        if unit['build_progress'] >= 1.0:
            return True
    return False


def structure_count(ctx, utype):
    count = len(own_list(ctx, utype)) + ctx['orders'].get(BUILD_ABILITY.get(utype, -1), 0)
    if utype == EXTRACTOR:
        count += len(own_list(ctx, EXTRACTORRICH))
    return count


def lair_count(ctx):
    return len(own_list(ctx, LAIR)) + len(own_list(ctx, HIVE)) + ctx['orders'].get(AB_LAIR, 0)


def lair_ready(ctx):
    return has_ready(ctx, LAIR) or has_ready(ctx, HIVE)


def queen_count(ctx):
    return len(own_list(ctx, QUEEN)) + ctx['orders'].get(AB_TRAIN_QUEEN, 0)


def overlord_count(ctx):
    return (len(own_list(ctx, OVERLORD)) + len(own_list(ctx, OVERSEER)) + len(own_list(ctx, OVERLORDCOCOON))
            + ctx['orders'].get(TRAIN_ABILITY[OVERLORD], 0))


def ling_count(ctx):
    return len(own_list(ctx, ZERGLING)) + 2 * ctx['orders'].get(TRAIN_ABILITY[ZERGLING], 0)


def roach_like_count(ctx):
    return (len(own_list(ctx, ROACH)) + len(own_list(ctx, RAVAGER)) + len(own_list(ctx, RAVAGERCOCOON))
            + ctx['orders'].get(TRAIN_ABILITY[ROACH], 0))


def army_supply_total(ctx):
    total = 0.0
    for unit in ctx['army']:
        total += SUPPLY.get(unit['unit_type'], 1)
    total += 3 * len(own_list(ctx, RAVAGERCOCOON))
    total += ctx['orders'].get(TRAIN_ABILITY[ZERGLING], 0) * 1.0
    total += ctx['orders'].get(TRAIN_ABILITY[ROACH], 0) * 2.0
    total += ctx['orders'].get(TRAIN_ABILITY[HYDRALISK], 0) * 2.0
    return total


def can_pay(ctx, cost):
    budget = ctx['budget']
    if budget['m'] < cost[0] or budget['g'] < cost[1]:
        return False
    return cost[2] <= 0 or budget['s'] >= cost[2]


def spend(ctx, cost):
    budget = ctx['budget']
    budget['m'] -= cost[0]
    budget['g'] -= cost[1]
    budget['s'] -= cost[2]
    ctx['supply_now'] += cost[2]


def reserve(ctx, cost):
    budget = ctx['budget']
    budget['m'] -= cost[0]
    budget['g'] -= cost[1]


def claim(ctx, tag):
    if tag in ctx['claimed']:
        return False
    ctx['claimed'][tag] = True
    return True


def has_order(unit, ability, target, tolerance):
    if not unit['orders']:
        return False
    order = unit['orders'][0]
    if order['ability_id'] != ability:
        return False
    current = order['target']
    if target is None:
        return True
    if current is None:
        return False
    if target['kind'] == 'unit':
        return current.get('kind') == 'unit' and current.get('tag') == target['tag']
    if current.get('kind') != 'point':
        return False
    dx = current['x'] - target['x']
    dy = current['y'] - target['y']
    return dx * dx + dy * dy <= tolerance * tolerance


def is_casting(unit):
    return bool(unit['orders']) and CAST_ABILITIES.get(unit['orders'][0]['ability_id'], False)


def command(ctx, unit, kind, target):
    """One move/attack per unit per tick; repeated identical orders are suppressed."""
    if not claim(ctx, unit['tag']):
        return []
    ability = AB_ATTACK if kind == 'attack' else AB_MOVE
    if has_order(unit, ability, target, 3.0):
        return []
    return [{'kind': kind, 'unit_tag': unit['tag'], 'target': target}]


def cooldown_ready(state, key, now, seconds):
    last = state['cooldowns'].get(key)
    return last is None or now - last >= seconds


def mark_cooldown(state, key, now):
    state['cooldowns'][key] = now


def unit_power(unit, bonus):
    return POWER.get(unit['unit_type'], 0.0) * health_fraction(unit) * bonus


def group_power(units, bonus):
    total = 0.0
    for unit in units:
        total += unit_power(unit, bonus)
    return total


def matchup_power(ours, enemies, bonus):
    """Our effective power against an enemy group, split by air/ground composition."""
    enemy_ground = 0.0
    enemy_air = 0.0
    for unit in enemies:
        value = POWER.get(unit['unit_type'], 0.0) * health_fraction(unit)
        if unit['is_flying']:
            enemy_air += value
        else:
            enemy_ground += value
    total = 0.0
    anti_air = 0.0
    for unit in ours:
        value = unit_power(unit, bonus)
        total += value
        if CAN_HIT_AIR.get(unit['unit_type'], False):
            anti_air += value
    enemy_total = enemy_ground + enemy_air
    if enemy_total <= 0:
        return total, 0.0
    effective = total * enemy_ground / enemy_total + anti_air * enemy_air / enemy_total
    return effective, enemy_total


# ================================================================ map knowledge (computed once)
def map_info(ctx, state):
    info = state.get('map_info')
    if info is not None:
        return info
    obs = ctx['obs']
    game_map = obs['map']
    start = {'x': game_map['start']['x'], 'y': game_map['start']['y']}
    if game_map['enemy_starts']:
        enemy = {'x': game_map['enemy_starts'][0]['x'], 'y': game_map['enemy_starts'][0]['y']}
    else:
        enemy = {'x': game_map['width'] - start['x'], 'y': game_map['height'] - start['y']}
    center = {'x': game_map['center']['x'], 'y': game_map['center']['y']}
    expansions = game_map['expansions']
    own_nat = -1
    enemy_nat = -1
    enemy_start_index = -1
    own_start_index = -1
    for index, site in enumerate(expansions):
        if dist2(site, start) < 9:
            own_start_index = index
        elif dist2(site, enemy) < 9:
            enemy_start_index = index
    best = None
    for index, site in enumerate(expansions):
        if index in (own_start_index, enemy_start_index):
            continue
        value = dist2(site, start)
        if best is None or value < best:
            best = value
            own_nat = index
    best = None
    for index, site in enumerate(expansions):
        if index in (own_start_index, enemy_start_index, own_nat):
            continue
        value = dist2(site, enemy)
        if best is None or value < best:
            best = value
            enemy_nat = index
    explore = []
    if enemy_nat >= 0:
        explore.append(enemy_nat)
    if enemy_start_index >= 0:
        explore.append(enemy_start_index)
    others = [index for index in range(len(expansions))
              if index not in (own_start_index, own_nat, enemy_nat, enemy_start_index)]
    others.sort(key=lambda index: (dist2(expansions[index], enemy), index))
    explore.extend(others)
    fields = [unit for unit in ctx['minerals'] if dist2(unit, start) <= 196]
    if fields:
        away = unit_vector(centroid(fields), start)
    else:
        away = unit_vector(start, center)
    nat_site = expansions[own_nat] if own_nat >= 0 else start
    enemy_nat_site = expansions[enemy_nat] if enemy_nat >= 0 else enemy
    info = {'start': start, 'enemy': enemy, 'center': center, 'own_nat': own_nat,
            'enemy_nat': enemy_nat, 'own_start_index': own_start_index,
            'enemy_start_index': enemy_start_index, 'explore': explore, 'away': away,
            'nat_site': {'x': nat_site['x'], 'y': nat_site['y']},
            'enemy_nat_site': {'x': enemy_nat_site['x'], 'y': enemy_nat_site['y']},
            'enemy_watch': toward(enemy_nat_site, center, 14.0),
            'nat_front': toward(nat_site, center, 7.0),
            'map_dist': dist(start, enemy)}
    state['map_info'] = info
    return info


def expansions_of(ctx):
    return ctx['obs']['map']['expansions']


def resource_townhalls(ctx, ready_only):
    """Townhalls standing on an expansion site (new resources), not macro hatcheries."""
    sites = expansions_of(ctx)
    found = []
    for hall in (ctx['ready_townhalls'] if ready_only else ctx['townhalls']):
        for site in sites:
            if dist2(hall, site) <= 36:
                found.append(hall)
                break
    return found


def forward_townhall(ctx, state):
    info = map_info(ctx, state)
    halls = resource_townhalls(ctx, True)
    if not halls:
        halls = ctx['ready_townhalls']
    if not halls:
        return None
    return min(halls, key=lambda hall: (dist2(hall, info['enemy']), hall['tag']))


def rally_point(ctx, state):
    cached = ctx.get('rally')
    if cached is not None:
        return cached
    info = map_info(ctx, state)
    hall = forward_townhall(ctx, state)
    if hall is None:
        rally = toward(info['start'], info['center'], 8.0)
    elif dist2(hall, info['start']) < 9:
        rally = toward(hall, info['nat_site'], 10.0)
    else:
        rally = toward(hall, info['center'], 8.0)
    ctx['rally'] = rally
    return rally


def main_townhall(ctx, state):
    info = map_info(ctx, state)
    if not ctx['townhalls']:
        return None
    return min(ctx['townhalls'], key=lambda hall: (dist2(hall, info['start']), hall['tag']))


# ================================================================ enemy memory and intel
def update_enemy_memory(ctx, state):
    now = ctx['now']
    structures = state['enemy_structures']
    army = state['enemy_army']
    for unit in ctx['enemy']:
        if unit['is_structure']:
            structures[unit['tag']] = {'type': unit['unit_type'], 'x': unit['x'], 'y': unit['y'], 'seen': now}
        elif not WORKER_TYPES.get(unit['unit_type'], False) and (POWER.get(unit['unit_type'], 0) > 0
                                                                 or AIR_ONLY_POWER.get(unit['unit_type'], 0) > 0):
            previous = army.get(unit['tag'])
            moved = 99.0 if previous is None else dist(previous, unit)
            army[unit['tag']] = {'type': unit['unit_type'], 'x': unit['x'], 'y': unit['y'], 'seen': now,
                                 'hp': health_fraction(unit), 'moved': moved, 'flying': unit['is_flying']}
    own_grid = ctx['own_grid']
    visible = ctx['enemy_tags']
    for tag in list(structures.keys()):
        if tag in visible:
            continue
        record = structures[tag]
        if grid_near(own_grid, 8.0, record, 6.0):
            structures.pop(tag)
    for tag in list(army.keys()):
        if tag in visible:
            continue
        record = army[tag]
        age = now - record['seen']
        if age > 90.0:
            army.pop(tag)
        elif age <= 1.5 and record['hp'] <= 0.4:
            army.pop(tag)
        elif grid_near(own_grid, 8.0, record, 4.5):
            army.pop(tag)


def update_intel(ctx, state):
    now = ctx['now']
    intel = state['intel']
    info = map_info(ctx, state)
    lings = 0
    roaches = 0
    for unit in ctx['enemy']:
        flag = INTEL_TYPES.get(unit['unit_type'])
        if flag is not None and flag not in intel:
            intel[flag] = now
        if unit['unit_type'] == ZERGLING:
            lings += 1
        elif unit['unit_type'] == ROACH:
            roaches += 1
    if now < 210 and lings >= 6 and 'early_lings' not in intel:
        intel['early_lings'] = now
    # C3: three or more visible enemy roaches before 5:00 is early roach pressure.
    if now < 300 and roaches >= 3 and 'early_roaches' not in intel:
        intel['early_roaches'] = now
    early_roach_count = intel.get('early_roach_count', 0)
    if now < 330 and roaches > early_roach_count:
        intel['early_roach_count'] = roaches
    halls = 0
    enemy_nat_hall = False
    for record in state['enemy_structures'].values():
        if record['type'] in TOWNHALL_TYPES:
            halls += 1
            if dist2(record, info['enemy_nat_site']) <= 49:
                enemy_nat_hall = True
    if now < 270 and halls >= 3 and 'greedy' not in intel:
        intel['greedy'] = now
    for unit in ctx['army']:
        if dist2(unit, info['enemy_nat_site']) <= 49:
            state['nat_checked'] = now
            break
    if (200 <= now <= 300 and state['nat_checked'] >= 200 and not enemy_nat_hall
            and 'one_base' not in intel):
        intel['one_base'] = now


def enemy_air(state):
    intel = state['intel']
    return any(flag in intel for flag in AIR_FLAGS)


def enemy_lurker(state):
    intel = state['intel']
    return any(flag in intel for flag in LURKER_FLAGS)


def enemy_estimate(ctx, state):
    """Power and supply of enemy army units remembered from the last 90 s."""
    power = 0.0
    supply = 0.0
    roaches = 0
    for record in state['enemy_army'].values():
        power += POWER.get(record['type'], 0.0) * record['hp']
        supply += SUPPLY.get(record['type'], 1)
        if record['type'] in (110, 688):
            roaches += 1
    if ctx['now'] >= 480:
        power *= 1.1
    return {'power': power, 'supply': supply, 'roaches': roaches}


def enemy_townhall_records(state):
    return [record for record in state['enemy_structures'].values() if record['type'] in TOWNHALL_TYPES]


def detect_home_threat(ctx, state):
    """Enemy combat units near our structures; separated from remembered enemy buildings."""
    structures = [unit for unit in ctx['own_units'] if unit['is_structure']
                  and unit['unit_type'] not in TUMOR_TYPES]
    halls = ctx['townhalls']
    threats = []
    for enemy in ctx['enemy_combat'] + ctx['enemy_static']:
        if enemy['is_structure']:
            near = any(dist2(enemy, hall) <= 225 for hall in halls)
        else:
            near = any(dist2(enemy, hall) <= 484 for hall in halls)
            if not near:
                near = any(dist2(enemy, building) <= 225 for building in structures)
        if near:
            threats.append(enemy)
    power = 0.0
    lings = 0
    supply = 0.0
    for enemy in threats:
        power += POWER.get(enemy['unit_type'], 0.0) * health_fraction(enemy)
        supply += SUPPLY.get(enemy['unit_type'], 1)
        if enemy['unit_type'] == ZERGLING:
            lings += 1
    ground = [enemy for enemy in threats if not enemy['is_flying']]
    return {'units': threats, 'power': power, 'supply': supply, 'lings': lings,
            'center': centroid(threats), 'ground_center': centroid(ground)}


def update_pressure(ctx, state):
    now = ctx['now']
    intel = state['intel']
    threat = ctx['threat']
    if now < 360 and (threat['power'] >= 3.0 or threat['lings'] >= 4):
        state['pressure_until'] = max(state['pressure_until'], now + 20.0)
    ctx['pressure'] = now < state['pressure_until']
    # Scouted early aggression prepares static defense and lings without capping drones.
    bane_flag = intel.get('bane_nest', 999) < 210 or intel.get('early_lings', 999) < 210
    # C3: an early Roach Warren or early roaches prepare a Warren, spines and a 3rd queen.
    roach_flag = intel.get('roach_warren', 999) < 240 or intel.get('early_roaches', 999) < 300
    ctx['prepare'] = (bane_flag and now < 300) or (roach_flag and now < 330)
    ctx['roach_prepare'] = roach_flag and now < 330


def remember_geysers(ctx, state):
    """C9: static geyser positions for the end-game sweep (bounded by the map's geysers)."""
    memory = state['geysers']
    for geyser in ctx['geysers']:
        if geyser['tag'] not in memory:
            memory[geyser['tag']] = [geyser['x'], geyser['y']]


def update_recovery(ctx, state):
    """C1: after the opening, fewer than 16 drones with a ready townhall is an economic collapse."""
    ctx['recovery'] = (bool(state['opening_done']) and bool(ctx['ready_townhalls'])
                       and ctx['drones_total'] < 16)


# ================================================================ state pruning
def prune_state(ctx, state):
    """Delete every record that can no longer be read: dead own tags, finished tasks, expiry."""
    own = ctx['own']
    for key in ('roles', 'rally_since', 'queen_home', 'tumors', 'bile', 'transfuse', 'stuck',
                'ovi_spot', 'scouts', 'pulled'):
        collection = state[key]
        for tag in list(collection.keys()):
            if tag not in own:
                collection.pop(tag)
    homes = state['queen_home']
    for tag in list(homes.keys()):
        if homes[tag] != 0 and homes[tag] not in own:
            homes.pop(tag)
    injects = state['inject']
    for tag in list(injects.keys()):
        if tag not in own:
            injects.pop(tag)
    blocked = state['blocked_sites']
    for key in list(blocked.keys()):
        if blocked[key] <= ctx['now']:
            blocked.pop(key)
    premove = state['premove']
    if premove is not None and premove['tag'] not in own:
        state['premove'] = None


# ================================================================ strategic numbers
def army_floor(ctx, state):
    drones = ctx['drones_total']
    # Time schedule assumes a normal economy; after losses it is capped so drones recover.
    value = min(interpolate(ARMY_FLOOR, ctx['now']), max(8.0, 0.8 * drones))
    threat = ctx['threat']
    if threat['supply'] > 0:
        value = max(value, threat['supply'] * 1.3 + 4.0)
    # Remembered enemy army raises the floor, bounded by what our economy can sustain.
    value = max(value, min(ctx['enemy_est']['supply'] * 0.9, 1.2 * drones))
    if ctx['pressure'] or ctx['prepare']:
        value = max(value, 8.0)
    return min(value, 160.0)


def drone_target(ctx, state):
    bases = len(resource_townhalls(ctx, False))
    extractors = structure_count(ctx, EXTRACTOR)
    target = 16 * bases + 3 * extractors
    target = min(target, 75)
    if ctx['pressure']:
        # Under real pressure keep the drones we have, but add none beyond 24.
        target = min(target, max(24, ctx['drones_total']))
    return max(target, 12)


def select_phase(ctx, state):
    phase = state['phase']
    now = ctx['now']
    if phase == 'opening' and state['opening_done']:
        phase = 'early_game'
    if phase == 'early_game' and ((lair_ready(ctx) and ctx['army_supply'] >= 18) or now >= 300):
        phase = 'mid_game'
    if phase == 'mid_game' and ((ctx['drones_total'] >= 55 and len(resource_townhalls(ctx, True)) >= 3)
                                or now >= 540):
        phase = 'late_game'
    if phase == 'late_game':
        halls = enemy_townhall_records(state)
        strong = ctx['our_power'] >= 2.0 * max(ctx['enemy_est']['power'], 1.0)
        if (now >= 600 and state['army']['wave'] >= 1 and len(halls) <= 1 and strong) or now >= 1080:
            phase = 'end_game'
    state['phase'] = phase


def update_world(obs, state):
    ctx = ctx_of(obs, state)
    map_info(ctx, state)
    update_enemy_memory(ctx, state)
    update_intel(ctx, state)
    prune_state(ctx, state)
    remember_geysers(ctx, state)
    ctx['threat'] = detect_home_threat(ctx, state)
    update_pressure(ctx, state)
    update_recovery(ctx, state)
    ctx['enemy_est'] = enemy_estimate(ctx, state)
    ctx['our_power'] = group_power(ctx['army'], ctx['power_bonus'])
    ctx['floor'] = army_floor(ctx, state)
    ctx['drone_target'] = drone_target(ctx, state)
    select_phase(ctx, state)
    return result('SUCCESS', state, [])


# ================================================================ construction helpers
def is_mineral_worker(ctx, drone):
    if not drone['orders']:
        return True
    ability = drone['orders'][0]['ability_id']
    if ability == AB_RETURN:
        return True
    if ability != AB_GATHER:
        return False
    target = drone['orders'][0]['target']
    if target is None or target.get('kind') != 'unit':
        return False
    return target['tag'] not in ctx['extractor_tags']


def is_free_drone(ctx, drone):
    """C2: a drone that may be re-tasked: idle or gathering minerals. A drone whose order is
    RETURN may be carrying gas (no cargo field); re-ordering it every tick froze it in place
    (parent traces: up to 1675 gather intents on returning drones per game)."""
    if drone['orders'] and drone['orders'][0]['ability_id'] == AB_RETURN:
        return False
    return is_mineral_worker(ctx, drone)


def pick_drone(ctx, state, pos):
    pulled = state['pulled']
    candidates = [drone for drone in own_list(ctx, DRONE)
                  if drone['tag'] not in ctx['claimed'] and drone['tag'] not in pulled
                  and is_free_drone(ctx, drone)]
    if not candidates:
        return None
    return nearest(candidates, pos)


def tech_position(ctx, state, utype):
    info = map_info(ctx, state)
    hall = main_townhall(ctx, state)
    base = hall if hall is not None else info['start']
    spot = TECH_SPOT.get(utype, [0, 7.0])
    tries = state['place_try'].get(str(utype), 0)
    rotation = ROTATIONS[(spot[0] + tries) % len(ROTATIONS)]
    vector = rotate(info['away'], rotation)
    return offset(base, vector, spot[1] + (tries // len(ROTATIONS)) * 2.0)


def issue_build(ctx, state, utype, pos, placement):
    drone = pick_drone(ctx, state, pos)
    if drone is None:
        return []
    claim(ctx, drone['tag'])
    spend(ctx, ctx['cost'][utype])
    mark_cooldown(state, 'build_' + str(utype), ctx['now'])
    intent = {'kind': 'build', 'unit_tag': drone['tag'], 'unit_type': utype, 'target': point_target(ctx, pos)}
    if placement:
        intent['placement'] = 'near'
    return [intent]


def free_geysers(ctx, state):
    halls = ctx['ready_townhalls']
    taken = own_list(ctx, EXTRACTOR) + own_list(ctx, EXTRACTORRICH)
    pending_targets = {}
    for drone in own_list(ctx, DRONE):
        if drone['orders'] and drone['orders'][0]['ability_id'] == BUILD_ABILITY[EXTRACTOR]:
            target = drone['orders'][0]['target']
            if target is not None and target.get('kind') == 'unit':
                pending_targets[target['tag']] = True
    info = map_info(ctx, state)
    found = []
    for geyser in ctx['geysers']:
        if geyser['tag'] in pending_targets:
            continue
        if any(dist2(geyser, extractor) < 1.0 for extractor in taken):
            continue
        near_hall = None
        for hall in halls:
            if dist2(geyser, hall) <= 121:
                near_hall = hall
                break
        if near_hall is None:
            continue
        found.append(geyser)
    found.sort(key=lambda geyser: (dist2(geyser, info['start']), geyser['tag']))
    return found


def build_extractor(ctx, state):
    geysers = free_geysers(ctx, state)
    if not geysers:
        return []
    geyser = geysers[0]
    drone = pick_drone(ctx, state, geyser)
    if drone is None:
        return []
    claim(ctx, drone['tag'])
    spend(ctx, ctx['cost'][EXTRACTOR])
    mark_cooldown(state, 'build_' + str(EXTRACTOR), ctx['now'])
    return [{'kind': 'build', 'unit_tag': drone['tag'], 'unit_type': EXTRACTOR, 'target': unit_target(geyser)}]


def build_tech_structure(ctx, state, utype):
    key = 'build_' + str(utype)
    if not cooldown_ready(state, key, ctx['now'], 4.0):
        return []
    if state['cooldowns'].get(key) is not None:
        # A previous attempt did not produce the structure: rotate the placement offset.
        state['place_try'][str(utype)] = state['place_try'].get(str(utype), 0) + 1
    return issue_build(ctx, state, utype, tech_position(ctx, state, utype), True)


def train_from_larva(ctx, utype):
    if not ctx['larvae']:
        return []
    cost = ctx['cost'][utype]
    if not can_pay(ctx, cost):
        return []
    larva = None
    for candidate in ctx['larvae']:
        if candidate['tag'] not in ctx['claimed']:
            larva = candidate
            break
    if larva is None:
        return []
    ctx['larvae'] = [unit for unit in ctx['larvae'] if unit['tag'] != larva['tag']]
    claim(ctx, larva['tag'])
    spend(ctx, cost)
    if utype == DRONE:
        ctx['drones_total'] += 1
    elif utype == ZERGLING:
        ctx['army_supply'] += 1.0
    elif utype in (ROACH, HYDRALISK):
        ctx['army_supply'] += 2.0
    ctx['orders'][TRAIN_ABILITY[utype]] = ctx['orders'].get(TRAIN_ABILITY[utype], 0) + 1
    return [{'kind': 'train', 'unit_tag': larva['tag'], 'unit_type': utype}]


def train_queen_at(ctx, hall):
    if not can_pay(ctx, ctx['cost'][QUEEN]) or not claim(ctx, hall['tag']):
        return []
    spend(ctx, ctx['cost'][QUEEN])
    ctx['orders'][AB_TRAIN_QUEEN] = ctx['orders'].get(AB_TRAIN_QUEEN, 0) + 1
    return [{'kind': 'train', 'unit_tag': hall['tag'], 'unit_type': QUEEN}]


def idle_ready_halls(ctx):
    return [hall for hall in ctx['ready_townhalls'] if not hall['orders'] and hall['tag'] not in ctx['claimed']]


def queen_hall_choice(ctx, state, halls):
    queens = own_list(ctx, QUEEN)
    info = map_info(ctx, state)
    return min(halls, key=lambda hall: (len([queen for queen in queens if dist2(queen, hall) <= 144]),
                                        dist2(hall, info['start']), hall['tag']))


# ================================================================ expansions
def site_occupied(ctx, state, index, site):
    for hall in ctx['townhalls']:
        if dist2(hall, site) <= 64:
            return True
    for drone in own_list(ctx, DRONE):
        if drone['orders'] and drone['orders'][0]['ability_id'] == BUILD_ABILITY[HATCHERY]:
            target = drone['orders'][0]['target']
            if target is not None and target.get('kind') == 'point' and dist2(target, site) <= 64:
                return True
    return False


def choose_expansion_site(ctx, state):
    info = map_info(ctx, state)
    now = ctx['now']
    best = None
    best_score = 0.0
    for index, site in enumerate(expansions_of(ctx)):
        if index == info['own_start_index'] and ctx['townhalls']:
            continue
        if site_occupied(ctx, state, index, site):
            continue
        if str(index) in state['blocked_sites']:
            continue
        if any(dist2(record, site) <= 144 for record in state['enemy_structures'].values()):
            continue
        if any(dist2(record, site) <= 225 and now - record['seen'] <= 20
               for record in state['enemy_army'].values()):
            continue
        score = dist(site, info['start']) + 2.0 * max(0.0, 70.0 - dist(site, info['enemy']))
        if best is None or score < best_score:
            best = index
            best_score = score
    return best


def base_minerals_left(ctx, hall):
    return sum(field['mineral_contents'] for field in ctx['minerals'] if dist2(field, hall) <= 100)


def active_bases(ctx):
    """Resource bases still worth mining: in progress, en route, or ready with >= 3000 minerals."""
    count = ctx['orders'].get(BUILD_ABILITY[HATCHERY], 0)
    for hall in resource_townhalls(ctx, False):
        if hall['build_progress'] < 1.0 or base_minerals_left(ctx, hall) >= 3000:
            count += 1
    return count


def desired_bases(ctx, state):
    """Number of active mining bases wanted; depleted bases are replaced, not counted."""
    now = ctx['now']
    drones = ctx['drones_total']
    active = active_bases(ctx)
    want = 2
    if drones >= 26 and now >= 150 and not ctx['pressure']:
        want = 3
    # C1: the 8:00 time fallback needs a minimal economy (game 23 reserved 300 for a 4th base
    # on 11 drones and never trained another drone).
    if drones >= 50 or (now >= 480 and drones >= 30):
        want = max(want, 4)
    mineral_drones = drones - 3 * len(ready_list(ctx, EXTRACTOR))
    if now >= 420 and mineral_drones + 4 >= 16 * max(active, 1):
        want = max(want, active + 1)
    if ctx['obs']['minerals'] >= 1200 and now >= 300:
        want = max(want, active + 1)
    return min(want, 5, len(expansions_of(ctx)))


def expansion_intents(ctx, state, index):
    """Premove a drone while saving 300 minerals, then build on arrival money."""
    site = expansions_of(ctx)[index]
    now = ctx['now']
    premove = state['premove']
    if premove is not None and premove['site'] != index:
        premove = None
        state['premove'] = None
    drone = None
    if premove is not None:
        drone = ctx['own'].get(premove['tag'])
        if drone is None or now - premove['t'] > 45:
            state['premove'] = None
            drone = None
    if can_pay(ctx, ctx['cost'][HATCHERY]):
        if not cooldown_ready(state, 'expand', now, 4.0):
            reserve(ctx, ctx['cost'][HATCHERY])
            return []
        if drone is None or drone['tag'] in ctx['claimed']:
            drone = pick_drone(ctx, state, site)
        if drone is None:
            return []
        if state['cooldowns'].get('expand_site') == index:
            fails = state['site_fail'].get(str(index), 0) + 1
            state['site_fail'][str(index)] = fails
            if fails >= 3:
                state['blocked_sites'][str(index)] = now + 120.0
                state['site_fail'][str(index)] = 0
        state['cooldowns']['expand_site'] = index
        mark_cooldown(state, 'expand', now)
        claim(ctx, drone['tag'])
        spend(ctx, ctx['cost'][HATCHERY])
        state['premove'] = None
        return [{'kind': 'build', 'unit_tag': drone['tag'], 'unit_type': HATCHERY,
                 'target': point_target(ctx, site), 'placement': 'near'}]
    reserve(ctx, ctx['cost'][HATCHERY])
    if ctx['obs']['minerals'] < 180:
        return []
    if drone is None:
        drone = pick_drone(ctx, state, site)
        if drone is None:
            return []
        state['premove'] = {'tag': drone['tag'], 'site': index, 't': now}
    if dist2(drone, site) <= 9:
        claim(ctx, drone['tag'])
        return []
    return command(ctx, drone, 'move', point_target(ctx, site))


def hold_premove(ctx, state):
    """Keep a premoved drone claimed so worker management does not send it back."""
    premove = state['premove']
    if premove is None:
        return []
    drone = ctx['own'].get(premove['tag'])
    if drone is None:
        state['premove'] = None
        return []
    claim(ctx, drone['tag'])
    return []


# ================================================================ opening (B1-B10)
def opening_active(obs, state):
    return not state['opening_done']


def opening_complete(obs, state):
    return bool(state['opening_done'])


def opening_step_status(ctx, state, step):
    kind = step[1]
    value = step[2]
    info = map_info(ctx, state)
    if kind == 'drones':
        return 'done' if ctx['supply_now'] >= value else 'act'
    if kind == 'overlords':
        return 'done' if overlord_count(ctx) >= value else 'act'
    if kind == 'pool':
        return 'done' if structure_count(ctx, SPAWNINGPOOL) >= 1 else 'act'
    if kind == 'natural':
        return 'done' if len(ctx['townhalls']) + ctx['orders'].get(BUILD_ABILITY[HATCHERY], 0) >= value else 'act'
    if kind == 'extractor':
        if structure_count(ctx, EXTRACTOR) >= value:
            return 'done'
        return 'act' if free_geysers(ctx, state) else 'wait'
    if kind == 'queen':
        if queen_count(ctx) >= value:
            return 'done'
        if not has_ready(ctx, SPAWNINGPOOL):
            return 'wait'
        if value >= 2:
            nat = [hall for hall in ctx['ready_townhalls'] if dist2(hall, info['nat_site']) <= 36]
            if not nat and ctx['now'] < 170:
                return 'wait'
        return 'act' if idle_ready_halls(ctx) else 'wait'
    if kind == 'lings':
        if ling_count(ctx) >= value:
            return 'done'
        return 'act' if has_ready(ctx, SPAWNINGPOOL) else 'wait'
    return 'done'


def opening_supply_due(ctx):
    """Overlord needed in the opening: projected free supply below 3 and none in production.
    In-progress hatcheries count +4 (observed cap: Overlord 8, Hatchery 4)."""
    if ctx['supply_cap'] >= 200:
        return False
    pending_overlords = ctx['orders'].get(TRAIN_ABILITY[OVERLORD], 0)
    pending_halls = len([hall for hall in ctx['townhalls'] if hall['build_progress'] < 1.0])
    projected = ctx['budget']['s'] + 8 * pending_overlords + 4 * pending_halls
    return projected < 3


def opening_filler(ctx, state):
    """While a step waits on a prerequisite: drones are the default spend (no supply cap;
    the previous 19/22-supply cap starved the economy), with an Overlord when one is due."""
    intents = []
    if opening_supply_due(ctx):
        made = train_from_larva(ctx, OVERLORD)
        if not made:
            reserve(ctx, ctx['cost'][OVERLORD])
        intents.extend(made)
    for larva in list(ctx['larvae']):
        if ctx['budget']['s'] < 1:
            break
        made = train_from_larva(ctx, DRONE)
        if not made:
            break
        intents.extend(made)
    return intents


def opening_act(ctx, state, step):
    kind = step[1]
    value = step[2]
    info = map_info(ctx, state)
    if kind == 'drones':
        intents = []
        pending_overlords = ctx['orders'].get(TRAIN_ABILITY[OVERLORD], 0)
        if ctx['budget']['s'] < 1 and pending_overlords == 0 and ctx['supply_cap'] < 200:
            made = train_from_larva(ctx, OVERLORD)
            if not made:
                reserve(ctx, ctx['cost'][OVERLORD])
            return made
        for larva in list(ctx['larvae']):
            if ctx['supply_now'] >= value:
                break
            made = train_from_larva(ctx, DRONE)
            if not made:
                break
            intents.extend(made)
        return intents
    if kind == 'overlords':
        made = train_from_larva(ctx, OVERLORD)
        if not made:
            reserve(ctx, ctx['cost'][OVERLORD])
        return made
    if kind == 'pool':
        if can_pay(ctx, ctx['cost'][SPAWNINGPOOL]):
            return build_tech_structure(ctx, state, SPAWNINGPOOL)
        reserve(ctx, ctx['cost'][SPAWNINGPOOL])
        return []
    if kind == 'natural':
        index = info['own_nat']
        if index < 0 or str(index) in state['blocked_sites']:
            index = choose_expansion_site(ctx, state)
        if index is None or index < 0:
            return []
        return expansion_intents(ctx, state, index)
    if kind == 'extractor':
        if can_pay(ctx, ctx['cost'][EXTRACTOR]) and cooldown_ready(state, 'build_' + str(EXTRACTOR), ctx['now'], 4.0):
            return build_extractor(ctx, state)
        return []
    if kind == 'queen':
        halls = idle_ready_halls(ctx)
        if value >= 2:
            nat = [hall for hall in halls if dist2(hall, info['nat_site']) <= 36]
            if nat:
                halls = nat
        if not halls:
            return []
        made = train_queen_at(ctx, queen_hall_choice(ctx, state, halls))
        if not made:
            reserve(ctx, ctx['cost'][QUEEN])
        return made
    if kind == 'lings':
        intents = []
        for larva in list(ctx['larvae']):
            if ling_count(ctx) >= value:
                break
            made = train_from_larva(ctx, ZERGLING)
            if not made:
                break
            intents.extend(made)
        return intents
    return []


def opening_build_order(obs, state):
    ctx = ctx_of(obs, state)
    if ctx['now'] >= OPENING_TIMEOUT or ctx['pressure']:
        state['opening_done'] = True
        state['opening_step'] = 'aborted' if ctx['pressure'] else 'timeout'
        return result('SUCCESS', state, [])
    intents = []
    for step in OPENING:
        status = opening_step_status(ctx, state, step)
        if status == 'done':
            continue
        state['opening_step'] = step[0]
        if status == 'act':
            intents.extend(opening_act(ctx, state, step))
        else:
            intents.extend(opening_filler(ctx, state))
        intents.extend(hold_premove(ctx, state))
        return result('RUNNING', state, intents)
    state['opening_done'] = True
    state['opening_step'] = 'complete'
    return result('SUCCESS', state, intents)


# ================================================================ emergency defense
def emergency_defense(obs, state):
    ctx = ctx_of(obs, state)
    if not (ctx['pressure'] or ctx['prepare']) or not has_ready(ctx, SPAWNINGPOOL):
        return result('SUCCESS', state, [])
    intents = []
    info = map_info(ctx, state)
    if structure_count(ctx, ROACHWARREN) == 0:
        if can_pay(ctx, ctx['cost'][ROACHWARREN]):
            intents.extend(build_tech_structure(ctx, state, ROACHWARREN))
        else:
            reserve(ctx, ctx['cost'][ROACHWARREN])
    intel = state['intel']
    heavy = ('banelings' in intel or 'bane_nest' in intel or intel.get('early_roach_count', 0) >= 6)
    # C3: 2 spines vs banelings or a 6+ roach push, otherwise 1.
    want_spines = 2 if heavy else 1
    if ctx['now'] < 330 and structure_count(ctx, SPINECRAWLER) < want_spines:
        halls = [hall for hall in ctx['ready_townhalls'] if dist2(hall, info['nat_site']) <= 36]
        if not halls:
            halls = ctx['ready_townhalls']
        if halls and cooldown_ready(state, 'build_' + str(SPINECRAWLER), ctx['now'], 4.0):
            spot = toward(halls[0], rally_point(ctx, state), 5.0)
            if state['cooldowns'].get('build_' + str(SPINECRAWLER)) is not None:
                tries = state['place_try'].get(str(SPINECRAWLER), 0) + 1
                state['place_try'][str(SPINECRAWLER)] = tries
                spot = offset(halls[0], rotate(unit_vector(halls[0], rally_point(ctx, state)),
                                               ROTATIONS[tries % 3]), 5.0)
            if can_pay(ctx, ctx['cost'][SPINECRAWLER]):
                intents.extend(issue_build(ctx, state, SPINECRAWLER, spot, True))
    roaches_ready = has_ready(ctx, ROACHWARREN) and roach_like_count(ctx) >= 4
    if not roaches_ready:
        want = min(20, 2 * max(ctx['threat']['lings'], len([r for r in state['enemy_army'].values()
                                                            if r['type'] == ZERGLING])) + 4)
        for larva in list(ctx['larvae']):
            if ling_count(ctx) >= want:
                break
            made = train_from_larva(ctx, ZERGLING)
            if not made:
                break
            intents.extend(made)
    return result('SUCCESS', state, intents)


# ================================================================ macro after the opening
def recovery_blocked_by_threat(ctx):
    """Drones wait while a home threat out-powers our army and queens (army comes first)."""
    threat = ctx['threat']
    if not threat['units']:
        return False
    defenders = ctx['army'] + own_list(ctx, QUEEN)
    ours, theirs = matchup_power(defenders, threat['units'], ctx['power_bonus'])
    return ours < theirs


def economy_recovery(obs, state):
    """C1: first macro leaf. Below 16 drones after the opening, every free larva becomes a
    drone before queen/hatchery/tech reserves can take the minerals (game 23 deadlock)."""
    ctx = ctx_of(obs, state)
    if not ctx['recovery'] or recovery_blocked_by_threat(ctx):
        return result('SUCCESS', state, [])
    intents = []
    pending_overlords = ctx['orders'].get(TRAIN_ABILITY[OVERLORD], 0)
    if ctx['budget']['s'] < 2 and pending_overlords == 0 and ctx['supply_cap'] < 200:
        made = train_from_larva(ctx, OVERLORD)
        if not made:
            reserve(ctx, ctx['cost'][OVERLORD])
        intents.extend(made)
    for larva in list(ctx['larvae']):
        if ctx['drones_total'] >= 16 or ctx['budget']['s'] < 1:
            break
        made = train_from_larva(ctx, DRONE)
        if not made:
            break
        intents.extend(made)
    return result('SUCCESS', state, intents)


def supply_production(obs, state):
    ctx = ctx_of(obs, state)
    if ctx['supply_cap'] >= 200:
        return result('SUCCESS', state, [])
    used = ctx['supply_used']
    # Larva bursts (3 halls + injects) spend 6-10 supply in one tick, so the lookahead grows.
    lookahead = 3 if used < 20 else 6 if used < 30 else 10 if used < 50 else 14 if used < 80 else 18 if used < 120 else 20
    pending_overlords = ctx['orders'].get(TRAIN_ABILITY[OVERLORD], 0)
    pending_halls = len([hall for hall in ctx['townhalls'] if hall['build_progress'] < 1.0])
    projected = ctx['budget']['s'] + 8 * pending_overlords + 4 * pending_halls
    intents = []
    count = 0
    for attempt in range(3):
        if projected >= lookahead or ctx['supply_cap'] + 8 * (pending_overlords + count) >= 200:
            break
        made = train_from_larva(ctx, OVERLORD)
        if not made:
            # Overlord is due: hold its minerals so larva spending cannot delay it into a block.
            reserve(ctx, ctx['cost'][OVERLORD])
            break
        intents.extend(made)
        count += 1
        projected += 8
    return result('SUCCESS', state, intents)


def queen_target(ctx, state):
    """Inject queens per ready hall (max 3) plus one creep queen once drones >= 30 (plan C3).
    A 3rd+ queen waits for 22 drones unless there is pressure or enemy air (E4: three
    queens on 14 drones starved the economy)."""
    ready = len(ctx['ready_townhalls'])
    drones = ctx['drones_total']
    target = min(ready, 3) + (1 if ready >= 2 and drones >= 30 else 0)
    if drones < 22:
        target = min(target, 2)
    if ctx['pressure'] or ctx['prepare']:
        # C3: scouted roach/bane aggression also gets a third (defensive) queen.
        target = max(target, 3)
    if enemy_air(state):
        target = max(target, min(8, len(ctx['townhalls']) + 3))
    return target


def queen_production(obs, state):
    ctx = ctx_of(obs, state)
    if not has_ready(ctx, SPAWNINGPOOL):
        return result('SUCCESS', state, [])
    want = queen_target(ctx, state)
    have = queen_count(ctx)
    if have >= want:
        return result('SUCCESS', state, [])
    halls = idle_ready_halls(ctx)
    if not halls:
        return result('SUCCESS', state, [])
    made = train_queen_at(ctx, queen_hall_choice(ctx, state, halls))
    # C1: during economic recovery the queen cost is held only when we have no queen at all.
    hold_cost = have < len(ctx['ready_townhalls']) and (not ctx['recovery'] or have == 0)
    if not made and hold_cost:
        reserve(ctx, ctx['cost'][QUEEN])
    return result('SUCCESS', state, made)


def expansion_construction(obs, state):
    ctx = ctx_of(obs, state)
    intents = []
    if not ctx['townhalls']:
        index = choose_expansion_site(ctx, state)
        if index is not None:
            intents.extend(expansion_intents(ctx, state, index))
        intents.extend(hold_premove(ctx, state))
        return result('SUCCESS', state, intents)
    want = desired_bases(ctx, state)
    current = active_bases(ctx)
    building = len([hall for hall in ctx['townhalls'] if hall['build_progress'] < 1.0])
    building += ctx['orders'].get(BUILD_ABILITY[HATCHERY], 0)
    if ctx['recovery']:
        # C1: with townhalls standing, a collapsed economy rebuilds drones before expanding.
        if state['premove'] is not None:
            state['premove'] = None
        return result('SUCCESS', state, intents)
    if current < want and (building == 0 or ctx['obs']['minerals'] >= 1000) and not ctx['threat']['units']:
        index = choose_expansion_site(ctx, state)
        if index is not None:
            intents.extend(expansion_intents(ctx, state, index))
            intents.extend(hold_premove(ctx, state))
            return result('SUCCESS', state, intents)
        if (ctx['obs']['minerals'] >= 900 and len(ctx['larvae']) <= 1 and len(ctx['townhalls']) < 8
                and can_pay(ctx, ctx['cost'][HATCHERY]) and cooldown_ready(state, 'build_86', ctx['now'], 20.0)):
            intents.extend(issue_build(ctx, state, HATCHERY, tech_position(ctx, state, HATCHERY), True))
    elif state['premove'] is not None and current >= want:
        state['premove'] = None
    intents.extend(hold_premove(ctx, state))
    return result('SUCCESS', state, intents)


def extractor_target(ctx, state):
    """1 in the opening, then 2@30 drones (or Warren started), 3@36, 4@42, 5@50 with 3 bases,
    6@56, then 2 per ready base up to 10 at 64 drones (plan C4)."""
    drones = ctx['drones_total']
    bases = len(resource_townhalls(ctx, True))
    if drones >= 56:
        target = 6
    elif drones >= 50 and bases >= 3:
        target = 5
    elif drones >= 42:
        target = 4
    elif drones >= 36:
        target = 3
    elif drones >= 30 or structure_count(ctx, ROACHWARREN) >= 1:
        target = 2
    else:
        target = 1
    if bases >= 4 and drones >= 64:
        target = min(2 * bases, 10)
    if ctx['obs']['vespene'] >= 500 and ctx['obs']['minerals'] < 300:
        target = min(target, structure_count(ctx, EXTRACTOR))
    target = min(target, 2 * max(bases, 1))
    if ctx['pressure']:
        target = min(target, max(1, structure_count(ctx, EXTRACTOR)))
    return target


def structure_plan(ctx, state):
    """Ordered [type, count, reserve] entries; earlier entries take budget first."""
    now = ctx['now']
    drones = ctx['drones_total']
    bases = len(resource_townhalls(ctx, False))
    air = enemy_air(state)
    pool_ready = has_ready(ctx, SPAWNINGPOOL)
    plan = [[SPAWNINGPOOL, 1, True], [EXTRACTOR, extractor_target(ctx, state), False]]
    # Drone-gated tech with late time fallbacks (plan C4; E4: 160/170 s timers built the
    # Warren and Lair on 14 drones).
    if pool_ready and (drones >= 30 or now >= 210 or ctx['pressure'] or ctx['prepare']):
        plan.append([ROACHWARREN, 1, True])
    # C1: time fallbacks are drone-gated so a collapsed economy rebuilds drones first.
    if (structure_count(ctx, ROACHWARREN) >= 1 and queen_count(ctx) >= 2
            and (drones >= 36 or (now >= 255 and drones >= 24))):
        plan.append([LAIR, 1, True])
    if pool_ready and ((drones >= 42 and bases >= 3) or (now >= 315 and drones >= 28)):
        plan.append([EVOLUTIONCHAMBER, 1, False])
    # C6: Hydralisk Den right after the Lair on a healthy economy, cost reserved (E6: gas
    # floated at 400-700 while the Den started at 7:46-8:10).
    if lair_ready(ctx) and (air or drones >= 44 or (now >= 390 and drones >= 36)):
        plan.append([HYDRALISKDEN, 1, True])
    if pool_ready and (drones >= 56 or (now >= 450 and drones >= 40)):
        plan.append([EVOLUTIONCHAMBER, 2, False])
    if lair_ready(ctx) and drones >= 60 and now >= 570:
        plan.append([INFESTATIONPIT, 1, False])
    if has_ready(ctx, INFESTATIONPIT) and now >= 630:
        plan.append([HIVE, 1, False])
    return plan


def morph_townhall(ctx, state, utype):
    info = map_info(ctx, state)
    source = HATCHERY if utype == LAIR else LAIR
    halls = [hall for hall in ready_list(ctx, source) if not hall['orders'] and hall['tag'] not in ctx['claimed']]
    if not halls or not can_pay(ctx, ctx['cost'][utype]):
        return []
    hall = min(halls, key=lambda unit: (dist2(unit, info['start']), unit['tag']))
    claim(ctx, hall['tag'])
    spend(ctx, ctx['cost'][utype])
    return [{'kind': 'train', 'unit_tag': hall['tag'], 'unit_type': utype}]


def bank_spine_intents(ctx, state):
    """Maxed with a large mineral bank: one Spine Crawler per ready resource base toward the
    rally/front, so idle minerals defend bases while the army is away."""
    if ctx['supply_used'] < 186 or ctx['budget']['m'] < 1500 or not has_ready(ctx, SPAWNINGPOOL):
        return []
    if not cooldown_ready(state, 'bank_spine', ctx['now'], 8.0):
        return []
    spines = own_list(ctx, SPINECRAWLER)
    rally = rally_point(ctx, state)
    for hall in resource_townhalls(ctx, True):
        if any(dist2(spine, hall) <= 144 for spine in spines):
            continue
        mark_cooldown(state, 'bank_spine', ctx['now'])
        return issue_build(ctx, state, SPINECRAWLER, toward(hall, rally, 6.0), True)
    return []


def spore_intents(ctx, state):
    intents = []
    if not enemy_air(state) or not has_ready(ctx, SPAWNINGPOOL):
        return intents
    spores = own_list(ctx, SPORECRAWLER)
    for hall in resource_townhalls(ctx, True):
        if any(dist2(spore, hall) <= 100 for spore in spores):
            continue
        if not cooldown_ready(state, 'spore_' + str(hall['tag']), ctx['now'], 6.0):
            continue
        if not can_pay(ctx, ctx['cost'][SPORECRAWLER]):
            break
        fields = [field for field in ctx['minerals'] if dist2(field, hall) <= 100]
        spot = toward(hall, centroid(fields), 3.0) if fields else toward(hall, map_info(ctx, state)['start'], 3.0)
        mark_cooldown(state, 'spore_' + str(hall['tag']), ctx['now'])
        intents.extend(issue_build(ctx, state, SPORECRAWLER, spot, True))
    # Cooldown keys for halls that no longer exist are dropped here.
    for key in list(state['cooldowns'].keys()):
        if key.startswith('spore_') and int(key.split('_')[1]) not in ctx['own']:
            state['cooldowns'].pop(key)
    return intents


def forward_spine_halls(ctx, state):
    """C5: ready resource halls other than the main, nearest to the enemy start first."""
    info = map_info(ctx, state)
    halls = [hall for hall in resource_townhalls(ctx, True) if dist2(hall, info['start']) > 81]
    halls.sort(key=lambda hall: (dist2(hall, info['enemy']), hall['tag']))
    return halls[:2]


def forward_spine_intents(ctx, state):
    """C5: supply-free defensive power at forward bases against a large remembered enemy army
    (E5: games 14/22 lost the home fight to an army 1.5x ours). Spare budget only."""
    if ctx['now'] < 360 or ctx['recovery'] or not has_ready(ctx, SPAWNINGPOOL):
        return []
    estimate = ctx['enemy_est']
    if estimate['supply'] < 40 or estimate['power'] < 0.9 * ctx['our_power']:
        return []
    if not cooldown_ready(state, 'forward_spine', ctx['now'], 8.0):
        return []
    halls = forward_spine_halls(ctx, state)
    spines = own_list(ctx, SPINECRAWLER)
    pending = [drone for drone in own_list(ctx, DRONE)
               if drone['orders'] and drone['orders'][0]['ability_id'] == BUILD_ABILITY[SPINECRAWLER]]
    total = 0
    for hall in halls:
        total += len([spine for spine in spines if dist2(spine, hall) <= 144])
    if total + len(pending) >= 4 or pending:
        return []
    info = map_info(ctx, state)
    for index, hall in enumerate(halls):
        want = 2 if index == 0 and estimate['supply'] >= 70 else 1
        have = len([spine for spine in spines if dist2(spine, hall) <= 144])
        if have >= want:
            continue
        if not can_pay(ctx, ctx['cost'][SPINECRAWLER]):
            return []
        spot = toward(hall, info['center'], 6.0)
        if have >= 1:
            spot = offset(hall, rotate(unit_vector(hall, info['center']), ROTATIONS[1 + have % 2]), 6.0)
        mark_cooldown(state, 'forward_spine', ctx['now'])
        return issue_build(ctx, state, SPINECRAWLER, spot, True)
    return []


def tech_construction(obs, state):
    ctx = ctx_of(obs, state)
    intents = []
    for entry in structure_plan(ctx, state):
        utype = entry[0]
        want = entry[1]
        if ctx['recovery'] and utype != SPAWNINGPOOL:
            # C1: a collapsed economy only rebuilds the Pool until drones are back to 16.
            continue
        if utype == LAIR:
            have = lair_count(ctx)
        elif utype == HIVE:
            have = len(own_list(ctx, HIVE)) + ctx['orders'].get(AB_HIVE, 0)
        else:
            have = structure_count(ctx, utype)
        if have >= want:
            continue
        cost = ctx['cost'][utype]
        if not can_pay(ctx, cost):
            if entry[2]:
                reserve(ctx, cost)
                break
            continue
        if utype in (LAIR, HIVE):
            intents.extend(morph_townhall(ctx, state, utype))
        elif utype == EXTRACTOR:
            if cooldown_ready(state, 'build_' + str(EXTRACTOR), ctx['now'], 3.0):
                intents.extend(build_extractor(ctx, state))
        elif utype == SPAWNINGPOOL or has_ready(ctx, SPAWNINGPOOL):
            if utype in (HYDRALISKDEN, INFESTATIONPIT) and not lair_ready(ctx):
                continue
            intents.extend(build_tech_structure(ctx, state, utype))
    intents.extend(spore_intents(ctx, state))
    intents.extend(bank_spine_intents(ctx, state))
    intents.extend(forward_spine_intents(ctx, state))
    return result('SUCCESS', state, intents)


def research_allowed(ctx, state, tokens):
    upgrades = ctx['upgrades']
    for token in tokens:
        if token == 'lair' and not lair_ready(ctx):
            return False
        if token == 'hive' and not has_ready(ctx, HIVE):
            return False
        if token == 'hydras' and len(own_list(ctx, HYDRALISK)) + ctx['orders'].get(TRAIN_ABILITY[HYDRALISK], 0) < 4:
            return False
        if token == 'late' and ctx['now'] < 480:
            return False
        if token == 'rich_gas' and ctx['obs']['vespene'] < 300:
            return False
        if token in (59, 60, 56, 57) and not upgrades.get(token):
            return False
    return True


def research_upgrades(obs, state):
    ctx = ctx_of(obs, state)
    intents = []
    for entry in RESEARCH:
        upgrade = entry[0]
        if ctx['upgrades'].get(upgrade) or ctx['orders'].get(entry[1], 0) > 0:
            continue
        if not research_allowed(ctx, state, entry[5]):
            continue
        key = 'research_' + str(upgrade)
        if not cooldown_ready(state, key, ctx['now'], 3.0):
            continue
        producers = []
        for utype in entry[2]:
            producers.extend([unit for unit in ready_list(ctx, utype)
                              if not unit['orders'] and unit['tag'] not in ctx['claimed']])
        if not producers:
            continue
        cost = [entry[3], entry[4], 0]
        if not can_pay(ctx, cost):
            # Core upgrades hold their cost while the producer is idle, otherwise larva spending
            # takes every mineral and +2 starts minutes late (synthetic late game: +2 at 10:45).
            if upgrade in (2, 59, 56, 135, 134, 60, 57) and not ctx['recovery']:
                reserve(ctx, cost)
            continue
        producer = min(producers, key=lambda unit: unit['tag'])
        claim(ctx, producer['tag'])
        spend(ctx, cost)
        mark_cooldown(state, key, ctx['now'])
        intents.append({'kind': 'research', 'unit_tag': producer['tag'], 'upgrade_id': upgrade})
    return result('SUCCESS', state, intents)


def ravager_target(ctx, state):
    roaches = roach_like_count(ctx)
    if roaches < 6:
        return 0
    divisor = 6
    # C6/C7: ravagers spend floating gas and bile lurkers/static defense.
    if (enemy_lurker(state) or ctx['enemy_est']['roaches'] >= 6 or ctx['enemy_static']
            or ctx['obs']['vespene'] >= 300):
        divisor = 4
    if enemy_lurker(state) and ctx['now'] >= 480:
        divisor = 3
    return min(roaches // divisor, 12)


def unit_morphs(obs, state):
    ctx = ctx_of(obs, state)
    intents = []
    info = map_info(ctx, state)
    rally = rally_point(ctx, state)
    if lair_ready(ctx):
        # C7: 1 at Lair, 2 from 7:00 or vs lurkers, 3 vs lurkers after 9:00 (E7: 6-13 lost).
        want = 1
        if enemy_lurker(state) or ctx['now'] >= 420:
            want = 2
        if enemy_lurker(state) and ctx['now'] >= 540:
            want = 3
        have = len(own_list(ctx, OVERSEER)) + ctx['orders'].get(AB_OVERSEER, 0)
        have += len([unit for unit in own_list(ctx, OVERLORDCOCOON)])
        if have < want and can_pay(ctx, ctx['cost'][OVERSEER]) and cooldown_ready(state, 'morph_overseer', ctx['now'], 3.0):
            spots = state['ovi_spot']
            candidates = [unit for unit in own_list(ctx, OVERLORD)
                          if unit['tag'] not in ctx['claimed'] and spots.get(unit['tag'], -1) != 0]
            if candidates:
                overlord = nearest(candidates, rally)
                claim(ctx, overlord['tag'])
                spend(ctx, ctx['cost'][OVERSEER])
                mark_cooldown(state, 'morph_overseer', ctx['now'])
                intents.append({'kind': 'train', 'unit_tag': overlord['tag'], 'unit_type': OVERSEER})
    if has_ready(ctx, ROACHWARREN):
        want = ravager_target(ctx, state)
        have = (len(own_list(ctx, RAVAGER)) + len(own_list(ctx, RAVAGERCOCOON))
                + ctx['orders'].get(AB_RAVAGER, 0))
        if have < want and can_pay(ctx, ctx['cost'][RAVAGER]) and cooldown_ready(state, 'morph_ravager', ctx['now'], 2.0):
            roles = state['roles']
            candidates = []
            for roach in ready_list(ctx, ROACH):
                if roach['tag'] in ctx['claimed'] or roles.get(roach['tag']) == 'scout':
                    continue
                if health_fraction(roach) < 0.7:
                    continue
                if grid_near(ctx['enemy_grid'], 8.0, roach, 12.0):
                    continue
                candidates.append(roach)
            if candidates:
                roach = nearest(candidates, rally)
                claim(ctx, roach['tag'])
                spend(ctx, ctx['cost'][RAVAGER])
                mark_cooldown(state, 'morph_ravager', ctx['now'])
                intents.append({'kind': 'train', 'unit_tag': roach['tag'], 'unit_type': RAVAGER})
    return result('SUCCESS', state, intents)


def composition_targets(ctx, state):
    den = has_ready(ctx, HYDRALISKDEN)
    # C6: 50/50 roach/hydra supply after the Den (65% hydra vs air).
    if den and enemy_air(state):
        return {'roach': 0.35, 'hydra': 0.65}
    if den:
        return {'roach': 0.5, 'hydra': 0.5}
    return {'roach': 1.0, 'hydra': 0.0}


def choose_army_unit(ctx, state):
    pool = has_ready(ctx, SPAWNINGPOOL)
    if not has_ready(ctx, ROACHWARREN):
        return ZERGLING if pool else None
    choice = ROACH
    if has_ready(ctx, HYDRALISKDEN):
        shares = composition_targets(ctx, state)
        hydra_supply = 2.0 * (len(own_list(ctx, HYDRALISK)) + ctx['orders'].get(TRAIN_ABILITY[HYDRALISK], 0))
        roach_supply = 2.0 * roach_like_count(ctx) + len(own_list(ctx, RAVAGER))
        total = hydra_supply + roach_supply
        if total <= 0 or hydra_supply / total < shares['hydra']:
            choice = HYDRALISK
        elif ctx['obs']['vespene'] >= 300 and ctx['obs']['minerals'] < 400:
            # C6: floating gas becomes hydras instead of staying banked.
            choice = HYDRALISK
    cost = ctx['cost'][choice]
    # Gas-starved: zerglings instead of idle larvae (a roach choice without gas left 28 larvae
    # idle on 300-600 minerals in the synthetic rush recovery).
    if pool and (ctx['budget']['g'] < cost[1] or
                 (ctx['obs']['vespene'] < cost[1] + 25 and ctx['budget']['m'] >= 400)):
        return ZERGLING
    return choice


def larva_production(obs, state):
    ctx = ctx_of(obs, state)
    intents = []
    if state['want_scout_ling'] and has_ready(ctx, SPAWNINGPOOL):
        made = train_from_larva(ctx, ZERGLING)
        if made:
            state['want_scout_ling'] = False
            intents.extend(made)
    for larva in list(ctx['larvae']):
        if ctx['supply_used'] >= 198 or ctx['budget']['s'] < 1:
            break
        threat_near = bool(ctx['threat']['units'])
        drones = ctx['drones_total']
        if drones < 12 and not threat_near:
            choice = DRONE
        elif ctx['army_supply'] < ctx['floor']:
            choice = choose_army_unit(ctx, state)
            if choice is None:
                choice = DRONE if drones < ctx['drone_target'] else None
        elif drones < ctx['drone_target']:
            choice = DRONE
        else:
            choice = choose_army_unit(ctx, state)
        if choice is None:
            break
        made = train_from_larva(ctx, choice)
        if not made:
            break
        intents.extend(made)
    return result('SUCCESS', state, intents)


# ================================================================ workers
def base_economy(ctx):
    cached = ctx.get('bases')
    if cached is not None:
        return cached
    bases = []
    mineral_base = {}
    for hall in ctx['ready_townhalls']:
        fields = [field for field in ctx['minerals'] if dist2(field, hall) <= 100]
        record = {'hall': hall, 'fields': fields, 'assigned': hall['assigned_harvesters'],
                  'ideal': hall['ideal_harvesters'], 'incoming': 0}
        bases.append(record)
        for field in fields:
            mineral_base[field['tag']] = record
    ctx['bases'] = bases
    ctx['mineral_base'] = mineral_base
    return bases


def mineral_for_base(record):
    if not record['fields']:
        return None
    return max(record['fields'], key=lambda field: (field['mineral_contents'], -field['tag']))


def assign_idle_drone(ctx, drone):
    bases = base_economy(ctx)
    open_bases = [record for record in bases if record['fields']
                  and record['assigned'] + record['incoming'] < record['ideal']]
    if open_bases:
        record = min(open_bases, key=lambda item: (dist2(item['hall'], drone), item['hall']['tag']))
    else:
        with_fields = [record for record in bases if record['fields']]
        if with_fields:
            record = min(with_fields, key=lambda item: (dist2(item['hall'], drone), item['hall']['tag']))
        else:
            fields = ctx['minerals']
            if not fields:
                return []
            field = nearest(fields, drone)
            return [{'kind': 'gather', 'unit_tag': drone['tag'], 'target': unit_target(field)}]
    field = mineral_for_base(record)
    if field is None:
        return []
    record['incoming'] += 1
    return [{'kind': 'gather', 'unit_tag': drone['tag'], 'target': unit_target(field)}]


def gas_wanted(ctx):
    obs = ctx['obs']
    # C6: gas drones go back to minerals earlier (E6: 400-730 gas banked with 10-100 minerals).
    if obs['vespene'] >= 500 and obs['minerals'] < 300:
        return False
    # Early float limit: before the Roach Warren is ready gas has no consumer beyond ling
    # speed and the Lair, so drones return to minerals above 250 banked gas.
    if obs['vespene'] >= 250 and not has_ready(ctx, ROACHWARREN):
        return False
    return True


def manage_gas(ctx, state):
    intents = []
    extractors = [unit for unit in ready_list(ctx, EXTRACTOR) + ready_list(ctx, EXTRACTORRICH)
                  if unit['vespene_contents'] > 0]
    if not extractors:
        return intents
    targeting = {}
    for drone in own_list(ctx, DRONE):
        if drone['orders'] and drone['orders'][0]['ability_id'] == AB_GATHER:
            target = drone['orders'][0]['target']
            if target is not None and target.get('kind') == 'unit' and target['tag'] in ctx['extractor_tags']:
                targeting.setdefault(target['tag'], []).append(drone)
    total_gas = 0
    for extractor in extractors:
        total_gas += max(extractor['assigned_harvesters'], len(targeting.get(extractor['tag'], [])))
    # Gas workers only with a mineral economy behind them: none below 14 drones (after a
    # wipe the last drones must mine minerals to rebuild), then max(3, drones / 3).
    drones = len(own_list(ctx, DRONE))
    limit = 0 if drones < 14 else max(3, drones // 3)
    wanted = gas_wanted(ctx)
    for extractor in extractors:
        workers = max(extractor['assigned_harvesters'], len(targeting.get(extractor['tag'], [])))
        if workers < 3 and wanted and total_gas < limit:
            drone = pick_drone(ctx, state, extractor)
            if drone is not None and claim(ctx, drone['tag']):
                intents.append({'kind': 'gather', 'unit_tag': drone['tag'], 'target': unit_target(extractor)})
                total_gas += 1
        elif (extractor['assigned_harvesters'] > 3 or not wanted or total_gas > limit) and targeting.get(extractor['tag']):
            # Over-saturated, gas floating while minerals are short, or too few drones overall:
            # move one gas drone back to minerals per extractor per tick.
            drone = targeting[extractor['tag']][0]
            if claim(ctx, drone['tag']):
                intents.extend(assign_idle_drone(ctx, drone))
                total_gas -= 1
    return intents


def transfer_workers(ctx, state):
    intents = []
    bases = base_economy(ctx)
    surplus = [record for record in bases if record['assigned'] > record['ideal'] + 1 or
               (not record['fields'] and record['assigned'] > 0)]
    deficit = [record for record in bases if record['fields'] and record['assigned'] + record['incoming'] < record['ideal']]
    if not surplus or not deficit:
        return intents
    mineral_base = ctx['mineral_base']
    for source in surplus:
        extra = source['assigned'] - (source['ideal'] if source['fields'] else 0)
        movers = []
        for drone in own_list(ctx, DRONE):
            if drone['tag'] in ctx['claimed'] or not drone['orders']:
                continue
            order = drone['orders'][0]
            if order['ability_id'] != AB_GATHER or order['target'] is None or order['target'].get('kind') != 'unit':
                continue
            if mineral_base.get(order['target']['tag']) is source:
                movers.append(drone)
        for drone in movers[:max(extra, 0)]:
            open_bases = [record for record in deficit if record['assigned'] + record['incoming'] < record['ideal']]
            if not open_bases:
                return intents
            target = min(open_bases, key=lambda item: (dist2(item['hall'], drone), item['hall']['tag']))
            field = mineral_for_base(target)
            if field is None or not claim(ctx, drone['tag']):
                continue
            target['incoming'] += 1
            intents.append({'kind': 'gather', 'unit_tag': drone['tag'], 'target': unit_target(field)})
    return intents


def worker_management(obs, state):
    ctx = ctx_of(obs, state)
    intents = []
    base_economy(ctx)
    pulled = state['pulled']
    for drone in own_list(ctx, DRONE):
        if drone['is_idle'] and drone['tag'] not in ctx['claimed'] and drone['tag'] not in pulled:
            made = assign_idle_drone(ctx, drone)
            if made:
                claim(ctx, drone['tag'])
                intents.extend(made)
    intents.extend(manage_gas(ctx, state))
    if ctx['now'] - state['last_transfer'] >= 8.0:
        state['last_transfer'] = ctx['now']
        intents.extend(transfer_workers(ctx, state))
    return result('SUCCESS', state, intents)


def worker_defense(obs, state):
    """Early only: pull drones against ground raiders our army/queens cannot hold."""
    ctx = ctx_of(obs, state)
    intents = []
    pulled = state['pulled']
    now = ctx['now']
    raiders = []
    if now < 240:
        for enemy in ctx['enemy']:
            if enemy['is_flying'] or enemy['is_structure'] or WORKER_TYPES.get(enemy['unit_type'], False):
                continue
            if any(dist2(enemy, hall) <= 100 for hall in ctx['townhalls']):
                raiders.append(enemy)
    if raiders:
        defenders = [unit for unit in ctx['army'] + own_list(ctx, QUEEN)
                     if any(dist2(unit, enemy) <= 225 for enemy in raiders)]
        ours = group_power(defenders, ctx['power_bonus'])
        theirs = sum(POWER.get(enemy['unit_type'], 0.15) * health_fraction(enemy) for enemy in raiders)
        banes = any(enemy['unit_type'] in (BANELING, 115) for enemy in raiders)
        # Drones only fight small raids; against a flood (> 8 units or banelings) they would
        # all die (synthetic 28-ling rush: 19 drones lost), so they keep mining instead.
        if ours < theirs and len(raiders) <= 8 and not banes:
            want = min(12, 2 * len(raiders))
            if len(pulled) < want:
                center = centroid(raiders)
                candidates = [drone for drone in own_list(ctx, DRONE)
                              if drone['tag'] not in pulled and drone['tag'] not in ctx['claimed']
                              and is_free_drone(ctx, drone) and health_fraction(drone) > 0.5]
                candidates.sort(key=lambda drone: (dist2(drone, center), drone['tag']))
                for drone in candidates[:want - len(pulled)]:
                    pulled[drone['tag']] = now
        for tag in list(pulled.keys()):
            drone = ctx['own'].get(tag)
            if drone is None or not claim(ctx, tag):
                continue
            if not any(dist2(drone, hall) <= 324 for hall in ctx['townhalls']):
                pulled.pop(tag)
                intents.extend(assign_idle_drone(ctx, drone))
                continue
            target = nearest(raiders, drone)
            if not has_order(drone, AB_ATTACK, unit_target(target), 0.0):
                intents.append({'kind': 'attack', 'unit_tag': tag, 'target': unit_target(target)})
        return result('SUCCESS', state, intents)
    for tag in list(pulled.keys()):
        drone = ctx['own'].get(tag)
        pulled.pop(tag)
        if drone is not None and claim(ctx, tag):
            intents.extend(assign_idle_drone(ctx, drone))
    return result('SUCCESS', state, intents)


# ================================================================ queens and creep
def assign_queens(ctx, state):
    homes = state['queen_home']
    roles = state['roles']
    queens = sorted(ready_list(ctx, QUEEN), key=lambda unit: unit['tag'])
    halls = sorted(ctx['ready_townhalls'], key=lambda unit: unit['tag'])
    taken = {}
    for queen in queens:
        home = homes.get(queen['tag'])
        if home is not None and home != 0 and home not in taken and home in ctx['own']:
            taken[home] = queen['tag']
        elif home is not None and home != 0:
            homes[queen['tag']] = 0
    for queen in queens:
        if homes.get(queen['tag'], 0) != 0:
            continue
        free = [hall for hall in halls if hall['tag'] not in taken]
        if free:
            hall = nearest(free, queen)
            homes[queen['tag']] = hall['tag']
            taken[hall['tag']] = queen['tag']
        else:
            homes[queen['tag']] = 0
    creep_assigned = False
    for queen in queens:
        if homes[queen['tag']] != 0:
            roles[queen['tag']] = 'inject'
        elif not creep_assigned:
            roles[queen['tag']] = 'creep'
            creep_assigned = True
        else:
            roles[queen['tag']] = 'defense'
    return queens


def confirm_injects(ctx, state):
    for hall_tag in list(state['inject'].keys()):
        record = state['inject'][hall_tag]
        if record['ok']:
            continue
        queen = ctx['own'].get(record['queen'])
        if queen is not None and queen['energy'] <= record['energy'] - 20:
            record['ok'] = True
        elif queen is not None and queen['orders'] and queen['orders'][0]['ability_id'] == AB_INJECT:
            continue
        elif ctx['now'] - record['t'] > 6.0:
            state['inject'].pop(hall_tag)


def transfusion_target(ctx, queen):
    best = None
    for unit in ctx['army'] + own_list(ctx, QUEEN) + ctx['ready_townhalls']:
        if unit['tag'] == queen['tag'] or dist2(unit, queen) > 49:
            continue
        missing = unit['health_max'] - unit['health']
        if unit['health'] > 0.5 * unit['health_max'] or missing < 75:
            continue
        if best is None or missing > best['health_max'] - best['health']:
            best = unit
    return best


def creep_candidates(ctx, state):
    info = map_info(ctx, state)
    rally = rally_point(ctx, state)
    tumors = []
    for utype in TUMOR_TYPES:
        tumors.extend(own_list(ctx, utype))
    points = []
    for hall in sorted(ctx['ready_townhalls'], key=lambda unit: unit['tag']):
        base_vector = unit_vector(hall, rally)
        for rotation in ROTATIONS:
            vector = rotate(base_vector, rotation)
            for amount in (8.0, 6.0):
                pos = offset(hall, vector, amount)
                if dist2(pos, info['start']) > dist2(pos, info['enemy']):
                    continue
                if any(dist2(pos, tumor) < 36 for tumor in tumors):
                    continue
                if any(dist2(pos, field) < 16 for field in ctx['minerals']):
                    continue
                points.append(pos)
    points.sort(key=lambda pos: dist2(pos, rally))
    return points


def queen_fight(ctx, queen, enemies, assigned):
    target = pick_target(ctx, queen, enemies, assigned)
    if target is not None:
        return attack_unit(ctx, queen, target, assigned)
    nearest_enemy = nearest(enemies, queen)
    return command(ctx, queen, 'attack', point_target(ctx, nearest_enemy))


def queen_control(obs, state):
    ctx = ctx_of(obs, state)
    intents = []
    queens = assign_queens(ctx, state)
    confirm_injects(ctx, state)
    ready_halls = {}
    for hall in ctx['ready_townhalls']:
        ready_halls[hall['tag']] = hall
    homes = state['queen_home']
    roles = state['roles']
    rally = rally_point(ctx, state)
    forward = forward_townhall(ctx, state)
    assigned = {}
    creep_points = None
    now = ctx['now']
    for queen in queens:
        tag = queen['tag']
        if tag in ctx['claimed'] or is_casting(queen):
            continue
        # Inject only on the bound READY townhall with a positive tag (crash fix, plan C1).
        home = ready_halls.get(homes.get(tag, 0))
        station = home if home is not None else forward
        if station is None:
            station = queen
        energy = queen['energy']
        if energy >= 50 and now - state['transfuse'].get(tag, -99.0) >= 2.0:
            patient = transfusion_target(ctx, queen)
            if patient is not None and claim(ctx, tag):
                state['transfuse'][tag] = now
                intents.append({'kind': 'cast', 'unit_tag': tag, 'ability_id': AB_TRANSFUSION,
                                'target': unit_target(patient)})
                continue
        if home is not None and energy >= 25:
            record = state['inject'].get(home['tag'])
            if record is None or (record['ok'] and now - record['t'] >= 29.0):
                if claim(ctx, tag):
                    state['inject'][home['tag']] = {'t': now, 'queen': tag, 'energy': energy, 'ok': False}
                    intents.append({'kind': 'cast', 'unit_tag': tag, 'ability_id': AB_INJECT,
                                    'target': unit_target(home)})
                continue
        enemies = [enemy for enemy in grid_near(ctx['enemy_grid'], 8.0, station, 14.0)
                   if not enemy['is_structure'] or STATIC_DEFENSE.get(enemy['unit_type'], False)]
        enemies = [enemy for enemy in enemies if dist2(enemy, queen) <= 196]
        if enemies:
            intents.extend(queen_fight(ctx, queen, enemies, assigned))
            continue
        role = roles.get(tag, 'defense')
        if (role == 'creep' and energy >= 25) or (role == 'inject' and energy >= 75):
            if creep_points is None:
                creep_points = creep_candidates(ctx, state)
            if creep_points and claim(ctx, tag):
                index = state['creep_idx'] % len(creep_points)
                state['creep_idx'] = (state['creep_idx'] + 1) % 1000
                pos = creep_points[index]
                creep_points = [point for point in creep_points if dist2(point, pos) >= 36]
                intents.append({'kind': 'cast', 'unit_tag': tag, 'ability_id': AB_TUMOR_QUEEN,
                                'target': point_target(ctx, pos)})
                continue
        if role == 'defense' and forward is not None:
            station = toward(forward, rally, 4.0)
        if dist2(queen, station) > 81:
            intents.extend(command(ctx, queen, 'move', point_target(ctx, station)))
    return result('SUCCESS', state, intents)


def creep_spread(obs, state):
    ctx = ctx_of(obs, state)
    intents = []
    info = map_info(ctx, state)
    records = state['tumors']
    now = ctx['now']
    for tumor in own_list(ctx, CREEPTUMORBURROWED):
        record = records.get(tumor['tag'])
        if record is None:
            records[tumor['tag']] = {'seen': now, 'tries': 0, 'next': now + 12.0}
            continue
        if record['tries'] >= 3 or now < record['next'] or tumor['tag'] in ctx['claimed']:
            continue
        vector = rotate(unit_vector(tumor, info['enemy']), ROTATIONS[[0, 1, 2][record['tries']]])
        pos = offset(tumor, vector, 8.0)
        record['tries'] += 1
        record['next'] = now + 4.0
        if dist(pos, info['start']) > 0.55 * info['map_dist']:
            record['tries'] = 3
            continue
        claim(ctx, tumor['tag'])
        intents.append({'kind': 'cast', 'unit_tag': tumor['tag'], 'ability_id': AB_TUMOR_SPREAD,
                        'target': point_target(ctx, pos)})
    return result('SUCCESS', state, intents)


# ================================================================ army doctrine
def set_mode(army, mode, now):
    army['mode'] = mode
    army['since'] = now


def wave_ready(ctx, state, units, our_power):
    army = state['army']
    now = ctx['now']
    supply = sum(SUPPLY.get(unit['unit_type'], 1) for unit in units)
    estimate = ctx['enemy_est']['power']
    # Plan C5: first wave at 26 army supply after 4:45 (18 vs a greedy enemy), forced at 6:00
    # with >= 20 supply whatever the intel; later waves 30 (50 after 10:00).
    if army['wave'] == 0:
        if now < 285:
            return False
        minimum = 18 if 'greedy' in state['intel'] else 26
    elif now >= 600:
        minimum = 50
    else:
        minimum = 30
    if army['retreats'] > 0:
        if now - army['last_retreat'] < 25:
            return False
        minimum = max(minimum, min(army['wave_supply'] * 1.2, 80.0))
    if ctx['supply_used'] >= 185 and supply >= 40:
        return True
    if army['wave'] == 0 and now >= 360 and supply >= 20:
        return True
    if now - army['since'] >= 150 and supply >= 50 and army['mode'] == 'gather':
        return True
    if supply < minimum:
        return False
    if enemy_lurker(state) and lair_ready(ctx) and not own_list(ctx, OVERSEER) and now - army['since'] < 40:
        return False
    return our_power >= 1.2 * estimate


def choose_attack_target(ctx, state, center):
    info = map_info(ctx, state)
    structures = state['enemy_structures']
    if structures:
        best = None
        best_d = 0.0
        for tag in structures:
            record = structures[tag]
            value = dist2(record, center)
            if best is None or value < best_d:
                best = record
                best_d = value
        state['hunt_target'] = None
        return {'x': best['x'], 'y': best['y'], 'kind': 'structure'}
    visited = state['visited']
    now = ctx['now']
    points = hunt_points(ctx, state, info)
    for entry in points:
        key = entry[0]
        point = entry[1]
        if key in visited:
            continue
        if hunt_point_seen(ctx, point):
            visited[key] = now
            continue
        # An unreachable point (blocked path) is given up after 45 s.
        current = state.get('hunt_target')
        if current is None or current['key'] != key:
            state['hunt_target'] = {'key': key, 'since': now}
        elif now - current['since'] >= 45.0:
            visited[key] = now
            state['hunt_target'] = None
            continue
        return {'x': point['x'], 'y': point['y'], 'kind': 'explore'}
    # Every hunt point was seen without finding a structure: sweep again, geysers included.
    visited.clear()
    state['hunt_target'] = None
    state['hunt_sweeps'] = min(state['hunt_sweeps'] + 1, 1000)
    site = points[0][1] if points else info['enemy']
    return {'x': site['x'], 'y': site['y'], 'kind': 'explore'}


def hunt_points(ctx, state, info):
    """C9: ordered [key, point] hunt list: exploration sites (enemy natural, main, then by
    distance to the enemy); after one empty sweep also every remembered geyser within 12 of
    a site, approached 2.5 toward the site (E9: an Extractor 8.5 from a site was never seen)."""
    sites = expansions_of(ctx)
    points = []
    geysers = state['geysers']
    with_geysers = state['hunt_sweeps'] >= 1
    for index in info['explore']:
        site = sites[index]
        points.append([str(index), {'x': site['x'], 'y': site['y']}])
        if not with_geysers:
            continue
        for tag in sorted(geysers.keys()):
            spot = geysers[tag]
            pos = {'x': spot[0], 'y': spot[1]}
            if dist2(pos, site) <= 144:
                points.append(['g' + str(tag), toward(pos, site, 2.5)])
    return points


def hunt_point_seen(ctx, point):
    """C9: a hunt point counts as seen when one of our units stands within 5 of it, or our
    townhall stands within 8 (our own base is in vision anyway)."""
    for hall in ctx['townhalls']:
        if dist2(hall, point) <= 64:
            return True
    for unit in grid_near(ctx['own_grid'], 8.0, point, 5.0):
        if not unit['is_structure']:
            return True
    return False


def assign_new_army_roles(ctx, state, units):
    roles = state['roles']
    since = state['rally_since']
    for unit in units:
        if unit['tag'] not in roles:
            roles[unit['tag']] = 'rally'
            since[unit['tag']] = ctx['now']


def launch_wave(ctx, state, units, rally):
    army = state['army']
    roles = state['roles']
    main = 0
    for unit in units:
        if roles.get(unit['tag']) in ('scout', 'raid'):
            continue
        if dist2(unit, rally) <= 900:
            roles[unit['tag']] = 'main'
            main += 1
        else:
            roles[unit['tag']] = 'reinforce'
        state['rally_since'].pop(unit['tag'], None)
    army['wave'] += 1
    army['wave_supply'] = sum(SUPPLY.get(unit['unit_type'], 1) for unit in units)
    army['wave_start_count'] = max(main, 1)
    army['gather_start'] = -1.0
    set_mode(army, 'attack', ctx['now'])


def return_to_rally(ctx, state, units):
    roles = state['roles']
    for unit in units:
        if roles.get(unit['tag']) in ('main', 'reinforce', 'raid', 'home'):
            roles[unit['tag']] = 'rally'
            state['rally_since'][unit['tag']] = ctx['now']


def assess_engagement(ctx, state, main, reinforce, center):
    local_enemy = [enemy for enemy in grid_near(ctx['enemy_grid'], 8.0, center, 14.0)
                   if (not enemy['is_structure'] and not WORKER_TYPES.get(enemy['unit_type'], False))
                   or (STATIC_DEFENSE.get(enemy['unit_type'], False) and enemy['build_progress'] >= 1.0)]
    local_ours = [unit for unit in main + reinforce if dist2(unit, center) <= 196]
    ours, theirs = matchup_power(local_ours, local_enemy, ctx['power_bonus'])
    return ours, theirs


def update_raid(ctx, state, units, target):
    roles = state['roles']
    halls = enemy_townhall_records(state)
    raid = [unit for unit in units if roles.get(unit['tag']) == 'raid']
    if ctx['supply_used'] < 160 or len(halls) < 2:
        for unit in raid:
            roles[unit['tag']] = 'reinforce'
        return None
    far = max(halls, key=lambda record: (dist2(record, target), record['x'], record['y']))
    supply = sum(SUPPLY.get(unit['unit_type'], 1) for unit in raid)
    if supply < 8:
        for unit in units:
            if supply >= 8:
                break
            if roles.get(unit['tag']) in ('rally', 'reinforce') and unit['unit_type'] in (ZERGLING, ROACH):
                roles[unit['tag']] = 'raid'
                supply += SUPPLY.get(unit['unit_type'], 1)
    return {'x': far['x'], 'y': far['y']}


def assign_home_defense(ctx, state, units):
    """While the army is away, detach the nearest capable units against a lasting home threat."""
    army = state['army']
    roles = state['roles']
    threat = ctx['threat']
    now = ctx['now']
    home = [unit for unit in units if roles.get(unit['tag']) == 'home']
    if not threat['units']:
        army['threat_start'] = -1.0
        if now - army['last_threat'] >= 4.0:
            for unit in home:
                roles[unit['tag']] = 'reinforce'
        return
    if army['threat_start'] < 0:
        army['threat_start'] = now
    if now - army['threat_start'] < 8.0:
        return
    center = threat['center']
    air = any(enemy['is_flying'] for enemy in threat['units'])
    defenders = [unit for unit in units if roles.get(unit['tag']) in ('rally', 'home')
                 and dist2(unit, center) <= 900] + [queen for queen in own_list(ctx, QUEEN) if dist2(queen, center) <= 400]
    ours, theirs = matchup_power(defenders, threat['units'], ctx['power_bonus'])
    if ours >= 1.5 * theirs:
        return
    candidates = [unit for unit in units if roles.get(unit['tag']) in ('main', 'reinforce')
                  and (not air or CAN_HIT_AIR.get(unit['unit_type'], False))]
    candidates.sort(key=lambda unit: (dist2(unit, center), unit['tag']))
    for unit in candidates:
        if ours >= 1.5 * theirs:
            break
        roles[unit['tag']] = 'home'
        ours += unit_power(unit, ctx['power_bonus'])


def defense_anchor(ctx, state, focus):
    """C4: our townhall nearest the threat; the rally when no townhall stands."""
    halls = ctx['townhalls']
    if not halls or focus is None:
        return rally_point(ctx, state)
    return min(halls, key=lambda hall: (dist2(hall, focus), hall['tag']))


def local_defenders(ctx, units, anchor):
    """C4: army within 30 of the anchor, queens within 15 and ready spines within 12."""
    found = [unit for unit in units if dist2(unit, anchor) <= 900]
    found.extend([queen for queen in own_list(ctx, QUEEN) if dist2(queen, anchor) <= 225])
    found.extend([spine for spine in ready_list(ctx, SPINECRAWLER) if dist2(spine, anchor) <= 144])
    return found


def threat_cluster(ctx, focus):
    """C4: the attacking force is the home threat plus every visible enemy combat unit
    within 14 of its centroid (the 22-radius threat alone saw only the leading units of the
    game 14 army and rated a 0.9 fight as 3.6)."""
    found = {}
    for enemy in ctx['threat']['units']:
        found[enemy['tag']] = enemy
    if focus is not None:
        for enemy in grid_near(ctx['enemy_grid'], 8.0, focus, 14.0):
            if enemy['is_structure'] or WORKER_TYPES.get(enemy['unit_type'], False):
                continue
            if POWER.get(enemy['unit_type'], 0.0) + AIR_ONLY_POWER.get(enemy['unit_type'], 0.0) <= 0:
                continue
            found[enemy['tag']] = enemy
    return [found[tag] for tag in sorted(found.keys())]


def assess_home_defense(ctx, state, units, plan):
    """C4: engage a home threat only with local power; otherwise hold at the threatened
    hatchery (E5: the parent fought a 1.5x army in the open and fed reinforcements).
    Hysteresis: hold on the first defend tick below 1.25, switch from engage to hold below
    1.0, leave hold at >= 1.4 (an even fight in the open lost the game 14 army in 15 s; at the
    hatchery queens, spines and reinforcements add to our side)."""
    army = state['army']
    threat = ctx['threat']
    focus = threat['ground_center'] if threat['ground_center'] is not None else threat['center']
    anchor = defense_anchor(ctx, state, focus)
    hold_point = toward(anchor, focus, 3.0) if focus is not None else anchor
    ours, theirs = matchup_power(local_defenders(ctx, units, anchor), threat_cluster(ctx, focus),
                                 ctx['power_bonus'])
    ratio = ours / theirs if theirs > 0 else 99.0
    hold = army.get('hold', False)
    if theirs < 4.0:
        hold = False
    elif army['since'] == ctx['now']:
        hold = ratio < 1.25
    elif hold and ratio >= 1.4:
        hold = False
    elif not hold and ratio < 1.0:
        hold = True
    army['hold'] = hold
    plan['hold'] = hold
    plan['hold_point'] = {'x': hold_point['x'], 'y': hold_point['y']}
    plan['defense_ratio'] = ratio
    if hold:
        # Linger at the hold point for 20 s after the threat flickers out of range, so the
        # army does not shuttle between the hatchery and the forward rally.
        army['hold_until'] = ctx['now'] + 20.0
        army['hold_point'] = {'x': hold_point['x'], 'y': hold_point['y']}


def army_strategy(obs, state):
    ctx = ctx_of(obs, state)
    army = state['army']
    roles = state['roles']
    now = ctx['now']
    units = [unit for unit in ctx['army'] if roles.get(unit['tag']) != 'scout']
    assign_new_army_roles(ctx, state, units)
    rally = rally_point(ctx, state)
    threat = ctx['threat']
    our_power = group_power(units, ctx['power_bonus'])
    if threat['units']:
        army['last_threat'] = now
    mode = army['mode']
    main = [unit for unit in units if roles.get(unit['tag']) == 'main']
    reinforce = [unit for unit in units if roles.get(unit['tag']) == 'reinforce']
    plan = {'mode': mode, 'rally': rally, 'target': None, 'center': None, 'raid_target': None,
            'threat_center': threat['center'], 'ground_threat_center': threat['ground_center'],
            'ratio': None}
    if mode in ('gather', 'retreat') and threat['power'] >= 1.5:
        set_mode(army, 'defend', now)
    elif mode == 'attack' and threat['power'] >= max(3.0, 0.35 * our_power):
        set_mode(army, 'defend', now)
        return_to_rally(ctx, state, units)
    elif mode == 'defend' and now - army['last_threat'] >= 4.0:
        set_mode(army, 'gather', now)
    mode = army['mode']
    if mode == 'retreat':
        center = centroid(main + reinforce)
        if center is None or dist2(center, rally) <= 144 or now - army['since'] >= 15.0:
            return_to_rally(ctx, state, units)
            set_mode(army, 'gather', now)
    elif mode == 'gather':
        if units and wave_ready(ctx, state, units, our_power):
            if army['gather_start'] < 0:
                army['gather_start'] = now
            near = len([unit for unit in units if dist2(unit, rally) <= 196])
            if near >= 0.7 * len(units) or now - army['gather_start'] >= 20.0:
                launch_wave(ctx, state, units, rally)
        else:
            army['gather_start'] = -1.0
    mode = army['mode']
    if mode == 'attack':
        main = [unit for unit in units if roles.get(unit['tag']) == 'main']
        reinforce = [unit for unit in units if roles.get(unit['tag']) == 'reinforce']
        if not main and reinforce:
            for unit in reinforce:
                roles[unit['tag']] = 'main'
            main = reinforce
            reinforce = []
        if not main:
            army['retreats'] += 1
            army['last_retreat'] = now
            return_to_rally(ctx, state, units)
            set_mode(army, 'gather', now)
        else:
            center = centroid(main)
            ours, theirs = assess_engagement(ctx, state, main, reinforce, center)
            ratio = ours / theirs if theirs > 0 else 99.0
            plan['ratio'] = ratio
            elapsed = now - army['since']
            lost = len(main) < 0.4 * army['wave_start_count']
            retreat = False
            if theirs >= 2.0 and ratio < 0.4:
                retreat = True
            elif theirs >= 2.0 and ratio < 0.6 and elapsed >= 6.0:
                retreat = True
            elif lost and theirs > 0 and theirs >= 0.8 * ours and elapsed >= 6.0:
                retreat = True
            if retreat and ctx['supply_used'] >= 190 and ratio >= 0.5:
                retreat = False
            if retreat:
                army['retreats'] += 1
                army['last_retreat'] = now
                set_mode(army, 'retreat', now)
            else:
                target = choose_attack_target(ctx, state, center)
                army['target'] = {'x': target['x'], 'y': target['y']}
                plan['target'] = target
                plan['center'] = center
                plan['raid_target'] = update_raid(ctx, state, units, target)
    if army['mode'] == 'attack':
        assign_home_defense(ctx, state, units)
    else:
        for unit in units:
            if roles.get(unit['tag']) == 'home':
                roles[unit['tag']] = 'rally'
    plan['hold'] = False
    plan['hold_point'] = None
    plan['linger'] = False
    if army['mode'] == 'defend' and threat['units']:
        assess_home_defense(ctx, state, units, plan)
    else:
        army['hold'] = False
        if army['mode'] == 'gather' and army.get('hold_until', -1.0) > now and army.get('hold_point') is not None:
            plan['linger'] = True
            plan['hold_point'] = army['hold_point']
        elif army.get('hold_until', -1.0) <= now:
            army['hold_point'] = None
    plan['mode'] = army['mode']
    if plan['center'] is None:
        plan['center'] = centroid([unit for unit in units if roles.get(unit['tag']) == 'main'])
    ctx['army_plan'] = plan
    ctx['army_units'] = units
    return result('SUCCESS', state, [])


# ================================================================ unit micro
def can_attack(attacker, enemy):
    utype = attacker['unit_type']
    if enemy['is_flying']:
        return CAN_HIT_AIR.get(utype, False)
    return utype in RANGE or utype == DRONE


def pick_target(ctx, unit, enemies, assigned):
    """Highest-priority enemy in weapon range, lowest health, skipping overkilled targets."""
    utype = unit['unit_type']
    best = None
    best_key = None
    for enemy in enemies:
        if not can_attack(unit, enemy):
            continue
        reach = (RANGE_AIR.get(utype, 0.0) if enemy['is_flying'] else RANGE.get(utype, 0.5))
        if utype == HYDRALISK and ctx['upgrades'].get(134):
            reach += 1.0
        reach += 1.0
        if dist2(unit, enemy) > reach * reach:
            continue
        hp = enemy['health'] + enemy['shield']
        if assigned.get(enemy['tag'], 0) >= 1.1 * hp:
            continue
        priority = TARGET_PRIORITY.get(enemy['unit_type'], 1)
        key = (-priority, hp, enemy['tag'])
        if best_key is None or key < best_key:
            best = enemy
            best_key = key
    return best


def attack_unit(ctx, unit, target, assigned):
    assigned[target['tag']] = assigned.get(target['tag'], 0) + DAMAGE.get(unit['unit_type'], 8)
    if not claim(ctx, unit['tag']):
        return []
    if has_order(unit, AB_ATTACK, unit_target(target), 0.0):
        return []
    return [{'kind': 'attack', 'unit_tag': unit['tag'], 'target': unit_target(target)}]


def check_stuck(ctx, state, unit, dest):
    """True when a unit with no enemies nearby has not moved 1.5 in 8 s away from its goal."""
    records = state['stuck']
    record = records.get(unit['tag'])
    now = ctx['now']
    if record is None:
        records[unit['tag']] = [unit['x'], unit['y'], now]
        return False
    dx = unit['x'] - record[0]
    dy = unit['y'] - record[1]
    if dx * dx + dy * dy > 2.25:
        records[unit['tag']] = [unit['x'], unit['y'], now]
        return False
    if now - record[2] >= 8.0 and dist2(unit, dest) > 64:
        records[unit['tag']] = [unit['x'], unit['y'], now]
        return True
    return False


def fight(ctx, state, unit, dest, assigned, rally, track_stuck):
    enemies = grid_near(ctx['enemy_grid'], 8.0, unit, 10.0)
    if unit['unit_type'] == ZERGLING and ctx['have_roach']:
        for enemy in enemies:
            if enemy['unit_type'] in (BANELING, 115) and dist2(enemy, unit) <= 16:
                return command(ctx, unit, 'move', point_target(ctx, rally))
    target = pick_target(ctx, unit, enemies, assigned)
    if target is not None:
        state['stuck'].pop(unit['tag'], None)
        return attack_unit(ctx, unit, target, assigned)
    hittable = [enemy for enemy in enemies if can_attack(unit, enemy)]
    if hittable:
        state['stuck'].pop(unit['tag'], None)
        closest = nearest(hittable, unit)
        return command(ctx, unit, 'attack', point_target(ctx, closest))
    attackers = [enemy for enemy in enemies if enemy['is_flying'] and POWER.get(enemy['unit_type'], 0) > 0
                 and dist2(enemy, unit) <= 49]
    if attackers:
        # Cannot shoot back: step away from the air attackers toward anti-air support.
        if dist2(unit, rally) > 36:
            return command(ctx, unit, 'move', point_target(ctx, rally))
        return command(ctx, unit, 'move', point_target(ctx, toward(unit, centroid(attackers), -6.0)))
    goal = point_target(ctx, dest)
    if track_stuck and check_stuck(ctx, state, unit, dest):
        if claim(ctx, unit['tag']):
            return [{'kind': 'attack', 'unit_tag': unit['tag'], 'target': goal}]
        return []
    return command(ctx, unit, 'attack', goal)


def hold_position(ctx, state, unit, hold_point, assigned):
    """C4 hold: outside 10 of the hold point MOVE there (no fighting on the way); inside,
    focus enemies within 11 of the hold point, otherwise stand on it."""
    goal = point_target(ctx, hold_point)
    if dist2(unit, hold_point) > 100:
        return command(ctx, unit, 'move', goal)
    enemies = [enemy for enemy in grid_near(ctx['enemy_grid'], 8.0, hold_point, 11.0)
               if not enemy['is_structure'] or STATIC_DEFENSE.get(enemy['unit_type'], False)]
    target = pick_target(ctx, unit, enemies, assigned)
    if target is not None:
        return attack_unit(ctx, unit, target, assigned)
    hittable = [enemy for enemy in enemies if can_attack(unit, enemy)]
    if hittable:
        return command(ctx, unit, 'attack', point_target(ctx, nearest(hittable, unit)))
    if dist2(unit, hold_point) > 9:
        return command(ctx, unit, 'attack', goal)
    claim(ctx, unit['tag'])
    return []


def cohesion_wait(ctx, unit, center, target, main_count):
    """C8: a main unit with no enemy within 10 that is > 8 closer to the target than the
    main centroid waits for the group (E8: lings ran into 20 roaches alone)."""
    if center is None or target is None or main_count < 4:
        return False
    if grid_near(ctx['enemy_grid'], 8.0, unit, 10.0):
        return False
    return dist(center, target) - dist(unit, target) > 8.0


def army_control(obs, state):
    ctx = ctx_of(obs, state)
    plan = ctx.get('army_plan')
    if plan is None:
        return result('SUCCESS', state, [])
    intents = []
    roles = state['roles']
    units = ctx['army_units']
    rally = plan['rally']
    mode = plan['mode']
    now = ctx['now']
    assigned = {}
    if mode == 'attack':
        waiting = [unit for unit in units if roles.get(unit['tag']) == 'rally']
        oldest = min([state['rally_since'].get(unit['tag'], now) for unit in waiting], default=now)
        if len(waiting) >= 4 or (waiting and now - oldest >= 15.0):
            for unit in waiting:
                roles[unit['tag']] = 'reinforce'
                state['rally_since'].pop(unit['tag'], None)
    center = plan['center']
    main_count = len([unit for unit in units if roles.get(unit['tag']) == 'main'])
    for unit in units:
        tag = unit['tag']
        if tag in ctx['claimed'] or is_casting(unit):
            continue
        role = roles.get(tag, 'rally')
        if role == 'scout':
            continue
        # Units that cannot shoot air answer only ground threats; otherwise they hold the rally.
        threat_center = plan['threat_center'] if CAN_HIT_AIR.get(unit['unit_type'], False) else plan['ground_threat_center']
        if mode == 'defend' and threat_center is not None and plan.get('hold'):
            intents.extend(hold_position(ctx, state, unit, plan['hold_point'], assigned))
        elif mode == 'defend' and threat_center is not None:
            intents.extend(fight(ctx, state, unit, threat_center, assigned, rally, False))
        elif mode == 'defend':
            intents.extend(fight(ctx, state, unit, rally, assigned, rally, False))
        elif role == 'home':
            goal = threat_center if threat_center is not None else rally
            intents.extend(fight(ctx, state, unit, goal, assigned, rally, False))
        elif mode == 'retreat' and role in ('main', 'reinforce', 'raid'):
            intents.extend(command(ctx, unit, 'move', point_target(ctx, rally)))
        elif mode == 'attack' and role == 'main' and plan['target'] is not None:
            if cohesion_wait(ctx, unit, center, plan['target'], main_count):
                intents.extend(command(ctx, unit, 'move', point_target(ctx, center)))
            else:
                intents.extend(fight(ctx, state, unit, plan['target'], assigned, rally, True))
        elif mode == 'attack' and role == 'raid' and plan['raid_target'] is not None:
            intents.extend(fight(ctx, state, unit, plan['raid_target'], assigned, rally, True))
        elif mode == 'attack' and role == 'reinforce' and center is not None:
            if dist2(unit, center) <= 144:
                roles[tag] = 'main'
                dest = plan['target'] if plan['target'] is not None else center
                intents.extend(fight(ctx, state, unit, dest, assigned, rally, True))
            else:
                intents.extend(fight(ctx, state, unit, center, assigned, rally, True))
        elif plan.get('linger') and role in ('rally', 'main', 'reinforce'):
            intents.extend(hold_position(ctx, state, unit, plan['hold_point'], assigned))
        else:
            if threat_center is not None and ctx['threat']['units']:
                intents.extend(fight(ctx, state, unit, threat_center, assigned, rally, False))
            elif grid_near(ctx['enemy_grid'], 8.0, unit, 10.0):
                intents.extend(fight(ctx, state, unit, rally, assigned, rally, False))
            elif dist2(unit, rally) > 49:
                intents.extend(command(ctx, unit, 'attack', point_target(ctx, rally)))
            else:
                claim(ctx, tag)
    return result('SUCCESS', state, intents)


def bile_target(ctx, state, ravager, chosen):
    best = None
    best_score = 0.0
    memory = state['enemy_army']
    for enemy in grid_near(ctx['enemy_grid'], 8.0, ravager, 9.5):
        if enemy['is_flying']:
            continue
        if any(dist2(enemy, pos) <= 2.25 for pos in chosen):
            continue
        utype = enemy['unit_type']
        if utype == 503:
            # C7: a detected burrowed lurker cannot dodge and out-ranges roaches.
            score = 110.0
        elif STATIC_DEFENSE.get(utype, False):
            score = 100.0
        elif enemy['is_structure']:
            score = 5.0
        else:
            cluster = len([other for other in grid_near(ctx['enemy_grid'], 8.0, enemy, 2.0)
                           if not other['is_structure'] and not other['is_flying']])
            record = memory.get(enemy['tag'])
            still = record is not None and record['moved'] < 1.0
            score = (10.0 if still else 2.0) * cluster
            if not still and cluster < 3:
                score = 0.0
        if score > best_score:
            best = enemy
            best_score = score
    if best_score < 5.0:
        return None
    return best


def ravager_abilities(obs, state):
    ctx = ctx_of(obs, state)
    intents = []
    chosen = []
    now = ctx['now']
    for ravager in ready_list(ctx, RAVAGER):
        tag = ravager['tag']
        if tag in ctx['claimed'] or now - state['bile'].get(tag, -99.0) < 7.5:
            continue
        target = bile_target(ctx, state, ravager, chosen)
        if target is None:
            continue
        claim(ctx, tag)
        chosen.append(target)
        state['bile'][tag] = now
        intents.append({'kind': 'cast', 'unit_tag': tag, 'ability_id': AB_BILE,
                        'target': point_target(ctx, target)})
    return result('SUCCESS', state, intents)


# ================================================================ scouting and support units
def scout_route(ctx, state, variant):
    info = map_info(ctx, state)
    sites = expansions_of(ctx)
    if variant == 0:
        points = [info['enemy_nat_site'], info['enemy'], info['enemy_watch']]
    else:
        points = []
        for index in info['explore'][2:5]:
            points.append({'x': sites[index]['x'], 'y': sites[index]['y']})
        points.append(info['enemy_watch'])
    return [{'x': point['x'], 'y': point['y']} for point in points]


def scouting(obs, state):
    ctx = ctx_of(obs, state)
    intents = []
    scouts = state['scouts']
    roles = state['roles']
    now = ctx['now']
    lings = ready_list(ctx, ZERGLING)
    if not scouts and lings:
        first = now < 240 and state['last_scout'] < 0
        due = now - state['last_scout'] >= 75.0
        if first or due:
            candidates = [ling for ling in lings if roles.get(ling['tag']) in (None, 'rally')
                          and ling['tag'] not in ctx['claimed']]
            count = 2 if first else 1
            for variant, ling in enumerate(candidates[:count]):
                scouts[ling['tag']] = {'route': scout_route(ctx, state, variant), 'i': 0}
                roles[ling['tag']] = 'scout'
                state['last_scout'] = now
    elif not scouts and ling_count(ctx) == 0 and now >= 360 and now - state['last_scout'] >= 90.0:
        state['want_scout_ling'] = True
        state['last_scout'] = now - 60.0
    for tag in list(scouts.keys()):
        ling = ctx['own'].get(tag)
        if ling is None:
            continue
        record = scouts[tag]
        route = record['route']
        if record['i'] < len(route) and dist2(ling, route[record['i']]) <= 16:
            record['i'] += 1
        if record['i'] >= len(route):
            if now - state['last_scout'] >= 75.0:
                record['route'] = scout_route(ctx, state, 0)
                record['i'] = 0
                state['last_scout'] = now
            else:
                claim(ctx, tag)
                continue
        intents.extend(command(ctx, ling, 'move', point_target(ctx, route[min(record['i'], len(route) - 1)])))
    return result('SUCCESS', state, intents)


def overlord_spots(ctx, state):
    info = map_info(ctx, state)
    sites = expansions_of(ctx)
    spots = [info['enemy_watch'], info['nat_front']]
    order = sorted(range(len(sites)), key=lambda index: (dist2(sites[index], info['start']), index))
    for index in order[2:6]:
        spots.append({'x': sites[index]['x'], 'y': sites[index]['y']})
    spots.append(toward(info['nat_site'], info['center'], 20.0))
    return spots


def recent_anti_air(state):
    """C9: anti-air remembered from the last 90 s, or a remembered Spore Crawler."""
    for record in state['enemy_army'].values():
        if ANTI_AIR.get(record['type'], False):
            return True
    for record in state['enemy_structures'].values():
        if record['type'] == SPORECRAWLER:
            return True
    return False


def overlord_control(obs, state):
    ctx = ctx_of(obs, state)
    intents = []
    info = map_info(ctx, state)
    assignments = state['ovi_spot']
    spots = overlord_spots(ctx, state)
    hall = main_townhall(ctx, state)
    base = hall if hall is not None else info['start']
    home = offset(base, [-info['away'][0], -info['away'][1]], 4.0)
    air = enemy_air(state)
    # C9: in the end game without recent enemy anti-air, spare overlords cover every
    # exploration site (fixed order appended after the regular spots so assigned indices stay
    # stable). The permanent air flag is not used here: game 06's enemy had a dead Spire.
    base_count = len(spots)
    net = state['phase'] == 'end_game' and not recent_anti_air(state)
    if net:
        sites = expansions_of(ctx)
        for index in info['explore']:
            spots.append({'x': sites[index]['x'], 'y': sites[index]['y']})
    taken = {}
    for tag in assignments:
        if 0 <= assignments[tag] < len(spots):
            taken[assignments[tag]] = True
    overlords = sorted(ready_list(ctx, OVERLORD), key=lambda unit: unit['tag'])
    for overlord in overlords:
        tag = overlord['tag']
        if tag in ctx['claimed']:
            continue
        spot_index = assignments.get(tag)
        if spot_index is not None and spot_index >= len(spots):
            # The net was switched off (enemy air): back to the free pool.
            spot_index = -1
            assignments[tag] = -1
        if spot_index == -1 and net:
            spot_index = None
        if spot_index is None:
            spot_index = -1
            for index in range(len(spots)):
                if index not in taken:
                    spot_index = index
                    taken[index] = True
                    break
            assignments[tag] = spot_index
        if overlord['health'] < overlord['health_max'] and spot_index >= 0:
            assignments[tag] = -2
            spot_index = -2
        if air and spot_index not in (1, -1) and not (net and spot_index >= base_count):
            spot_index = -2
        if spot_index >= 0:
            goal = spots[spot_index]
        elif spot_index == -2:
            goal = home
        else:
            continue
        if dist2(overlord, goal) > 9:
            intents.extend(command(ctx, overlord, 'move', point_target(ctx, goal)))
    return result('SUCCESS', state, intents)


def overseer_army_goal(plan, rally):
    """C7: detection at the front: 2 ahead of the main centroid toward the target when
    attacking (burrowed lurkers sit 8-9 ahead of our front), the hold point when holding,
    between threat and rally when defending, else the rally."""
    if plan['mode'] == 'attack' and plan['center'] is not None:
        if plan['target'] is not None:
            return toward(plan['center'], plan['target'], 2.0)
        return plan['center']
    if plan['mode'] == 'defend':
        if plan.get('hold') and plan.get('hold_point') is not None:
            return plan['hold_point']
        if plan['threat_center'] is not None:
            return toward(plan['threat_center'], rally, 3.0)
    return rally


def overseer_control(obs, state):
    ctx = ctx_of(obs, state)
    intents = []
    plan = ctx.get('army_plan')
    info = map_info(ctx, state)
    overseers = sorted(ready_list(ctx, OVERSEER), key=lambda unit: unit['tag'])
    if not overseers or plan is None:
        return result('SUCCESS', state, intents)
    rally = plan['rally']
    army_slots = 2 if enemy_lurker(state) else 1
    for index, overseer in enumerate(overseers):
        if overseer['tag'] in ctx['claimed']:
            continue
        danger = [enemy for enemy in grid_near(ctx['enemy_grid'], 8.0, overseer, 8.0)
                  if ANTI_AIR.get(enemy['unit_type'], False)]
        if danger and health_fraction(overseer) < 0.6:
            intents.extend(command(ctx, overseer, 'move', point_target(ctx, rally)))
            continue
        if index < army_slots or state['phase'] not in ('late_game', 'end_game'):
            goal = overseer_army_goal(plan, rally)
        else:
            sites = expansions_of(ctx)
            goal = info['nat_site']
            for site_index in info['explore']:
                if str(site_index) not in state['visited']:
                    goal = sites[site_index]
                    if dist2(overseer, goal) <= 36:
                        state['visited'][str(site_index)] = ctx['now']
                        continue
                    break
        if dist2(overseer, goal) > 9:
            intents.extend(command(ctx, overseer, 'move', point_target(ctx, goal)))
    return result('SUCCESS', state, intents)


CONDITIONS = {'opening_active': opening_active, 'opening_complete': opening_complete}
ACTIONS = {'update_world': update_world, 'worker_defense': worker_defense,
           'economy_recovery': economy_recovery,
           'opening_build_order': opening_build_order, 'emergency_defense': emergency_defense,
           'supply_production': supply_production, 'queen_production': queen_production,
           'expansion_construction': expansion_construction, 'tech_construction': tech_construction,
           'research_upgrades': research_upgrades, 'unit_morphs': unit_morphs,
           'larva_production': larva_production, 'worker_management': worker_management,
           'queen_control': queen_control, 'creep_spread': creep_spread, 'army_strategy': army_strategy,
           'ravager_abilities': ravager_abilities, 'scouting': scouting, 'army_control': army_control,
           'overlord_control': overlord_control, 'overseer_control': overseer_control}
