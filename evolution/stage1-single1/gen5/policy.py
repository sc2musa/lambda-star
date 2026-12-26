"""stage1-single1-gen5: Roach/Ravager/Hydra macro with concentrated max-army attacks.

Lineage: initial (UNIT_TYPES metadata, pool-first opening timings, Roach -> Lair ->
Hydralisk tech path) -> stage1-single1-gen1 (attack doctrine, build records,
rush response) -> stage1-single1-gen2 (corrected enemy-natural read, paced
expansions, gas hysteresis, core defense; 24 of 24 recorded wins vs Harder Zerg) -> this
version. It keeps gen2's economy, tech, composition, scouting and micro unchanged. Only
the launch doctrine changes. In all 8 recorded gen2 games the first attack left while
12-23 army supply (21-34% of the launched army) was still in eggs/cocoons. Game 06 lost
3725 vs 1950 at 12:58, then relaunched at 13:48 with 58 ready and 27 in eggs into an
enemy army of about 6400 that it had seen 35 s earlier. Launches now wait (at
most 25 s) for the eggs to hatch. A separate kill-adjusted 150 s memory of enemy army
units gates maxed relaunches (value >= 0.75x the remembered enemy army, at most 75 s).
Leaves are pure functions that emit intents for the PolicyZerg adapter; SUCCESS means
a proposal, never engine acceptance. Numeric thresholds are calibration heuristics.
"""
POLICY_API_VERSION = 1
UNIT_TYPES = [104, 105, 106, 89, 86, 151, 103, 116, 100, 101, 88, 97, 91, 90, 126, 110, 107, 688, 687, 129, 128, 99, 98, 94, 92, 112, 87, 138, 137, 502, 503, 114, 108, 9, 118, 117, 109, 102, 8, 111, 499]

TOWNHALLS = [86, 100, 101]
LAIR_OR_HIVE = [100, 101]
EXTRACTORS = [88, 1995]
OWN_ARMY = [105, 110, 688, 107, 112]
ENEMY_WORKERS = [104, 116, 45, 84, 268]
HARMLESS = [103, 151, 106, 128, 129, 892, 893, 113, 8, 501, 87, 137, 138, 12, 13, 14, 15, 16, 17, 150, 824]
NO_TARGET = [103, 151, 8, 501, 113]
STATIC_GROUND = [98]
STATIC_AIR = [99]
# Rough resource-weighted combat value; calibration values, not engine data.
VALUE = {'105': 25, '119': 25, '9': 50, '115': 50, '110': 100, '118': 100, '688': 200, '690': 200,
         '107': 150, '117': 150, '126': 150, '125': 150, '108': 200, '112': 250, '114': 550,
         '109': 550, '131': 550, '111': 250, '127': 250, '502': 350, '503': 350, '494': 200,
         '493': 200, '499': 250, '489': 10, '693': 10, '289': 5, '98': 150, '139': 40, '99': 75,
         '140': 0, '48': 50, '73': 100, '74': 125, '77': 300}
SUPPLY = {'105': 0.5, '110': 2, '688': 3, '107': 2, '112': 2, '126': 2, '104': 1}
HITS_GROUND = [105, 9, 110, 688, 107, 126, 108, 114, 109, 111, 127, 503, 494, 493, 489, 693, 289, 98, 499, 48, 73, 74, 77]
HITS_AIR = [107, 126, 108, 112, 99, 111, 499, 48, 74]
REACH = {'105': 1, '9': 2, '110': 4, '688': 6, '107': 6, '126': 7, '108': 3, '112': 6, '114': 10,
         '109': 2, '111': 10, '503': 9, '494': 14, '493': 14, '98': 7, '99': 7, '499': 9}
OWN_RANGE = {'105': 1, '110': 4, '688': 6, '107': 5, '112': 6, '126': 5}
OWN_DAMAGE = {'105': 5, '110': 16, '688': 16, '107': 12, '112': 14, '126': 8}
PRIORITY = {'9': 3.0, '111': 3.0, '127': 2.5, '503': 2.8, '502': 2.2, '499': 2.8, '688': 2.2,
            '107': 2.0, '114': 2.6, '108': 2.0, '126': 1.6, '110': 1.5, '494': 1.8, '493': 1.8,
            '109': 1.3, '112': 1.4, '105': 1.0, '98': 1.0, '99': 0.5, '104': 0.6, '106': 0.3,
            '129': 0.8, '289': 0.2, '489': 0.4, '693': 0.4}
# upgrade, producer types, minerals, gas, previous upgrade, required tech types
UPGRADES = [[2, [97], 100, 100, 0, [100, 101]], [59, [90], 100, 100, 0, []], [56, [90], 150, 150, 0, []],
            [134, [91], 100, 100, 0, []], [135, [91], 100, 100, 0, []], [62, [86, 100, 101], 100, 100, 0, []],
            [60, [90], 150, 150, 59, [100, 101]], [57, [90], 225, 225, 56, [100, 101]],
            [61, [90], 200, 200, 60, [101]], [58, [90], 300, 300, 57, [101]],
            [68, [92, 102], 100, 100, 0, []], [69, [92, 102], 175, 175, 68, [100, 101]]]
RESEARCH_ABILITY = {'2': 216, '59': 1192, '56': 1189, '134': 1282, '135': 1283, '62': 1223,
                    '60': 1193, '57': 1190, '61': 1194, '58': 1191, '68': 1312, '69': 1313}
CREATION = {'104': 1342, '105': 1343, '106': 1344, '107': 1345, '110': 1351, '112': 1353, '126': 1632,
            '100': 1216, '101': 1218, '688': 2330, '129': 1448, '86': 1152, '88': 1154, '89': 1155,
            '90': 1156, '91': 1157, '92': 1158, '94': 1160, '97': 1165, '98': 1166, '99': 1167}
GATHER = [1183, 3666]
RETURN = [1184, 3667]
CARRY_BUFFS = [271, 275]
INJECT_BUFF = 11
ABILITY_INJECT = 251
ABILITY_TRANSFUSE = 1664
ABILITY_TUMOR_QUEEN = 1694
ABILITY_TUMOR_SPREAD = 1733
ABILITY_BILE = 2338
ABILITY_CANCEL = 314
# Engine build times in game seconds (Blizzard time / 1.4), used to back-date a seen structure.
HATCHERY_BUILD_SECONDS = 71.4
ROACH_WARREN_BUILD_SECONDS = 39.3
# A Harder macro AI starts its natural at 94-110 s; its 1-base builds at 141-146 s.
LATE_NATURAL_SECONDS = 125
ANGLES = [[1, 0], [0.7071, 0.7071], [0, 1], [-0.7071, 0.7071], [-1, 0], [-0.7071, -0.7071], [0, -1], [0.7071, -0.7071]]


# ---------------------------------------------------------------- geometry/utilities

def result(state, intents):
    return {'status': 'SUCCESS', 'state': state, 'intents': intents}


def dist2(a, b):
    dx = a['x'] - b['x']
    dy = a['y'] - b['y']
    return dx * dx + dy * dy


def square_root(value):
    # Newton iteration; the policy API excludes math imports and the power operator.
    if value <= 0:
        return 0.0
    estimate = value if value > 1 else 1.0
    for step in range(24):
        estimate = (estimate + value / estimate) / 2
    return estimate


def distance(a, b):
    return square_root(dist2(a, b))


def clamp_point(obs, x, y):
    return {'kind': 'point', 'x': float(max(1, min(obs['map']['width'] - 1.5, x))),
            'y': float(max(1, min(obs['map']['height'] - 1.5, y)))}


def as_point(obs, loc):
    return clamp_point(obs, loc['x'], loc['y'])


def unit_target(unit):
    return {'kind': 'unit', 'tag': unit['tag']}


def toward(obs, start, end, amount, lateral):
    dx = end['x'] - start['x']
    dy = end['y'] - start['y']
    length = square_root(dx * dx + dy * dy)
    if length < 0.01:
        return clamp_point(obs, start['x'] + amount, start['y'] + lateral)
    return clamp_point(obs, start['x'] + (amount * dx - lateral * dy) / length,
                       start['y'] + (amount * dy + lateral * dx) / length)


def nearest(rows, loc):
    best = None
    best_d = 0
    for row in rows:
        d = dist2(row, loc)
        if best is None or d < best_d:
            best = row
            best_d = d
    return best


def within(rows, loc, radius):
    limit = radius * radius
    return [row for row in rows if dist2(row, loc) <= limit]


def centroid(rows, fallback):
    if not rows:
        return {'x': fallback['x'], 'y': fallback['y']}
    return {'x': sum(r['x'] for r in rows) / len(rows), 'y': sum(r['y'] for r in rows) / len(rows)}


def median_point(rows, fallback):
    if not rows:
        return {'x': fallback['x'], 'y': fallback['y']}
    xs = sorted([r['x'] for r in rows])
    ys = sorted([r['y'] for r in rows])
    middle = len(rows) // 2
    return {'x': xs[middle], 'y': ys[middle]}


def health_fraction(unit):
    total = unit['health_max'] + (unit['shield'] if unit['shield'] > 0 else 0)
    if total <= 0:
        return 1.0
    return (unit['health'] + unit['shield']) / total


def unit_value(unit):
    typ = unit['unit_type']
    if typ in HARMLESS or typ in ENEMY_WORKERS:
        return 0
    if unit['is_structure'] and typ not in STATIC_GROUND and typ not in STATIC_AIR:
        return 0
    return VALUE.get(str(typ), 100)


def effective_value(unit):
    return unit_value(unit) * max(0.25, health_fraction(unit))


def hits_ground(typ):
    return typ in HITS_GROUND


def hits_air(typ):
    return typ in HITS_AIR


def can_attack(attacker_type, victim):
    if victim['is_flying']:
        return hits_air(attacker_type)
    return hits_ground(attacker_type)


def has_order(unit, ability):
    for order in unit['orders']:
        if order['ability_id'] == ability:
            return True
    return False


def order_target_tag(unit):
    if unit['orders']:
        target = unit['orders'][0].get('target')
        if target and target.get('kind') == 'unit':
            return target['tag']
    return None


def order_target_point(unit):
    if unit['orders']:
        target = unit['orders'][0].get('target')
        if target and target.get('kind') == 'point':
            return target
    return None


def is_carrying(unit):
    for buff in unit['buff_ids']:
        if buff in CARRY_BUFFS:
            return True
    return False


def unit_cost(obs, typ):
    data = obs['unit_data'].get(str(typ))
    if not data:
        return [9999, 9999, 0]
    return [max(0, data['minerals']), max(0, data['vespene']), max(0, data['supply'])]


def morph_cost(obs, typ):
    # Burny reports the full unit cost for morph products; the morph itself charges
    # the difference. Conservative fixed morph prices from the parent policy.
    if typ == 100:
        return [150, 100, 0]
    if typ == 101:
        return [200, 150, 0]
    if typ == 688:
        return [25, 75, 1]
    if typ == 129:
        return [50, 50, 0]
    return unit_cost(obs, typ)


# ---------------------------------------------------------------- per-tick index and budget

def index_observation(obs, state):
    by_type = {}
    own_by_tag = {}
    for u in obs['own_units']:
        typ = u['unit_type']
        if typ not in by_type:
            by_type[typ] = []
        by_type[typ].append(u)
        own_by_tag[u['tag']] = u
    townhalls = []
    for typ in TOWNHALLS:
        townhalls.extend(by_type.get(typ, []))
    ready_halls = [u for u in townhalls if u['build_progress'] >= 1]
    minerals = [n for n in obs['neutral_units'] if n['mineral_contents'] > 0]
    geysers = [n for n in obs['neutral_units'] if n['vespene_contents'] > 0]
    enemy_combat = []
    enemy_structures = []
    enemy_workers = []
    for e in obs['enemy_units']:
        if e['is_structure']:
            enemy_structures.append(e)
            if e['unit_type'] in STATIC_GROUND or e['unit_type'] in STATIC_AIR:
                if e['build_progress'] >= 1:
                    enemy_combat.append(e)
        elif e['unit_type'] in ENEMY_WORKERS:
            enemy_workers.append(e)
        elif unit_value(e) > 0:
            enemy_combat.append(e)
    bases = []
    for hall in ready_halls:
        local = within(minerals, hall, 10)
        bases.append({'tag': hall['tag'], 'x': hall['x'], 'y': hall['y'], 'patches': local,
                      'remaining': sum(p['mineral_contents'] for p in local),
                      'assigned': hall['assigned_harvesters'], 'ideal': hall['ideal_harvesters']})
    extractors = []
    for typ in EXTRACTORS:
        extractors.extend(by_type.get(typ, []))
    obs['ix'] = {'by_type': by_type, 'own': own_by_tag, 'halls': townhalls, 'ready_halls': ready_halls,
                 'minerals': minerals, 'geysers': geysers, 'bases': bases, 'extractors': extractors,
                 'enemy_combat': enemy_combat, 'enemy_structures': enemy_structures,
                 'enemy_workers': enemy_workers,
                 'budget': {'m': obs['minerals'], 'g': obs['vespene'], 's': obs['supply_left']},
                 'busy': {}, 'saving': False}


def own_of(obs, typ):
    return obs['ix']['by_type'].get(typ, [])


def ready_of(obs, typ):
    return [u for u in obs['ix']['by_type'].get(typ, []) if u['build_progress'] >= 1]


def own_unit(obs, tag):
    if tag is None:
        return None
    return obs['ix']['own'].get(tag)


def has_tech(obs, typ):
    if typ == 100:
        return bool(ready_of(obs, 100) or ready_of(obs, 101))
    if typ == 92:
        return bool(ready_of(obs, 92) or ready_of(obs, 102))
    return bool(ready_of(obs, typ))


def sdk_pending(obs, typ):
    data = obs['unit_data'].get(str(typ))
    return data['pending'] if data else 0


def recent_pending(state, typ):
    return sum(1 for r in state['recent'] if r['type'] == typ and r['live'] and r['kind'] != 'research')


def count_units(obs, state, typ):
    # Ready units plus engine-pending (eggs, orders, unfinished structures) plus
    # this policy's own not-yet-reflected proposals.
    ready = len(ready_of(obs, typ))
    pending = sdk_pending(obs, typ) + recent_pending(state, typ)
    if typ == 105:
        pending = pending * 2
    return ready + pending


def structure_count(obs, state, typ):
    total = count_units(obs, state, typ)
    if typ == 100:
        total = total + len(ready_of(obs, 101)) + sdk_pending(obs, 101)
    if typ == 92:
        total = total + len(own_of(obs, 102))
    return total


def is_busy(obs, unit):
    return unit['tag'] in obs['ix']['busy']


def mark_busy(obs, unit):
    obs['ix']['busy'][unit['tag']] = True


