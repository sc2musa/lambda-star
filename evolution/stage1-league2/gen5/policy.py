"""stage1-league2-gen5: hatch-first Roach/Ravager/Hydra macro with a defender-first,
verified-advantage combat doctrine, out-droning a parity opponent and closing games reliably.

Editing parent: stage1-league2-gen4 (everything retained unless listed). plan.json changes:
  Z01 the ling-flood flag counts only enemy Zerglings on our half (10 visible / 12 remembered in 30 s; the
      parent fired it in 16/16 traced games from lings an Overlord saw at the enemy's own natural, buying
      +2 Queens and 3 Spines),
  Z02 safe droning: after 7:00 the time-based army floor is x0.75 while home defense already covers the
      enemy estimate, nothing threatens a base and no enemy ground was seen on our half in 30 s,
  Z03 parity upgrade assumption: attack/counter/retreat comparisons assume the enemy has our upgrade levels,
  Z04 failed-attack memory: an attack that lost more than it killed raises the next trigger margin for 180 s,
  Z05 hunting targets remembered non-townhall structures before sweeping expansion sites,
  Z06 stalled attack movement (no distance gain for 6 s, no enemy near) attack-moves straight to the target
      so the engine paths around cliffs instead of stopping at a straight-line waypoint,
  Z07 new state is bounded: army_seen is replaced every tick, failed attacks are pruned after 180 s.

Parent (stage1-league2-gen4) changes retained:
  C01 a target-aware enemy force model: remembered army without fast decay, enemy Queens, enemy Spines at
      the target and kills inferred from enemy units vanishing in our sight (discounting the time prior),
  C02 the parent's attack margins applied to that force, plus a 25:00 anti-draw trigger,
  C03 one staging regroup 24 from the target before each assault,
  C04 counter-attacks only after inferred enemy losses,
  C05 home defense anchored on Spines/Queens against remembered threats (0.8 inside, 1.3 outside),
  C06 economic recovery once the enemy has left our half; a third natural Spine against a Roach timing,
  C07 bounded state (kills list pruned to 180 s; stage/defend_since scalars in state['army']).

Pure functions emit intents; the adapter submits them. SUCCESS never means engine acceptance.
Per-tick derived data lives in obs['ix'] (the observation is rebuilt every tick); the explicit
state holds only memory that is pruned to live tags, bounded map sites or short time windows.
"""
POLICY_API_VERSION = 1
UNIT_TYPES = [104, 105, 106, 89, 86, 151, 103, 116, 100, 101, 88, 97, 91, 90, 126, 110, 107, 688, 687, 129, 128, 99, 98, 94, 92, 112, 87, 138, 137, 502, 503, 114, 108, 9, 118, 117, 109, 102, 8, 111, 499]

HATCHERY = 86
LAIR = 100
HIVE = 101
DRONE = 104
OVERLORD = 106
OVERSEER = 129
ZERGLING = 105
QUEEN = 126
ROACH = 110
RAVAGER = 688
HYDRALISK = 107
CORRUPTOR = 112
LARVA = 151
EXTRACTOR = 88
POOL = 89
WARREN = 97
DEN = 91
EVO = 90
SPINE = 98
SPORE = 99
PIT = 94
SPIRE = 92

TOWN_TYPES = [86, 100, 101]
ARMY_TYPES = [105, 110, 688, 107, 112]
WORKER_TYPES = [104, 116, 45, 84]
TUMOR_TYPES = [87, 137, 138]
HARMLESS_TYPES = [103, 151, 106, 129, 128, 687, 113, 501, 12, 13, 14, 15, 16, 17, 892, 893, 1912, 87, 137, 138, 8, 150]
ANTI_AIR_TYPES = [126, 107, 108, 112, 99, 111, 117, 125, 494]
AIR_ONLY_ATTACKERS = [112, 99]
GROUND_ONLY_OWN = [105, 110, 688]
STRUCTURE_TARGET_LAST = 10

ABILITY_INJECT = 251
ABILITY_TRANSFUSE = 1664
ABILITY_TUMOR_QUEEN = 1694
ABILITY_TUMOR_SPREAD = 1733
ABILITY_BILE = 2338
ABILITY_CANCEL = 314
GATHER_ABILITIES = [1183, 3666]
RETURN_ABILITIES = [1184, 3667]
ATTACK_ABILITIES = [23, 3674]
MOVE_ABILITIES = [16, 3794]
BUFF_INJECTED = 11

CREATION_FALLBACK = {'104': 1342, '105': 1343, '106': 1344, '110': 1351, '107': 1345, '112': 1353, '126': 1632,
                     '100': 1216, '101': 1218, '86': 1152, '88': 1154, '89': 1155, '90': 1156, '91': 1157,
                     '92': 1158, '94': 1160, '97': 1165, '98': 1166, '99': 1167, '688': 2330, '129': 1448}
COSTS = {'104': [50, 0, 1], '105': [50, 0, 1], '106': [100, 0, 0], '126': [150, 0, 2], '110': [75, 25, 2],
         '688': [25, 75, 1], '107': [100, 50, 2], '112': [150, 100, 2], '129': [50, 50, 0], '100': [150, 100, 0],
         '101': [200, 150, 0], '86': [300, 0, 0], '88': [25, 0, 0], '89': [200, 0, 0], '90': [75, 0, 0],
         '91': [100, 100, 0], '92': [200, 200, 0], '94': [100, 100, 0], '97': [150, 0, 0], '98': [100, 0, 0],
         '99': [75, 0, 0]}
PREREQ = {'105': [89], '126': [89], '110': [97], '688': [97], '107': [91], '112': [92], '129': [100, 101],
          '100': [89], '101': [94], '97': [89], '98': [89], '99': [89], '90': [89], '91': [100, 101],
          '94': [100, 101], '92': [100, 101]}
SUPPLY_OF = {'105': 0.5, '9': 0.5, '110': 2, '688': 3, '107': 2, '112': 2, '126': 2, '111': 2, '494': 3, '493': 3,
             '502': 3, '503': 3, '109': 6, '131': 6, '114': 4, '108': 2, '118': 2, '117': 2, '119': 0.5, '115': 0.5,
             '690': 3, '127': 2, '125': 2, '489': 0, '693': 0, '289': 0}
WEIGHT = {'105': 0.55, '9': 1.4, '110': 2.2, '688': 3.0, '107': 2.4, '126': 2.0, '111': 3.0, '127': 3.0,
          '494': 3.0, '493': 3.0, '502': 4.5, '503': 5.0, '109': 8.0, '131': 8.0, '114': 6.0, '108': 2.4,
          '112': 2.0, '98': 3.5, '139': 1.0, '99': 0.8, '289': 0.3, '489': 1.2, '693': 1.5, '118': 2.2,
          '117': 2.4, '119': 0.55, '115': 1.4, '690': 3.0, '125': 2.0, '104': 0.15, '116': 0.1}
TARGET_PRIORITY = {'106': 8, '129': 8, '9': 0, '115': 0, '111': 1, '127': 1, '503': 1, '502': 2, '494': 2, '493': 2, '114': 2,
                   '688': 3, '690': 3, '107': 3, '117': 3, '108': 3, '126': 4, '125': 4, '112': 4, '110': 5,
                   '118': 5, '109': 5, '131': 5, '105': 6, '119': 6, '98': 7, '99': 8, '104': 9, '116': 9}
UNIT_RANGE = {'110': 4.0, '688': 6.0, '107': 5.0, '105': 0.5, '112': 6.0, '126': 5.0}
UNIT_DAMAGE = {'110': 16, '688': 16, '107': 12, '105': 5, '112': 14, '126': 8}
# upgrade, producer, research ability, minerals, gas, previous level, required tech (0 none)
UPGRADE_QUEUE = [[59, 90, 1192, 100, 100, 0, 0], [2, 97, 216, 100, 100, 0, 100], [56, 90, 1189, 150, 150, 0, 0],
                 [134, 91, 1282, 100, 100, 0, 0], [135, 91, 1283, 100, 100, 0, 0], [60, 90, 1193, 150, 150, 59, 100],
                 [57, 90, 1190, 225, 225, 56, 100], [61, 90, 1194, 200, 200, 60, 101], [58, 90, 1191, 300, 300, 57, 101],
                 [62, 86, 1223, 100, 100, 0, 101]]
TECH_OFFSETS = [[6.5, 0], [6.5, 4.5], [6.5, -4.5], [9.5, 2], [9.5, -2.5], [6.5, 8.5], [6.5, -8.5], [10, 6.5],
                [10, -6.5], [3, 7.5], [3, -7.5], [12, 0], [4, 10], [4, -10]]
# S01: the first Overlord takes the enemy-natural watch post (index 2), then natural front (0), third (1), ...
OVERLORD_POST_ORDER = [2, 0, 1, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25, 26, 27, 28, 29, 30, 31, 32, 33, 34, 35, 36, 37, 38, 39]
CREEP_SPOTS = [[8, 0], [8, 6], [8, -6], [14, 0], [14, 6], [14, -6], [20, 0], [20, 6], [20, -6], [26, 0], [26, 6], [26, -6]]


def initial_state():
    return {'now': 0.0, 'map': None, 'phase': 'opening',
            'flags': {'rush_at': -999, 'air_at': -999, 'brood_at': -999, 'cloak_at': -999, 'bane_at': -999,
                      'ultra_at': -999, 'muta_peak': 0, 'one_base_at': -999, 'flood_at': -999,
                      'enemy_natural_seen_at': -999, 'enemy_site_0_at': -999, 'enemy_site_1_at': -999},
            'gas_cap': 3,
            'enemy_structures': {}, 'enemy_units': {}, 'visits': {}, 'bad_sites': {},
            'build_issued': {}, 'build_attempts': {}, 'research_at': {},
            'roles': {}, 'queen_base': {}, 'inject_lock': {}, 'cast_lock': {}, 'bile_at': {},
            'tumor_tries': {}, 'creep': {'cast_at': -999, 'spot': -1, 'tumors': 0}, 'creep_fail': {},
            'last_cmd': {}, 'overlord_posts': {}, 'evac_at': {},
            'army': {'mode': 'gather', 'since': 0.0, 'target': None, 'launch_supply': 0, 'retreat_at': -999,
                     'best_d': None, 'progress_at': 0.0, 'skip': {}, 'batch_since': None, 'attacks': 0,
                     'target_key': None, 'check_pos': None, 'check_at': 0.0, 'peak_threat': 0.0,
                     'counters': 0, 'last_engage': False, 'gain_at': 0.0,
                     'stage': None, 'defend_since': -999.0,
                     'own_lost': 0.0, 'attack_kills': 0.0, 'failed': [], 'direct_key': None, 'last_attack': None},
            'kills': [], 'army_seen': {},
            'expander': None, 'scout_made_at': -999, 'transfer_at': 0.0,
            'starve': {'at': 0.0, 'n': 0}, 'last_town_seen': -999, 'last_army_seen': -999,
            'stats': {'first_attack_at': None, 'mode_changes': 0}}


# ---------------------------------------------------------------- basic geometry and filters

def done(state, intents):
    return {'status': 'SUCCESS', 'state': state, 'intents': intents}


def d2(a, b):
    dx = a['x'] - b['x']
    dy = a['y'] - b['y']
    return dx * dx + dy * dy


def square_root(value):
    if value <= 0:
        return 0.0
    estimate = 1.0
    for threshold in [4, 16, 64, 256, 1024, 4096, 16384, 65536, 262144]:
        if value > threshold:
            estimate = estimate * 2
    for step in range(5):
        estimate = (estimate + value / estimate) / 2
    return estimate


def dist(a, b):
    return square_root(d2(a, b))


def xy(p):
    return {'x': p['x'], 'y': p['y']}


def clamp_point(state, x, y):
    info = state['map']
    return {'x': max(0.5, min(info['w'] - 0.5, x)), 'y': max(0.5, min(info['h'] - 0.5, y))}


def point_target(state, p):
    q = clamp_point(state, p['x'], p['y'])
    return {'kind': 'point', 'x': q['x'], 'y': q['y']}


def unit_target(u):
    return {'kind': 'unit', 'tag': u['tag']}


def toward(state, start, end, amount, lateral):
    dx = end['x'] - start['x']
    dy = end['y'] - start['y']
    length = max(0.01, square_root(dx * dx + dy * dy))
    return clamp_point(state, start['x'] + (amount * dx - lateral * dy) / length,
                       start['y'] + (amount * dy + lateral * dx) / length)


def centroid(rows):
    if not rows:
        return None
    return {'x': sum(u['x'] for u in rows) / len(rows), 'y': sum(u['y'] for u in rows) / len(rows)}


def nearest(rows, p):
    best = None
    best_d = 0
    for u in rows:
        value = d2(u, p)
        if best is None or value < best_d:
            best = u
            best_d = value
    return best


def within(rows, p, radius):
    limit = radius * radius
    return [u for u in rows if d2(u, p) <= limit]


def health_fraction(u):
    top = u['health_max'] + (u.get('shield_max', 0) or 0)
    return (u['health'] + u.get('shield', 0)) / max(1.0, top if top > 0 else 1.0)


def grid_add(grid, u):
    key = int(u['x'] / 8) * 1000 + int(u['y'] / 8)
    grid.setdefault(key, []).append(u)


def grid_near(grid, p, radius):
    found = []
    limit = radius * radius
    for cx in range(int((p['x'] - radius) / 8) - 1, int((p['x'] + radius) / 8) + 1):
        for cy in range(int((p['y'] - radius) / 8) - 1, int((p['y'] + radius) / 8) + 1):
            for u in grid.get(cx * 1000 + cy, []):
                if d2(u, p) <= limit:
                    found.append(u)
    return found


def grid_any(grid, p, radius):
    limit = radius * radius
    for cx in range(int((p['x'] - radius) / 8) - 1, int((p['x'] + radius) / 8) + 1):
        for cy in range(int((p['y'] - radius) / 8) - 1, int((p['y'] + radius) / 8) + 1):
            for u in grid.get(cx * 1000 + cy, []):
                if d2(u, p) <= limit:
                    return True
    return False


def type_weight(unit_type):
    return WEIGHT.get(str(unit_type), 2.0)


def is_harmful_enemy(e):
    t = e['unit_type']
    if t in HARMLESS_TYPES or t in WORKER_TYPES:
        return False
    if e['is_structure'] and t not in [98, 99, 139, 140]:
        return False
    return True


def enemy_ground_weight(e):
    if e['unit_type'] in AIR_ONLY_ATTACKERS:
        return 0.0
    return type_weight(e['unit_type']) * max(0.3, health_fraction(e))


def upgrade_bonus(obs):
    levels = sum(1 for u in obs['upgrades'] if u in [59, 60, 61, 56, 57, 58])
    return 1.0 + 0.08 * levels


def own_weight(u, bonus):
    return type_weight(u['unit_type']) * max(0.3, health_fraction(u)) * bonus


def can_attack_air(unit_type):
    return unit_type in [107, 126, 112, 99]


def can_attack_ground(unit_type):
    return unit_type not in [112, 99]


def creation_ability(obs, unit_type):
    data = obs['unit_data'].get(str(unit_type))
    if data and data.get('creation_ability_id'):
        return data['creation_ability_id']
    return CREATION_FALLBACK.get(str(unit_type))


def order_ability(u):
    return u['orders'][0]['ability_id'] if u['orders'] else None


def has_order(u, ability):
    for o in u['orders']:
        if o['ability_id'] == ability:
            return True
    return False


def recent(state, key, window):
    return state['now'] - state['flags'].get(key, -999) <= window


# ---------------------------------------------------------------- map analysis (once per game)

def analyze_map(obs):
    info = obs['map']
    start = {'x': info['start']['x'], 'y': info['start']['y']}
    middle = {'x': info['center']['x'], 'y': info['center']['y']}
    sites = [{'x': e['x'], 'y': e['y']} for e in info['expansions']]
    if info['enemy_starts']:
        enemy = {'x': info['enemy_starts'][0]['x'], 'y': info['enemy_starts'][0]['y']}
    else:
        enemy = {'x': info['width'] - start['x'], 'y': info['height'] - start['y']}
    own_near = sorted([s for s in sites if d2(s, start) > 36], key=lambda s: d2(s, start))[:3]
    if own_near:
        natural = min(own_near, key=lambda s: dist(s, start) + dist(s, middle))
    else:
        natural = {'x': start['x'] + (middle['x'] - start['x']) * 0.2, 'y': start['y'] + (middle['y'] - start['y']) * 0.2}
    enemy_near = sorted([s for s in sites if d2(s, enemy) > 36], key=lambda s: d2(s, enemy))[:3]
    if enemy_near:
        enemy_natural = min(enemy_near, key=lambda s: dist(s, enemy) + dist(s, middle))
    else:
        enemy_natural = {'x': enemy['x'] + (middle['x'] - enemy['x']) * 0.2, 'y': enemy['y'] + (middle['y'] - enemy['y']) * 0.2}
    enemy_candidates = [xy(s) for s in enemy_near[:2]] if enemy_near else [enemy_natural]
    return {'w': info['width'], 'h': info['height'], 'start': start, 'center': middle, 'enemy': enemy,
            'natural': natural, 'enemy_natural': enemy_natural, 'enemy_natural_candidates': enemy_candidates,
            'sites': sites}


def site_index(state, p, radius):
    best = -1
    best_d = radius * radius
    for i, s in enumerate(state['map']['sites']):
        value = d2(s, p)
        if value <= best_d:
            best = i
            best_d = value
    return best


# ---------------------------------------------------------------- per-tick index (lives in obs, never in state)

