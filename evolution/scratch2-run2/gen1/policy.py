"""scratch2-run2-gen1 (edited from scratch1-run2-gen8).

scratch2 changes (plan.json C1-C8), everything else is the gen8 parent:
C1 persistent enemy-army memory: records live 240 s, are marked stale (not deleted) when our
   units pass their last position, and are removed as kills only when they vanish damaged next
   to our fighters; kills of the last 60 s are kept for the counterattack trigger.
C2 attack doctrine: no forced 6:00 wave in defensive posture; waves from a counterattack window,
   maxed supply, real superiority, stall-break or a 15:00 fallback.
C3 gas float without deadlock (resume when minerals >= gas, below 150 gas or after 60 s).
C4 pre-emptive spores at 7:00, more spores against air, one-time overseer spire scout.
C5 Hydra Den at Lair completion and Lurker Den at Den completion; 40% lurkers on defense.
C6 drone evacuation from overrun bases to the safest base.
C7 opening third overlord before the 19th drone.
C8 baneling defense: 3 natural spines, defend point next to the hall.

gen8 change (gen8 plan.json C1), everything else is the gen5 parent:
C1 live-extractor accounting: an extractor counts toward the extractor target, the float and
   pressure clamps, the drone target and the mineral-drone estimate only while it is under
   construction or still holds vespene. Mined-out geysers are therefore replaced on free
   geysers of newer ready bases (parent games 07/15/23: first extractor mined out at
   17:38-19:12, live extractors 10 -> 2 while 7-10 halls stood next to 11-15 free geysers).
   Before any extractor is mined out every count equals the parent's, so the parent's
   behaviour (and its deterministic game trajectory) is unchanged until then.

gen5 description: hatchery-first opening into a two-then-three base
roach/ravager wave (forced by 6:00), then roach/ravager/hydra/lurker macro with queens,
injects, creep, scouting memory, assessed attack waves and end-game base hunting.
Against a remembered enemy army that outweighs ours a defensive posture holds the forward
hatchery with burrowed lurkers, spines and extra queens; lost fights are not fed.

gen5 changes (plan.json C1-C7): economy-first larva allocation (hard floor, drone
schedule, soft floor), a build-mode spending gate while drones trail the schedule,
demand-based gas with a float hysteresis, a roach-first answer to scouted early roaches /
banelings, incoming-army detection in our half of the map, and relaxed late-tech gates.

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
LURKERMPEGG = 501
LURKERMP = 502
LURKERMPBURROWED = 503
LURKERDENMP = 504
EXTRACTORRICH = 1995

# Parent metadata (104, 105, 106, 89) retained first; further produced types follow.
UNIT_TYPES = [104, 105, 106, 89, 86, 100, 101, 88, 126, 110, 688, 107, 97, 90, 91, 94, 98, 99, 129,
              502, 504]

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
AB_MORPH_LURKER = 2332
AB_BURROW_LURKER = 2108
AB_UNBURROW_LURKER = 2110
CAST_ABILITIES = {251: True, 1664: True, 1694: True, 1733: True, 2338: True, 2108: True, 2110: True}

# Larva train abilities (orders on EGG units) by produced unit type.
TRAIN_ABILITY = {104: 1342, 105: 1343, 106: 1344, 107: 1345, 110: 1351}
# Drone build abilities by structure type, and the reverse map.
BUILD_ABILITY = {86: 1152, 88: 1154, 89: 1155, 90: 1156, 91: 1157, 94: 1160, 97: 1165, 98: 1166, 99: 1167,
                 504: 1163}
BUILD_ABILITY_TYPE = {1152: 86, 1154: 88, 1155: 89, 1156: 90, 1157: 91, 1160: 94, 1165: 97, 1166: 98, 1167: 99,
                      1163: 504}

# [minerals, vespene, supply] used for the policy's own budget (adapter re-checks resources).
COST = {104: [50, 0, 1], 105: [50, 0, 1], 106: [100, 0, 0], 107: [100, 50, 2], 110: [75, 25, 2],
        126: [150, 0, 2], 86: [300, 0, 0], 88: [25, 0, 0], 89: [200, 0, 0], 90: [75, 0, 0],
        91: [100, 100, 0], 94: [100, 100, 0], 97: [150, 0, 0], 98: [100, 0, 0], 99: [75, 0, 0],
        100: [150, 100, 0], 101: [200, 150, 0], 688: [25, 75, 1], 129: [50, 50, 0],
        502: [50, 100, 1], 504: [100, 150, 0]}

TOWNHALL_TYPES = [86, 100, 101]
ARMY_TYPES = {105: True, 9: True, 110: True, 688: True, 107: True, 108: True, 502: True, 503: True,
              111: True, 109: True, 112: True, 114: True}
LURKER_TYPES = {502: True, 503: True}
WORKER_TYPES = {104: True, 45: True, 84: True}
NEVER_TARGET = {151: True, 103: True, 8: True, 113: True, 687: True, 128: True, 501: True}
STATIC_DEFENSE = {98: True, 99: True, 139: True, 140: True}
TUMOR_TYPES = [87, 137, 138]
GEYSER_TYPES = {342: True, 343: True, 344: True, 608: True, 880: True, 881: True}  # every *GEYSER UnitTypeId in ids.json

# Supply per unit (zergling = half of the 1-supply pair).
SUPPLY = {104: 1, 105: 0.5, 9: 0.5, 110: 2, 688: 3, 107: 2, 108: 2, 126: 2, 502: 3, 503: 3,
          111: 2, 109: 6, 112: 2, 114: 4, 494: 3, 499: 3, 118: 2, 117: 2, 119: 0.5, 115: 0.5}

# Combat power per unit at full health (Zerg mirror table, calibration needed).
# Lurkers: 4.5 burrowed, 2.0 while unburrowed (cannot attack while moving).
POWER = {105: 0.55, 119: 0.55, 9: 1.0, 115: 1.0, 110: 2.0, 118: 2.0, 688: 3.0, 107: 2.2, 117: 2.2,
         126: 2.0, 125: 2.0, 108: 2.4, 112: 0.0, 502: 2.0, 503: 4.5, 111: 2.0, 127: 2.0, 109: 7.0,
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
# Change C1: hard army floor (army supply that always precedes extra drones), capped by
# HARD_FLOOR_DRONE_SHARE x drones so a damaged economy rebuilds; and the drone schedule
# (minimum drones by game second) that precedes the soft floor while no threat is present.
HARD_FLOOR = [[0, 0], [240, 0], [270, 2], [300, 6], [360, 12], [420, 20], [480, 30], [540, 40],
              [600, 52], [720, 70], [900, 90], [1200, 110]]
HARD_FLOOR_DRONE_SHARE = 0.6
HARD_ESTIMATE_DRONE_SHARE = 0.75
ECON_MIN = [[0, 0], [180, 22], [240, 32], [300, 41], [360, 48], [420, 55], [480, 61], [540, 66]]
# Change C1: the remembered-enemy term of the soft floor is bounded by this x drones (was 1.2).
ESTIMATE_DRONE_SHARE = 1.0
# Change C1: the economy_recovery leaf drones ahead of every reservation below this count.
RECOVERY_DRONES = 20
# Change C2: deferrable structures in build mode need this many spare minerals beyond cost,
# and research needs RESEARCH_SURPLUS spare minerals.
BUILD_MODE_SURPLUS = 150
RESEARCH_SURPLUS = 100
# Change C3: gas float hysteresis (stop mining gas at >= GAS_OFF_AT with gas >= minerals +
# GAS_OFF_MARGIN; resume below GAS_ON_BELOW).
GAS_OFF_AT = 300
GAS_OFF_MARGIN = 200
GAS_ON_BELOW = 150
# Change C5: remembered enemy army in our half counts as incoming for this many seconds,
# from this much supply.
INCOMING_SECONDS = 15.0
INCOMING_SUPPLY = 6.0

# Scratch II C1: enemy army records persist this long without being seen; kills are summed over
# KILL_WINDOW seconds. A record that vanishes within KILL_SEEN seconds of its last sighting at
# <= KILL_HP (or <= KILL_HP_NEAR next to our fighters within KILL_NEAR) is counted as killed.
ENEMY_MEMORY_SECONDS = 240.0
KILL_WINDOW = 60.0
KILL_SEEN = 1.5
KILL_HP = 0.4
KILL_HP_NEAR = 0.75
KILL_NEAR = 8.0
# Own unit types that count as "fighters" for kill confirmation (army, queens, static defense).
FIGHTER_TYPES = {105: True, 9: True, 110: True, 688: True, 107: True, 502: True, 503: True,
                 126: True, 98: True, 99: True}
# Scratch II C2: counterattack window and late attack fallback.
COUNTER_KILL_SUPPLY = 16.0
COUNTER_MIN_SUPPLY = 24.0
COUNTER_POWER_SHARE = 0.7
COUNTER_CLEAR_SECONDS = 3.0
LATE_ATTACK_SECONDS = 900.0
LATE_ATTACK_SUPPLY = 150
LATE_ATTACK_POWER_SHARE = 0.6
# Scratch II C3: gas float hysteresis without deadlock.
GAS_OFF_AT_LAIR = 500
GAS_OFF_MAX_SECONDS = 60.0
GAS_ON_MIN_SECONDS = 20.0
# Scratch II C4: pre-emptive spores and the air types that justify a second spore per base.
SPORE_PREEMPT_SECONDS = 420.0
SPORE_PREEMPT_HARVESTERS = 8
SPORE_SECOND_HARVESTERS = 12
AIR_ATTACKERS = {108: True, 112: True, 114: True}
SPIRE_TYPES = {92: True, 102: True}
SPIRE_SCOUT_FROM = 330.0
SPIRE_SCOUT_UNTIL = 600.0
# Scratch II C5: lurker share in defensive posture without enemy air.
LURKER_SHARE_DEFENSIVE = 0.40
# Scratch II C6: drone evacuation from overrun bases.
EVAC_ENEMY_SUPPLY = 8.0
EVAC_RADIUS = 14.0
EVAC_DRONE_RADIUS = 12.0
EVAC_DEFENSE_SHARE = 0.7
EVAC_SAFE_DISTANCE = 30.0
EVAC_SECONDS = 20.0

# Ordered hatchery-first opening (B1-B14 of plan.json): 13 overlord, 16 hatch, 17 pool, 17 gas,
# 18 overlord (scratch2 C7: before the 19th drone, so it is done before the 20-supply cap),
# 19 drone, queen + 4 lings at pool completion, queen at the natural.
OPENING = [['B1', 'drones', 13], ['B2', 'overlords', 2], ['B3', 'drones', 16], ['B4', 'natural', 2],
           ['B5', 'drones', 17], ['B6', 'pool', 1], ['B7', 'drones', 17], ['B8', 'extractor', 1],
           ['B9', 'drones', 18], ['B10', 'overlords', 3], ['B11', 'drones', 19], ['B12', 'queen', 1],
           ['B13', 'lings', 4], ['B14', 'queen', 2]]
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
            [62, 1223, [100, 101], 100, 100, ['late', 'rich_gas']],
            [293, 3709, [504], 150, 150, ['hive']],
            [127, 3710, [504], 150, 150, ['hive']]]

# Unit vectors for rotating placements / creep candidates: 0, +-45, +-90, +-135, 180 degrees.
ROTATIONS = [[1.0, 0.0], [0.7071, 0.7071], [0.7071, -0.7071], [0.0, 1.0], [0.0, -1.0],
             [-0.7071, 0.7071], [-0.7071, -0.7071], [-1.0, 0.0]]
# Base offsets for tech structures away from the main mineral line: [rotation index, distance].
TECH_SPOT = {89: [0, 6.0], 97: [1, 7.0], 90: [2, 7.0], 91: [3, 8.0], 94: [4, 8.0], 86: [0, 11.0],
             504: [5, 8.0]}
# Lurker morph target: share of roach-line + hydra-line army supply, and hard cap (change C4).
LURKER_SHARE = 0.30
LURKER_SHARE_AIR = 0.10
MAX_LURKERS = 16


# ================================================================ generic helpers
def initial_state():
    return {'phase': 'opening', 'opening_done': False, 'opening_step': '', 'map_info': None,
            'roles': {}, 'rally_since': {}, 'queen_home': {}, 'inject': {}, 'tumors': {},
            'bile': {}, 'transfuse': {}, 'stuck': {}, 'ovi_spot': {}, 'scouts': {}, 'pulled': {},
            'premove': None, 'enemy_structures': {}, 'enemy_army': {}, 'intel': {},
            'cooldowns': {}, 'place_try': {}, 'visited': {}, 'blocked_sites': {}, 'site_fail': {},
            'pressure_until': -1.0, 'last_scout': -999.0, 'want_scout_ling': False, 'creep_idx': 0,
            'last_transfer': -99.0, 'nat_checked': -1.0,
            'posture': 'normal', 'posture_since': 0.0, 'posture_good_since': -1.0, 'hopeless': False,
            'hopeless_since': -99.0,
            'lurk': {}, 'lurker_morph': {}, 'lurker_fail': 0, 'lurker_off_until': -1.0,
            'gas_off': False, 'gas_off_since': -1.0, 'gas_on_since': -99.0,
            'kills': [], 'evac': {}, 'danger_halls': {}, 'spire_scout': None,
            'army': {'mode': 'gather', 'since': 0.0, 'wave': 0, 'gather_start': -1.0,
                     'wave_supply': 0.0, 'last_retreat': -999.0, 'wave_start_count': 0,
                     'last_threat': -999.0, 'threat_start': -1.0, 'target': None, 'retreats': 0,
                     'reason': '', 'counter': False}}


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
    # Scratch II C6: the persistent danger-hall table (same dict object as the state entry).
    ctx['danger'] = state['danger_halls']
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


def extractor_has_gas(unit):
    """Change C1: an own extractor still supplies gas while under construction or while its
    geyser holds vespene (vespene_contents is observed on own extractors)."""
    return unit['build_progress'] < 1.0 or unit['vespene_contents'] > 0


def live_extractor_count(ctx):
    """Change C1: extractors (normal and rich) that can still supply gas, plus drones holding
    the extractor build order (1154). Equals structure_count(ctx, EXTRACTOR) until a geyser is
    mined out; a mined-out extractor no longer satisfies the extractor target."""
    count = ctx['orders'].get(BUILD_ABILITY[EXTRACTOR], 0)
    for unit in own_list(ctx, EXTRACTOR) + own_list(ctx, EXTRACTORRICH):
        if extractor_has_gas(unit):
            count += 1
    return count


def ready_live_extractor_count(ctx):
    """Change C1: completed extractors (normal and rich) with vespene left, i.e. the gas-drone
    slots that really exist (3 drones each)."""
    count = 0
    for unit in own_list(ctx, EXTRACTOR) + own_list(ctx, EXTRACTORRICH):
        if unit['build_progress'] >= 1.0 and unit['vespene_contents'] > 0:
            count += 1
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
    total += 3 * len(own_list(ctx, LURKERMPEGG))
    total += ctx['orders'].get(TRAIN_ABILITY[ZERGLING], 0) * 1.0
    total += ctx['orders'].get(TRAIN_ABILITY[ROACH], 0) * 2.0
    total += ctx['orders'].get(TRAIN_ABILITY[HYDRALISK], 0) * 2.0
    return total


def can_pay(ctx, cost):
    """Budget check; a resource only blocks when the item costs it, so gas over-reserved by
    tech/research can no longer stop mineral-only drones, lings or overlords."""
    budget = ctx['budget']
    if cost[0] > 0 and budget['m'] < cost[0]:
        return False
    if cost[1] > 0 and budget['g'] < cost[1]:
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
    elif state['posture'] == 'defensive':
        # Defensive posture (change C6): hold on creep in front of the forward hatchery,
        # next to its spines and queens, instead of 8 out in the open.
        rally = toward(hall, info['center'], 4.5)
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
                                 'hp': health_fraction(unit), 'moved': moved, 'flying': unit['is_flying'],
                                 'stale': False}
    own_grid = ctx['own_grid']
    visible = ctx['enemy_tags']
    for tag in list(structures.keys()):
        if tag in visible:
            continue
        record = structures[tag]
        if grid_near(own_grid, 8.0, record, 6.0):
            structures.pop(tag)
    kills = state['kills']
    for tag in list(army.keys()):
        if tag in visible:
            continue
        record = army[tag]
        age = now - record['seen']
        if age > ENEMY_MEMORY_SECONDS:
            # Scratch II C1: unseen for 240 s; the record can no longer be trusted (was 90 s).
            army.pop(tag)
        elif age <= KILL_SEEN and not record['stale'] and enemy_record_killed(ctx, record):
            army.pop(tag)
            kills.append([now, SUPPLY.get(record['type'], 1)])
        elif not record['stale'] and grid_near(own_grid, 8.0, record, 4.5):
            # Scratch II C1: our unit stands where it was and it is gone: it moved, not died. It
            # still counts toward the estimate but no longer marks an approach path.
            record['stale'] = True
    # Kill records older than the counterattack window are never read again.
    fresh_kills = [entry for entry in kills if now - entry[0] <= KILL_WINDOW]
    if len(fresh_kills) != len(kills):
        state['kills'] = fresh_kills


def enemy_record_killed(ctx, record):
    """Scratch II C1 kill confirmation for an enemy army unit that just left vision: at <= 40% hp,
    or at <= 75% hp with one of our fighters (army, queen, spine, spore) within 8."""
    if record['hp'] <= KILL_HP:
        return True
    if record['hp'] > KILL_HP_NEAR:
        return False
    for unit in grid_near(ctx['own_grid'], 8.0, record, KILL_NEAR):
        if FIGHTER_TYPES.get(unit['unit_type'], False):
            return True
    return False


def recent_kill_supply(ctx, state):
    """Enemy army supply confirmed killed in the last KILL_WINDOW seconds (scratch2 C1/C2)."""
    now = ctx['now']
    return sum(entry[1] for entry in state['kills'] if now - entry[0] <= KILL_WINDOW)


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
        elif unit['unit_type'] in (ROACH, RAVAGER):
            roaches += 1
    if now < 210 and lings >= 6 and 'early_lings' not in intel:
        intel['early_lings'] = now
    # Change C4 (game 05: six enemy Roaches seen at 3:40, attack at 4:40, no reaction):
    # an early Roach Warren or early Roaches prepare roaches and spines.
    if 'early_roaches' not in intel and ((now < 270 and roaches >= 1)
                                         or intel.get('roach_warren', 999) < 210):
        intel['early_roaches'] = now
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
    # Scouted early aggression prepares static defense, roaches and queens without capping
    # drones (change C4 adds early roaches and extends the window to 5:30).
    early_flag = (intel.get('bane_nest', 999) < 210 or intel.get('early_lings', 999) < 210
                  or intel.get('early_roaches', 999) < 270)
    ctx['prepare'] = early_flag and now < 330


def incoming_supply(ctx, state):
    """Change C5: supply of remembered enemy army units seen within the last 15 s that stand
    in our half of the map (closer to our start than to the enemy start). Units seen at the
    enemy's own bases do not count; this separates an approaching army from enemy memory."""
    info = map_info(ctx, state)
    now = ctx['now']
    supply = 0.0
    for record in state['enemy_army'].values():
        if now - record['seen'] > INCOMING_SECONDS or record.get('stale'):
            continue
        if record['flying'] and POWER.get(record['type'], 0.0) <= 0:
            continue
        if dist2(record, info['start']) < dist2(record, info['enemy']):
            supply += SUPPLY.get(record['type'], 1)
    return supply


