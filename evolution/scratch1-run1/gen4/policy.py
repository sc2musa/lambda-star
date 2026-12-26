"""scratch1-run1-gen4: hatch-gas-pool into a 2-3 base Roach/Ravager timing,
then Roach/Ravager/Hydralisk macro with upgrades, scouting memory and engagement control.

Round 4 (plan C1-C9) keeps the parent's opening and normal attack cycle and adds a
strong-opponent posture derived from observations: attack gating by remembered enemy
power, a bastion with Spines, two Queens per base and burrowed Lurkers, staged defense
without mid-fight flight, drone evacuation, counter windows after won defenses and
production that never stalls on the gas budget.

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
LURKER = 502
LURKERBURROWED = 503
LURKEREGG = 501
LURKERDEN = 504
ULTRALISK = 109

# Parent entries retained; C7 adds Lurker (502) and Lurker Den (504) metadata.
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
LURKER_RANGE = 127

TOWNHALL_TYPES = [86, 100, 101]
EXTRACTOR_TYPES = [88, 1995]
ARMY_TYPES = [105, 110, 688, 107, 112, 502, 503]
# True SC2 prices [minerals, vespene, supply]; Zergling is per larva (two units).
COST = {104: [50, 0, 1], 105: [50, 0, 1], 106: [100, 0, 0], 110: [75, 25, 2],
        107: [100, 50, 2], 112: [150, 100, 2], 126: [150, 0, 2], 688: [25, 75, 1],
        129: [50, 50, 0], 86: [300, 0, 0], 88: [25, 0, 0], 89: [200, 0, 0],
        90: [75, 0, 0], 91: [100, 100, 0], 92: [200, 200, 0], 94: [100, 100, 0],
        97: [150, 0, 0], 98: [100, 0, 0], 99: [75, 0, 0], 100: [150, 100, 0],
        101: [200, 150, 0], 504: [100, 150, 0], 502: [50, 100, 1]}
UNIT_SUPPLY = {104: 1, 105: 0.5, 110: 2, 688: 3, 107: 2, 112: 2, 126: 2, 502: 3, 503: 3}
UPGRADE_COST = {2: [100, 100], 66: [100, 100], 59: [100, 100], 60: [150, 150],
                61: [200, 200], 56: [150, 150], 57: [225, 225], 58: [300, 300],
                134: [100, 100], 135: [100, 100], 62: [100, 100], 127: [150, 150]}
# Research ability ids as reported in structure orders.
RESEARCH_ABILITY = {2: 216, 66: 1253, 59: 1192, 60: 1193, 61: 1194, 56: 1189,
                    57: 1190, 58: 1191, 134: 1282, 135: 1283, 62: 1223, 127: 3710}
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

# C2: enemy unit records kept this long after the last sighting (enemy_estimate).
ENEMY_MEMORY_SECONDS = 120.0
# C2: strong_enemy when visible enemy army power >= STRONG_MIN_POWER and >= STRONG_RATIO x
# our field army power (calibration over 48 recorded traces: all 12 cheat games, plus
# Harder/CheatVision 03, 13, 19, 21).
STRONG_MIN_POWER = 30.0
STRONG_RATIO = 1.2
# C8: drones expected by game seconds (parent median economy) for bust recovery.
EXPECTED_DRONES = [[0, 8], [120, 16], [240, 24], [300, 28], [360, 34], [420, 40],
                   [480, 46], [600, 56]]
RECOVERY_RATIO = 0.65
# C4: hostile power at a hall that can trigger drone evacuation.
HALL_DANGER_MIN = 4.0
# C6: Spine caps (ready, building or requested).
SPINE_CAP = 16
SPINE_CAP_STRONG = 24
# C3: defense thresholds (calibration values).
DEF_DIRECT_RATIO = 1.6
DEF_ENGAGE_RATIO = 0.8
DEF_INSIDE_RATIO = 0.6
DEF_HOLD_RATIO = 0.45
DEF_GATHERED_SHARE = 0.7
COUNTER_SECONDS = 45.0
# C7: Lurker control.
LURKER_BURROW_RANGE = 8.5
LURKER_KEEP_RANGE = 10.0
LURKER_IDLE_SECONDS = 3.0
LURKER_COMMAND_GAP = 1.5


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
        # C4: hostile army power within 13 of each townhall (per tick, never stored in state).
        'hall_danger': {},
        # C3: defense plan of this tick (computed once by compute_defense_plan).
        'defense': None,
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
    total += len(own(idx, LURKEREGG)) * 3.0
    return total


def live_extractors(idx):
    """C1: extractors that still hold gas or are still building; depleted ones mine nothing."""
    return [ext for ext in idx['extractors'] if ext['vespene_contents'] > 0 or not is_ready(ext)]


def strong_enemy(state):
    """C2: sticky posture flag set from observed relative army power or a lost defense."""
    return 'strong_enemy' in state['flags']


def claim(idx, tag):
    if tag in idx['claimed']:
        return False
    idx['claimed'][tag] = True
    return True


def is_claimed(idx, tag):
    return tag in idx['claimed']


def can_spend(idx, minerals, vespene, supply):
    """C1: a resource the item does not cost never blocks it. A gas reservation (Lair,
    upgrade) that drove the per-tick gas budget negative used to block Drones, Zerglings,
    Queens and Overlords; a negative supply budget blocked Overlords."""
    budget = idx['budget']
    if minerals > 0 and budget['m'] < minerals:
        return False
    if vespene > 0 and budget['g'] < vespene:
        return False
    if supply > 0 and budget['s'] < supply:
        return False
    return True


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
    # C6: under the strong posture the army gathers at the bastion, on creep behind the
    # Spines, instead of 8 out toward the map centre.
    reach = 3 if idx.get('strong') else 8
    return toward(front, obs['map']['center'], reach)


# ================================================================ memory and threat
def observe(obs, state):
    """Per-tick bookkeeping: index, enemy memory, threat, phase, state pruning."""
    idx = index_of(obs, state)
    remember_enemies(obs, state, idx)
    forget_unseen_enemies(obs, state, idx)
    forget_cleared_structures(obs, state, idx)
    mark_visited_sites(obs, state, idx)
    update_flags(obs, state, idx)
    compute_threat(obs, state, idx)
    resolve_build_requests(obs, state, idx)
    resolve_research_requests(obs, state, idx)
    reserve_outstanding_builds(state, idx)
    update_phase(obs, state, idx)
    prune_state(obs, state, idx)
    idx['strong'] = strong_enemy(state)
    return result('SUCCESS', state, [])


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
    # C2: records live 120 s (enemy_estimate); remembered_power still reads only 45 s.
    for key in list(seen.keys()):
        if now - seen[key][3] > ENEMY_MEMORY_SECONDS:
            seen.pop(key)


def forget_unseen_enemies(obs, state, idx):
    """C2: a remembered enemy unit whose last position is in our sight (own unit within 7)
    but which is not visible has died or left; its record can never be confirmed again.
    Only under the strong posture: normal games keep the parent's remembered_power."""
    if obs['iteration'] % 3 != 1 or not strong_enemy(state):
        return
    seen = state['enemy_units']
    if not seen:
        return
    visible = {}
    for unit in idx['enemy_army'] + idx['enemy_workers']:
        visible[str(unit['tag'])] = True
    watchers = [unit for unit in obs['own_units'] if unit['unit_type'] not in (LARVA, EGG)
                and (not unit['is_structure'] or unit['unit_type'] in TOWNHALL_TYPES)]
    for key in list(seen.keys()):
        if key in visible:
            continue
        row = seen[key]
        if idx['now'] - row[3] < 1.0:
            continue
        spot = xy(row[1], row[2])
        for unit in watchers:
            if d2(unit, spot) <= 49:
                seen.pop(key)
                break