def build_index(obs, state):
    by_type = {}
    tags = {}
    grid = {}
    sgrid = {}
    orders = {}
    for u in obs['own_units']:
        tags[u['tag']] = u
        by_type.setdefault(u['unit_type'], []).append(u)
        grid_add(grid, u)
        if u['is_structure'] and u['unit_type'] not in TUMOR_TYPES:
            grid_add(sgrid, u)
        for o in u['orders']:
            orders[o['ability_id']] = orders.get(o['ability_id'], 0) + 1
    egrid = {}
    enemies = obs['enemy_units']
    for e in enemies:
        grid_add(egrid, e)
    minerals = [n for n in obs['neutral_units'] if n['mineral_contents'] > 0]
    geysers = [n for n in obs['neutral_units'] if n['vespene_contents'] > 0]
    towns = []
    for t in TOWN_TYPES:
        towns.extend(by_type.get(t, []))
    towns.sort(key=lambda u: u['tag'])
    bases = []
    for t in towns:
        index = site_index(state, t, 6)
        patches = [p for p in minerals if d2(p, t) <= 121]
        gas = [g for g in geysers if d2(g, t) <= 121]
        bases.append({'tag': t['tag'], 'x': t['x'], 'y': t['y'], 'unit': t, 'site': index,
                      'ready': t['build_progress'] >= 1, 'progress': t['build_progress'],
                      'patches': patches, 'geysers': gas, 'resource': index >= 0})
    ix = {'by_type': by_type, 'tags': tags, 'grid': grid, 'sgrid': sgrid, 'egrid': egrid, 'orders': orders,
          'enemies': enemies, 'minerals': minerals, 'geysers': geysers, 'towns': towns, 'bases': bases,
          'ledger': {'m': obs['minerals'], 'g': obs['vespene'], 's': obs['supply_left'], 'used': {},
                     'res_m': 0, 'res_g': 0, 'notes': []},
          'bonus': upgrade_bonus(obs)}
    reserve_in_flight_builds(obs, ix)
    ix['ready_towns'] = [t for t in towns if t['build_progress'] >= 1]
    ix['resource_bases'] = [b for b in bases if b['resource']]
    ix['mining_bases'] = [b for b in bases if b['resource'] and b['ready'] and len(b['patches']) >= 3]
    ix['larvae'] = sorted(by_type.get(LARVA, []), key=lambda u: u['tag'])
    ix['drones'] = by_type.get(DRONE, [])
    return ix


def reserve_in_flight_builds(obs, ix):
    """A walking builder pays on arrival; keep its cost reserved so larvae do not spend it meanwhile."""
    abilities = {}
    for key in COSTS:
        ability = creation_ability(obs, int(key))
        if ability is not None and int(key) in [86, 88, 89, 90, 91, 92, 94, 97, 98, 99]:
            abilities[ability] = COSTS[key]
    ledger = ix['ledger']
    for w in ix['by_type'].get(DRONE, []):
        for o in w['orders']:
            cost = abilities.get(o['ability_id'])
            if cost:
                ledger['res_m'] += cost[0]
                ledger['res_g'] += cost[1]


def units_of(ix, unit_type):
    return ix['by_type'].get(unit_type, [])


def ready_units(ix, unit_type):
    return [u for u in ix['by_type'].get(unit_type, []) if u['build_progress'] >= 1]


def has_ready(ix, unit_type):
    if unit_type == LAIR:
        return bool(ready_units(ix, LAIR) or ready_units(ix, HIVE))
    for u in ix['by_type'].get(unit_type, []):
        if u['build_progress'] >= 1:
            return True
    return False


def has_any(ix, unit_type):
    return bool(ix['by_type'].get(unit_type, []))


def prerequisites_met(ix, unit_type):
    needs = PREREQ.get(str(unit_type))
    if not needs:
        return True
    return any(has_ready(ix, t) for t in needs)


def pending_count(obs, ix, unit_type):
    ability = creation_ability(obs, unit_type)
    if ability is None:
        return 0
    return ix['orders'].get(ability, 0)


def unit_total(obs, ix, unit_type):
    """Ready + unfinished units of a type plus eggs/morph orders (Zergling eggs hold a pair)."""
    count = len(units_of(ix, unit_type))
    pending = pending_count(obs, ix, unit_type)
    if unit_type == ZERGLING:
        pending = pending * 2
    if unit_type == RAVAGER:
        count += len(units_of(ix, 687))
    if unit_type == OVERSEER:
        count += len(units_of(ix, 128))
    if unit_type == LAIR:
        count += len(units_of(ix, HIVE))
    return count + pending


def drone_total(obs, ix):
    return len(ix['drones']) + pending_count(obs, ix, DRONE)


def army_units(state, ix):
    rows = []
    for t in ARMY_TYPES:
        for u in ix['by_type'].get(t, []):
            role = state['roles'].get(str(u['tag']))
            if role in ['scout_a', 'scout_b']:
                continue
            if u['unit_type'] == ROACH and has_order(u, 2330):
                continue
            rows.append(u)
    return rows


def army_supply_of(rows):
    return sum(SUPPLY_OF.get(str(u['unit_type']), 0) for u in rows)


def army_supply_total(obs, state, ix):
    supply = army_supply_of(army_units(state, ix))
    for t in [ZERGLING, ROACH, HYDRALISK, CORRUPTOR]:
        pending = pending_count(obs, ix, t)
        supply += pending * (1 if t == ZERGLING else SUPPLY_OF[str(t)])
    supply += 3 * len(units_of(ix, 687))
    return supply


def main_town(state, ix):
    start = state['map']['start']
    ready = [t for t in ix['ready_towns'] if d2(t, start) <= 36]
    if ready:
        return ready[0]
    return nearest(ix['ready_towns'], start)


def natural_base(state, ix):
    nat = state['map']['natural']
    for b in ix['bases']:
        if d2(b, nat) <= 36:
            return b
    return None


# ---------------------------------------------------------------- ledger and command helpers

def emit(ix, out, actor, intent, cost, protected):
    ledger = ix['ledger']
    if actor is None or actor['tag'] in ledger['used']:
        return False
    minerals = ledger['m'] - ledger.get('hard_m', 0) - (0 if protected else ledger['res_m'])
    gas = ledger['g'] - (0 if protected else ledger['res_g'])
    if cost[0] > 0 and minerals < cost[0]:
        return False
    if cost[1] > 0 and gas < cost[1]:
        return False
    if cost[2] > 0 and ledger['s'] < cost[2]:
        return False
    out.append(intent)
    ledger['used'][actor['tag']] = True
    ledger['m'] -= cost[0]
    ledger['g'] -= cost[1]
    ledger['s'] -= cost[2]
    return True


def reserve(ix, minerals, gas):
    ledger = ix['ledger']
    if ledger.get('discretionary', 0) + minerals > 500:
        return False
    ledger['discretionary'] = ledger.get('discretionary', 0) + minerals
    ledger['res_m'] += minerals
    ledger['res_g'] += gas
    return True


def free_actor(ix, u):
    return u['tag'] not in ix['ledger']['used']


def target_signature(target):
    if target['kind'] == 'unit':
        return {'tag': target['tag']}
    return {'x': target['x'], 'y': target['y']}


def same_signature(left, right, tolerance):
    if 'tag' in left or 'tag' in right:
        return left.get('tag') == right.get('tag')
    return d2(left, right) <= tolerance * tolerance


def order_matches(u, kind, target, tolerance):
    if not u['orders']:
        return False
    o = u['orders'][0]
    if kind == 'attack':
        abilities = ATTACK_ABILITIES
    elif kind == 'move':
        abilities = MOVE_ABILITIES
    else:
        abilities = GATHER_ABILITIES
    if o['ability_id'] not in abilities or not o.get('target'):
        return False
    t = o['target']
    if target['kind'] == 'unit':
        return t.get('kind') == 'unit' and t.get('tag') == target['tag']
    return t.get('kind') == 'point' and (t['x'] - target['x']) * (t['x'] - target['x']) + (t['y'] - target['y']) * (t['y'] - target['y']) <= tolerance * tolerance


def command(state, ix, out, u, kind, target, min_gap):
    """Issue move/attack/gather once; avoid re-sending the same order or spamming within min_gap."""
    if not free_actor(ix, u):
        return False
    key = str(u['tag'])
    now = state['now']
    signature = target_signature(target)
    last = state['last_cmd'].get(key)
    if order_matches(u, kind, target, 2.0):
        return False
    if last:
        if now - last['at'] < min_gap:
            return False
        if last['k'] == kind and same_signature(last['s'], signature, 2.0) and not u['is_idle'] and now - last['at'] < 3:
            return False
    out.append({'kind': kind, 'unit_tag': u['tag'], 'target': target})
    ix['ledger']['used'][u['tag']] = True
    state['last_cmd'][key] = {'k': kind, 's': signature, 'at': now}
    return True


def cast(state, ix, out, u, ability, target, lock_seconds):
    if not free_actor(ix, u):
        return False
    key = str(u['tag'])
    if state['now'] < state['cast_lock'].get(key, -999):
        return False
    intent = {'kind': 'cast', 'unit_tag': u['tag'], 'ability_id': ability}
    if target is not None:
        intent['target'] = target
    out.append(intent)
    ix['ledger']['used'][u['tag']] = True
    state['cast_lock'][key] = state['now'] + lock_seconds
    state['last_cmd'][key] = {'k': 'cast', 's': {'x': u['x'], 'y': u['y']}, 'at': state['now']}
    return True


# ---------------------------------------------------------------- observation memory (C08, C11)

def remember_enemies(obs, state, ix):
    now = state['now']
    structures = state['enemy_structures']
    mobile = state['enemy_units']
    visible = {}
    for e in ix['enemies']:
        key = str(e['tag'])
        visible[key] = True
        t = e['unit_type']
        if t in TUMOR_TYPES:
            continue
        if e['is_structure']:
            structures[key] = {'t': t, 'x': e['x'], 'y': e['y'], 'seen': now}
            if t in TOWN_TYPES:
                state['last_town_seen'] = now
        elif t not in HARMLESS_TYPES or t == OVERSEER:
            mobile[key] = {'t': t, 'x': e['x'], 'y': e['y'], 'seen': now, 'hp': health_fraction(e),
                           'air': e['is_flying']}
            if is_harmful_enemy(e):
                state['last_army_seen'] = now
    for key in list(structures.keys()):
        if key in visible:
            continue
        row = structures[key]
        if grid_any(ix['grid'], row, 5.5) or (row['t'] not in TOWN_TYPES and now - row['seen'] > 600):
            structures.pop(key)
    for key in list(mobile.keys()):
        if key in visible:
            continue
        row = mobile[key]
        vanished_in_view = now - row['seen'] <= 1.0 and not row['air'] and grid_any(ix['grid'], row, 4.5)
        if vanished_in_view:
            record_inferred_kill(state, row)
        if vanished_in_view or now - row['seen'] > 180:
            mobile.pop(key)


def record_inferred_kill(state, row):
    """C01/S04: a ground enemy that vanished within 1 s of being seen beside one of our units is counted as
    killed (an inference; burrow or a fast exit can be miscounted). Entries are pruned after 180 s."""
    t = row['t']
    if t in WORKER_TYPES or t in HARMLESS_TYPES:
        return
    weight = type_weight(t) * max(0.5, row['hp'])
    state['kills'].append([state['now'], weight])
    if state['army']['mode'] == 'attack':
        # Z04: inferred kills of the current attack (a scalar reset at each launch).
        state['army']['attack_kills'] = state['army'].get('attack_kills', 0.0) + weight


def kills_recent(state, since):
    """Inferred enemy army weight killed at or after the given game time."""
    return sum(k[1] for k in state['kills'] if k[0] >= since)


def enemy_army_memory(state, window):
    now = state['now']
    strength = 0.0
    supply = 0.0
    air = 0.0
    counts = {}
    for row in state['enemy_units'].values():
        if now - row['seen'] > window:
            continue
        t = row['t']
        if t in WORKER_TYPES or t in HARMLESS_TYPES:
            continue
        w = type_weight(t) * max(0.5, row['hp'])
        strength += w
        supply += SUPPLY_OF.get(str(t), 2)
        if row['air']:
            air += w
        counts[str(t)] = counts.get(str(t), 0) + 1
    return {'strength': strength, 'supply': supply, 'air': air, 'counts': counts}


def threat_supply_by_half(state, window, factor):
    """Enemy army last seen on our half counts fully, on its own half at half weight."""
    now = state['now']
    start = state['map']['start']
    enemy = state['map']['enemy']
    total = 0.0
    for row in state['enemy_units'].values():
        if now - row['seen'] > window or row['t'] in WORKER_TYPES or row['t'] in HARMLESS_TYPES:
            continue
        supply = SUPPLY_OF.get(str(row['t']), 2)
        total += supply * (factor if d2(row, start) < d2(row, enemy) else 0.5)
    return total


def enemy_prior_supply(now):
    if now < 150:
        return 0.0
    return min(90.0, 0.45 * (now - 150) / 4)


def non_queen_army_strength(state, window):
    """C01: remembered enemy army strength without Queens (Queens enter through queen_allowance)."""
    now = state['now']
    strength = 0.0
    for row in state['enemy_units'].values():
        t = row['t']
        if now - row['seen'] > window or t == QUEEN or t in WORKER_TYPES or t in HARMLESS_TYPES:
            continue
        strength += type_weight(t) * max(0.5, row['hp'])
    return strength


def enemy_estimate(state):
    """C01/S05: max(remembered non-Queen army in 60 s, 0.85 x in 180 s, time prior discounted by
    0.5 x inferred kills in 180 s). The parent used 0.7 x the 180 s memory and an undiscounted prior."""
    seen = non_queen_army_strength(state, 60)
    older = non_queen_army_strength(state, 180)
    prior = enemy_prior_supply(state['now']) * 1.1
    if state['now'] - state['last_army_seen'] <= 45:
        prior = prior * 0.7
    prior = max(0.0, prior - 0.5 * kills_recent(state, state['now'] - 180))
    return max(seen, 0.85 * older, prior)


def remembered_enemy_towns(state):
    return sum(1 for r in state['enemy_structures'].values() if r['t'] in TOWN_TYPES)


def queen_allowance(state):
    """C01: enemy Queens fight mostly at home and are rarely seen; expect min(5, towns + 2) of them, or more
    when more were remembered in 240 s. 1.4 = Queen weight 2.0 x 0.7."""
    now = state['now']
    seen = sum(1 for r in state['enemy_units'].values() if r['t'] == QUEEN and now - r['seen'] <= 240)
    return 1.4 * max(seen, min(5, remembered_enemy_towns(state) + 2))


def target_defense(state, point):
    """C01: remembered enemy Spines within 18 of the attack point (3.5 each, at most 6) plus the Queen allowance."""
    spines = 0
    if point is not None:
        for row in state['enemy_structures'].values():
            if row['t'] in [98, 139] and d2(row, point) <= 324:
                spines += 1
    return 3.5 * min(6, spines) + queen_allowance(state)


def enemy_force_at(state, ix, target):
    """C01: enemy force our army would meet at the target: army estimate plus the target's defenses."""
    return ix['estimate'] + target_defense(state, target)


def update_flags(obs, state, ix):
    now = state['now']
    flags = state['flags']
    lings = 0
    near_lings = 0
    mutas = 0
    for e in ix['enemies']:
        t = e['unit_type']
        if t == 105:
            lings += 1
            if on_our_half(state, e):
                near_lings += 1
        elif t == 108:
            mutas += 1
        if t in [108, 114] or (t == 112 and now > 420):
            flags['air_at'] = now
        if t == 92 or t == 102:
            flags['air_at'] = max(flags['air_at'], now - 60)
        if t == 114:
            flags['brood_at'] = now
        if t in [502, 503, 504, 499]:
            flags['cloak_at'] = now
        if t in [9, 115, 96] and now < 360 or t in [9, 115] and now >= 360:
            flags['bane_at'] = now
        if t in [109, 131, 93]:
            flags['ultra_at'] = now
        if now < 230 and (t in [110, 97, 96] or t == 9):
            flags['rush_at'] = now
        if t == POOL and now < 100:
            flags['rush_at'] = now
    if now < 270 and lings >= 4:
        flags['rush_at'] = now
    update_ling_flood(state, near_lings)
    update_one_base(state, ix)
    if now < 330:
        visible_army = sum(SUPPLY_OF.get(str(e['unit_type']), 1) for e in ix['enemies'] if is_harmful_enemy(e) and not e['is_flying'])
        if visible_army >= 10:
            flags['rush_at'] = now
    if now < 300:
        nat = state['map']['natural']
        early = [e for e in ix['enemies'] if is_harmful_enemy(e) and d2(e, nat) <= 2025]
        if sum(SUPPLY_OF.get(str(e['unit_type']), 1) for e in early) >= 6:
            flags['rush_at'] = now
    if mutas > flags['muta_peak'] or now - flags['air_at'] > 120:
        flags['muta_peak'] = mutas if now - flags['air_at'] <= 120 else 0


def enemy_lings_remembered(state, window):
    """Distinct enemy Zergling tags seen within the window (mobile memory is tag-keyed, so no double counts)."""
    now = state['now']
    return sum(1 for row in state['enemy_units'].values() if row['t'] == ZERGLING and now - row['seen'] <= window)


def on_our_half(state, p):
    """Z01: a point nearer our start than the public enemy start."""
    return d2(p, state['map']['start']) < d2(p, state['map']['enemy'])


def enemy_lings_on_our_half(state, window):
    """Z01: distinct enemy Zergling tags last seen on our half within the window."""
    now = state['now']
    return sum(1 for row in state['enemy_units'].values()
               if row['t'] == ZERGLING and now - row['seen'] <= window and on_our_half(state, row))


def update_ling_flood(state, near_lings):
    """C02/S04 + Z01: a mass-Zergling force coming at us (10 visible on our half at once, or 12 remembered on
    our half in 30 s) before 12:00. The parent counted lings anywhere (12 visible / 16 remembered), so an
    Overlord watching the enemy's own natural raised the flag in all 16 traced games (00-zerg-4 at 345 s: 0 lings
    on our half, 16 on theirs). The lower thresholds still catch the 06-zerg-4 AI timing (11 lings on our half
    at 285 s)."""
    now = state['now']
    if now >= 720:
        return
    if near_lings >= 10 or enemy_lings_on_our_half(state, 30) >= 12:
        state['flags']['flood_at'] = now