# ================================================================ state pruning
def prune_state(ctx, state):
    """Delete every record that can no longer be read: dead own tags, finished tasks, expiry."""
    own = ctx['own']
    for key in ('roles', 'rally_since', 'queen_home', 'tumors', 'bile', 'transfuse', 'stuck',
                'ovi_spot', 'scouts', 'pulled', 'lurk'):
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
    for key in list(state['cooldowns'].keys()):
        if key.startswith('spore_') or key.startswith('fspine_'):
            if int(key.split('_')[1]) not in own:
                state['cooldowns'].pop(key)
    morphs = state['lurker_morph']
    for tag in list(morphs.keys()):
        if tag not in own:
            morphs.pop(tag)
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
    # Before the Roach Warren is ready this term would only buy Zerglings (E3: 27 lings on
    # 20 drones in game 03 without any attack), so it is capped at 6 supply unless enemies
    # stand at our bases (change C2).
    # Change C1: bounded by 1.0 x drones (was 1.2; game 15: army >= 1.2 x 25 drones kept the
    # economy at 23-27 drones for 3 minutes with 8-24 idle larvae).
    estimate_floor = min(ctx['enemy_est']['supply'] * 0.9, ESTIMATE_DRONE_SHARE * drones)
    if not has_ready(ctx, ROACHWARREN) and not threat['units']:
        estimate_floor = min(estimate_floor, 6.0)
    value = max(value, estimate_floor)
    if ctx['pressure'] or ctx['prepare']:
        value = max(value, 8.0)
    return min(value, 160.0)