def enemy_estimate(state, now):
    """C2: power of enemy army units seen within ENEMY_MEMORY_SECONDS (sight-cleared)."""
    total = 0.0
    for key in state['enemy_units']:
        row = state['enemy_units'][key]
        if now - row[3] <= ENEMY_MEMORY_SECONDS and row[0] not in (104, 116):
            total += POWER.get(row[0], 0.0)
    return total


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
    if mutas >= 6 and 'mass_air' not in flags:
        flags['mass_air'] = now
    ultras = len([unit for unit in idx['enemy_army'] if unit['unit_type'] in (ULTRALISK, 131)])
    if ultras >= 2 and 'ultralisks' not in flags:
        flags['ultralisks'] = now
    # C2: an opponent whose visible army clearly exceeds ours (observed fact, sticky).
    if now >= 270 and 'strong_enemy' not in flags:
        visible = enemy_power(idx['enemy_army'])
        mine = own_power(field_army(state, idx), upgrade_bonus(obs))
        if visible >= STRONG_MIN_POWER and visible >= STRONG_RATIO * mine:
            flags['strong_enemy'] = now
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
    record_hall_danger(idx, halls, attackers)


def record_hall_danger(idx, halls, attackers):
    """C4: hostile army power within 13 of each townhall (workers excluded)."""
    danger = idx['hall_danger']
    for unit in attackers:
        if unit['unit_type'] in (104, 116):
            continue
        value = POWER.get(unit['unit_type'], 0.0)
        if value <= 0:
            continue
        for hall in halls:
            if d2(unit, hall) <= 169:
                danger[hall['tag']] = danger.get(hall['tag'], 0.0) + value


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
    for name in ('roles', 'inject', 'bile', 'tumors', 'transfuse', 'lurk'):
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
            if now - record['issued'] > 60:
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
    """Ready or building townhalls that still have mineral patches (or no vision yet)."""
    result_list = []
    for hall in idx['townhalls']:
        patches = within(idx['minerals'], hall, 10)
        if is_ready(hall) and len(patches) < 3:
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
        if within(idx['minerals'], hall, 10):
            continue
        position = site_index(obs, hall)
        if position >= 0 and d2(sites[position], hall) <= 36:
            state['depleted'][str(position)] = True