def update_one_base(state, ix):
    """C02/S02: inference only. Both candidate enemy natural sites were looked at before 4:30 and neither has a
    townhall. (On Acropolis the AI expands to the site nearest its main, not the one our analysis calls natural.)"""
    now = state['now']
    flags = state['flags']
    candidates = state['map']['enemy_natural_candidates']
    town_there = False
    for site in candidates:
        for e in ix['enemies']:
            if e['unit_type'] in TOWN_TYPES and d2(e, site) <= 64:
                town_there = True
        for row in state['enemy_structures'].values():
            if row['t'] in TOWN_TYPES and d2(row, site) <= 64:
                town_there = True
    if town_there:
        flags['enemy_natural_seen_at'] = now
        flags['one_base_at'] = -999
        return
    if now < 150 or now > 270 or flags['enemy_natural_seen_at'] > 0:
        return
    looked = 0
    for i, site in enumerate(candidates):
        key = 'enemy_site_' + str(i) + '_at'
        if grid_any(ix['grid'], site, 10):
            flags[key] = now
        if flags.get(key, -999) > 0:
            looked += 1
    if looked >= len(candidates):
        flags['one_base_at'] = now


def early_aggression(state):
    """Rush flag in the last 150 s, or the one-base inference in the last 90 s, before 7:00."""
    if state['now'] >= 420:
        return False
    return recent(state, 'rush_at', 150) or recent(state, 'one_base_at', 90)


def ling_flood(state):
    return recent(state, 'flood_at', 120)


def update_visits(obs, state, ix):
    for i, site in enumerate(state['map']['sites']):
        if grid_any(ix['grid'], site, 7):
            state['visits'][str(i)] = state['now']
    for key in list(state['bad_sites'].keys()):
        if state['now'] >= state['bad_sites'][key]:
            state['bad_sites'].pop(key)


def prune_state(obs, state, ix):
    """Every tag-keyed collection is cut to live own tags each tick (tags are never reused)."""
    tags = ix['tags']
    for field in ['roles', 'queen_base', 'cast_lock', 'bile_at', 'tumor_tries', 'last_cmd', 'overlord_posts']:
        mapping = state[field]
        for key in list(mapping.keys()):
            tag = int(key[1:]) if key.startswith('t') else int(key)
            if tag not in tags:
                mapping.pop(key)
            elif field == 'cast_lock' and state['now'] - mapping[key] > 30:
                mapping.pop(key)
    for key in list(state['inject_lock'].keys()):
        if int(key) not in tags or state['now'] - state['inject_lock'][key] > 30:
            state['inject_lock'].pop(key)
    for key in list(state['evac_at'].keys()):
        if int(key) not in tags or state['now'] - state['evac_at'][key] > 60:
            state['evac_at'].pop(key)
    for key in list(state['queen_base'].keys()):
        if state['queen_base'][key] not in tags:
            state['queen_base'].pop(key)
    now = state['now']
    for key in list(state['build_issued'].keys()):
        if now - state['build_issued'][key]['at'] > 4:
            state['build_issued'].pop(key)
    for key in list(state['build_attempts'].keys()):
        if now - state['build_attempts'][key]['at'] > 300:
            state['build_attempts'].pop(key)
    for key in list(state['research_at'].keys()):
        if now - state['research_at'][key] > 8 or int(key) in obs['upgrades']:
            state['research_at'].pop(key)
    for key in list(state['creep_fail'].keys()):
        if now - state['creep_fail'][key]['at'] > 240:
            state['creep_fail'].pop(key)
    skip = state['army']['skip']
    for key in list(skip.keys()):
        if now >= skip[key]:
            skip.pop(key)
    # C07: inferred kills are read for at most 180 s (enemy_estimate, counter gate); older entries are dropped.
    state['kills'] = [k for k in state['kills'] if now - k[0] <= 180]
    # Z07: failed attacks are read for 180 s only (attack_trigger margin).
    state['army']['failed'] = [at for at in state['army']['failed'] if now - at <= 180]
    expander = state['expander']
    if expander and (expander['tag'] not in tags or now - expander['at'] > 75):
        state['expander'] = None


def assess_home_threat(obs, state, ix):
    towns = ix['towns']
    homes = list(towns)
    if state['now'] < 900 or natural_base(state, ix):
        homes.append(state['map']['natural'])
    threats = []
    worker_threats = []
    approach = []
    for e in ix['enemies']:
        near_town = False
        closest = None
        for t in homes:
            value = d2(e, t)
            if closest is None or value < closest:
                closest = value
            if value <= 484:
                near_town = True
                break
        if not near_town and not grid_any(ix['sgrid'], e, 11):
            if closest is not None and closest <= 1156 and is_harmful_enemy(e) and not e['is_flying']:
                approach.append(e)
            continue
        if e['unit_type'] in WORKER_TYPES:
            worker_threats.append(e)
        elif is_harmful_enemy(e):
            threats.append(e)
    ix['approach'] = approach
    ix['approach_strength'] = sum(enemy_ground_weight(e) for e in approach)
    ix['approach_center'] = centroid(approach)
    ground = sum(enemy_ground_weight(e) for e in threats if not e['is_flying'])
    air = sum(type_weight(e['unit_type']) * max(0.3, health_fraction(e)) for e in threats if e['is_flying'])
    center = centroid(threats)
    ix['threats'] = threats
    ix['worker_threats'] = worker_threats
    ix['threat_ground'] = ground
    ix['threat_air'] = air
    ix['threat_strength'] = ground + air
    ix['threat_center'] = center
    ix['threat_town'] = nearest(towns, center) if center else None
    ix['major_threat'] = ground + air >= 2.0
    ix['home_defense'] = home_defense_strength(state, ix)


def home_defense_strength(state, ix):
    """E03: army units (not scouts) + 2.0 per ready Queen + 3.5 per ready Spine; used for the rush drone pause."""
    total = 0.0
    for t in ARMY_TYPES:
        for u in ix['by_type'].get(t, []):
            if state['roles'].get(str(u['tag'])) in ['scout_a', 'scout_b']:
                continue
            total += own_weight(u, ix['bonus'])
    total += 2.0 * len(ready_units(ix, QUEEN))
    total += 3.5 * len(ready_units(ix, SPINE))
    return total


def remembered_enemy_ground(state, window):
    """Strength and supply of enemy ground army remembered in the window (all map positions)."""
    now = state['now']
    strength = 0.0
    supply = 0.0
    for row in state['enemy_units'].values():
        if now - row['seen'] > window or row['air'] or row['t'] in WORKER_TYPES or row['t'] in HARMLESS_TYPES:
            continue
        strength += type_weight(row['t']) * max(0.5, row['hp'])
        supply += SUPPLY_OF.get(str(row['t']), 2)
    return {'strength': strength, 'supply': supply}


def observe_world(obs, state):
    state['now'] = obs['game_seconds']
    if state['map'] is None:
        state['map'] = analyze_map(obs)
    ix = build_index(obs, state)
    obs['ix'] = ix
    remember_enemies(obs, state, ix)
    update_flags(obs, state, ix)
    update_visits(obs, state, ix)
    prune_state(obs, state, ix)
    track_own_army_losses(state, ix)
    assess_home_threat(obs, state, ix)
    return done(state, [])


def track_own_army_losses(state, ix):
    """Z04/Z07: own army units whose tag vanished from own_units since the last tick died (SC2 never reuses
    tags; a Roach cocoon keeps its tag). Their weight is added to army['own_lost'] while attacking.
    state['army_seen'] is replaced every tick by the live army, so it never holds a dead tag."""
    tags = ix['tags']
    army = state['army']
    previous = state.get('army_seen', {})
    if army['mode'] == 'attack':
        for key in previous:
            if int(key) not in tags:
                army['own_lost'] = army.get('own_lost', 0.0) + previous[key]
    current = {}
    for t in [105, 110, 688, 107, 112, 687]:
        for u in ix['by_type'].get(t, []):
            if u['build_progress'] >= 1:
                # A lost unit is lost at full value, whatever its health on the last tick it was seen.
                current[str(u['tag'])] = type_weight(ROACH if t == 687 else t)
    state['army_seen'] = current


# ---------------------------------------------------------------- strategy: phase, targets, composition (C03, C07)

def choose_phase(obs, state, ix):
    now = state['now']
    drones = drone_total(obs, ix)
    army = army_supply_of(army_units(state, ix))
    previous = state['phase']
    if previous == 'end_game':
        return 'end_game'
    no_towns = now - state['last_town_seen'] > 60 and not any(r['t'] in TOWN_TYPES for r in state['enemy_structures'].values())
    visited = sum(1 for v in state['visits'].values() if now - v <= 180)
    depleted = now >= 1200 and len(ix['mining_bases']) <= 2 and sum(sum(p['mineral_contents'] for p in b['patches']) for b in ix['mining_bases']) < 6000
    if now >= 900 and (no_towns and visited >= 6 or depleted):
        return 'end_game'
    if has_any(ix, HIVE) or pending_count(obs, ix, HIVE) or army >= 120 or now >= 660:
        return 'late_game'
    if has_ready(ix, LAIR) and drones >= 40:
        return 'mid_game'
    if has_any(ix, WARREN) and unit_total(obs, ix, QUEEN) >= 2 or now >= 240:
        return 'early_game'
    return 'opening'


def drone_target(obs, state, ix):
    target = 0
    for b in ix['resource_bases']:
        if b['ready']:
            target += min(16, 2 * len(b['patches'])) if b['patches'] else 0
        elif b['progress'] >= 0.0:
            target += 14
    for g in units_of(ix, EXTRACTOR):
        if g['vespene_contents'] > 0 or g['build_progress'] < 1:
            target += 3
    expander = state['expander']
    if expander:
        target += 8
    target = max(target, 16)
    return min(76, target)


def enemy_ground_on_our_half(state, window):
    """C03: supply of enemy ground army remembered within the window nearer our start than the enemy start."""
    now = state['now']
    start = state['map']['start']
    enemy = state['map']['enemy']
    total = 0.0
    for row in state['enemy_units'].values():
        if now - row['seen'] > window or row['air'] or row['t'] in WORKER_TYPES or row['t'] in HARMLESS_TYPES:
            continue
        if d2(row, start) < d2(row, enemy):
            total += SUPPLY_OF.get(str(row['t']), 2)
    return total


def recovery_drone_threshold(now, target):
    """C03/E09: 0.65 x a healthy drone curve (25 at 6:00 rising to 58 at 10:00, from the parent's winning
    games), never above 0.6 x the base-derived drone target. Calibration values."""
    healthy = 25 + 0.1375 * (now - 360)
    return min(0.6 * target, 0.65 * healthy)


def economy_recovery_active(obs, state, ix):
    """C06/E09: after an early trade, rebuild drones once the enemy has left our half (per-tick, no latch).
    Off under a home threat or a ling flood, while enemy ground was seen on our half in 30 s, or while home
    defense is below the enemy ground army remembered in 90 s. The parent's 150 s rush-flag exclusion is gone:
    in 06-zerg-3 it delayed recovery to 484 s although no enemy was on our half after 393 s."""
    now = state['now']
    if now < 330 or now >= 900:
        return False
    if len(ix['drones']) >= recovery_drone_threshold(now, ix['drone_target']):
        return False
    if ix['major_threat'] or ling_flood(state):
        return False
    if enemy_ground_on_our_half(state, 30) >= 4:
        return False
    return ix['home_defense'] >= remembered_enemy_ground(state, 90)['strength']


def safe_droning(obs, state, ix):
    """Z02: after 7:00, while the drone count is below the base-derived target, nothing threatens a base, no
    enemy ground was seen on our half in 30 s and home defense (army + 2/Queen + 3.5/Spine) already covers the
    target-free enemy estimate, the time-based army floor is relaxed to 0.75x so larvae and minerals go to
    Drones. Evidence: lg00-p1/lg00-p2 sat at 57-62 drones with 16-34 idle larvae and <120 minerals for
    minutes while the parity opponent mined with 65-68. Recomputed every tick (no latch)."""
    now = state['now']
    if now < 420 or ix['drones_total'] >= ix['drone_target']:
        return False
    if ix['major_threat'] or ling_flood(state) or early_aggression(state):
        return False
    if enemy_ground_on_our_half(state, 30) >= 4:
        return False
    return ix['home_defense'] >= ix['estimate']


def army_floor(obs, state, ix):
    now = state['now']
    if now < 195:
        base = 0.0
    elif now < 300:
        base = 4 + (now - 195) / 10
    elif now < 420:
        base = 14.5 + (now - 300) / 6
    elif now < 600:
        base = 34.5 + (now - 420) / 5
    else:
        base = min(100.0, 70.5 + (now - 600) / 10)
    expected = min(76.0, 12 + now / 7.5)
    economy = max(0.4, min(1.0, len(ix['drones']) / expected)) if now >= 360 else 1.0
    if ix.get('recovery'):
        economy = economy * 0.4
    elif ix.get('safe_drone'):
        economy = economy * 0.75
    factor = 1.2 if recent(state, 'rush_at', 150) else 0.9
    threat = threat_supply_by_half(state, 60, factor)
    if early_aggression(state):
        remembered = remembered_enemy_ground(state, 45)
        threat = max(threat, 1.3 * remembered['supply'] - 2.0 * len(ready_units(ix, QUEEN)))
    floor = max(base * economy, threat)
    cap = 200 - ix['drone_target'] - 2 * ix['queen_target'] - 6
    return min(floor, max(8.0, cap))


def queen_target(obs, state, ix):
    now = state['now']
    if not has_any(ix, POOL):
        return 0
    target = len(ix['ready_towns'])
    if now >= 150:
        target += 1
    if now >= 360:
        target += 1
    if recent(state, 'rush_at', 150) or recent(state, 'air_at', 120):
        target += 1
    if ling_flood(state):
        target += 2
    return min(8, max(2, target))


def army_shares(obs, state, ix):
    den = has_ready(ix, DEN)
    if recent(state, 'air_at', 90) and den:
        shares = {'107': 0.6, '110': 0.3, '688': 0.1}
        if recent(state, 'brood_at', 120) and has_ready(ix, SPIRE):
            shares = {'107': 0.45, '110': 0.2, '688': 0.1, '112': 0.25}
        return shares
    if recent(state, 'ultra_at', 120) and den:
        return {'107': 0.45, '110': 0.35, '688': 0.2}
    if recent(state, 'bane_at', 120):
        return {'110': 0.65, '688': 0.15, '107': 0.2} if den else {'110': 0.85, '688': 0.15}
    if ling_flood(state):
        return {'110': 0.6, '107': 0.25, '688': 0.15} if den else {'110': 0.9, '688': 0.1}
    if not den:
        return {'110': 0.85, '688': 0.15}
    if state['phase'] in ['late_game', 'end_game']:
        return {'110': 0.4, '107': 0.45, '688': 0.15}
    return {'110': 0.5, '107': 0.35, '688': 0.15}


def composition_deficits(obs, state, ix):
    shares = army_shares(obs, state, ix)
    current = {'110': 2.0 * unit_total(obs, ix, ROACH), '107': 2.0 * unit_total(obs, ix, HYDRALISK),
               '688': 3.0 * unit_total(obs, ix, RAVAGER), '112': 2.0 * unit_total(obs, ix, CORRUPTOR)}
    total = sum(current.values()) + 4
    deficits = {}
    for key in shares:
        deficits[key] = shares[key] * total - current.get(key, 0)
    if obs['vespene'] > 500 and obs['vespene'] > 2 * obs['minerals']:
        for key in ['107', '688', '112']:
            if key in deficits:
                deficits[key] += 6
    return deficits


def plan_strategy(obs, state):
    ix = obs['ix']
    state['phase'] = choose_phase(obs, state, ix)
    ix['drone_target'] = drone_target(obs, state, ix)
    ix['recovery'] = economy_recovery_active(obs, state, ix)
    ix['queen_target'] = queen_target(obs, state, ix)
    ix['estimate'] = enemy_estimate(state)
    ix['drones_total'] = drone_total(obs, ix)
    ix['safe_drone'] = safe_droning(obs, state, ix)
    ix['army_floor'] = army_floor(obs, state, ix)
    ix['army_supply'] = army_supply_total(obs, state, ix)
    ix['deficits'] = composition_deficits(obs, state, ix)
    return done(state, [])


# ---------------------------------------------------------------- production (C01, C03)

def next_larva(ix):
    for larva in ix['larvae']:
        if larva['tag'] not in ix['ledger']['used']:
            return larva
    return None


def train_from_larva(obs, ix, out, unit_type, protected):
    if not prerequisites_met(ix, unit_type):
        return False
    larva = next_larva(ix)
    if larva is None:
        return False
    cost = COSTS[str(unit_type)]
    return emit(ix, out, larva, {'kind': 'train', 'unit_tag': larva['tag'], 'unit_type': unit_type}, cost, protected)


def overlords_needed(obs, state, ix):
    used = obs['supply_used']
    cap = obs['supply_cap']
    pending = pending_count(obs, ix, OVERLORD)
    soon = sum(4 for t in ix['towns'] if t['build_progress'] >= 0.8 and t['build_progress'] < 1)
    if cap + 8 * pending >= 200:
        return 0
    if cap <= 12:
        return 1 if used >= 9 and pending == 0 else 0
    if used < 30:
        buffer = 4
    elif used < 50:
        buffer = 6
    elif used < 80:
        buffer = 9
    elif used < 120:
        buffer = 12
    else:
        buffer = 15
    towns = len(ix['ready_towns'])
    injectors = min(towns, len(ready_units(ix, QUEEN)))
    larva_rate = towns / 11.0 + injectors * 3 / 29.0
    buffer = max(buffer, min(26, int(2 + 18 * larva_rate * 1.5)))
    buffer += 2 * pending_count(obs, ix, QUEEN)
    left = cap - used + 8 * pending + soon
    if left >= buffer:
        return 0
    return int((buffer - left + 7) / 8)


def supply_overlords(obs, state, ix, out):
    needed = overlords_needed(obs, state, ix)
    for packet in range(needed):
        if not train_from_larva(obs, ix, out, OVERLORD, True):
            if next_larva(ix) is not None:
                if obs['supply_left'] <= 2 and pending_count(obs, ix, OVERLORD) == 0:
                    ix['ledger']['hard_m'] = ix['ledger'].get('hard_m', 0) + 100
                else:
                    reserve(ix, 100, 0)
            break


