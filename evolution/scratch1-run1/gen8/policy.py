"""scratch1-run1-gen8: the parent scratch1-run1-gen6 plus an overmatch
(fortress) posture, plan change ids F1..F9. The posture switches on only when a visible
enemy army of >= OVERMATCH_POWER is seen at once before OVERMATCH_UNTIL seconds (in the
parent's 24 games only the two CheatInsane losses 07/15 show it; the next highest is 34.4).
Under it the army never attacks into the stronger opponent except maxed with an edge or
right after a crushed wave (F2), holds behind Spine walls that grow at every forward base
(F3/F4), funds Lair and upgrades before construction (F5), counts Spines in the army floor
(F6), adds Queens (F7) and Lurkers that burrow at the fortress (F8/F9). Everything else,
and every game without the posture, is the parent's behavior.

Parent docstring: scratch1-run1-gen6: hatch-gas-pool into a two-base Roach/Ravager timing that
leaves at 32 army supply (~5:40) and is reinforced until it ends, then three/four-base
Roach/Ravager/Hydralisk macro, attack cycle, upgrades, scouting memory and engagement
control (all retained from scratch1-run1-gen5, whose changes carry ids C1..C9).

Changes against scratch1-run1-gen5 carry plan change ids S1..S7: a sticky
strong-opponent posture (S1) detected from a large visible enemy army, an army-first
economy with a 62-drone cap (S2), forward Spines/Spore and extra Queens (S3), estimate-
gated attacks with attrition retreat, a post-defense counter and anti-turtle fallbacks
(S4), defense held at the threatened base on our creep (S5), drone evacuation (S6) and
Zergling suppression against Infestors (S7).

Pure behavior-tree leaves: every function reads the observation dict and the policy
state and returns intents; PolicyZerg translates intents into python-sc2 commands.
One per-tick index (obs['policy_index']) carries the shared budget (minerals, gas,
supply, larvae) and command claims, so no two leaves spend the same resources or
command the same unit in one tick.
"""
POLICY_API_VERSION = 1

# ---------------------------------------------------------------- unit type ids
DRONE = 104
ZERGLING = 105
OVERLORD = 106
LARVA = 151
EGG = 103
HATCHERY = 86
LAIR = 100
HIVE = 101
EXTRACTOR = 88
EXTRACTORRICH = 1995
SPAWNINGPOOL = 89
EVOLUTIONCHAMBER = 90
HYDRALISKDEN = 91
SPIRE = 92
INFESTATIONPIT = 94
ROACHWARREN = 97
SPINECRAWLER = 98
SPORECRAWLER = 99
QUEEN = 126
ROACH = 110
RAVAGER = 688
RAVAGERCOCOON = 687
HYDRALISK = 107
OVERSEER = 129
OVERSEERSIEGE = 1912
OVERLORDCOCOON = 128
CORRUPTOR = 112
CREEPTUMORBURROWED = 137
CREEPTUMORQUEEN = 138
CREEPTUMOR = 87
# F8/F9 Lurkers (overmatch posture only).
LURKERDENMP = 504
LURKERMP = 502
LURKERMPBURROWED = 503
LURKERMPEGG = 501

# Parent entries (104, 105, 106, 89) retained; remaining ids supply cost/pending metadata.
# 502 (Lurker) and 504 (Lurker Den) added for F8.
UNIT_TYPES = [104, 105, 106, 89, 86, 88, 90, 91, 92, 94, 97, 98, 99, 100, 101,
              107, 110, 112, 126, 129, 688, 502, 504]

# ---------------------------------------------------------------- ability / upgrade ids
INJECT_LARVA = 251
QUEEN_CREEP_TUMOR = 1694
TUMOR_CREEP_TUMOR = 1733
TRANSFUSION = 1664
CORROSIVE_BILE = 2338
# Morphs are issued as explicit ability casts (python-sc2: unit(AbilityId.X)).
MORPH_LAIR = 1216
MORPH_HIVE = 1218
MORPH_RAVAGER = 2330
MORPH_OVERSEER = 1448
# F8/F9: Hydralisk -> Lurker morph and Lurker burrow/unburrow (python-sc2 AbilityId
# MORPH_LURKER, BURROWDOWN_LURKER, BURROWUP_LURKER; ids.json).
MORPH_LURKER = 2332
BURROWDOWN_LURKER = 2108
BURROWUP_LURKER = 2110

GLIAL = 2
METABOLIC_BOOST = 66
MISSILE_1 = 59
MISSILE_2 = 60
MISSILE_3 = 61
ARMOR_1 = 56
ARMOR_2 = 57
ARMOR_3 = 58
GROOVED_SPINES = 134
MUSCULAR_AUGMENTS = 135
OVERLORD_SPEED = 62

TOWNHALL_TYPES = [86, 100, 101]
EXTRACTOR_TYPES = [88, 1995]
ARMY_TYPES = [105, 110, 688, 107, 112, 502, 503]
# True SC2 prices [minerals, vespene, supply]; Zergling is per larva (two units).
# 502 is the Hydralisk -> Lurker morph increment (50/100, +1 supply); 504 the Lurker Den.
COST = {104: [50, 0, 1], 105: [50, 0, 1], 106: [100, 0, 0], 110: [75, 25, 2],
        107: [100, 50, 2], 112: [150, 100, 2], 126: [150, 0, 2], 688: [25, 75, 1],
        129: [50, 50, 0], 86: [300, 0, 0], 88: [25, 0, 0], 89: [200, 0, 0],
        90: [75, 0, 0], 91: [100, 100, 0], 92: [200, 200, 0], 94: [100, 100, 0],
        97: [150, 0, 0], 98: [100, 0, 0], 99: [75, 0, 0], 100: [150, 100, 0],
        101: [200, 150, 0], 502: [50, 100, 1], 504: [100, 150, 0]}
UNIT_SUPPLY = {104: 1, 105: 0.5, 110: 2, 688: 3, 107: 2, 112: 2, 126: 2, 502: 3, 503: 3}
UPGRADE_COST = {2: [100, 100], 66: [100, 100], 59: [100, 100], 60: [150, 150],
                61: [200, 200], 56: [150, 150], 57: [225, 225], 58: [300, 300],
                134: [100, 100], 135: [100, 100], 62: [100, 100]}
# Research ability ids as reported in structure orders.
RESEARCH_ABILITY = {2: 216, 66: 1253, 59: 1192, 60: 1193, 61: 1194, 56: 1189,
                    57: 1190, 58: 1191, 134: 1282, 135: 1283, 62: 1223}
# Order ability -> unit type it produces (eggs, drones en route, morphs, hatch queues).
ABILITY_PRODUCES = {1342: 104, 1343: 105, 1344: 106, 1345: 107, 1351: 110, 1353: 112,
                    1632: 126, 1152: 86, 1154: 88, 1155: 89, 1156: 90, 1157: 91,
                    1158: 92, 1160: 94, 1165: 97, 1166: 98, 1167: 99, 1216: 100,
                    1218: 101, 2330: 688, 1448: 129, 1163: 504, 2332: 502}
CREATION_ABILITY = {86: 1152, 88: 1154, 89: 1155, 90: 1156, 91: 1157, 92: 1158,
                    94: 1160, 97: 1165, 98: 1166, 99: 1167, 504: 1163}

# Ground-combat strength per unit (calibration values, not resource value).
POWER = {105: 0.6, 9: 1.0, 8: 1.0, 110: 2.0, 118: 2.0, 688: 2.8, 690: 2.8, 107: 2.4,
         117: 2.4, 126: 1.8, 125: 1.8, 502: 3.5, 503: 4.5, 911: 3.5, 111: 1.5,
         127: 1.5, 108: 2.0, 112: 0.3, 114: 5.0, 113: 3.0, 109: 7.0, 131: 7.0,
         499: 1.5, 494: 2.0, 493: 2.0, 98: 3.0, 99: 0.5, 104: 0.15, 116: 0.15,
         119: 0.6, 115: 1.0, 289: 0.3, 489: 0.6, 693: 0.6}
# Anti-air strength used when the enemy shows air units.
AIR_POWER = {107: 2.4, 126: 2.0, 112: 2.2, 99: 3.0, 108: 2.0, 111: 1.0, 499: 0.5}
# Own weapons: [range, damage per volley, hits ground, hits air].
WEAPON = {105: [0.3, 5, 1, 0], 110: [4.0, 16, 1, 0], 688: [6.0, 16, 1, 0],
          107: [5.0, 12, 1, 1], 126: [5.0, 8, 1, 1], 112: [6.0, 14, 0, 1]}
TARGET_PRIORITY = {9: 9, 503: 9, 502: 8, 111: 8, 499: 8, 114: 7, 688: 7, 107: 7,
                   108: 6, 126: 6, 110: 6, 109: 6, 494: 6, 98: 5, 105: 4, 112: 4,
                   8: 4, 104: 3, 489: 3, 289: 2, 99: 2, 129: 2, 106: 1}
IGNORED_ENEMY = [151, 103, 12, 13, 14, 15, 16, 17]
CREEP_TUMOR_TYPES = [87, 137, 138]
NON_ARMY_ENEMY = [104, 116, 106, 129, 1912, 893, 128, 892, 151, 103, 12, 13, 14, 15, 16, 17]
ENEMY_ANTI_AIR = [126, 107, 99, 108, 112, 111, 499]
DETECTION_NEEDED = [502, 503, 911]

# Army-supply floor by game seconds (calibration): keeps enough units for the AI's
# early waves while the economy grows; adaptive raises are applied on top.
ARMY_FLOOR = [[0, 0], [150, 0], [165, 2], [240, 2], [270, 6], [300, 12], [330, 18],
              [360, 26], [420, 40], [480, 52], [600, 70], [720, 90], [900, 110]]
# C6 Roach/Ravager timing: army-supply floor while the first push is being built
# (calibration). Roaches from ~3:35 (Warren done), ~32 army supply by 5:15. After the
# push launches (or 7:00) the parent schedule above applies again.
TIMING_FLOOR = [[0, 0], [150, 0], [165, 2], [210, 2], [225, 4], [240, 8], [270, 14],
                [300, 24], [315, 30], [330, 34], [360, 38], [420, 44], [480, 52],
                [600, 70], [720, 90], [900, 110]]
TIMING_ATTACK_SUPPLY = 32.0
TIMING_DRONE_CAP = 38
TIMING_DEADLINE = 420

# S1 strong-opponent posture (calibration values). Visible enemy army power >= 34 at once
# was seen in all four parent losses (07/15 at 341-365 s, 14 at 365 s, 06 at 514 s) and in
# only two of the twenty parent wins (13 at 500 s, 23 at 619 s).
STRONG_POWER = 34.0
STRONG_DETECT_UNTIL = 900
# The visible-army peak estimate decays linearly to ESTIMATE_FLOOR_SHARE over
# ESTIMATE_DECAY_SECONDS when the army is not seen again.
ESTIMATE_DECAY_SECONDS = 360.0
ESTIMATE_FLOOR_SHARE = 0.4
# S2 economy under the posture.
STRONG_DRONE_CAP = 62
STRONG_LATE_DRONE_CAP = 70
STRONG_LATE_SECONDS = 900
STRONG_FLOOR_RATIO = 1.2
# S3 static defense and Queens.
STRONG_SPINES = 3
STRONG_EXTRA_QUEENS = 3
QUEEN_CAP = 10
# S4 attack gates.
STRONG_ATTACK_RATIO = 1.3
STRONG_MIN_ATTACK_SUPPLY = 36.0
STRONG_FALLBACK_SECONDS = 180.0
ATTRITION_RATIO = 0.55
COUNTER_MIN_PEAK = 15.0
COUNTER_MIN_POWER = 25.0
COUNTER_RATIO = 0.8
# S5 defense.
STRONG_DEFEND_START_RATIO = 1.0
# S6 drone evacuation.
EVACUATE_POWER = 6.0
EVACUATE_SECONDS = 20.0

# F1 overmatch posture (calibration values). A visible army of >= 40 POWER (about 20
# Roaches) before 7:30 was seen only in the parent's CheatInsane losses 07 (46.0 at 365 s)
# and 15 (46.4 at 341 s); the next highest in the other 22 games by 450 s was 34.4 (14).
OVERMATCH_POWER = 40.0
OVERMATCH_UNTIL = 450
# F2 attack gates under the posture.
OM_ATTACK_SUPPLY_USED = 190
OM_ATTACK_RATIO = 1.2
OM_COUNTER_SUPPLY_USED = 185
OM_ATTRITION_RATIO = 0.7
OM_PEAK_WINDOW = 180.0
OM_PEAK_BUCKET = 10.0
# F3/F4 Spine walls: Spines per forward base start at 3 and grow by one every
# OM_SPINE_INTERVAL seconds to 7 at the front base and 4 at other forward bases.
OM_SPINES_START = 3
OM_SPINES_FRONT = 7
OM_SPINES_OTHER = 4
OM_SPINE_INTERVAL = 60.0
OM_SPINE_SLOTS = [[6.0, 0.0], [6.0, 3.5], [6.0, -3.5], [5.0, 7.0], [5.0, -7.0],
                  [8.5, 1.75], [8.5, -1.75]]
# F6 each ready forward Spine replaces this much army supply in the army floor.
OM_SPINE_CREDIT = 1.5
# F7 Queens.
OM_EXTRA_QUEENS = 5
OM_QUEEN_CAP = 12
# F8 Lurkers: up to half of the Hydralisk line, at most OM_LURKER_CAP.
OM_LURKER_CAP = 10
# F9 Lurker control.
LURKER_RANGE = 8.0
LURKER_UNBURROW_SECONDS = 4.0
LURKER_RECAST_SECONDS = 2.0
# F6 gas-to-mineral rebalancing under the posture.
OM_GAS_SAVE_ON = 500
OM_GAS_SAVE_OFF = 200


# ================================================================ generic helpers
def result(status, state, intents):
    return {'status': status, 'state': state, 'intents': intents}


def sqrt(value):
    if value <= 0:
        return 0.0
    guess = value if value > 1 else 1.0
    for step in range(40):
        better = 0.5 * (guess + value / guess)
        if abs(better - guess) < 1e-4:
            return better
        guess = better
    return guess


def d2(left, right):
    dx = left['x'] - right['x']
    dy = left['y'] - right['y']
    return dx * dx + dy * dy


def dist(left, right):
    return sqrt(d2(left, right))


def xy(x, y):
    return {'x': float(x), 'y': float(y)}


def toward(origin, goal, distance):
    dx = goal['x'] - origin['x']
    dy = goal['y'] - origin['y']
    length = sqrt(dx * dx + dy * dy)
    if length < 0.01:
        return xy(origin['x'], origin['y'])
    return xy(origin['x'] + dx * distance / length, origin['y'] + dy * distance / length)


def point_target(obs, where):
    width = obs['map']['width']
    height = obs['map']['height']
    return {'kind': 'point', 'x': min(max(float(where['x']), 1.0), width - 1.5),
            'y': min(max(float(where['y']), 1.0), height - 1.5)}


def unit_target(unit):
    return {'kind': 'unit', 'tag': unit['tag']}


def centroid(units):
    if not units:
        return None
    return xy(sum(unit['x'] for unit in units) / len(units), sum(unit['y'] for unit in units) / len(units))


def nearest(units, where):
    best = None
    best_d = 0
    for unit in units:
        value = d2(unit, where)
        if best is None or value < best_d or (value == best_d and unit['tag'] < best['tag']):
            best = unit
            best_d = value
    return best


def within(units, where, radius):
    limit = radius * radius
    return [unit for unit in units if d2(unit, where) <= limit]


def first_order(unit):
    if unit['orders']:
        return unit['orders'][0]
    return None


def order_ability(unit):
    order = first_order(unit)
    return order['ability_id'] if order else 0


def order_point(unit):
    order = first_order(unit)
    if order and order['target'] and order['target']['kind'] == 'point':
        return order['target']
    return None


def order_unit_tag(unit):
    order = first_order(unit)
    if order and order['target'] and order['target']['kind'] == 'unit':
        return order['target']['tag']
    return 0


def is_ready(unit):
    return unit['build_progress'] >= 1.0


def interpolate(table, value):
    previous = table[0]
    for row in table:
        if value <= row[0]:
            if row[0] == previous[0]:
                return row[1]
            share = (value - previous[0]) / (row[0] - previous[0])
            return previous[1] + share * (row[1] - previous[1])
        previous = row
    return table[-1][1]


# ================================================================ per-tick index
def index_of(obs, state):
    """Build the shared per-tick index once; every leaf reads the same object."""
    idx = obs.get('policy_index')
    if idx is None:
        idx = build_index(obs, state)
        obs['policy_index'] = idx
    return idx