def hard_army_floor(ctx, state):
    """Change C1: army supply that always precedes extra drones. The time table is capped by
    0.6 x drones (a damaged economy rebuilds first); enemies at our bases, an incoming army
    in our half, and scouted/real pressure raise it without that cap."""
    drones = ctx['drones_total']
    value = min(interpolate(HARD_FLOOR, ctx['now']), max(6.0, HARD_FLOOR_DRONE_SHARE * drones))
    threat = ctx['threat']
    if threat['supply'] > 0:
        value = max(value, threat['supply'] * 1.3 + 4.0)
    if ctx['incoming'] >= INCOMING_SUPPLY:
        value = max(value, min(ctx['incoming'] + 4.0, max(12.0, 1.2 * drones)))
    if ctx['now'] >= 450:
        # From 7:30 a large remembered enemy army (CheatInsane maxes ~9:30) keeps the army
        # at 0.6 x its supply, at most 0.75 x drones, ahead of further drones.
        value = max(value, min(0.6 * ctx['enemy_est']['supply'], HARD_ESTIMATE_DRONE_SHARE * drones))
    if ctx['pressure'] or ctx['prepare']:
        value = max(value, 8.0)
    return min(value, 160.0)


def econ_minimum(ctx, state):
    """Change C1: minimum drones by game time (22 @3:00 .. 66 @9:00) bounded by the drone
    target. Zero while enemies are at our bases, an army is incoming or pressure is real,
    so the hard floor and the soft floor then decide alone; zero from 180 supply, where the
    remaining supply belongs to the army and banked money pays for research."""
    if ctx['threat']['units'] or ctx['incoming'] >= INCOMING_SUPPLY or ctx['pressure']:
        return 0
    if ctx['supply_used'] >= 180:
        return 0
    return min(interpolate(ECON_MIN, ctx['now']), ctx['drone_target'])


def drone_target(ctx, state):
    bases = len(resource_townhalls(ctx, False))
    # Change C1: mined-out extractors employ no drones.
    extractors = live_extractor_count(ctx)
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


def update_posture(ctx, state):
    """Defensive posture (change C6) when the remembered enemy army outweighs ours after 6:00.
    Hysteresis: at least 30 s per state; back to normal after 20 s at >= 1.15 x the estimate,
    or immediately at >= 185 supply so a maxed army always attacks."""
    now = ctx['now']
    estimate = ctx['enemy_est']
    queens = group_power(ready_list(ctx, QUEEN), ctx['power_bonus'])
    ours = ctx['our_power'] + 0.5 * queens
    ctx['posture_power'] = ours
    posture = state['posture']
    dwell = now - state['posture_since']
    if posture == 'normal':
        if (now >= 360 and estimate['supply'] >= 24 and estimate['power'] >= 1.25 * max(ours, 1.0)
                and ctx['supply_used'] < 185 and dwell >= 30.0):
            state['posture'] = 'defensive'
            state['posture_since'] = now
            state['posture_good_since'] = -1.0
        return
    if ctx['supply_used'] >= 185:
        state['posture'] = 'normal'
        state['posture_since'] = now
        state['posture_good_since'] = -1.0
        return
    if ours >= 1.15 * estimate['power']:
        if state['posture_good_since'] < 0:
            state['posture_good_since'] = now
        elif now - state['posture_good_since'] >= 20.0 and dwell >= 30.0:
            state['posture'] = 'normal'
            state['posture_since'] = now
            state['posture_good_since'] = -1.0
    else:
        state['posture_good_since'] = -1.0


def update_world(obs, state):
    ctx = ctx_of(obs, state)
    map_info(ctx, state)
    update_enemy_memory(ctx, state)
    update_intel(ctx, state)
    prune_state(ctx, state)
    update_lurker_morphs(ctx, state)
    ctx['threat'] = detect_home_threat(ctx, state)
    update_pressure(ctx, state)
    update_gas_float(ctx, state)
    ctx['incoming'] = incoming_supply(ctx, state)
    ctx['enemy_est'] = enemy_estimate(ctx, state)
    ctx['our_power'] = group_power(ctx['army'], ctx['power_bonus'])
    update_posture(ctx, state)
    ctx['floor'] = army_floor(ctx, state)
    ctx['hard_floor'] = hard_army_floor(ctx, state)
    ctx['drone_target'] = drone_target(ctx, state)
    ctx['econ_min'] = econ_minimum(ctx, state)
    # Change C2: build mode while drones trail the schedule and nothing threatens us.
    ctx['build_mode'] = ctx['drones_total'] < ctx['econ_min']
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


def pick_drone(ctx, state, pos):
    pulled = state['pulled']
    evac = state['evac']
    candidates = [drone for drone in own_list(ctx, DRONE)
                  if drone['tag'] not in ctx['claimed'] and drone['tag'] not in pulled
                  and drone['tag'] not in evac
                  and is_mineral_worker(ctx, drone) and not is_returning(drone)]
    if not candidates:
        return None
    return nearest(candidates, pos)