def affordable(obs, cost):
    budget = obs['ix']['budget']
    return budget['m'] >= cost[0] and budget['g'] >= cost[1] and budget['s'] >= cost[2]


def charge(obs, cost):
    budget = obs['ix']['budget']
    budget['m'] -= cost[0]
    budget['g'] -= cost[1]
    budget['s'] -= cost[2]


def reserve(obs, minerals, gas):
    # The single highest-priority item that is due but unaffordable holds its cost
    # so that later leaves in the same tick cannot spend it. Only one such saving
    # goal per tick: stacked reservations would freeze all production.
    if obs['ix']['saving']:
        return
    obs['ix']['saving'] = True
    hold(obs, minerals, gas)


def hold(obs, minerals, gas):
    # Committed spending (ordered structures not yet placed) is always held.
    budget = obs['ix']['budget']
    budget['m'] -= minerals
    budget['g'] -= gas


def emit(obs, out, unit, intent):
    if unit is None or is_busy(obs, unit):
        return False
    intent['unit_tag'] = unit['tag']
    out.append(intent)
    mark_busy(obs, unit)
    return True


def remember_recent(state, kind, unit, typ):
    state['recent'].append({'kind': kind, 'tag': unit['tag'], 'source': unit['unit_type'],
                            'type': typ, 'at': state['now'], 'live': True})


def train(obs, state, out, producer, typ, cost):
    if producer is None or is_busy(obs, producer) or not affordable(obs, cost):
        return False
    if emit(obs, out, producer, {'kind': 'train', 'unit_type': typ}):
        charge(obs, cost)
        remember_recent(state, 'train', producer, typ)
        return True
    return False


def same_point(a, b, tolerance):
    return a is not None and b is not None and dist2(a, b) <= tolerance * tolerance


def command(obs, state, out, unit, kind, target, min_gap):
    # Movement/attack arbitration: one command per unit per tick, no repeat of an
    # identical current order, and a per-unit minimum gap against order spam.
    if unit is None or is_busy(obs, unit):
        return False
    key = str(unit['tag'])
    last = state['last_cmd'].get(key)
    now = state['now']
    if target['kind'] == 'unit':
        current = order_target_tag(unit)
        if current == target['tag'] and unit['orders']:
            return False
        if last and last[0] == kind and last[3] == target['tag'] and now - last[4] < max(min_gap, 1.0):
            return False
    else:
        current = order_target_point(unit)
        if unit['orders'] and current is not None and same_point(current, target, 1.5):
            ability = unit['orders'][0]['ability_id']
            if (kind == 'move' and ability == 16) or (kind == 'attack' and ability in [23, 3674]):
                return False
        if last and last[0] == kind and last[3] is None and now - last[4] < min_gap:
            if same_point({'x': last[1], 'y': last[2]}, target, 2.5):
                return False
    if last and now - last[4] < min_gap * 0.5:
        return False
    if emit(obs, out, unit, {'kind': kind, 'target': target}):
        if target['kind'] == 'unit':
            state['last_cmd'][key] = [kind, unit['x'], unit['y'], target['tag'], now]
        else:
            state['last_cmd'][key] = [kind, target['x'], target['y'], None, now]
        return True
    return False


def cast(obs, state, out, unit, ability, target):
    if unit is None or is_busy(obs, unit):
        return False
    intent = {'kind': 'cast', 'ability_id': ability}
    if target is not None:
        intent['target'] = target
    if emit(obs, out, unit, intent):
        state['last_cmd'][str(unit['tag'])] = ['cast', unit['x'], unit['y'], ability, state['now']]
        return True
    return False


# ---------------------------------------------------------------- state

def initial_state():
    return {'now': 0.0, 'phase': 'opening', 'ticks': 0,
            # unconfirmed intents, removed after 3 s or once reflected in the observation
            'recent': [],
            # construction attempts by fixed key; removed on completion or after failure
            'builds': {},
            # expansion index -> earliest retry time (bounded by map expansions)
            'site_fail': {},
            # expansion index -> last time an own unit stood within vision of it
            'site_seen': {},
            # own tag -> role; pruned against live own tags every tick
            'roles': {},
            'last_cmd': {}, 'queen_of': {}, 'bile_at': {}, 'cast_at': {}, 'inject_at': {},
            'tumor_done': {}, 'gas_sent': {}, 'ov_post': {}, 'post_backoff': {}, 'evac': {},
            # enemy memory: structures until seen gone, mobile units for 60 s
            'enemy_structs': {}, 'enemy_units': {}, 'enemy_types': {},
            'enemy_peak': {}, 'enemy_army_value': 0, 'enemy_air_value': 0,
            # Launch-gate memory: enemy tag -> [type, x, y, last_seen, value]. Removed
            # 150 s after the last sighting, or when the unit vanishes next to our forces
            # (counted as killed). Bounded by enemy units seen in the last 150 s.
            'enemy_seen': {}, 'enemy_army_known': 0, 'prev_tick_at': None,
            'natural_index': None, 'enemy_natural_index': None, 'enemy_natural_checked': False,
            # back-dated start time of the first enemy non-main hall seen (confirmed fact)
            'enemy_natural_started': None, 'enemy_natural_verdict': None,
            'rush': False, 'rush_since': None, 'rush_reason': None,
            'threat': None, 'last_threat_at': -999,
            'urgent_army': False, 'worker_target': 16, 'gas_target': 0, 'gas_per_extractor': 3,
            'army_floor': 0, 'queen_target': 1, 'shares': {}, 'larva_starved_since': None,
            'army': {'mode': 'gather', 'since': 0.0, 'target': None, 'target_kind': None,
                     'launch_supply': 0, 'launches': 0, 'retreats': 0, 'defenses': 0,
                     'counters': 0, 'pre_defense_supply': 0, 'defense_enemy_value': 0,
                     'regroup_until': 0, 'regroup_at': -999, 'progress_at': 0, 'best_target_d': 9999,
                     'reinforce_since': None, 'bad_since': None, 'last_contact': -999,
                     'cleared': 0, 'direct_until': 0,
                     # launch gate timers (scalars): first tick a launch trigger waited
                     # for eggs, first tick the maxed trigger waited on the value gate
                     # (launch_wait_reason is only read while launch_wait_since is set)
                     'launch_wait_since': None, 'launch_wait_reason': None, 'gate_since': None,
                     'last_launch': None,
                     # defend-mode sub-decision: engage the threat or hold at the core
                     'defend_choice': 'engage', 'defend_choice_until': 0},
            'scout': {'ling': None, 'ling_index': 0, 'patrol': [], 'patrol_index': 0,
                      'last_ling_scout': -999},
            'diag': {'max_bases': 0, 'first_attack_at': None, 'enemy_half_at': None,
                     'structure_kills_seen': 0, 'rush_detected_at': None,
                     'enemy_kills_value': 0, 'first_launch': None}}


def observe(obs, state):
    state['now'] = obs['game_seconds']
    state['ticks'] = state['ticks'] + 1
    index_observation(obs, state)
    reconcile_recent(obs, state)
    remember_enemies(obs, state)
    remember_enemy_army(obs, state)
    update_site_vision(obs, state)
    reconcile_builds(obs, state)
    reserve_inflight_builds(obs, state)
    prune_state(obs, state)
    state['prev_tick_at'] = state['now']
    return result(state, [])


def reserve_inflight_builds(obs, state):
    # SC2 charges a Zerg structure when the Drone arrives and morphs, not when the
    # order is given. Hold the cost of every ordered-but-unplaced structure so that
    # larva spending cannot make the arriving Drone fail for lack of minerals.
    for rec in state['builds'].values():
        if rec['status'] == 'ordered':
            cost = unit_cost(obs, rec['type'])
            hold(obs, cost[0], cost[1])


def reconcile_recent(obs, state):
    now = state['now']
    kept = []
    for rec in state['recent']:
        if now - rec['at'] >= 3:
            continue
        actor = own_unit(obs, rec['tag'])
        live = actor is not None and actor['unit_type'] == rec['source'] and now - rec['at'] < 2.5
        if live and rec['kind'] == 'research':
            live = not actor['orders']
        elif live:
            live = not has_order(actor, CREATION.get(str(rec['type']), -1))
        rec['live'] = live
        if live or now - rec['at'] < 0.5:
            kept.append(rec)
    state['recent'] = kept


def remember_enemies(obs, state):
    now = state['now']
    structs = state['enemy_structs']
    units = state['enemy_units']
    for e in obs['enemy_units']:
        key = str(e['tag'])
        if str(e['unit_type']) not in state['enemy_types']:
            state['enemy_types'][str(e['unit_type'])] = now
        if e['is_structure']:
            structs[key] = [e['unit_type'], e['x'], e['y'], now]
        elif e['unit_type'] not in HARMLESS:
            old = units.get(key)
            still = old[6] if old and abs(old[1] - e['x']) + abs(old[2] - e['y']) < 0.5 else now
            units[key] = [e['unit_type'], e['x'], e['y'], now, unit_value(e), e['is_flying'], still]
    visible = {}
    for e in obs['enemy_units']:
        visible[e['tag']] = True
    if state['ticks'] % 3 != 0:
        return finish_enemy_estimates(state)
    own = [u for u in obs['own_units'] if not u['is_structure'] and u['unit_type'] not in [151, 103]]
    own.extend(obs['ix']['ready_halls'])
    # A remembered structure whose position an own unit can see, but which is not
    # strictly visible, was destroyed or never existed there: forget it.
    for key in list(structs.keys()):
        row = structs[key]
        if int(key) in visible:
            continue
        loc = {'x': row[1], 'y': row[2]}
        watcher = nearest(own, loc)
        if watcher is not None and dist2(watcher, loc) <= 36:
            structs.pop(key)
            state['diag']['structure_kills_seen'] = state['diag']['structure_kills_seen'] + 1
    for key in list(units.keys()):
        row = units[key]
        if now - row[3] > 60:
            units.pop(key)
        elif int(key) not in visible and now - row[3] > 2:
            watcher = nearest(own, {'x': row[1], 'y': row[2]})
            if watcher is not None and dist2(watcher, {'x': row[1], 'y': row[2]}) <= 16:
                units.pop(key)
    return finish_enemy_estimates(state)


def finish_enemy_estimates(state):
    now = state['now']
    units = state['enemy_units']
    recent = [row for row in units.values() if now - row[3] <= 45]
    state['enemy_army_value'] = sum(row[4] for row in recent)
    state['enemy_air_value'] = sum(row[4] for row in recent if row[5])
    peak = state['enemy_peak']
    tally = {}
    for row in recent:
        tally[str(row[0])] = tally.get(str(row[0]), 0) + 1
    for key in tally:
        old = peak.get(key)
        if old is None or tally[key] >= old[0] or now - old[1] > 120:
            peak[key] = [tally[key], now]
    for key in list(peak.keys()):
        if now - peak[key][1] > 180:
            peak.pop(key)


ENEMY_MEMORY_SECONDS = 150
KILL_RADIUS = 5


def kill_witnesses(obs):
    # Own completed units; a vanished enemy within KILL_RADIUS of one is counted as killed.
    # Radius 5 was calibrated offline on gen2 traces 05/06: radius 7 counted reappearing
    # units (burrow, high ground) as kills about 1/3 of the time, radius 4 missed kills.
    rows = []
    for u in obs['own_units']:
        if u['build_progress'] < 1:
            continue
        typ = u['unit_type']
        if typ in OWN_ARMY or typ in [126, 98, 99, 129] or typ in TOWNHALLS:
            rows.append(u)
    return rows


def remember_enemy_army(obs, state):
    # Kill-adjusted memory of enemy army units for the launch gate only. The parent's
    # enemy_units / enemy_army_value (45 s window) keep their meaning for threat,
    # floors and counter-attacks. An enemy seen on the previous tick that is no longer
    # visible while one of our units stands within KILL_RADIUS of its last position
    # most likely died there (moving units leave vision at our sight edge, 8-11 away);
    # otherwise it is kept until ENEMY_MEMORY_SECONDS after the last sighting. A
    # misclassified unit is re-added the next time it is seen.
    now = state['now']
    seen = state['enemy_seen']
    prev = state['prev_tick_at']
    visible = {}
    for e in obs['enemy_units']:
        if e['is_structure'] or e['unit_type'] in ENEMY_WORKERS:
            continue
        value = unit_value(e)
        if value <= 0:
            continue
        visible[e['tag']] = True
        seen[str(e['tag'])] = [e['unit_type'], e['x'], e['y'], now, value]
    witnesses = None
    for key in list(seen.keys()):
        if int(key) in visible:
            continue
        row = seen[key]
        if now - row[3] > ENEMY_MEMORY_SECONDS:
            seen.pop(key)
            continue
        if prev is None or row[3] != prev:
            continue
        if witnesses is None:
            witnesses = kill_witnesses(obs)
        if within(witnesses, {'x': row[1], 'y': row[2]}, KILL_RADIUS):
            seen.pop(key)
            state['diag']['enemy_kills_value'] = state['diag']['enemy_kills_value'] + row[4]
    state['enemy_army_known'] = sum(row[4] for row in seen.values())


def enemy_count(state, typ, window):
    row = state['enemy_peak'].get(str(typ))
    if row is None or state['now'] - row[1] > window:
        return 0
    return row[0]


def enemy_type_seen(state, typ):
    return str(typ) in state['enemy_types']


def update_site_vision(obs, state):
    if state['ticks'] % 3 != 1:
        return
    viewers = [u for u in obs['own_units'] if not u['is_structure'] and u['unit_type'] not in [151, 103]]
    viewers.extend(obs['ix']['halls'])
    for index, site in enumerate(obs['map']['expansions']):
        for watcher in viewers:
            sight = 10.5 if watcher['unit_type'] in [106, 129] else 8
            if dist2(watcher, site) <= sight * sight:
                state['site_seen'][str(index)] = state['now']
                break


def reconcile_builds(obs, state):
    now = state['now']
    for key in list(state['builds'].keys()):
        rec = state['builds'][key]
        loc = {'x': rec['x'], 'y': rec['y']}
        family = TOWNHALLS if rec['type'] == 86 else [rec['type']]
        placed = None
        for typ in family:
            for u in own_of(obs, typ):
                if dist2(u, loc) <= rec['radius'] * rec['radius'] and u['tag'] not in rec['existing']:
                    placed = u
        worker = own_unit(obs, rec['worker'])
        ordered = worker is not None and has_order(worker, CREATION.get(str(rec['type']), -1))
        if placed is not None:
            state['builds'].pop(key)
            if rec.get('site') is not None:
                state['site_fail'].pop(str(rec['site']), None)
            continue
        if ordered:
            rec['ordered_at'] = now
            rec['status'] = 'ordered'
            continue
        if rec['status'] == 'moving' and worker is not None and now - rec['at'] < 40:
            continue
        if worker is None or now - rec.get('ordered_at', rec['at']) >= 2.5:
            state['builds'].pop(key)
            if rec.get('site') is not None:
                old = state['site_fail'].get(str(rec['site']), [0, 0])
                fails = old[1] + 1
                state['site_fail'][str(rec['site'])] = [now + min(150, 25 * fails), fails]
            if worker is not None and state['roles'].get(str(worker['tag'])) == 'builder':
                state['roles'].pop(str(worker['tag']))