def train_queens(obs, state, ix, out):
    if not has_ready(ix, POOL):
        return
    wanted = ix['queen_target'] - unit_total(obs, ix, QUEEN)
    if wanted <= 0:
        return
    queens = units_of(ix, QUEEN)
    producers = [t for t in ix['ready_towns'] if not t['orders'] and free_actor(ix, t)]
    producers.sort(key=lambda t: (len(within(queens, t, 10)), t['tag']))
    protected = len(queens) < len(ix['ready_towns']) or ix['major_threat']
    for town in producers[:max(0, wanted)]:
        intent = {'kind': 'train', 'unit_tag': town['tag'], 'unit_type': QUEEN}
        if not emit(ix, out, town, intent, COSTS['126'], protected):
            if protected:
                reserve(ix, 150, 0)
            break


def preferred_army_unit(obs, state, ix, emergency):
    if not has_ready(ix, WARREN):
        return ZERGLING if has_ready(ix, POOL) and (emergency or early_aggression(state)) else None
    deficits = ix['deficits']
    choices = []
    for key in ['110', '107', '112']:
        if key in deficits and prerequisites_met(ix, int(key)):
            choices.append([deficits[key], int(key)])
    if not choices:
        return ROACH
    choices.sort(key=lambda c: (-c[0], c[1]))
    return choices[0][1]


def train_army_unit(obs, state, ix, out, protected, emergency):
    unit_type = preferred_army_unit(obs, state, ix, emergency)
    if unit_type is None:
        return False
    if train_from_larva(obs, ix, out, unit_type, protected):
        return True
    ledger = ix['ledger']
    if unit_type != ROACH and has_ready(ix, WARREN) and ledger['g'] < COSTS[str(unit_type)][1]:
        if train_from_larva(obs, ix, out, ROACH, protected):
            return True
    if emergency and has_ready(ix, POOL) and ledger['g'] < 25:
        return train_from_larva(obs, ix, out, ZERGLING, protected)
    return False


def defense_production(obs, state, ix, out):
    """Army floor and home-threat production take larvae before Drones (B11, adaptation)."""
    emergency = ix['major_threat'] and ix['threat_ground'] > 0
    supply = ix['army_supply']
    floor = ix['army_floor']
    if emergency:
        threat_supply = sum(SUPPLY_OF.get(str(e['unit_type']), 2) for e in ix['threats'] if not e['is_flying'])
        home_strength = sum(own_weight(u, ix['bonus']) for u in army_units(state, ix)) + 2.0 * len(units_of(ix, QUEEN))
        floor = max(floor, 1.6 * threat_supply)
        if ix['threat_strength'] > home_strength:
            floor = max(floor, supply + 2 * len(ix['larvae']))
    produced = 0
    for attempt in range(len(ix['larvae'])):
        if supply >= floor:
            break
        if obs['supply_used'] >= 198:
            break
        if not train_army_unit(obs, state, ix, out, emergency or recent(state, 'rush_at', 150), emergency):
            if next_larva(ix) is not None and has_ready(ix, WARREN):
                reserve(ix, 75, 25)
            break
        supply += 2
        produced += 1
    ix['army_supply'] = supply
    return produced


def rush_drone_pause(state, ix):
    """E03: no new Drones while rushed and home defense is below 1.2x the remembered early enemy army."""
    if not early_aggression(state):
        return False
    need = 1.2 * remembered_enemy_ground(state, 45)['strength']
    return need > 0 and ix['home_defense'] < need


def safety_ling_target(obs, state, ix):
    """C01: 6 Zerglings (scouts included) from Pool completion to 5:30; more before the Warren while rushed."""
    now = state['now']
    if not has_ready(ix, POOL) or now >= 420:
        return 0
    target = 6 if now < 330 else 0
    if early_aggression(state) and not has_ready(ix, WARREN):
        target = max(target, min(20, enemy_lings_remembered(state, 45) + 2))
    return target


def safety_ling_production(obs, state, ix, out):
    """C01: protected Zergling pairs ahead of Queens and the Warren reservation."""
    target = safety_ling_target(obs, state, ix)
    if target <= 0:
        return 0
    have = unit_total(obs, ix, ZERGLING)
    made = 0
    for attempt in range(len(ix['larvae'])):
        if have >= target or obs['supply_used'] >= 198:
            break
        if not train_from_larva(obs, ix, out, ZERGLING, True):
            break
        have += 2
        made += 1
    return made


def scout_lings_due(obs, state, ix):
    now = state['now']
    if now < 140 or not has_ready(ix, POOL) or ix['major_threat']:
        return False
    lings = unit_total(obs, ix, ZERGLING)
    scouts = sum(1 for r in state['roles'].values() if r in ['scout_a', 'scout_b'])
    if scouts >= 2 or lings >= 2 and scouts + lings >= 2 and now < 240:
        return False
    if pending_count(obs, ix, ZERGLING) > 0:
        return False
    return now - state['scout_made_at'] >= (60 if state['scout_made_at'] > 0 else 0)


def larva_production(obs, state, ix, out):
    if scout_lings_due(obs, state, ix):
        if train_from_larva(obs, ix, out, ZERGLING, False):
            state['scout_made_at'] = state['now']
    drones = ix['drones_total']
    target = ix['drone_target']
    if ix['major_threat'] and ix['threat_ground'] > 0:
        target = min(target, max(12, len(ix['drones'])))
    if rush_drone_pause(state, ix):
        target = min(target, drones)
    for attempt in range(len(ix['larvae'])):
        larva = next_larva(ix)
        if larva is None:
            break
        if drones < target:
            if train_from_larva(obs, ix, out, DRONE, False):
                drones += 1
                continue
            break
        if obs['supply_used'] >= 199 or ix['ledger']['s'] < 1:
            break
        if not train_army_unit(obs, state, ix, out, False, False):
            break
    ix['drones_total'] = drones


def morph_units(obs, state, ix, out):
    deficits = ix['deficits']
    roaches = ready_units(ix, ROACH)
    if deficits.get('688', 0) > 0 and len(roaches) >= 6 and has_ready(ix, WARREN):
        egrid = ix['egrid']
        candidates = [r for r in roaches if health_fraction(r) >= 0.8 and free_actor(ix, r)
                      and not grid_any(egrid, r, 11) and str(r['tag']) not in state['roles']]
        if candidates:
            rally = rally_point(state, ix)
            pick = nearest(candidates, rally)
            emit(ix, out, pick, {'kind': 'train', 'unit_tag': pick['tag'], 'unit_type': RAVAGER}, COSTS['688'], False)
    if has_ready(ix, LAIR):
        wanted = 2 if recent(state, 'cloak_at', 180) or ix['army_supply'] >= 80 else 1
        if unit_total(obs, ix, OVERSEER) < wanted:
            posts = state['overlord_posts']
            overlords = [o for o in ready_units(ix, OVERLORD) if free_actor(ix, o) and health_fraction(o) >= 0.8
                         and posts.get(str(o['tag'])) not in ['0', '1', '2']
                         and any(d2(o, t) <= 1600 for t in ix['ready_towns'])]
            if overlords:
                pick = nearest(overlords, state['map']['start'])
                emit(ix, out, pick, {'kind': 'train', 'unit_tag': pick['tag'], 'unit_type': OVERSEER}, COSTS['129'], False)


# ---------------------------------------------------------------- construction (C05)

def mineral_direction(state, ix, town):
    patches = [p for p in ix['minerals'] if d2(p, town) <= 144]
    if patches:
        c = centroid(patches)
        return toward(state, c, town, 1, 0) if d2(c, town) > 0.25 else toward(state, town, state['map']['center'], 1, 0)
    return toward(state, town, state['map']['center'], 1, 0)


def tech_location(state, ix, slot, attempt):
    town = main_town(state, ix)
    base = town if town else state['map']['start']
    ahead = mineral_direction(state, ix, base)
    dx = ahead['x'] - base['x']
    dy = ahead['y'] - base['y']
    length = max(0.01, square_root(dx * dx + dy * dy))
    dx = dx / length
    dy = dy / length
    offset = TECH_OFFSETS[(slot + 3 * attempt) % len(TECH_OFFSETS)]
    return clamp_point(state, base['x'] + dx * offset[0] - dy * offset[1], base['y'] + dy * offset[0] + dx * offset[1])


def choose_builder(state, ix, loc):
    best = None
    best_d = 0
    for w in ix['drones']:
        if not free_actor(ix, w) or health_fraction(w) < 0.5:
            continue
        role = state['roles'].get(str(w['tag']))
        if role in ['scout_a', 'scout_b', 'builder', 'expander', 'defend']:
            continue
        ability = order_ability(w)
        if ability is not None and ability not in GATHER_ABILITIES and ability not in RETURN_ABILITIES and ability not in MOVE_ABILITIES:
            continue
        value = d2(w, loc)
        if best is None or value < best_d:
            best = w
            best_d = value
    return best


def structures_in_flight(obs, state, ix, unit_type):
    if unit_type in TOWN_TYPES:
        count = len(ix['towns'])
    else:
        count = len(units_of(ix, unit_type))
    count += pending_count(obs, ix, unit_type)
    for key in state['build_issued']:
        row = state['build_issued'][key]
        if row['type'] == unit_type:
            worker = ix['tags'].get(row['worker'])
            if worker and not has_order(worker, creation_ability(obs, unit_type)):
                count += 1
    return count


def issue_build(obs, state, ix, out, unit_type, loc, key, reserve_ok, protected):
    if not prerequisites_met(ix, unit_type):
        return 'prerequisite'
    if key in state['build_issued']:
        return 'in_flight'
    attempts = state['build_attempts'].get(key)
    if attempts and attempts['n'] >= 8 and state['now'] - attempts['at'] < 20:
        return 'backoff'
    builder = choose_builder(state, ix, loc)
    if builder is None:
        return 'no_builder'
    cost = COSTS[str(unit_type)]
    if unit_type == EXTRACTOR:
        intent = {'kind': 'build', 'unit_tag': builder['tag'], 'unit_type': unit_type, 'target': unit_target(loc)}
    else:
        intent = {'kind': 'build', 'unit_tag': builder['tag'], 'unit_type': unit_type,
                  'target': point_target(state, loc), 'placement': 'near'}
    if emit(ix, out, builder, intent, cost, protected):
        state['build_issued'][key] = {'type': unit_type, 'at': state['now'], 'worker': builder['tag']}
        previous = attempts['n'] if attempts else 0
        state['build_attempts'][key] = {'n': previous + 1, 'at': state['now']}
        state['roles'][str(builder['tag'])] = 'builder'
        return 'issued'
    if reserve_ok:
        reserve(ix, cost[0], cost[1])
    return 'waiting'


def ensure_tech_structure(obs, state, ix, out, unit_type, desired, slot, key, reserve_ok, protected):
    have = structures_in_flight(obs, state, ix, unit_type)
    if have >= desired:
        state['build_attempts'].pop(key, None)
        return 'have'
    attempts = state['build_attempts'].get(key)
    loc = tech_location(state, ix, slot, attempts['n'] if attempts else 0)
    return issue_build(obs, state, ix, out, unit_type, loc, key, reserve_ok, protected)


def opening_structures(obs, state, ix, out):
    """B04/B08: Spawning Pool after the natural is planned, Roach Warren at 18 drones (rush: 15)."""
    drones = ix['drones_total']
    natural_started = len(ix['towns']) >= 2 or pending_count(obs, ix, HATCHERY) > 0
    rushing = recent(state, 'rush_at', 150)
    if natural_started and drones >= 13 or state['now'] >= 110 or rushing and drones >= 11:
        ensure_tech_structure(obs, state, ix, out, POOL, 1, 0, 'pool', True, rushing)
    if has_ready(ix, POOL) and (drones >= 17 or rushing and drones >= 14 or state['now'] >= 170):
        ensure_tech_structure(obs, state, ix, out, WARREN, 1, 1, 'warren', True, True)


def desired_bases(obs, state, ix):
    drones = ix['drones_total']
    now = state['now']
    threatened = ix['major_threat'] or recent(state, 'rush_at', 150) and now < 360
    want = 1
    if drones >= 13 or now >= 75:
        want = 2
    if (has_any(ix, WARREN) and drones >= 22 or now >= 300) and not threatened:
        want = 3
    if drones >= 40 and (has_any(ix, LAIR) or pending_count(obs, ix, LAIR) or has_any(ix, HIVE)) and not ix['major_threat']:
        want = 4
    if drones >= 60 and not ix['major_threat']:
        want = 5
    if (drones >= 68 and obs['minerals'] >= 600 or now >= 900) and not ix['major_threat']:
        want = 6
    if obs['minerals'] >= 1500 and now >= 600:
        want = max(want, min(8, len(ix['mining_bases']) + 2))
    return want


def counted_bases(ix):
    count = 0
    for b in ix['resource_bases']:
        if not b['ready'] or len(b['patches']) >= 3:
            count += 1
    return count


def site_is_free(state, ix, index):
    site = state['map']['sites'][index]
    if d2(site, state['map']['enemy']) <= 36:
        return False
    for t in ix['towns']:
        if d2(t, site) <= 36:
            return False
    for row in state['enemy_structures'].values():
        if d2(row, site) <= 144:
            return False
    now = state['now']
    for row in state['enemy_units'].values():
        if now - row['seen'] <= 20 and row['t'] not in WORKER_TYPES and row['t'] not in HARMLESS_TYPES and d2(row, site) <= 225:
            return False
    if str(index) in state['bad_sites']:
        return False
    return True


def choose_expansion_site(state, ix):
    start = state['map']['start']
    enemy = state['map']['enemy']
    natural = state['map']['natural']
    best = -1
    best_score = 0
    towns = ix['towns'] if ix['towns'] else [start]
    for i, site in enumerate(state['map']['sites']):
        if d2(site, start) <= 36 or not site_is_free(state, ix, i):
            continue
        if d2(site, natural) <= 36:
            score = -1000.0
        else:
            near_town = min(dist(site, t) for t in towns)
            score = dist(site, start) + 0.5 * near_town - 0.5 * dist(site, enemy)
        if best < 0 or score < best_score:
            best = i
            best_score = score
    return best


def manage_expansion(obs, state, ix, out):
    want = desired_bases(obs, state, ix)
    have = counted_bases(ix)
    expander = state['expander']
    in_flight = len([b for b in ix['resource_bases'] if not b['ready']])
    if expander:
        site = state['map']['sites'][expander['site']]
        drone = ix['tags'].get(expander['tag'])
        if drone is None or not site_is_free(state, ix, expander['site']):
            state['expander'] = None
            return 'cleared'
        state['roles'][str(drone['tag'])] = 'expander'
        if has_order(drone, creation_ability(obs, HATCHERY)):
            return 'ordered'
        ledger = ix['ledger']
        if ledger['m'] >= 300 and state['now'] - expander.get('issued_at', -999) >= 3:
            intent = {'kind': 'build', 'unit_tag': drone['tag'], 'unit_type': HATCHERY,
                      'target': point_target(state, site), 'placement': 'near'}
            if emit(ix, out, drone, intent, COSTS['86'], True):
                expander['issued_at'] = state['now']
                expander['tries'] = expander.get('tries', 0) + 1
                if expander['tries'] >= 5:
                    state['bad_sites'][str(expander['site'])] = state['now'] + 120
                return 'issued'
        reserve(ix, 300, 0)
        if d2(drone, site) > 16:
            command(state, ix, out, drone, 'move', point_target(state, site), 1.5)
        return 'traveling'
    if have >= want or in_flight >= (2 if obs['minerals'] >= 1500 else 1):
        return 'enough'
    index = choose_expansion_site(state, ix)
    if index < 0:
        return 'no_site'
    site = state['map']['sites'][index]
    threshold = 180 if d2(site, state['map']['natural']) <= 36 else 200
    if obs['minerals'] < threshold:
        reserve(ix, 300, 0)
        return 'saving'
    drone = choose_builder(state, ix, site)
    if drone is None:
        return 'no_builder'
    state['expander'] = {'tag': drone['tag'], 'site': index, 'at': state['now'], 'issued_at': -999, 'tries': 0}
    state['roles'][str(drone['tag'])] = 'expander'
    command(state, ix, out, drone, 'move', point_target(state, site), 0)
    reserve(ix, 300, 0)
    return 'dispatched'


def desired_extractors(obs, state, ix):
    drones = ix['drones_total']
    bases = len(ix['resource_bases'])
    lair = has_any(ix, LAIR) or has_any(ix, HIVE) or pending_count(obs, ix, LAIR) > 0
    want = 0
    if has_any(ix, POOL) and drones >= 13:
        want = 1
    if drones >= 26 and bases >= 2:
        want = 2
    if drones >= 36 and lair:
        want = 4
    if drones >= 48 and bases >= 3:
        want = 6
    if drones >= 62 and bases >= 4:
        want = 8
    if bases >= 5 and drones >= 70:
        want = 10
    if ix['major_threat'] and ix['threat_ground'] > 0 or obs['vespene'] > 500 and obs['vespene'] > 2 * obs['minerals']:
        want = min(want, max(1, len(units_of(ix, EXTRACTOR))))
    return want


def manage_extractors(obs, state, ix, out):
    want = desired_extractors(obs, state, ix)
    extractors = units_of(ix, EXTRACTOR)
    live = [g for g in extractors if g['vespene_contents'] > 0 or g['build_progress'] < 1]
    have = len(live) + pending_count(obs, ix, EXTRACTOR) + sum(1 for r in state['build_issued'].values() if r['type'] == EXTRACTOR)
    if have >= want:
        return
    targeted = []
    for w in ix['drones']:
        for o in w['orders']:
            if o.get('target') and o['target'].get('kind') == 'unit':
                targeted.append(o['target']['tag'])
    candidates = []
    for g in ix['geysers']:
        if g['tag'] in targeted or within(extractors, g, 1.5):
            continue
        town = None
        for t in ix['towns']:
            if t['build_progress'] >= 0.6 and d2(t, g) <= 121:
                town = t
                break
        if town is None or grid_any(ix['egrid'], g, 9):
            continue
        candidates.append(g)
    if not candidates:
        return
    pick = nearest(candidates, state['map']['start'])
    issue_build(obs, state, ix, out, EXTRACTOR, pick, 'gas_' + str(pick['tag']), False, False)