def build_index(obs, state):
    by_type = {}
    order_counts = {}
    for unit in obs['own_units']:
        by_type.setdefault(unit['unit_type'], []).append(unit)
        for order in unit['orders']:
            ability = order['ability_id']
            order_counts[ability] = order_counts.get(ability, 0) + 1
    own_tags = {}
    for unit in obs['own_units']:
        own_tags[unit['tag']] = unit
    townhalls = []
    for kind in TOWNHALL_TYPES:
        townhalls.extend(by_type.get(kind, []))
    townhalls.sort(key=lambda unit: unit['tag'])
    ready_halls = [unit for unit in townhalls if is_ready(unit)]
    extractors = by_type.get(EXTRACTOR, []) + by_type.get(EXTRACTORRICH, [])
    minerals = [unit for unit in obs['neutral_units'] if unit['mineral_contents'] > 0]
    geysers = [unit for unit in obs['neutral_units'] if unit['vespene_contents'] > 0]
    enemies = [unit for unit in obs['enemy_units'] if unit['unit_type'] not in IGNORED_ENEMY]
    enemy_structures = [unit for unit in enemies if unit['is_structure']]
    enemy_army = [unit for unit in enemies
                  if not unit['is_structure'] and unit['unit_type'] not in NON_ARMY_ENEMY]
    enemy_workers = [unit for unit in enemies if unit['unit_type'] in (104, 116)]
    army = []
    for kind in ARMY_TYPES:
        army.extend(by_type.get(kind, []))
    army.sort(key=lambda unit: unit['tag'])
    start = obs['map']['start']
    enemy_start = obs['map']['enemy_starts'][0] if obs['map']['enemy_starts'] else obs['map']['center']
    bases = []
    for hall in ready_halls:
        patches = within(minerals, hall, 10)
        gas = [ext for ext in extractors if d2(ext, hall) <= 100]
        bases.append({'hall': hall, 'patches': patches, 'extractors': gas})
    idx = {
        'now': obs['game_seconds'],
        'by_type': by_type,
        'own_tags': own_tags,
        'order_counts': order_counts,
        'townhalls': townhalls,
        'ready_halls': ready_halls,
        'bases': bases,
        'extractors': extractors,
        'minerals': minerals,
        'geysers': geysers,
        'enemies': enemies,
        'enemy_structures': enemy_structures,
        'enemy_army': enemy_army,
        'enemy_workers': enemy_workers,
        'army': army,
        'start': start,
        'enemy_start': enemy_start,
        'claimed': {},
        'budget': {'m': float(obs['minerals']), 'g': float(obs['vespene']), 's': float(obs['supply_left'])},
        'larvae': sorted(by_type.get(LARVA, []), key=lambda unit: unit['tag']),
        'threat': {'power': 0.0, 'count': 0, 'point': None, 'level': 'none', 'air': 0.0, 'inside': 0, 'units': []},
        'rally': None,
        'notes': [],
        'empty_halls': {},
        'expand_touched': False,
        'enemy_visible_power': 0.0,
        'evac_halls': {},
    }
    return idx


def own(idx, kind):
    return idx['by_type'].get(kind, [])


def ready_count(idx, kind):
    return len([unit for unit in own(idx, kind) if is_ready(unit)])


def has_ready(idx, kind):
    for unit in own(idx, kind):
        if is_ready(unit):
            return True
    return False


def pending_orders(idx, kind):
    total = 0
    for ability in ABILITY_PRODUCES:
        if ABILITY_PRODUCES[ability] == kind:
            total += idx['order_counts'].get(ability, 0)
    return total


def build_records(state, kind):
    """Requests whose build order was issued; a pre-moving drone is not yet a structure."""
    return len([key for key in state['builds'] if state['builds'][key]['type'] == kind
                and state['builds'][key]['status'] == 'ordered'])


def structure_total(idx, state, kind):
    """Existing (any progress) structures plus outstanding build requests."""
    if kind == HATCHERY:
        return len(idx['townhalls']) + build_records(state, HATCHERY)
    if kind == EXTRACTOR:
        return len(idx['extractors']) + build_records(state, EXTRACTOR)
    return len(own(idx, kind)) + build_records(state, kind)


def lair_tech(idx):
    return has_ready(idx, LAIR) or has_ready(idx, HIVE)


def lair_started(idx):
    return len(own(idx, LAIR)) + len(own(idx, HIVE)) + idx['order_counts'].get(1216, 0) > 0


def drone_total(idx):
    return len(own(idx, DRONE)) + idx['order_counts'].get(1342, 0)


def army_supply(idx):
    total = 0.0
    for unit in idx['army']:
        total += UNIT_SUPPLY.get(unit['unit_type'], 2)
    return total


def army_supply_with_pending(idx):
    total = army_supply(idx)
    total += idx['order_counts'].get(1343, 0) * 1.0
    total += idx['order_counts'].get(1351, 0) * 2.0
    total += idx['order_counts'].get(1345, 0) * 2.0
    total += idx['order_counts'].get(1353, 0) * 2.0
    total += len(own(idx, RAVAGERCOCOON)) * 3.0
    total += len(own(idx, LURKERMPEGG)) * 3.0
    return total


def claim(idx, tag):
    if tag in idx['claimed']:
        return False
    idx['claimed'][tag] = True
    return True


def is_claimed(idx, tag):
    return tag in idx['claimed']


def can_spend(idx, minerals, vespene, supply):
    """C3: a resource the item does not cost never blocks it (a Lair/upgrade gas
    reservation used to drive the gas budget negative and block Drones, Zerglings,
    Queens and Overlords)."""
    budget = idx['budget']
    if minerals > 0 and budget['m'] < minerals:
        return False
    if vespene > 0 and budget['g'] < vespene:
        return False
    if supply > 0 and budget['s'] < supply:
        return False
    return True


def live_extractors(idx):
    """C3: extractors that still hold gas or are still building; depleted ones mine nothing."""
    return [ext for ext in idx['extractors'] if ext['vespene_contents'] > 0 or not is_ready(ext)]


def spend(idx, minerals, vespene, supply):
    budget = idx['budget']
    budget['m'] -= minerals
    budget['g'] -= vespene
    budget['s'] -= supply


def reserve(idx, minerals, vespene):
    budget = idx['budget']
    budget['m'] -= minerals
    budget['g'] -= vespene


def own_power(units, upgrades_bonus):
    total = 0.0
    for unit in units:
        base = POWER.get(unit['unit_type'], 0.0)
        if unit['health_max'] > 0:
            base = base * (0.4 + 0.6 * unit['health'] / unit['health_max'])
        total += base
    return total * upgrades_bonus


def enemy_power(units):
    total = 0.0
    for unit in units:
        total += POWER.get(unit['unit_type'], 0.0)
    return total


def upgrade_bonus(obs):
    levels = 0
    for upgrade in obs['upgrades']:
        if upgrade in (MISSILE_1, MISSILE_2, MISSILE_3, ARMOR_1, ARMOR_2, ARMOR_3):
            levels += 1
    return 1.0 + 0.06 * levels


# ================================================================ map geometry
def expansion_sites(obs):
    return obs['map']['expansions']


def enemy_natural(obs):
    enemy_start = obs['map']['enemy_starts'][0]
    candidates = [site for site in expansion_sites(obs) if d2(site, enemy_start) > 16]
    return nearest(candidates, enemy_start) if candidates else enemy_start


def own_natural(obs):
    sites = expansion_sites(obs)
    if len(sites) >= 2:
        return sites[1]
    return obs['map']['start']


def site_index(obs, where):
    sites = expansion_sites(obs)
    best = -1
    best_d = 0
    for position, site in enumerate(sites):
        value = d2(site, where)
        if best < 0 or value < best_d:
            best = position
            best_d = value
    return best


def occupied_by_us(idx, site):
    for hall in idx['townhalls']:
        if d2(hall, site) <= 64:
            return True
    return False


def mineral_direction_point(idx, hall, distance):
    """Point on the far side of a townhall from its mineral line (building space)."""
    patches = within(idx['minerals'], hall, 10)
    center = centroid(patches)
    if center is None:
        return xy(hall['x'], hall['y'])
    return toward(hall, xy(2 * hall['x'] - center['x'], 2 * hall['y'] - center['y']), distance)


def main_hall(idx):
    start = idx['start']
    if not idx['townhalls']:
        return None
    return nearest(idx['townhalls'], start)


def front_hall(idx):
    halls = idx['ready_halls'] or idx['townhalls']
    if not halls:
        return None
    return nearest(halls, idx['enemy_start'])


def rally_point(obs, idx):
    """Army staging point in front of the forward base; falls back into the main when
    a stronger enemy force stands on it (prevents reinforcements trickling into it)."""
    if idx.get('rally') is not None:
        return idx['rally']
    spot = forward_rally(obs, idx)
    if idx.get('strong') and len(idx['ready_halls']) >= 2:
        # S5: stage between the forward Hatchery and its Spines, on our creep.
        front = front_hall(idx)
        if front is not None:
            spot = toward(front, idx['enemy_start'], 3)
    hostile = enemy_power(within(idx['enemy_army'], spot, 16))
    if hostile >= 4 and hostile > 0.8 * own_power(idx['army'], 1.0):
        hall = main_hall(idx)
        if hall is not None:
            spot = toward(hall, own_natural(obs), 5)
    idx['rally'] = spot
    return spot


def forward_rally(obs, idx):
    front = front_hall(idx)
    if front is None:
        return xy(obs['map']['start']['x'], obs['map']['start']['y'])
    natural = own_natural(obs)
    if d2(front, idx['start']) < 36 and len(idx['townhalls']) >= 1:
        front = natural
    return toward(front, obs['map']['center'], 8)


# ================================================================ memory and threat
def observe(obs, state):
    """Per-tick bookkeeping: index, enemy memory, threat, phase, state pruning."""
    idx = index_of(obs, state)
    track_empty_halls(obs, state, idx)
    remember_enemies(obs, state, idx)
    update_enemy_estimate(obs, state, idx)
    forget_cleared_structures(obs, state, idx)
    mark_visited_sites(obs, state, idx)
    update_flags(obs, state, idx)
    idx['strong'] = strong_enemy(state)
    idx['overmatch'] = overmatch(state)
    track_overmatch_peak(state, idx)
    compute_threat(obs, state, idx)
    update_evacuations(obs, state, idx)
    resolve_build_requests(obs, state, idx)
    resolve_research_requests(obs, state, idx)
    reserve_outstanding_builds(state, idx)
    update_phase(obs, state, idx)
    prune_state(obs, state, idx)
    return result('SUCCESS', state, [])


EMPTY_HALL_SECONDS = 8.0


def track_empty_halls(obs, state, idx):
    """C1: a ready townhall counts as mined out only after it has shown no mineral patch
    within 10 for EMPTY_HALL_SECONDS. The tick a Hatchery finishes its patches can be
    missing from the observation; the parent then treated the new natural as depleted,
    pre-moved a third-base drone and held 300 minerals for 60 s (trace 06, 148.9-209 s).

    state['hall_empty'][tag] = first time seen without patches; entries are removed when
    patches are seen again or the townhall no longer exists (prune_state)."""
    now = idx['now']
    table = state['hall_empty']
    empty = {}
    for hall in idx['ready_halls']:
        key = str(hall['tag'])
        if within(idx['minerals'], hall, 10):
            table.pop(key, None)
            continue
        since = table.get(key)
        if since is None:
            table[key] = now
            since = now
        if now - since >= EMPTY_HALL_SECONDS:
            empty[hall['tag']] = True
    idx['empty_halls'] = empty


def remember_enemies(obs, state, idx):
    now = idx['now']
    memory = state['enemy_structures']
    for unit in idx['enemy_structures']:
        if unit['unit_type'] in CREEP_TUMOR_TYPES:
            continue
        memory[str(unit['tag'])] = [unit['unit_type'], unit['x'], unit['y'], now]
    seen = state['enemy_units']
    counts = {}
    for unit in idx['enemy_army'] + idx['enemy_workers']:
        seen[str(unit['tag'])] = [unit['unit_type'], unit['x'], unit['y'], now]
        counts[unit['unit_type']] = counts.get(unit['unit_type'], 0) + 1
    peak = state['enemy_peak']
    for kind in counts:
        key = str(kind)
        if counts[kind] > peak.get(key, 0):
            peak[key] = counts[kind]
    for key in list(seen.keys()):
        if now - seen[key][3] > 45:
            seen.pop(key)


def forget_cleared_structures(obs, state, idx):
    """A remembered structure whose spot is in our sight but not visible is gone."""
    if obs['iteration'] % 3 != 0:
        return
    memory = state['enemy_structures']
    if not memory:
        return
    visible = {}
    for unit in idx['enemy_structures']:
        visible[str(unit['tag'])] = True
    watchers = [unit for unit in obs['own_units'] if not unit['is_structure'] and unit['unit_type'] not in (LARVA, EGG)]
    for key in list(memory.keys()):
        if key in visible:
            continue
        spot = xy(memory[key][1], memory[key][2])
        for unit in watchers:
            if d2(unit, spot) <= 36:
                memory.pop(key)
                break


def mark_visited_sites(obs, state, idx):
    if obs['iteration'] % 6 != 0:
        return
    sites = expansion_sites(obs)
    movers = [unit for unit in obs['own_units'] if not unit['is_structure'] and unit['unit_type'] not in (LARVA, EGG)]
    for position, site in enumerate(sites):
        for unit in movers:
            if d2(unit, site) <= 64:
                state['visited'][str(position)] = idx['now']
                break


def enemy_structure_near(state, where, radius):
    limit = radius * radius
    for key in state['enemy_structures']:
        row = state['enemy_structures'][key]
        if d2(xy(row[1], row[2]), where) <= limit:
            return True
    return False


def remembered_army(state, now, window):
    rows = []
    for key in state['enemy_units']:
        row = state['enemy_units'][key]
        if now - row[3] <= window and row[0] not in (104, 116):
            rows.append(row)
    return rows


def remembered_power(state, now):
    total = 0.0
    for row in remembered_army(state, now, 45):
        total += POWER.get(row[0], 0.0)
    return total


def update_enemy_estimate(obs, state, idx):
    """S1: keep the largest enemy army power observed (state['enemy_est'] = {'peak',
    'time'}): the army visible at once or the distinct units remembered from the last
    45 s, whichever is larger. One fixed-size record, overwritten in place."""
    visible = enemy_power(idx['enemy_army'])
    idx['enemy_visible_power'] = visible
    observed = max(visible, remembered_power(state, idx['now']))
    record = state['enemy_est']
    if observed >= decayed_peak(record, idx['now']):
        record['peak'] = observed
        record['time'] = idx['now']


def decayed_peak(record, now):
    age = max(0.0, now - record['time'])
    share = max(ESTIMATE_FLOOR_SHARE, 1.0 - age / ESTIMATE_DECAY_SECONDS)
    return record['peak'] * share


def enemy_estimate(state, now):
    """S1: lower bound of the enemy field army in POWER units: the decayed visible peak
    or the units remembered from the last 45 s, whichever is larger."""
    return max(decayed_peak(state['enemy_est'], now), remembered_power(state, now))


def strong_enemy(state):
    return 'strong_enemy' in state['flags']


def overmatch(state):
    """F1: sticky overmatch (fortress) posture; implies strong_enemy."""
    return 'overmatch' in state['flags']