def prune_state(obs, state):
    own = obs['ix']['own']
    for field in ['roles', 'last_cmd', 'bile_at', 'cast_at', 'tumor_done', 'ov_post', 'evac']:
        table = state[field]
        for key in list(table.keys()):
            if int(key) not in own:
                table.pop(key)
    for key in list(state['queen_of'].keys()):
        if int(key) not in own or state['queen_of'][key] not in own:
            state['queen_of'].pop(key)
    for key in list(state['inject_at'].keys()):
        if int(key) not in own:
            state['inject_at'].pop(key)
    for key in list(state['gas_sent'].keys()):
        if int(key) not in own or state['now'] - state['gas_sent'][key] > 10:
            state['gas_sent'].pop(key)
    for key in list(state['post_backoff'].keys()):
        if state['now'] >= state['post_backoff'][key]:
            state['post_backoff'].pop(key)
    for key in list(state['site_fail'].keys()):
        if state['now'] >= state['site_fail'][key][0] + 300:
            state['site_fail'].pop(key)
    scout = state['scout']
    if scout['ling'] is not None and scout['ling'] not in own:
        scout['ling'] = None
    scout['patrol'] = [tag for tag in scout['patrol'] if tag in own]
    for key in list(state['roles'].keys()):
        role = state['roles'][key]
        if role == 'scout' and int(key) != scout['ling']:
            state['roles'].pop(key)
        elif role == 'patrol' and int(key) not in scout['patrol']:
            state['roles'].pop(key)


# ---------------------------------------------------------------- map knowledge

def enemy_start(obs):
    starts = obs['map']['enemy_starts']
    if starts:
        return starts[0]
    return obs['map']['center']


def natural_site(obs, start, exclude):
    # Natural = closest expansion when the walk toward the map centre is included
    # (on Acropolis the straight-line-closest site lies behind the main cliff).
    best = None
    best_score = 0
    for index, site in enumerate(obs['map']['expansions']):
        if dist2(site, start) < 4 or index in exclude:
            continue
        score = distance(site, start) + distance(site, obs['map']['center'])
        if best is None or score < best_score:
            best = index
            best_score = score
    return best


def closest_site(obs, start):
    # The built-in AI expands to the straight-line closest base: in the gen1 traces its
    # first non-main hall was at (144.5, 58.5), the closest site to its start, while the
    # path heuristic above pointed at (117.5, 60.5), which never held an early hall.
    best = None
    best_d = 0
    for index, site in enumerate(obs['map']['expansions']):
        d = dist2(site, start)
        if d < 4:
            continue
        if best is None or d < best_d:
            best = index
            best_d = d
    return best


def site_index_of(obs, loc):
    for index, site in enumerate(obs['map']['expansions']):
        if dist2(site, loc) <= 36:
            return index
    return None


def own_main(obs):
    return obs['map']['start']


def front_base(obs, state):
    halls = obs['ix']['halls']
    if not halls:
        return own_main(obs)
    target = enemy_start(obs)
    return nearest(halls, target)


def rally_point(obs, state):
    front = front_base(obs, state)
    return toward(obs, front, obs['map']['center'], 9, 0)


def defense_point(obs, state):
    front = front_base(obs, state)
    return toward(obs, front, obs['map']['center'], 4, 0)


def enemy_half(obs, loc):
    return dist2(loc, enemy_start(obs)) < dist2(loc, own_main(obs))


# ---------------------------------------------------------------- strategic assessment

def assess(obs, state):
    locate_naturals(obs, state)
    assess_threat(obs, state)
    detect_rush(obs, state)
    select_phase(obs, state)
    set_economy_targets(obs, state)
    set_army_targets(obs, state)
    track_larva_starvation(obs, state)
    army_strategy(obs, state)
    bases = len([b for b in obs['ix']['bases'] if len(b['patches']) >= 4])
    state['diag']['max_bases'] = max(state['diag']['max_bases'], bases)
    return result(state, [])


def locate_naturals(obs, state):
    if state['natural_index'] is None and obs['map']['expansions']:
        state['natural_index'] = natural_site(obs, own_main(obs), [])
    if state['enemy_natural_index'] is None and obs['map']['expansions']:
        state['enemy_natural_index'] = closest_site(obs, enemy_start(obs))


def worker_count(obs, state):
    return len(own_of(obs, 104)) + len(own_of(obs, 116)) + sdk_pending(obs, 104) + recent_pending(state, 104)


def army_units(obs, state):
    rows = []
    for typ in OWN_ARMY:
        rows.extend(own_of(obs, typ))
    return [u for u in rows if state['roles'].get(str(u['tag'])) not in ['scout', 'patrol']]


def army_supply(obs, state):
    total = 0
    for typ in OWN_ARMY:
        total += len(own_of(obs, typ)) * SUPPLY.get(str(typ), 2)
    total += 2 * (sdk_pending(obs, 110) + sdk_pending(obs, 107) + sdk_pending(obs, 112)) + sdk_pending(obs, 105)
    total += 3 * len(own_of(obs, 687))
    return total


def army_value(rows):
    return sum(effective_value(u) for u in rows)


def upgrade_factor(obs):
    level = 0
    for upgrade in [59, 60, 61, 56, 57, 58]:
        if upgrade in obs['upgrades']:
            level += 1
    return 1 + 0.06 * level


def assess_threat(obs, state):
    anchors = list(obs['ix']['halls'])
    anchors.extend([u for u in obs['own_units'] if u['is_structure'] and u['unit_type'] in [89, 97, 91, 90, 98, 99]])
    threatening = []
    for e in obs['ix']['enemy_combat']:
        if e['is_structure']:
            continue
        for b in anchors:
            limit = 22 if b['unit_type'] in TOWNHALLS else 12
            if dist2(e, b) <= limit * limit:
                threatening.append(e)
                break
    # Enemy structures (proxy spines/hatcheries) close to our halls are also threats.
    proxies = [e for e in obs['ix']['enemy_structures'] if any(dist2(e, b) <= 400 for b in obs['ix']['halls'])]
    value = sum(effective_value(e) for e in threatening) + 50 * len(proxies)
    air = sum(effective_value(e) for e in threatening if e['is_flying'])
    if value >= 50:
        hit = threatening + proxies
        loc = median_point(hit, own_main(obs))
        closest = nearest(hit, loc)
        state['threat'] = {'value': value, 'air': air, 'x': closest['x'], 'y': closest['y'],
                           'count': len(hit), 'at': state['now']}
        state['last_threat_at'] = state['now']
    else:
        state['threat'] = None


def detect_rush(obs, state):
    now = state['now']
    if state['rush']:
        quiet = now - state['last_threat_at'] >= 25
        units = army_units(obs, state)
        strong = army_value(units) >= 1.2 * state['enemy_army_value'] and ready_army_supply(units) >= 16
        held = state['last_threat_at'] > state['rush_since'] and quiet and strong
        if held or (now >= 330 and now - state['rush_since'] >= 120 and quiet) or now >= 480:
            state['rush'] = False
        return
    if now > 300:
        return
    reason = read_enemy_natural(obs, state)
    warren = early_roach_warren(obs, state)
    if warren:
        reason = warren
    if enemy_type_seen(state, 96) and state['enemy_types']['96'] <= 210:
        reason = 'early_enemy_baneling_nest'
    # Enemy units already in our half of the map before 4:30 (not lings idling at their natural).
    moving = [e for e in obs['ix']['enemy_combat'] if not e['is_structure'] and not enemy_half(obs, e)]
    lings = sum(1 for e in moving if e['unit_type'] == 105)
    roaches = sum(1 for e in moving if e['unit_type'] == 110)
    banes = sum(1 for e in moving if e['unit_type'] == 9)
    if now <= 270 and (lings >= 8 or roaches >= 3 or banes >= 2):
        reason = 'early_enemy_army_in_our_half'
    if state['threat'] and state['threat']['value'] >= 150:
        reason = 'early_home_threat'
    if reason:
        state['rush'] = True
        state['rush_since'] = now
        state['rush_reason'] = reason
        if state['diag']['rush_detected_at'] is None:
            state['diag']['rush_detected_at'] = now


def read_enemy_natural(obs, state):
    # Confirmed fact: an enemy hall away from its main, back-dated by build progress.
    # Inference: a natural started late (>= 125 s) or a natural site seen empty after
    # 130 s means a 1-base build. Unscouted by 180 s is treated as the unsafe case.
    now = state['now']
    if state['enemy_natural_checked']:
        return None
    start = enemy_start(obs)
    for e in obs['ix']['enemy_structures']:
        if e['unit_type'] not in TOWNHALLS:
            continue
        d = dist2(e, start)
        if d < 25 or d > 2500:
            continue
        started = now - e['build_progress'] * HATCHERY_BUILD_SECONDS
        state['enemy_natural_started'] = round(started, 1)
        state['enemy_natural_checked'] = True
        if started >= LATE_NATURAL_SECONDS:
            state['enemy_natural_verdict'] = 'late'
            return 'late_enemy_natural_started_' + str(int(started))
        state['enemy_natural_verdict'] = 'normal'
        return None
    natural = state['enemy_natural_index']
    if natural is None:
        return None
    seen = state['site_seen'].get(str(natural), -999)
    if now >= LATE_NATURAL_SECONDS + 5 and now - seen <= 1.5:
        state['enemy_natural_checked'] = True
        state['enemy_natural_verdict'] = 'absent'
        return 'no_enemy_natural_hatchery_by_' + str(int(now))
    if now >= 180 and seen < 0:
        state['enemy_natural_checked'] = True
        state['enemy_natural_verdict'] = 'unscouted'
        return 'enemy_natural_unscouted_by_180'
    return None


def early_roach_warren(obs, state):
    # The macro AI starts its Warren at 207-212 s, the 1-base Roach build at about 118 s.
    now = state['now']
    for e in obs['ix']['enemy_structures']:
        if e['unit_type'] != 97:
            continue
        if e['build_progress'] < 1:
            started = now - e['build_progress'] * ROACH_WARREN_BUILD_SECONDS
            if started <= 170:
                return 'early_enemy_roach_warren_started_' + str(int(started))
        elif now <= 210:
            return 'early_enemy_roach_warren_done_by_' + str(int(now))
    return None


def mining_bases(obs):
    return [b for b in obs['ix']['bases'] if len(b['patches']) >= 4]


def select_phase(obs, state):
    now = state['now']
    mining = len(mining_bases(obs))
    known_halls = [s for s in state['enemy_structs'].values() if s[0] in TOWNHALLS]
    if now >= 1320 or (now >= 900 and mining <= 2) or (now >= 720 and len(known_halls) <= 1 and state['enemy_army_value'] < 800 and state['army']['launches'] > 0):
        phase = 'end_game'
    elif count_units(obs, state, 101) > 0 or now >= 720:
        phase = 'late_game'
    elif has_tech(obs, 100):
        phase = 'mid_game'
    elif has_tech(obs, 97) or now >= 210:
        phase = 'early_game'
    else:
        phase = 'opening'
    state['phase'] = phase


def extractor_total(obs, state):
    return len(obs['ix']['extractors']) + recent_pending(state, 88) + len(
        [r for r in state['builds'].values() if r['type'] == 88])


def set_economy_targets(obs, state):
    now = state['now']
    workers = worker_count(obs, state)
    pool_started = structure_count(obs, state, 89) > 0
    halls = obs['ix']['halls']
    hall_pending = sdk_pending(obs, 86) + len([r for r in state['builds'].values() if r['type'] == 86])
    natural_started = len(halls) + hall_pending >= 2
    # Mining slots of owned sites (a site whose hall is building counts 16, so Drones are
    # made while it finishes) plus 3 per extractor with gas left.
    capacity = owned_site_economy(obs, state)['slots']
    ready_gas = [g for g in obs['ix']['extractors'] if g['vespene_contents'] > 0]
    capacity += 3 * len(ready_gas)
    if not pool_started:
        target = 14
    elif not natural_started:
        target = 16
    elif len(obs['ix']['ready_halls']) < 2:
        target = 20
    else:
        target = capacity + 2
    if state['rush']:
        target = min(target, 22)
    if state['threat'] and state['threat']['value'] >= 400 and now < 600:
        target = min(target, workers)
    state['worker_target'] = int(max(12, min(76, target)))
    state['gas_target'] = gas_target_for(obs, state, workers, natural_started)
    # Bank hysteresis: gen1 banked 650-900 gas at 10:00 with about 0 minerals and
    # 22-44 idle larvae, so gas workers return to minerals earlier than before.
    per = state['gas_per_extractor']
    if obs['vespene'] > 1500 and obs['minerals'] < 600:
        per = 0
    elif obs['vespene'] > 800 and obs['minerals'] < 400:
        per = min(per, 1)
    elif obs['vespene'] > 400 and obs['minerals'] < 300:
        per = min(per, 2)
    elif obs['vespene'] < 250 or obs['minerals'] > 900:
        per = 3
    if workers < 14:
        per = 0
    state['gas_per_extractor'] = per
    queens = len(obs['ix']['ready_halls'])
    queens = min(queens, 6)
    if len(obs['ix']['ready_halls']) >= 2:
        queens += 1
    if len(mining_bases(obs)) >= 3:
        queens += 1
    if enemy_count(state, 108, 150) >= 3 or state['enemy_air_value'] >= 600:
        queens += 2
    if state['rush']:
        queens += 1
    state['queen_target'] = max(1, min(10, queens))


def gas_target_for(obs, state, workers, natural_started):
    # Extractors follow the Drone count so gas income never outruns mineral income:
    # about 1 gas per 9-10 Drones until Hive, at most 10 extractors.
    now = state['now']
    mining = len(mining_bases(obs))
    gas = 0
    if natural_started and workers >= 15:
        gas = 1
    if workers >= 30 and now >= 200 and structure_count(obs, state, 97) > 0:
        gas = 2
    if workers >= 38 and structure_count(obs, state, 100) > 0:
        gas = 3
    if workers >= 44 and (structure_count(obs, state, 91) > 0 or structure_count(obs, state, 90) > 0):
        gas = 4
    if workers >= 54 and mining >= 3 and structure_count(obs, state, 91) > 0:
        gas = 6
    if workers >= 64 and mining >= 4:
        gas = 8
    if workers >= 70 and mining >= 4 and structure_count(obs, state, 101) > 0:
        gas = 10
    if state['rush']:
        gas = min(gas, 1 if now < 270 else 2)
    return gas