def static_count_near(obs, state, ix, unit_type, base, radius):
    count = len(within(units_of(ix, unit_type), base, radius))
    ability = creation_ability(obs, unit_type)
    for w in ix['drones']:
        for o in w['orders']:
            if o['ability_id'] == ability and o.get('target') and o['target'].get('kind') == 'point' and d2(o['target'], base) <= radius * radius:
                count += 1
    prefix = ('spine_' if unit_type == SPINE else 'spore_') + str(base['tag']) + '_'
    for key in state['build_issued']:
        if key.startswith(prefix):
            count += 1
    return count


def place_static(obs, state, ix, out, unit_type, base, desired, reserve_ok, protected):
    have = static_count_near(obs, state, ix, unit_type, base, 12)
    if have >= desired:
        return 'have'
    prefix = ('spine_' if unit_type == SPINE else 'spore_') + str(base['tag']) + '_'
    key = prefix + str(have)
    attempts = state['build_attempts'].get(key)
    n = attempts['n'] if attempts else 0
    if unit_type == SPINE:
        aim = ix['threat_center'] if ix['threat_center'] and d2(ix['threat_center'], base) <= 900 else state['map']['center']
        lateral = [0, 2.5, -2.5, 5, -5, 1.5, -1.5][(have + n) % 7]
        loc = toward(state, base, aim, 5.5, lateral)
    else:
        patches = base.get('patches') or []
        aim = centroid(patches) if patches else state['map']['start']
        loc = toward(state, base, aim, 3.5, [0, 2.5, -2.5][(have + n) % 3])
    return issue_build(obs, state, ix, out, unit_type, loc, key, reserve_ok, protected)


def roach_timing(state):
    """C06/D02: six or more enemy Roaches remembered within 60 s before 5:30 (06-zerg-3: 9 AI Roaches at 4:47)."""
    now = state['now']
    if now >= 330:
        return False
    roaches = sum(1 for r in state['enemy_units'].values() if r['t'] == ROACH and now - r['seen'] <= 60)
    return roaches >= 6


def planned_natural_spine_count(state, recovering):
    """K02: 1 Spine from 200 s to 600 s, 2 under the rush flag or economic recovery before 720 s,
    3 under the ling flood or a Roach timing (C06)."""
    now = state['now']
    rushing = recent(state, 'rush_at', 150)
    flood = ling_flood(state)
    roaches = roach_timing(state)
    recovery = recovering and now < 720
    if not (now >= 200 and now < 600 or rushing or recovery or flood and now < 720 or roaches):
        return 0
    if flood or roaches:
        return 3
    return 2 if rushing or recovery else 1


def planned_natural_spines(obs, state, ix, out):
    """C06: the planned natural Spines are funded before army-floor production (06-stage1 Spine at 6:15)."""
    if not has_ready(ix, POOL):
        return 'no_pool'
    natural = natural_base(state, ix)
    if natural is None or not natural['ready']:
        return 'no_natural'
    desired = planned_natural_spine_count(state, ix.get('recovery', False))
    if desired <= 0:
        return 'none'
    return place_static(obs, state, ix, out, SPINE, natural, desired, True, True)


def static_defense(obs, state, ix, out):
    now = state['now']
    if not has_ready(ix, POOL):
        return
    town = ix['threat_town']
    if town and ix['major_threat'] and town['build_progress'] >= 1 and now < 720:
        local = [u for u in grid_near(ix['grid'], town, 14) if u['unit_type'] in [110, 688, 107, 105, 126, 98]]
        defense = sum(own_weight(u, ix['bonus']) for u in local)
        if ix['threat_ground'] > 1.5 * defense:
            base = next_base(ix, town['tag'])
            if base:
                have = static_count_near(obs, state, ix, SPINE, base, 12)
                place_static(obs, state, ix, out, SPINE, base, min(3, have + 1), False, True)
    air = recent(state, 'air_at', 150)
    cloak = recent(state, 'cloak_at', 180)
    if air or cloak:
        spores = 2 if state['flags']['muta_peak'] >= 8 else 1
        for base in ix['mining_bases']:
            place_static(obs, state, ix, out, SPORE, base, spores, air, air and ix['threat_air'] > 0)
    if obs['minerals'] >= 1500 and now >= 600:
        for base in ix['mining_bases']:
            place_static(obs, state, ix, out, SPINE, base, 2, False, False)
            place_static(obs, state, ix, out, SPORE, base, 1, False, False)


def next_base(ix, tag):
    for b in ix['bases']:
        if b['tag'] == tag:
            return b
    return None


def macro_hatchery(obs, state, ix, out):
    now = state['now']
    starve = state['starve']
    if now - starve['at'] >= 10:
        starving = not ix['larvae'] and obs['minerals'] >= 700 and obs['supply_used'] < 190
        starve['n'] = starve['n'] + 1 if starving else 0
        starve['at'] = now
    macros = [b for b in ix['bases'] if not b['resource']]
    if starve['n'] < 2 or len(macros) >= 2 or now < 360:
        return
    if any(not b['ready'] for b in macros):
        return
    key = 'macro_' + str(len(macros))
    attempts = state['build_attempts'].get(key)
    loc = tech_location(state, ix, 11, attempts['n'] if attempts else 0)
    loc = toward(state, loc, state['map']['center'], 3, 0)
    if issue_build(obs, state, ix, out, HATCHERY, loc, key, False, False) == 'issued':
        starve['n'] = 0


def cancel_doomed(obs, state, ix, out):
    for u in obs['own_units']:
        if not u['is_structure'] or u['build_progress'] >= 1 or u['build_progress'] <= 0:
            continue
        if u['health'] / max(1.0, u['health_max']) >= 0.25:
            continue
        enemies = [e for e in grid_near(ix['egrid'], u, 9) if is_harmful_enemy(e)]
        if enemies:
            cast(state, ix, out, u, ABILITY_CANCEL, None, 3)


# ---------------------------------------------------------------- technology and research (C06)

def technology(obs, state, ix, out):
    now = state['now']
    drones = ix['drones_total']
    quiet = not ix['major_threat']
    rushing = recent(state, 'rush_at', 150)
    lair_total = unit_total(obs, ix, LAIR)
    roaches = len(ready_units(ix, ROACH))
    queens = unit_total(obs, ix, QUEEN)
    if lair_total == 0 and has_ready(ix, WARREN) and queens >= 2 and roaches >= 4 and drones >= 24 and quiet and (not rushing or now >= 330):
        candidates = [t for t in ready_units(ix, HATCHERY) if not t['orders'] and free_actor(ix, t)]
        if candidates:
            town = nearest(candidates, state['map']['start'])
            if not emit(ix, out, town, {'kind': 'train', 'unit_tag': town['tag'], 'unit_type': LAIR}, COSTS['100'], False):
                reserve(ix, 150, 100)
    lair_started = lair_total > 0
    if lair_started and drones >= 32 and quiet or early_evolution_due(obs, state, ix):
        ensure_tech_structure(obs, state, ix, out, EVO, 1, 2, 'evo_1', False, False)
    if lair_started and drones >= 38 and quiet:
        ensure_tech_structure(obs, state, ix, out, EVO, 2, 3, 'evo_2', False, False)
    if has_ready(ix, LAIR) and (drones >= 40 or recent(state, 'air_at', 120)) and quiet:
        ensure_tech_structure(obs, state, ix, out, DEN, 1, 4, 'den', True, False)
    if has_ready(ix, DEN) and drones >= 58 and (59 in obs['upgrades'] or ix['orders'].get(1192, 0)) and quiet:
        ensure_tech_structure(obs, state, ix, out, PIT, 1, 5, 'pit', False, False)
    if has_ready(ix, PIT) and unit_total(obs, ix, HIVE) == 0 and ix['orders'].get(1218, 0) == 0 and quiet:
        lairs = [t for t in ready_units(ix, LAIR) if not t['orders'] and free_actor(ix, t)]
        if lairs:
            if not emit(ix, out, lairs[0], {'kind': 'train', 'unit_tag': lairs[0]['tag'], 'unit_type': HIVE}, COSTS['101'], False):
                reserve(ix, 200, 150)
    if recent(state, 'brood_at', 180) and has_ready(ix, LAIR) and quiet:
        ensure_tech_structure(obs, state, ix, out, SPIRE, 1, 6, 'spire', True, False)
    research_upgrades(obs, state, ix, out)


def early_evolution_due(obs, state, ix):
    """C06/B12: first Evolution Chamber at about 4:30-5:00 for +1 Missile, paid from the floating gas.
    Not while threatened, within 150 s of a rush flag, or before the natural is ready."""
    if state['now'] < 270 or ix['drones_total'] < 28 or ix['major_threat']:
        return False
    if recent(state, 'rush_at', 150) or not has_ready(ix, POOL):
        return False
    natural = natural_base(state, ix)
    return natural is not None and natural['ready']


def research_in_progress(ix, ability):
    return ix['orders'].get(ability, 0) > 0


def research_upgrades(obs, state, ix, out):
    if ix['major_threat'] and ix['threat_ground'] > 0:
        return
    reserved = False
    for row in UPGRADE_QUEUE:
        upgrade, producer, ability, minerals, gas, previous, needs = row
        if upgrade in obs['upgrades'] or research_in_progress(ix, ability) or str(upgrade) in state['research_at']:
            continue
        if previous and previous not in obs['upgrades']:
            continue
        if needs and not has_ready(ix, needs):
            continue
        if upgrade == 62 and obs['vespene'] < 200:
            continue
        if producer == 86:
            actors = [t for t in ix['ready_towns'] if not t['orders'] and free_actor(ix, t)]
        else:
            actors = [u for u in ready_units(ix, producer) if not u['orders'] and free_actor(ix, u)]
        if not actors:
            continue
        actor = actors[0]
        intent = {'kind': 'research', 'unit_tag': actor['tag'], 'upgrade_id': upgrade}
        if emit(ix, out, actor, intent, [minerals, gas, 0], False):
            state['research_at'][str(upgrade)] = state['now']
        elif not reserved:
            reserved = reserve(ix, min(minerals, 200), gas)


def macro_actions(obs, state):
    ix = obs['ix']
    out = []
    supply_overlords(obs, state, ix, out)
    safety_ling_production(obs, state, ix, out)
    train_queens(obs, state, ix, out)
    critical = state['now'] >= 150 and len(ix['mining_bases']) + len([b for b in ix['resource_bases'] if not b['ready']]) <= 1
    if critical:
        manage_expansion(obs, state, ix, out)
    planned_natural_spines(obs, state, ix, out)
    defense_production(obs, state, ix, out)
    if not critical:
        manage_expansion(obs, state, ix, out)
    opening_structures(obs, state, ix, out)
    static_defense(obs, state, ix, out)
    technology(obs, state, ix, out)
    manage_extractors(obs, state, ix, out)
    morph_units(obs, state, ix, out)
    larva_production(obs, state, ix, out)
    macro_hatchery(obs, state, ix, out)
    cancel_doomed(obs, state, ix, out)
    return done(state, out)


# ---------------------------------------------------------------- workers (C02)

def worker_target_resource(u):
    for o in u['orders']:
        if o['ability_id'] in GATHER_ABILITIES and o.get('target') and o['target'].get('kind') == 'unit':
            return o['target']['tag']
    return None


def best_patch(base):
    patches = base['patches']
    if not patches:
        return None
    return min(patches, key=lambda p: (d2(p, base), p['tag']))


def early_gas_cap(obs, state, ix):
    """C07/E05: before 8:00 move gas drones to minerals while gas floats; hysteresis kept in state['gas_cap']."""
    minerals = obs['minerals']
    gas = obs['vespene']
    cap = state.get('gas_cap', 3)
    if gas < 100:
        cap = 3
    if gas >= 175 and gas > minerals + 50:
        cap = min(cap, 1)
    if len(ix['drones']) <= 14 and gas >= 100:
        cap = 0
    state['gas_cap'] = cap
    return cap


def gas_workers_per_extractor(obs, state, ix):
    minerals = obs['minerals']
    gas = obs['vespene']
    if state['now'] < 480:
        return early_gas_cap(obs, state, ix)
    state['gas_cap'] = 3
    if gas > 1200 and gas > 3 * minerals:
        return 1
    if gas > 600 and gas > 2 * minerals + 200:
        return 2
    return 3


def harvest_actions(obs, state):
    ix = obs['ix']
    out = []
    mining = [b for b in ix['bases'] if b['ready'] and b['patches']]
    tags = ix['tags']
    if not mining:
        return done(state, out)
    patch_owner = {}
    for b in mining:
        for p in b['patches']:
            patch_owner[p['tag']] = b
    extractors = [g for g in ready_units(ix, EXTRACTOR) if g['vespene_contents'] > 0
                  and any(d2(g, b) <= 121 for b in mining)]
    gas_tags = [g['tag'] for g in extractors]
    defend_worker_rush(obs, state, ix, out)
    evacuate_overrun_base(obs, state, ix, out, mining)
    deficit = {}
    for b in mining:
        town = b['unit']
        deficit[b['tag']] = town['ideal_harvesters'] - town['assigned_harvesters']
    for w in ix['drones']:
        if not free_actor(ix, w):
            continue
        key = str(w['tag'])
        role = state['roles'].get(key)
        if role == 'expander':
            if state['expander'] and state['expander']['tag'] == w['tag']:
                continue
            state['roles'].pop(key, None)
            role = None
        if role == 'builder':
            if w['orders'] and not w['is_idle']:
                continue
            if role == 'builder' and any(k for k in state['build_issued'] if state['build_issued'][k]['worker'] == w['tag']):
                continue
            state['roles'].pop(key, None)
        if role == 'defend':
            continue
        if w['is_idle']:
            choices = [b for b in mining if deficit.get(b['tag'], 0) > 0]
            base = nearest(choices, w) if choices else nearest(mining, w)
            patch = best_patch(base) if base else None
            if patch:
                command(state, ix, out, w, 'gather', unit_target(patch), 0)
                deficit[base['tag']] = deficit.get(base['tag'], 0) - 1
    reassign_orphaned_gatherers(state, ix, out, mining, patch_owner, gas_tags, deficit)
    staff_extractors(obs, state, ix, out, extractors, mining, patch_owner)
    if state['now'] - state['transfer_at'] >= 3:
        state['transfer_at'] = state['now']
        transfer_surplus(obs, state, ix, out, mining, patch_owner, deficit)
    return done(state, out)


def staff_extractors(obs, state, ix, out, extractors, mining, patch_owner):
    per = gas_workers_per_extractor(obs, state, ix)
    if ix['major_threat'] and state['now'] < 300 and ix['threat_ground'] > 0:
        per = min(per, 3)
    for g in extractors:
        assigned = g['assigned_harvesters']
        if assigned < per:
            candidates = [w for w in ix['drones'] if free_actor(ix, w) and state['roles'].get(str(w['tag'])) is None
                          and worker_target_resource(w) in patch_owner and d2(w, g) <= 400]
            pick = nearest(candidates, g)
            if pick:
                command(state, ix, out, pick, 'gather', unit_target(g), 0)
        elif assigned > per:
            candidates = [w for w in ix['drones'] if free_actor(ix, w) and worker_target_resource(w) == g['tag']]
            base = nearest(mining, g)
            patch = best_patch(base) if base else None
            if candidates and patch:
                command(state, ix, out, candidates[0], 'gather', unit_target(patch), 0)


def reassign_orphaned_gatherers(state, ix, out, mining, patch_owner, gas_tags, deficit):
    """Drones still ordered onto a depleted patch/geyser or a field without a ready townhall go to a base with room."""
    for w in ix['drones']:
        if not free_actor(ix, w) or state['roles'].get(str(w['tag'])) is not None:
            continue
        target = worker_target_resource(w)
        if target is None or target in patch_owner or target in gas_tags:
            continue
        choices = [b for b in mining if deficit.get(b['tag'], 0) > 0 and not unsafe_base(ix, b)]
        base = nearest(choices, w) if choices else nearest(mining, w)
        patch = best_patch(base) if base else None
        if patch and command(state, ix, out, w, 'gather', unit_target(patch), 0):
            deficit[base['tag']] = deficit.get(base['tag'], 0) - 1


def transfer_surplus(obs, state, ix, out, mining, patch_owner, deficit):
    needy = [b for b in mining if deficit.get(b['tag'], 0) >= 2 and not unsafe_base(ix, b)]
    if not needy:
        return
    moved = 0
    for b in mining:
        surplus = -deficit.get(b['tag'], 0)
        if surplus <= 0:
            continue
        for w in ix['drones']:
            if moved >= 4 or surplus <= 0:
                break
            if not free_actor(ix, w) or state['roles'].get(str(w['tag'])) is not None:
                continue
            owner = patch_owner.get(worker_target_resource(w))
            if owner is None or owner['tag'] != b['tag']:
                continue
            target_base = nearest([n for n in needy if deficit.get(n['tag'], 0) > 0], w)
            if target_base is None:
                return
            patch = best_patch(target_base)
            if patch and command(state, ix, out, w, 'gather', unit_target(patch), 0):
                deficit[target_base['tag']] = deficit.get(target_base['tag'], 0) - 1
                deficit[b['tag']] = deficit.get(b['tag'], 0) + 1
                surplus -= 1
                moved += 1


def unsafe_base(ix, base):
    enemies = [e for e in grid_near(ix['egrid'], base, 14) if is_harmful_enemy(e) and not e['is_flying']]
    return sum(enemy_ground_weight(e) for e in enemies) >= 3


def raid_units_near(ix, p, radius):
    """Enemy ground Zerglings and workers near a point: the raids drones can fight (M05)."""
    return [e for e in grid_near(ix['egrid'], p, radius)
            if not e['is_flying'] and (e['unit_type'] in WORKER_TYPES or e['unit_type'] == ZERGLING)]