def wanted_bases(obs, state, idx):
    now = idx['now']
    drones = drone_total(idx)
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
    # B9 Roach Warren.
    if pool_ready and warren_total == 0 and (drones >= 26 or now >= 175 or pressure):
        items.append(['tech', ROACHWARREN])
    # Retained position: the early-pressure natural Spine keeps its high priority.
    early_spine = pool_ready and pressure and now < 420 and spine_site(obs, state, idx) is not None
    if early_spine:
        items.append(['spine', SPINECRAWLER])
    # Extractors 2-3.
    if warren_total >= 1 and ((drones >= 28 and extractor_total < 2) or (drones >= 36 and extractor_total < 3)):
        items.append(['extractor', EXTRACTOR])
    # Third base and later bases.
    if halls_total >= 2 and len(active_bases(idx)) + build_records(state, HATCHERY) < wanted_bases(obs, state, idx):
        if idx['threat']['level'] != 'high':
            items.append(['expand', HATCHERY])
    # Evolution chambers.
    evo_total = structure_total(idx, state, EVOLUTIONCHAMBER)
    if evo_total < 1 and warren_total >= 1 and (drones >= 36 or now >= 300):
        items.append(['tech', EVOLUTIONCHAMBER])
    if evo_total < 2 and (drones >= 50 or now >= 480) and evo_total >= 1:
        items.append(['tech', EVOLUTIONCHAMBER])
    # Spines: early-pressure natural Spine (retained), C6 bastion and mineral-dump Spines.
    if pool_ready and not early_spine and spine_site(obs, state, idx) is not None:
        items.append(['spine', SPINECRAWLER])
    # Gas growth with the economy (C1: live extractors count past the first three).
    gas_goal = extractor_goal(obs, state, idx, drones)
    live_total = len(live_extractors(idx)) + build_records(state, EXTRACTOR)
    if live_total < gas_goal and extractor_total >= 3:
        items.append(['extractor', EXTRACTOR])
    # Hydralisk Den after Lair (C7: also for the strong posture's Lurker path).
    strong = strong_enemy(state)
    if lair_tech(idx) and structure_total(idx, state, HYDRALISKDEN) == 0 and (drones >= 42 or 'air' in flags or now >= 420 or strong):
        items.append(['tech', HYDRALISKDEN])
    # C7 Lurker Den under the strong posture.
    if strong and now >= 390 and lair_tech(idx) and has_ready(idx, HYDRALISKDEN) \
            and structure_total(idx, state, LURKERDEN) == 0:
        items.append(['tech', LURKERDEN])
    # Spores against air (C6: two per base after a large Mutalisk flock).
    if 'air' in flags:
        per_hall = 2 if 'mass_air' in flags else 1
        spores_wanted = per_hall * len(idx['ready_halls'])
        if structure_total(idx, state, SPORECRAWLER) < spores_wanted:
            items.append(['spore', SPORECRAWLER])
    # Infestation Pit for Hive (+3 upgrades) in the late game.
    if lair_tech(idx) and now >= 660 and drones >= 55 and structure_total(idx, state, INFESTATIONPIT) == 0:
        items.append(['tech', INFESTATIONPIT])
    # Spire only against Brood Lords.
    if 'broodlords' in flags and lair_tech(idx) and structure_total(idx, state, SPIRE) == 0:
        items.append(['tech', SPIRE])
    # Macro Hatchery when larva-starved with a bank (larva source, not a resource base).
    if now >= 360 and obs['minerals'] >= 700 and not idx['larvae'] and halls_total < len(active_bases(idx)) + 2 and halls_total >= 3:
        items.append(['macro', HATCHERY])
    return items


def extractor_goal(obs, state, idx, drones):
    """Extractors wanted (parent schedule); C1: from 11:00 with 56+ drones every active base
    keeps both geysers (max 12) so depleted geysers are replaced at newer bases."""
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


def forward_halls(idx):
    """Ready townhalls away from our start location, front (nearest the enemy) first."""
    halls = [hall for hall in idx['ready_halls'] if d2(hall, idx['start']) > 36]
    return sorted(halls, key=lambda hall: (d2(hall, idx['enemy_start']), hall['tag']))


def bastion_hall(idx):
    """C6: the front ready townhall that anchors the strong posture (main if none other)."""
    front = forward_halls(idx)
    if front:
        return front[0]
    return main_hall(idx)


def spine_anchors(obs, state, idx):
    """C6: [hall, wanted Spines, skip while enemies stand at the hall] rows in priority
    order. The retained early-pressure Spine is built even with enemies present (parent)."""
    rows = []
    halls = idx['ready_halls']
    if not halls:
        return rows
    now = idx['now']
    flags = state['flags']
    pressure = 'early_pressure' in flags or 'roach_pressure' in flags
    # Retained: one Spine at the natural against early pressure before 7:00.
    if pressure and now < 420 and len(halls) >= 2:
        natural = nearest(halls, own_natural(obs))
        if natural is not None:
            rows.append([natural, 1, False])
    front = forward_halls(idx)
    if strong_enemy(state) and front and now >= 390:
        wanted = 5 if now >= 480 else 3
        rows.append([front[0], wanted, True])
        if now >= 480 and len(front) >= 2:
            rows.append([front[1], 2, True])
    # Mineral dump (no supply cost): two Spines at every active base.
    if now >= 720 and obs['minerals'] >= 800:
        for hall in active_bases(idx):
            if is_ready(hall):
                rows.append([hall, 2, True])
    return rows


def spine_site(obs, state, idx):
    """Point for the next Spine: in front of the first anchor hall lacking Spines. None when
    no anchor needs one, enemies stand at the anchor, or the Spine cap is reached. Cached per
    tick in the index."""
    cached = idx.get('spine_site', 0)
    if cached != 0:
        return cached
    found = None
    cap = SPINE_CAP_STRONG if strong_enemy(state) else SPINE_CAP
    if structure_total(idx, state, SPINECRAWLER) < cap:
        spines = own(idx, SPINECRAWLER)
        for row in spine_anchors(obs, state, idx):
            hall = row[0]
            existing = len(within(spines, hall, 11))
            if existing >= row[1]:
                continue
            if row[2] and within(idx['enemy_army'], hall, 14):
                continue
            found = spine_point(idx, hall, existing)
            break
    idx['spine_site'] = found
    return found


def spine_point(idx, hall, existing):
    """Hall + 5 toward the enemy start, lateral offsets 0/+3/-3/+6/-6; a second row at 7."""
    shifts = [0.0, 3.0, -3.0, 6.0, -6.0]
    reach = 5.0 if existing < len(shifts) else 7.0
    shift = shifts[existing % len(shifts)]
    front = toward(hall, idx['enemy_start'], reach)
    dx = front['x'] - hall['x']
    dy = front['y'] - hall['y']
    length = max(sqrt(dx * dx + dy * dy), 0.01)
    return xy(front['x'] - dy / length * shift, front['y'] + dx / length * shift)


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
    return result('SUCCESS', state, intents)


def execute_structure_item(obs, state, idx, role, kind, intents):
    cost = COST[kind]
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
        # Spines shift back toward our start (onto older creep); other buildings keep
        # the parent's outward shift.
        step = 2.0 if role == 'spine' else -2.0
        where = toward(where, idx['start'], step * (fails % 4))
    return 'issued' if issue_build(obs, state, idx, key, kind, where, placement, 0, intents) else 'skipped'