def army_floor_for_time(now, warren_ready):
    floor = 0
    if now >= 150:
        floor = 1
    if warren_ready:
        floor = 8
    table = [[240, 12], [300, 16], [360, 20], [420, 24], [480, 30], [540, 38], [600, 48], [660, 60], [720, 72]]
    for row in table:
        if now >= row[0]:
            floor = max(floor, row[1])
    return floor


def set_army_targets(obs, state):
    now = state['now']
    floor = army_floor_for_time(now, has_tech(obs, 97))
    # Time floors assume a normal economy; a damaged economy rebuilds Drones first.
    floor = min(floor, max(8, 1.0 * worker_count(obs, state)))
    if state['rush']:
        floor = max(floor, 20 if has_tech(obs, 97) else (3 if now >= 150 else 0))
    current = army_supply(obs, state)
    if state['threat']:
        floor = max(floor, current + 8)
    floor = max(floor, 0.9 * state['enemy_army_value'] / 50.0)
    room = 200 - worker_count(obs, state) - 2 * len(own_of(obs, 126))
    state['army_floor'] = max(0, min(floor, room))
    # Urgency comes only from an observed threat at home; a rush suspicion raises the
    # floor (army before drones) but never stops tech, gas or Drone replacement.
    state['urgent_army'] = bool(state['threat'] and state['threat']['value'] > 1.2 * home_defense_value(obs, state) and current < floor)
    shares = {'110': 1.0}
    if has_tech(obs, 91):
        shares = {'110': 0.45, '107': 0.40, '688': 0.15}
        mutas = enemy_count(state, 108, 150)
        broods = enemy_count(state, 114, 240) + enemy_count(state, 113, 240)
        air = state['enemy_air_value']
        if broods >= 2 or (enemy_type_seen(state, 102) and has_tech(obs, 92)):
            shares = {'110': 0.20, '107': 0.45, '688': 0.05, '112': 0.30}
        elif mutas >= 4 or air >= 0.3 * max(1, state['enemy_army_value']) and air >= 400:
            shares = {'110': 0.30, '107': 0.65, '688': 0.05}
        elif enemy_count(state, 109, 240) >= 2:
            shares = {'110': 0.50, '107': 0.30, '688': 0.20}
        elif enemy_count(state, 9, 180) >= 6:
            shares = {'110': 0.55, '107': 0.30, '688': 0.15}
        if '112' in shares and not has_tech(obs, 92):
            shares['107'] = shares['107'] + shares.pop('112')
    elif has_tech(obs, 97) and now >= 330:
        shares = {'110': 0.85, '688': 0.15}
    state['shares'] = shares


def track_larva_starvation(obs, state):
    starved = obs['minerals'] >= 500 and not own_of(obs, 151) and obs['supply_left'] >= 4 and obs['supply_cap'] < 200
    if starved and len(obs['ix']['ready_halls']) >= 3:
        if state['larva_starved_since'] is None:
            state['larva_starved_since'] = state['now']
    else:
        state['larva_starved_since'] = None


def home_defense_value(obs, state):
    threat = state['threat']
    if not threat:
        return 0
    rows = within([u for u in obs['own_units'] if u['unit_type'] in OWN_ARMY or u['unit_type'] in [126, 98, 99]], threat, 16)
    rows = [u for u in rows if u['build_progress'] >= 1]
    return army_value(rows) * upgrade_factor(obs)


# ---------------------------------------------------------------- supply and queens