def raid_strength_of(raiders):
    return sum(0.4 if e['unit_type'] in WORKER_TYPES else type_weight(e['unit_type']) for e in raiders)


def release_defending_drones(state, ix, out):
    """Pulled drones go back to mining once the raid near their home is gone, they are hurt, or they chased away."""
    for key in list(state['roles'].keys()):
        if state['roles'][key] != 'defend':
            continue
        w = ix['tags'].get(int(key))
        if w is None:
            state['roles'].pop(key)
            continue
        home = nearest(ix['ready_towns'], w)
        raid = raid_units_near(ix, home, 12) if home is not None else []
        if raid and home is not None and d2(w, home) <= 225 and health_fraction(w) >= 0.35:
            if not free_actor(ix, w):
                continue
            engaged = bool(w['orders']) and w['orders'][0]['ability_id'] in ATTACK_ABILITIES
            if not engaged:
                command(state, ix, out, w, 'attack', unit_target(nearest(raid, w)), 0)
            continue
        state['roles'].pop(key)
        base = next_base(ix, home['tag']) if home is not None else None
        patch = best_patch(base) if base else None
        if patch:
            command(state, ix, out, w, 'gather', unit_target(patch), 0)


def refuge_exists(ix, town):
    for b in ix['mining_bases']:
        if b['tag'] != town['tag'] and d2(b, town) > 900 and not unsafe_base(ix, b):
            return True
    return False


def pull_drones_against_raid(state, ix, out, town):
    """M05: pull enough drones to reach 1.3x the raid with local defenders; no fixed raid-size cut-off."""
    raiders = raid_units_near(ix, town, 10)
    if not raiders:
        return 0
    raid = raid_strength_of(raiders)
    defenders = [u for u in grid_near(ix['grid'], town, 14) if u['unit_type'] in [105, 110, 688, 107, 126, 98]
                 and u['build_progress'] >= 1]
    defense = sum(own_weight(u, 1.0) for u in defenders)
    if defense >= 1.3 * raid:
        return 0
    pulled_here = [w for w in grid_near(ix['grid'], town, 14) if w['unit_type'] == DRONE
                   and state['roles'].get(str(w['tag'])) == 'defend']
    available = [w for w in grid_near(ix['grid'], town, 12) if w['unit_type'] == DRONE and free_actor(ix, w)
                 and state['roles'].get(str(w['tag'])) is None and health_fraction(w) >= 0.4]
    feasible = defense + 0.3 * (len(available) + len(pulled_here)) >= raid
    evacuation_applies = raid >= 6 and raid > 2.5 * defense and refuge_exists(ix, town)
    if not feasible and evacuation_applies:
        return 0
    wanted = int((1.3 * raid - defense) / 0.3 + 0.999)
    lings = len([e for e in raiders if e['unit_type'] == ZERGLING])
    workers = len(raiders) - lings
    wanted = min(wanted, 16, 3 * lings + 2 * workers) - len(pulled_here)
    if wanted <= 0:
        return 0
    focus = centroid(raiders)
    available.sort(key=lambda w: (d2(w, focus), w['tag']))
    pulled = 0
    for w in available:
        if pulled >= wanted:
            break
        enemy = nearest(raiders, w)
        if order_matches(w, 'attack', unit_target(enemy), 0) or command(state, ix, out, w, 'attack', unit_target(enemy), 0):
            state['roles'][str(w['tag'])] = 'defend'
            ix['ledger']['used'][w['tag']] = True
            pulled += 1
    return pulled


def defend_worker_rush(obs, state, ix, out):
    """C04/M05: release finished defenders, then pull drones at every ready townhall raided by lings/workers."""
    release_defending_drones(state, ix, out)
    if state['now'] > 600:
        return
    for town in ix['ready_towns']:
        pull_drones_against_raid(state, ix, out, town)


def evacuate_overrun_base(obs, state, ix, out, mining):
    if len(mining) < 2:
        return
    for b in mining:
        enemies = [e for e in grid_near(ix['egrid'], b, 12) if is_harmful_enemy(e) and not e['is_flying']]
        strength = sum(enemy_ground_weight(e) for e in enemies)
        if strength < 6:
            continue
        local = [u for u in grid_near(ix['grid'], b, 14) if u['unit_type'] in [105, 110, 688, 107, 126, 98]]
        if strength <= 2.5 * sum(own_weight(u, ix['bonus']) for u in local):
            continue
        if state['now'] - state['evac_at'].get(str(b['tag']), -999) < 6:
            continue
        refuges = [r for r in mining if r['tag'] != b['tag'] and d2(r, b) > 900 and not unsafe_base(ix, r)]
        if not refuges:
            continue
        refuge = max(refuges, key=lambda r: d2(r, b))
        patch = best_patch(refuge)
        if patch is None:
            continue
        state['evac_at'][str(b['tag'])] = state['now']
        for w in grid_near(ix['grid'], b, 11):
            if w['unit_type'] == DRONE and free_actor(ix, w) and state['roles'].get(str(w['tag'])) is None:
                command(state, ix, out, w, 'gather', unit_target(patch), 0)


# ---------------------------------------------------------------- queens and creep (C10)

def assign_queens(state, ix):
    queens = ready_units(ix, QUEEN)
    owned = {}
    for q in queens:
        tag = state['queen_base'].get(str(q['tag']))
        if tag is not None and tag in ix['tags'] and tag not in owned:
            owned[tag] = q['tag']
        else:
            state['queen_base'].pop(str(q['tag']), None)
    for town in ix['ready_towns']:
        if town['tag'] in owned:
            continue
        free = [q for q in queens if str(q['tag']) not in state['queen_base']]
        q = nearest(free, town)
        if q:
            state['queen_base'][str(q['tag'])] = town['tag']
            owned[town['tag']] = q['tag']
    return queens


def transfuse_target(state, ix, queen):
    best = None
    best_hp = 1.0
    for u in grid_near(ix['grid'], queen, 7.5):
        if u['is_structure'] or u['tag'] == queen['tag'] or u['unit_type'] in [DRONE, OVERLORD, LARVA, 103]:
            continue
        frac = u['health'] / max(1.0, u['health_max'])
        if frac < 0.45 and u['health_max'] - u['health'] >= 60 and frac < best_hp:
            if state['now'] < state['cast_lock'].get('t' + str(u['tag']), -999):
                continue
            best = u
            best_hp = frac
    return best


def creep_spot(state, ix, index):
    natural = natural_base(state, ix)
    origin = natural if natural and natural['ready'] else main_town(state, ix)
    if origin is None:
        return None
    spot = CREEP_SPOTS[index % len(CREEP_SPOTS)]
    return toward(state, origin, state['map']['center'], spot[0], spot[1])


def queen_creep(obs, state, ix, out, queen):
    now = state['now']
    creep = state['creep']
    tumors = sum(len(units_of(ix, t)) for t in TUMOR_TYPES)
    if creep['spot'] >= 0 and now - creep['cast_at'] >= 12:
        if tumors <= creep['tumors']:
            key = str(creep['spot'])
            row = state['creep_fail'].get(key, {'n': 0, 'at': now})
            state['creep_fail'][key] = {'n': row['n'] + 1, 'at': now}
        creep['spot'] = -1
    if queen['energy'] < 25 or now < 150 or now > 900 or ix['major_threat'] or now - creep['cast_at'] < 6:
        return False
    tumor_rows = []
    for t in TUMOR_TYPES:
        tumor_rows.extend(units_of(ix, t))
    for index in range(len(CREEP_SPOTS)):
        if state['creep_fail'].get(str(index), {'n': 0})['n'] >= 2:
            continue
        spot = creep_spot(state, ix, index)
        if spot is None or within(tumor_rows, spot, 4):
            continue
        if cast(state, ix, out, queen, ABILITY_TUMOR_QUEEN, point_target(state, spot), 3):
            creep['cast_at'] = now
            creep['spot'] = index
            creep['tumors'] = tumors
            return True
        return False
    return False


def tumor_spread(obs, state, ix, out):
    now = state['now']
    if now > 900:
        return
    enemy = state['map']['enemy']
    for tumor in units_of(ix, 137):
        key = str(tumor['tag'])
        row = state['tumor_tries'].get(key)
        if row is None:
            state['tumor_tries'][key] = {'first': now, 'n': 0, 'at': -999}
            continue
        if row['n'] >= 2 or now - row['first'] < 12 or now - row['at'] < 10:
            continue
        lateral = [0, 4, -4][row['n'] % 3]
        spot = toward(state, tumor, enemy, 8.5, lateral)
        if cast(state, ix, out, tumor, ABILITY_TUMOR_SPREAD, point_target(state, spot), 2):
            row['n'] += 1
            row['at'] = now


def queen_joins_anchor(state, ix, queen, defense, enemies):
    """C04/M04: while the defense plan holds, Queens within 30 of the threatened townhall and without
    harmful enemies of their own walk to the anchor so they fight beside the Spine and Roaches."""
    if not defense or defense.get('engage') or not defense.get('point'):
        return False
    town = ix.get('threat_town')
    if town is None or d2(queen, town) > 900:
        return False
    if any(is_harmful_enemy(e) for e in enemies):
        return False
    return d2(queen, defense['point']) > 9


def early_queen_post(state, ix, queen):
    """C05/D02: before 7:00 under early aggression or a Roach timing, Queens without an inject base stand
    2.5 from the ready natural toward the map centre, beside the Spines (06-zerg-3: the extra Queen was at
    (138,52), 25 from the 4:47 fight). Returns None when the rule does not apply."""
    if state['now'] >= 420 or str(queen['tag']) in state['queen_base']:
        return None
    if not (early_aggression(state) or roach_timing(state)):
        return None
    natural = natural_base(state, ix)
    if natural is None or not natural['ready']:
        return None
    return toward(state, natural, state['map']['center'], 2.5, 0)


def queen_actions(obs, state):
    ix = obs['ix']
    out = []
    queens = assign_queens(state, ix)
    now = state['now']
    extra = [q for q in queens if str(q['tag']) not in state['queen_base']]
    creep_tag = extra[0]['tag'] if extra else None
    for q in queens:
        if not free_actor(ix, q):
            continue
        enemies = [e for e in grid_near(ix['egrid'], q, 11) if is_harmful_enemy(e) or e['unit_type'] in WORKER_TYPES]
        if q['energy'] >= 50:
            patient = transfuse_target(state, ix, q)
            if patient:
                if cast(state, ix, out, q, ABILITY_TRANSFUSE, unit_target(patient), 1.5):
                    state['cast_lock']['t' + str(patient['tag'])] = now + 3
                    continue
        base_tag = state['queen_base'].get(str(q['tag']))
        town = ix['tags'].get(base_tag) if base_tag is not None else None
        if town and q['energy'] >= 25 and BUFF_INJECTED not in town['buff_ids'] and town['build_progress'] >= 1:
            lock = state['inject_lock'].get(str(town['tag']), -999)
            if now - lock >= 4 and (not enemies or d2(q, town) <= 36):
                if cast(state, ix, out, q, ABILITY_INJECT, unit_target(town), 1):
                    state['inject_lock'][str(town['tag'])] = now
                    continue
        defense = state['army'].get('defense')
        if defense and not defense.get('engage') and defense.get('point') and enemies:
            local = sum(enemy_ground_weight(e) for e in enemies if is_harmful_enemy(e))
            if local >= 4 and d2(q, defense['point']) > 25:
                command(state, ix, out, q, 'move', point_target(state, defense['point']), 1.0)
                continue
        if queen_joins_anchor(state, ix, q, defense, enemies):
            command(state, ix, out, q, 'move', point_target(state, defense['point']), 1.5)
            continue
        if enemies:
            target = nearest(enemies, q)
            home = town or nearest(ix['ready_towns'], q)
            if home is None or d2(target, home) <= 400:
                command(state, ix, out, q, 'attack', point_target(state, target), 1.0)
                continue
        if ix['major_threat'] and ix['threat_center'] and ix['threat_town']:
            if d2(q, ix['threat_town']) <= (2025 if now < 420 else 900):
                command(state, ix, out, q, 'attack', point_target(state, ix['threat_center']), 1.5)
                continue
        post = early_queen_post(state, ix, q)
        if post is not None:
            if d2(q, post) > 9:
                command(state, ix, out, q, 'move', point_target(state, post), 1.5)
            continue
        if q['tag'] == creep_tag and queen_creep(obs, state, ix, out, q):
            continue
        home = town or main_town(state, ix)
        if home and d2(q, home) > 64 and q['is_idle'] or home and d2(q, home) > 400 and not enemies:
            command(state, ix, out, q, 'move', point_target(state, toward(state, home, state['map']['center'], 3, 0)), 2)
    tumor_spread(obs, state, ix, out)
    return done(state, out)


# ---------------------------------------------------------------- scouting (C08)

def overlord_post(state, ix, index):
    info = state['map']
    natural = info['natural']
    if index == 0:
        return toward(state, natural, info['center'], 14, 0)
    if index == 1:
        site = choose_third_site(state)
        return site if site else toward(state, info['start'], info['center'], 10, 8)
    if index == 2:
        if state['now'] < 360:
            return toward(state, info['enemy_natural_candidates'][0], natural, 9, 0)
        return toward(state, info['enemy_natural'], natural, 14, 0)
    order = sorted(range(len(info['sites'])), key=lambda i: d2(info['sites'][i], info['start']))
    position = index - 3
    if position < len(order):
        site = info['sites'][order[position]]
        if state['now'] < 720 and d2(site, info['enemy']) < d2(site, info['start']):
            return toward(state, info['start'], site, 12, 0)
        return toward(state, site, info['center'], 4, 0)
    return toward(state, info['start'], info['center'], 4, (position % 5) * 3 - 6)


def choose_third_site(state):
    info = state['map']
    best = None
    best_score = 0
    for s in info['sites']:
        if d2(s, info['start']) <= 36 or d2(s, info['natural']) <= 36:
            continue
        score = dist(s, info['start']) + 0.5 * dist(s, info['natural']) - 0.5 * dist(s, info['enemy'])
        if best is None or score < best_score:
            best = s
            best_score = score
    return best


def anti_air_near(state, ix, p, radius):
    for e in grid_near(ix['egrid'], p, radius):
        if e['unit_type'] in ANTI_AIR_TYPES:
            return True
    return False


def overlord_actions(obs, state, ix, out):
    posts = state['overlord_posts']
    used = {}
    for key in posts:
        used[posts[key]] = True
    overlords = sorted(ready_units(ix, OVERLORD), key=lambda u: u['tag'])
    home = main_town(state, ix) or state['map']['start']
    for o in overlords:
        if not free_actor(ix, o):
            continue
        key = str(o['tag'])
        if key not in posts:
            index = 0
            for candidate in OVERLORD_POST_ORDER:
                if str(candidate) not in used:
                    index = candidate
                    break
            posts[key] = str(index)
            used[str(index)] = True
        index = int(posts[key])
        threatened = health_fraction(o) < 0.75 or anti_air_near(state, ix, o, 9)
        if threatened:
            safe = toward(state, home, state['map']['center'], -3, 0)
            posts[key] = str(40 + int(o['tag'] % 40))
            command(state, ix, out, o, 'move', point_target(state, safe), 2)
            continue
        if index == 2 and state['now'] > 360:
            posts[key] = str(40 + int(o['tag'] % 40))
            index = int(posts[key])
        goal = overlord_post(state, ix, index) if index < 40 else late_watch_point(state, ix, o)
        if goal is None:
            continue
        if d2(o, goal) > 9:
            command(state, ix, out, o, 'move', point_target(state, goal), 3)


def late_watch_point(state, ix, o):
    info = state['map']
    sites = info['sites']
    if state['now'] < 720:
        return toward(state, info['start'], info['center'], 6, (o['tag'] % 7) * 2 - 6)
    order = sorted(range(len(sites)), key=lambda i: (state['visits'].get(str(i), -999), i))
    choice = sites[order[o['tag'] % max(1, min(6, len(order)))]]
    remembered = [r for r in state['enemy_units'].values() if r['t'] in ANTI_AIR_TYPES and state['now'] - r['seen'] < 60]
    if within(remembered, choice, 10):
        return toward(state, info['start'], choice, 15, 0)
    return xy(choice)


def scout_route(state, which):
    info = state['map']
    sites = info['sites']
    now = state['now']
    if which == 'scout_a':
        order = sorted(range(len(sites)), key=lambda i: d2(sites[i], info['enemy']))
        if now - state['visits'].get(str(order[1] if len(order) > 1 else 0), -999) > 60 and len(order) > 1:
            return xy(info['enemy_natural'])
        candidates = order[:6]
    else:
        middle = info['center']
        order = sorted(range(len(sites)), key=lambda i: d2(sites[i], middle))
        candidates = [i for i in order if d2(sites[i], info['start']) > 400 and d2(sites[i], info['enemy']) > 400][:6]
    if not candidates:
        return xy(info['center'])
    best = min(candidates, key=lambda i: (state['visits'].get(str(i), -999), i))
    return xy(sites[best])


def ling_scouts(obs, state, ix, out):
    roles = state['roles']
    lings = sorted(ready_units(ix, ZERGLING), key=lambda u: u['tag'])
    present = {}
    for u in lings:
        role = roles.get(str(u['tag']))
        if role in ['scout_a', 'scout_b']:
            present[role] = u
    hold_home = early_aggression(state) and state['now'] < 300
    for role in ['scout_a', 'scout_b']:
        if role not in present:
            free = [u for u in lings if roles.get(str(u['tag'])) is None]
            if free and not hold_home and (len(lings) <= 4 or state['now'] >= 240):
                roles[str(free[0]['tag'])] = role
                present[role] = free[0]
    for role in present:
        u = present[role]
        goal = scout_route(state, role)
        if u['is_idle'] or d2(u, goal) <= 16 or state['now'] - state['last_cmd'].get(str(u['tag']), {'at': -999})['at'] > 20:
            command(state, ix, out, u, 'move', point_target(state, goal), 2)