def structure_point(obs, state, idx, role, kind):
    hall = main_hall(idx)
    if hall is None:
        return None
    if role == 'spine':
        return spine_site(obs, state, idx)
    if role == 'spore':
        per_hall = 2 if 'mass_air' in state['flags'] else 1
        for base in idx['bases']:
            spores = within(own(idx, SPORECRAWLER), base['hall'], 9)
            if len(spores) < per_hall and base['patches']:
                center = centroid(base['patches'])
                spot = toward(base['hall'], center, 3.5)
                if spores:
                    spot = toward(spot, spores[0], -3.0)
                return spot
        return None
    if role == 'macro':
        return mineral_direction_point(idx, hall, 10)
    slot = {89: 0, 97: 1, 90: 2, 91: 3, 94: 4, 92: 5, 504: 6}.get(kind, 0)
    base_point = mineral_direction_point(idx, hall, 6)
    side = toward(hall, base_point, 1)
    dx = side['x'] - hall['x']
    dy = side['y'] - hall['y']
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
    if now >= 360 and (GLIAL in done or upgrade_in_progress(obs, state, idx, GLIAL)):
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
    # C7: Lurker range once Hive is ready.
    if has_ready(idx, HIVE) and has_ready(idx, LURKERDEN):
        items.append([LURKER_RANGE, LURKERDEN])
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
    """Lair/Hive morphs and upgrades; one blocking reservation for the next item."""
    idx = index_of(obs, state)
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
        if drones >= 32 or now >= 255:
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
    if supply < 13:
        buffer = 2
        max_pending = 1
    elif supply < 30:
        buffer = 3 + halls
        max_pending = 1
    elif supply < 70:
        buffer = 4 + halls * 2
        max_pending = 2
    else:
        buffer = 8 + halls * 3
        max_pending = 4
    if pending >= max_pending:
        return False
    return obs['supply_left'] + 8 * pending < buffer and obs['supply_cap'] + 8 * pending < 200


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
    """Inject Queen per hall + creep Queen (parent); C6: two per hall under the strong
    posture from 6:30; C1: +2 as a mineral sink when gas-starved with a bank."""
    now = idx['now']
    halls = len(idx['ready_halls'])
    target = min(halls, 4)
    if now >= 150:
        target += 1
    cap = 8
    if strong_enemy(state) and now >= 390:
        target = max(target, min(2 * halls, 10))
        cap = 10
    if 'air' in state['flags']:
        target += 2
        cap = max(cap, 10)
    if idx['threat']['level'] != 'none' and now < 360:
        target += 1
    if now >= 600 and obs['minerals'] >= 600 and obs['vespene'] < 150:
        target += 2
        cap = 12
    return min(target, cap)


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
    capacity += 3 * len(live_extractors(idx))
    capacity += 2
    phase = state['phase']
    if phase == 'opening':
        capacity = min(capacity, 20)
    elif phase == 'early_game':
        capacity = min(capacity, 44)
    return min(capacity, 72)


def army_floor(obs, state, idx):
    """Army supply to keep before more drones: time schedule, scouting raises, threat.

    Without a live threat the floor is capped by the economy (4 + 0.8 per drone) so a
    lost army cannot starve drone production indefinitely."""
    now = idx['now']
    floor = interpolate(ARMY_FLOOR, now)
    flags = state['flags']
    if 'early_pressure' in flags and now < 360:
        floor = max(floor, 10)
    if 'roach_pressure' in flags and now < 420:
        floor = max(floor, 24)
    remembered = remembered_power(state, now)
    floor = max(floor, remembered * 1.1)
    floor = min(floor, 4 + 0.8 * drone_total(idx))
    if economy_behind(state, idx):
        # C8: a held bust left the economy far behind; drones first behind Queens/Spine.
        minimum = 8.0 if 'early_pressure' in flags else 0.0
        floor = min(floor, max(0.5 * floor, minimum))
    threat = idx['threat']
    if threat['level'] != 'none':
        floor = max(floor, army_supply(idx) + threat['power'] * 1.5)
    return floor


def economy_behind(state, idx):
    """C8: before 10:00, no threat for 15 s and drones below 65% of the expected curve."""
    now = idx['now']
    if now >= 600 or now < 120:
        return False
    if now - state.get('last_threat', -1000) <= 15:
        return False
    return drone_total(idx) < RECOVERY_RATIO * interpolate(EXPECTED_DRONES, now)


def composition_shares(obs, state, idx):
    """Target army-supply shares by available tech and observed enemy composition."""
    flags = state['flags']
    warren = has_ready(idx, ROACHWARREN)
    den = has_ready(idx, HYDRALISKDEN)
    shares = {}
    if not warren:
        shares[ZERGLING] = 1.0
        return shares
    if not den:
        shares[ROACH] = 0.9
        shares[ZERGLING] = 0.1
    elif strong_enemy(state) and has_ready(idx, LURKERDEN):
        # C7: Hydralisks are Lurker feedstock; Lurker supply counts as Hydralisk supply.
        shares[ROACH] = 0.45
        shares[HYDRALISK] = 0.45
        shares[ZERGLING] = 0.1
    else:
        shares[ROACH] = 0.5
        shares[HYDRALISK] = 0.38
        shares[ZERGLING] = 0.12
    if 'air' in flags and den:
        shares[HYDRALISK] = 0.62
        shares[ROACH] = 0.3
        shares[ZERGLING] = 0.08
    if 'ultralisks' in flags and den:
        # C8: Hydralisks trade worst into Ultralisks; Roaches (and Lurkers/Spines) carry it.
        moved = min(0.15, shares.get(HYDRALISK, 0.0) - 0.2)
        if moved > 0:
            shares[HYDRALISK] = shares[HYDRALISK] - moved
            shares[ROACH] = shares.get(ROACH, 0.0) + moved
    if 'banelings' in flags:
        shares[ROACH] = shares.get(ROACH, 0) + shares.get(ZERGLING, 0)
        shares[ZERGLING] = 0.0
    if 'broodlords' in flags and has_ready(idx, SPIRE):
        shares[CORRUPTOR] = 0.25
        shares[ROACH] = max(0.15, shares.get(ROACH, 0) - 0.25)
    return shares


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
    """C1 mineral sink: the planned unit lacks gas. A Roach (25 gas) when minerals pile up,
    then Zerglings: the parent rule (ling share < 30% or high threat, no Banelings flag),
    or any time the bank reaches 400 minerals, Banelings or not."""
    budget = idx['budget']
    roach = COST[ROACH]
    if best != ROACH and unit_available(idx, ROACH) and obs['minerals'] >= 300 \
            and can_spend(idx, roach[0], roach[1], roach[2]):
        return [ROACH, 'gas_fallback']
    if best != ZERGLING and budget['m'] >= 150 and unit_available(idx, ZERGLING):
        ling_share = current.get(ZERGLING, 0.0) / max(total, 1.0)
        normal = (ling_share < 0.3 or idx['threat']['level'] == 'high') and 'banelings' not in state['flags']
        if normal or obs['minerals'] >= 400:
            return [ZERGLING, 'gas_fallback']
    return [None, 'gas']