def produce_supply(obs, state):
    out = []
    if not own_of(obs, 151) and not ready_of(obs, 86) and not ready_of(obs, 100) and not ready_of(obs, 101):
        return result(state, out)
    used = obs['supply_used']
    cap = obs['supply_cap']
    pending = count_units(obs, state, 106) - len(own_of(obs, 106))
    if cap + 8 * pending >= 200:
        return result(state, out)
    buffer = supply_buffer(obs, used)
    wanted = 0
    shortfall = used + buffer - (cap + 8 * pending)
    if shortfall > 0:
        wanted = 1 + int(shortfall // 10)
    wanted = min(wanted, 3, max(0, int((200 - cap - 8 * pending + 7) // 8)))
    cost = unit_cost(obs, 106)
    larvae = [l for l in own_of(obs, 151) if not is_busy(obs, l)]
    for step in range(wanted):
        if not larvae:
            break
        if not affordable(obs, cost):
            reserve(obs, cost[0], 0)
            break
        larva = larvae.pop(0)
        train(obs, state, out, larva, 106, cost)
    return result(state, out)


def supply_buffer(obs, used):
    # Free supply wanted ahead of production. gen1 was supply blocked 16-30 s by
    # 10:00; the buffer now also scales with larva producers (halls + injecting Queens).
    if used < 13:
        return 2
    if used < 30:
        base = 4
    elif used < 60:
        base = 8
    elif used < 100:
        base = 12
    elif used < 150:
        base = 16
    else:
        base = 20
    halls = len(obs['ix']['ready_halls'])
    queens = len(ready_of(obs, 126))
    return base + 2 * max(0, min(halls, queens) - 1) if used >= 30 else base


def train_queens(obs, state):
    out = []
    if not has_tech(obs, 89):
        return result(state, out)
    total = count_units(obs, state, 126)
    if total >= state['queen_target']:
        return result(state, out)
    if state['urgent_army'] and total >= len(obs['ix']['ready_halls']):
        return result(state, out)
    cost = unit_cost(obs, 126)
    covered = [int(k) for k in state['queen_of'].keys()]
    halls = [h for h in obs['ix']['ready_halls'] if not h['orders'] and not is_busy(obs, h)]
    lair_due = lair_due_now(obs, state)
    main = main_hall(obs)
    if lair_due and main is not None:
        halls = [h for h in halls if h['tag'] != main['tag']]
    halls.sort(key=lambda h: (h['tag'] in covered, h['tag']))
    for hall in halls:
        if total >= state['queen_target']:
            break
        if not affordable(obs, cost):
            if total < len(obs['ix']['ready_halls']):
                reserve(obs, cost[0], 0)
            break
        if train(obs, state, out, hall, 126, cost):
            total += 1
    return result(state, out)


def main_hall(obs):
    halls = obs['ix']['ready_halls']
    if not halls:
        return None
    hall = nearest(halls, own_main(obs))
    if dist2(hall, own_main(obs)) > 36:
        lairs = [h for h in halls if h['unit_type'] in LAIR_OR_HIVE]
        return lairs[0] if lairs else hall
    return hall


# ---------------------------------------------------------------- construction

def builder_candidates(obs, state):
    rows = []
    for drone in own_of(obs, 104):
        role = state['roles'].get(str(drone['tag']))
        if role in ['scout', 'builder', 'evac'] or is_busy(obs, drone):
            continue
        if drone['health'] < 0.6 * drone['health_max']:
            continue
        if any(has_order(drone, CREATION.get(str(t), -1)) for t in [86, 88, 89, 90, 91, 92, 94, 97, 98, 99]):
            continue
        rows.append(drone)
    return rows


def pick_builder(obs, state, loc):
    rows = builder_candidates(obs, state)
    if not rows:
        return None
    empty = [d for d in rows if not is_carrying(d)]
    return nearest(empty if empty else rows, loc)


def start_build(obs, state, out, key, typ, loc, placement, radius, site, premove):
    rec = state['builds'].get(key)
    cost = unit_cost(obs, typ)
    target_spec = unit_target(loc) if placement == 'geyser' else clamp_point(obs, loc['x'], loc['y'])
    if rec is not None:
        if rec['status'] != 'moving':
            return 'in_flight'
        worker = own_unit(obs, rec['worker'])
        if worker is None:
            return 'in_flight'
        if affordable(obs, cost):
            intent = {'kind': 'build', 'unit_type': typ, 'target': target_spec}
            if placement != 'geyser':
                intent['placement'] = placement
            if emit(obs, out, worker, intent):
                charge(obs, cost)
                rec.update(status='ordered', ordered_at=state['now'])
                return 'ordered'
        reserve(obs, cost[0], cost[1])
        if not worker['orders'] or dist2(worker, loc) > 9 and order_target_point(worker) is None:
            command(obs, state, out, worker, 'move', clamp_point(obs, loc['x'], loc['y']), 2.0)
        return 'moving'
    worker = pick_builder(obs, state, loc)
    if worker is None:
        return 'no_builder'
    existing = []
    family = TOWNHALLS if typ == 86 else [typ]
    for t in family:
        existing.extend([u['tag'] for u in own_of(obs, t)])
    record = {'type': typ, 'x': loc['x'], 'y': loc['y'], 'radius': radius, 'worker': worker['tag'],
              'existing': existing, 'at': state['now'], 'status': 'ordered', 'site': site}
    if affordable(obs, cost):
        intent = {'kind': 'build', 'unit_type': typ, 'target': target_spec}
        if placement != 'geyser':
            intent['placement'] = placement
        if emit(obs, out, worker, intent):
            charge(obs, cost)
            record['ordered_at'] = state['now']
            state['builds'][key] = record
            state['roles'][str(worker['tag'])] = 'builder'
            return 'ordered'
        return 'busy'
    if premove:
        income = 0.9 * max(1, len(own_of(obs, 104)) - 3)
        travel = distance(worker, loc) / 3.9
        if obs['ix']['budget']['m'] + income * travel >= cost[0] and obs['vespene'] >= cost[1]:
            if command(obs, state, out, worker, 'move', clamp_point(obs, loc['x'], loc['y']), 0):
                record['status'] = 'moving'
                state['builds'][key] = record
                state['roles'][str(worker['tag'])] = 'builder'
                reserve(obs, cost[0], cost[1])
                return 'moving'
    return 'unaffordable'


def tech_spot(obs, slot):
    main = main_hall(obs)
    base = main if main is not None else own_main(obs)
    patches = within(obs['ix']['minerals'], base, 12)
    mineral_center = centroid(patches, {'x': base['x'] + 1, 'y': base['y']})
    away_x = base['x'] - mineral_center['x']
    away_y = base['y'] - mineral_center['y']
    length = square_root(away_x * away_x + away_y * away_y)
    if length < 0.1:
        away_x = obs['map']['center']['x'] - base['x']
        away_y = obs['map']['center']['y'] - base['y']
        length = max(0.1, square_root(away_x * away_x + away_y * away_y))
    away_x = away_x / length
    away_y = away_y / length
    rotation = ANGLES[[0, 1, 7, 2, 6, 0, 1, 7][slot % 8]]
    radius = 7 if slot < 5 else 10
    rx = away_x * rotation[0] - away_y * rotation[1]
    ry = away_x * rotation[1] + away_y * rotation[0]
    return clamp_point(obs, base['x'] + rx * radius, base['y'] + ry * radius)


def ensure_tech_building(obs, state, out, typ, wanted, slot, key, reserve_when_due):
    if structure_count(obs, state, typ) >= wanted:
        return 'done'
    if key in state['builds']:
        return 'in_flight'
    outcome = start_build(obs, state, out, key, typ, tech_spot(obs, slot), 'near', 9, None, False)
    if outcome == 'unaffordable' and reserve_when_due:
        cost = unit_cost(obs, typ)
        reserve(obs, cost[0], cost[1])
    return outcome


def own_site_indices(obs, state):
    owned = []
    for index, site in enumerate(obs['map']['expansions']):
        if any(dist2(h, site) <= 36 for h in obs['ix']['halls']):
            owned.append(index)
    for rec in state['builds'].values():
        if rec['type'] == 86 and rec.get('site') is not None and rec['site'] not in owned:
            owned.append(rec['site'])
    return owned


def site_blocked(obs, state, index):
    site = obs['map']['expansions'][index]
    now = state['now']
    if dist2(site, enemy_start(obs)) <= 25:
        return True
    fail = state['site_fail'].get(str(index))
    if fail and now < fail[0]:
        return True
    for row in state['enemy_structs'].values():
        if (row[1] - site['x']) * (row[1] - site['x']) + (row[2] - site['y']) * (row[2] - site['y']) <= 225:
            return True
    for row in state['enemy_units'].values():
        if now - row[3] <= 20 and row[4] > 0 and (row[1] - site['x']) * (row[1] - site['x']) + (row[2] - site['y']) * (row[2] - site['y']) <= 400:
            return True
    return False


def next_expansion_site(obs, state):
    owned = own_site_indices(obs, state)
    natural = state['natural_index']
    if natural is not None and natural not in owned:
        return natural if not site_blocked(obs, state, natural) else None
    anchors = obs['ix']['halls'] if obs['ix']['halls'] else [own_main(obs)]
    foe = enemy_start(obs)
    best = None
    best_score = 0
    # Sites in our half first: gen1's forward halls at (68,42), (47,28) and (29,53)
    # were the first bases lost and pulled the army into fights on enemy terms.
    for pass_index in range(2):
        for index, site in enumerate(obs['map']['expansions']):
            if index in owned or site_blocked(obs, state, index):
                continue
            if pass_index == 0 and enemy_half(obs, site):
                continue
            near = min(distance(site, h) for h in anchors)
            score = near - 0.25 * distance(site, foe)
            if best is None or score < best_score:
                best = index
                best_score = score
        if best is not None:
            return best
    return best


def owned_site_economy(obs, state):
    # Per owned expansion site: mineral patches still standing near it. A site whose
    # hall is still building counts as a fresh 8-patch base, so a hall under
    # construction is never mistaken for missing capacity (the gen1 spam), and a
    # Lair/Hive morph keeps its site because the hall tag and position do not change.
    sites = []
    for index in own_site_indices(obs, state):
        site = obs['map']['expansions'][index]
        halls = [h for h in obs['ix']['halls'] if dist2(h, site) <= 36]
        ready = any(h['build_progress'] >= 1 for h in halls)
        patches = len(within(obs['ix']['minerals'], site, 10))
        if not ready:
            patches = max(patches, 8)
        sites.append({'index': index, 'ready': ready, 'patches': patches})
    mining = [s for s in sites if s['patches'] >= 4]
    slots = sum(min(16, 2 * s['patches']) for s in sites if s['patches'] >= 3)
    unfinished = [s for s in sites if not s['ready']]
    return {'owned': len(sites), 'mining': len(mining), 'slots': slots, 'unfinished': len(unfinished)}


def expansion_due(obs, state):
    now = state['now']
    workers = worker_count(obs, state)
    economy = owned_site_economy(obs, state)
    owned = economy['owned']
    if any(r['type'] == 86 and r.get('site') is not None for r in state['builds'].values()):
        return False
    if state['threat'] and state['threat']['value'] >= 200 and owned >= 2:
        return False
    if owned < 2:
        return structure_count(obs, state, 89) > 0 and workers >= 16 or now >= 150
    if state['rush'] and now < 360:
        return False
    supply = army_supply(obs, state)
    if owned < 3:
        return workers >= 26 and now >= 200 and supply >= 6 or now >= 330 and workers >= 22
    # From the 4th base on, one expansion hall at a time.
    if economy['unfinished'] > 0:
        return False
    mining = economy['mining']
    if mining < 4 and (workers >= 40 and supply >= 16 or now >= 540):
        return True
    if mining >= 6 or owned >= 9:
        return False
    gas_slots = 3 * len([g for g in obs['ix']['extractors'] if g['vespene_contents'] > 0])
    # Replacement/extra bases only when Drones are close to filling every mining slot,
    # or minerals are banking (a new hall then also adds larvae and creep).
    near_full = workers + 8 >= economy['slots'] + gas_slots and workers >= 44
    return near_full or obs['minerals'] >= 1000 and mining < 6


def manage_expansions(obs, state, out):
    pending = [k for k, r in state['builds'].items() if r['type'] == 86 and r.get('site') is not None]
    if pending:
        key = pending[0]
        rec = state['builds'][key]
        if rec['status'] == 'moving':
            start_build(obs, state, out, key, 86, obs['map']['expansions'][rec['site']], 'exact', 6, rec['site'], True)
        return
    if not expansion_due(obs, state):
        return
    index = next_expansion_site(obs, state)
    if index is None:
        return
    site = obs['map']['expansions'][index]
    fail = state['site_fail'].get(str(index), [0, 0])
    placement = 'exact' if fail[1] < 2 else 'near'
    outcome = start_build(obs, state, out, 'expand_' + str(index), 86, site, placement, 6, index, True)
    if outcome == 'unaffordable' and not state['urgent_army']:
        # Save for the Hatchery instead of letting larva spending consume every 50 minerals.
        reserve(obs, unit_cost(obs, 86)[0], 0)
    if 'expand_' + str(index) in state['builds']:
        state['builds']['expand_' + str(index)]['fails'] = fail[1]


def manage_extractors(obs, state, out):
    if extractor_total(obs, state) >= state['gas_target']:
        return
    if any(r['type'] == 88 for r in state['builds'].values()):
        return
    taken = obs['ix']['extractors']
    halls = sorted(obs['ix']['ready_halls'], key=lambda h: dist2(h, own_main(obs)))
    for hall in halls:
        if state['threat'] and dist2(hall, state['threat']) <= 400:
            continue
        geysers = [g for g in within(obs['ix']['geysers'], hall, 10)
                   if not any(dist2(g, x) <= 2 for x in taken)
                   and not any(dist2(g, e) <= 2 for e in obs['ix']['enemy_structures'])]
        geysers.sort(key=lambda g: (dist2(g, hall), g['tag']))
        if geysers:
            geyser = geysers[0]
            start_build(obs, state, out, 'gas_' + str(geyser['tag']), 88, geyser, 'geyser', 1.5, None, False)
            return


def static_defense_wanted(obs, state, base, typ, is_natural):
    now = state['now']
    if typ == 98:
        if not is_natural or now >= 720:
            return 0
        wanted = 1
        if state['rush']:
            wanted = 3
        elif state['threat'] and now < 420 and state['threat']['value'] >= 300:
            wanted = 2
        return wanted
    air_seen = (enemy_count(state, 108, 240) > 0 or enemy_type_seen(state, 92) or enemy_type_seen(state, 102)
                or enemy_count(state, 114, 240) > 0 or enemy_type_seen(state, 504) or enemy_count(state, 503, 240) > 0)
    if len(base['patches']) < 4:
        return 0
    if air_seen or now >= 470 and len(own_of(obs, 104)) >= 40 and len(mining_bases(obs)) >= 3:
        return 2 if enemy_count(state, 108, 240) >= 8 else 1
    return 0


def static_spot(obs, state, base, typ, index):
    if typ == 98:
        front = toward(obs, base, obs['map']['center'], 6, [0, 3, -3, 5, -5][index % 5])
        return front
    patches = within(obs['ix']['minerals'], base, 10)
    middle = centroid(patches, base)
    return toward(obs, base, middle, 4, [0, 2.5, -2.5][index % 3])


def manage_static_defense(obs, state, out):
    if not has_tech(obs, 89):
        return
    natural_index = state['natural_index']
    natural = obs['map']['expansions'][natural_index] if natural_index is not None else None
    natural_present = natural is not None and any(dist2(h, natural) <= 36 for h in obs['ix']['halls'])
    natural_present = natural_present or any(r['type'] == 86 and r.get('site') == natural_index for r in state['builds'].values())
    for base in obs['ix']['bases']:
        is_natural = natural is not None and dist2(base, natural) <= 36
        if state['rush'] and not natural_present and dist2(base, own_main(obs)) <= 36:
            is_natural = True
        for typ in [98, 99]:
            wanted = static_defense_wanted(obs, state, base, typ, is_natural)
            if wanted <= 0:
                continue
            existing = len(within(own_of(obs, typ), base, 12))
            inflight = len([r for k, r in state['builds'].items() if r['type'] == typ and dist2(r, base) <= 144])
            if existing + inflight >= wanted:
                continue
            key = 'static_' + str(typ) + '_' + str(base['tag']) + '_' + str(existing)
            loc = static_spot(obs, state, base, typ, existing)
            outcome = start_build(obs, state, out, key, typ, loc, 'near', 8, None, False)
            if outcome == 'unaffordable' and (typ == 98 and state['rush'] or typ == 99 and enemy_count(state, 108, 120) > 0):
                cost = unit_cost(obs, typ)
                reserve(obs, cost[0], 0)
            return


def lair_due_now(obs, state):
    if structure_count(obs, state, 100) > 0 or not has_tech(obs, 97):
        return False
    if state['rush'] and state['now'] < 330:
        return False
    if state['threat'] and state['threat']['value'] >= 200:
        return False
    workers = worker_count(obs, state)
    return workers >= 28 and count_units(obs, state, 126) >= 2 and count_units(obs, state, 110) >= 4 or state['now'] >= 360 and workers >= 24


def morph_townhall(obs, state, out, typ):
    if typ == 100:
        hall = main_hall(obs)
        if hall is None or hall['unit_type'] != 86:
            candidates = [h for h in ready_of(obs, 86) if not h['orders']]
            hall = candidates[0] if candidates else None
    else:
        lairs = [h for h in ready_of(obs, 100) if not h['orders']]
        hall = lairs[0] if lairs else None
    if hall is None or hall['orders'] or is_busy(obs, hall):
        return False
    cost = morph_cost(obs, typ)
    if not affordable(obs, cost):
        reserve(obs, cost[0], cost[1])
        return False
    return train(obs, state, out, hall, typ, cost)


def spire_wanted(obs, state):
    if not has_tech(obs, 100):
        return False
    air_threat = (enemy_count(state, 114, 300) > 0 or enemy_type_seen(state, 102) or enemy_count(state, 113, 300) > 0
                  or enemy_count(state, 112, 300) >= 3 or enemy_count(state, 108, 300) >= 6)
    return air_threat or (has_tech(obs, 101) and state['now'] >= 960)


def build_structures(obs, state):
    out = []
    now = state['now']
    workers = worker_count(obs, state)
    manage_static_defense(obs, state, out)
    if structure_count(obs, state, 89) == 0:
        if workers >= 14 or (now >= 70 and workers >= 13) or now >= 100:
            ensure_tech_building(obs, state, out, 89, 1, 0, 'pool', True)
        return result(state, out)
    if has_tech(obs, 89) and (workers >= 18 or state['rush'] or now >= 165):
        ensure_tech_building(obs, state, out, 97, 1, 1, 'warren', True)
    if extractor_total(obs, state) == 0 or not state['urgent_army']:
        manage_extractors(obs, state, out)
    manage_expansions(obs, state, out)
    if state['urgent_army'] and now >= 150:
        return result(state, out)
    if lair_due_now(obs, state):
        morph_townhall(obs, state, out, 100)
    if structure_count(obs, state, 100) > 0 and (workers >= 34 or now >= 390 and workers >= 28):
        ensure_tech_building(obs, state, out, 90, 1, 2, 'evo_1', False)
        if workers >= 38 or now >= 450 and workers >= 34:
            ensure_tech_building(obs, state, out, 90, 2, 3, 'evo_2', False)
    if has_tech(obs, 100):
        ensure_tech_building(obs, state, out, 91, 1, 4, 'hydra_den', True)
    pit_ready = (has_tech(obs, 91) and (workers >= 56 or now >= 600 and workers >= 46) and len(mining_bases(obs)) >= 3
                 and (59 in obs['upgrades'] or now >= 660))
    if pit_ready and has_tech(obs, 100):
        ensure_tech_building(obs, state, out, 94, 1, 5, 'pit', True)
    if has_tech(obs, 94) and count_units(obs, state, 101) == 0:
        morph_townhall(obs, state, out, 101)
    if spire_wanted(obs, state):
        ensure_tech_building(obs, state, out, 92, 1, 6, 'spire', True)
    started = state['larva_starved_since']
    if started is not None and now - started >= 25 and len(obs['ix']['halls']) < 10 and 'macro_hatch' not in state['builds']:
        outcome = start_build(obs, state, out, 'macro_hatch', 86, tech_spot(obs, 7), 'near', 9, None, False)
        if outcome == 'ordered':
            state['larva_starved_since'] = None
    return result(state, out)


# ---------------------------------------------------------------- research

def research_in_progress(obs, state, upgrade):
    ability = RESEARCH_ABILITY.get(str(upgrade), -1)
    for typ in [97, 90, 91, 86, 100, 101, 92, 102]:
        for u in own_of(obs, typ):
            if has_order(u, ability):
                return True
    return any(r['kind'] == 'research' and r['type'] == upgrade and r['live'] for r in state['recent'])


def upgrade_allowed(obs, state, upgrade):
    now = state['now']
    if upgrade == 62:
        return now >= 420 and len(obs['ix']['ready_halls']) >= 3
    if upgrade in [68, 69]:
        return count_units(obs, state, 112) >= 5
    workers = worker_count(obs, state)
    if upgrade in [134, 135]:
        return count_units(obs, state, 107) >= 4 or now >= 480 and workers >= 36
    if upgrade in [60, 57, 61, 58]:
        # Level 2+ only once the economy can pay for army and upgrades together.
        return workers >= 40 or now >= 900
    if upgrade == 56:
        return workers >= 32 or now >= 720
    return True


def research_upgrades(obs, state):
    out = []
    if state['urgent_army'] or state['rush'] and state['now'] < 330:
        return result(state, out)
    army_ok = army_supply(obs, state) >= 0.8 * state['army_floor']
    for row in UPGRADES:
        upgrade = row[0]
        if upgrade in obs['upgrades'] or research_in_progress(obs, state, upgrade):
            continue
        if row[4] and row[4] not in obs['upgrades']:
            continue
        if row[5] and not has_tech(obs, row[5][0]):
            continue
        if not upgrade_allowed(obs, state, upgrade):
            continue
        producers = []
        for typ in row[1]:
            producers.extend([u for u in ready_of(obs, typ) if not u['orders'] and not is_busy(obs, u)])
        if upgrade == 62:
            main = main_hall(obs)
            producers = [p for p in producers if main is None or p['tag'] != main['tag']]
        if not producers:
            continue
        producer = producers[0]
        cost = [row[2], row[3], 0]
        if affordable(obs, cost):
            if emit(obs, out, producer, {'kind': 'research', 'upgrade_id': upgrade}):
                charge(obs, cost)
                state['recent'].append({'kind': 'research', 'tag': producer['tag'], 'source': producer['unit_type'],
                                        'type': upgrade, 'at': state['now'], 'live': True})
        elif army_ok and upgrade in [2, 59, 56, 60, 57, 61, 58, 134, 135]:
            reserve(obs, cost[0], cost[1])
            break
    return result(state, out)


# ---------------------------------------------------------------- larva production and morphs

def army_type_supply(obs, state, typ):
    if typ == 688:
        return 3 * (len(own_of(obs, 688)) + len(own_of(obs, 687)) + sdk_pending(obs, 688))
    if typ == 105:
        return 0.5 * count_units(obs, state, 105)
    return SUPPLY.get(str(typ), 2) * count_units(obs, state, typ)


def choose_army_unit(obs, state):
    shares = state['shares']
    budget = obs['ix']['budget']
    if not has_tech(obs, 97):
        return 105 if has_tech(obs, 89) else None
    current = {}
    total = 0
    for key in shares:
        current[key] = army_type_supply(obs, state, int(key))
        total += current[key]
    total = total + 2
    best = None
    best_gap = -9999
    for key in shares:
        typ = int(key)
        if typ == 688:
            continue
        if typ == 107 and not has_tech(obs, 91):
            continue
        if typ == 112 and not has_tech(obs, 92):
            continue
        gap = (shares[key] * total - current[key]) / max(0.05, shares[key])
        if key == '110' and '688' in shares:
            gap = gap + (shares['688'] * total - current['688']) / max(0.05, shares['110'])
        if gap > best_gap:
            best = typ
            best_gap = gap
    if best is None:
        best = 110
    cost = unit_cost(obs, best)
    if budget['g'] < cost[1] and budget['m'] >= 300:
        if best != 110 and budget['g'] >= 25:
            return 110
        return 105
    return best


def wants_scout_lings(obs, state):
    now = state['now']
    if not has_tech(obs, 89):
        return False
    lings = count_units(obs, state, 105)
    if now < 260 and lings < (6 if state['rush'] else 4):
        return True
    if now >= 360 and len(state['scout']['patrol']) < 2 and lings == 0 and now - state['scout']['last_ling_scout'] >= 45:
        return True
    return False


def produce_from_larva(obs, state):
    out = []
    morph_overseers(obs, state, out)
    morph_ravagers(obs, state, out)
    larvae = [l for l in own_of(obs, 151) if not is_busy(obs, l)]
    if not larvae:
        return result(state, out)
    workers = worker_count(obs, state)
    army = army_supply(obs, state)
    drones_made = 0
    for larva in larvae:
        typ = choose_larva_product(obs, state, workers, army, drones_made)
        if typ is None:
            break
        cost = unit_cost(obs, typ)
        if typ == 105 and wants_scout_lings(obs, state) and state['now'] >= 360:
            state['scout']['last_ling_scout'] = state['now']
        if not affordable(obs, cost):
            if typ != 104 and obs['ix']['budget']['m'] >= 400 and obs['ix']['budget']['g'] < cost[1]:
                typ = 105
                cost = unit_cost(obs, 105)
                if not affordable(obs, cost):
                    break
            else:
                break
        if not train(obs, state, out, larva, typ, cost):
            break
        if typ == 104:
            workers += 1
            drones_made += 1
        else:
            army += cost[2]
    return result(state, out)


def choose_larva_product(obs, state, workers, army, drones_made):
    now = state['now']
    if obs['ix']['budget']['s'] < 1:
        return None
    want_drone = workers < state['worker_target']
    if not has_tech(obs, 89):
        return 104 if want_drone else None
    if wants_scout_lings(obs, state) and not state['urgent_army']:
        return 105
    floor = state['army_floor']
    if want_drone and workers < 20 and now >= 240 and not state['threat'] and army >= 6:
        # Economic recovery after a disrupted opening: Drones before army floors.
        return 104
    if state['urgent_army']:
        if workers < 12 and want_drone:
            return 104
        return choose_army_unit(obs, state)
    if army < floor:
        return choose_army_unit(obs, state)
    if want_drone:
        return 104
    if obs['supply_used'] < 199:
        return choose_army_unit(obs, state)
    return None


def morph_ravagers(obs, state, out):
    shares = state['shares']
    if '688' not in shares or not has_tech(obs, 97):
        return
    if count_units(obs, state, 688) + len(own_of(obs, 687)) >= 10:
        return
    total = 2 + sum(army_type_supply(obs, state, int(key)) for key in shares)
    if army_type_supply(obs, state, 688) >= shares['688'] * total:
        return
    rally = rally_point(obs, state)
    roaches = [r for r in own_of(obs, 110) if not is_busy(obs, r) and health_fraction(r) >= 0.8
               and state['roles'].get(str(r['tag'])) not in ['scout', 'patrol']
               and not within(obs['ix']['enemy_combat'], r, 12)]
    if not roaches:
        return
    roach = nearest(roaches, rally)
    cost = morph_cost(obs, 688)
    if obs['ix']['budget']['s'] < 1:
        return
    train(obs, state, out, roach, 688, cost)


def morph_overseers(obs, state, out):
    if not has_tech(obs, 100):
        return
    wanted = 0
    supply = army_supply(obs, state)
    if supply >= 16:
        wanted = 1
    detection = enemy_type_seen(state, 504) or enemy_count(state, 503, 300) > 0 or enemy_count(state, 502, 300) > 0 or enemy_type_seen(state, 127) or enemy_type_seen(state, 118)
    if supply >= 50 or detection:
        wanted = 2
    if detection and supply >= 60:
        wanted = 3
    have = count_units(obs, state, 129) + len(own_of(obs, 128))
    if have >= wanted:
        return
    posted = [int(k) for k, v in state['ov_post'].items() if v == 0]
    candidates = [o for o in ready_of(obs, 106) if not is_busy(obs, o) and o['tag'] not in posted
                  and health_fraction(o) >= 0.7 and not within(obs['ix']['enemy_combat'], o, 12)]
    if not candidates:
        return
    overlord = nearest(candidates, rally_point(obs, state))
    train(obs, state, out, overlord, 129, morph_cost(obs, 129))


# ---------------------------------------------------------------- workers

def manage_workers(obs, state):
    out = []
    ix = obs['ix']
    bases = [b for b in ix['bases'] if b['patches']]
    drones = [d for d in own_of(obs, 104) if not is_busy(obs, d)
              and state['roles'].get(str(d['tag'])) not in ['builder', 'scout']]
    evacuate_workers(obs, state, out, drones, bases)
    if not bases:
        return result(state, out)
    loads = {}
    for d in own_of(obs, 104):
        tag = order_target_tag(d)
        if tag is not None:
            loads[tag] = loads.get(tag, 0) + 1
    patch_base = {}
    for index, b in enumerate(bases):
        for p in b['patches']:
            patch_base[p['tag']] = index
    deficits = [b['ideal'] - b['assigned'] for b in bases]
    halls_ready = ix['ready_halls']
    extractors = [g for g in ix['extractors'] if g['build_progress'] >= 1 and g['vespene_contents'] > 0
                  and any(dist2(g, h) <= 144 for h in halls_ready)]
    free = [d for d in drones if state['roles'].get(str(d['tag'])) != 'evac' and not is_busy(obs, d)]
    # idle or misdirected drones
    for d in free:
        if d['orders']:
            continue
        if is_busy(obs, d):
            continue
        base_index = pick_base_for_worker(bases, deficits, d)
        patch = pick_patch(bases[base_index], loads)
        if patch is not None and emit(obs, out, d, {'kind': 'gather', 'target': unit_target(patch)}):
            loads[patch['tag']] = loads.get(patch['tag'], 0) + 1
            deficits[base_index] -= 1
    balance_gas(obs, state, out, free, extractors, bases, patch_base, loads, deficits)
    balance_bases(obs, state, out, free, bases, patch_base, loads, deficits)
    return result(state, out)


def pick_base_for_worker(bases, deficits, drone):
    best = 0
    best_score = None
    for index, b in enumerate(bases):
        score = dist2(b, drone) - (40000 if deficits[index] > 0 else 0)
        if best_score is None or score < best_score:
            best = index
            best_score = score
    return best


def pick_patch(base, loads):
    patches = sorted(base['patches'], key=lambda p: (loads.get(p['tag'], 0), dist2(p, base), p['tag']))
    return patches[0] if patches else None


def balance_gas(obs, state, out, free, extractors, bases, patch_base, loads, deficits):
    now = state['now']
    per = state['gas_per_extractor']
    for gas in extractors:
        key = str(gas['tag'])
        if now - state['gas_sent'].get(key, -99) < 2.5:
            continue
        assigned = gas['assigned_harvesters']
        if assigned < per:
            candidates = [d for d in free if not is_busy(obs, d) and not is_carrying(d)
                          and patch_base.get(order_target_tag(d)) is not None and dist2(d, gas) <= 400]
            drone = nearest(candidates, gas)
            if drone is not None and emit(obs, out, drone, {'kind': 'gather', 'target': unit_target(gas)}):
                state['gas_sent'][key] = now
        elif assigned > per:
            candidates = [d for d in free if not is_busy(obs, d) and order_target_tag(d) == gas['tag'] and not is_carrying(d)]
            drone = nearest(candidates, gas)
            if drone is not None and bases:
                base_index = pick_base_for_worker(bases, deficits, drone)
                patch = pick_patch(bases[base_index], loads)
                if patch is not None and emit(obs, out, drone, {'kind': 'gather', 'target': unit_target(patch)}):
                    state['gas_sent'][key] = now
                    deficits[base_index] -= 1


def balance_bases(obs, state, out, free, bases, patch_base, loads, deficits):
    if len(bases) < 2 or state['ticks'] % 4 != 0:
        return
    moved = 0
    for index, b in enumerate(bases):
        surplus = b['assigned'] - b['ideal']
        if surplus <= 1:
            continue
        targets = [i for i in range(len(bases)) if deficits[i] >= 2 and i != index]
        if not targets:
            return
        miners = [d for d in free if not is_busy(obs, d) and not is_carrying(d) and patch_base.get(order_target_tag(d)) == index]
        for d in miners[:min(surplus - 1, 4)]:
            if not targets:
                break
            target_index = min(targets, key=lambda i: dist2(bases[i], b))
            patch = pick_patch(bases[target_index], loads)
            if patch is not None and emit(obs, out, d, {'kind': 'gather', 'target': unit_target(patch)}):
                loads[patch['tag']] = loads.get(patch['tag'], 0) + 1
                deficits[target_index] -= 1
                moved += 1
                if deficits[target_index] < 2:
                    targets = [i for i in targets if i != target_index]
        if moved >= 6:
            return


def evacuate_workers(obs, state, out, drones, bases):
    threat = state['threat']
    now = state['now']
    for d in drones:
        key = str(d['tag'])
        if state['roles'].get(key) == 'evac' and (threat is None or now - state['evac'].get(key, now) >= 20):
            state['roles'].pop(key, None)
            state['evac'].pop(key, None)
    if threat is None or threat['value'] < 150 or len(bases) < 2:
        return
    defenders = home_defense_value(obs, state)
    if threat['value'] <= 1.3 * defenders + 100:
        return
    safe_bases = sorted(bases, key=lambda b: -dist2(b, threat))
    refuge = safe_bases[0]
    if dist2(refuge, threat) <= 900:
        return
    danger = [e for e in obs['ix']['enemy_combat'] if hits_ground(e['unit_type']) and dist2(e, threat) <= 400]
    for d in drones:
        if is_busy(obs, d) or state['roles'].get(str(d['tag'])) == 'evac':
            continue
        if not within(danger, d, 9):
            continue
        if emit(obs, out, d, {'kind': 'move', 'target': clamp_point(obs, refuge['x'], refuge['y'])}):
            state['roles'][str(d['tag'])] = 'evac'
            state['evac'][str(d['tag'])] = now


# ---------------------------------------------------------------- queens and creep

def assign_injectors(obs, state):
    halls = sorted(obs['ix']['ready_halls'], key=lambda h: h['tag'])
    queens = ready_of(obs, 126)
    taken = [v for v in state['queen_of'].values()]
    for hall in halls:
        if str(hall['tag']) in state['queen_of']:
            continue
        free = [q for q in queens if q['tag'] not in taken]
        queen = nearest(free, hall)
        if queen is not None:
            state['queen_of'][str(hall['tag'])] = queen['tag']
            taken.append(queen['tag'])


def queen_actions(obs, state):
    out = []
    assign_injectors(obs, state)
    hall_of = {}
    for hall_key, queen_tag in state['queen_of'].items():
        hall_of[queen_tag] = int(hall_key)
    now = state['now']
    defense = defense_point(obs, state)
    for queen in ready_of(obs, 126):
        if is_busy(obs, queen):
            continue
        enemies = [e for e in within(obs['ix']['enemy_combat'], queen, 11) if can_attack(126, e) or hits_ground(e['unit_type'])]
        if health_fraction(queen) < 0.3 and enemies:
            home = nearest(obs['ix']['ready_halls'], queen)
            if home is not None and command(obs, state, out, queen, 'move', toward(obs, home, nearest(enemies, queen), -3, 0), 1.0):
                continue
        if queen['energy'] >= 50 and try_transfuse(obs, state, out, queen):
            continue
        hall = own_unit(obs, hall_of.get(queen['tag']))
        near_home = any(dist2(queen, h) <= 625 for h in obs['ix']['halls'])
        targets = [e for e in within(obs['ix']['enemy_combat'], queen, 9) if can_attack(126, e) and e['unit_type'] not in NO_TARGET]
        targets.extend([e for e in within(obs['ix']['enemy_workers'], queen, 6)])
        if targets and near_home:
            best = min(targets, key=lambda e: (e['health'] + e['shield'], dist2(e, queen)))
            command(obs, state, out, queen, 'attack', unit_target(best), 0.8)
            continue
        threat = state['threat']
        if threat and hall is None and dist2(queen, threat) <= 900:
            command(obs, state, out, queen, 'attack', clamp_point(obs, threat['x'], threat['y']), 1.5)
            continue
        if hall is not None:
            if try_inject(obs, state, out, queen, hall):
                continue
            if queen['energy'] >= 75 and not threat and try_queen_tumor(obs, state, out, queen, hall):
                continue
            if dist2(queen, hall) > 49 and not queen['orders']:
                command(obs, state, out, queen, 'move', toward(obs, hall, defense, 3, 0), 3.0)
            continue
        if queen['energy'] >= 25 and not threat and try_queen_tumor(obs, state, out, queen, nearest(obs['ix']['ready_halls'], queen)):
            continue
        if not queen['orders'] and dist2(queen, defense) > 36:
            command(obs, state, out, queen, 'move', defense, 3.0)
    spread_tumors(obs, state, out)
    return result(state, out)


def try_inject(obs, state, out, queen, hall):
    now = state['now']
    if INJECT_BUFF in hall['buff_ids'] or now - state['inject_at'].get(str(hall['tag']), -99) < 4:
        return False
    if queen['energy'] < 25:
        return False
    if dist2(queen, hall) > 25:
        return command(obs, state, out, queen, 'move', toward(obs, hall, queen, 2.5, 0), 2.0)
    if cast(obs, state, out, queen, ABILITY_INJECT, unit_target(hall)):
        state['inject_at'][str(hall['tag'])] = now
        return True
    return False


def try_transfuse(obs, state, out, queen):
    now = state['now']
    if now - state['cast_at'].get(str(queen['tag']), -99) < 1.5:
        return False
    candidates = []
    for u in within(obs['own_units'], queen, 8):
        if u['tag'] == queen['tag'] or u['is_flying'] or u['build_progress'] < 1:
            continue
        if u['unit_type'] not in [110, 107, 688, 126, 98, 99, 105]:
            continue
        missing = u['health_max'] - u['health']
        if health_fraction(u) < 0.45 and missing >= 60:
            candidates.append(u)
    if not candidates:
        return False
    candidates.sort(key=lambda u: (u['unit_type'] not in [126, 688, 107], health_fraction(u), u['tag']))
    if cast(obs, state, out, queen, ABILITY_TRANSFUSE, unit_target(candidates[0])):
        state['cast_at'][str(queen['tag'])] = now
        return True
    return False


def try_queen_tumor(obs, state, out, queen, hall):
    if hall is None or state['now'] - state['cast_at'].get(str(queen['tag']), -99) < 12:
        return False
    tumors = own_of(obs, 87) + own_of(obs, 137) + own_of(obs, 138)
    goal = rally_point(obs, state)
    lateral = [0, 4, -4, 6, -6][state['ticks'] % 5]
    spot = toward(obs, hall, goal, 7, lateral)
    if any(dist2(t, spot) <= 16 for t in tumors) or any(u['is_structure'] and dist2(u, spot) <= 9 for u in obs['own_units']):
        spot = toward(obs, hall, goal, 5, -lateral + 2)
    if dist2(queen, spot) > 100:
        return False
    if cast(obs, state, out, queen, ABILITY_TUMOR_QUEEN, spot):
        state['cast_at'][str(queen['tag'])] = state['now']
        return True
    return False


def spread_tumors(obs, state, out):
    goal = obs['map']['center']
    halls = obs['ix']['halls']
    if not halls:
        return
    for tumor in own_of(obs, 137) + own_of(obs, 138):
        key = str(tumor['tag'])
        if key in state['tumor_done'] or tumor['build_progress'] < 1 or is_busy(obs, tumor):
            continue
        home = nearest(halls, tumor)
        if dist2(home, tumor) > 2500 or state['threat'] and dist2(tumor, state['threat']) <= 225:
            state['tumor_done'][key] = True
            continue
        lateral = [0, 3, -3][tumor['tag'] % 3]
        spot = toward(obs, tumor, goal, 8, lateral)
        if cast(obs, state, out, tumor, ABILITY_TUMOR_SPREAD, spot):
            state['tumor_done'][key] = True


# ---------------------------------------------------------------- overlords, overseers and scouting

def overlord_posts(obs, state):
    expansions = obs['map']['expansions']
    start = own_main(obs)
    middle = obs['map']['center']
    posts = []
    enemy_natural = state['enemy_natural_index']
    if enemy_natural is not None:
        site = expansions[enemy_natural]
        # Arrives at about 146 s; stays until the enemy natural has been read (or 200 s).
        if state['now'] < 200 and not (state['enemy_natural_checked'] and state['now'] >= 170):
            posts.append(toward(obs, site, start, 7, 0))
        else:
            posts.append(toward(obs, site, start, 30, 0))
    else:
        posts.append(toward(obs, enemy_start(obs), start, 30, 0))
    natural = state['natural_index']
    if natural is not None:
        posts.append(toward(obs, expansions[natural], middle, 15, 0))
    ordered = sorted(range(len(expansions)), key=lambda i: dist2(expansions[i], start))
    for index in ordered:
        site = expansions[index]
        if dist2(site, start) < 4 or index == natural:
            continue
        if enemy_half(obs, site):
            continue
        posts.append(toward(obs, site, middle, 4, 0))
    posts.append(toward(obs, middle, start, 6, 0))
    if 62 in obs['upgrades'] and state['now'] >= 480:
        for index in ordered:
            site = expansions[index]
            if enemy_half(obs, site) and dist2(site, enemy_start(obs)) > 400:
                posts.append(toward(obs, site, middle, 8, 0))
    return posts


def overlord_actions(obs, state):
    out = []
    posts = overlord_posts(obs, state)
    now = state['now']
    overlords = [o for o in ready_of(obs, 106) if not is_busy(obs, o)]
    used = {}
    for key, index in list(state['ov_post'].items()):
        if index >= len(posts) or str(index) in state['post_backoff'] or index in used:
            state['ov_post'].pop(key)
        else:
            used[index] = int(key)
    for o in overlords:
        danger = [e for e in obs['ix']['enemy_combat'] if hits_air(e['unit_type']) and dist2(e, o) <= 121]
        if danger or (health_fraction(o) < 0.9 and str(o['tag']) in state['ov_post'] and within(obs['ix']['enemy_combat'], o, 14)):
            index = state['ov_post'].get(str(o['tag']))
            if index is not None:
                state['post_backoff'][str(index)] = now + (40 if index == 0 else 75)
                state['ov_post'].pop(str(o['tag']))
                used.pop(index, None)
            home = nearest(obs['ix']['halls'], o) if obs['ix']['halls'] else own_main(obs)
            command(obs, state, out, o, 'move', toward(obs, home, obs['map']['center'], -4, 0), 1.0)
    free = [o for o in overlords if str(o['tag']) not in state['ov_post'] and not is_busy(obs, o)]
    for index in range(len(posts)):
        if index in used or str(index) in state['post_backoff'] or not free:
            continue
        o = nearest(free, posts[index])
        state['ov_post'][str(o['tag'])] = index
        used[index] = o['tag']
        free = [f for f in free if f['tag'] != o['tag']]
    for o in overlords:
        index = state['ov_post'].get(str(o['tag']))
        if index is None or is_busy(obs, o):
            continue
        spot = posts[index]
        if dist2(o, spot) > 4:
            command(obs, state, out, o, 'move', spot, 3.0)
    overseer_actions(obs, state, out)
    ling_scouting(obs, state, out)
    return result(state, out)


def overseer_actions(obs, state, out):
    overseers = [o for o in ready_of(obs, 129) if not is_busy(obs, o)]
    if not overseers:
        return
    units = army_units(obs, state)
    anchor = army_anchor(obs, state, units)
    rally = rally_point(obs, state)
    home = defense_point(obs, state)
    overseers.sort(key=lambda o: o['tag'])
    for index, o in enumerate(overseers):
        danger = [e for e in obs['ix']['enemy_combat'] if hits_air(e['unit_type']) and dist2(e, o) <= 100]
        if index == 1 and len(overseers) >= 2 and state['army']['mode'] in ['attack', 'retreat']:
            goal = home
        else:
            goal = toward(obs, anchor, rally, 3, 0) if units else rally
        if danger:
            closest = nearest(danger, o)
            goal = toward(obs, o, closest, -6, 0)
            command(obs, state, out, o, 'move', goal, 0.7)
            continue
        if dist2(o, goal) > 9:
            command(obs, state, out, o, 'move', goal, 1.5)


def ling_scouting(obs, state, out):
    now = state['now']
    scout = state['scout']
    lings = [l for l in own_of(obs, 105) if not is_busy(obs, l)]
    expansions = obs['map']['expansions']
    if scout['ling'] is None and now < 330 and lings and scout['ling_index'] == 0:
        ling = lings[0]
        scout['ling'] = ling['tag']
        state['roles'][str(ling['tag'])] = 'scout'
        scout['ling_index'] = 1
    ling = own_unit(obs, scout['ling'])
    if ling is not None and not is_busy(obs, ling):
        enemy_nat = state['enemy_natural_index']
        nat_site = expansions[enemy_nat] if enemy_nat is not None else enemy_start(obs)
        route = [toward(obs, nat_site, own_main(obs), 3, 0), toward(obs, enemy_start(obs), nat_site, 14, 0),
                 toward(obs, nat_site, own_main(obs), 32, 0)]
        step = min(scout['ling_index'] - 1, len(route) - 1)
        danger = [e for e in obs['ix']['enemy_combat'] if hits_ground(e['unit_type']) and dist2(e, ling) <= 36]
        if danger and step < len(route) - 1:
            scout['ling_index'] = len(route)
            step = len(route) - 1
        goal = route[step]
        if dist2(ling, goal) <= 9 and step < len(route) - 1:
            scout['ling_index'] += 1
            goal = route[step + 1]
        if now >= 400:
            scout['ling'] = None
            state['roles'].pop(str(ling['tag']), None)
        else:
            command(obs, state, out, ling, 'move', goal, 1.5)
    if now < 360:
        return
    patrol = scout['patrol']
    if len(patrol) < 2:
        spare = [l for l in lings if state['roles'].get(str(l['tag'])) is None and l['tag'] not in patrol]
        spare.sort(key=lambda l: dist2(l, own_main(obs)))
        for l in spare[:2 - len(patrol)]:
            patrol.append(l['tag'])
            state['roles'][str(l['tag'])] = 'patrol'
    own_sites = own_site_indices(obs, state)
    for slot, tag in enumerate(list(patrol)):
        unit = own_unit(obs, tag)
        if unit is None or is_busy(obs, unit):
            continue
        candidates = [i for i in range(len(expansions)) if i not in own_sites]
        if not candidates:
            continue
        candidates.sort(key=lambda i: (state['site_seen'].get(str(i), -999), (i + slot) % 2, i))
        goal_index = candidates[slot % len(candidates)] if len(candidates) > slot else candidates[0]
        goal = expansions[goal_index]
        danger = [e for e in obs['ix']['enemy_combat'] if hits_ground(e['unit_type']) and dist2(e, unit) <= 49]
        if danger:
            away = toward(obs, unit, nearest(danger, unit), -8, 0)
            command(obs, state, out, unit, 'move', away, 1.0)
            continue
        command(obs, state, out, unit, 'move', clamp_point(obs, goal['x'], goal['y']), 2.0)


# ---------------------------------------------------------------- army strategy (mode machine)

def ready_army_supply(units):
    return sum(SUPPLY.get(str(u['unit_type']), 2) for u in units)


def army_anchor(obs, state, units):
    # A real unit position near the robust centre, so the regroup point is pathable.
    if not units:
        return rally_point(obs, state)
    ground = [u for u in units if not u['is_flying']] or units
    middle = median_point(ground, rally_point(obs, state))
    unit = nearest(ground, middle)
    return {'x': unit['x'], 'y': unit['y']}


def main_group(units, anchor):
    return [u for u in units if dist2(u, anchor) <= 324]


def set_mode(state, mode, reason):
    army = state['army']
    if army['mode'] != mode:
        army['mode'] = mode
        army['since'] = state['now']
        army['bad_since'] = None
        # Launch wait timers belong to one continuous gather period.
        army['launch_wait_since'] = None
        army['gate_since'] = None
    army['reason'] = reason


def attack_threshold(now):
    # Army supply needed for a non-maxed launch. A mid-game push at 60-76 supply
    # keeps the army in the enemy half instead of idling until 200/200.
    if now < 600:
        return 56
    if now < 1200:
        return 76
    if now < 1800:
        return 70
    return 60


EGG_WAIT_SECONDS = 25
GATE_WAIT_SECONDS = 75
GATE_RATIO = 0.75


def ready_army_supply_total(obs):
    total = 0
    for typ in OWN_ARMY:
        total += len(own_of(obs, typ)) * SUPPLY.get(str(typ), 2)
    return total


def pending_army_supply(obs, state):
    # Army supply in eggs and Ravager cocoons: army_supply() counts ready plus pending.
    return max(0, army_supply(obs, state) - ready_army_supply_total(obs))


def army_hatched(obs, state, supply):
    return pending_army_supply(obs, state) <= max(6, 0.2 * supply)


def maxed_trigger(obs, state, supply, value):
    # Maxed launch, gated by the kill-adjusted enemy memory. Zerg-2 game 06 relaunched at
    # 13:50 with 58 supply into an army of about 6400 seen 35 s earlier. A gated maxed army
    # waits at the rally (home threats still become defend -> counter-attack); the gate
    # opens after GATE_WAIT_SECONDS, or at once when a full bank makes remaxing free.
    army = state['army']
    now = state['now']
    if value >= GATE_RATIO * state['enemy_army_known']:
        army['gate_since'] = None
        return 'maxed_supply'
    if obs['supply_used'] >= 196 and obs['minerals'] >= 1500:
        army['gate_since'] = None
        return 'maxed_supply_bank'
    if army['gate_since'] is None:
        army['gate_since'] = now
    if now - army['gate_since'] >= GATE_WAIT_SECONDS:
        return 'maxed_supply_gate_timeout'
    return False


def launch_trigger(obs, state, supply, value):
    now = state['now']
    army = state['army']
    if obs['supply_used'] >= 180 and supply >= 40:
        return maxed_trigger(obs, state, supply, value)
    army['gate_since'] = None
    enemy = state['enemy_army_value']
    margin = 1.2 if now < 600 else 0.9
    if supply >= attack_threshold(now) and value >= margin * enemy:
        return 'army_supply_threshold'
    return False


def attack_ready(obs, state, supply, value):
    now = state['now']
    army = state['army']
    if supply < 16:
        army['launch_wait_since'] = None
        return False
    if army['retreats'] > 0 and now - army.get('retreat_at', -999) < 30:
        army['launch_wait_since'] = None
        return False
    if army['retreats'] > 0 and now - army.get('retreat_at', -999) < 60 and supply < 1.15 * army.get('retreat_supply', 0):
        army['launch_wait_since'] = None
        return False
    if now >= 2100 and supply >= 40:
        army['launch_wait_since'] = None
        return 'time_limit_pressure'
    if army['launch_wait_since'] is not None and army.get('launch_wait_reason'):
        # The launch decision was taken when the trigger fired; a trigger that flickers
        # off during the egg wait (supply threshold 56 -> 76 at 10:00, a new sighting)
        # must not restart the wait or cancel the launch.
        reason = army['launch_wait_reason']
    else:
        reason = launch_trigger(obs, state, supply, value)
    if not reason:
        army['launch_wait_since'] = None
        return False
    # Concentration: every gen2 first launch left with 12-23 army supply in eggs that
    # then trickled in as reinforcements. Wait for the eggs, at most EGG_WAIT_SECONDS
    # (continuous production must not hold the army at home).
    if army_hatched(obs, state, supply):
        army['launch_wait_since'] = None
        return reason
    if army['launch_wait_since'] is None:
        army['launch_wait_since'] = now
        army['launch_wait_reason'] = reason
    if now - army['launch_wait_since'] >= EGG_WAIT_SECONDS:
        army['launch_wait_since'] = None
        return reason + '_egg_wait_timeout'
    return False


def army_strategy(obs, state):
    army = state['army']
    now = state['now']
    units = army_units(obs, state)
    supply = ready_army_supply(units)
    value = army_value(units) * upgrade_factor(obs)
    threat = state['threat']
    anchor = army_anchor(obs, state, units)
    mode = army['mode']
    if threat:
        home = home_defense_value(obs, state)
        if mode == 'attack':
            far = dist2(anchor, threat) > 2500
            big = threat['value'] >= 0.35 * max(1, value)
            uncovered = threat['value'] > 1.2 * home + 150
            if big and (uncovered or not far) or not far:
                army['pre_defense_supply'] = supply
                army['defense_enemy_value'] = threat['value']
                army['defenses'] += 1
                set_mode(state, 'defend', 'home_threat_recall')
        elif mode != 'defend':
            army['pre_defense_supply'] = supply
            army['defense_enemy_value'] = threat['value']
            army['defenses'] += 1
            set_mode(state, 'defend', 'home_threat')
        else:
            army['defense_enemy_value'] = max(army['defense_enemy_value'], threat['value'])
        mode = army['mode']
        if mode == 'defend':
            choose_defense(obs, state, units, value)
    elif mode == 'defend' and now - state['last_threat_at'] >= 5:
        held = supply >= 0.55 * max(1, army['pre_defense_supply']) and supply >= 30
        weakened = state['enemy_army_value'] <= 0.8 * value
        if held and weakened and army['defense_enemy_value'] >= 400:
            army['counters'] += 1
            begin_attack(obs, state, units, supply, 'counter_after_defense')
        else:
            set_mode(state, 'gather', 'defense_finished')
        mode = army['mode']
    if mode == 'gather':
        reason = attack_ready(obs, state, supply, value)
        if reason:
            begin_attack(obs, state, units, supply, reason)
    elif mode == 'attack':
        if supply < 0.35 * max(1, army['launch_supply']) and supply < 50:
            begin_retreat(state, 'army_depleted', supply)
    elif mode == 'retreat':
        rally = rally_point(obs, state)
        home = within(units, rally, 14)
        settled = ready_army_supply(home) >= 0.7 * max(1, supply)
        if now - army['since'] >= 6 and (settled or now - army['since'] >= 25):
            set_mode(state, 'gather', 'retreat_complete')


def begin_attack(obs, state, units, supply, reason):
    army = state['army']
    army['launch_supply'] = supply
    army['launches'] += 1
    army['target'] = None
    army['best_target_d'] = 9999
    army['progress_at'] = state['now']
    army['reinforce_since'] = None
    army['launch_wait_since'] = None
    army['gate_since'] = None
    record = {'at': round(state['now'], 1), 'reason': reason, 'supply': supply,
              'pending': pending_army_supply(obs, state), 'enemy_known': state['enemy_army_known'],
              'enemy_recent': state['enemy_army_value']}
    army['last_launch'] = record
    if state['diag']['first_attack_at'] is None:
        state['diag']['first_attack_at'] = state['now']
        state['diag']['first_launch'] = dict(record)
    set_mode(state, 'attack', reason)


def begin_retreat(state, reason, supply):
    state['army']['retreats'] += 1
    state['army']['retreat_at'] = state['now']
    state['army']['retreat_supply'] = supply
    set_mode(state, 'retreat', reason)


def choose_attack_target(obs, state, anchor):
    structs = state['enemy_structs']
    halls = [s for s in structs.values() if s[0] in TOWNHALLS]
    rows = halls if halls else [s for s in structs.values() if s[0] not in [87, 137, 138]]
    if not rows:
        rows = list(structs.values())
    if rows:
        best = min(rows, key=lambda s: (s[1] - anchor['x']) * (s[1] - anchor['x']) + (s[2] - anchor['y']) * (s[2] - anchor['y']))
        return {'x': best[1], 'y': best[2], 'kind': 'structure', 'chosen': state['now'], 'index': None}
    expansions = obs['map']['expansions']
    owned = own_site_indices(obs, state)
    foe = enemy_start(obs)
    candidates = [i for i in range(len(expansions)) if i not in owned]
    if not candidates:
        return {'x': foe['x'], 'y': foe['y'], 'kind': 'search', 'chosen': state['now'], 'index': None}
    candidates.sort(key=lambda i: (state['site_seen'].get(str(i), -999), dist2(expansions[i], foe)))
    index = candidates[0]
    return {'x': expansions[index]['x'], 'y': expansions[index]['y'], 'kind': 'search', 'chosen': state['now'], 'index': index}


def refresh_attack_target(obs, state, anchor):
    army = state['army']
    target = army['target']
    now = state['now']
    stale = target is None
    if target is not None:
        if target['kind'] == 'structure':
            alive = any(abs(s[1] - target['x']) < 0.5 and abs(s[2] - target['y']) < 0.5 for s in state['enemy_structs'].values())
            stale = not alive or now - target['chosen'] >= 25
        else:
            seen = state['site_seen'].get(str(target['index']), -999) if target['index'] is not None else -999
            stale = seen > target['chosen'] + 1 or now - target['chosen'] >= 60 or bool(state['enemy_structs'])
            if target['index'] is None and dist2(anchor, target) <= 64:
                stale = True
        if now - army['progress_at'] >= 30:
            stale = True
            if target['index'] is not None:
                state['site_seen'][str(target['index'])] = now
    if stale:
        army['target'] = choose_attack_target(obs, state, anchor)
        army['best_target_d'] = 9999
        army['progress_at'] = now
    target = army['target']
    d = distance(anchor, target)
    if d < army['best_target_d'] - 2:
        army['best_target_d'] = d
        army['progress_at'] = now
    return target


# ---------------------------------------------------------------- army control and micro

def army_actions(obs, state):
    out = []
    units = [u for u in army_units(obs, state) if not is_busy(obs, u)]
    if not units:
        return result(state, out)
    army = state['army']
    mode = army['mode']
    anchor = army_anchor(obs, state, units)
    rally = rally_point(obs, state)
    assigned = {}
    if mode == 'retreat':
        retreat_units(obs, state, out, units, rally)
    elif mode == 'defend':
        defend_units(obs, state, out, units, assigned)
    elif mode == 'attack':
        attack_units(obs, state, out, units, anchor, rally, assigned)
    else:
        gather_units(obs, state, out, units, rally, assigned)
    return result(state, out)


def local_enemies(obs, loc, radius):
    rows = within(obs['ix']['enemy_combat'], loc, radius)
    return [e for e in rows if e['unit_type'] not in NO_TARGET]


def gather_units(obs, state, out, units, rally, assigned):
    for u in units:
        enemies = local_enemies(obs, u, 10)
        if enemies and fight(obs, state, out, u, enemies, assigned):
            continue
        if dist2(u, rally) > 49:
            command(obs, state, out, u, 'attack', rally, 3.0)


def core_sites(obs, state):
    rows = [own_main(obs)]
    if state['natural_index'] is not None:
        rows.append(obs['map']['expansions'][state['natural_index']])
    return rows


def core_hold_point(obs, state):
    # Natural front when the natural hall stands, otherwise the main.
    sites = core_sites(obs, state)
    hold = sites[0]
    if len(sites) > 1 and any(dist2(h, sites[1]) <= 36 for h in obs['ix']['halls']):
        hold = sites[1]
    return toward(obs, hold, obs['map']['center'], 5, 0)


def choose_defense(obs, state, units, value):
    # Engage a home threat at the main/natural always; at a remote base only when the
    # whole army (plus static defense there) is at least 0.8x the threat. Otherwise hold
    # at the core with spines/Queens (gen1 seed 4 lost 6300 vs 2725 defending a
    # forward base). The choice is kept for 8 s to avoid oscillation.
    army = state['army']
    threat = state['threat']
    now = state['now']
    if threat is None:
        army['defend_choice'] = 'engage'
        return 'engage'
    if now < army['defend_choice_until']:
        return army['defend_choice']
    core = any(dist2(threat, s) <= 625 for s in core_sites(obs, state))
    static = [u for u in obs['own_units'] if u['unit_type'] in [98, 99, 126] and u['build_progress'] >= 1]
    local = army_value(within(static, threat, 16)) * upgrade_factor(obs)
    winnable = value + local >= 0.8 * threat['value']
    choice = 'engage' if core or winnable or threat['value'] < 300 else 'hold'
    army['defend_choice'] = choice
    army['defend_choice_until'] = now + 8
    return choice


def defend_units(obs, state, out, units, assigned):
    threat = state['threat']
    goal = threat if threat else defense_point(obs, state)
    if threat and state['army'].get('defend_choice') == 'hold':
        goal = core_hold_point(obs, state)
    point = clamp_point(obs, goal['x'], goal['y'])
    for u in units:
        enemies = local_enemies(obs, u, 11)
        if enemies and fight(obs, state, out, u, enemies, assigned):
            continue
        command(obs, state, out, u, 'attack', point, 1.5)


def retreat_units(obs, state, out, units, rally):
    for u in units:
        if u['unit_type'] == 688:
            enemies = local_enemies(obs, u, 9)
            if enemies and try_bile(obs, state, out, u, enemies):
                continue
        if dist2(u, rally) > 36:
            command(obs, state, out, u, 'move', rally, 1.5)


def attack_units(obs, state, out, units, anchor, rally, assigned):
    army = state['army']
    now = state['now']
    target = refresh_attack_target(obs, state, anchor)
    group = main_group(units, anchor)
    others = [u for u in units if dist2(u, anchor) > 324]
    contact = local_enemies(obs, anchor, 16)
    if contact:
        army['last_contact'] = now
        own = army_value(group) * upgrade_factor(obs)
        foe = sum(effective_value(e) for e in local_enemies(obs, anchor, 20))
        if own < 0.6 * foe and foe >= 300:
            if army['bad_since'] is None:
                army['bad_since'] = now
            if now - army['bad_since'] >= 1.5:
                begin_retreat(state, 'unfavorable_local_fight', ready_army_supply(units))
                retreat_units(obs, state, out, units, rally)
                return
        else:
            army['bad_since'] = None
        for u in group:
            enemies = local_enemies(obs, u, 12)
            if enemies and fight(obs, state, out, u, enemies, assigned):
                continue
            nearest_enemy = nearest(contact, u)
            command(obs, state, out, u, 'attack', clamp_point(obs, nearest_enemy['x'], nearest_enemy['y']), 1.5)
    else:
        army['bad_since'] = None
        march_group(obs, state, out, group, anchor, target, assigned)
    reinforce(obs, state, out, others, anchor, rally, assigned)
    if enemy_half(obs, anchor) and state['diag']['enemy_half_at'] is None:
        state['diag']['enemy_half_at'] = now


def march_group(obs, state, out, group, anchor, target, assigned):
    army = state['army']
    now = state['now']
    goal = clamp_point(obs, target['x'], target['y'])
    structures = [e for e in within(obs['ix']['enemy_structures'], anchor, 14)] + within(obs['ix']['enemy_workers'], anchor, 12)
    if structures:
        for u in group:
            if fight(obs, state, out, u, structures, assigned):
                continue
            command(obs, state, out, u, 'attack', goal, 2.0)
        return
    supply = ready_army_supply(group)
    compact = ready_army_supply(within(group, anchor, 9))
    if supply > 0 and compact < 0.6 * supply and now - army['regroup_at'] >= 15 and dist2(anchor, goal) > 400:
        army['regroup_at'] = now
        army['regroup_until'] = now + 5
    gather_at = clamp_point(obs, anchor['x'], anchor['y'])
    for u in group:
        if now < army['regroup_until']:
            if dist2(u, anchor) > 16:
                command(obs, state, out, u, 'attack', gather_at, 2.0)
            continue
        command(obs, state, out, u, 'attack', goal, 3.0)


def reinforce(obs, state, out, others, anchor, rally, assigned):
    army = state['army']
    now = state['now']
    if not others:
        army['reinforce_since'] = None
        return
    threat = state['threat']
    if threat:
        # The main army keeps attacking (army_strategy decided no recall); units still
        # at home answer the smaller home threat instead of leaving.
        defenders = [u for u in others if dist2(u, threat) <= 2500]
        point = clamp_point(obs, threat['x'], threat['y'])
        for u in defenders:
            enemies = local_enemies(obs, u, 11)
            if enemies and fight(obs, state, out, u, enemies, assigned):
                continue
            command(obs, state, out, u, 'attack', point, 1.5)
        others = [u for u in others if dist2(u, threat) > 2500]
    waiting = [u for u in others if dist2(u, rally) <= 225]
    traveling = [u for u in others if dist2(u, rally) > 225]
    gather_at = clamp_point(obs, anchor['x'], anchor['y'])
    for u in traveling:
        enemies = local_enemies(obs, u, 10)
        if enemies and fight(obs, state, out, u, enemies, assigned):
            continue
        command(obs, state, out, u, 'attack', gather_at, 3.0)
    if not waiting:
        army['reinforce_since'] = None
        return
    if army['reinforce_since'] is None:
        army['reinforce_since'] = now
    far = dist2(rally, anchor) > 3600
    ready_to_go = ready_army_supply(waiting) >= 10 or now - army['reinforce_since'] >= 18 or not far
    for u in waiting:
        enemies = local_enemies(obs, u, 10)
        if enemies and fight(obs, state, out, u, enemies, assigned):
            continue
        if ready_to_go:
            command(obs, state, out, u, 'attack', gather_at, 3.0)
        elif dist2(u, rally) > 25:
            command(obs, state, out, u, 'move', rally, 3.0)
    if ready_to_go:
        army['reinforce_since'] = None


def fight(obs, state, out, unit, enemies, assigned):
    typ = unit['unit_type']
    if typ == 688 and try_bile(obs, state, out, unit, enemies):
        return True
    if typ in [107, 105] and dodge_banelings(obs, state, out, unit, enemies):
        return True
    target = pick_target(obs, unit, enemies, assigned)
    if target is None:
        return False
    hp = target['health'] + target['shield']
    assigned[target['tag']] = assigned.get(target['tag'], 0) + 2 * OWN_DAMAGE.get(str(typ), 10)
    current = order_target_tag(unit)
    if current is not None and current != target['tag']:
        old = [e for e in enemies if e['tag'] == current]
        if old and assigned.get(current, 0) < old[0]['health'] + old[0]['shield'] + 20 and dist2(old[0], unit) <= (OWN_RANGE.get(str(typ), 4) + 1.5) * (OWN_RANGE.get(str(typ), 4) + 1.5):
            assigned[current] = assigned.get(current, 0) + 2 * OWN_DAMAGE.get(str(typ), 10)
            return True
    if current == target['tag']:
        return True
    command(obs, state, out, unit, 'attack', unit_target(target), 0.8)
    return True


def pick_target(obs, unit, enemies, assigned):
    typ = unit['unit_type']
    reach = OWN_RANGE.get(str(typ), 4) + 1.0
    if typ == 107 and 134 in obs['upgrades']:
        reach += 1
    best = None
    best_score = -1
    for e in enemies:
        if e['unit_type'] in NO_TARGET or not can_attack(typ, e):
            continue
        d2 = dist2(e, unit)
        if d2 > (reach + 4) * (reach + 4):
            continue
        hp = e['health'] + e['shield']
        if e['is_structure'] and e['unit_type'] not in STATIC_GROUND and e['unit_type'] not in STATIC_AIR:
            priority = 0.25 if e['unit_type'] not in TOWNHALLS else 0.35
        else:
            priority = PRIORITY.get(str(e['unit_type']), 1.0)
        score = priority * 100 / (hp + 40)
        if d2 <= reach * reach:
            score = score * 2.5
        if assigned.get(e['tag'], 0) >= hp + 10:
            score = score * 0.2
        if hits_ground(e['unit_type']) and not unit['is_flying'] or hits_air(e['unit_type']) and unit['is_flying']:
            score = score * 1.3
        if score > best_score:
            best = e
            best_score = score
    return best


def try_bile(obs, state, out, ravager, enemies):
    now = state['now']
    key = str(ravager['tag'])
    if now - state['bile_at'].get(key, -99) < 7.5:
        return False
    best = None
    best_score = 0
    memory = state['enemy_units']
    for e in enemies:
        if e['unit_type'] in NO_TARGET or dist2(e, ravager) > 81:
            continue
        score = sum(effective_value(o) for o in enemies if dist2(o, e) <= 2.25)
        row = memory.get(str(e['tag']))
        if e['is_structure'] or e['unit_type'] in [503, 493, 127, 114, 494]:
            score = score + 250
        elif row is not None and now - row[6] >= 1.0:
            score = score + 150
        if score > best_score:
            best = e
            best_score = score
    if best is None or best_score < 150:
        return False
    if cast(obs, state, out, ravager, ABILITY_BILE, clamp_point(obs, best['x'], best['y'])):
        state['bile_at'][key] = now
        return True
    return False


def dodge_banelings(obs, state, out, unit, enemies):
    banes = [e for e in enemies if e['unit_type'] == 9 and dist2(e, unit) <= 12.25]
    if not banes:
        return False
    bane = nearest(banes, unit)
    away = toward(obs, unit, bane, -4, 0)
    return command(obs, state, out, unit, 'move', away, 0.6)


CONDITIONS = {}
ACTIONS = {
    'observe': observe,
    'assess': assess,
    'produce_supply': produce_supply,
    'train_queens': train_queens,
    'build_structures': build_structures,
    'research_upgrades': research_upgrades,
    'produce_from_larva': produce_from_larva,
    'manage_workers': manage_workers,
    'queen_actions': queen_actions,
    'overlord_actions': overlord_actions,
    'army_actions': army_actions,
}