def scout_actions(obs, state):
    ix = obs['ix']
    out = []
    overlord_actions(obs, state, ix, out)
    ling_scouts(obs, state, ix, out)
    return done(state, out)


# ---------------------------------------------------------------- army doctrine (C09) and micro (C10)

def rally_point(state, ix):
    info = state['map']
    ready = [b for b in ix['resource_bases'] if b['ready']]
    if not ready:
        base = info['natural'] if ix['towns'] and len(ix['towns']) > 1 else info['start']
        return toward(state, base, info['center'], 6, 0)
    front = min(ready, key=lambda b: d2(b, info['enemy']))
    if defensive_posture(state):
        return toward(state, front, info['center'], 3.5, 0)
    return toward(state, front, info['center'], 7, 0)


def defensive_posture(state):
    """M01: rally on creep beside the front Hatchery before 7:00 or while rushed/flooded."""
    return state['now'] < 420 or recent(state, 'rush_at', 150) or ling_flood(state)


def approach_hold_point(state, ix, rows):
    """M02/C05: an enemy force near (<=34) but not yet at our bases, at least 0.6x our army (parent 0.7), is met
    at the base on creep beside the Spines and Queens instead of in the field."""
    center = ix.get('approach_center')
    if center is None or not ix['towns']:
        return None
    strength = sum(own_weight(u, ix['bonus']) for u in rows)
    if ix['approach_strength'] < 0.6 * strength or ix['approach_strength'] < 2.0:
        return None
    town = nearest(ix['towns'], center)
    return toward(state, town, center, 2.5, 0)


def remembered_structure_rows(state):
    """C01/C02: non-skipped remembered enemy structures as (key, row) pairs, townhalls first."""
    skip = state['army']['skip']
    towns = []
    others = []
    for key in state['enemy_structures']:
        if key in skip:
            continue
        row = state['enemy_structures'][key]
        if row['t'] in TOWN_TYPES:
            towns.append([key, row])
        else:
            others.append([key, row])
    return {'towns': towns, 'others': others}


def nearest_keyed(pairs, p):
    best = None
    best_d = 0
    for pair in pairs:
        value = d2(pair[1], p)
        if best is None or value < best_d:
            best = pair
            best_d = value
    return best


def attack_target(state, ix, center):
    """Remembered townhalls nearest the army first, then other structures, then stale expansion sites.
    C01: every target carries a key so progress tracking can tell when the target changed."""
    rows = remembered_structure_rows(state)
    pool = rows['towns'] if rows['towns'] else rows['others']
    if pool:
        pick = nearest_keyed(pool, center)
        return {'x': pick[1]['x'], 'y': pick[1]['y'], 'kind': 'structure', 'key': pick[0]}
    return stale_site(state, ix, center, 0)


def stale_site(state, ix, center, rank):
    """Least recently visited non-own site. C01/S04: when every site was visited in the last 45 s (Overlords
    parked on sites), take the least recently visited one instead of parking at the enemy start."""
    info = state['map']
    sites = info['sites']
    now = state['now']
    candidates = []
    recent_sites = []
    for i, s in enumerate(sites):
        if d2(s, info['start']) <= 36 or 's' + str(i) in state['army']['skip']:
            continue
        if any(d2(t, s) <= 36 for t in ix['towns']):
            continue
        age = now - state['visits'].get(str(i), -999)
        score = [-min(age, 400) + 0.3 * dist(s, info['enemy']), i]
        if age < 45:
            recent_sites.append(score)
            continue
        candidates.append(score)
    if not candidates:
        candidates = recent_sites
    if not candidates:
        return {'x': info['enemy']['x'], 'y': info['enemy']['y'], 'kind': 'site', 'site': -1, 'key': 'start'}
    candidates.sort()
    pick = candidates[min(rank, len(candidates) - 1)][1]
    return {'x': sites[pick]['x'], 'y': sites[pick]['y'], 'kind': 'site', 'site': pick, 'key': 's' + str(pick)}


def local_balance(state, ix, rows, center, radius):
    own = sum(own_weight(u, ix['bonus']) for u in rows if d2(u, center) <= radius * radius)
    enemies = [e for e in grid_near(ix['egrid'], center, radius + 2) if is_harmful_enemy(e)]
    ground_army = any(u['unit_type'] in GROUND_ONLY_OWN for u in rows)
    enemy = 0.0
    for e in enemies:
        if e['is_flying'] and not any(can_attack_air(u['unit_type']) for u in rows):
            continue
        enemy += enemy_ground_weight(e) if not e['is_flying'] or ground_army else type_weight(e['unit_type'])
    return {'own': own, 'enemy': enemy, 'enemies': enemies}


def near_home(state, ix, p, radius):
    for t in ix['towns']:
        if d2(t, p) <= radius * radius:
            return True
    return False


def set_mode(state, mode, reason):
    army = state['army']
    if army['mode'] != mode:
        if army['mode'] == 'attack':
            record_attack_outcome(state)
        if mode == 'attack':
            army['own_lost'] = 0.0
            army['attack_kills'] = 0.0
        army['mode'] = mode
        army['since'] = state['now']
        army['reason'] = reason
        army['best_d'] = None
        army['progress_at'] = state['now']
        if mode == 'attack':
            # C03: every launch gets one fresh staging regroup (overwritten, never accumulated).
            army['stage'] = None
        if mode == 'defend':
            army['defend_since'] = state['now']
        state['stats']['mode_changes'] += 1


def record_attack_outcome(state):
    """Z04: an attack that ends having lost >= 8 weight of army and more than 2x the inferred kills is recorded
    as failed. Inferred kills undercount real enemy losses (34.7 of ~50 weight in the gen4 evidence, far less in
    big fights), so the ratio is deliberately loose; the mirror losses it targets ran 3.5-12x (lg00-p1 attacks at
    633 s, 797 s, 930 s and 1003 s into a parity army)."""
    army = state['army']
    lost = army.get('own_lost', 0.0)
    kills = army.get('attack_kills', 0.0)
    army['last_attack'] = {'at': state['now'], 'lost': round(lost, 1), 'kills': round(kills, 1)}
    if lost >= 8 and lost > 2.0 * kills:
        army['failed'].append(state['now'])
    army['own_lost'] = 0.0
    army['attack_kills'] = 0.0


def failed_attack_count(state, window):
    now = state['now']
    return sum(1 for at in state['army']['failed'] if now - at <= window)


def enemy_upgrade_factor(ix):
    """Z03: enemy upgrades are not observable; assume parity with ours (the parent multiplied only our side
    by 1 + 0.08 per level, so a +2/+2 parity opponent looked 32% weaker than it was)."""
    return ix['bonus']


def prospective_force(state, ix, center):
    """C01/C02: the enemy force at the target the army would attack from its current position."""
    target = attack_target(state, ix, center)
    force = enemy_force_at(state, ix, target) * enemy_upgrade_factor(ix)
    ix['force'] = force
    ix['force_target'] = target
    return force


def attack_trigger(obs, state, ix, strength, supply, force):
    """C02/M06: the parent's margins (1.15; 1.0 against 3+ towns before 7:00) applied to the target-aware
    force instead of the time prior. Fallbacks retained (army 110, supply 180) plus an anti-draw trigger
    after 25:00. Returns the reason string or None."""
    margin = 1.15
    if remembered_enemy_towns(state) >= 3 and state['now'] < 420:
        margin = 1.0
    # Z04: each failed attack in the last 180 s adds 0.15 to the margin (at most two count).
    margin += 0.15 * min(2, failed_attack_count(state, 180))
    if supply >= 40 and strength >= margin * force:
        return 'trigger'
    if supply >= 110:
        return 'army_cap'
    if obs['supply_used'] >= 180:
        return 'maxed'
    if state['now'] >= 1500 and supply >= 50:
        return 'anti_draw'
    return None


def counter_attack_ready(obs, state, ix, strength, supply, peak, force):
    """C04/M08: a real push (peak home threat >= 8) was cleared, enemy losses were inferred during the defense
    (>= max(6, 0.4 x peak)) and our army beats the target-aware force by 1.1x. A withdrawal without losses
    (sp03-p1 737 s, lg00-p1 10:37) no longer triggers a counter. One-shot on leaving defend mode."""
    now = state['now']
    army = state['army']
    if now < 360 or peak < 8 or supply < 24:
        return False
    if now - army['retreat_at'] < 20:
        return False
    if kills_recent(state, army.get('defend_since', now)) < max(6.0, 0.4 * peak):
        return False
    return strength >= 1.1 * force


def select_army_mode(obs, state, ix, rows, center):
    army = state['army']
    now = state['now']
    supply = army_supply_of(rows)
    strength = sum(own_weight(u, ix['bonus']) for u in rows)
    mode = army['mode']
    threat = ix['major_threat'] and ix['threat_center'] is not None
    relevant = threat and (ix['threat_ground'] > 0 or any(can_attack_air(u['unit_type']) for u in rows))
    if relevant:
        army['last_threat'] = now
        if mode != 'attack' or center is None or ix['threat_strength'] >= 0.35 * strength or d2(center, ix['threat_center']) <= 1600:
            set_mode(state, 'defend', 'home_threat')
            army['peak_threat'] = max(army.get('peak_threat', 0.0), ix['threat_strength'])
            return
    if army['mode'] == 'defend':
        if now - army.get('last_threat', -999) < 3:
            return
        peak = army.get('peak_threat', 0.0)
        army['peak_threat'] = 0.0
        force = prospective_force(state, ix, center if center else rally_point(state, ix))
        if counter_attack_ready(obs, state, ix, strength, supply, peak, force):
            army['launch_supply'] = supply
            army['attacks'] += 1
            army['counters'] = army.get('counters', 0) + 1
            if state['stats']['first_attack_at'] is None:
                state['stats']['first_attack_at'] = now
            set_mode(state, 'attack', 'counter')
            return
        set_mode(state, 'gather', 'threat_cleared')
    if army['mode'] == 'retreat':
        rally = rally_point(state, ix)
        if center is None or d2(center, rally) <= 144 or now - army['since'] >= 25:
            set_mode(state, 'gather', 'retreat_complete')
        return
    if army['mode'] == 'gather':
        if now - army['retreat_at'] < 20:
            return
        force = prospective_force(state, ix, center if center else rally_point(state, ix))
        reason = attack_trigger(obs, state, ix, strength, supply, force)
        if reason is not None:
            army['launch_supply'] = supply
            army['attacks'] += 1
            if state['stats']['first_attack_at'] is None:
                state['stats']['first_attack_at'] = now
            set_mode(state, 'attack', reason)
        return
    if army['mode'] == 'attack':
        if center is None or supply < 8:
            set_mode(state, 'gather', 'army_gone')
            return
        balance = local_balance(state, ix, rows, center, 14)
        contact = any(d2(e, center) <= 25 for e in balance['enemies'])
        home = near_home(state, ix, center, 30)
        enemy_local = balance['enemy'] * enemy_upgrade_factor(ix)
        ratio = balance['own'] / max(0.1, enemy_local) if balance['enemy'] > 0 else 99.0
        dwell = now - army['since'] >= 15
        if not home and balance['enemy'] > 0 and (ratio < 0.7 and not contact and dwell or ratio < 0.45 and contact):
            army['retreat_at'] = now
            set_mode(state, 'retreat', 'unfavorable_local_ratio')
            return
        if supply < 0.4 * army['launch_supply'] and balance['enemy'] == 0 and obs['supply_used'] < 170:
            army['retreat_at'] = now
            set_mode(state, 'retreat', 'army_depleted')
            return


def engageable_enemy_near(ix, p, radius):
    """Enemy structures, workers or harmful units near a point; a lone Overlord or Larva does not count as
    contact, so it cannot pin the army at a stale target forever."""
    for e in grid_near(ix['egrid'], p, radius):
        if e['unit_type'] in TUMOR_TYPES:
            continue
        if e['is_structure'] or e['unit_type'] in WORKER_TYPES or is_harmful_enemy(e):
            return True
    return False


def reset_target_progress(army, now, center):
    army['best_d'] = None
    army['progress_at'] = now
    army['gain_at'] = now
    army['check_pos'] = xy(center) if center else None
    army['check_at'] = now


def track_progress(state, ix, center, target):
    """C01/M08: per-target progress. A new target key resets the record (the parent kept the previous
    target's best distance and skipped the new target at once). Progress is a straight-line gain of 2
    or a centre displacement of >=4 per 8 s checkpoint (routes around cliffs). A target is skipped after
    20 s without progress and without enemies near the army; an unreached structure gets 40 s."""
    army = state['army']
    if center is None or target is None:
        return
    now = state['now']
    key = target.get('key')
    if army.get('target_key') != key:
        army['target_key'] = key
        reset_target_progress(army, now, center)
    value = dist(center, target)
    if army['best_d'] is None or value < army['best_d'] - 2:
        army['best_d'] = value if army['best_d'] is None else min(value, army['best_d'])
        army['progress_at'] = now
        army['gain_at'] = now
        return
    if army.get('check_pos') is None:
        army['check_pos'] = xy(center)
        army['check_at'] = now
    elif now - army['check_at'] >= 8:
        moved = dist(center, army['check_pos'])
        army['check_pos'] = xy(center)
        army['check_at'] = now
        if moved >= 4 and value > 6:
            army['progress_at'] = now
            return
    if engageable_enemy_near(ix, center, 12):
        return
    patience = 40 if target.get('kind') == 'structure' and value > 12 else 20
    # Displacement without any distance gain (oscillation) keeps a target for at most 90 s.
    if now - army['progress_at'] <= patience and now - army.get('gain_at', now) <= 90:
        return
    if key and key != 'start':
        army['skip'][key] = now + (45 if target.get('kind') == 'structure' else 60)
    army['target_key'] = None
    reset_target_progress(army, now, center)


def update_direct_path(state, ix, center, target):
    """Z06: the attack waypoint is a straight-line point 9 ahead of the army. Behind a cliff it is unreachable,
    the units stop at the edge and the target is skipped and re-chosen in a loop (04-zerg-4: 18:00-24:40 in the
    enemy main at x~123-140 while the remembered Hatchery at (102.5,33.5) sat below the cliff). When the army has
    not gained 2 straight-line distance for 6 s and no engageable enemy is near, the current target key is
    latched for direct attack-moves to the target itself, so the engine computes the path around the cliff.
    army['direct_key'] is one scalar; a new target key clears the latch."""
    army = state['army']
    key = army.get('target_key')
    if key is None or center is None or target is None:
        army['direct_key'] = None
        return
    if army.get('direct_key') is not None and army['direct_key'] != key:
        army['direct_key'] = None
    if army.get('direct_key') == key:
        return
    stalled = state['now'] - army.get('gain_at', state['now']) >= 6
    if stalled and dist(center, target) > 10 and not engageable_enemy_near(ix, center, 12):
        army['direct_key'] = key


def choose_focus_target(u, enemies, assigned, upgrade_range):
    reach = UNIT_RANGE.get(str(u['unit_type']), 4.0) + upgrade_range + 1.5
    air = can_attack_air(u['unit_type'])
    ground = can_attack_ground(u['unit_type'])
    best = None
    best_key = None
    limit = reach * reach
    for e in enemies:
        if e['is_flying'] and not air or not e['is_flying'] and not ground:
            continue
        if d2(u, e) > limit:
            continue
        priority = TARGET_PRIORITY.get(str(e['unit_type']), STRUCTURE_TARGET_LAST if e['is_structure'] else 6)
        hp = e['health'] + e['shield']
        overkill = assigned.get(e['tag'], 0) > 1.3 * hp
        key = (1 if overkill else 0, priority, hp, e['tag'])
        if best_key is None or key < best_key:
            best = e
            best_key = key
    return best


def ravager_bile(state, ix, out, u, enemies):
    key = str(u['tag'])
    if state['now'] - state['bile_at'].get(key, -999) < 7.5:
        return False
    in_range = [e for e in enemies if d2(e, u) <= 81]
    if not in_range:
        return False
    statics = [e for e in in_range if e['unit_type'] in [98, 99, 503, 494, 493, 114, 111, 127]]
    target = None
    if statics:
        target = nearest(statics, u)
    else:
        best_count = 0
        for e in in_range:
            if e['is_structure']:
                continue
            count = len(within(in_range, e, 2.5))
            if count > best_count:
                best_count = count
                target = e
        if best_count < 3:
            target = max(in_range, key=lambda e: (type_weight(e['unit_type']) if not e['is_structure'] else 0.5, -e['tag']))
    if target is None:
        return False
    if cast(state, ix, out, u, ABILITY_BILE, point_target(state, target), 0.8):
        state['bile_at'][key] = state['now']
        return True
    return False


def fight_unit(state, ix, out, u, enemies, assigned, fallback):
    """Local combat: bile, splash spacing, focus fire with overkill avoidance, else attack-move."""
    t = u['unit_type']
    if t == RAVAGER and ravager_bile(state, ix, out, u, enemies):
        return
    if t == HYDRALISK:
        banes = [e for e in enemies if e['unit_type'] in [9, 115] and d2(e, u) <= 16]
        if banes:
            command(state, ix, out, u, 'move', point_target(state, toward(state, nearest(banes, u), u, 6, 0)), 0.6)
            return
    upgrade_range = 1.0 if t == HYDRALISK and ix.get('grooved') else 0.0
    target = choose_focus_target(u, enemies, assigned, upgrade_range)
    if target is not None:
        assigned[target['tag']] = assigned.get(target['tag'], 0) + UNIT_DAMAGE.get(str(t), 10)
        command(state, ix, out, u, 'attack', unit_target(target), 1.0)
        return
    reachable = [e for e in enemies if (can_attack_air(t) or not e['is_flying']) and (can_attack_ground(t) or e['is_flying'])]
    goal = nearest(reachable, u) if reachable else None
    if goal is not None:
        command(state, ix, out, u, 'attack', point_target(state, goal), 1.5)
    elif fallback is not None:
        command(state, ix, out, u, 'attack', point_target(state, fallback), 2.0)