def current_army_by_type(idx):
    current = {}
    for unit in idx['army']:
        kind = unit['unit_type']
        if kind == RAVAGER:
            kind = ROACH
        if kind in (LURKER, LURKERBURROWED):
            kind = HYDRALISK
        current[kind] = current.get(kind, 0.0) + UNIT_SUPPLY.get(unit['unit_type'], 2)
    current[ROACH] = current.get(ROACH, 0.0) + 2 * idx['order_counts'].get(1351, 0) + 3 * len(own(idx, RAVAGERCOCOON))
    current[HYDRALISK] = current.get(HYDRALISK, 0.0) + 2 * idx['order_counts'].get(1345, 0) + 3 * len(own(idx, LURKEREGG))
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
    morph_lurker(obs, state, idx, intents)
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


def lurker_target(state, idx):
    """C7: Lurkers wanted under the strong posture: min(10, 1 + army supply / 12)."""
    if not strong_enemy(state) or not has_ready(idx, LURKERDEN):
        return 0
    return min(10, 1 + int(army_supply(idx) // 12))


def morph_lurker(obs, state, idx, intents):
    """C7: one Hydralisk per tick morphs into a Lurker (cast 2332, 50/100, +1 supply) when no
    enemy is within 10, while Lurkers stay below target and <= 60% of Hydralisks + Lurkers."""
    wanted = lurker_target(state, idx)
    if wanted <= 0:
        return
    lurkers = len(own(idx, LURKER)) + len(own(idx, LURKERBURROWED)) + len(own(idx, LURKEREGG))
    hydras = own(idx, HYDRALISK)
    if lurkers >= wanted or lurkers + 1 > 0.6 * (len(hydras) + lurkers):
        return
    safe = [unit for unit in hydras if not is_claimed(idx, unit['tag'])
            and not within(idx['enemies'], unit, 10)]
    if not safe or not can_spend(idx, 50, 100, 1):
        return
    hydra = nearest(safe, rally_point(obs, idx))
    spend(idx, 50, 100, 1)
    claim(idx, hydra['tag'])
    intents.append({'kind': 'cast', 'unit_tag': hydra['tag'], 'ability_id': MORPH_LURKER})


# ================================================================ workers
def worker_management(obs, state):
    """Idle drones to minerals, extractor filling, base saturation transfers."""
    idx = index_of(obs, state)
    intents = []
    if not idx['bases']:
        return result('SUCCESS', state, intents)
    update_gas_saving(obs, state, idx)
    evacuate_threatened_bases(obs, state, idx, intents)
    assign_gas_workers(obs, state, idx, intents)
    if obs['iteration'] % 10 == 3:
        reassign_orphan_drones(obs, state, idx, intents)
    assign_idle_drones(obs, state, idx, intents)
    if obs['iteration'] % 14 == 7:
        balance_saturation(obs, state, idx, intents)
    return result('SUCCESS', state, intents)


def threatened_halls(obs, state, idx):
    """C4: townhalls with hostile army power >= HALL_DANGER_MIN within 13 that local defenders
    (army and Queens within 13, ready Spines within 9) cannot hold at 0.8 x; cached per tick."""
    cached = idx.get('threatened')
    if cached is not None:
        return cached
    found = {}
    bonus = upgrade_bonus(obs)
    for hall in idx['townhalls']:
        danger = idx['hall_danger'].get(hall['tag'], 0.0)
        if danger < HALL_DANGER_MIN:
            continue
        mine = own_power(within(idx['army'], hall, 13), bonus)
        mine += own_power(within(own(idx, QUEEN), hall, 13), 1.0)
        mine += own_power([unit for unit in within(own(idx, SPINECRAWLER), hall, 9) if is_ready(unit)], 1.0)
        if mine < 0.8 * danger:
            found[hall['tag']] = True
    idx['threatened'] = found
    return found


def safe_base_rows(obs, state, idx):
    """base_deficits rows without threatened bases (never send drones into a lost fight)."""
    danger = threatened_halls(obs, state, idx)
    return [row for row in base_deficits(idx) if row[1]['hall']['tag'] not in danger]


def evacuate_threatened_bases(obs, state, idx, intents):
    """C4: drones at a threatened base mine at the safe base farthest from it instead."""
    danger = threatened_halls(obs, state, idx)
    if not danger:
        return
    safe = [row[1] for row in safe_base_rows(obs, state, idx) if row[1]['patches']]
    if not safe:
        return
    for hall in idx['townhalls']:
        if hall['tag'] not in danger:
            continue
        refuge = None
        best = -1.0
        for base in safe:
            gap = d2(base['hall'], hall)
            if gap > best:
                best = gap
                refuge = base
        if refuge is None:
            continue
        refuge_tags = {}
        for patch in refuge['patches']:
            refuge_tags[patch['tag']] = True
        patches = mineral_for_base(refuge)
        for position, drone in enumerate(within(own(idx, DRONE), hall, 12)):
            if is_claimed(idx, drone['tag']):
                continue
            ability = order_ability(drone)
            if ability not in (1183, 1184, 0) or order_unit_tag(drone) in refuge_tags:
                continue
            claim(idx, drone['tag'])
            intents.append({'kind': 'gather', 'unit_tag': drone['tag'],
                            'target': unit_target(patches[position % len(patches)])})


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
    rows = sorted(safe_base_rows(obs, state, idx), key=lambda row: -row[0])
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


def base_deficits(idx):
    rows = []
    for base in idx['bases']:
        hall = base['hall']
        if not base['patches']:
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
    rows = safe_base_rows(obs, state, idx)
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
    """Hysteresis: bank above 900 gas with low minerals moves gas drones to minerals."""
    if obs['vespene'] > 900 and obs['minerals'] < 300:
        state['gas_saving'] = True
    elif obs['vespene'] < 300 or obs['minerals'] > 900:
        state['gas_saving'] = False


def assign_gas_workers(obs, state, idx, intents):
    if obs['iteration'] % 6 != 0:
        return
    ready = [ext for ext in idx['extractors'] if is_ready(ext) and ext['vespene_contents'] > 0]
    danger = threatened_halls(obs, state, idx)
    unsafe = [hall for hall in idx['townhalls'] if hall['tag'] in danger]
    for position, ext in enumerate(sorted(ready, key=lambda unit: unit['tag'])):
        if within(unsafe, ext, 10):
            continue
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
    rows = safe_base_rows(obs, state, idx)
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
            if queen_defend(obs, state, idx, queen, intents):
                continue
        hall_tag = state['inject'].get(str(queen['tag']))
        if hall_tag is not None:
            queen_inject(obs, state, idx, queen, hall_tag, intents)
            continue
        queen_creep(obs, state, idx, queen, intents)
    return result('SUCCESS', state, intents)


def queen_defend(obs, state, idx, queen, intents):
    """C3: Queens near a threat follow the defense plan: fight on engage/direct or when the
    enemy is inside the base, gather at the stage, fall back with the army on abandon."""
    plan = compute_defense_plan(obs, state, idx)
    decision = plan['decision']
    threat = idx['threat']
    if decision == 'abandon':
        if not strong_enemy(state):
            return False
        claim(idx, queen['tag'])
        if plan['fallback'] is not None and d2(queen, plan['fallback']) > 36:
            intents.append({'kind': 'move', 'unit_tag': queen['tag'], 'target': point_target(obs, plan['fallback'])})
        return True
    if decision in ('direct', 'engage') or threat.get('inside', 0) > 0:
        claim(idx, queen['tag'])
        if order_ability(queen) != 3674 and order_ability(queen) != 23:
            intents.append({'kind': 'attack', 'unit_tag': queen['tag'], 'target': point_target(obs, threat['point'])})
        return True
    if decision == 'stage' and plan['stage'] is not None:
        claim(idx, queen['tag'])
        if d2(queen, plan['stage']) > 36 and (order_point(queen) is None or d2(order_point(queen), plan['stage']) > 16):
            intents.append({'kind': 'attack', 'unit_tag': queen['tag'], 'target': point_target(obs, plan['stage'])})
        return True
    return False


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


# ================================================================ lurkers
def lurker_ground_targets(idx, unit, radius):
    """Enemy ground units and structures a Lurker spine can hit within radius."""
    return [enemy for enemy in within(idx['enemies'], unit, radius) if not enemy['is_flying']]


def lurker_goal(obs, state, idx):
    """Where the army wants Lurkers this tick (last tick's mode; the anchor is not yet
    recomputed because this leaf runs before army_strategy)."""
    mode = state['army']['mode']
    if mode == 'defend':
        plan = compute_defense_plan(obs, state, idx)
        if plan['decision'] == 'stage' and plan['stage'] is not None:
            return plan['stage']
        if plan['decision'] == 'abandon':
            return plan['fallback']
        return plan['point']
    if mode == 'attack':
        return state['army'].get('target') or idx['enemy_start']
    return rally_point(obs, idx)


def lurker_control(obs, state):
    """C7: burrow Lurkers that have ground targets in reach, unburrow them when the fight has
    moved on (no target within LURKER_KEEP_RANGE for LURKER_IDLE_SECONDS and the army goal is
    more than 8 away) or the army retreats/abandons. Burrowed Lurkers are always claimed so
    no other leaf orders them; a 1.5 s per-Lurker command timer prevents spam."""
    idx = index_of(obs, state)
    intents = []
    lurkers = own(idx, LURKER) + own(idx, LURKERBURROWED)
    if not lurkers:
        return result('SUCCESS', state, intents)
    now = idx['now']
    table = state['lurk']
    mode = state['army']['mode']
    leaving = mode == 'retreat'
    if mode == 'defend' and compute_defense_plan(obs, state, idx)['decision'] == 'abandon':
        leaving = True
    goal = lurker_goal(obs, state, idx)
    for lurker in sorted(lurkers, key=lambda unit: unit['tag']):
        if is_claimed(idx, lurker['tag']):
            continue
        key = str(lurker['tag'])
        row = table.get(key)
        if row is None:
            row = [-100.0, now]
            table[key] = row
        burrowed = lurker['unit_type'] == LURKERBURROWED
        if lurker_ground_targets(idx, lurker, LURKER_KEEP_RANGE):
            row[1] = now
        recent = now - row[0] < LURKER_COMMAND_GAP
        if burrowed:
            claim(idx, lurker['tag'])
            if recent:
                continue
            idle = now - row[1] >= LURKER_IDLE_SECONDS
            far = goal is not None and d2(lurker, goal) > 64
            if leaving or (idle and far):
                row[0] = now
                intents.append({'kind': 'cast', 'unit_tag': lurker['tag'], 'ability_id': BURROWUP_LURKER})
            continue
        if leaving:
            continue
        if recent:
            # A burrow/unburrow animation is in progress: keep other leaves from re-ordering it.
            claim(idx, lurker['tag'])
            continue
        if lurker_ground_targets(idx, lurker, LURKER_BURROW_RANGE):
            claim(idx, lurker['tag'])
            row[0] = now
            intents.append({'kind': 'cast', 'unit_tag': lurker['tag'], 'ability_id': BURROWDOWN_LURKER})
    return result('SUCCESS', state, intents)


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
    # Defence of bases.
    home_defence = False
    if threat['level'] != 'none' and threat['point'] is not None:
        if mode != 'attack':
            home_defence = True
        elif threat['level'] == 'high' and (threat['power'] >= 0.4 * my_power or threat['power'] >= 10):
            home_defence = True
    if home_defence:
        set_mode(state, 'defend', now)
        update_defense_episode(obs, state, idx, my_power)
        return result('SUCCESS', state, [])
    if mode == 'defend':
        if now - state.get('last_threat', -100) > 4:
            close_defense_episode(state, idx, my_power)
            set_mode(state, 'gather', now)
        return result('SUCCESS', state, [])
    if mode == 'attack':
        local_mine, local_enemy = local_strength(state, idx, units, anchor, bonus)
        idx['local'] = [local_mine, local_enemy]
        losing = local_enemy >= 6 and local_mine < 0.7 * local_enemy
        depleted = supply < 0.35 * army['attack_supply'] and local_enemy > local_mine
        if (losing or depleted or not units) and obs['supply_used'] < 185:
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
    if attack_ready(obs, state, idx, supply, my_power) and units:
        army['attack_supply'] = supply
        army['attacks'] = army['attacks'] + 1
        army['counter_until'] = -1000.0
        set_mode(state, 'attack', now)
    return result('SUCCESS', state, [])


def attack_ready(obs, state, idx, supply, my_power):
    """Parent attack rules; C5: under the strong posture every rule is gated by the
    120 s enemy estimate, and a counter window after a won defense attacks early."""
    now = idx['now']
    army = state['army']
    remembered = remembered_power(state, now)
    strong = strong_enemy(state)
    estimate = enemy_estimate(state, now)
    gate = max(remembered, estimate) if strong else remembered
    ready = supply >= attack_threshold(obs, state, idx) and my_power >= 1.2 * gate
    if now - army['last_retreat'] < 20:
        ready = False
    if obs['supply_used'] >= 180 and supply >= 40 and (not strong or my_power >= 0.9 * estimate):
        ready = True
    fallback_need = 1.0 * estimate if strong else 0.8 * remembered
    if now >= 420 and supply >= 30 and now - army['last_retreat'] >= 150 and my_power >= fallback_need:
        ready = True
    if strong and now < army.get('counter_until', -1000.0) and supply >= 24 and my_power >= 0.8 * estimate:
        ready = True
    return ready


def update_defense_episode(obs, state, idx, my_power):
    """C3: one defense episode (scalars only): start power, peak threat, engagement latch."""
    army = state['army']
    record = army['def']
    if not record.get('active'):
        record = {'active': True, 'start_power': my_power, 'peak': 0.0,
                  'since': idx['now'], 'engaged': False}
        army['def'] = record
    record['peak'] = max(record['peak'], idx['threat']['power'])
    plan = compute_defense_plan(obs, state, idx)
    record['engaged'] = plan['decision'] in ('direct', 'engage')


def close_defense_episode(state, idx, my_power):
    """C3/C5: a won defense opens a counter window; a lost one marks a strong enemy."""
    army = state['army']
    record = army['def']
    now = idx['now']
    if record.get('active'):
        start = record['start_power']
        peak = record['peak']
        if peak >= 15 and my_power >= 0.55 * start:
            army['counter_until'] = now + COUNTER_SECONDS
        if peak >= 20 and my_power < 0.5 * start and now >= 270 and 'strong_enemy' not in state['flags']:
            state['flags']['strong_enemy'] = now
    army['def'] = {'active': False}


def compute_defense_plan(obs, state, idx):
    """C3: where and whether to fight the current threat (cached per tick).

    direct  - strong posture: small threat or overwhelming defenders, attack-move to it.
    engage  - normal posture: parent rule (enemy inside the base, or defenders >= 0.75 x
              threat). Strong posture: already engaged and still >= DEF_HOLD_RATIO at the
              fight (commitment latch, no mid-fight flight), gathered and locally
              >= DEF_ENGAGE_RATIO, or enemy inside with defenders >= DEF_INSIDE_RATIO.
    stage   - strong posture only: gather 3 behind the threatened hall (away from the
              threat, on creep, beside its Spines) and let the enemy come into reach.
    abandon - normal posture: the parent's hold in the main; strong posture: defenders
              < DEF_HOLD_RATIO x threat, fall back to the hall farthest from the threat."""
    cached = idx.get('defense')
    if cached is not None:
        return cached
    threat = idx['threat']
    plan = {'decision': 'none', 'hall': None, 'stage': None, 'point': None, 'fallback': None,
            'threat': threat['power'], 'local': 0.0, 'total': 0.0}
    halls = idx['townhalls']
    if threat['level'] == 'none' or threat['point'] is None or not halls:
        idx['defense'] = plan
        return plan
    point = threat['point']
    hall = nearest(halls, point)
    stage = toward(hall, point, -3.0)
    bonus = upgrade_bonus(obs)
    units = field_army(state, idx)
    army_power = own_power(units, bonus)
    parent_mine = army_power + own_power(within(own(idx, QUEEN), point, 30), 1.0)
    parent_mine += own_power([unit for unit in within(own(idx, SPINECRAWLER), point, 12) if is_ready(unit)], 1.0)
    spines = [unit for unit in own(idx, SPINECRAWLER) if is_ready(unit)
              and (d2(unit, point) <= 144 or d2(unit, hall) <= 100)]
    static = own_power(spines, 1.0)
    total = army_power + own_power(within(own(idx, QUEEN), point, 30), 1.0) + static
    near_stage = within(units, stage, 12)
    local = own_power(near_stage, bonus) + own_power(within(own(idx, QUEEN), stage, 14), 1.0) + static
    at_threat = own_power(within(units, point, 14), bonus) + own_power(within(own(idx, QUEEN), point, 14), 1.0) + static
    engaged = state['army'].get('def', {}).get('engaged', False)
    power = threat['power']
    inside = threat.get('inside', 0) > 0
    strong = strong_enemy(state)
    if not strong:
        # Normal posture: exactly the parent's defence_engage rule (wins 18/18).
        decision = 'engage' if (inside or parent_mine >= 0.75 * power) else 'abandon'
    elif power < 4.0 or total >= DEF_DIRECT_RATIO * power:
        decision = 'direct'
    elif engaged and max(at_threat, local) >= DEF_HOLD_RATIO * power:
        decision = 'engage'
    elif total < DEF_HOLD_RATIO * power:
        decision = 'abandon'
    else:
        supply_total = 0.0
        for unit in units:
            supply_total += UNIT_SUPPLY.get(unit['unit_type'], 2)
        supply_local = 0.0
        for unit in near_stage:
            supply_local += UNIT_SUPPLY.get(unit['unit_type'], 2)
        gathered = supply_total <= 0 or supply_local >= DEF_GATHERED_SHARE * supply_total
        if gathered and local >= DEF_ENGAGE_RATIO * power:
            decision = 'engage'
        elif inside and total >= DEF_INSIDE_RATIO * power:
            decision = 'engage'
        else:
            decision = 'stage'
    fallback = None
    if strong:
        ready = idx['ready_halls'] or halls
        far = sorted(ready, key=lambda unit: (-d2(unit, point), unit['tag']))[0]
        fallback = toward(far, point, 3.0)
    else:
        fallback = parent_hold_point(obs, idx)
    plan['decision'] = decision
    plan['hall'] = hall
    plan['stage'] = stage
    plan['point'] = point
    plan['fallback'] = fallback
    plan['local'] = local
    plan['total'] = total
    idx['defense'] = plan
    return plan


def set_mode(state, mode, now):
    army = state['army']
    if army['mode'] != mode:
        army['mode'] = mode
        army['since'] = now
        army['regroup'] = False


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


def defend_orders(obs, state):
    """C3: follow the defense plan. direct/engage attack the intruders together; stage
    gathers at the threatened hall (units there fight what comes into reach through
    engagement_micro); abandon pulls the army to the farthest hall."""
    idx = index_of(obs, state)
    intents = []
    plan = compute_defense_plan(obs, state, idx)
    decision = plan['decision']
    units = field_army(state, idx)
    if plan['point'] is None and strong_enemy(state):
        for unit in units:
            move_unit(obs, idx, unit, rally_point(obs, idx), 'attack', intents, 4)
        return result('SUCCESS', state, intents)
    if decision in ('direct', 'engage'):
        for unit in units:
            move_unit(obs, idx, unit, plan['point'], 'attack', intents, 4)
        return result('SUCCESS', state, intents)
    if decision == 'stage':
        for unit in units:
            move_unit(obs, idx, unit, plan['stage'], 'attack', intents, 4)
        return result('SUCCESS', state, intents)
    # abandon, or (normal posture) the threat just ended: the parent's hold in the main.
    hold = plan['fallback'] or parent_hold_point(obs, idx)
    for unit in units:
        if d2(unit, hold) > 36:
            move_unit(obs, idx, unit, hold, 'move', intents, 4)
    return result('SUCCESS', state, intents)


def parent_hold_point(obs, idx):
    """The parent's defensive hold: 4 from the main Hatchery toward the natural."""
    hall = main_hall(idx)
    if hall is None:
        return rally_point(obs, idx)
    return toward(hall, own_natural(obs), 4)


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
    if state['army']['mode'] == 'defend' and strong_enemy(state) \
            and compute_defense_plan(obs, state, idx)['decision'] == 'abandon':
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
        'army': {'mode': 'gather', 'since': 0.0, 'attack_supply': 0.0, 'retreats': 0,
                 'attacks': 0, 'regroup': False, 'reinforce_since': 0, 'target': None,
                 'last_retreat': -1000.0, 'counter_until': -1000.0, 'def': {'active': False}},
        'lurk': {},
        'gas_saving': False,
        'scout_pairs': 0,
        'last_scout': -1000,
        'last_threat': -1000,
    }


CONDITIONS = {'needs_overlord': needs_overlord, 'supply_sufficient': supply_sufficient,
              'is_defending': is_defending,
              'is_retreating': is_retreating, 'is_attacking': is_attacking}
ACTIONS = {'observe': observe, 'train_overlord': train_overlord, 'construction': construction,
           'technology': technology, 'train_queens': train_queens,
           'larva_production': larva_production, 'unit_morphs': unit_morphs,
           'queen_abilities': queen_abilities, 'tumor_spread': tumor_spread,
           'ravager_biles': ravager_biles, 'lurker_control': lurker_control, 'scouting': scouting,
           'army_strategy': army_strategy, 'engagement_micro': engagement_micro,
           'defend_orders': defend_orders, 'retreat_orders': retreat_orders,
           'attack_orders': attack_orders, 'gather_orders': gather_orders,
           'overseer_support': overseer_support, 'worker_management': worker_management}