def is_returning(drone):
    """A drone carrying cargo back (order RETURN 1184) is never re-tasked (change C8, E8:
    972 gather orders to returning drones in game 14 froze them while carrying)."""
    return bool(drone['orders']) and drone['orders'][0]['ability_id'] == AB_RETURN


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
        if any(dist2(record, site) <= 225 and now - record['seen'] <= 20 and not record.get('stale')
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
    # Change C4: against scouted early aggression the exposed third waits for 4 roaches or
    # 4:30 (game 05: third started 3:36, destroyed at 4:42 with the natural).
    exposed = ctx['prepare'] and roach_like_count(ctx) < 4 and now < 270
    if drones >= 26 and now >= 150 and not ctx['pressure'] and not exposed:
        want = 3
    if drones >= 50 or now >= 480:
        want = max(want, 4)
    # Change C1: only extractors with gas employ drones.
    mineral_drones = drones - 3 * ready_live_extractor_count(ctx)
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
    banes = 'banelings' in intel or 'bane_nest' in intel
    # Scratch II C8: 3 natural spines against known banelings (seed 23: 2 spines, natural lost 4:34).
    want_spines = 3 if banes else 2 if 'early_roaches' in intel else 1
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
            elif not ctx['pressure']:
                # Change C4: scouted aggression (not yet at our bases) holds the spine's
                # minerals so it finishes before the attack (game 05: spines began at 4:45,
                # after the 4:42 attack).
                reserve(ctx, ctx['cost'][SPINECRAWLER])
    intents.extend(emergency_units(ctx, state, banes))
    return result('SUCCESS', state, intents)


def emergency_roach_target(ctx, state):
    """Change C4: roaches wanted under real pressure (0.6 x threat supply + 2, at least 4,
    at most 16) or scouted aggression (6 against early roaches, otherwise 4)."""
    if ctx['pressure']:
        return min(16, max(4, int(0.6 * ctx['threat']['supply'] + 2.99)))
    return 6 if 'early_roaches' in state['intel'] else 4


def emergency_units(ctx, state, banes):
    """Change C4 (game 23: Warren ready at 3:42 but 30 Zerglings were made into banelings
    while 700 gas floated): once the Roach Warren is ready the emergency army is Roaches;
    Zerglings only before it (or without gas), and at most 8 when banelings are known."""
    intents = []
    if has_ready(ctx, ROACHWARREN):
        want = emergency_roach_target(ctx, state)
        for larva in list(ctx['larvae']):
            if roach_like_count(ctx) >= want:
                return intents
            if ctx['budget']['g'] < ctx['cost'][ROACH][1]:
                break
            made = train_from_larva(ctx, ROACH)
            if not made:
                return intents
            intents.extend(made)
        if roach_like_count(ctx) >= want or not ctx['pressure']:
            return intents
    enemy_lings = len([record for record in state['enemy_army'].values() if record['type'] == ZERGLING])
    want = min(20, 2 * max(ctx['threat']['lings'], enemy_lings) + 4)
    if not ctx['pressure'] or banes:
        # Scouted aggression only ('prepare'), or banelings known: spines, queens and roaches
        # carry the defense; Zerglings are limited to 8 so drones and roach money remain.
        want = min(want, 8)
    for larva in list(ctx['larvae']):
        if ling_count(ctx) >= want:
            break
        made = train_from_larva(ctx, ZERGLING)
        if not made:
            break
        intents.extend(made)
    return intents


# ================================================================ macro after the opening
def economy_recovery(obs, state):
    """Change C2 (E2 game 23: 11 drones, 20 idle larvae for 3 minutes): with fewer than 16
    drones every free larva becomes a drone before queens, expansions or tech reserve money,
    unless enemies at our bases outmatch our army and queens."""
    ctx = ctx_of(obs, state)
    # Change C1: threshold 20 (was 16; game 23 sat at 14-18 drones from 5:00 to 9:00).
    if ctx['drones_total'] >= RECOVERY_DRONES or not ctx['ready_townhalls']:
        return result('SUCCESS', state, [])
    threat = ctx['threat']
    if threat['units']:
        defenders = ctx['army'] + own_list(ctx, QUEEN)
        if group_power(defenders, ctx['power_bonus']) < threat['power']:
            return result('SUCCESS', state, [])
    intents = []
    pending_overlords = ctx['orders'].get(TRAIN_ABILITY[OVERLORD], 0)
    if ctx['budget']['s'] < 2 and pending_overlords == 0 and ctx['supply_cap'] < 200:
        made = train_from_larva(ctx, OVERLORD)
        if not made:
            reserve(ctx, ctx['cost'][OVERLORD])
        intents.extend(made)
    for larva in list(ctx['larvae']):
        if ctx['drones_total'] >= RECOVERY_DRONES or ctx['budget']['s'] < 1:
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
    if ctx['prepare'] and ready >= 2:
        target = max(target, min(ready, 3) + 1)
    if ctx['pressure']:
        target = max(target, 3)
    if enemy_air(state):
        target = max(target, min(8, len(ctx['townhalls']) + 3))
    if state['posture'] == 'defensive':
        # Larva-free, supply-efficient defenders with transfuse (change C7). In build mode
        # (change C2) only one extra queen, so drones are not starved by six queens.
        extra = 1 if ctx['build_mode'] else 3
        target = max(target, min(8, ready + extra))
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
    # Inject queens (one per ready hall) hold their cost; in build mode (change C2) only the
    # first two, because idle larvae show minerals, not larvae, limit the economy then.
    reserve_until = len(ctx['ready_townhalls'])
    if ctx['build_mode']:
        reserve_until = min(reserve_until, 2)
    if not made and have < reserve_until:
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
    safe = not ctx['threat']['units'] and ctx['incoming'] < INCOMING_SUPPLY
    if current < want and (building == 0 or ctx['obs']['minerals'] >= 1000) and safe:
        index = choose_expansion_site(ctx, state)
        if index is not None:
            intents.extend(expansion_intents(ctx, state, index))
            intents.extend(hold_premove(ctx, state))
            return result('SUCCESS', state, intents)
        if (ctx['obs']['minerals'] >= 900 and len(ctx['larvae']) <= 1 and len(ctx['townhalls']) < 8
                and can_pay(ctx, ctx['cost'][HATCHERY]) and cooldown_ready(state, 'build_86', ctx['now'], 20.0)):
            intents.extend(issue_build(ctx, state, HATCHERY, tech_position(ctx, state, HATCHERY), True))
    elif state['premove'] is not None and (current >= want or not safe):
        # Released when no base is wanted or enemies are at/approaching our side; worker
        # management then returns the drone to mining.
        state['premove'] = None
    intents.extend(hold_premove(ctx, state))
    return result('SUCCESS', state, intents)


def extractor_target(ctx, state):
    """1 in the opening, then 2@30 drones (or Warren started), 3@36, 4@42, 5@50 with 3 bases,
    6@56, then 2 per ready base up to 10 at 64 drones (plan C4). Change C1 (gen8): the
    clamps compare with live extractors (live_extractor_count) and tech_construction counts
    live extractors against this target, so a mined-out geyser is replaced by the nearest
    free geyser of a ready hall (free_geysers)."""
    live = live_extractor_count(ctx)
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
    if (ctx['obs']['vespene'] >= 500 and ctx['obs']['minerals'] < 300) or state['gas_off']:
        # Change C3: no new extractor while gas floats.
        target = min(target, live)
    target = min(target, 2 * max(bases, 1))
    if ctx['pressure']:
        target = min(target, max(1, live))
    return target


def structure_plan(ctx, state):
    """Ordered [type, count, reserve, deferrable] entries; earlier entries take budget first.
    Deferrable entries (change C2) neither reserve nor build in build mode unless the budget
    holds BUILD_MODE_SURPLUS minerals beyond their cost."""
    now = ctx['now']
    drones = ctx['drones_total']
    bases = len(resource_townhalls(ctx, False))
    pool_ready = has_ready(ctx, SPAWNINGPOOL)
    plan = [[SPAWNINGPOOL, 1, True, False], [EXTRACTOR, extractor_target(ctx, state), False, False]]
    # Drone-gated tech with late time fallbacks. Change C4: the Warren comes at 28 drones or
    # 3:00 (was 30 / 3:30) so roaches exist for the 3:50-4:45 timings seen in 4 of 24 games.
    if pool_ready and (drones >= 28 or now >= 180 or ctx['pressure'] or ctx['prepare']):
        plan.append([ROACHWARREN, 1, True, False])
    if (structure_count(ctx, ROACHWARREN) >= 1 and queen_count(ctx) >= 2
            and (drones >= 36 or now >= 255)):
        plan.append([LAIR, 1, True, False])
    if pool_ready and ((drones >= 42 and bases >= 3) or now >= 315):
        plan.append([EVOLUTIONCHAMBER, 1, False, now < 360])
    # Scratch II C5: Hydra Den as soon as the Lair is ready and Lurker Den as soon as the Den is
    # ready, reserved and never deferred, so lurkers exist before the 8:45-9:30 CheatInsane push
    # (parent: dens at 6:33-6:38 / 7:06-7:28, first lurkers 8:30-8:50).
    if lair_ready(ctx):
        plan.append([HYDRALISKDEN, 1, True, False])
    if has_ready(ctx, HYDRALISKDEN) and lair_ready(ctx):
        plan.append([LURKERDENMP, 1, True, False])
    if pool_ready and (drones >= 56 or now >= 450):
        plan.append([EVOLUTIONCHAMBER, 2, False, True])
    # Change C6: Infestation Pit at 50 drones after 9:00 or at 11:00 (was 60 drones and 9:30;
    # game 07 never reached 60 drones, so no Hive and no +3 against 23 enemy upgrades).
    if lair_ready(ctx) and ((drones >= 50 and now >= 540) or now >= 660):
        plan.append([INFESTATIONPIT, 1, False, True])
    if has_ready(ctx, INFESTATIONPIT) and now >= 600:
        plan.append([HIVE, 1, False, True])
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


def remembered_air_attackers(state):
    """Mutalisks, corruptors and brood lords in the persistent enemy memory (scratch2 C4)."""
    return len([record for record in state['enemy_army'].values() if AIR_ATTACKERS.get(record['type'], False)])


def remembered_spire(state):
    return any(SPIRE_TYPES.get(record['type'], False) for record in state['enemy_structures'].values())


def spore_target(ctx, state, hall):
    """Scratch II C4: spores wanted at one ready resource hall.
    1 with air intel; 1 pre-emptively from 7:00 at halls with >= 8 harvesters (not in build
    mode; a Spire was started in all 24 parent games and mutas arrived before the spores);
    2 at halls with >= 12 harvesters against >= 4 remembered air attackers or a remembered
    Spire after 8:00."""
    harvesters = hall['assigned_harvesters']
    want = 0
    if enemy_air(state):
        want = 1
    elif (ctx['now'] >= SPORE_PREEMPT_SECONDS and harvesters >= SPORE_PREEMPT_HARVESTERS
          and (not ctx['build_mode'] or ctx['now'] >= SPORE_PREEMPT_SECONDS + 30.0)):
        # Build mode (drones behind schedule) delays the pre-emptive spores to 7:30 at most.
        want = 1
    heavy = remembered_air_attackers(state) >= 4 or (remembered_spire(state) and ctx['now'] >= 480)
    if heavy and harvesters >= SPORE_SECOND_HARVESTERS:
        want = 2
    return want


def spore_spot(ctx, state, hall, have):
    fields = [field for field in ctx['minerals'] if dist2(field, hall) <= 100]
    goal = centroid(fields) if fields else map_info(ctx, state)['start']
    if have == 0:
        return toward(hall, goal, 3.0)
    return offset(hall, rotate(unit_vector(hall, goal), ROTATIONS[3]), 3.5)


def spore_intents(ctx, state):
    intents = []
    if not has_ready(ctx, SPAWNINGPOOL):
        return intents
    spores = own_list(ctx, SPORECRAWLER)
    for hall in resource_townhalls(ctx, True):
        want = spore_target(ctx, state, hall)
        if want <= 0:
            continue
        have = len([spore for spore in spores if dist2(spore, hall) <= 100])
        for drone in own_list(ctx, DRONE):
            if drone['orders'] and drone['orders'][0]['ability_id'] == BUILD_ABILITY[SPORECRAWLER]:
                target = drone['orders'][0]['target']
                if target is not None and target.get('kind') == 'point' and dist2(target, hall) <= 100:
                    have += 1
        if have >= want:
            continue
        if not cooldown_ready(state, 'spore_' + str(hall['tag']), ctx['now'], 6.0):
            continue
        if not can_pay(ctx, ctx['cost'][SPORECRAWLER]):
            break
        mark_cooldown(state, 'spore_' + str(hall['tag']), ctx['now'])
        intents.extend(issue_build(ctx, state, SPORECRAWLER, spore_spot(ctx, state, hall, have), True))
    # Cooldown keys for halls that no longer exist are dropped in prune_state.
    return intents


def tech_construction(obs, state):
    ctx = ctx_of(obs, state)
    intents = []
    for entry in structure_plan(ctx, state):
        utype = entry[0]
        want = entry[1]
        if utype == LAIR:
            have = lair_count(ctx)
        elif utype == HIVE:
            have = len(own_list(ctx, HIVE)) + ctx['orders'].get(AB_HIVE, 0)
        elif utype == EXTRACTOR:
            # Change C1: mined-out extractors do not satisfy the extractor target.
            have = live_extractor_count(ctx)
        else:
            have = structure_count(ctx, utype)
        if have >= want:
            continue
        cost = ctx['cost'][utype]
        if ctx['build_mode'] and entry[3]:
            # Change C2: deferred while drones trail the schedule; only spare money builds it.
            if not can_pay(ctx, [cost[0] + BUILD_MODE_SURPLUS, cost[1], cost[2]]):
                continue
        elif not can_pay(ctx, cost):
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
            if utype in (HYDRALISKDEN, INFESTATIONPIT, LURKERDENMP) and not lair_ready(ctx):
                continue
            if utype == LURKERDENMP and not has_ready(ctx, HYDRALISKDEN):
                continue
            intents.extend(build_tech_structure(ctx, state, utype))
    intents.extend(forward_spine_intents(ctx, state))
    intents.extend(spore_intents(ctx, state))
    intents.extend(bank_spine_intents(ctx, state))
    return result('SUCCESS', state, intents)


def spines_near(ctx, hall, radius):
    """Spine Crawlers (any progress) plus drones ordered to build one, within radius of hall."""
    count = len([spine for spine in own_list(ctx, SPINECRAWLER) if dist2(spine, hall) <= radius * radius])
    for drone in own_list(ctx, DRONE):
        if drone['orders'] and drone['orders'][0]['ability_id'] == BUILD_ABILITY[SPINECRAWLER]:
            target = drone['orders'][0]['target']
            if target is not None and target.get('kind') == 'point' and dist2(target, hall) <= radius * radius:
                count += 1
    return count


def forward_spine_intents(ctx, state):
    """Change C7: in defensive posture (or after 7:00 against >= 50 remembered enemy supply)
    the forward resource hall gets 3 spines and the second-forward hall 2, toward the map
    centre; the first two at the forward hall reserve their cost."""
    if not has_ready(ctx, SPAWNINGPOOL):
        return []
    now = ctx['now']
    defensive = state['posture'] == 'defensive'
    if not (defensive or (now >= 420 and ctx['enemy_est']['supply'] >= 50)):
        return []
    info = map_info(ctx, state)
    halls = [hall for hall in resource_townhalls(ctx, True) if dist2(hall, info['start']) > 36]
    halls.sort(key=lambda hall: (dist2(hall, info['enemy']), hall['tag']))
    intents = []
    build_mode = ctx['build_mode']
    for rank, hall in enumerate(halls[:2]):
        # Change C2: in build mode one unreserved spine at the forward hall only (game 15:
        # five spines on 25 drones at 6:20-7:05).
        if build_mode:
            want = 1 if rank == 0 else 0
        else:
            want = 3 if rank == 0 else 2
        have = spines_near(ctx, hall, 12.0)
        if have >= want:
            continue
        key = 'fspine_' + str(hall['tag'])
        if not cooldown_ready(state, key, now, 6.0):
            continue
        cost = ctx['cost'][SPINECRAWLER]
        if not can_pay(ctx, cost):
            if rank == 0 and have < 2 and not build_mode:
                reserve(ctx, cost)
            break
        vector = rotate(unit_vector(hall, info['center']), ROTATIONS[[0, 1, 2][have % 3]])
        spot = offset(hall, vector, 6.0)
        made = issue_build(ctx, state, SPINECRAWLER, spot, True)
        if made:
            mark_cooldown(state, key, now)
        intents.extend(made)
    return intents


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
        if ctx['build_mode'] and upgrade != 66:
            # Change C2: while drones trail the schedule, research (except Metabolic Boost)
            # neither reserves nor spends the drones' minerals; only a surplus pays for it.
            if not can_pay(ctx, [cost[0] + RESEARCH_SURPLUS, cost[1], 0]):
                continue
        elif not can_pay(ctx, cost):
            # Core upgrades hold their cost while the producer is idle, otherwise larva spending
            # takes every mineral and +2 starts minutes late (synthetic late game: +2 at 10:45).
            if upgrade in (2, 59, 56, 135, 134, 60, 57):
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
    if (enemy_lurker(state) or ctx['enemy_est']['roaches'] >= 6 or ctx['enemy_static']
            or ctx['obs']['vespene'] >= 400):
        divisor = 4
    return min(roaches // divisor, 10)


def unit_morphs(obs, state):
    ctx = ctx_of(obs, state)
    intents = []
    info = map_info(ctx, state)
    rally = rally_point(ctx, state)
    if lair_ready(ctx):
        want = 1
        if enemy_lurker(state) or ctx['now'] >= 480:
            want = 2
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
    intents.extend(lurker_morph_intents(ctx, state))
    return result('SUCCESS', state, intents)


def lurker_morph_intents(ctx, state):
    """Change C4: morph ready hydras into lurkers while the lurker supply share is below
    target (30%, 10% vs air), up to 16 lurkers, out of combat and healthy; >= 4 hydras stay
    when enemy air is known. Pending morphs are tracked in state['lurker_morph']."""
    if not lurkers_available(ctx, state):
        return []
    now = ctx['now']
    if not cooldown_ready(state, 'morph_lurker', now, 1.5):
        return []
    shares = composition_targets(ctx, state)
    lines = army_line_supply(ctx, state)
    total = lines[0] + lines[1]
    lurker_supply = lines[2]
    count = lurker_count(ctx, state)
    keep = 4 if enemy_air(state) else 0
    roles = state['roles']
    candidates = []
    for hydra in ready_list(ctx, HYDRALISK):
        if hydra['tag'] in ctx['claimed'] or hydra['tag'] in state['lurker_morph']:
            continue
        if roles.get(hydra['tag']) in ('scout', 'raid'):
            continue
        if health_fraction(hydra) < 0.7 or hydra['orders'] and is_casting(hydra):
            continue
        if grid_near(ctx['enemy_grid'], 8.0, hydra, 10.0):
            continue
        candidates.append(hydra)
    hydras_left = len(ready_list(ctx, HYDRALISK))
    candidates.sort(key=lambda unit: unit['tag'])
    intents = []
    for hydra in candidates:
        if len(intents) >= 2 or count >= MAX_LURKERS or hydras_left <= keep:
            break
        if total > 0 and lurker_supply / total >= shares['lurker']:
            break
        cost = ctx['cost'][LURKERMP]
        if not can_pay(ctx, cost):
            break
        claim(ctx, hydra['tag'])
        spend(ctx, cost)
        state['lurker_morph'][hydra['tag']] = now
        mark_cooldown(state, 'morph_lurker', now)
        intents.append({'kind': 'train', 'unit_tag': hydra['tag'], 'unit_type': LURKERMP})
        count += 1
        hydras_left -= 1
        lurker_supply += 3.0
        total += 1.0
    return intents


def update_lurker_morphs(ctx, state):
    """Confirm pending lurker morphs by the unit type changing to egg/lurker; a hydra still
    a hydra after 4 s is a failure. Four failures disable morphs for 180 s (capability gap:
    no ability availability query)."""
    now = ctx['now']
    morphs = state['lurker_morph']
    for tag in list(morphs.keys()):
        unit = ctx['own'].get(tag)
        if unit is None:
            morphs.pop(tag)
        elif unit['unit_type'] in (LURKERMPEGG, LURKERMP, LURKERMPBURROWED):
            morphs.pop(tag)
            state['lurker_fail'] = 0
        elif unit['orders'] and unit['orders'][0]['ability_id'] in (AB_MORPH_LURKER, 2106):
            continue
        elif now - morphs[tag] >= 4.0:
            morphs.pop(tag)
            state['lurker_fail'] += 1
    if state['lurker_fail'] >= 4:
        state['lurker_fail'] = 0
        state['lurker_off_until'] = now + 180.0


def lurkers_available(ctx, state):
    return (has_ready(ctx, LURKERDENMP) and has_ready(ctx, HYDRALISKDEN)
            and ctx['now'] >= state['lurker_off_until'])


def lurker_count(ctx, state):
    return (len(own_list(ctx, LURKERMP)) + len(own_list(ctx, LURKERMPBURROWED))
            + len(own_list(ctx, LURKERMPEGG)) + len(state['lurker_morph']))


def composition_targets(ctx, state):
    """Supply shares; 'hydra' is the hydra line (hydras + lurkers morphed from them)."""
    den = has_ready(ctx, HYDRALISKDEN)
    air = enemy_air(state)
    if den and lurkers_available(ctx, state):
        if air:
            return {'roach': 0.35, 'hydra': 0.65, 'lurker': LURKER_SHARE_AIR}
        if state['posture'] == 'defensive':
            # Scratch II C5: burrowed lurkers held the 9:00 push in seed 14; more of them on defense.
            return {'roach': 0.40, 'hydra': 0.60, 'lurker': LURKER_SHARE_DEFENSIVE}
        return {'roach': 0.40, 'hydra': 0.60, 'lurker': LURKER_SHARE}
    if den and air:
        return {'roach': 0.45, 'hydra': 0.55, 'lurker': 0.0}
    if den:
        return {'roach': 0.60, 'hydra': 0.40, 'lurker': 0.0}
    return {'roach': 1.0, 'hydra': 0.0, 'lurker': 0.0}


def army_line_supply(ctx, state):
    """[roach-line supply, hydra-line supply, lurker supply] incl. eggs/cocoons/morphs."""
    hydras = len(own_list(ctx, HYDRALISK)) + ctx['orders'].get(TRAIN_ABILITY[HYDRALISK], 0)
    lurkers = lurker_count(ctx, state)
    lurker_supply = 3.0 * lurkers
    hydra_line = 2.0 * hydras + lurker_supply
    roach_line = 2.0 * roach_like_count(ctx) + len(own_list(ctx, RAVAGER)) + len(own_list(ctx, RAVAGERCOCOON))
    return [roach_line, hydra_line, lurker_supply]


def choose_army_unit(ctx, state):
    pool = has_ready(ctx, SPAWNINGPOOL)
    if not has_ready(ctx, ROACHWARREN):
        if not pool:
            return None
        intel = state['intel']
        if (('banelings' in intel or 'bane_nest' in intel) and structure_count(ctx, ROACHWARREN) >= 1
                and ling_count(ctx) >= 12):
            # Change C4: against banelings, beyond 12 Zerglings larvae and minerals are held
            # for the Roaches of the Warren under construction (game 23: 30 lings lost).
            ctx['hold_larva'] = True
            return None
        return ZERGLING
    choice = ROACH
    if has_ready(ctx, HYDRALISKDEN):
        shares = composition_targets(ctx, state)
        lines = army_line_supply(ctx, state)
        hydra_supply = lines[1]
        roach_supply = lines[0]
        total = hydra_supply + roach_supply
        if total <= 0 or hydra_supply / total < shares['hydra']:
            choice = HYDRALISK
        elif ctx['obs']['vespene'] >= 400 and ctx['obs']['minerals'] < 400:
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
        choice = larva_choice(ctx, state)
        if choice is None:
            break
        made = train_from_larva(ctx, choice)
        if not made:
            break
        intents.extend(made)
    return result('SUCCESS', state, intents)


def larva_choice(ctx, state):
    """Change C1 allocation order: (1) drones below 12 without a threat; (2) army below the
    hard floor; (3) drones below the drone schedule; (4) army below the soft floor;
    (5) drones below the drone target; (6) army. Army choices that are impossible (no Pool)
    fall through to drones while below the target."""
    drones = ctx['drones_total']
    army = ctx['army_supply']
    if drones < 12 and not ctx['threat']['units']:
        return DRONE
    if army < ctx['hard_floor']:
        choice = choose_army_unit(ctx, state)
        if choice is not None:
            return choice
        if ctx.get('hold_larva'):
            return None
    if drones < ctx['econ_min']:
        return DRONE
    if army < ctx['floor']:
        choice = choose_army_unit(ctx, state)
        if choice is not None:
            return choice
    if drones < ctx['drone_target']:
        return DRONE
    return choose_army_unit(ctx, state)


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
    # Scratch II C6: halls in danger receive no idle drones.
    open_bases = [record for record in bases if record['fields']
                  and record['assigned'] + record['incoming'] < record['ideal']
                  and record['hall']['tag'] not in ctx['danger']]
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


def update_gas_float(ctx, state):
    """Change C3 hysteresis (game 23: 700 gas banked with 16 drones and 0 minerals; vespene at
    5:00 was 200-400 in 20 of 24 parent games): stop mining gas at >= 300 banked gas that is
    >= minerals + 200, resume below 150."""
    obs = ctx['obs']
    now = ctx['now']
    if state['gas_off']:
        # Scratch II C3 (seed 21: 805 s off, vespene frozen at 185 because reservations blocked
        # every gas unit): resume below 150 gas, when minerals are no longer short, or after 60 s.
        if (obs['vespene'] < GAS_ON_BELOW or obs['minerals'] >= obs['vespene']
                or now - state['gas_off_since'] >= GAS_OFF_MAX_SECONDS):
            state['gas_off'] = False
            state['gas_on_since'] = now
    else:
        # The off threshold rises once Lair tech (dens, lurkers) needs gas.
        off_at = GAS_OFF_AT_LAIR if lair_count(ctx) > 0 else GAS_OFF_AT
        if (obs['vespene'] >= off_at and obs['vespene'] >= obs['minerals'] + GAS_OFF_MARGIN
                and now - state['gas_on_since'] >= GAS_ON_MIN_SECONDS):
            state['gas_off'] = True
            state['gas_off_since'] = now
    return state['gas_off']


def gas_wanted(ctx, state):
    obs = ctx['obs']
    if state['gas_off']:
        return False
    # Early float limit: before the Roach Warren is ready gas has no consumer beyond ling
    # speed and the Lair, so drones return to minerals above 250 banked gas.
    if obs['vespene'] >= 250 and not has_ready(ctx, ROACHWARREN):
        return False
    return True


def gas_worker_limit(drones):
    """Gas workers only with a mineral economy behind them: none below 14 drones, one
    extractor's worth below 20 (change C3), then max(3, drones / 3)."""
    if drones < 14:
        return 0
    if drones < 20:
        return 3
    return max(3, drones // 3)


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
    drones = len(own_list(ctx, DRONE))
    limit = gas_worker_limit(drones)
    wanted = gas_wanted(ctx, state)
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
    deficit = [record for record in bases if record['fields'] and record['assigned'] + record['incoming'] < record['ideal']
               and record['hall']['tag'] not in ctx['danger']]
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


def hall_local_danger(ctx, state, hall):
    """Scratch II C6: [enemy units, enemy supply, enemy power, our local defense power] at one hall."""
    bonus = ctx['power_bonus']
    enemies = [enemy for enemy in ctx['threat']['units']
               if not enemy['is_structure'] and dist2(enemy, hall) <= EVAC_RADIUS * EVAC_RADIUS]
    supply = 0.0
    power = 0.0
    air = False
    for enemy in enemies:
        supply += SUPPLY.get(enemy['unit_type'], 1)
        power += POWER.get(enemy['unit_type'], 0.0) * health_fraction(enemy)
        if enemy['is_flying']:
            air = True
    defense = 0.0
    for unit in ctx['army'] + own_list(ctx, QUEEN):
        if dist2(unit, hall) <= EVAC_RADIUS * EVAC_RADIUS:
            defense += unit_power(unit, bonus)
    for spine in ready_list(ctx, SPINECRAWLER):
        if dist2(spine, hall) <= 144:
            defense += 3.0
    if air:
        for spore in ready_list(ctx, SPORECRAWLER):
            if dist2(spore, hall) <= 144:
                defense += 2.5
    return [enemies, supply, power, defense]


def update_danger_halls(ctx, state):
    """Mark ready resource halls whose local defense is below 0.7 x the enemy standing there
    (>= 8 supply) as danger for 20 s; drop entries of dead halls and expired entries."""
    now = ctx['now']
    danger = state['danger_halls']
    for tag in list(danger.keys()):
        if tag not in ctx['own'] or danger[tag] <= now:
            danger.pop(tag)
    centers = {}
    if not ctx['threat']['units']:
        return centers
    for hall in resource_townhalls(ctx, True):
        local = hall_local_danger(ctx, state, hall)
        if local[1] < EVAC_ENEMY_SUPPLY:
            continue
        if local[3] >= EVAC_DEFENSE_SHARE * local[2]:
            continue
        danger[hall['tag']] = now + EVAC_SECONDS
        centers[hall['tag']] = centroid(local[0])
    return centers


def safest_hall(ctx, state, threat_center):
    """Ready resource hall with minerals, not in danger, farthest from the threat (>= 30)."""
    best = None
    best_d = 0.0
    for record in base_economy(ctx):
        hall = record['hall']
        if not record['fields'] or hall['tag'] in state['danger_halls']:
            continue
        if not any(dist2(hall, site) <= 36 for site in expansions_of(ctx)):
            continue
        value = dist2(hall, threat_center)
        if value < EVAC_SAFE_DISTANCE * EVAC_SAFE_DISTANCE:
            continue
        if best is None or value > best_d:
            best = record
            best_d = value
    return best


def is_building_drone(drone):
    return bool(drone['orders']) and drone['orders'][0]['ability_id'] in BUILD_ABILITY_TYPE


def drone_evacuation(ctx, state):
    """Scratch II C6 (seed 02: 41 drones died mining at overrun bases): drones within 12 of a
    danger hall gather at the safest base; they stay claimed until the 20 s record expires, then
    the parent idle/transfer logic rebalances them. Records of dead drones are dropped."""
    now = ctx['now']
    evac = state['evac']
    for tag in list(evac.keys()):
        if tag not in ctx['own'] or evac[tag] <= now:
            evac.pop(tag)
    centers = update_danger_halls(ctx, state)
    intents = []
    pulled = state['pulled']
    for hall_tag in centers:
        hall = ctx['own'].get(hall_tag)
        record = safest_hall(ctx, state, centers[hall_tag])
        if hall is None or record is None:
            continue
        field = mineral_for_base(record)
        if field is None:
            continue
        for drone in own_list(ctx, DRONE):
            tag = drone['tag']
            if tag in evac or tag in pulled or tag in ctx['claimed'] or is_building_drone(drone):
                continue
            if dist2(drone, hall) > EVAC_DRONE_RADIUS * EVAC_DRONE_RADIUS:
                continue
            claim(ctx, tag)
            evac[tag] = now + EVAC_SECONDS
            record['incoming'] += 1
            intents.append({'kind': 'gather', 'unit_tag': tag, 'target': unit_target(field)})
    for tag in evac:
        claim(ctx, tag)
    return intents


def worker_management(obs, state):
    ctx = ctx_of(obs, state)
    intents = []
    base_economy(ctx)
    intents.extend(drone_evacuation(ctx, state))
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
                              and is_mineral_worker(ctx, drone) and not is_returning(drone)
                              and health_fraction(drone) > 0.5]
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


def counter_window(ctx, state, supply, our_power):
    """Scratch II C2: a held defense that killed >= 16 enemy army supply in the last 60 s, with no
    home threat for >= 3 s, opens a counterattack while the enemy rebuilds."""
    army = state['army']
    if ctx['now'] - army['last_threat'] < COUNTER_CLEAR_SECONDS or ctx['threat']['units']:
        return False
    if ctx['now'] - army['last_retreat'] < 25.0:
        # Kills made while a wave retreats do not reopen the attack (no attack/retreat flapping).
        return False
    if supply < COUNTER_MIN_SUPPLY:
        return False
    if recent_kill_supply(ctx, state) < COUNTER_KILL_SUPPLY:
        return False
    return our_power >= COUNTER_POWER_SHARE * ctx['enemy_est']['power']


def wave_ready(ctx, state, units, our_power):
    """Returns the launch reason ('' = not ready). Normal posture keeps the parent rules;
    defensive posture (enemy estimate outweighs us) launches only from a counterattack window,
    maxed supply, real superiority, the stall-break or the 15:00 fallback (scratch2 C2)."""
    army = state['army']
    now = ctx['now']
    supply = sum(SUPPLY.get(unit['unit_type'], 1) for unit in units)
    estimate = ctx['enemy_est']['power']
    defensive = state['posture'] == 'defensive'
    if counter_window(ctx, state, supply, our_power):
        return 'counter'
    if ctx['supply_used'] >= 185 and supply >= 40 and now - army['last_retreat'] >= 25:
        return 'maxed'
    if (now >= LATE_ATTACK_SECONDS and ctx['supply_used'] >= LATE_ATTACK_SUPPLY and supply >= 40
            and our_power >= LATE_ATTACK_POWER_SHARE * estimate
            and now - army['last_retreat'] >= 25):
        return 'late'
    if wave_ready_parent(ctx, state, units, our_power, supply, estimate, defensive):
        return 'power'
    return ''


def wave_ready_parent(ctx, state, units, our_power, supply, estimate, defensive):
    army = state['army']
    now = ctx['now']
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
    if army['wave'] == 0 and now >= 360 and supply >= 20 and not defensive:
        # Scratch II C2: the forced first wave only while the remembered enemy does not outweigh
        # us (posture normal); in 23/24 parent games it retreated after losing units.
        return True
    if now - army['since'] >= 150 and supply >= 50 and army['mode'] == 'gather':
        # Stall-break; in defensive posture only when not clearly outmatched (change C6).
        if state['posture'] != 'defensive' or our_power >= 0.8 * estimate:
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
        return {'x': best['x'], 'y': best['y'], 'kind': 'structure'}
    sites = expansions_of(ctx)
    visited = state['visited']
    for index in info['explore']:
        if str(index) in visited:
            continue
        site = sites[index]
        # Change C9 (E9): visited only when one of our units actually stands within 7 of the
        # site (a centroid 10 away missed an Extractor for 19 minutes).
        if site_seen(ctx, site):
            visited[str(index)] = ctx['now']
            continue
        return {'x': site['x'], 'y': site['y'], 'kind': 'explore'}
    visited.clear()
    site = sites[info['explore'][0]] if info['explore'] else info['enemy']
    return {'x': site['x'], 'y': site['y'], 'kind': 'explore'}


def site_seen(ctx, site):
    for unit in grid_near(ctx['own_grid'], 8.0, site, 7.0):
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


def defense_plan(ctx, state, units):
    """Change C6: where to defend and whether the fight is hopeless.
    Defend point: up to 9 from the threatened hall toward the threat, so the fight happens next
    to our hall, queens, spines and lurkers. Hopeless: all our army + nearby queens + spines
    below 0.6 x threat power (exit at 0.75); units not in contact then regroup at a fallback."""
    threat = ctx['threat']
    plan = {'point': None, 'point_air': None, 'hopeless': False, 'fallback': None}
    now = ctx['now']
    if not threat['units']:
        state['hopeless'] = False
        return plan
    info = map_info(ctx, state)
    halls = ctx['townhalls']
    centers = [threat['ground_center'], threat['center']]
    # Scratch II C8: against banelings the defense stands next to the hall, under spines/queens.
    reach = 9.0
    if any(enemy['unit_type'] in (BANELING, 115) for enemy in threat['units']):
        reach = 3.0
    points = []
    for center in centers:
        if center is None:
            points.append(None)
            continue
        hall = nearest(halls, center) if halls else None
        if hall is None:
            points.append(center)
            continue
        gap = dist(hall, center)
        points.append(toward(hall, center, min(gap, reach)))
    plan['point'] = points[0]
    plan['point_air'] = points[1]
    center = threat['center']
    bonus = ctx['power_bonus']
    queens = [queen for queen in own_list(ctx, QUEEN) if dist2(queen, center) <= 400]
    spines = [spine for spine in ready_list(ctx, SPINECRAWLER) if dist2(spine, center) <= 100]
    ours = group_power(units, bonus) + group_power(queens, bonus) + 3.0 * len(spines)
    theirs = threat['power']
    hopeless = state['hopeless']
    if hopeless and now - state['hopeless_since'] < 6.0:
        # Minimum 6 s so units do not oscillate between regrouping and attacking while
        # threat units step in and out of the 22-range home radius.
        hopeless = True
    elif theirs < 10.0:
        hopeless = False
    elif hopeless:
        hopeless = ours < 0.75 * theirs
    else:
        hopeless = ours < 0.6 * theirs
    if hopeless and not state['hopeless']:
        state['hopeless_since'] = now
    state['hopeless'] = hopeless
    plan['hopeless'] = hopeless
    plan['ratio'] = ours / theirs if theirs > 0 else 99.0
    main = main_townhall(ctx, state)
    if main is not None and dist2(main, center) > 400:
        plan['fallback'] = toward(main, info['nat_site'], 6.0)
    elif halls:
        far = max(halls, key=lambda hall: (dist2(hall, center), hall['tag']))
        plan['fallback'] = toward(far, center, -5.0)
    else:
        plan['fallback'] = info['start']
    return plan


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
        reason = wave_ready(ctx, state, units, our_power) if units else ''
        if reason:
            if army['gather_start'] < 0:
                army['gather_start'] = now
            near = len([unit for unit in units if dist2(unit, rally) <= 196])
            # Scratch II C2: a counterattack leaves sooner (60% near the rally or 10 s).
            share = 0.6 if reason == 'counter' else 0.7
            wait = 10.0 if reason == 'counter' else 20.0
            if near >= share * len(units) or now - army['gather_start'] >= wait:
                launch_wave(ctx, state, units, rally)
                army['reason'] = reason
                army['counter'] = reason == 'counter'
                if reason == 'counter':
                    # The kills that opened this window are spent; the next counter needs new ones.
                    state['kills'] = []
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
    plan['mode'] = army['mode']
    if plan['center'] is None:
        plan['center'] = centroid([unit for unit in units if roles.get(unit['tag']) == 'main'])
    defense = defense_plan(ctx, state, units)
    plan['defend_point'] = defense['point']
    plan['defend_point_air'] = defense['point_air']
    plan['hopeless'] = defense['hopeless']
    plan['fallback'] = defense['fallback']
    plan['posture'] = state['posture']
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
    for unit in units:
        tag = unit['tag']
        if tag in ctx['claimed'] or is_casting(unit):
            continue
        role = roles.get(tag, 'rally')
        if role == 'scout':
            continue
        # Units that cannot shoot air answer only ground threats; otherwise they hold the rally.
        threat_center = plan['threat_center'] if CAN_HIT_AIR.get(unit['unit_type'], False) else plan['ground_threat_center']
        defend_point = plan['defend_point_air'] if CAN_HIT_AIR.get(unit['unit_type'], False) else plan['defend_point']
        if (mode == 'defend' or role == 'home') and plan['hopeless'] and plan['fallback'] is not None:
            # Change C6 anti-feeding: units not in contact regroup instead of trickling in.
            if grid_near(ctx['enemy_grid'], 8.0, unit, 9.0):
                intents.extend(fight(ctx, state, unit, plan['fallback'], assigned, plan['fallback'], False))
            elif dist2(unit, plan['fallback']) > 25:
                intents.extend(command(ctx, unit, 'move', point_target(ctx, plan['fallback'])))
            else:
                claim(ctx, tag)
        elif mode == 'defend' and defend_point is not None:
            intents.extend(fight(ctx, state, unit, defend_point, assigned, rally, False))
        elif mode == 'defend':
            intents.extend(fight(ctx, state, unit, rally, assigned, rally, False))
        elif role == 'home':
            goal = defend_point if defend_point is not None else rally
            intents.extend(fight(ctx, state, unit, goal, assigned, rally, False))
        elif mode == 'retreat' and role in ('main', 'reinforce', 'raid'):
            intents.extend(command(ctx, unit, 'move', point_target(ctx, rally)))
        elif mode == 'attack' and role == 'main' and plan['target'] is not None:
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
        if STATIC_DEFENSE.get(utype, False):
            score = 100.0
        elif utype == 503:
            score = 90.0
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


# ================================================================ lurkers (changes C4/C5)
def lurker_hold_spots(ctx, state, rally, count):
    """Spots beside the rally/anchor on an arc across the approach (5 per row, 1.5 behind
    per extra row), so burrowed lurkers cover the front of the forward hatchery."""
    info = map_info(ctx, state)
    hall = forward_townhall(ctx, state)
    origin = hall if hall is not None else info['start']
    forward = unit_vector(origin, rally)
    if dist2(origin, rally) < 1.0:
        forward = unit_vector(origin, info['center'])
    side = [-forward[1], forward[0]]
    spots = []
    for index in range(count):
        lane = (index % 5) - 2
        row = index // 5
        base = offset(rally, forward, -1.5 * row)
        spots.append(offset(base, side, 2.2 * lane))
    return spots


def lurker_enemies(ctx, lurker, radius, attacking):
    """Enemy ground units a lurker should burrow for: combat units, static defense, and while
    attacking also workers and structures."""
    found = []
    for enemy in grid_near(ctx['enemy_grid'], 8.0, lurker, radius):
        if enemy['is_flying']:
            continue
        if enemy['is_structure']:
            if attacking or STATIC_DEFENSE.get(enemy['unit_type'], False):
                found.append(enemy)
        elif WORKER_TYPES.get(enemy['unit_type'], False):
            if attacking:
                found.append(enemy)
        else:
            found.append(enemy)
    return found


def lurker_goal(ctx, state, lurker, plan, hold_spot):
    role = state['roles'].get(lurker['tag'], 'rally')
    mode = plan['mode']
    rally = plan['rally']
    if (mode == 'defend' or role == 'home') and plan['defend_point'] is not None:
        if plan['hopeless'] and plan['fallback'] is not None:
            return [plan['fallback'], True]
        return [plan['defend_point'], True]
    if mode == 'attack' and role in ('main', 'reinforce'):
        if plan['center'] is not None:
            return [toward(plan['center'], rally, 2.0), False]
        if plan['target'] is not None:
            return [plan['target'], False]
    if mode == 'retreat':
        return [rally, True]
    return [hold_spot, True]


def lurker_control(obs, state):
    """Burrow (2108) when enemy ground units are within 8 or at the hold/defend spot; unburrow
    (2110) after 3 s without enemies within 11 when the goal is > 5 away. Casts are not
    repeated for 2.5 s; the type change 502 <-> 503 confirms. Every lurker is claimed so
    army_control never gives it a move/attack order."""
    ctx = ctx_of(obs, state)
    plan = ctx.get('army_plan')
    intents = []
    lurkers = sorted(own_list(ctx, LURKERMP) + own_list(ctx, LURKERMPBURROWED), key=lambda unit: unit['tag'])
    if not lurkers or plan is None:
        return result('SUCCESS', state, intents)
    now = ctx['now']
    records = state['lurk']
    spots = lurker_hold_spots(ctx, state, plan['rally'], len(lurkers))
    attacking = plan['mode'] == 'attack'
    for index, lurker in enumerate(lurkers):
        tag = lurker['tag']
        if not claim(ctx, tag):
            continue
        record = records.get(tag)
        if record is None:
            record = {'t': -99.0, 'calm': now}
            records[tag] = record
        goal_info = lurker_goal(ctx, state, lurker, plan, spots[index])
        goal = goal_info[0]
        settle = goal_info[1]
        ready = now - record['t'] >= 2.5
        if lurker['unit_type'] == LURKERMPBURROWED:
            if lurker_enemies(ctx, lurker, 11.0, attacking):
                record['calm'] = now
                continue
            if dist2(lurker, goal) > 25 and now - record['calm'] >= 3.0 and ready:
                record['t'] = now
                intents.append({'kind': 'cast', 'unit_tag': tag, 'ability_id': AB_UNBURROW_LURKER})
            continue
        if lurker_enemies(ctx, lurker, 8.0, attacking):
            record['calm'] = now
            if ready:
                record['t'] = now
                intents.append({'kind': 'cast', 'unit_tag': tag, 'ability_id': AB_BURROW_LURKER})
            continue
        if settle and dist2(lurker, goal) <= 6.25:
            if ready:
                record['t'] = now
                intents.append({'kind': 'cast', 'unit_tag': tag, 'ability_id': AB_BURROW_LURKER})
            continue
        target = point_target(ctx, goal)
        if not has_order(lurker, AB_MOVE, target, 1.5):
            intents.append({'kind': 'move', 'unit_tag': tag, 'target': target})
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
    taken = {}
    for tag in assignments:
        taken[assignments[tag]] = True
    overlords = sorted(ready_list(ctx, OVERLORD), key=lambda unit: unit['tag'])
    # Change C9: end-game overlord net while no enemy army is remembered. Healthy overlords
    # that do not watch the enemy natural/our natural each hold one explore site without our
    # hall (one overlord per site, by tag order), so every base area and its geysers stay in
    # vision and remaining structures enter enemy_structures for the army hunt (E9).
    net_sites = []
    if state['phase'] == 'end_game' and ctx['enemy_est']['supply'] < 6:
        sites = expansions_of(ctx)
        for site_index in info['explore']:
            site = sites[site_index]
            if any(dist2(hall, site) <= 64 for hall in ctx['townhalls']):
                continue
            if site_seen(ctx, site):
                state['visited'][str(site_index)] = ctx['now']
            net_sites.append(site)
    net_index = 0
    for overlord in overlords:
        tag = overlord['tag']
        if tag in ctx['claimed']:
            continue
        if (net_index < len(net_sites) and assignments.get(tag) not in (0, 1, -2)
                and overlord['health'] >= overlord['health_max']):
            goal = net_sites[net_index]
            net_index += 1
            if dist2(overlord, goal) > 9:
                intents.extend(command(ctx, overlord, 'move', point_target(ctx, goal)))
            else:
                claim(ctx, tag)
            continue
        spot_index = assignments.get(tag)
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
        if air and spot_index not in (1, -1):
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


def spire_scout_route(ctx, state, rally):
    info = map_info(ctx, state)
    return [info['enemy_watch'], info['enemy_nat_site'], info['enemy'], rally]


def spire_scout(ctx, state, overseers, rally):
    """Scratch II C4: one overseer run between 5:30 and 10:00 over the enemy natural and main to see
    a Spire/Lair before mutalisks arrive (parent intel never held 'spire' at 9:00). The task is
    {'tag', 'i'} while running and 'done' afterwards (finished, aborted below 60% health, unit
    lost, or air already known); the overseer is claimed while it runs."""
    task = state['spire_scout']
    now = ctx['now']
    if task == 'done':
        return []
    if task is None:
        if now < SPIRE_SCOUT_FROM:
            return []
        if now >= SPIRE_SCOUT_UNTIL or enemy_air(state):
            state['spire_scout'] = 'done'
            return []
        candidates = [unit for unit in overseers if unit['tag'] not in ctx['claimed']
                      and health_fraction(unit) >= 0.9]
        if not candidates:
            return []
        task = {'tag': candidates[0]['tag'], 'i': 0}
        state['spire_scout'] = task
    overseer = ctx['own'].get(task['tag'])
    if overseer is None or health_fraction(overseer) < 0.6:
        state['spire_scout'] = 'done'
        if overseer is not None:
            return command(ctx, overseer, 'move', point_target(ctx, rally))
        return []
    route = spire_scout_route(ctx, state, rally)
    if task['i'] < len(route) and dist2(overseer, route[task['i']]) <= 16:
        task['i'] += 1
    if task['i'] >= len(route):
        state['spire_scout'] = 'done'
        return []
    return command(ctx, overseer, 'move', point_target(ctx, route[task['i']]))


def overseer_control(obs, state):
    ctx = ctx_of(obs, state)
    intents = []
    plan = ctx.get('army_plan')
    info = map_info(ctx, state)
    overseers = sorted(ready_list(ctx, OVERSEER), key=lambda unit: unit['tag'])
    if not overseers or plan is None:
        return result('SUCCESS', state, intents)
    rally = plan['rally']
    intents.extend(spire_scout(ctx, state, overseers, rally))
    for index, overseer in enumerate(overseers):
        if overseer['tag'] in ctx['claimed']:
            continue
        danger = [enemy for enemy in grid_near(ctx['enemy_grid'], 8.0, overseer, 8.0)
                  if ANTI_AIR.get(enemy['unit_type'], False)]
        if danger and health_fraction(overseer) < 0.6:
            intents.extend(command(ctx, overseer, 'move', point_target(ctx, rally)))
            continue
        if index == 0 or state['phase'] not in ('late_game', 'end_game'):
            if plan['mode'] == 'attack' and plan['center'] is not None:
                goal = toward(plan['center'], rally, 3.0)
            elif plan['mode'] == 'defend' and plan['threat_center'] is not None:
                goal = toward(plan['threat_center'], rally, 3.0)
            else:
                goal = rally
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
           'opening_build_order': opening_build_order, 'emergency_defense': emergency_defense,
           'supply_production': supply_production, 'queen_production': queen_production,
           'expansion_construction': expansion_construction, 'tech_construction': tech_construction,
           'research_upgrades': research_upgrades, 'unit_morphs': unit_morphs,
           'larva_production': larva_production, 'worker_management': worker_management,
           'queen_control': queen_control, 'creep_spread': creep_spread, 'army_strategy': army_strategy,
           'ravager_abilities': ravager_abilities, 'scouting': scouting, 'army_control': army_control,
           'economy_recovery': economy_recovery, 'lurker_control': lurker_control,
           'overlord_control': overlord_control, 'overseer_control': overseer_control}