def defense_anchor_point(state, ix, town, center):
    """C04/M03: 2 behind the own Spine nearest the threatened townhall (toward the townhall), else 2.5 from
    the townhall toward the threat; both lie on Hatchery creep."""
    spines = [s for s in within(ready_units(ix, SPINE), town, 12)]
    if spines:
        spine = nearest(spines, center)
        return toward(state, spine, town, 2, 0)
    return toward(state, town, center, 2.5, 0)


def remembered_ground_on_our_half(state, window):
    """C05: strength of enemy ground army seen within the window nearer our start than the enemy start
    (the force behind a visible vanguard, e.g. 06-zerg-3 Roaches seen at 223-271 s)."""
    now = state['now']
    start = state['map']['start']
    enemy = state['map']['enemy']
    total = 0.0
    for row in state['enemy_units'].values():
        if now - row['seen'] > window or row['air'] or row['t'] in WORKER_TYPES or row['t'] in HARMLESS_TYPES:
            continue
        if d2(row, start) < d2(row, enemy):
            total += type_weight(row['t']) * max(0.5, row['hp'])
    return total


def defense_plan(state, ix, rows):
    """C05/M03: engage inside the main, inside any base at >=0.8x the visible threat, elsewhere only at
    >=2.0x (before 7:00) / 1.3x (after) of max(visible threat + approach, enemy ground remembered on our half
    in 30 s), counting army plus Queens/Spines within 16 of the threat; otherwise hold at the defense anchor
    of the threatened base, and fall back to the main only when a non-main base is overrun."""
    center = ix['threat_center']
    town = ix['threat_town']
    main = main_town(state, ix)
    if center is None:
        return {'engage': True, 'point': None}
    bonus = ix['bonus']
    own = sum(own_weight(u, bonus) for u in rows)
    helpers = [u for u in grid_near(ix['grid'], center, 16) if u['unit_type'] in [QUEEN, SPINE] and u['build_progress'] >= 1]
    own += sum(own_weight(u, 1.0) for u in helpers)
    threat = ix['threat_strength']
    # Enemies still approaching (within 34 of a townhall) and enemy ground seen on our half in the last 30 s
    # count too, so a vanguard does not pull the army away from the Spines before the main force is visible.
    threat_ref = max(threat + ix.get('approach_strength', 0.0), remembered_ground_on_our_half(state, 30))
    if state['now'] < 420:
        # Early pushes move as one blob; the army an Overlord saw at the enemy natural in the last 45 s is
        # the force behind the vanguard (06-zerg-3: 27.5 remembered at 285 s against a visible 7.8).
        threat_ref = max(threat_ref, remembered_enemy_ground(state, 45)['strength'])
    outside_factor = 2.0 if state['now'] < 420 else 1.3
    inside_factor = 0.8
    if state['army'].get('last_engage'):
        # Hysteresis: an engaged defense keeps fighting until 15% below the entry thresholds.
        outside_factor = outside_factor * 0.85
        inside_factor = inside_factor * 0.85
    inside_main = main is not None and d2(center, main) <= 196
    inside_base = near_home(state, ix, center, 13)
    engage = inside_main or main is None or own >= outside_factor * threat_ref or inside_base and own >= inside_factor * threat
    if engage:
        return {'engage': True, 'point': center}
    if town is not None and not inside_base:
        return {'engage': False, 'point': defense_anchor_point(state, ix, town, center)}
    return {'engage': False, 'point': toward(state, main, center, 6, 0)}


def army_destination(state, ix, mode, center, target, rally):
    if mode == 'defend':
        plan = state['army'].get('defense')
        if plan and plan.get('point') and not plan.get('engage'):
            return plan['point']
        return ix['threat_center']
    if mode in ['gather', 'retreat']:
        return rally
    if target is None:
        return rally
    if center is None:
        return target
    return target


def control_group(obs, state, ix, out, rows, mode, destination, center):
    """Move one group: engaged units fight locally, others advance cohesively or regroup."""
    if not rows or destination is None:
        return
    assigned = {}
    spread = 0.0
    if center:
        spread = sum(dist(u, center) for u in rows) / len(rows)
    to_target = dist(center, destination) if center else 0
    waypoint = destination
    if mode == 'attack' and center and to_target > 10 and not ix.get('direct_path'):
        waypoint = toward(state, center, destination, 9, 0)
    for u in rows:
        if not free_actor(ix, u):
            continue
        enemies = [e for e in grid_near(ix['egrid'], u, 12) if e['unit_type'] not in HARMLESS_TYPES or e['unit_type'] in [OVERSEER, OVERLORD]]
        if u['unit_type'] == CORRUPTOR:
            air = [e for e in enemies if e['is_flying']]
            if air:
                fight_unit(state, ix, out, u, air, assigned, None)
            elif center:
                command(state, ix, out, u, 'move', point_target(state, center if d2(u, center) > 16 else destination), 2.0)
            continue
        if mode == 'retreat':
            command(state, ix, out, u, 'move', point_target(state, destination), 1.5)
            continue
        hostile = [e for e in enemies if is_harmful_enemy(e) or e['unit_type'] in WORKER_TYPES or e['is_structure']
                   or e['unit_type'] in [OVERSEER, OVERLORD] and can_attack_air(u['unit_type'])]
        if mode == 'hold':
            # C05: radius 9 so Ravagers biling a Spine from range are answered from the anchor.
            close = [e for e in hostile if is_harmful_enemy(e) and d2(e, u) <= 81]
            if close:
                fight_unit(state, ix, out, u, close, assigned, destination)
            elif d2(u, destination) > 16:
                command(state, ix, out, u, 'move', point_target(state, destination), 1.5)
            continue
        if hostile and mode in ['attack', 'defend'] or [e for e in hostile if is_harmful_enemy(e)]:
            fight_unit(state, ix, out, u, hostile, assigned, destination)
            continue
        if mode == 'attack' and center:
            ahead = dist(u, destination) < to_target - 9
            behind = d2(u, center) > 900
            if behind:
                command(state, ix, out, u, 'attack', point_target(state, center), 2.0)
            elif ahead and spread > 6:
                command(state, ix, out, u, 'move', point_target(state, center), 2.0)
            else:
                command(state, ix, out, u, 'attack', point_target(state, waypoint), 2.0)
            continue
        if d2(u, destination) > 25:
            command(state, ix, out, u, 'attack', point_target(state, destination), 2.0)


def split_detachment(state, ix, rows):
    """Small home threat during an attack: the nearest units worth 1.5x the threat go home."""
    threat_center = ix['threat_center']
    need = 1.5 * ix['threat_strength']
    ordered = sorted(rows, key=lambda u: (d2(u, threat_center), u['tag']))
    home = []
    total = 0.0
    for u in ordered:
        if total >= need:
            break
        if ix['threat_ground'] == 0 and not can_attack_air(u['unit_type']):
            continue
        home.append(u)
        total += own_weight(u, ix['bonus'])
    home_tags = [u['tag'] for u in home]
    return home, [u for u in rows if u['tag'] not in home_tags]


def overseer_control(state, ix, out, center, destination):
    overseers = sorted(ready_units(ix, OVERSEER), key=lambda u: u['tag'])
    for i, o in enumerate(overseers):
        if not free_actor(ix, o):
            continue
        if health_fraction(o) < 0.5 and anti_air_near(state, ix, o, 9):
            command(state, ix, out, o, 'move', point_target(state, rally_point(state, ix)), 1.5)
            continue
        if i == 0 or recent(state, 'cloak_at', 120):
            goal = center if center else rally_point(state, ix)
            if destination is not None and center is not None:
                goal = toward(state, center, destination, 2 if recent(state, 'cloak_at', 120) else -2, 0)
            if d2(o, goal) > 9:
                command(state, ix, out, o, 'move', point_target(state, goal), 1.5)
        else:
            goal = stale_site(state, ix, xy(o), 1)
            if anti_air_near(state, ix, goal, 10):
                goal = rally_point(state, ix)
            if d2(o, goal) > 16:
                command(state, ix, out, o, 'move', point_target(state, goal), 3)


def army_actions(obs, state):
    ix = obs['ix']
    out = []
    ix['grooved'] = 134 in obs['upgrades']
    rows = [u for u in army_units(state, ix) if free_actor(ix, u)]
    rally = rally_point(state, ix)
    army = state['army']
    main_center = main_group_center(state, rows, rally)
    select_army_mode(obs, state, ix, rows, main_center)
    mode = army['mode']
    target = None
    previous_defense = army.get('defense')
    army['last_engage'] = bool(mode == 'defend' and previous_defense and previous_defense.get('engage'))
    army['defense'] = None
    army['approach_hold'] = False
    if mode == 'defend':
        plan = defense_plan(state, ix, rows)
        army['defense'] = {'engage': plan['engage'], 'point': plan['point']}
    if mode == 'attack':
        target = attack_target(state, ix, main_center if main_center else rally)
        army['target'] = {'x': target['x'], 'y': target['y']}
        stage = army.get('stage')
        if stage is not None and not stage['done']:
            # C03: waiting at the staging point is not a stalled target; keep the progress clock fresh.
            reset_target_progress(army, state['now'], main_center)
            army['target_key'] = target.get('key')
        else:
            track_progress(state, ix, main_center, target)
        update_direct_path(state, ix, main_center, target)
    else:
        army['target'] = None
        army['direct_key'] = None
    if mode == 'attack' and ix['major_threat'] and ix['threat_center']:
        home_rows, field_rows = split_detachment(state, ix, rows)
        control_group(obs, state, ix, out, home_rows, 'defend', ix['threat_center'], centroid(home_rows))
        rows = field_rows
    groups = hunting_groups(obs, state, ix, rows, main_center)
    stage_point = None
    if mode == 'attack':
        stage_point = update_stage(state, ix, rows, main_center, target, len(groups) > 1)
    army['staging'] = stage_point is not None
    for group in groups:
        group_rows = group['rows']
        if mode == 'attack':
            group_rows = manage_reinforcements(state, ix, out, group_rows, rally, group['center'])
        destination = group['target'] if group['target'] else army_destination(state, ix, mode, group['center'], target, rally)
        if stage_point is not None and not group['target']:
            destination = stage_point
        group_mode = mode
        # Z06: split hunting groups and a stalled main attack path straight to their target.
        ix['direct_path'] = mode == 'attack' and stage_point is None and (
            bool(group['target']) or army.get('direct_key') is not None and army.get('direct_key') == army.get('target_key'))
        if mode == 'defend' and army['defense'] and not army['defense']['engage']:
            group_mode = 'hold'
        if mode == 'gather':
            hold = approach_hold_point(state, ix, group_rows)
            army['approach_hold'] = hold is not None
            if hold is not None:
                destination = hold
                group_mode = 'hold'
        control_group(obs, state, ix, out, group_rows, group_mode, destination, group['center'])
    overseer_control(state, ix, out, main_center, target if target else rally)
    return done(state, out)


def stage_cohesion(rows, center):
    """C03: share of army supply within 10 of the group centre."""
    total = army_supply_of(rows)
    if total <= 0 or center is None:
        return 1.0
    return army_supply_of(within(rows, center, 10)) / total


def update_stage(state, ix, rows, center, target, split):
    """C03/M07: one regroup per attack launch, 24 from the target toward the army, when the army starts more
    than 40 away. Released at the point once >=70% of army supply is within 10 of the centre or 12 s after
    arrival, 50 s after launch, on contact (harmful enemy within 12 of the centre) or when the army splits.
    Returns the stage point while it is active, else None. army['stage'] is one dict, reset on each launch."""
    army = state['army']
    now = state['now']
    stage = army.get('stage')
    if stage is None:
        if center is None or target is None or split or dist(center, target) <= 40:
            army['stage'] = {'done': True, 'x': 0.0, 'y': 0.0, 'reached': None}
            return None
        point = toward(state, target, center, 24, 0)
        stage = {'done': False, 'x': point['x'], 'y': point['y'], 'reached': None}
        army['stage'] = stage
    if stage['done']:
        return None
    point = {'x': stage['x'], 'y': stage['y']}
    release = split or center is None or now - army['since'] >= 50
    if not release and any(is_harmful_enemy(e) for e in grid_near(ix['egrid'], center, 12)):
        release = True
    if not release and d2(center, point) <= 49:
        if stage['reached'] is None:
            stage['reached'] = now
        if stage_cohesion(rows, center) >= 0.7 or now - stage['reached'] >= 12:
            release = True
    if release:
        stage['done'] = True
        return None
    return point


def main_group_center(state, rows, rally):
    """Centroid of the densest cluster: units within 25 of the median-near unit."""
    if not rows:
        return None
    c = centroid(rows)
    anchor = nearest(rows, c)
    core = within(rows, anchor, 25)
    if len(core) * 3 < len(rows):
        far = [u for u in rows if d2(u, rally) > 400]
        if far:
            anchor = nearest(far, centroid(far))
            core = within(rows, anchor, 25)
    return centroid(core)


def hunting_reference(state, ix):
    """C02: after 15:00 the time-based prior (up to 99 weight) no longer describes a broken enemy, so the
    split checks use the enemy army actually remembered in the last 120 s; before that the estimate."""
    if state['now'] < 900:
        return ix['estimate']
    return enemy_army_memory(state, 120)['strength']


def hunting_groups(obs, state, ix, rows, center):
    estimate = hunting_reference(state, ix)
    strength = sum(own_weight(u, ix['bonus']) for u in rows)
    no_towns = not any(r['t'] in TOWN_TYPES for r in state['enemy_structures'].values())
    others = remembered_structure_rows(state)['others']
    if state['army']['mode'] == 'attack' and no_towns and others and center is not None:
        # Z05: with no townhall remembered, remembered non-townhall structures (an Extractor, Spore, Evo...) are
        # the targets. The parent swept expansion sites here and never attacked the Extractor it could see at
        # (77.5,145.5), so sp03-p2 ran to the 40:00 time limit against an opponent with 0 bases.
        if strength >= 2.0 * max(10.0, estimate) and army_supply_of(rows) >= 50:
            split = split_structure_targets(state, center)
            if split is not None:
                return structure_hunting_groups(rows, split)
        return [{'rows': rows, 'center': center, 'target': None}]
    if state['army']['mode'] == 'attack' and no_towns and strength >= 2.5 * max(10.0, estimate) and army_supply_of(rows) >= 60:
        left = [u for u in rows if u['tag'] % 2 == 0]
        right = [u for u in rows if u['tag'] % 2 == 1]
        groups = []
        for rank, part in enumerate([left, right]):
            if not part:
                continue
            c = centroid(part)
            site = stale_site(state, ix, c, rank)
            groups.append({'rows': part, 'center': c, 'target': {'x': site['x'], 'y': site['y']}})
        return groups
    if state['army']['mode'] == 'attack' and center is not None and strength >= 2.0 * max(10.0, estimate) and army_supply_of(rows) >= 50:
        split = split_structure_targets(state, center)
        if split is not None:
            return structure_hunting_groups(rows, split)
    return [{'rows': rows, 'center': center, 'target': None}]


def split_structure_targets(state, center):
    """C02/M09: two remembered enemy structures (townhalls preferred) at least 30 apart: the one nearest
    the army and the one farthest from it. None when there is only one cluster."""
    rows = remembered_structure_rows(state)
    pool = rows['towns'] if len(rows['towns']) >= 2 else rows['towns'] + rows['others']
    if len(pool) < 2:
        return None
    first = nearest_keyed(pool, center)
    far = None
    far_d = 0
    for pair in pool:
        value = d2(pair[1], first[1])
        if far is None or value > far_d:
            far = pair
            far_d = value
    if far is None or far_d < 900:
        return None
    return [xy(first[1]), xy(far[1])]


def structure_hunting_groups(rows, targets):
    """C02: split the attack army by tag parity; the half whose centroid is nearer the first target takes it."""
    left = [u for u in rows if u['tag'] % 2 == 0]
    right = [u for u in rows if u['tag'] % 2 == 1]
    if not left or not right:
        return [{'rows': rows, 'center': centroid(rows), 'target': targets[0]}]
    left_c = centroid(left)
    right_c = centroid(right)
    if d2(left_c, targets[0]) <= d2(right_c, targets[0]):
        return [{'rows': left, 'center': left_c, 'target': targets[0]},
                {'rows': right, 'center': right_c, 'target': targets[1]}]
    return [{'rows': right, 'center': right_c, 'target': targets[0]},
            {'rows': left, 'center': left_c, 'target': targets[1]}]


def manage_reinforcements(state, ix, out, rows, rally, center):
    """Units far from the attacking group gather at the rally and leave in batches (8 supply or 25 s)."""
    if center is None:
        return rows
    army = state['army']
    group = []
    waiting = []
    travelling = []
    for u in rows:
        if d2(u, center) <= 900:
            group.append(u)
        elif d2(u, rally) <= 225:
            waiting.append(u)
        elif near_home(state, ix, u, 18):
            waiting.append(u)
        else:
            travelling.append(u)
    if waiting:
        if army['batch_since'] is None:
            army['batch_since'] = state['now']
        release = army_supply_of(waiting) >= 8 or state['now'] - army['batch_since'] >= 25
        if release:
            army['batch_since'] = None
            travelling.extend(waiting)
        else:
            for u in waiting:
                enemies = [e for e in grid_near(ix['egrid'], u, 10) if is_harmful_enemy(e)]
                if enemies:
                    fight_unit(state, ix, out, u, enemies, {}, rally)
                elif d2(u, rally) > 16:
                    command(state, ix, out, u, 'attack', point_target(state, rally), 2.0)
    else:
        army['batch_since'] = None
    for u in travelling:
        enemies = [e for e in grid_near(ix['egrid'], u, 10) if is_harmful_enemy(e)]
        if enemies:
            fight_unit(state, ix, out, u, enemies, {}, center)
        else:
            command(state, ix, out, u, 'attack', point_target(state, center), 2.0)
    return group


CONDITIONS = {}
ACTIONS = {'observe_world': observe_world, 'plan_strategy': plan_strategy, 'macro_actions': macro_actions,
           'queen_actions': queen_actions, 'harvest_actions': harvest_actions, 'scout_actions': scout_actions,
           'army_actions': army_actions}