def track_overmatch_peak(state, idx):
    """F2: under the posture keep the largest visible enemy army power per 10 s bucket
    for the last OM_PEAK_WINDOW seconds (no time decay inside the window). Buckets older
    than the window are deleted here, so state['om_peak'] holds at most 19 entries."""
    if not overmatch(state):
        return
    now = idx['now']
    table = state['om_peak']
    key = str(int(now // OM_PEAK_BUCKET))
    visible = idx.get('enemy_visible_power', 0.0)
    if visible > table.get(key, 0.0):
        table[key] = visible
    oldest = int((now - OM_PEAK_WINDOW) // OM_PEAK_BUCKET)
    for bucket in list(table.keys()):
        if int(bucket) < oldest:
            table.pop(bucket)


def recent_enemy_peak(state):
    """F2: the largest enemy army seen at once within OM_PEAK_WINDOW."""
    best = 0.0
    for key in state['om_peak']:
        best = max(best, state['om_peak'][key])
    return best


def update_flags(obs, state, idx):
    """Sticky adaptation flags derived from observations (with first-seen time)."""
    now = idx['now']
    flags = state['flags']
    lings = len([unit for unit in idx['enemy_army'] if unit['unit_type'] == ZERGLING])
    banes = len([unit for unit in idx['enemy_army'] if unit['unit_type'] in (9, 8, 115)])
    roaches = len([unit for unit in idx['enemy_army'] if unit['unit_type'] in (110, 118, 688)])
    air = [unit for unit in idx['enemy_army'] if unit['is_flying']]
    if now < 270 and lings >= 6 and 'early_pressure' not in flags:
        flags['early_pressure'] = now
    if now < 330 and roaches >= 5 and 'roach_pressure' not in flags:
        flags['roach_pressure'] = now
    if banes >= 4 and 'banelings' not in flags:
        flags['banelings'] = now
    mutas = len([unit for unit in air if unit['unit_type'] == 108])
    if mutas >= 2 and 'air' not in flags:
        flags['air'] = now
    # S1: a large enemy army seen at once switches to the strong-opponent posture.
    if 'strong_enemy' not in flags and now <= STRONG_DETECT_UNTIL \
            and idx.get('enemy_visible_power', 0.0) >= STRONG_POWER:
        flags['strong_enemy'] = now
    # F1: a still larger army seen this early marks an opponent whose economy we cannot
    # match (CheatInsane-like); the fortress posture replaces the attack cycle.
    if 'overmatch' not in flags and now <= OVERMATCH_UNTIL \
            and idx.get('enemy_visible_power', 0.0) >= OVERMATCH_POWER:
        flags['overmatch'] = now
        if 'strong_enemy' not in flags:
            flags['strong_enemy'] = now
    # S7: Infestors (Fungal Growth) punish Zerglings like Banelings do.
    infestors = len([unit for unit in idx['enemy_army'] if unit['unit_type'] in (111, 127)])
    if infestors >= 2 and 'infestors' not in flags:
        flags['infestors'] = now
    for unit in idx['enemy_structures']:
        if unit['unit_type'] in (92, 102) and 'air' not in flags:
            flags['air'] = now
        if unit['unit_type'] == 504 and 'lurkers' not in flags:
            flags['lurkers'] = now
        if unit['unit_type'] == 102 and 'broodlords' not in flags:
            flags['broodlords'] = now
    for unit in idx['enemy_army']:
        if unit['unit_type'] in DETECTION_NEEDED and 'lurkers' not in flags:
            flags['lurkers'] = now
        if unit['unit_type'] in (114, 113) and 'broodlords' not in flags:
            flags['broodlords'] = now
    if idx['enemy_start'] is not None and 'main_cleared' not in flags and now > 240:
        main_known = enemy_structure_near(state, idx['enemy_start'], 14)
        seen_recently = state['visited'].get(str(site_index(obs, idx['enemy_start'])), -1000)
        if not main_known and now - seen_recently < 5 and len(idx['enemy_structures']) == 0:
            flags['main_cleared'] = now


def compute_threat(obs, state, idx):
    """Enemy units in our territory: within 26 of a townhall or 14 of another structure.

    'inside' marks enemies within 10 of any own structure (actively hitting the base)."""
    halls = idx['townhalls']
    if not halls:
        return
    structures = [unit for unit in obs['own_units'] if unit['is_structure']
                  and unit['unit_type'] not in (CREEPTUMORBURROWED, CREEPTUMORQUEEN, CREEPTUMOR)]
    attackers = []
    inside = []
    air = 0.0
    for unit in idx['enemy_army'] + idx['enemy_workers']:
        near = False
        for hall in halls:
            if d2(unit, hall) <= 676:
                near = True
                break
        close = False
        for building in structures:
            gap = d2(unit, building)
            if gap <= 196:
                near = True
            if gap <= 100:
                close = True
                break
        if near:
            attackers.append(unit)
            if unit['is_flying']:
                air += POWER.get(unit['unit_type'], 0.0)
        if close:
            inside.append(unit)
    power = enemy_power(attackers)
    threat = idx['threat']
    threat['power'] = power
    threat['count'] = len(attackers)
    threat['air'] = air
    threat['units'] = attackers
    threat['inside'] = len(inside)
    if attackers:
        threat['point'] = centroid(inside) if inside else centroid(attackers)
    level = 'none'
    if power >= 1.0:
        level = 'low'
    if power >= 4.0:
        level = 'high'
    threat['level'] = level
    if level != 'none':
        state['last_threat'] = idx['now']


def update_evacuations(obs, state, idx):
    """S6: a base whose hall has >= EVACUATE_POWER enemy army within 12 while the army is
    not fighting there (no defensive engagement, or less than half the local enemy power
    in own army within 20) is evacuated for EVACUATE_SECONDS. state['evac'][hall tag] =
    expiry time; prune_state removes expired entries and dead halls."""
    now = idx['now']
    evac = state['evac']
    if idx['threat']['level'] == 'high' and idx['enemy_army']:
        field = field_army(state, idx)
        engaged = defence_engage(obs, state, idx)
        for base in idx['bases']:
            hall = base['hall']
            local = enemy_power(within(idx['enemy_army'], hall, 12))
            if local < EVACUATE_POWER:
                continue
            defenders = own_power(within(field, hall, 20), 1.0)
            if engaged and defenders >= 0.5 * local:
                continue
            evac[str(hall['tag'])] = now + EVACUATE_SECONDS
    active = {}
    for key in evac:
        if evac[key] > now:
            active[int(key)] = True
    idx['evac_halls'] = active


def update_phase(obs, state, idx):
    now = idx['now']
    phase = state['phase']
    if phase == 'opening' and (has_ready(idx, SPAWNINGPOOL) or now >= 150):
        phase = 'early_game'
    if phase == 'early_game' and (now >= 330 or (lair_started(idx) and len(idx['townhalls']) >= 3)):
        phase = 'mid_game'
    if phase == 'mid_game' and (now >= 720 or obs['supply_used'] >= 170):
        phase = 'late_game'
    if phase == 'late_game':
        cleared = 'main_cleared' in state['flags'] and not state['enemy_structures']
        depleted = now >= 900 and len(active_bases(idx)) <= 2
        if now >= 1320 or cleared or depleted:
            phase = 'end_game'
    if phase != state['phase']:
        state['phase'] = phase
        state['phase_since'] = now


def prune_state(obs, state, idx):
    """Delete records that can never be read again (dead tags, expired timers)."""
    alive = idx['own_tags']
    # F9: 'lurk' (Lurker tag -> burrow timers) is keyed by own tags like the others.
    for name in ('roles', 'inject', 'bile', 'tumors', 'transfuse', 'hall_empty', 'lurk'):
        table = state[name]
        for key in list(table.keys()):
            if int(key) not in alive:
                table.pop(key)
    for key in list(state['inject'].keys()):
        if state['inject'][key] not in alive:
            state['inject'].pop(key)
    now = idx['now']
    state['creep_fail'] = [row for row in state['creep_fail'] if row[2] > now]
    for key in list(state['site_block'].keys()):
        if state['site_block'][key] <= now:
            state['site_block'].pop(key)
    # S6: evacuation records end when they expire or their townhall dies.
    for key in list(state['evac'].keys()):
        if state['evac'][key] <= now or int(key) not in alive:
            state['evac'].pop(key)


# ================================================================ construction requests
def resolve_build_requests(obs, state, idx):
    """Confirm, fail or time out outstanding structure requests."""
    now = idx['now']
    for key in list(state['builds'].keys()):
        record = state['builds'][key]
        kind = record['type']
        if kind == HATCHERY:
            current = len(idx['townhalls'])
        elif kind == EXTRACTOR:
            current = len(idx['extractors'])
        else:
            current = len(own(idx, kind))
        if current > record['count_before']:
            state['builds'].pop(key)
            state['build_fail'].pop(key, None)
            continue
        drone = idx['own_tags'].get(record['drone'])
        failed = False
        if drone is None:
            failed = True
        elif record['status'] == 'moving':
            # C1: 40 s covers the longest drone walk to a new base (parent 60 s).
            if now - record['issued'] > 40:
                failed = True
        else:
            building = order_ability(drone) == CREATION_ABILITY.get(kind, -1)
            if not building and now - record['issued'] > 1.6:
                failed = True
            if now - record['issued'] > 45:
                failed = True
        if failed:
            state['builds'].pop(key)
            state['build_fail'][key] = state['build_fail'].get(key, 0) + 1
            if key.startswith('H:') and state['build_fail'][key] >= 3:
                state['site_block'][key[2:]] = now + 60
                state['build_fail'].pop(key)
            if (key.startswith('F:') or key.startswith('K:') or key == 'G:front') \
                    and state['build_fail'][key] >= 3:
                # S3: a forward Spine/Spore that cannot be placed stops blocking the
                # wishlist (and its reservation) for 60 s.
                state['front_block'] = now + 60
                state['build_fail'].pop(key)
    if len(state['build_fail']) > 40:
        state['build_fail'] = {}


def reserve_outstanding_builds(state, idx):
    """Money for a structure is deducted on placement, so reserve it while the drone travels."""
    for key in state['builds']:
        record = state['builds'][key]
        cost = COST[record['type']]
        reserve(idx, cost[0], cost[1])
        claim(idx, record['drone'])


def active_bases(idx):
    """Ready or building townhalls that still have mineral patches (or no vision yet).

    C1: a ready hall is excluded only when track_empty_halls confirmed it empty for
    EMPTY_HALL_SECONDS, or when it shows 1-2 patches (nearly mined out)."""
    result_list = []
    empty = idx['empty_halls']
    for hall in idx['townhalls']:
        if is_ready(hall):
            if hall['tag'] in empty:
                continue
            patches = within(idx['minerals'], hall, 10)
            if 0 < len(patches) < 3:
                continue
        result_list.append(hall)
    return result_list


def builder_for(idx, where):
    candidates = []
    for drone in own(idx, DRONE):
        if is_claimed(idx, drone['tag']):
            continue
        ability = order_ability(drone)
        if ability in (1183, 0, 3666) or drone['is_idle']:
            candidates.append(drone)
    if not candidates:
        candidates = [drone for drone in own(idx, DRONE) if not is_claimed(idx, drone['tag'])
                      and order_ability(drone) not in CREATION_ABILITY.values()]
    return nearest(candidates, where)


def issue_build(obs, state, idx, key, kind, where, placement, preferred, intents):
    """Request a structure at a point; reserves cost until confirmed or failed.

    preferred is the tag of a drone already sent ahead (0 when none)."""
    cost = COST[kind]
    drone = idx['own_tags'].get(preferred) if preferred else None
    if drone is None:
        drone = builder_for(idx, where)
    if drone is None:
        return False
    if not can_spend(idx, cost[0], cost[1], 0):
        return False
    count_before = len(idx['townhalls']) if kind == HATCHERY else len(own(idx, kind))
    spend(idx, cost[0], cost[1], 0)
    claim(idx, drone['tag'])
    state['builds'][key] = {'type': kind, 'drone': drone['tag'], 'issued': idx['now'],
                            'count_before': count_before, 'status': 'ordered',
                            'x': where['x'], 'y': where['y']}
    intents.append({'kind': 'build', 'unit_tag': drone['tag'], 'unit_type': kind,
                    'target': point_target(obs, where), 'placement': placement})
    return True


def issue_extractor(obs, state, idx, geyser, intents):
    key = 'E:' + str(geyser['tag'])
    if key in state['builds']:
        return False
    cost = COST[EXTRACTOR]
    if not can_spend(idx, cost[0], 0, 0):
        return False
    drone = builder_for(idx, geyser)
    if drone is None:
        return False
    spend(idx, cost[0], 0, 0)
    claim(idx, drone['tag'])
    state['builds'][key] = {'type': EXTRACTOR, 'drone': drone['tag'], 'issued': idx['now'],
                            'count_before': len(idx['extractors']), 'status': 'ordered',
                            'x': geyser['x'], 'y': geyser['y']}
    intents.append({'kind': 'build', 'unit_tag': drone['tag'], 'unit_type': EXTRACTOR,
                    'target': unit_target(geyser)})
    return True


def free_geysers(idx):
    taken = idx['extractors'] + [unit for unit in idx['enemy_structures'] if unit['unit_type'] in EXTRACTOR_TYPES]
    found = []
    for hall in idx['ready_halls']:
        for geyser in within(idx['geysers'], hall, 10):
            used = False
            for ext in taken:
                if d2(ext, geyser) <= 2.25:
                    used = True
                    break
            if not used:
                found.append([d2(geyser, idx['start']), geyser['tag'], geyser])
    found.sort(key=lambda row: (row[0], row[1]))
    return [row[2] for row in found]


def choose_expansion(obs, state, idx):
    """Nearest safe free base location, biased away from the enemy start."""
    sites = expansion_sites(obs)
    enemy_start = idx['enemy_start']
    best = None
    best_score = 0
    for position, site in enumerate(sites):
        if occupied_by_us(idx, site):
            continue
        if d2(site, enemy_start) < 400:
            continue
        if str(position) in state['site_block']:
            continue
        if str(position) in state['depleted']:
            continue
        if enemy_structure_near(state, site, 12):
            continue
        if within(idx['enemy_army'], site, 14):
            continue
        score = dist(site, idx['start']) - 0.35 * dist(site, enemy_start)
        if best is None or score < best_score:
            best = position
            best_score = score
    return best


def mark_depleted_sites(obs, state, idx):
    """A townhall site we can see with no minerals left is removed from expansion choices."""
    sites = expansion_sites(obs)
    for hall in idx['ready_halls']:
        if hall['tag'] not in idx['empty_halls']:
            continue
        position = site_index(obs, hall)
        if position >= 0 and d2(sites[position], hall) <= 36:
            state['depleted'][str(position)] = True


def wanted_bases(obs, state, idx):
    now = idx['now']
    drones = drone_total(idx)
    # Parent schedule: the third Hatchery (~4:30) adds larvae for the Roach timing and
    # mining space for the post-timing drone phase.
    wanted = 2
    if drones >= 30 or now >= 270:
        wanted = 3
    if drones >= 52 or now >= 540:
        wanted = 4
    if now >= 780:
        wanted = 5
    if now >= 1080 and obs['minerals'] >= 800:
        wanted = 6
    return wanted


def extractor_goal(idx, drones):
    """Live extractors wanted (parent schedule). C3: from 11:00 with 56+ drones every
    active base keeps both geysers (max 12), so mined-out geysers are replaced."""
    gas_goal = 3
    if drones >= 44 and lair_started(idx):
        gas_goal = 4
    if drones >= 54:
        gas_goal = 5
    if drones >= 60:
        gas_goal = 6
    if drones >= 66 and len(active_bases(idx)) >= 4:
        gas_goal = 8
    if drones >= 56 and idx['now'] >= 660:
        gas_goal = max(gas_goal, min(2 * len(active_bases(idx)), 12))
    return gas_goal


def structure_wishlist(obs, state, idx):
    """Ordered structure goals; the first unaffordable one reserves its cost."""
    now = idx['now']
    supply = obs['supply_used']
    drones = drone_total(idx)
    flags = state['flags']
    pressure = 'early_pressure' in flags or 'roach_pressure' in flags
    halls_total = structure_total(idx, state, HATCHERY)
    pool_total = structure_total(idx, state, SPAWNINGPOOL)
    pool_ready = has_ready(idx, SPAWNINGPOOL)
    extractor_total = structure_total(idx, state, EXTRACTOR)
    warren_total = structure_total(idx, state, ROACHWARREN)
    items = []
    # B3 natural Hatchery at 16 supply (diagnostic ~1:20); timeout fallback 95 s.
    if halls_total < 2 and (supply >= 16 or now >= 95) and not (pressure and pool_total == 0):
        items.append(['expand', HATCHERY])
    # B4 first Extractor after the natural is placed.
    if extractor_total == 0 and halls_total >= 2 and supply >= 16:
        items.append(['extractor', EXTRACTOR])
    # B5 Spawning Pool at 17 supply, or by 110 s regardless of the hatchery.
    if pool_total == 0 and ((halls_total >= 2 and supply >= 17) or now >= 110 or pressure):
        items.append(['tech', SPAWNINGPOOL])
    # C4 Roach Warren as soon as the Pool finishes (parent: 26 drones or 2:55).
    if pool_ready and warren_total == 0:
        items.append(['tech', ROACHWARREN])
    # Spine at the natural against early pressure.
    if pool_ready and pressure and now < 420 and structure_total(idx, state, SPINECRAWLER) < 1 and len(idx['ready_halls']) >= 2:
        items.append(['spine', SPINECRAWLER])
    # Extractors 2-3 (parent: 28 / 36 drones; the first geyser's bank covers the
    # timing's early Roaches, a simulator run with the second at the Warren floated
    # 400-950 gas).
    if warren_total >= 1 and ((drones >= 28 and extractor_total < 2) or (drones >= 36 and extractor_total < 3)):
        items.append(['extractor', EXTRACTOR])
    # Third base and later bases. C5: the third Hatchery waits for the timing launch or
    # 5:30 so its 300 minerals become four Roaches first (minerals, not larvae, limit
    # the build).
    third_ok = halls_total >= 3 or timing_committed(state, idx) or now >= 330
    if third_ok and halls_total >= 2 and len(active_bases(idx)) + build_records(state, HATCHERY) < wanted_bases(obs, state, idx):
        if idx['threat']['level'] != 'high':
            items.append(['expand', HATCHERY])
    # S3: forward Spines (and a detecting Spore against Lurkers) once the posture is on.
    if strong_enemy(state) and pool_ready and len(idx['ready_halls']) >= 2 \
            and now >= state['front_block']:
        front = front_hall(idx)
        if front is not None:
            if overmatch(state):
                # F3/F4: growing Spine walls at every forward base replace S3's three.
                if next_fortress_spine(state, idx) is not None:
                    items.append(['om_spine', SPINECRAWLER])
            elif front_spine_count(state, idx, front) < STRONG_SPINES \
                    and len(own(idx, SPINECRAWLER)) < 2 * STRONG_SPINES + 1:
                items.append(['front_spine', SPINECRAWLER])
            spores = len(within(own(idx, SPORECRAWLER), front, 10))
            if 'lurkers' in flags and spores == 0 and 'G:front' not in state['builds']:
                items.append(['front_spore', SPORECRAWLER])
    # Evolution chambers.
    evo_total = structure_total(idx, state, EVOLUTIONCHAMBER)
    # C5: the first Evolution Chamber waits for the timing launch (parent 36 drones / 5:00).
    if evo_total < 1 and warren_total >= 1 and (timing_committed(state, idx) or drones >= 44 or now >= 360):
        items.append(['tech', EVOLUTIONCHAMBER])
    if evo_total < 2 and (drones >= 50 or now >= 480) and evo_total >= 1:
        items.append(['tech', EVOLUTIONCHAMBER])
    # Gas growth with the economy; C3: depleted extractors no longer count.
    live_total = len(live_extractors(idx)) + build_records(state, EXTRACTOR)
    if live_total < extractor_goal(idx, drones) and extractor_total >= 3:
        items.append(['extractor', EXTRACTOR])
    # Hydralisk Den after Lair.
    if lair_tech(idx) and structure_total(idx, state, HYDRALISKDEN) == 0 and (drones >= 42 or 'air' in flags or now >= 420):
        items.append(['tech', HYDRALISKDEN])
    # F8: Lurker Den once the Hydralisk Den is ready, only under the overmatch posture.
    if overmatch(state) and has_ready(idx, HYDRALISKDEN) and lair_tech(idx) \
            and structure_total(idx, state, LURKERDENMP) == 0:
        items.append(['tech', LURKERDENMP])
    # Spores against air.
    if 'air' in flags:
        spores_wanted = len(idx['ready_halls'])
        if structure_total(idx, state, SPORECRAWLER) < spores_wanted:
            items.append(['spore', SPORECRAWLER])
    # Infestation Pit for Hive (+3 upgrades) in the late game.
    pit_drones = 45 if overmatch(state) else 55
    pit_time = 600 if overmatch(state) else 660
    if lair_tech(idx) and now >= pit_time and drones >= pit_drones and structure_total(idx, state, INFESTATIONPIT) == 0:
        # F5: under the posture Hive (+3 upgrades) is started earlier with fewer drones.
        items.append(['tech', INFESTATIONPIT])
    # Spire only against Brood Lords.
    if 'broodlords' in flags and lair_tech(idx) and structure_total(idx, state, SPIRE) == 0:
        items.append(['tech', SPIRE])
    # Macro Hatchery when larva-starved with a bank (larva source, not a resource base).
    if now >= 360 and obs['minerals'] >= 700 and not idx['larvae'] and halls_total < len(active_bases(idx)) + 2 and halls_total >= 3:
        items.append(['macro', HATCHERY])
    return items


def construction(obs, state):
    """Issue structure goals in order; reserve for the first that cannot be afforded."""
    idx = index_of(obs, state)
    intents = []
    if obs['iteration'] % 20 == 0:
        mark_depleted_sites(obs, state, idx)
    high_threat = idx['threat']['level'] == 'high'
    for item in structure_wishlist(obs, state, idx):
        role = item[0]
        kind = item[1]
        if high_threat and role not in ('spine', 'spore'):
            continue
        done = execute_structure_item(obs, state, idx, role, kind, intents)
        if done == 'blocked':
            cost = COST[kind]
            reserve(idx, cost[0], cost[1])
            break
    release_stale_expansions(obs, state, idx, intents)
    return result('SUCCESS', state, intents)


def release_stale_expansions(obs, state, idx, intents):
    """C1: a pre-moving expansion drone whose request was not executed this tick (the
    expansion left the wishlist, a high threat suspended it, or another site was chosen)
    gives back its 300-mineral reservation and returns to mining at once instead of
    holding it until the 35 s timeout."""
    touched = idx['expand_touched']
    for key in list(state['builds'].keys()):
        record = state['builds'][key]
        if not key.startswith('H:') or record['status'] != 'moving' or key == touched:
            continue
        state['builds'].pop(key)
        idx['budget']['m'] += COST[HATCHERY][0]
        drone = idx['own_tags'].get(record['drone'])
        if drone is None:
            continue
        base = nearest([row['hall'] for row in idx['bases'] if row['patches']], drone)
        if base is None:
            continue
        rows = [row for row in idx['bases'] if row['hall']['tag'] == base['tag']]
        patches = mineral_for_base(rows[0])
        if patches:
            intents.append({'kind': 'gather', 'unit_tag': drone['tag'], 'target': unit_target(patches[0])})


def front_spine_count(state, idx, front):
    """S3: Spines (any progress) around the forward base plus outstanding requests."""
    built = len(within(own(idx, SPINECRAWLER), front, 12))
    requested = len([key for key in state['builds'] if key.startswith('F:')])
    return built + requested


def execute_front_defense(obs, state, idx, role, kind, intents):
    """S3: one request per Spine slot ('F:<slot>') or the forward Spore ('G:front')."""
    front = front_hall(idx)
    if front is None:
        return 'skipped'
    cost = COST[kind]
    if role == 'front_spine':
        # One outstanding Spine request at a time: a structure count rising confirms
        # every open request of that type, so parallel requests could double-build.
        for other in state['builds']:
            if other.startswith('F:'):
                return 'skipped'
        slot = front_spine_count(state, idx, front) % STRONG_SPINES
        key = 'F:' + str(slot)
        lateral = [0.0, 3.5, -3.5][slot]
        where = toward(front, idx['enemy_start'], 6.0)
    else:
        key = 'G:front'
        if key in state['builds']:
            return 'skipped'
        lateral = 0.0
        where = toward(front, idx['enemy_start'], 3.0)
    if not can_spend(idx, cost[0], cost[1], 0):
        return 'blocked'
    dx = idx['enemy_start']['x'] - front['x']
    dy = idx['enemy_start']['y'] - front['y']
    length = max(sqrt(dx * dx + dy * dy), 0.01)
    where = xy(where['x'] - dy / length * lateral, where['y'] + dx / length * lateral)
    fails = state['build_fail'].get(key, 0)
    if fails >= 2:
        where = toward(where, front, 1.5 * (fails % 3))
    return 'issued' if issue_build(obs, state, idx, key, kind, where, 'near', 0, intents) else 'skipped'


def fortress_halls(idx):
    """F3: forward bases = ready townhalls other than the main once a second one exists,
    nearest to the enemy start first (index 0 is the front base)."""
    halls = idx['ready_halls']
    if len(halls) < 2:
        return []
    main = main_hall(idx)
    rows = [hall for hall in halls if main is None or hall['tag'] != main['tag']]
    return sorted(rows, key=lambda hall: (d2(hall, idx['enemy_start']), hall['tag']))


def fortress_spine_target(state, idx, position):
    """F4: Spines wanted at the position-th forward base: OM_SPINES_START when the posture
    starts, one more every OM_SPINE_INTERVAL seconds, capped at 7 (front) / 4 (others)."""
    since = state['flags'].get('overmatch', idx['now'])
    grown = OM_SPINES_START + int(max(0.0, idx['now'] - since) // OM_SPINE_INTERVAL)
    cap = OM_SPINES_FRONT if position == 0 else OM_SPINES_OTHER
    return min(cap, grown)


def spines_near(idx, hall):
    return within(own(idx, SPINECRAWLER), hall, 12)


def next_fortress_spine(state, idx):
    """F3: [hall, slot] of the first forward base below its Spine target, else None."""
    for position, hall in enumerate(fortress_halls(idx)):
        if hall['tag'] in idx['evac_halls']:
            continue
        built = len(spines_near(idx, hall))
        if built < fortress_spine_target(state, idx, position):
            return [hall, built % len(OM_SPINE_SLOTS)]
    return None


def fortress_slot_point(idx, hall, slot):
    """F3: Spine slot in front of a base, facing the enemy start (distance, lateral)."""
    row = OM_SPINE_SLOTS[slot]
    goal = idx['enemy_start']
    dx = goal['x'] - hall['x']
    dy = goal['y'] - hall['y']
    length = max(sqrt(dx * dx + dy * dy), 0.01)
    ahead = toward(hall, goal, row[0])
    return xy(ahead['x'] - dy / length * row[1], ahead['y'] + dx / length * row[1])


def execute_fortress_spine(obs, state, idx, intents):
    """F3: one outstanding Spine request ('K:<hall>:<slot>') at a time: a rising Spine
    count confirms every open Spine request, so parallel requests could double-count."""
    for other in state['builds']:
        if other.startswith('K:') or other.startswith('F:') or other == 'S:98':
            return 'skipped'
    pick = next_fortress_spine(state, idx)
    if pick is None:
        return 'skipped'
    hall = pick[0]
    slot = pick[1]
    cost = COST[SPINECRAWLER]
    if not can_spend(idx, cost[0], cost[1], 0):
        return 'blocked'
    key = 'K:' + str(hall['tag']) + ':' + str(slot)
    where = fortress_slot_point(idx, hall, slot)
    fails = state['build_fail'].get(key, 0)
    if fails >= 1:
        # Retry closer to the Hatchery (more creep) after a failed placement.
        where = toward(where, hall, 1.5 * (fails % 3))
    return 'issued' if issue_build(obs, state, idx, key, SPINECRAWLER, where, 'near', 0, intents) else 'skipped'


def execute_structure_item(obs, state, idx, role, kind, intents):
    cost = COST[kind]
    if role == 'om_spine':
        return execute_fortress_spine(obs, state, idx, intents)
    if role == 'spine' and overmatch(state):
        for other in state['builds']:
            if other.startswith('K:'):
                return 'skipped'
    if role in ('front_spine', 'front_spore'):
        return execute_front_defense(obs, state, idx, role, kind, intents)
    if role == 'extractor':
        geysers = free_geysers(idx)
        if not geysers:
            return 'skipped'
        if not can_spend(idx, cost[0], 0, 0):
            return 'blocked'
        return 'issued' if issue_extractor(obs, state, idx, geysers[0], intents) else 'skipped'
    if role == 'expand':
        return execute_expansion(obs, state, idx, intents)
    where = structure_point(obs, state, idx, role, kind)
    if where is None:
        return 'skipped'
    key = 'S:' + str(kind)
    if key in state['builds']:
        return 'skipped'
    if not can_spend(idx, cost[0], cost[1], 0):
        return 'blocked'
    fails = state['build_fail'].get(key, 0)
    placement = 'near'
    if fails >= 2:
        where = toward(where, idx['start'], -2.0 * (fails % 4))
    return 'issued' if issue_build(obs, state, idx, key, kind, where, placement, 0, intents) else 'skipped'


def structure_point(obs, state, idx, role, kind):
    hall = main_hall(idx)
    if hall is None:
        return None
    if role == 'spine':
        natural = nearest(idx['ready_halls'], own_natural(obs)) or hall
        return toward(natural, idx['enemy_start'], 5)
    if role == 'spore':
        for base in idx['bases']:
            spores = within(own(idx, SPORECRAWLER), base['hall'], 9)
            if not spores and base['patches']:
                center = centroid(base['patches'])
                return toward(base['hall'], center, 3.5)
        return None
    if role == 'macro':
        return mineral_direction_point(idx, hall, 10)
    slot = {89: 0, 97: 1, 90: 2, 91: 3, 94: 4, 92: 5, 504: 6}.get(kind, 0)
    base_point = mineral_direction_point(idx, hall, 6)
    side = toward(hall, base_point, 1)
    dx = side['x'] - hall['x']
    dy = side['y'] - hall['y']
    # F8: slot 6 (Lurker Den) one row further out; slots 0-5 are the parent's.
    offsets = [[0, 0], [3.5, 0], [-3.5, 0], [0, 3.5], [3.5, 3.5], [-3.5, 3.5], [0, 7.0]]
    shift = offsets[slot]
    # Rotate the lateral offset with the building direction.
    return xy(base_point['x'] + shift[0] * (-dy) + shift[1] * dx,
              base_point['y'] + shift[0] * dx + shift[1] * dy)


def execute_expansion(obs, state, idx, intents):
    position = choose_expansion(obs, state, idx)
    if position is None:
        return 'skipped'
    site = expansion_sites(obs)[position]
    key = 'H:' + str(position)
    record = state['builds'].get(key)
    cost = COST[HATCHERY]
    if record is not None and record['status'] == 'ordered':
        return 'skipped'
    for other in state['builds']:
        if other.startswith('H:') and other != key:
            return 'skipped'
    budget = idx['budget']
    if record is not None:
        # The moving drone's cost is already reserved by reserve_outstanding_builds;
        # release it here so the order can spend it.
        budget['m'] += cost[0]
        if can_spend(idx, cost[0], 0, 0):
            fails = state['build_fail'].get(key, 0)
            placement = 'exact' if fails < 2 else 'near'
            state['builds'].pop(key)
            if issue_build(obs, state, idx, key, HATCHERY, site, placement, record['drone'], intents):
                return 'issued'
            state['builds'][key] = record
        budget['m'] -= cost[0]
        idx['expand_touched'] = key
        drone = idx['own_tags'].get(record['drone'])
        if drone is not None and drone['is_idle'] and d2(drone, site) > 9:
            intents.append({'kind': 'move', 'unit_tag': drone['tag'], 'target': point_target(obs, site)})
        return 'issued'
    if can_spend(idx, cost[0], 0, 0):
        fails = state['build_fail'].get(key, 0)
        placement = 'exact' if fails < 2 else 'near'
        if issue_build(obs, state, idx, key, HATCHERY, site, placement, 0, intents):
            return 'issued'
        return 'blocked'
    # Pre-move the builder when the hatchery is about 110 minerals away.
    if budget['m'] >= cost[0] - 110 and idx['now'] >= 40:
        drone = builder_for(idx, site)
        if drone is not None:
            claim(idx, drone['tag'])
            state['builds'][key] = {'type': HATCHERY, 'drone': drone['tag'], 'issued': idx['now'],
                                    'count_before': len(idx['townhalls']), 'status': 'moving',
                                    'x': site['x'], 'y': site['y']}
            intents.append({'kind': 'move', 'unit_tag': drone['tag'], 'target': point_target(obs, site)})
            budget['m'] -= cost[0]
            idx['expand_touched'] = key
            return 'issued'
    return 'blocked'


# ================================================================ technology
def upgrade_in_progress(obs, state, idx, upgrade):
    ability = RESEARCH_ABILITY.get(upgrade, -1)
    if idx['order_counts'].get(ability, 0) > 0:
        return True
    return str(upgrade) in state['research']


def resolve_research_requests(obs, state, idx):
    now = idx['now']
    for key in list(state['research'].keys()):
        upgrade = int(key)
        if upgrade in obs['upgrades']:
            state['research'].pop(key)
            continue
        ability = RESEARCH_ABILITY.get(upgrade, -1)
        if idx['order_counts'].get(ability, 0) > 0:
            state['research'][key] = now
            continue
        if now - state['research'][key] > 4:
            state['research'].pop(key)


def research_wishlist(obs, state, idx):
    """Ordered research goals with their producers."""
    done = obs['upgrades']
    now = idx['now']
    items = []
    if lair_tech(idx):
        items.append([GLIAL, ROACHWARREN])
    items.append([MISSILE_1, EVOLUTIONCHAMBER])
    if MISSILE_1 in done or upgrade_in_progress(obs, state, idx, MISSILE_1):
        items.append([ARMOR_1, EVOLUTIONCHAMBER])
    if has_ready(idx, HYDRALISKDEN):
        items.append([GROOVED_SPINES, HYDRALISKDEN])
        items.append([MUSCULAR_AUGMENTS, HYDRALISKDEN])
    if now >= 360 and (GLIAL in done or upgrade_in_progress(obs, state, idx, GLIAL)) \
            and not overmatch(state):
        # F5: the fortress army has no Zergling share, so no Metabolic Boost.
        items.append([METABOLIC_BOOST, SPAWNINGPOOL])
    if lair_tech(idx) and MISSILE_1 in done:
        items.append([MISSILE_2, EVOLUTIONCHAMBER])
    if lair_tech(idx) and ARMOR_1 in done:
        items.append([ARMOR_2, EVOLUTIONCHAMBER])
    if has_ready(idx, HIVE) and MISSILE_2 in done:
        items.append([MISSILE_3, EVOLUTIONCHAMBER])
    if has_ready(idx, HIVE) and ARMOR_2 in done:
        items.append([ARMOR_3, EVOLUTIONCHAMBER])
    if lair_tech(idx) and now >= 480:
        items.append([OVERLORD_SPEED, 'hall'])
    return [item for item in items if item[0] not in done and not upgrade_in_progress(obs, state, idx, item[0])]


def idle_producer(idx, producer):
    if producer == 'hall':
        candidates = [hall for hall in idx['ready_halls'] if hall['is_idle']]
    else:
        candidates = [unit for unit in own(idx, producer) if is_ready(unit) and unit['is_idle']]
    candidates = [unit for unit in candidates if not is_claimed(idx, unit['tag'])]
    if not candidates:
        return None
    return sorted(candidates, key=lambda unit: unit['tag'])[0]


def technology(obs, state):
    """Lair/Hive morphs and upgrades; one blocking reservation for the next item.
    F5: under the overmatch posture the same work runs earlier, in priority_technology."""
    idx = index_of(obs, state)
    if overmatch(state):
        return result('SUCCESS', state, [])
    return run_technology(obs, state, idx)


def priority_technology(obs, state):
    """F5: under the overmatch posture tech is funded before construction and Queens
    (parent 15: Lair 8:36 and one upgrade by 10:00 behind Spines/army spending)."""
    idx = index_of(obs, state)
    if not overmatch(state):
        return result('SUCCESS', state, [])
    return run_technology(obs, state, idx)


def run_technology(obs, state, idx):
    intents = []
    if idx['threat']['level'] == 'high':
        return result('SUCCESS', state, intents)
    morph_townhall_tech(obs, state, idx, intents)
    for item in research_wishlist(obs, state, idx):
        upgrade = item[0]
        producer = idle_producer(idx, item[1])
        if producer is None:
            continue
        cost = UPGRADE_COST[upgrade]
        if can_spend(idx, cost[0], cost[1], 0):
            spend(idx, cost[0], cost[1], 0)
            claim(idx, producer['tag'])
            state['research'][str(upgrade)] = idx['now']
            intents.append({'kind': 'research', 'unit_tag': producer['tag'], 'upgrade_id': upgrade})
            continue
        # The next upgrade holds its cost (larvae wait) once half its gas is banked.
        if obs['vespene'] >= cost[1] * 0.5:
            reserve(idx, cost[0], cost[1])
        break
    return result('SUCCESS', state, intents)


def morph_townhall_tech(obs, state, idx, intents):
    now = idx['now']
    drones = drone_total(idx)
    if not lair_started(idx) and has_ready(idx, SPAWNINGPOOL) and structure_total(idx, state, ROACHWARREN) >= 1:
        # C5: Lair waits until the Roach timing has launched (or 5:30 / 40 drones) so
        # its 150/100 goes into Roaches first (parent: 32 drones or 4:15).
        if timing_committed(state, idx) or drones >= 40 or now >= 330:
            hall = choose_morph_hall(idx)
            if hall is not None:
                if can_spend(idx, 150, 100, 0):
                    spend(idx, 150, 100, 0)
                    claim(idx, hall['tag'])
                    intents.append({'kind': 'cast', 'unit_tag': hall['tag'], 'ability_id': MORPH_LAIR})
                else:
                    reserve(idx, 150, 100)
        return
    if has_ready(idx, INFESTATIONPIT) and has_ready(idx, LAIR) and not own(idx, HIVE) and idx['order_counts'].get(1218, 0) == 0:
        lair = [unit for unit in own(idx, LAIR) if is_ready(unit) and unit['is_idle'] and not is_claimed(idx, unit['tag'])]
        if lair:
            if can_spend(idx, 200, 150, 0):
                spend(idx, 200, 150, 0)
                claim(idx, lair[0]['tag'])
                intents.append({'kind': 'cast', 'unit_tag': lair[0]['tag'], 'ability_id': MORPH_HIVE})
            else:
                reserve(idx, 200, 150)


def choose_morph_hall(idx):
    halls = [hall for hall in own(idx, HATCHERY) if is_ready(hall) and hall['is_idle'] and not is_claimed(idx, hall['tag'])]
    if not halls:
        return None
    return nearest(halls, idx['start'])


# ================================================================ supply, queens, larvae
def needs_overlord(obs, state):
    idx = index_of(obs, state)
    if obs['supply_cap'] >= 200 or not idx['larvae']:
        return False
    pending = pending_orders(idx, OVERLORD)
    supply = obs['supply_used']
    halls = max(1, len(idx['ready_halls']))
    # C2: 20-30 supply is when two Queens, the first Zerglings and drones from two
    # Hatcheries land together; the parent's 3 + halls buffer with one pending Overlord
    # blocked at 32/32 for ~20 s in every game (trace 06, 207-228 s).
    if supply < 13:
        buffer = 2
        max_pending = 1
    elif supply < 20:
        buffer = 3 + halls
        max_pending = 1
    elif supply < 30:
        buffer = 4 + 2 * halls
        max_pending = 2
    elif supply < 70:
        # C2/C6: Roach production adds ~28 supply a minute during the timing; the
        # parent buffer (4 + 2 per hall, 2 pending) blocked at 64/64 and 72/72 in the
        # simulator.
        buffer = 6 + halls * 2
        max_pending = 3
    else:
        buffer = 8 + halls * 3
        max_pending = 4
    if pending >= max_pending:
        return False
    committed = 0
    if supply >= 20:
        committed = supply_about_to_be_used(obs, state, idx)
    return obs['supply_left'] + 8 * pending - committed < buffer and obs['supply_cap'] + 8 * pending < 200


def supply_about_to_be_used(obs, state, idx):
    """C2: supply the waiting larvae (up to 4) and an idle Hatchery's next Queen will take
    within the 18 s an Overlord needs. The parent counted only free supply, so 2 Queens,
    Zerglings and drones landing together blocked at 32/32 and 40/40 (digests: 4:00
    supply 38-40/40 in 17 of 24 parent games)."""
    committed = min(len(idx['larvae']), 4)
    if has_ready(idx, ROACHWARREN):
        committed = committed * 2
    if has_ready(idx, SPAWNINGPOOL):
        queens = len(own(idx, QUEEN)) + idx['order_counts'].get(1632, 0)
        idle = [hall for hall in idx['ready_halls'] if hall['is_idle']]
        if idle and queens < queen_target(obs, state, idx):
            committed += 2
    return committed


def supply_sufficient(obs, state):
    return True


def train_overlord(obs, state):
    idx = index_of(obs, state)
    if not idx['larvae']:
        return result('FAILURE', state, [])
    if not can_spend(idx, 100, 0, 0):
        reserve(idx, 100, 0)
        return result('RUNNING', state, [])
    larva = idx['larvae'].pop(0)
    spend(idx, 100, 0, 0)
    claim(idx, larva['tag'])
    return result('SUCCESS', state, [{'kind': 'train', 'unit_tag': larva['tag'], 'unit_type': OVERLORD}])


def queen_target(obs, state, idx):
    """One inject Queen per ready hall (max 4) plus one creep/defense Queen (parent)."""
    now = idx['now']
    target = min(len(idx['ready_halls']), 4)
    if now >= 150:
        target += 1
    if 'air' in state['flags']:
        target += 2
    if idx['threat']['level'] != 'none' and now < 360:
        target += 1
    if overmatch(state):
        # F7: the fortress keeps more mineral-only Queens (Transfusion, anti-air, creep).
        target += OM_EXTRA_QUEENS
        return min(target, OM_QUEEN_CAP)
    if strong_enemy(state):
        # S3: Queens are mineral-only defenders with Transfusion on our creep.
        target += STRONG_EXTRA_QUEENS
        return min(target, QUEEN_CAP)
    return min(target, 8)


def train_queens(obs, state):
    idx = index_of(obs, state)
    intents = []
    if not has_ready(idx, SPAWNINGPOOL):
        return result('SUCCESS', state, intents)
    total = len(own(idx, QUEEN)) + idx['order_counts'].get(1632, 0)
    wanted = queen_target(obs, state, idx)
    for hall in idx['ready_halls']:
        if total >= wanted:
            break
        if not hall['is_idle'] or is_claimed(idx, hall['tag']):
            continue
        if not can_spend(idx, 150, 0, 2):
            # Queens for injects (first one per base) reserve; extra queens do not.
            if len(own(idx, QUEEN)) + idx['order_counts'].get(1632, 0) < len(idx['ready_halls']):
                reserve(idx, 150, 0)
            break
        spend(idx, 150, 0, 2)
        claim(idx, hall['tag'])
        total += 1
        intents.append({'kind': 'train', 'unit_tag': hall['tag'], 'unit_type': QUEEN})
    return result('SUCCESS', state, intents)


def drone_target(obs, state, idx):
    """Mining capacity of present bases (incl. building ones) and extractors, capped by phase."""
    capacity = 0
    for hall in active_bases(idx):
        capacity += 16
    # C3: depleted extractors employ nobody.
    capacity += 3 * len(live_extractors(idx))
    capacity += 2
    phase = state['phase']
    if phase == 'opening':
        capacity = min(capacity, 20)
    elif phase == 'early_game':
        capacity = min(capacity, 44)
    if not timing_over(state, idx) and idx['now'] >= 200:
        # C6: two-base saturation plus gas while the Roach timing is built and pushes.
        capacity = min(capacity, TIMING_DRONE_CAP)
    if strong_enemy(state):
        # S2: against a stronger economy, larvae beyond three saturated bases plus gas
        # become army; the late cap replaces drones on new bases.
        cap = STRONG_DRONE_CAP if idx['now'] < STRONG_LATE_SECONDS else STRONG_LATE_DRONE_CAP
        capacity = min(capacity, cap)
    return min(capacity, 72)


def timing_committed(state, idx):
    """C5: the first Roach/Ravager push has launched (or its deadline passed). Delayed
    tech and the third Hatchery are released from this moment."""
    return state['army']['attacks'] >= 1 or idx['now'] >= TIMING_DEADLINE


def timing_over(state, idx):
    """C6: the Roach timing phase ends when the first push ends (retreat, defense or
    regroup after it launched) or at TIMING_DEADLINE + 30 s; until then the steep army
    floor and the two-base drone cap keep larvae on Roaches so the push is reinforced."""
    if idx['now'] >= TIMING_DEADLINE + 30:
        return True
    army = state['army']
    return army['attacks'] >= 1 and army['mode'] != 'attack'


def army_floor(obs, state, idx):
    """Army supply to keep before more drones: time schedule, scouting raises, threat.

    Without a live threat the floor is capped by the economy (4 + 0.8 per drone) so a
    lost army cannot starve drone production indefinitely. C6: before the timing
    launches the steeper TIMING_FLOOR applies; the economy cap still bounds it."""
    now = idx['now']
    if timing_over(state, idx):
        floor = interpolate(ARMY_FLOOR, now)
    else:
        floor = interpolate(TIMING_FLOOR, now)
    flags = state['flags']
    if 'early_pressure' in flags and now < 360:
        floor = max(floor, 10)
    if 'roach_pressure' in flags and now < 420:
        floor = max(floor, 24)
    remembered = remembered_power(state, now)
    floor = max(floor, remembered * 1.1)
    if overmatch(state):
        # F6: as S2, but every ready Spine at a forward base stands in for
        # OM_SPINE_CREDIT army supply, so the wall frees larvae for drones.
        floor = max(floor, STRONG_FLOOR_RATIO * enemy_estimate(state, now))
        floor = floor - OM_SPINE_CREDIT * fortress_spine_ready_count(idx)
        floor = min(floor, 4 + 1.6 * drone_total(idx))
    elif strong_enemy(state):
        # S2: army first until it exceeds the estimated enemy army by 20 %; the
        # economy bound is looser because the drone cap already limits the economy.
        floor = max(floor, STRONG_FLOOR_RATIO * enemy_estimate(state, now))
        floor = min(floor, 4 + 1.6 * drone_total(idx))
    else:
        floor = min(floor, 4 + 0.8 * drone_total(idx))
    threat = idx['threat']
    if threat['level'] != 'none':
        floor = max(floor, army_supply(idx) + threat['power'] * 1.5)
    return floor


def fortress_spine_ready_count(idx):
    """F6: ready Spines within 12 of a forward base."""
    total = 0
    for hall in fortress_halls(idx):
        total += len([unit for unit in spines_near(idx, hall) if is_ready(unit)])
    return total


def composition_shares(obs, state, idx):
    """Target army-supply shares by available tech and observed enemy composition."""
    flags = state['flags']
    warren = has_ready(idx, ROACHWARREN)
    den = has_ready(idx, HYDRALISKDEN)
    shares = {}
    if not warren:
        shares[ZERGLING] = 1.0
        return shares
    if overmatch(state):
        return overmatch_shares(state, idx, den)
    if not den:
        shares[ROACH] = 0.9
        shares[ZERGLING] = 0.1
    else:
        shares[ROACH] = 0.5
        shares[HYDRALISK] = 0.38
        shares[ZERGLING] = 0.12
    if 'air' in flags and den:
        shares[HYDRALISK] = 0.62
        shares[ROACH] = 0.3
        shares[ZERGLING] = 0.08
    if splash_seen(state):
        # S7: Banelings or Fungal Growth (Infestors) kill Zerglings for free.
        shares[ROACH] = shares.get(ROACH, 0) + shares.get(ZERGLING, 0)
        shares[ZERGLING] = 0.0
    if 'broodlords' in flags and has_ready(idx, SPIRE):
        shares[CORRUPTOR] = 0.25
        shares[ROACH] = max(0.15, shares.get(ROACH, 0) - 0.25)
    return shares


def overmatch_shares(state, idx, den):
    """F8: fortress army: Roach/Ravager front line and a Hydralisk line from which
    Lurkers are morphed (unit_morphs); no Zergling share (Banelings/Fungal/Lurkers of the
    AI and a fight on our creep favour ranged units). Hydralisks lead against air."""
    flags = state['flags']
    shares = {}
    if not den:
        shares[ROACH] = 1.0
        return shares
    shares[ROACH] = 0.5
    shares[HYDRALISK] = 0.5
    if 'air' in flags:
        shares[ROACH] = 0.35
        shares[HYDRALISK] = 0.65
    if 'broodlords' in flags and has_ready(idx, SPIRE):
        shares[CORRUPTOR] = 0.25
        shares[ROACH] = max(0.15, shares[ROACH] - 0.25)
    return shares


def splash_seen(state):
    flags = state['flags']
    return 'banelings' in flags or 'infestors' in flags


def unit_available(idx, kind):
    if kind == ZERGLING:
        return has_ready(idx, SPAWNINGPOOL)
    if kind == ROACH:
        return has_ready(idx, ROACHWARREN)
    if kind == HYDRALISK:
        return has_ready(idx, HYDRALISKDEN)
    if kind == CORRUPTOR:
        return has_ready(idx, SPIRE)
    return kind == DRONE


def choose_army_unit(obs, state, idx, current):
    """Unit with the largest supply-share deficit that tech and budget allow."""
    shares = composition_shares(obs, state, idx)
    total = 0.0
    for kind in current:
        total += current[kind]
    best = None
    best_gap = -1000.0
    for kind in shares:
        if shares[kind] <= 0 or not unit_available(idx, kind):
            continue
        gap = shares[kind] * (total + 2) - current.get(kind, 0.0)
        if gap > best_gap:
            best = kind
            best_gap = gap
    if best is None:
        return [None, 'no_tech']
    cost = COST[best]
    if can_spend(idx, cost[0], cost[1], cost[2]):
        return [best, 'ok']
    if idx['budget']['g'] >= cost[1]:
        return [None, 'minerals']
    return gas_blocked_fallback(obs, state, idx, current, total, best)


def gas_blocked_fallback(obs, state, idx, current, total, best):
    """C3 mineral sink when the planned unit lacks gas: a Roach (25 gas) once minerals
    pile up, then Zerglings by the parent rule (ling share < 30 % or high threat, no
    Banelings seen) or whenever the bank reaches 400 minerals. The parent banked
    4.6-8.0k minerals at 18:00-24:00 in games 15 and 22."""
    budget = idx['budget']
    roach = COST[ROACH]
    if best != ROACH and unit_available(idx, ROACH) and obs['minerals'] >= 300 \
            and can_spend(idx, roach[0], roach[1], roach[2]):
        return [ROACH, 'gas_fallback']
    if best != ZERGLING and budget['m'] >= 150 and unit_available(idx, ZERGLING):
        ling_share = current.get(ZERGLING, 0.0) / max(total, 1.0)
        normal = (ling_share < 0.3 or idx['threat']['level'] == 'high') and not splash_seen(state)
        if normal or obs['minerals'] >= 400:
            return [ZERGLING, 'gas_fallback']
    return [None, 'gas']


def current_army_by_type(idx):
    current = {}
    for unit in idx['army']:
        kind = unit['unit_type']
        if kind == RAVAGER:
            kind = ROACH
        if kind in (LURKERMP, LURKERMPBURROWED):
            # F8: Lurkers belong to the Hydralisk line they were morphed from.
            kind = HYDRALISK
        current[kind] = current.get(kind, 0.0) + UNIT_SUPPLY.get(unit['unit_type'], 2)
    current[ROACH] = current.get(ROACH, 0.0) + 2 * idx['order_counts'].get(1351, 0) + 3 * len(own(idx, RAVAGERCOCOON))
    current[HYDRALISK] = current.get(HYDRALISK, 0.0) + 2 * idx['order_counts'].get(1345, 0) \
        + 3 * len(own(idx, LURKERMPEGG))
    current[ZERGLING] = current.get(ZERGLING, 0.0) + idx['order_counts'].get(1343, 0)
    current[CORRUPTOR] = current.get(CORRUPTOR, 0.0) + 2 * idx['order_counts'].get(1353, 0)
    return current


def larva_production(obs, state):
    """Spend each remaining larva on a drone or an army unit (drone/army balance)."""
    idx = index_of(obs, state)
    intents = []
    drones = drone_total(idx)
    target = drone_target(obs, state, idx)
    floor = army_floor(obs, state, idx)
    army_now = army_supply_with_pending(idx)
    current = current_army_by_type(idx)
    threat = idx['threat']['level']
    scout_lings_needed = has_ready(idx, SPAWNINGPOOL) and state['scout_pairs'] < 1
    for larva in list(idx['larvae']):
        if is_claimed(idx, larva['tag']):
            continue
        choice = None
        if scout_lings_needed:
            choice = ZERGLING
        elif threat == 'high' or army_now < floor:
            picked = choose_army_unit(obs, state, idx, current)
            choice = picked[0]
            # Army is gas- or tech-blocked: keep droning instead of idling larvae.
            if choice is None and picked[1] in ('gas', 'no_tech') and threat != 'high' and drones < target:
                choice = DRONE
        elif drones < target:
            choice = DRONE
        else:
            choice = choose_army_unit(obs, state, idx, current)[0]
        if choice is None:
            break
        cost = COST[choice]
        if not can_spend(idx, cost[0], cost[1], cost[2]):
            break
        spend(idx, cost[0], cost[1], cost[2])
        claim(idx, larva['tag'])
        idx['larvae'].remove(larva)
        intents.append({'kind': 'train', 'unit_tag': larva['tag'], 'unit_type': choice})
        if choice == DRONE:
            drones += 1
        else:
            supply = 1.0 if choice == ZERGLING else cost[2]
            army_now += supply
            current[choice] = current.get(choice, 0.0) + supply
            if scout_lings_needed and choice == ZERGLING:
                state['scout_pairs'] = state['scout_pairs'] + 1
                scout_lings_needed = False
    return result('SUCCESS', state, intents)


def unit_morphs(obs, state):
    """Ravagers from Roaches (gathering, not fighting) and Overseers from Overlords."""
    idx = index_of(obs, state)
    intents = []
    now = idx['now']
    roaches = own(idx, ROACH)
    ravagers = len(own(idx, RAVAGER)) + len(own(idx, RAVAGERCOCOON))
    wanted = 0
    if now >= 260:
        wanted = min(10, (len(roaches) + ravagers) // 4)
        if obs['vespene'] >= 200:
            # C8: banked gas becomes Ravagers (1 per 3 Roach-line units, max 12):
            # Biles break Spines/Queens in the timing and convert surplus gas.
            wanted = min(12, max(wanted, (len(roaches) + ravagers) // 3))
        if 'lurkers' in state['flags']:
            wanted = min(12, wanted + 2)
    if ravagers < wanted and state['army']['mode'] in ('gather', 'attack', 'defend'):
        safe = [unit for unit in roaches if not is_claimed(idx, unit['tag'])
                and not within(idx['enemy_army'], unit, 10)]
        if safe and can_spend(idx, 25, 75, 1):
            roach = nearest(safe, rally_point(obs, idx))
            spend(idx, 25, 75, 1)
            claim(idx, roach['tag'])
            intents.append({'kind': 'cast', 'unit_tag': roach['tag'], 'ability_id': MORPH_RAVAGER})
    if overmatch(state) and has_ready(idx, LURKERDENMP):
        morph_lurkers(obs, state, idx, intents)
    if lair_tech(idx):
        overseers = len(own(idx, OVERSEER)) + len(own(idx, OVERSEERSIEGE)) + len(own(idx, OVERLORDCOCOON))
        overseers_wanted = 1 if now < 480 else 2
        if 'lurkers' in state['flags']:
            overseers_wanted += 1
        if overseers < overseers_wanted and can_spend(idx, 50, 50, 0):
            hall = main_hall(idx)
            candidates = [unit for unit in own(idx, OVERLORD) if not is_claimed(idx, unit['tag'])
                          and unit['health'] >= unit['health_max'] * 0.8]
            if candidates and hall is not None:
                overlord = nearest(candidates, rally_point(obs, idx))
                spend(idx, 50, 50, 0)
                claim(idx, overlord['tag'])
                state['roles'].pop(str(overlord['tag']), None)
                intents.append({'kind': 'cast', 'unit_tag': overlord['tag'], 'ability_id': MORPH_OVERSEER})
    return result('SUCCESS', state, intents)


def lurker_count(idx):
    return len(own(idx, LURKERMP)) + len(own(idx, LURKERMPBURROWED)) + len(own(idx, LURKERMPEGG))


def morph_lurkers(obs, state, idx, intents):
    """F8: one Hydralisk per tick morphs into a Lurker (50/100, +1 supply) until Lurkers
    are half of the Hydralisk line (a third when enemy air is known), at most
    OM_LURKER_CAP. Only Hydralisks with no enemy army within 10 morph (an egg in a fight
    is lost). The egg (type 501) confirms the morph; a rejected cast leaves the Hydralisk
    and the next tick retries with the same rule."""
    hydras = own(idx, HYDRALISK)
    lurkers = lurker_count(idx)
    line = len(hydras) + lurkers
    wanted = line // 3 if 'air' in state['flags'] else line // 2
    wanted = min(OM_LURKER_CAP, wanted)
    if lurkers >= wanted:
        return
    cost = COST[LURKERMP]
    if not can_spend(idx, cost[0], cost[1], cost[2]):
        return
    safe = [unit for unit in hydras if not is_claimed(idx, unit['tag'])
            and not within(idx['enemy_army'], unit, 10) and order_ability(unit) != MORPH_LURKER]
    if not safe:
        return
    hydra = nearest(safe, rally_point(obs, idx))
    spend(idx, cost[0], cost[1], cost[2])
    claim(idx, hydra['tag'])
    intents.append({'kind': 'cast', 'unit_tag': hydra['tag'], 'ability_id': MORPH_LURKER})


# ================================================================ lurkers
def lurker_post(obs, state, idx, position):
    """F9: where an idle Lurker waits: just behind the Spine wall of the front base
    (Spines stand 5-8.5 ahead of the Hatchery), spread laterally by index; during an
    attack it follows the army anchor."""
    army = state['army']
    anchor = idx.get('anchor')
    if anchor is None and army['mode'] == 'attack':
        # The abilities subtree runs before army_strategy stores this tick's anchor.
        anchor = army_anchor(state, idx, field_army(state, idx))
    if army['mode'] == 'attack' and anchor is not None:
        return anchor
    halls = fortress_halls(idx)
    if army['mode'] == 'defend' and idx['threat']['point'] is not None and halls:
        hall = nearest(halls, idx['threat']['point'])
    elif halls:
        hall = halls[0]
    else:
        return rally_point(obs, idx)
    goal = idx['enemy_start']
    dx = goal['x'] - hall['x']
    dy = goal['y'] - hall['y']
    length = max(sqrt(dx * dx + dy * dy), 0.01)
    lateral = [0.0, 2.5, -2.5, 5.0, -5.0][position % 5]
    ahead = toward(hall, goal, 3.5 + 1.5 * ((position // 5) % 2))
    return xy(ahead['x'] - dy / length * lateral, ahead['y'] + dx / length * lateral)


def lurker_control(obs, state):
    """F9: Lurkers burrow when enemy ground units come within LURKER_RANGE + 0.5 (or when
    they stand at their post), and unburrow to move only after LURKER_UNBURROW_SECONDS
    without an enemy within 11. Casts are not repeated within LURKER_RECAST_SECONDS while
    the type change (502 <-> 503) is pending. Every Lurker is claimed here, so army
    orders never send a move to a burrowed Lurker."""
    idx = index_of(obs, state)
    intents = []
    lurkers = sorted(own(idx, LURKERMP) + own(idx, LURKERMPBURROWED), key=lambda unit: unit['tag'])
    if not lurkers:
        return result('SUCCESS', state, intents)
    now = idx['now']
    ground = [unit for unit in idx['enemy_army'] if not unit['is_flying']]
    table = state['lurk']
    for position, lurker in enumerate(lurkers):
        if is_claimed(idx, lurker['tag']):
            continue
        claim(idx, lurker['tag'])
        key = str(lurker['tag'])
        row = table.get(key)
        if row is None:
            row = [-1000.0, -1000.0]
            table[key] = row
        close = within(ground, lurker, LURKER_RANGE + 0.5)
        if within(ground, lurker, 11):
            row[0] = now
        post = lurker_post(obs, state, idx, position)
        recent_cast = now - row[1] < LURKER_RECAST_SECONDS
        if lurker['unit_type'] == LURKERMPBURROWED:
            quiet = now - row[0] >= LURKER_UNBURROW_SECONDS
            if quiet and d2(lurker, post) > 25 and not recent_cast:
                row[1] = now
                intents.append({'kind': 'cast', 'unit_tag': lurker['tag'], 'ability_id': BURROWUP_LURKER})
            continue
        at_post = d2(lurker, post) <= 4
        if (close or at_post) and not recent_cast:
            row[1] = now
            intents.append({'kind': 'cast', 'unit_tag': lurker['tag'], 'ability_id': BURROWDOWN_LURKER})
            continue
        if not close and not at_post:
            current = order_point(lurker)
            if lurker['is_idle'] or current is None or d2(current, post) > 4:
                intents.append({'kind': 'move', 'unit_tag': lurker['tag'], 'target': point_target(obs, post)})
    return result('SUCCESS', state, intents)


# ================================================================ workers
def worker_management(obs, state):
    """Idle drones to minerals, extractor filling, base saturation transfers."""
    idx = index_of(obs, state)
    intents = []
    if not idx['bases']:
        return result('SUCCESS', state, intents)
    update_gas_saving(obs, state, idx)
    evacuate_threatened_drones(obs, state, idx, intents)
    assign_gas_workers(obs, state, idx, intents)
    if obs['iteration'] % 10 == 3:
        reassign_orphan_drones(obs, state, idx, intents)
    assign_idle_drones(obs, state, idx, intents)
    if obs['iteration'] % 14 == 7:
        balance_saturation(obs, state, idx, intents)
    return result('SUCCESS', state, intents)


def reassign_orphan_drones(obs, state, idx, intents):
    """Drones gathering from a patch or extractor with no ready townhall nearby
    (base destroyed or depleted) are sent to a live base."""
    halls = idx['ready_halls']
    if not halls:
        return
    targets = {}
    for unit in idx['minerals']:
        targets[unit['tag']] = unit
    for unit in idx['extractors']:
        targets[unit['tag']] = unit
    orphans = []
    for drone in own(idx, DRONE):
        if is_claimed(idx, drone['tag']) or order_ability(drone) != 1183:
            continue
        target = targets.get(order_unit_tag(drone))
        if target is None:
            continue
        served = False
        for hall in halls:
            if d2(hall, target) <= 144:
                served = True
                break
        if not served:
            orphans.append(drone)
    if not orphans:
        return
    rows = sorted(base_deficits(idx), key=lambda row: -row[0])
    if not rows:
        return
    for position, drone in enumerate(orphans[:12]):
        base = rows[position % len(rows)][1]
        patches = mineral_for_base(base)
        if not patches:
            continue
        claim(idx, drone['tag'])
        intents.append({'kind': 'gather', 'unit_tag': drone['tag'],
                        'target': unit_target(patches[position % len(patches)])})


def evacuate_threatened_drones(obs, state, idx, intents):
    """S6: mineral drones of an evacuated base (update_evacuations) mineral-walk to a
    patch of the safe base farthest from the danger. A drone already gathering away from
    the base is left alone, so the order is sent once per drone."""
    danger = idx['evac_halls']
    if not danger:
        return
    safe = [base for base in idx['bases'] if base['patches'] and base['hall']['tag'] not in danger
            and not within(idx['enemy_army'], base['hall'], 14)]
    if not safe:
        return
    for base in idx['bases']:
        hall = base['hall']
        if hall['tag'] not in danger:
            continue
        refuge = None
        refuge_d = -1.0
        for row in safe:
            gap = d2(row['hall'], hall)
            if gap > refuge_d:
                refuge = row
                refuge_d = gap
        patches = mineral_for_base(refuge)
        if not patches:
            continue
        local = {}
        for patch in base['patches']:
            local[patch['tag']] = True
        local[hall['tag']] = True
        moved = 0
        for drone in own(idx, DRONE):
            if is_claimed(idx, drone['tag']):
                continue
            target = order_unit_tag(drone)
            at_base = target in local or (drone['is_idle'] and d2(drone, hall) <= 100)
            if not at_base:
                continue
            claim(idx, drone['tag'])
            intents.append({'kind': 'gather', 'unit_tag': drone['tag'],
                            'target': unit_target(patches[moved % len(patches)])})
            moved += 1


def base_deficits(idx):
    rows = []
    for base in idx['bases']:
        hall = base['hall']
        if not base['patches']:
            continue
        if hall['tag'] in idx['evac_halls']:
            # S6: no transfers into a base that is being evacuated.
            continue
        ideal = hall['ideal_harvesters'] if hall['ideal_harvesters'] > 0 else 2 * len(base['patches'])
        rows.append([ideal - hall['assigned_harvesters'], base])
    return rows


def mineral_for_base(base):
    hall = base['hall']
    patches = sorted(base['patches'], key=lambda unit: (d2(unit, hall), unit['tag']))
    return patches


def assign_idle_drones(obs, state, idx, intents):
    idle = [drone for drone in own(idx, DRONE) if drone['is_idle'] and not is_claimed(idx, drone['tag'])]
    if not idle:
        return
    rows = base_deficits(idx)
    if not rows:
        return
    spare = {}
    for row in rows:
        spare[row[1]['hall']['tag']] = row[0]
    for drone in idle:
        best = None
        best_score = 0
        for row in rows:
            base = row[1]
            open_slots = spare[base['hall']['tag']]
            score = dist(drone, base['hall']) - (30 if open_slots > 0 else 0)
            if best is None or score < best_score:
                best = base
                best_score = score
        if best is None:
            continue
        patches = mineral_for_base(best)
        if not patches:
            continue
        spare[best['hall']['tag']] = spare[best['hall']['tag']] - 1
        patch = patches[(drone['tag'] // 7) % len(patches)]
        claim(idx, drone['tag'])
        intents.append({'kind': 'gather', 'unit_tag': drone['tag'], 'target': unit_target(patch)})


def update_gas_saving(obs, state, idx):
    """Hysteresis: bank above 900 gas with low minerals moves gas drones to minerals.
    F6: under the overmatch posture the switch happens at 500 gas with < 150 minerals and
    idle larvae (parent 15: 300-650 gas banked with 0-150 minerals and 6-30 larvae)."""
    if overmatch(state):
        if obs['vespene'] > OM_GAS_SAVE_ON and obs['minerals'] < 150 and len(own(idx, LARVA)) >= 3:
            state['gas_saving'] = True
        elif obs['vespene'] < OM_GAS_SAVE_OFF or obs['minerals'] > 600:
            state['gas_saving'] = False
        return
    if obs['vespene'] > 900 and obs['minerals'] < 300:
        state['gas_saving'] = True
    elif obs['vespene'] < 300 or obs['minerals'] > 900:
        state['gas_saving'] = False


def assign_gas_workers(obs, state, idx, intents):
    if obs['iteration'] % 6 != 0:
        return
    ready = [ext for ext in idx['extractors'] if is_ready(ext) and ext['vespene_contents'] > 0]
    for position, ext in enumerate(sorted(ready, key=lambda unit: unit['tag'])):
        wanted = ext['ideal_harvesters'] if ext['ideal_harvesters'] > 0 else 3
        if state['gas_saving'] and position >= 2:
            wanted = 0
        if drone_total(idx) < 18:
            wanted = min(wanted, 2)
        if ext['assigned_harvesters'] < wanted:
            candidates = [drone for drone in own(idx, DRONE) if not is_claimed(idx, drone['tag'])
                          and order_ability(drone) in (1183, 3666) and order_unit_tag(drone) != ext['tag']
                          and d2(drone, ext) <= 400]
            drone = nearest(candidates, ext)
            if drone is not None:
                claim(idx, drone['tag'])
                intents.append({'kind': 'gather', 'unit_tag': drone['tag'], 'target': unit_target(ext)})
        elif ext['assigned_harvesters'] > wanted:
            miners = [drone for drone in own(idx, DRONE) if order_unit_tag(drone) == ext['tag']
                      and not is_claimed(idx, drone['tag'])]
            base = nearest([row['hall'] for row in idx['bases'] if row['patches']], ext)
            if miners and base is not None:
                patch_base = [row for row in idx['bases'] if row['hall']['tag'] == base['tag']][0]
                patches = mineral_for_base(patch_base)
                if patches:
                    claim(idx, miners[0]['tag'])
                    intents.append({'kind': 'gather', 'unit_tag': miners[0]['tag'], 'target': unit_target(patches[0])})


def balance_saturation(obs, state, idx, intents):
    rows = base_deficits(idx)
    over = [row for row in rows if row[0] < -1]
    under = [row for row in rows if row[0] > 1]
    if not over or not under:
        return
    moved = 0
    for row in over:
        base = row[1]
        patch_tags = {}
        for patch in base['patches']:
            patch_tags[patch['tag']] = True
        surplus = -row[0]
        miners = [drone for drone in own(idx, DRONE) if order_ability(drone) in (1183, 3666)
                  and order_unit_tag(drone) in patch_tags and not is_claimed(idx, drone['tag'])]
        for drone in miners[:surplus]:
            target_row = None
            for candidate in under:
                if candidate[0] > 0:
                    target_row = candidate
                    break
            if target_row is None or moved >= 8:
                return
            patches = mineral_for_base(target_row[1])
            if not patches:
                continue
            target_row[0] -= 1
            moved += 1
            claim(idx, drone['tag'])
            intents.append({'kind': 'gather', 'unit_tag': drone['tag'], 'target': unit_target(patches[moved % len(patches)])})


# ================================================================ queens
def queen_abilities(obs, state):
    """Transfuse > defend > inject > creep, one command per Queen."""
    idx = index_of(obs, state)
    intents = []
    queens = sorted(own(idx, QUEEN), key=lambda unit: unit['tag'])
    if not queens:
        return result('SUCCESS', state, intents)
    assign_inject_queens(state, idx, queens)
    now = idx['now']
    threat = idx['threat']
    for queen in queens:
        if is_claimed(idx, queen['tag']):
            continue
        if queen_transfuse(obs, state, idx, queen, intents):
            continue
        if threat['level'] != 'none' and threat['point'] is not None and d2(queen, threat['point']) <= 900:
            if threat.get('inside', 0) > 0 or defence_engage(obs, state, idx):
                claim(idx, queen['tag'])
                if order_ability(queen) != 3674 and order_ability(queen) != 23:
                    intents.append({'kind': 'attack', 'unit_tag': queen['tag'], 'target': point_target(obs, threat['point'])})
                continue
        hall_tag = state['inject'].get(str(queen['tag']))
        if hall_tag is not None:
            queen_inject(obs, state, idx, queen, hall_tag, intents)
            continue
        queen_creep(obs, state, idx, queen, intents)
    return result('SUCCESS', state, intents)


def assign_inject_queens(state, idx, queens):
    assigned = {}
    for key in state['inject']:
        assigned[state['inject'][key]] = key
    for hall in idx['ready_halls']:
        if hall['tag'] in assigned:
            continue
        free = [queen for queen in queens if str(queen['tag']) not in state['inject']]
        if not free:
            return
        queen = nearest(free, hall)
        state['inject'][str(queen['tag'])] = hall['tag']
        assigned[hall['tag']] = str(queen['tag'])


def queen_transfuse(obs, state, idx, queen, intents):
    if queen['energy'] < 50:
        return False
    last = state['transfuse'].get(str(queen['tag']), -100)
    if idx['now'] - last < 1.5:
        return False
    wounded = []
    for unit in idx['army'] + own(idx, QUEEN):
        if unit['tag'] == queen['tag'] or unit['health_max'] < 90:
            continue
        if unit['health'] <= unit['health_max'] * 0.45 and d2(unit, queen) <= 64:
            wounded.append(unit)
    if not wounded:
        return False
    if not within(idx['enemy_army'], queen, 14):
        return False
    target = sorted(wounded, key=lambda unit: (-unit['health_max'] + unit['health'], unit['tag']))[0]
    claim(idx, queen['tag'])
    state['transfuse'][str(queen['tag'])] = idx['now']
    intents.append({'kind': 'cast', 'unit_tag': queen['tag'], 'ability_id': TRANSFUSION, 'target': unit_target(target)})
    return True


def queen_inject(obs, state, idx, queen, hall_tag, intents):
    hall = idx['own_tags'].get(hall_tag)
    if hall is None:
        return
    claim(idx, queen['tag'])
    if order_ability(queen) == INJECT_LARVA:
        return
    if queen['energy'] >= 25 and is_ready(hall):
        intents.append({'kind': 'cast', 'unit_tag': queen['tag'], 'ability_id': INJECT_LARVA, 'target': unit_target(hall)})
        return
    if d2(queen, hall) > 49 and queen['is_idle']:
        intents.append({'kind': 'move', 'unit_tag': queen['tag'], 'target': point_target(obs, toward(hall, idx['start'], -3))})


def creep_sources(idx):
    return idx['townhalls'] + own(idx, CREEPTUMORBURROWED) + own(idx, CREEPTUMORQUEEN) + own(idx, CREEPTUMOR)


def creep_candidate(obs, state, idx, origin):
    """Creep point toward the rally/enemy within reach of an existing creep source."""
    goal = idx['enemy_start']
    sources = creep_sources(idx)
    if not sources:
        return None
    tumors = own(idx, CREEPTUMORBURROWED) + own(idx, CREEPTUMORQUEEN) + own(idx, CREEPTUMOR)
    ordered = sorted(sources, key=lambda unit: (d2(unit, goal), unit['tag']))
    for source in ordered[:6]:
        for angle_shift in (0.0, 3.0, -3.0):
            reach = 7.0 if source['unit_type'] in TOWNHALL_TYPES else 6.0
            spot = toward(source, goal, reach)
            dx = goal['x'] - source['x']
            dy = goal['y'] - source['y']
            length = max(sqrt(dx * dx + dy * dy), 0.01)
            spot = xy(spot['x'] - dy / length * angle_shift, spot['y'] + dx / length * angle_shift)
            if within(tumors, spot, 4):
                continue
            blocked = False
            for row in state['creep_fail']:
                if d2(xy(row[0], row[1]), spot) <= 9:
                    blocked = True
                    break
            if blocked:
                continue
            if d2(spot, origin) > 900:
                continue
            return spot
    return None


def queen_creep(obs, state, idx, queen, intents):
    hall = nearest(idx['ready_halls'], queen) if idx['ready_halls'] else None
    if strong_enemy(state) and len(idx['ready_halls']) >= 2:
        # S3: non-inject Queens wait at the forward base, beside its Spines.
        hall = front_hall(idx)
    if queen['energy'] >= 25 and order_ability(queen) != QUEEN_CREEP_TUMOR and idx['threat']['level'] == 'none':
        spot = creep_candidate(obs, state, idx, queen)
        if spot is not None:
            claim(idx, queen['tag'])
            state['creep_fail'].append([spot['x'], spot['y'], idx['now'] + 40])
            intents.append({'kind': 'cast', 'unit_tag': queen['tag'], 'ability_id': QUEEN_CREEP_TUMOR,
                            'target': point_target(obs, spot)})
            return
    if hall is not None and queen['is_idle'] and d2(queen, hall) > 144:
        claim(idx, queen['tag'])
        intents.append({'kind': 'move', 'unit_tag': queen['tag'], 'target': point_target(obs, hall)})


def tumor_spread(obs, state):
    """Each burrowed tumor tries to place one child tumor toward the enemy."""
    idx = index_of(obs, state)
    intents = []
    now = idx['now']
    if idx['threat']['level'] == 'high':
        return result('SUCCESS', state, intents)
    goal = idx['enemy_start']
    tumors = own(idx, CREEPTUMORBURROWED)
    all_tumors = tumors + own(idx, CREEPTUMORQUEEN) + own(idx, CREEPTUMOR)
    for tumor in tumors:
        key = str(tumor['tag'])
        row = state['tumors'].get(key)
        if row is None:
            state['tumors'][key] = [now, 0]
            continue
        if row[1] >= 2 or now - row[0] < 13 + 6 * row[1]:
            continue
        shift = 3.0 if row[1] == 1 else 0.0
        spot = toward(tumor, goal, 8.0)
        spot = xy(spot['x'] + shift, spot['y'] - shift)
        if within(all_tumors, spot, 4):
            row[1] = 2
            continue
        row[1] = row[1] + 1
        intents.append({'kind': 'cast', 'unit_tag': tumor['tag'], 'ability_id': TUMOR_CREEP_TUMOR,
                        'target': point_target(obs, spot)})
    return result('SUCCESS', state, intents)


# ================================================================ ravager biles
def ravager_biles(obs, state):
    """Corrosive Bile on static or high-value targets; 7 s cooldown tracked per Ravager."""
    idx = index_of(obs, state)
    intents = []
    now = idx['now']
    ravagers = own(idx, RAVAGER)
    if not ravagers or not idx['enemies']:
        return result('SUCCESS', state, intents)
    claimed_spots = []
    for ravager in ravagers:
        if is_claimed(idx, ravager['tag']):
            continue
        last = state['bile'].get(str(ravager['tag']), -100)
        if now - last < 7.5:
            continue
        target = bile_target(idx, ravager, claimed_spots)
        if target is None:
            continue
        claim(idx, ravager['tag'])
        state['bile'][str(ravager['tag'])] = now
        claimed_spots.append(target)
        intents.append({'kind': 'cast', 'unit_tag': ravager['tag'], 'ability_id': CORROSIVE_BILE,
                        'target': point_target(obs, target)})
    return result('SUCCESS', state, intents)


def bile_target(idx, ravager, claimed_spots):
    candidates = within(idx['enemies'], ravager, 9)
    best = None
    best_score = 0
    for enemy in candidates:
        if enemy['is_flying'] and enemy['unit_type'] not in (114,):
            continue
        score = 0
        kind = enemy['unit_type']
        if kind in (503, 98, 99, 493):
            score = 10
        elif enemy['is_structure']:
            score = 5
        elif kind in (111, 126, 502, 494, 114, 499):
            score = 7
        else:
            score = 1 + len(within(idx['enemy_army'], enemy, 1.8))
            if score < 3:
                continue
        duplicate = False
        for spot in claimed_spots:
            if d2(spot, enemy) <= 2.25 and not enemy['is_structure']:
                duplicate = True
        if duplicate:
            continue
        if best is None or score > best_score:
            best = enemy
            best_score = score
    if best is None:
        return None
    return xy(best['x'], best['y'])


# ================================================================ scouting
def scouting(obs, state):
    """Overlord posts, Zergling scouting route, periodic rescouting."""
    idx = index_of(obs, state)
    intents = []
    assign_overlord_posts(obs, state, idx, intents)
    zergling_scouts(obs, state, idx, intents)
    return result('SUCCESS', state, intents)


def overlord_posts(obs, state, idx):
    """Fixed watch posts; in the end game every other expansion becomes a vision post
    so hidden enemy bases are found."""
    center = obs['map']['center']
    natural = own_natural(obs)
    enemy_nat = enemy_natural(obs)
    posts = [toward(enemy_nat, center, 10), toward(natural, center, 9)]
    sites = expansion_sites(obs)
    for site in sites[2:7]:
        posts.append(xy(site['x'], site['y']))
    posts.append(toward(center, idx['start'], 12))
    if state['phase'] == 'end_game':
        for site in sites[7:]:
            posts.append(xy(site['x'], site['y']))
    return posts


def assign_overlord_posts(obs, state, idx, intents):
    if obs['iteration'] % 4 != 1:
        return
    posts = overlord_posts(obs, state, idx)
    roles = state['roles']
    taken = {}
    for key in roles:
        if roles[key]['role'] == 'post':
            taken[roles[key]['post']] = True
    now = idx['now']
    for key in list(state['post_block'].keys()):
        if state['post_block'][key] <= now:
            state['post_block'].pop(key)
        else:
            taken[int(key)] = True
    anti_air = [unit for unit in idx['enemies'] if unit['unit_type'] in ENEMY_ANTI_AIR]
    hall = main_hall(idx)
    for overlord in sorted(own(idx, OVERLORD), key=lambda unit: unit['tag']):
        if is_claimed(idx, overlord['tag']):
            continue
        key = str(overlord['tag'])
        role = roles.get(key)
        if role is not None and role['role'] == 'home' and not role.get('danger') and state['phase'] == 'end_game':
            role = None
        if role is None:
            post = -1
            for position in range(len(posts)):
                if position not in taken:
                    post = position
                    break
            if post < 0:
                role = {'role': 'home'}
            else:
                role = {'role': 'post', 'post': post}
                taken[post] = True
            roles[key] = role
        danger = within(anti_air, overlord, 11)
        hurt = overlord['health'] < overlord['health_max'] * 0.9
        if role['role'] == 'post' and (danger or hurt):
            state['post_block'][str(role['post'])] = now + 180
            roles[key] = {'role': 'home', 'danger': True}
            role = roles[key]
            if hall is not None:
                claim(idx, overlord['tag'])
                intents.append({'kind': 'move', 'unit_tag': overlord['tag'], 'target': point_target(obs, hall)})
            continue
        if role['role'] == 'post':
            goal = posts[role['post']] if role['post'] < len(posts) else None
        else:
            goal = toward(hall, idx['start'], -4) if hall is not None else None
        if goal is None:
            continue
        if d2(overlord, goal) > 16 and (overlord['is_idle'] or order_point(overlord) is None or d2(order_point(overlord), goal) > 16):
            claim(idx, overlord['tag'])
            intents.append({'kind': 'move', 'unit_tag': overlord['tag'], 'target': point_target(obs, goal)})


def scout_route(obs, idx):
    enemy_start = idx['enemy_start']
    enemy_nat = enemy_natural(obs)
    sites = sorted(expansion_sites(obs), key=lambda site: d2(site, enemy_start))
    route = [enemy_nat, enemy_start]
    for site in sites[2:5]:
        route.append(site)
    route.append(toward(obs['map']['center'], idx['start'], 6))
    return route


def zergling_scouts(obs, state, idx, intents):
    now = idx['now']
    roles = state['roles']
    lings = own(idx, ZERGLING)
    scouts = [unit for unit in lings if roles.get(str(unit['tag']), {}).get('role') == 'scout']
    due = now - state.get('last_scout', -1000) >= 120 or (now < 300 and state.get('last_scout', -1000) < 0)
    if not scouts and lings and due:
        candidate = nearest([unit for unit in lings if not is_claimed(idx, unit['tag'])], idx['enemy_start'])
        if candidate is not None:
            roles[str(candidate['tag'])] = {'role': 'scout', 'step': 0, 'since': now}
            state['last_scout'] = now
            scouts = [candidate]
    route = scout_route(obs, idx)
    for scout in scouts:
        key = str(scout['tag'])
        role = roles[key]
        if is_claimed(idx, scout['tag']):
            continue
        claim(idx, scout['tag'])
        step = role['step']
        if step >= len(route):
            roles[key] = {'role': 'army'}
            continue
        goal = route[step]
        threatened = within(idx['enemy_army'], scout, 5)
        if d2(scout, goal) <= 25 or (threatened and step < len(route) - 1 and d2(scout, goal) <= 144):
            role['step'] = step + 1
            if role['step'] >= len(route):
                roles[key] = {'role': 'army'}
                continue
            goal = route[role['step']]
            intents.append({'kind': 'move', 'unit_tag': scout['tag'], 'target': point_target(obs, goal)})
        elif scout['is_idle'] or order_point(scout) is None or d2(order_point(scout), goal) > 4:
            intents.append({'kind': 'move', 'unit_tag': scout['tag'], 'target': point_target(obs, goal)})


# ================================================================ army strategy
def field_army(state, idx):
    roles = state['roles']
    return [unit for unit in idx['army'] if roles.get(str(unit['tag']), {}).get('role') != 'scout']


def attack_threshold(obs, state, idx):
    """Army supply needed to (re)start an attack; never grows without bound."""
    now = idx['now']
    army = state['army']
    needed = 36.0
    if army['attacks'] == 0:
        # C7: the first Roach/Ravager push leaves at 32 army supply.
        needed = TIMING_ATTACK_SUPPLY
    if army['retreats'] > 0:
        needed = max(needed, min(army['attack_supply'] + 8.0, 90.0))
    if now >= 900:
        needed = min(needed, 60.0)
    return needed


def army_strategy(obs, state):
    """Choose defend / attack / retreat / gather with hysteresis; writes state['army']."""
    idx = index_of(obs, state)
    army = state['army']
    now = idx['now']
    units = field_army(state, idx)
    supply = army_supply(idx)
    bonus = upgrade_bonus(obs)
    my_power = own_power(units, bonus)
    threat = idx['threat']
    mode = army['mode']
    anchor = army_anchor(state, idx, units)
    idx['anchor'] = anchor
    if overmatch(state) and not state['om_entered']:
        # F2: the posture starts by pulling a running attack back home once
        # (07/15: the first push met a 46-power army at 341-365 s).
        state['om_entered'] = True
        if mode == 'attack':
            army['retreats'] = army['retreats'] + 1
            army['last_retreat'] = now
            set_mode(state, 'retreat', now)
            mode = 'retreat'
    # Defence of bases.
    home_defence = False
    if threat['level'] != 'none' and threat['point'] is not None:
        if mode != 'attack':
            home_defence = True
        elif threat['level'] == 'high' and (threat['power'] >= 0.4 * my_power or threat['power'] >= 10):
            home_defence = True
    if home_defence:
        set_mode(state, 'defend', now)
        army['def_peak'] = max(army['def_peak'], threat['power'])
        return result('SUCCESS', state, [])
    if mode == 'defend':
        if now - state.get('last_threat', -100) > 4:
            if overmatch(state):
                counter = overmatch_counter_ready(obs, state, my_power)
            else:
                counter = counter_attack_ready(state, my_power)
            if units and counter:
                start_attack(state, supply, my_power, now)
            else:
                set_mode(state, 'gather', now)
        return result('SUCCESS', state, [])
    if mode == 'attack':
        army['attack_power'] = max(army['attack_power'], my_power)
        local_mine, local_enemy = local_strength(state, idx, units, anchor, bonus)
        idx['local'] = [local_mine, local_enemy]
        losing = local_enemy >= 6 and local_mine < 0.7 * local_enemy
        depleted = supply < 0.35 * army['attack_supply'] and local_enemy > local_mine
        attrition = attack_attrition(state, now, my_power)
        # F2: under the overmatch posture a bleeding attack retreats even when maxed (the
        # opponent re-maxes faster than we do); otherwise maxed armies keep trading.
        if (losing or depleted or attrition or not units) and (obs['supply_used'] < 185 or overmatch(state)):
            army['retreats'] = army['retreats'] + 1
            army['last_retreat'] = now
            set_mode(state, 'retreat', now)
        return result('SUCCESS', state, [])
    if mode == 'retreat':
        rally = rally_point(obs, idx)
        if anchor is None or d2(anchor, rally) <= 225 or now - army['since'] > 25:
            set_mode(state, 'gather', now)
        return result('SUCCESS', state, [])
    # Gather: start an attack when strong enough, or when maxed, or by time fallback.
    if overmatch(state):
        ready = overmatch_attack_ready(obs, state, now, supply, my_power)
    elif strong_enemy(state):
        ready = strong_attack_ready(obs, state, now, supply, my_power)
    else:
        ready = default_attack_ready(obs, state, idx, now, supply, my_power)
    if ready and units:
        start_attack(state, supply, my_power, now)
    return result('SUCCESS', state, [])


def default_attack_ready(obs, state, idx, now, supply, my_power):
    """Parent (gen5) gates, kept unchanged while no strong opponent was seen."""
    army = state['army']
    remembered = remembered_power(state, now)
    ready = supply >= attack_threshold(obs, state, idx) and my_power >= 1.2 * remembered
    if now - army['last_retreat'] < 20:
        ready = False
    if obs['supply_used'] >= 180 and supply >= 40:
        ready = True
    if now >= 420 and supply >= 30 and now - army['last_retreat'] >= 150 and my_power >= 0.8 * remembered:
        ready = True
    return ready


def strong_attack_ready(obs, state, now, supply, my_power):
    """S4: against a strong opponent attack with a clear edge over the estimated enemy
    army, when maxed, or (anti-turtle) after STRONG_FALLBACK_SECONDS without an attack
    once the army at least matches the estimate."""
    army = state['army']
    estimate = enemy_estimate(state, now)
    ready = supply >= STRONG_MIN_ATTACK_SUPPLY and my_power >= STRONG_ATTACK_RATIO * estimate
    if obs['supply_used'] >= 180 and supply >= 40:
        ready = True
    quiet_since = max(army['last_attack_end'], state['flags'].get('strong_enemy', now))
    if now - quiet_since >= STRONG_FALLBACK_SECONDS and supply >= 40 and my_power >= estimate:
        ready = True
    if now - army['last_retreat'] < 20:
        # Even when maxed, regroup 20 s after a retreat instead of flipping straight
        # back into the fight that was just lost.
        ready = False
    return ready


def overmatch_attack_ready(obs, state, now, supply, my_power):
    """F2: under the overmatch posture the army leaves the fortress only when maxed
    (supply_used >= 190, >= 40 army supply) and at least 1.2 x the largest enemy army
    seen at once in the last 180 s (or the S1 estimate, whichever is larger). No time
    fallback and no decayed estimate: 07 (440 s) and 15 (660 s) lost their armies to
    exactly those attacks."""
    army = state['army']
    if now - army['last_retreat'] < 20:
        return False
    if obs['supply_used'] < OM_ATTACK_SUPPLY_USED or supply < 40:
        return False
    bar = max(recent_enemy_peak(state), enemy_estimate(state, now))
    return my_power >= OM_ATTACK_RATIO * bar


def overmatch_counter_ready(obs, state, my_power):
    """F2: a crushed wave (peak threat power >= COUNTER_MIN_PEAK) turns into a counter
    only when we are nearly maxed and the surviving army is at least the wave's peak."""
    if obs['supply_used'] < OM_COUNTER_SUPPLY_USED:
        return False
    peak = state['army']['def_peak']
    return peak >= COUNTER_MIN_PEAK and my_power >= max(COUNTER_MIN_POWER, peak)


def counter_attack_ready(state, my_power):
    """S4: a defense against a real wave (peak threat power >= COUNTER_MIN_PEAK) that
    left most of our army alive turns straight into an attack while the enemy rebuilds."""
    if not strong_enemy(state):
        return False
    peak = state['army']['def_peak']
    return peak >= COUNTER_MIN_PEAK and my_power >= max(COUNTER_MIN_POWER, COUNTER_RATIO * peak)


def attack_attrition(state, now, my_power):
    """S4: against a strong opponent an attack that has lost 45 % of its peak power and
    no longer exceeds the estimated enemy army goes home instead of trickling units."""
    if not strong_enemy(state):
        return False
    army = state['army']
    if overmatch(state):
        # F2: a posture attack goes home after losing 30 % of its peak power.
        return my_power < OM_ATTRITION_RATIO * army['attack_power']
    return my_power < ATTRITION_RATIO * army['attack_power'] and enemy_estimate(state, now) >= my_power


def start_attack(state, supply, my_power, now):
    army = state['army']
    army['attack_supply'] = supply
    army['attack_power'] = my_power
    army['attacks'] = army['attacks'] + 1
    set_mode(state, 'attack', now)


def set_mode(state, mode, now):
    army = state['army']
    if army['mode'] != mode:
        if army['mode'] == 'attack':
            army['last_attack_end'] = now
        if mode == 'defend':
            army['def_peak'] = 0.0
        army['mode'] = mode
        army['since'] = now
        army['regroup'] = False
        army['def_engaged'] = False


def army_anchor(state, idx, units):
    """Centre of the leading cluster (closest 60 % to the target) for cohesion checks."""
    if not units:
        return None
    goal = state['army'].get('target') or idx['enemy_start']
    ordered = sorted(units, key=lambda unit: (d2(unit, goal), unit['tag']))
    lead = ordered[:max(1, (len(ordered) * 6) // 10)]
    center = centroid(lead)
    cluster = within(units, center, 12)
    return centroid(cluster) if cluster else center


def local_strength(state, idx, units, anchor, bonus):
    if anchor is None:
        return 0.0, 0.0
    mine = own_power(within(units, anchor, 14), bonus)
    mine += own_power(within(own(idx, QUEEN), anchor, 14), 1.0)
    hostile = within(idx['enemy_army'], anchor, 16)
    hostile += [unit for unit in within(idx['enemy_structures'], anchor, 14) if unit['unit_type'] in (98,)]
    return mine, enemy_power(hostile)


def is_defending(obs, state):
    return state['army']['mode'] == 'defend'


def is_retreating(obs, state):
    return state['army']['mode'] == 'retreat'


def is_attacking(obs, state):
    return state['army']['mode'] == 'attack'


def choose_attack_target(obs, state, idx, origin):
    """Known enemy structure nearest the army, else enemy start, else unscouted bases."""
    memory = state['enemy_structures']
    best = None
    best_d = 0
    for key in memory:
        row = memory[key]
        spot = xy(row[1], row[2])
        value = d2(spot, origin)
        if row[0] in (98, 99):
            value = value + 400
        if best is None or value < best_d:
            best = spot
            best_d = value
    if best is not None:
        return best
    if 'main_cleared' not in state['flags']:
        return xy(idx['enemy_start']['x'], idx['enemy_start']['y'])
    sites = expansion_sites(obs)
    stale = None
    stale_age = -1
    for position, site in enumerate(sites):
        if occupied_by_us(idx, site):
            continue
        seen = state['visited'].get(str(position), -1000)
        age = idx['now'] - seen
        score = age - 0.05 * dist(site, origin)
        if stale is None or score > stale_age:
            stale = site
            stale_age = score
    if stale is None:
        return xy(idx['enemy_start']['x'], idx['enemy_start']['y'])
    return xy(stale['x'], stale['y'])


def move_unit(obs, idx, unit, goal, kind, intents, slack):
    """Attack-move/move with re-issue suppression to avoid order spam."""
    if is_claimed(idx, unit['tag']):
        return
    claim(idx, unit['tag'])
    current = order_point(unit)
    ability = order_ability(unit)
    wanted = 3674 if kind == 'attack' else 16
    same_kind = ability in ((3674, 23) if kind == 'attack' else (16, 3794))
    if not unit['is_idle'] and same_kind and current is not None and d2(current, goal) <= slack * slack:
        return
    if unit['is_idle'] and d2(unit, goal) <= 9:
        return
    intents.append({'kind': kind, 'unit_tag': unit['tag'], 'target': point_target(obs, goal)})


def defence_engage(obs, state, idx):
    """Engage when defenders (army, nearby Queens, Spines) can win or the enemy is in the base."""
    cached = idx.get('def_engage')
    if cached is not None:
        return cached
    decision = defence_engage_decision(obs, state, idx)
    idx['def_engage'] = decision
    return decision


DEFEND_START_RATIO = 0.75
DEFEND_HOLD_RATIO = 0.45


def defence_engage_decision(obs, state, idx):
    """C9: engage at 0.75 x threat power (parent); once engaged, keep fighting down to
    0.45 x. The parent re-evaluated 0.75 every tick and walked the army toward the main
    under fire after the first losses (trace 06, 505-560 s: 16 -> 7 units in 10 s)."""
    threat = idx['threat']
    if threat['point'] is None:
        return False
    if threat.get('inside', 0) > 0:
        return True
    mine = own_power(field_army(state, idx), upgrade_bonus(obs))
    mine += own_power(within(own(idx, QUEEN), threat['point'], 30), 1.0)
    mine += own_power([unit for unit in within(own(idx, SPINECRAWLER), threat['point'], 12) if is_ready(unit)], 1.0)
    if state['army'].get('def_engaged'):
        ratio = DEFEND_HOLD_RATIO
    elif strong_enemy(state):
        # S5: against a strong opponent wait on our creep unless clearly stronger.
        ratio = STRONG_DEFEND_START_RATIO
    else:
        ratio = DEFEND_START_RATIO
    return mine >= ratio * threat['power']


def defense_hold_point(obs, idx):
    """S5: hold behind the threatened townhall (its Spines, Queens and creep in front),
    not in the main: the parent's main-ramp hold abandoned the third to the AI wave
    (07 trace 571-640 s, 15 trace 567-640 s)."""
    threat = idx['threat']
    halls = idx['ready_halls'] or idx['townhalls']
    if threat['point'] is None or not halls:
        hall = main_hall(idx)
        if hall is None:
            return rally_point(obs, idx)
        return toward(hall, own_natural(obs), 4)
    if idx.get('overmatch', False):
        # F3: hold behind the nearest base with a ready Spine wall (>= 2 Spines), not
        # behind an unwalled base where the stronger army meets no static defense.
        walled = [base for base in fortress_halls(idx)
                  if len([unit for unit in spines_near(idx, base) if is_ready(unit)]) >= 2]
        if walled:
            hall = nearest(walled, threat['point'])
            return toward(hall, threat['point'], -4)
    hall = nearest(halls, threat['point'])
    return toward(hall, threat['point'], -4)


def defend_orders(obs, state):
    """Attack the intruders together, or hold behind the threatened base until they
    reach our structures or we are strong enough."""
    idx = index_of(obs, state)
    intents = []
    threat = idx['threat']
    if defence_engage(obs, state, idx):
        state['army']['def_engaged'] = True
        goal = threat['point'] or rally_point(obs, idx)
        for unit in field_army(state, idx):
            move_unit(obs, idx, unit, goal, 'attack', intents, 4)
        return result('SUCCESS', state, intents)
    state['army']['def_engaged'] = False
    hold = defense_hold_point(obs, idx)
    for unit in field_army(state, idx):
        if d2(unit, hold) > 36:
            move_unit(obs, idx, unit, hold, 'move', intents, 4)
    return result('SUCCESS', state, intents)


def retreat_orders(obs, state):
    idx = index_of(obs, state)
    intents = []
    rally = rally_point(obs, idx)
    for unit in field_army(state, idx):
        if d2(unit, rally) > 64:
            move_unit(obs, idx, unit, rally, 'move', intents, 4)
    return result('SUCCESS', state, intents)


def attack_orders(obs, state):
    """Main group advances on the target with cohesion; reinforcements join in cohorts."""
    idx = index_of(obs, state)
    intents = []
    army = state['army']
    units = field_army(state, idx)
    anchor = idx.get('anchor')
    if not units or anchor is None:
        return result('SUCCESS', state, intents)
    target = choose_attack_target(obs, state, idx, anchor)
    army['target'] = target
    rally = rally_point(obs, idx)
    second = hunt_second_target(state, idx, units, target, obs)
    if second is not None:
        # End-game hunt: two stable halves (tag parity) sweep different bases.
        for unit in units:
            goal = second if unit['tag'] % 2 == 1 else target
            move_unit(obs, idx, unit, goal, 'attack', intents, 5)
        return result('SUCCESS', state, intents)
    main_group = within(units, anchor, 16)
    main_tags = {}
    for unit in main_group:
        main_tags[unit['tag']] = True
    spread = 0
    for unit in main_group:
        if d2(unit, anchor) > 64:
            spread += 1
    frac = spread / max(1, len(main_group))
    enemies_close = within(idx['enemy_army'], anchor, 14)
    if frac > 0.4 and not enemies_close:
        army['regroup'] = True
    elif frac < 0.2 or enemies_close:
        army['regroup'] = False
    for unit in main_group:
        goal = target
        if army['regroup']:
            move_unit(obs, idx, unit, anchor, 'attack', intents, 4)
        else:
            move_unit(obs, idx, unit, goal, 'attack', intents, 5)
    stragglers = [unit for unit in units if unit['tag'] not in main_tags]
    at_home = [unit for unit in stragglers if d2(unit, rally) <= 196]
    travelling = [unit for unit in stragglers if d2(unit, rally) > 196]
    home_supply = 0.0
    for unit in at_home:
        home_supply += UNIT_SUPPLY.get(unit['unit_type'], 2)
    if at_home and army.get('reinforce_since', 0) <= 0:
        army['reinforce_since'] = idx['now']
    release = home_supply >= 8 or (at_home and idx['now'] - army.get('reinforce_since', idx['now']) >= 20)
    if release:
        army['reinforce_since'] = 0
        for unit in at_home:
            move_unit(obs, idx, unit, anchor, 'attack', intents, 6)
    else:
        for unit in at_home:
            if d2(unit, rally) > 36:
                move_unit(obs, idx, unit, rally, 'attack', intents, 4)
    for unit in travelling:
        move_unit(obs, idx, unit, anchor, 'attack', intents, 6)
    return result('SUCCESS', state, intents)


def hunt_second_target(state, idx, group, target, obs):
    """End game: with no known structures, a large army splits over two stale bases."""
    if state['phase'] != 'end_game' or state['enemy_structures'] or len(group) < 16:
        return None
    sites = expansion_sites(obs)
    ordered = sorted(range(len(sites)), key=lambda position: state['visited'].get(str(position), -1000))
    second = None
    for position in ordered:
        site = sites[position]
        if occupied_by_us(idx, site) or d2(site, target) <= 100:
            continue
        second = xy(site['x'], site['y'])
        break
    return second


def gather_orders(obs, state):
    idx = index_of(obs, state)
    intents = []
    rally = rally_point(obs, idx)
    for unit in field_army(state, idx):
        if d2(unit, rally) > 49:
            move_unit(obs, idx, unit, rally, 'attack', intents, 5)
    return result('SUCCESS', state, intents)


# ================================================================ engagement micro
def can_hit(attacker_type, target):
    weapon = WEAPON.get(attacker_type)
    if weapon is None:
        return False
    if target['is_flying']:
        return weapon[3] == 1
    return weapon[2] == 1


def engagement_micro(obs, state):
    """Focus fire for units in contact: priority, low health, limited overkill."""
    idx = index_of(obs, state)
    intents = []
    if state['army']['mode'] == 'retreat' or not idx['enemies']:
        return result('SUCCESS', state, intents)
    assigned = {}
    targets = [unit for unit in idx['enemies'] if unit['unit_type'] not in (LARVA, EGG)]
    for unit in field_army(state, idx):
        if is_claimed(idx, unit['tag']):
            continue
        weapon = WEAPON.get(unit['unit_type'])
        if weapon is None:
            continue
        reach = weapon[0] + 2.5 if unit['unit_type'] != ZERGLING else 4.0
        nearby = [enemy for enemy in within(targets, unit, reach + 1.0) if can_hit(unit['unit_type'], enemy)]
        if not nearby:
            continue
        choice = pick_target(unit, nearby, assigned, weapon)
        if choice is None:
            continue
        claim(idx, unit['tag'])
        assigned[choice['tag']] = assigned.get(choice['tag'], 0) + weapon[1]
        if order_ability(unit) in (3674, 23) and order_unit_tag(unit) == choice['tag']:
            continue
        intents.append({'kind': 'attack', 'unit_tag': unit['tag'], 'target': unit_target(choice)})
    return result('SUCCESS', state, intents)


def pick_target(unit, nearby, assigned, weapon):
    best = None
    best_key = None
    for enemy in nearby:
        hp = enemy['health'] + enemy['shield']
        if assigned.get(enemy['tag'], 0) >= hp * 1.3 + weapon[1]:
            continue
        priority = TARGET_PRIORITY.get(enemy['unit_type'], 1 if enemy['is_structure'] else 2)
        if enemy['is_structure'] and enemy['unit_type'] not in (98, 99):
            priority = 0
        in_range = d2(unit, enemy) <= (weapon[0] + 1.2) * (weapon[0] + 1.2)
        key = [1 if in_range else 0, priority, -hp, -enemy['tag']]
        if best is None or key > best_key:
            best = enemy
            best_key = key
    return best


def overseer_support(obs, state):
    """Overseers follow the army anchor (detection) or wait at the rally."""
    idx = index_of(obs, state)
    intents = []
    overseers = own(idx, OVERSEER)
    if not overseers:
        return result('SUCCESS', state, intents)
    anchor = idx.get('anchor')
    rally = rally_point(obs, idx)
    goal = anchor if (anchor is not None and state['army']['mode'] in ('attack', 'defend')) else rally
    anti_air = [unit for unit in idx['enemies'] if unit['unit_type'] in ENEMY_ANTI_AIR]
    for position, overseer in enumerate(sorted(overseers, key=lambda unit: unit['tag'])):
        if is_claimed(idx, overseer['tag']):
            continue
        spot = goal
        if position >= 1 and anchor is not None:
            spot = toward(goal, rally, 3.0 * position)
        danger = within(anti_air, overseer, 8)
        if danger and overseer['health'] < overseer['health_max'] * 0.6:
            spot = rally
        move_unit(obs, idx, overseer, spot, 'move', intents, 3)
    return result('SUCCESS', state, intents)


# ================================================================ state
def initial_state():
    return {
        'phase': 'opening',
        'phase_since': 0.0,
        'roles': {},
        'builds': {},
        'build_fail': {},
        'site_block': {},
        'post_block': {},
        'depleted': {},
        'research': {},
        'enemy_structures': {},
        'enemy_units': {},
        'enemy_peak': {},
        'flags': {},
        'visited': {},
        'inject': {},
        'bile': {},
        'tumors': {},
        'creep_fail': [],
        'transfuse': {},
        'hall_empty': {},
        # S1: one fixed record (peak visible enemy army power and when it was seen).
        'enemy_est': {'peak': 0.0, 'time': -1000.0},
        # S6: evacuated townhall tag -> expiry seconds; pruned in prune_state.
        'evac': {},
        # S3: forward Spine/Spore requests paused until this time after 3 failures.
        'front_block': -1000.0,
        # F2: 10 s bucket -> largest visible enemy army power; buckets older than
        # OM_PEAK_WINDOW are deleted in track_overmatch_peak.
        'om_peak': {},
        # F2: the posture's one-time switch (retreat of a running attack) has happened.
        'om_entered': False,
        # F9: Lurker tag -> [last time an enemy was in range, last burrow/unburrow cast];
        # dead tags are deleted in prune_state.
        'lurk': {},
        'army': {'mode': 'gather', 'since': 0.0, 'attack_supply': 0.0, 'retreats': 0,
                 'attacks': 0, 'regroup': False, 'reinforce_since': 0, 'target': None,
                 'last_retreat': -1000.0, 'def_engaged': False,
                 'attack_power': 0.0, 'last_attack_end': -1000.0, 'def_peak': 0.0},
        'gas_saving': False,
        'scout_pairs': 0,
        'last_scout': -1000,
        'last_threat': -1000,
    }


CONDITIONS = {'needs_overlord': needs_overlord, 'supply_sufficient': supply_sufficient,
              'is_defending': is_defending,
              'is_retreating': is_retreating, 'is_attacking': is_attacking}
ACTIONS = {'observe': observe, 'train_overlord': train_overlord, 'construction': construction,
           'technology': technology, 'priority_technology': priority_technology,
           'lurker_control': lurker_control, 'train_queens': train_queens,
           'larva_production': larva_production, 'unit_morphs': unit_morphs,
           'queen_abilities': queen_abilities, 'tumor_spread': tumor_spread,
           'ravager_biles': ravager_biles, 'scouting': scouting,
           'army_strategy': army_strategy, 'engagement_micro': engagement_micro,
           'defend_orders': defend_orders, 'retreat_orders': retreat_orders,
           'attack_orders': attack_orders, 'gather_orders': gather_orders,
           'overseer_support': overseer_support, 'worker_management': worker_management}
