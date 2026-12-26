"""stage1-multi-nopostmortem-gen5: scouted roach/hydra/lurker macro with full-force home defence.

Editing base: stage1-multi-nopostmortem-gen2 (its opening, safety latch, defence and unit control are kept unchanged;
C1). This candidate adds: a drone-first economic rebuild ladder after the latch exit with the Lair protected (C2),
third-Hatchery / extractor / spine gates and gas staffing while that ladder runs (C3), a replay-calibrated
7:00-13:00 launch floor with refundable kill credits for ratio/stall/counter launches (C4), a collapse end game
that goes main-first with two townhall-hunting squads and a 32:00 forced sweep (C5), and bounded state for every
new record (C6). Pure behavior-tree leaves emit intents; the shared adapter translates them into python-sc2
Unit.train/build/research/__call__/move/attack/gather.
SUCCESS describes scheduling only, never engine acceptance or a completed effect.
Geometry, timings and force weights are strategy heuristics, not hidden engine queries.
"""
POLICY_API_VERSION = 1
UNIT_TYPES = [104, 105, 106, 89, 86, 151, 103, 116, 100, 101, 88, 97, 91, 90, 126, 110, 107, 688, 687, 129, 128, 99, 98, 94, 92, 112, 87, 138, 137, 502, 503, 114, 108, 9, 118, 117, 109, 102, 8, 111, 499, 504, 501]
TOWNS = [86, 100, 101]
BUILDINGS = [86, 88, 89, 90, 91, 92, 94, 97, 98, 99, 504]
TECH_BUILDINGS = [89, 90, 91, 92, 94, 97, 504]
ARMY = [105, 110, 107, 688, 112, 502, 503]
LARVA_ARMY = [105, 110, 107, 112]
AIR_WEAPONS = [107, 126, 112, 99, 108]
HARMLESS = [103, 151, 106, 129, 128, 687, 113, 501, 1912, 892, 893, 12, 13, 14, 15, 16, 17, 87, 137, 138]
WORKERS = [104, 116, 45, 84]
ENEMY_AIR = [108, 112, 114, 499]
SUPPLY = {'105': 0.5, '110': 2, '107': 2, '688': 3, '112': 2, '502': 3, '503': 3}
VALUE = {'105': 25, '9': 75, '110': 100, '118': 100, '107': 150, '117': 150, '688': 200, '112': 250,
         '502': 300, '503': 300, '126': 150, '98': 150, '99': 125, '108': 200, '109': 475, '111': 250,
         '127': 250, '499': 300, '494': 175, '493': 175, '489': 15, '114': 550, '289': 25, '104': 50, '116': 50}
DAMAGE = {'105': 5, '110': 16, '107': 12, '688': 16, '126': 8, '112': 14, '502': 20, '503': 20}
MORPHS = {'100': [150, 100, 0], '101': [200, 150, 0], '688': [25, 75, 1], '129': [50, 50, 0], '502': [50, 100, 1]}
MORPH_ABILITIES = [1216, 1218, 2330, 1448, 2332]
KILL_CREDIT = [105, 110, 688, 107, 502, 503, 112, 126, 98, 99]
# [upgrade, producer types, research ability, minerals, gas, prior upgrade, prerequisite tech (0 none)]
UPGRADES = [[2, [97], 216, 100, 100, 0, 100], [59, [90], 1192, 100, 100, 0, 0], [56, [90], 1189, 150, 150, 0, 0],
            [134, [91], 1282, 100, 100, 0, 0], [135, [91], 1283, 100, 100, 0, 0], [62, [86, 100, 101], 1223, 100, 100, 0, 0],
            [60, [90], 1193, 175, 175, 59, 100], [57, [90], 1190, 225, 225, 56, 100], [293, [504], 3709, 150, 150, 0, 0],
            [61, [90], 1194, 250, 250, 60, 101], [58, [90], 1191, 300, 300, 57, 101], [127, [504], 3710, 150, 150, 0, 101]]
DIRECTIONS = [[1, 0], [0.70710678, 0.70710678], [0, 1], [-0.70710678, 0.70710678], [-1, 0], [-0.70710678, -0.70710678], [0, -1], [0.70710678, -0.70710678]]
SHARES = {'mid': {'110': 0.45, '107': 0.30, '688': 0.10, '502': 0.15},
          'late': {'110': 0.30, '107': 0.30, '688': 0.10, '502': 0.25},
          'air': {'110': 0.35, '107': 0.50, '688': 0.05, '502': 0.10},
          'ultra': {'110': 0.35, '107': 0.25, '688': 0.10, '502': 0.30},
          'infestor': {'110': 0.35, '107': 0.28, '688': 0.12, '502': 0.25},
          'swarm': {'110': 0.50, '107': 0.20, '688': 0.0, '502': 0.30}}
COUNTER_STEP = {'air': '107', 'ultra': '502', 'infestor': '688', 'swarm': '110', 'mid': '110', 'late': '502'}
# C8: early enemy army counts as outside the enemy main beyond this distance from the enemy start.
EARLY_ARMY_RADIUS = 30
# C3 latch roach schedule (protected floor), [time_seconds, roaches]: the floor aims at the next milestone so that
# eggs started in an interval (counted as pending) hatch by its deadline: 4 by 230 s, 8 by 270 s, 11 by 300 s, 12 after.
LATCH_ROACH_SCHEDULE = [[230, 4], [270, 8], [300, 11]]
LATCH_ROACH_AFTER = 12
# C1 defence decision thresholds (calibration values from the plan).
HOLD_RATIO = 0.5
HOLD_RATIO_WITH_SPINES = 0.35
DEFENSE_HYSTERESIS_SECONDS = 5
DEFENSE_RATIO_JUMP = 0.4
DEFENSE_JUMP_DWELL = 3
# C2 economic rebuild after the latch exit (calibration values from the plan, marked for recalibration).
REBUILD_DRONES = 34
REBUILD_SECONDS = 180
REBUILD_UNTIL = 600
REBUILD_QUIET_SECONDS = 5
REBUILD_ROACHES = 10
REBUILD_SUSPENSIONS = 3
# C2/C3 drone gates while the rebuild is active (completed drones).
REBUILD_THIRD_DRONES = 28
REBUILD_GAS2_DRONES = 22
REBUILD_GAS4_DRONES = 32
REBUILD_ARMY_DRONES = 30
# C4 launch floor: replay-median Harder-AI army value by game second (piecewise linear; 0 outside the table).
PROJECTION_PRIOR = [[420, 2200], [480, 3200], [540, 4200], [600, 4800], [660, 5200], [720, 5500], [780, 5500]]
PROJECTION_FLOOR_FACTOR = 0.85
PROJECTION_CREDIT_WEIGHT = 0.7
PROJECTION_CREDIT_SECONDS = 180
TOWN_KILL_WINDOW = 300
# C5 collapse end game.
COLLAPSE_POWER_RATIO = 4
COLLAPSE_EXIT_ESTIMATE_RATIO = 0.5
COLLAPSE_EXIT_VISIBLE_SUPPLY = 30
COLLAPSE_DWELL = 20
BIG_GROUP_SUPPLY = 10
FORCED_SWEEP_AT = 1920
FORCED_SWEEP_RATIO = 2
SQUAD_SIZE = 8
SQUAD_MAX = 2
SQUAD_MIN_MEMBERS = 4
SQUAD_DANGER_RATIO = 0.8
SQUAD_REFORM_SECONDS = 30
SQUAD_MAIN_KEEP = 0.6


def initial_state():
    return {'now': 0, 'previous_tick': 0, 'phase': 'opening', 'requests': {}, 'builds': {}, 'commands': {},
            'roles': {}, 'queen_roles': {}, 'claims': {}, 'worker_idle': {}, 'worker_history': {},
            'town_memory': {}, 'bases': [], 'macro_tags': [], 'resource_tags': [],
            'gas_transfers': {}, 'gas_departures': {}, 'gas_staffing': {}, 'gas_targets': {}, 'gas_discrepancy': {},
            'gas_adjust_at': 0, 'gas_imbalance_since': None, 'gas_flood_since': None, 'next_transfer': 0,
            'enemy_structures': {}, 'enemy_mobile': {}, 'facts': {}, 'early_build': None, 'early_evidence': [],
            'early_build_at': None, 'safety': {'active': False, 'since': None, 'exit_reason': None, 'exited_at': None,
            'counted': {}, 'killed_value': 0, 'entered_value': 0, 'quiet_since': None, 'natural_missing_at_exit': False,
            'a8_spines': {}, 'a8_wave_at': None},
            'estimate': {'value': 0, 'confirmed': 0, 'confirmed_at': -999, 'seen': 0},
            'composition': {'mode': 'mid', 'seen': {}, 'shift': None, 'shift_at': -999},
            'air': False, 'air_at': -999, 'heavy_air': False, 'heavy_at': -999, 'mutalisks': 0, 'broodlords': 0,
            'casts': {}, 'cast_backoff': {}, 'inject_locks': {}, 'heal_locks': {}, 'creep': {'failed': [], 'targets': {}},
            'tumors_used': [], 'morph_lineage': {}, 'lurker_morph': {'failures': 0, 'mode': 'train', 'disabled': False, 'pending': {}},
            'burrow': {}, 'bile_at': {}, 'scouts': {'overlord_watch': None, 'watch_state': 'travel', 'drone': None,
            'drone_stage': 'idle', 'drone_index': 0, 'drone_started': None, 'drone_done': False, 'lings': {},
            'ling_loss_at': -999, 'ling_targets': {}, 'overlords': {}, 'patrol': {}},
            'site_seen': {}, 'site_failures': {}, 'trip': None,
            'army': {'mode': 'gather', 'mode_at': 0, 'reason': 'opening', 'core': [], 'objective': None,
                     'launch_kind': None, 'launch_at': -999, 'retreat_at': -999, 'retreat_point': None,
                     'hold_since': None, 'bad_since': None, 'gather_at': 0, 'engage_at': None, 'start_power': 0,
                     'enemy_start_value': 0, 'objective_effect_at': 0, 'counter_until': -999, 'launches': 0,
                     'retreats': 0, 'ratio_retreats': 0, 'hunt': {}, 'quiet_since': None, 'clear_since': None,
                     'trigger_at': None, 'regroup_until': -999, 'hold_point': None, 'launch_ratio': 0, 'margin_until': -999,
                     'trade_lock': False, 'objective_best': None, 'launch_killed': 0, 'launch_lost': 0,
                     'failed_launches': 0, 'failed_force': None, 'lock_at': -999, 'avoid_point': None,
                     'structure_kills_seen': 0},
            'rally': None, 'staging': None, 'safe_points': [], 'waves': {}, 'wave_serial': 0, 'slots': {},
            'formation_version': 0, 'raid': None, 'raid_after': 0, 'engagement': None, 'trades': [],
            'home': {'last_threat': -999, 'quiet': 999, 'enemies': [], 'point': None, 'ratio': 999, 'recall': False,
                     'pressure': False, 'value': 0, 'defense_start': None, 'full_ratio': 999, 'group_ratio': 999,
                     'defense': None, 'threat_base': None, 'anchor': None, 'spines_alive': 0, 'preposition_at': -999},
            'approach': None, 'recent_damage': [], 'recovery': None, 'recovery_exit_at': -999, 'town_losses': [],
            'drone_vanished': {}, 'drone_deaths': [],
            'expansion_reserve': None,
            'production_mode': 'balanced', 'army_only_since': None, 'army_peak': [], 'refill_until': -999,
            'worker_target': 12, 'worker_target_log': {'value': 12, 'direction': 0, 'at': -999},
            'larva_cycle': 0, 'supply_history': [], 'starved_samples': [], 'overlord_losses': [], 'drone_losses': [],
            'own_previous': {}, 'damage_events': [], 'home_damage': [], 'unexplained': [],
            'milestones': {}, 'blockers': {}, 'task_outcomes': {}, 'tech_wait': {}, 'research_attempts': {},
            'ledger': {}, 'obligation': None, 'gas_demand': 0, 'queen_target': 0, 'objective_backoff': {},
            'visited_sites': {}, 'enemy_town_kills': 0, 'structure_kills': 0, 'detection': {'required_since': None, 'point': None},
            'detector_orders': {}, 'injured': {}, 'spacing_steps': {}, 'ling_flanks': {},
            'evacuations': {}, 'expansion': {'due': False, 'reason': None, 'critical': False, 'max_in_flight': 1},
            'rally_override': None, 'threat_cache': [], 'enemy_visible': {}, 'research_wait': {}, 'army_view': {},
            'worker_recovery': None,
            # C2: one record for the post-latch rebuild (entered at most once, on the latch exit tick).
            'econ_rebuild': {'active': False, 'since': None, 'reason': None, 'suspended': False, 'suspended_at': None,
                             'resumes': 0, 'suspensions': 0, 'quiet_since': None, 'exited_at': None, 'exit_reason': None,
                             'entries': 0, 'drones': 0, 'gas_cap': False},
            # C4: kill credits keyed by enemy tag (refunded when seen again, expire at 180 s) and the floor inputs.
            'launch_projection': {'credits': {}, 'value': 0, 'floor': 0, 'prior': 0, 'town_factor': 0.8,
                                  'credits_sum': 0, 'towns': 2},
            'tick_enemy_killed_keys': [], 'enemy_town_kill_times': [],
            # C5: end-game record, last big enemy group sighting, squads (pruned to live tags every tick).
            'end_game': {'reason': None, 'at': None, 'changed_at': -999, 'main_visited': False},
            'big_army_seen_at': -999,
            'squads': {'groups': {}, 'serial': 0, 'reform_after': -999, 'known_towns': []}}


def result(state, intents):
    return {'status': 'SUCCESS', 'state': state, 'intents': intents}


# ---------------------------------------------------------------- per-tick index and unit filters

def index(obs):
    # The observation is fresh each tick; the stamp guards against a reused dict carrying a stale index.
    found = obs.get('index')
    if found is not None and found['stamp'] == [obs['game_seconds'], len(obs['own_units']), len(obs['enemy_units'])]:
        return found
    by_type = {}
    own = {}
    for u in obs['own_units']:
        if u['tag'] <= 0:
            continue
        by_type.setdefault(u['unit_type'], []).append(u)
        own[u['tag']] = u
    enemy = {}
    for e in obs['enemy_units']:
        enemy[e['tag']] = e
    found = {'by_type': by_type, 'own': own, 'enemy': enemy,
             'minerals': [u for u in obs['neutral_units'] if u['mineral_contents'] > 0],
             'geysers': [u for u in obs['neutral_units'] if u['vespene_contents'] > 0],
             'counts': {}, 'added': {}, 'cache': {},
             'stamp': [obs['game_seconds'], len(obs['own_units']), len(obs['enemy_units'])]}
    obs['index'] = found
    return found


def cached(obs, key):
    return index(obs)['cache'].get(key)


def store(obs, key, value):
    index(obs)['cache'][key] = value
    return value


def units(obs, unit_type):
    return index(obs)['by_type'].get(unit_type, [])


def ready(obs, types):
    rows = []
    by_type = index(obs)['by_type']
    for typ in types:
        rows.extend([u for u in by_type.get(typ, []) if u['build_progress'] >= 1])
    return rows


def own_unit(obs, tag):
    return index(obs)['own'].get(tag) if tag else None


def enemy_unit(obs, tag):
    return index(obs)['enemy'].get(tag) if tag else None


def distance2(left, right):
    dx = left['x'] - right['x']
    dy = left['y'] - right['y']
    return dx * dx + dy * dy


def square_root(value):
    # Newton iteration because the policy API excludes math imports and **.
    if value <= 0:
        return 0
    estimate = max(1, value)
    for iteration in range(20):
        estimate = (estimate + value / estimate) / 2
    return estimate


def distance(left, right):
    return square_root(distance2(left, right))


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
    limit = radius * radius
    return [u for u in rows if distance2(u, loc) <= limit]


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
    for u in rows:
        if u['tag'] == tag:
            return u
    return None


def milestone(state, name, detail):
    if name not in state['milestones']:
        state['milestones'][name] = {'at': state['now'], 'detail': detail}


def log_event(state, name, detail):
    # C9: repeated diagnostic events keep the first occurrence ('at'/'detail', like milestone), a count and the
    # last 20 entries only, so the record stays bounded however long the game runs.
    rec = state['milestones'].get(name)
    entry = dict(detail, at=state['now'])
    if rec is None:
        state['milestones'][name] = {'at': state['now'], 'detail': detail, 'count': 1, 'recent': [entry]}
        return
    rec['count'] = rec.get('count', 1) + 1
    rec['recent'] = (rec.get('recent', []) + [entry])[-20:]


def site_key(loc):
    return 'site_' + str(round(loc['x'], 1)) + '_' + str(round(loc['y'], 1))


def enemy_start(obs):
    return obs['map']['enemy_starts'][0] if obs['map']['enemy_starts'] else obs['map']['center']


def own_half(obs, loc):
    return distance2(loc, obs['map']['start']) <= distance2(loc, enemy_start(obs))


def operational_townhalls(obs, state):
    rows = cached(obs, 'operational_towns')
    if rows is None:
        rows = [u for t in TOWNS for u in units(obs, t)
                if u['build_progress'] >= 1 or state['town_memory'].get(str(u['tag']), {}).get('operational', False)]
        rows.sort(key=lambda u: u['tag'])
        store(obs, 'operational_towns', rows)
    return rows


def all_townhalls(obs):
    return [u for t in TOWNS for u in units(obs, t)]


def is_morphing(unit, state):
    req = state['requests'].get(str(unit['tag']))
    return (unit['unit_type'] in [128, 687, 501] or unit['build_progress'] < 1
            or any(has_order(unit, a) for a in MORPH_ABILITIES)
            or bool(req and str(req.get('type')) in MORPHS))


def army_units(obs):
    rows = cached(obs, 'army_units')
    if rows is None:
        rows = [u for u in ready(obs, ARMY)]
        store(obs, 'army_units', rows)
    return rows


def combat_supply(rows):
    return sum(SUPPLY.get(str(u['unit_type']), 0) for u in rows)


def attack_domains(unit):
    typ = unit['unit_type']
    if typ in [104, 45, 84, 105, 9, 110, 688, 109, 98, 114, 503, 289, 489, 118]:
        return {'ground': True, 'air': False, 'spell': False, 'uncertain': False}
    if typ in [107, 126, 108, 117]:
        return {'ground': True, 'air': True, 'spell': False, 'uncertain': False}
    if typ in [112, 99]:
        return {'ground': False, 'air': True, 'spell': False, 'uncertain': False}
    if typ in [111, 499, 127]:
        return {'ground': False, 'air': False, 'spell': True, 'uncertain': False}
    if typ in [494, 493]:
        return {'ground': True, 'air': False, 'spell': False, 'uncertain': False}
    if typ in HARMLESS or typ in [116, 502] or unit['is_structure']:
        return {'ground': False, 'air': False, 'spell': False, 'uncertain': False}
    return {'ground': True, 'air': True, 'spell': False, 'uncertain': True}


def potential_harm(unit, victim):
    domains = attack_domains(unit)
    return domains['air' if victim['is_flying'] else 'ground'] or domains['spell']


def can_hit(unit, enemy):
    return attack_domains(unit)['air' if enemy['is_flying'] else 'ground']


def is_enemy_combat(e):
    typ = e['unit_type']
    if typ in HARMLESS or typ in WORKERS:
        return False
    if e['is_structure']:
        return typ in [98, 99]
    return True


def is_enemy_army(e):
    return is_enemy_combat(e) and not e['is_structure']


def upgrade_levels(obs):
    return sum(1 for u in obs['upgrades'] if u in [56, 57, 58, 59, 60, 61])


def enemy_upgrade_levels(state):
    # Enemy upgrades are not observable: assume one weapon and one armor level per 5 min after 5:00, capped at 3.
    return 2 * min(3, max(0, int((state['now'] - 300) // 300)))


def power(obs, state, unit, own):
    typ = unit['unit_type']
    if own:
        if typ in WORKERS or typ in HARMLESS or unit['is_structure'] and typ not in [98, 99]:
            return 0
    elif not is_enemy_combat(unit):
        return 0
    value = VALUE.get(str(typ), 100)
    factor = 1 + 0.06 * (upgrade_levels(obs) if own else enemy_upgrade_levels(state))
    if typ == 503:
        factor *= 1.3
    if typ == 98 and own:
        factor *= 1.3
    return value * max(0.25, health(unit)) * factor


def gather_power(obs, state, rows, own):
    return sum(power(obs, state, u, own) for u in rows)


def score_force(obs, state, allies, enemies, margin):
    relevant = [e for e in enemies if is_enemy_combat(e)]
    enemy_ground = sum(power(obs, state, e, False) for e in relevant if not e['is_flying'] and e['unit_type'] != 112)
    enemy_air = sum(power(obs, state, e, False) for e in relevant if e['is_flying'] and e['unit_type'] != 112)
    ground_only = 0
    air_only = 0
    dual = 0
    for a in allies:
        domains = attack_domains(a)
        value = power(obs, state, a, True)
        if domains['ground'] and domains['air']:
            dual += value
        elif domains['ground']:
            ground_only += value
        elif domains['air']:
            air_only += value
    air_share = min(dual, max(0, margin * enemy_air - air_only)) if enemy_air else 0
    own_air = air_only + air_share
    own_ground = ground_only + dual - air_share
    own_total = ground_only + air_only + dual
    enemy_total = enemy_ground + enemy_air
    ground_ratio = own_ground / enemy_ground if enemy_ground else 999
    air_ratio = own_air / enemy_air if enemy_air else 999
    ratio = min(ground_ratio, air_ratio, own_total / enemy_total if enemy_total else 999)
    return {'ground': enemy_ground, 'air': enemy_air, 'own_ground': own_ground, 'own_air': own_air,
            'own_total': own_total, 'enemy_total': enemy_total, 'ground_ratio': ground_ratio, 'air_ratio': air_ratio,
            'ratio': ratio, 'margin': margin, 'favorable': ratio >= margin}


def assess(obs, state, allies, enemies):
    return score_force(obs, state, allies, enemies, 1.0)


# ---------------------------------------------------------------- counts, costs, prerequisites

def production_cost(obs, typ):
    data = obs['unit_data'].get(str(typ), {})
    if typ == 105:
        return [50, 0, 1]
    if str(typ) in MORPHS:
        cost = MORPHS[str(typ)]
        return [data.get('minerals', cost[0]), data.get('vespene', cost[1]), cost[2]]
    return [data.get('minerals', 0), data.get('vespene', 0), max(0, data.get('supply', 0))]


def pending(obs, state, typ):
    ability = creation(obs, typ)
    packet = 2 if typ == 105 else 1
    orders = 0
    if ability is not None:
        producers = {104: [151, 103], 105: [151, 103], 106: [151, 103], 110: [151, 103], 107: [151, 103],
                     112: [151, 103], 126: TOWNS, 688: [110], 129: [106], 502: [107], 100: [86], 101: [100]}.get(typ, [104])
        for t in producers:
            orders += sum(1 for u in units(obs, t) if has_order(u, ability))
    cocoon = {688: 687, 129: 128, 502: 501}.get(typ)
    unfinished = sum(1 for u in units(obs, typ) if u['build_progress'] < 1)
    if cocoon:
        unfinished += len(units(obs, cocoon))
    provisional = 0
    for key, r in state['requests'].items():
        if r.get('type') == typ:
            actor = own_unit(obs, int(key))
            if actor is not None and not has_order(actor, ability) and actor['unit_type'] == r['source']:
                provisional += 1
    return (max(obs['unit_data'].get(str(typ), {}).get('pending', 0), orders, unfinished) + provisional) * packet


def count(obs, state, typ):
    counts = index(obs)['counts']
    if typ not in counts:
        base = len([u for u in units(obs, typ) if u['build_progress'] >= 1 and not is_morphing(u, state)]) + pending(obs, state, typ)
        if typ == 502:
            base += len([u for u in units(obs, 503)])
        counts[typ] = base
    return counts[typ] + index(obs)['added'].get(typ, 0)


def note_added(obs, typ, amount):
    added = index(obs)['added']
    added[typ] = added.get(typ, 0) + amount


def tech(obs, typ):
    if typ == 100:
        return bool(ready(obs, [100, 101]))
    return bool(ready(obs, [typ]))


def tech_started(obs, typ):
    if typ == 100:
        return bool(units(obs, 100) or units(obs, 101) or any(has_order(u, 1216) for u in units(obs, 86)))
    if typ == 101:
        return bool(units(obs, 101) or any(has_order(u, 1218) for u in units(obs, 100)))
    return bool(units(obs, typ))


def prerequisites(obs, typ):
    required = {105: 89, 126: 89, 110: 97, 107: 91, 112: 92, 688: 97, 502: 504,
                129: 100, 100: 89, 101: 94, 97: 89, 98: 89, 99: 89, 91: 100, 92: 100, 94: 100, 504: 91, 90: 89}
    if typ not in required:
        return True
    if typ == 504:
        return tech(obs, 91) and tech(obs, 100)
    return tech(obs, required[typ])


def upgrade_started(obs, upgrade):
    if upgrade in obs['upgrades']:
        return True
    abilities = [row[2] for row in UPGRADES if row[0] == upgrade]
    if not abilities:
        return False
    for row in UPGRADES:
        if row[0] == upgrade:
            for typ in row[1]:
                if any(has_order(u, row[2]) for u in units(obs, typ)):
                    return True
    return False


def army_supply(obs):
    return combat_supply(army_units(obs))


# ---------------------------------------------------------------- ledger, reservations and intent emission

def emit(obs, state, out, actor, kind, payload, costs, protected):
    ledger = state['ledger']
    if not actor or actor['tag'] <= 0 or actor['tag'] in ledger['actors']:
        return False
    reserve_m = 0 if protected else ledger['reserved_minerals']
    reserve_g = 0 if protected else ledger['reserved_gas']
    reserve_s = 0 if protected else ledger.get('reserved_supply', 0)
    # A reservation only withholds the resource it reserves: a gas reservation above the current bank no longer
    # blocks gas-free spending such as drones (game 06 520-600 s: an upgrade reservation idled 20+ larvae).
    if costs[0] > 0 and ledger['minerals'] - reserve_m < costs[0] or costs[1] > 0 and ledger['gas'] - reserve_g < costs[1] \
            or costs[2] > 0 and ledger['supply'] - reserve_s < costs[2]:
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
    ledger = state['ledger']
    if ledger['reservation'] not in [None, name]:
        return False
    previous = state.get('obligation')
    since = previous['eligible_since'] if previous and previous['purpose'] == name else state['now']
    ledger.update(reservation=name, reserved_minerals=minerals, reserved_gas=gas)
    state['obligation'] = {'purpose': name, 'cost': [minerals, gas], 'eligible_since': since}
    return True


def release_reservation(state):
    state['obligation'] = None
    state['ledger'].update(reservation=None, reserved_minerals=0, reserved_gas=0, reserved_supply=0)


def available_actor(state, actor):
    return actor['tag'] not in state['ledger']['actors'] and str(actor['tag']) not in state['requests']


def command(obs, state, out, unit, kind, loc, emergency):
    if not available_actor(state, unit) or is_morphing(unit, state):
        return False
    key = str(unit['tag'])
    previous = state['commands'].get(key)
    abilities = [16] if kind == 'move' else [3674, 23] if kind == 'attack' else [1183, 3666]
    if any(o['ability_id'] in abilities and o.get('target') == loc for o in unit['orders']):
        return False
    if not emergency:
        if previous and state['now'] - previous['at'] < 0.7:
            return False
        same = previous and previous['kind'] == kind and previous['target'] == loc
        if same and not unit['is_idle'] and state['now'] - previous['at'] < 5:
            return False
    if emit(obs, state, out, unit, kind, {'target': loc}, [0, 0, 0], True):
        state['commands'][key] = {'kind': kind, 'target': loc, 'at': state['now']}
        return True
    return False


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
        'existing': [u['tag'] for u in ready(obs, [87, 138, 137])] if ability in [1694, 1733] else [], 'purpose': purpose, 'caster_type': actor['unit_type']}
    state['cast_backoff'][key] = {'until': state['now'] + delay, 'failures': state['cast_backoff'].get(key, {}).get('failures', 0)}
    return True



# ---------------------------------------------------------------- spatial helpers over the per-tick index

def own_grid(obs):
    grid = cached(obs, 'own_grid')
    if grid is None:
        grid = {}
        for u in obs['own_units']:
            key = str(int(u['x'] // 8)) + ':' + str(int(u['y'] // 8))
            grid.setdefault(key, []).append(u)
        store(obs, 'own_grid', grid)
    return grid


def own_near(obs, loc, radius):
    # Radius up to 8 needs only the 3x3 neighbouring 8-tile cells; larger radii widen the cell span.
    grid = own_grid(obs)
    cx = int(loc['x'] // 8)
    cy = int(loc['y'] // 8)
    span = 1 if radius <= 8 else int((radius + 7) // 8)
    rows = []
    for dx in range(-span, span + 1):
        for dy in range(-span, span + 1):
            rows.extend(grid.get(str(cx + dx) + ':' + str(cy + dy), []))
    return nearby(rows, loc, radius)


def recent_threats(obs, state):
    rows = cached(obs, 'recent_threats')
    if rows is None:
        now = state['now']
        ground = {'is_flying': False}
        rows = [e for e in list(state['enemy_mobile'].values()) + list(state['enemy_structures'].values())
                if now - e['seen'] <= 10 and potential_harm(e, ground)]
        store(obs, 'recent_threats', rows)
    return rows


def safe(state, loc, radius):
    # Threat memory: enemy units that can harm ground units, seen in the last 10 s (workers only very close).
    rows = state.get('threat_cache')
    if rows is None:
        rows = []
    for e in rows:
        limit = min(radius, 3) if e['unit_type'] in WORKERS else radius
        if distance2(e, loc) < limit * limit:
            return False
    return True


def base_safe(state, base):
    # Economic safety of a base: a lone scouting ling does not idle a base; >= 150 threat value within 25
    # or any non-worker threat within 8 of the townhall does.
    value = 0
    for e in state.get('threat_cache') or []:
        if e['unit_type'] in WORKERS:
            continue
        d2 = distance2(e, base)
        if d2 < 64:
            return False
        if d2 < 625:
            value += VALUE.get(str(e['unit_type']), 100)
    return value < 150


def threat_near(state, loc, radius, seconds):
    now = state['now']
    limit = radius * radius
    for e in state['enemy_mobile'].values():
        if now - e['seen'] <= seconds and e.get('army') and distance2(e, loc) <= limit:
            return True
    return False


# ---------------------------------------------------------------- observation reconciliation

def reconcile_requests(obs, state):
    now = state['now']
    for key, rec in list(state['requests'].items()):
        actor = own_unit(obs, int(key))
        ability = rec.get('ability', creation(obs, rec.get('type')))
        acknowledged = bool(actor and (has_order(actor, ability) or actor['unit_type'] != rec['source']))
        if rec.get('upgrade'):
            acknowledged = acknowledged or rec['upgrade'] in obs['upgrades']
            research = state['research_attempts'].setdefault(str(rec['upgrade']), {'failures': 0, 'retry_at': 0})
            if acknowledged:
                research.update(status='observed_order_or_upgrade', failures=0)
            elif not actor or now >= rec['until']:
                research['failures'] += 1
                research.update(status='no_effect', retry_at=now + (10 if research['failures'] >= 2 else 5))
        if acknowledged or not actor or now >= rec['until']:
            state['requests'].pop(key)
    # research attempt records only matter until the upgrade completes
    for key in list(state['research_attempts'].keys()):
        if int(key) in obs['upgrades']:
            state['research_attempts'].pop(key)
    old_towns = state['town_memory']
    state['town_memory'] = {str(u['tag']): {'x': u['x'], 'y': u['y'], 'type': u['unit_type'],
        'operational': u['build_progress'] >= 1 or old_towns.get(str(u['tag']), {}).get('operational', False)}
        for u in all_townhalls(obs) if u['build_progress'] > 0}


def record_town_losses(obs, state):
    # C5: an operational townhall at an expansion site that disappeared since the last tick is a lost resource base.
    # Morphs (Hatchery -> Lair -> Hive) keep the tag, so they never count. Times older than 60 s are never read.
    now = state['now']
    alive = index(obs)['own']
    for key, rec in state['town_memory'].items():
        if int(key) in alive or not rec.get('operational'):
            continue
        if any(distance2(rec, site) <= 36 for site in obs['map']['expansions']):
            state['town_losses'].append(now)
            log_event(state, 'resource_town_lost', {'x': rec['x'], 'y': rec['y']})
    state['town_losses'] = [t for t in state['town_losses'] if now - t <= 60]


def reconcile_builds(obs, state):
    now = state['now']
    assigned = []
    for key, rec in list(state['builds'].items()):
        family = TOWNS if rec['type'] == 86 else [rec['type']]
        real = [u for t in family for u in units(obs, t) if u['build_progress'] > 0 and u['tag'] not in rec['existing']
                and u['tag'] not in assigned and distance2(u, rec['point']) <= 400]
        prior = own_unit(obs, rec.get('tag'))
        found = prior if prior and prior['unit_type'] in family else nearest(real, rec['point'])
        builder = own_unit(obs, rec['worker'])
        if found:
            assigned.append(found['tag'])
            first = rec.get('tag') is None
            rec.update(tag=found['tag'], actual=position(found), status='complete' if found['build_progress'] >= 1 else 'foundation')
            if first:
                milestone(state, key + '_foundation', {'tag': found['tag'], 'at': now})
                if rec['type'] == 86 and rec.get('resource'):
                    drift = distance(found, rec['site'])
                    rec['drift'] = drift
                    if drift > 3:
                        rec['misplaced'] = True
                        record_site_failure(state, rec['site_key'], 'near_placement_drift')
                    elif found['tag'] not in state['resource_tags']:
                        state['resource_tags'].append(found['tag'])
                if rec.get('macro') and found['tag'] not in state['macro_tags']:
                    state['macro_tags'].append(found['tag'])
            if found['build_progress'] >= 1:
                rec.setdefault('completed_at', now)
        elif rec.get('tag'):
            rec['status'] = 'lost'
            rec.setdefault('lost_at', now)
        elif builder and has_order(builder, creation(obs, rec['type'])):
            rec['status'] = 'ordered'
            rec.pop('no_order_since', None)
        elif rec['status'] in ['submitted', 'ordered']:
            if not builder:
                rec.update(status='absent', outcome='builder_unavailable', failed_at=now)
            else:
                local = distance2(builder, rec['point']) <= 16
                if local:
                    rec.setdefault('no_order_since', now)
                else:
                    rec.pop('no_order_since', None)
                window = rec.get('window', 8)
                if local and now - rec.get('no_order_since', now) >= 4 or now - rec['at'] >= window:
                    rec.update(status='absent', outcome='no_effect', failed_at=now)
                    if rec.get('site_key'):
                        record_site_failure(state, rec['site_key'], 'no_foundation_' + rec['placement'])
        # Completed, lost and failed records are only read for retry pacing; drop them afterwards.
        finished_at = rec.get('completed_at', rec.get('lost_at', rec.get('failed_at')))
        if rec['status'] in ['complete', 'lost', 'absent'] and finished_at is not None and now - finished_at > 60:
            state['builds'].pop(key)
    alive = [u['tag'] for u in all_townhalls(obs)]
    state['macro_tags'] = [t for t in state['macro_tags'] if t in alive]
    state['resource_tags'] = [t for t in state['resource_tags'] if t in alive]


def reconcile_morph_lineage(obs, state):
    # Roach->Ravager cocoon and Hydralisk->Lurker egg keep the tag; these are morphs, never losses.
    for key in list(state['morph_lineage'].keys()):
        unit = own_unit(obs, int(key))
        rec = state['morph_lineage'][key]
        if unit is None:
            state['morph_lineage'].pop(key)
            continue
        if unit['unit_type'] == rec['target'] and unit['build_progress'] >= 1:
            state['morph_lineage'].pop(key)
            if rec['target'] == 502:
                state['lurker_morph']['failures'] = 0
                milestone(state, 'first_lurker', {'tag': unit['tag']})
        elif unit['unit_type'] in [687, 501, 128]:
            rec['observed_egg'] = True
        elif state['now'] - rec['at'] > 4 and not rec.get('observed_egg') and unit['unit_type'] == rec['source']:
            state['morph_lineage'].pop(key)
            if rec['target'] == 502 and rec.get('mode') == state['lurker_morph']['mode']:
                lurker_morph_failed(state)


def lurker_morph_failed(state):
    record = state['lurker_morph']
    record['failures'] += 1
    if record['failures'] >= 2 and record['mode'] == 'train':
        record.update(mode='cast', failures=0)
    elif record['failures'] >= 2 and record['mode'] == 'cast':
        record['disabled'] = True
        state['blockers']['lurker'] = 'lurker_morph_unavailable'
        milestone(state, 'lurker_morph_unavailable', {})


def reconcile_abilities(obs, state):
    now = state['now']
    larvae = len(units(obs, 151))
    for key, rec in list(state['casts'].items()):
        caster = own_unit(obs, rec['caster'])
        if caster is None and rec['ability'] != 314 or now - rec['at'] > 40:
            state['casts'].pop(key)
            continue
        if rec['status'] not in ['proposed', 'ordered']:
            continue
        target_unit = own_unit(obs, rec.get('target_tag'))
        order = bool(caster and any(o['ability_id'] == rec['ability'] and (rec['target_tag'] is None or o.get('target') == {'kind': 'unit', 'tag': rec['target_tag']}) for o in caster['orders']))
        energy = bool(caster and rec['energy_cost'] > 0 and rec['energy'] - caster['energy'] >= rec['energy_cost'] - 1
                      and not rec.get('energy_ambiguous') and now - rec['at'] <= 2)
        effect = False
        if target_unit:
            effect = target_unit['buff_ids'] != rec['target_buffs'] if rec['ability'] == 251 else target_unit['health'] - rec['target_health'] >= 25
        if rec['ability'] in [1694, 1733]:
            effect = any(distance2(u, rec['point']) <= 4 and u['tag'] not in rec['existing'] for u in ready(obs, [87, 138, 137]))
        elif rec['ability'] == 314:
            effect = caster is None
        elif rec['ability'] in [2108, 2110, 2332, 2330, 1448]:
            effect = bool(caster and caster['unit_type'] != rec.get('caster_type'))
        if order or energy or effect:
            rec['status'] = 'corroborated'
            if rec['ability'] == 251:
                state['inject_locks'][str(rec['target_tag'])] = now + 29
                milestone(state, 'first_inject_corroboration', {'caster': rec['caster']})
            if rec['ability'] == 1694:
                state['creep']['targets'][rec['purpose']] = 'cast_corroborated'
            rec['larva_before'] = larvae
        elif now - rec['at'] >= 3:
            rec['status'] = 'unconfirmed'
            failures = state['cast_backoff'].get(key, {}).get('failures', 0) + 1
            delay = 10 if failures >= (2 if rec['ability'] == 1664 else 3) else 5
            if rec['ability'] == 2338:
                delay = 2
            if rec['ability'] in [1694, 1733]:
                delay = 30 if failures >= 2 else 10
                if failures >= 3:
                    state['creep']['failed'].append({'x': rec['point']['x'], 'y': rec['point']['y'], 'at': now})
            state['cast_backoff'][key] = {'until': now + delay, 'failures': failures}
    for key in list(state['cast_backoff'].keys()):
        tag = int(key.split('_')[0])
        if own_unit(obs, tag) is None or now - state['cast_backoff'][key]['until'] > 60:
            state['cast_backoff'].pop(key)
    state['creep']['failed'] = [p for p in state['creep']['failed'] if now - p['at'] <= 180]


# ---------------------------------------------------------------- enemy memory, facts and estimates (SC6)

def enemy_sites(obs):
    found = cached(obs, 'enemy_sites')
    if found is None:
        # SC1/BO5: the enemy natural is the map.expansions entry nearest the enemy start (the AI expands there
        # first, e.g. (144.5,58.5) in seed 2). BO7: our natural is the parent's site down our ramp.
        found = {'natural': nearest_site(obs, enemy_start(obs)),
                 'own_natural': natural_site(obs, obs['map']['start'], enemy_start(obs))}
        store(obs, 'enemy_sites', found)
    return found


def nearest_site(obs, home):
    sites = [p for p in obs['map']['expansions'] if distance(p, home) > 4]
    if not sites:
        return toward(obs, home, obs['map']['center'], 25, 0)
    best = min(sites, key=lambda p: (distance2(p, home), p['x'], p['y']))
    return {'kind': 'point', 'x': best['x'], 'y': best['y']}


def natural_site(obs, home, other):
    # The natural lies on the way out of the main: among sites within 50 of the start, minimise the
    # detour start -> site -> opposing start (the parent natural (58.5,111.5) from the top-left start).
    sites = [p for p in obs['map']['expansions'] if 4 < distance(p, home) <= 50]
    if not sites:
        return toward(obs, home, obs['map']['center'], 25, 0)
    best = min(sites, key=lambda p: (distance(p, home) + distance(p, other), p['x'], p['y']))
    return {'kind': 'point', 'x': best['x'], 'y': best['y']}


def remember_enemies(obs, state):
    now = state['now']
    facts = state['facts']
    sites = enemy_sites(obs)
    enemy_home = enemy_start(obs)
    for e in obs['enemy_units']:
        key = str(e['tag'])
        row = {'tag': e['tag'], 'unit_type': e['unit_type'], 'x': e['x'], 'y': e['y'], 'health': e['health'],
               'health_max': e['health_max'], 'is_flying': e['is_flying'], 'is_structure': e['is_structure'], 'seen': now}
        if e['is_structure']:
            old = state['enemy_structures'].get(key)
            row['first_seen'] = old['first_seen'] if old else now
            state['enemy_structures'][key] = row
            record_structure_fact(state, row, sites, enemy_home)
        else:
            old = state['enemy_mobile'].get(key)
            # Stationary means within 1 tile of the point where it stopped, not of last tick's position.
            still = old and distance2(e, {'x': old.get('anchor_x', old['x']), 'y': old.get('anchor_y', old['y'])}) < 1
            row['stationary_since'] = old['stationary_since'] if still else now
            row['anchor_x'] = old.get('anchor_x', old['x']) if still else e['x']
            row['anchor_y'] = old.get('anchor_y', old['y']) if still else e['y']
            row['army'] = is_enemy_army(e)
            row['power'] = power(obs, state, e, False)
            state['enemy_mobile'][key] = row
            # C8 (prior CR-06): 'outside the enemy main' means > 30 tiles from the enemy start (the enemy natural
            # is ~25 tiles away on Acropolis, so the parent's 22 counted lings standing at the enemy's own natural).
            if row['army'] and now < 225 and distance(e, enemy_home) > EARLY_ARMY_RADIUS:
                facts['early_lings_seen'] = max(facts.get('early_lings_seen', 0), sum(1 for u in obs['enemy_units'] if u['unit_type'] == 105 and distance(u, enemy_home) > EARLY_ARMY_RADIUS))
                facts['early_roaches_seen'] = max(facts.get('early_roaches_seen', 0), sum(1 for u in obs['enemy_units'] if u['unit_type'] == 110 and distance(u, enemy_home) > EARLY_ARMY_RADIUS))
                facts.setdefault('early_army_outside_at', now)
    # A remembered structure is forgotten only when its position is seen again without it.
    for key in list(state['enemy_structures'].keys()):
        row = state['enemy_structures'][key]
        if row['seen'] == now:
            row.pop('absent_since', None)
            continue
        if own_near(obs, row, 6):
            row.setdefault('absent_since', now)
            if now - row['absent_since'] >= 1.5:
                state['enemy_structures'].pop(key)
                state['structure_kills'] += 1
                if row['unit_type'] in TOWNS:
                    state['enemy_town_kills'] += 1
                    # C4/C5: kill times feed the floor suspension and the collapse test (pruned at 300 s below).
                    state['enemy_town_kill_times'].append(now)
                    log_event(state, 'enemy_town_killed', {'x': row['x'], 'y': row['y']})
        else:
            row.pop('absent_since', None)
    state['enemy_town_kill_times'] = [t for t in state['enemy_town_kill_times'] if now - t <= TOWN_KILL_WINDOW]
    # Threat memory decays to zero at 60 s; older sightings can never be read.
    for key in list(state['enemy_mobile'].keys()):
        if now - state['enemy_mobile'][key]['seen'] > 60:
            state['enemy_mobile'].pop(key)
    # C3 latch-spine fact: the most enemy roaches held in the 60 s memory at once (a bounded 'roaches seen' count).
    remembered_roaches = sum(1 for e in state['enemy_mobile'].values() if e['unit_type'] == 110)
    facts['roaches_remembered_max'] = max(facts.get('roaches_remembered_max', 0), remembered_roaches)
    observe_enemy_natural(obs, state, sites, enemy_home)
    state['threat_cache'] = recent_threats(obs, state)
    update_approach(obs, state)


def update_approach(obs, state):
    # C2 approach memory: centroid and time of the latest visible enemy army group >= 4 supply within 45 of an own
    # townhall; kept 180 s. It is a confirmed sighting (position + time), never an inferred build label.
    now = state['now']
    towns = [u for u in all_townhalls(obs) if u['build_progress'] > 0]
    group = [e for e in obs['enemy_units'] if is_enemy_army(e) and any(distance2(e, b) <= 2025 for b in towns)]
    supply = enemy_supply(group)
    if supply >= 4:
        middle = center(group, obs['map']['start'])
        state['approach'] = {'x': middle['x'], 'y': middle['y'], 'at': now, 'supply': supply}
    elif state['approach'] and now - state['approach']['at'] > 180:
        state['approach'] = None


def record_structure_fact(state, row, sites, enemy_home):
    facts = state['facts']
    now = state['now']
    names = {89: 'pool_seen_at', 97: 'warren_seen_at', 96: 'bane_nest_seen_at', 92: 'spire_seen_at',
             93: 'ultra_cavern_seen_at', 94: 'infestation_pit_seen_at', 504: 'lurker_den_seen_at',
             91: 'hydra_den_seen_at', 100: 'lair_seen_at', 101: 'hive_seen_at', 102: 'greater_spire_seen_at'}
    name = names.get(row['unit_type'])
    if name and name not in facts:
        facts[name] = now
    if row['unit_type'] == 88:
        extractors = [s for s in state['enemy_structures'].values() if s['unit_type'] == 88]
        facts['enemy_extractors'] = max(facts.get('enemy_extractors', 0), len(extractors))
    if row['unit_type'] in TOWNS:
        if distance(row, sites['natural']) <= 8:
            if facts.get('enemy_natural', {}).get('status') != 'present':
                facts['enemy_natural'] = {'status': 'present', 'at': now}
        elif distance(row, enemy_home) > 8 and 'enemy_third_at' not in facts:
            facts['enemy_third_at'] = now


def observe_enemy_natural(obs, state, sites, enemy_home):
    facts = state['facts']
    natural = sites['natural']
    # CR-04/SC1: viewers within 10 of the site count (the watch overlord sits 8 short of it, sight 11).
    viewers = [u for u in obs['own_units'] if not u['is_structure'] and distance2(u, natural) <= 100]
    if viewers:
        towns = [e for e in obs['enemy_units'] if e['unit_type'] in TOWNS and distance2(e, natural) <= 64]
        if towns:
            facts.pop('natural_absent_since', None)
            if facts.get('enemy_natural', {}).get('status') != 'present':
                facts['enemy_natural'] = {'status': 'present', 'at': state['now']}
        elif facts.get('enemy_natural', {}).get('status') != 'present':
            # BO12: absence needs a close look (viewer within 10) that persists for 3 s, so a viewer arriving at the
            # edge of sight one tick before the hatchery renders is not evidence (seed 2 at 4:08).
            if state['now'] >= 130:
                since = facts.get('natural_absent_since') or state['now']
                facts['natural_absent_since'] = since
                if state['now'] - since >= 3:
                    facts['enemy_natural'] = {'status': 'absent', 'at': state['now']}
            else:
                facts['natural_checked_early_at'] = state['now']
        if 'enemy_natural' in facts:
            milestone(state, 'enemy_natural_fact', dict(facts['enemy_natural']))
        drones = sum(1 for e in obs['enemy_units'] if e['unit_type'] in WORKERS and distance2(e, natural) <= 144)
        facts['enemy_natural_drones'] = max(facts.get('enemy_natural_drones', 0), drones)
    else:
        # The close look must be continuous; a gap restarts the 3 s window.
        facts.pop('natural_absent_since', None)
    main_view = [u for u in obs['own_units'] if not u['is_structure'] and distance2(u, enemy_home) <= 144]
    if main_view and 'enemy_main_seen_at' not in facts:
        facts['enemy_main_seen_at'] = state['now']


def update_estimate(obs, state):
    # SC6c: windowed maximum of remembered army value, decaying 10%/30 s, floored at 50% of the last confirmation.
    now = state['now']
    seen = 0
    for e in state['enemy_mobile'].values():
        if not e.get('army'):
            continue
        age = now - e['seen']
        weight = 1 if age <= 20 else max(0, (60 - age) / 40)
        seen += e.get('power', 0) * weight
    est = state['estimate']
    dt = max(0, now - state['previous_tick'])
    if seen >= est['value']:
        est.update(value=seen, confirmed=seen, confirmed_at=now)
    else:
        decayed = est['value'] * (1 - 0.1 * dt / 30)
        if now - est['confirmed_at'] > 90:
            est['confirmed'] = max(seen, est['confirmed'] * (1 - 0.1 * dt / 30))
        est['value'] = max(seen, decayed, 0.5 * est['confirmed'])
    est['seen'] = seen


def update_composition(obs, state):
    # F6/A4/A6: value-weighted last-seen enemy army over 60 s; a shift reverts after 90 s without that type.
    now = state['now']
    comp = state['composition']
    recent = [e for e in state['enemy_mobile'].values() if e.get('army') and now - e['seen'] <= 60]
    total = sum(VALUE.get(str(e['unit_type']), 100) for e in recent)
    by_type = {}
    for e in recent:
        by_type[e['unit_type']] = by_type.get(e['unit_type'], 0) + 1
    swarm_value = sum(VALUE.get(str(e['unit_type']), 100) for e in recent if e['unit_type'] in [105, 9])
    mutas = by_type.get(108, 0)
    broods = by_type.get(114, 0)
    state['mutalisks'] = mutas
    state['broodlords'] = broods
    corruptors = by_type.get(112, 0)
    triggers = {}
    if mutas + broods + corruptors >= 4 or mutas >= 2 or broods >= 1 or 'spire_seen_at' in state['facts'] and now - state['facts']['spire_seen_at'] <= 240:
        triggers['air'] = True
    if by_type.get(109, 0) >= 2 or 'ultra_cavern_seen_at' in state['facts']:
        triggers['ultra'] = True
    if by_type.get(111, 0) + by_type.get(127, 0) >= 3:
        triggers['infestor'] = True
    if total > 0 and swarm_value > 0.4 * total and len(recent) >= 8:
        triggers['swarm'] = True
    for name in triggers:
        comp['seen'][name] = now
    for name in list(comp['seen'].keys()):
        if now - comp['seen'][name] > 90:
            comp['seen'].pop(name)
    stage = 'late' if tech(obs, 101) or army_supply(obs) >= 110 else 'mid'
    mode = stage
    for name in ['air', 'ultra', 'infestor', 'swarm']:
        if name in comp['seen']:
            mode = name
            break
    comp['mode'] = mode
    if state['air'] is False and 'air' in comp['seen']:
        state.update(air=True, air_at=now)
    if 'air' not in comp['seen'] and now - state['air_at'] > 120:
        state['air'] = False
    if broods >= 4 or mutas + corruptors >= 12:
        state.update(heavy_air=True, heavy_at=now)
    elif now - state['heavy_at'] > 120:
        state['heavy_air'] = False
    if comp['shift'] and now - comp['shift_at'] > 120:
        comp['shift'] = None


# ---------------------------------------------------------------- own losses, damage and trade accounting

def record_damage(obs, state):
    now = state['now']
    previous = state['own_previous']
    snapshots = {}
    events = []
    home_damage = []
    for u in obs['own_units']:
        key = str(u['tag'])
        old = previous.get(key)
        if old and old['type'] == u['unit_type'] and old['max'] == u['health_max'] and u['health'] < old['hp'] - 2:
            visible = [e for e in obs['enemy_units'] if potential_harm(e, u) and distance2(e, u) <= 144]
            events.append({'tag': u['tag'], 'x': u['x'], 'y': u['y'], 'loss': old['hp'] - u['health'],
                           'explained': bool(visible), 'type': u['unit_type']})
            if u['unit_type'] in WORKERS or u['is_structure']:
                home_damage.append(position(u))
        snapshots[key] = {'type': u['unit_type'], 'max': u['health_max'], 'hp': u['health'], 'x': u['x'], 'y': u['y']}
    lost_value = 0
    core_lost = 0
    core = state['army']['core']
    for key, old in previous.items():
        if key in snapshots:
            continue
        typ = old['type']
        # A drone that starts a structure vanishes without damage; only a damaged drone near enemies is a loss.
        threatened = any(distance2(e, old) <= 144 for e in obs['enemy_units'])
        if typ == 104 and (old['hp'] < old['max'] or threatened):
            state['drone_losses'].append(now)
        if typ in [106, 128, 129]:
            state['overlord_losses'].append(now)
        if str(typ) in SUPPLY:
            lost_value += VALUE.get(str(typ), 100)
            if int(key) in core:
                core_lost += VALUE.get(str(typ), 100)
    record_drone_deaths(obs, state, previous, snapshots)
    state['own_previous'] = snapshots
    state['tick_core_lost'] = core_lost
    state['damage_events'] = events
    state['home_damage'] = home_damage
    # C2 perimeter: positions where own units/structures lost HP in the last 3 s (older entries are never read).
    state['recent_damage'] = [d for d in state['recent_damage'] if now - d['at'] <= 3] + \
        [{'x': e['x'], 'y': e['y'], 'at': now} for e in events if e['explained']]
    state['tick_own_lost'] = lost_value
    state['drone_losses'] = [t for t in state['drone_losses'] if now - t <= 60]
    state['overlord_losses'] = [t for t in state['overlord_losses'] if now - t <= 30]
    state['unexplained'] = [e for e in state['unexplained'] if now - e['at'] <= 10]
    for e in events:
        if not e['explained'] and str(e['type']) in SUPPLY:
            state['unexplained'].append({'x': e['x'], 'y': e['y'], 'at': now})


def record_drone_deaths(obs, state, previous, snapshots):
    # C5 confirmed drone deaths: a drone that vanished while damaged or with an enemy combat unit within 12 and was
    # not seen again for 3 s. Drones briefly vanish inside extractors, so the parent's raw drone_losses (any enemy
    # unit, even an overlord, within 12) counted 8 'losses' in standard games without any real death.
    now = state['now']
    vanished = state['drone_vanished']
    combat = [e for e in obs['enemy_units'] if is_enemy_combat(e)]
    for key, old in previous.items():
        if key in snapshots or old['type'] != 104:
            continue
        if old['hp'] < old['max'] or any(distance2(e, old) <= 144 for e in combat):
            vanished[key] = now
    for key in list(vanished.keys()):
        if key in snapshots:
            vanished.pop(key)
        elif now - vanished[key] >= 3:
            state['drone_deaths'].append(vanished.pop(key))
    state['drone_deaths'] = [t for t in state['drone_deaths'] if now - t <= 60]


def record_enemy_losses(obs, state):
    # Engine kill events are unavailable: a visible enemy army unit that vanished while inside our vision is an estimate.
    # C12: credit needs a completed own attacker (army unit, queen, spine or spore; never overlords or drones)
    # within 9 of the last seen position. Home credit counts townhalls under construction too.
    previous = state.get('enemy_visible', {})
    current = {}
    killed = 0
    killed_home = 0
    towns = [u for u in all_townhalls(obs) if u['build_progress'] > 0]
    core = {}
    for t in state['army']['core']:
        core[t] = True
    killed_core = 0
    for e in obs['enemy_units']:
        if is_enemy_army(e):
            current[str(e['tag'])] = {'x': e['x'], 'y': e['y'], 'value': VALUE.get(str(e['unit_type']), 100)}
    credited = []
    for key, old in previous.items():
        if key in current:
            continue
        killers = [u for u in own_near(obs, old, 9) if u['unit_type'] in KILL_CREDIT and u['build_progress'] >= 1]
        if killers:
            killed += old['value']
            credited.append([key, old['value']])
            if any(u['tag'] in core for u in killers):
                killed_core += old['value']
            if any(distance2(b, old) <= 900 for b in towns):
                killed_home += old['value']
            state['enemy_mobile'].pop(key, None)
    state['enemy_visible'] = current
    # C4: this tick's credited tags (an inference, not engine kills); replaced every tick, read by the launch floor.
    state['tick_enemy_killed_keys'] = credited
    state['tick_enemy_killed'] = killed
    state['tick_enemy_killed_core'] = killed_core
    state['tick_enemy_killed_home'] = killed_home
    if killed:
        estimate = state['estimate']
        estimate['value'] = max(0, estimate['value'] - killed)
        if 'confirmed' in estimate:
            estimate['confirmed'] = max(0, estimate['confirmed'] - killed)


# ---------------------------------------------------------------- C4 launch projection (offence only)

def projection_prior(now):
    # C4: replay-median Harder-AI army value by game second, piecewise linear; 0 before 420 s and after 780 s.
    table = PROJECTION_PRIOR
    if now < table[0][0] or now > table[-1][0]:
        return 0
    for i in range(len(table) - 1):
        left = table[i]
        right = table[i + 1]
        if left[0] <= now <= right[0]:
            span = max(1, right[0] - left[0])
            return left[1] + (right[1] - left[1]) * (now - left[0]) / span
    return table[-1][1]


def projection_town_factor(towns):
    # C4: 1 assumed enemy townhall -> 0.6, 2 -> 0.8, >= 3 -> 1.0.
    if towns <= 1:
        return 0.6
    if towns == 2:
        return 0.8
    return 1.0


def assumed_enemy_towns(obs, state):
    # C4: remembered enemy townhalls, plus the enemy main while it is not remembered and its site was never seen
    # empty; with no remembered townhall at all the count is unknown and taken as 2.
    enemy = enemy_start(obs)
    remembered = [s for s in state['enemy_structures'].values() if s['unit_type'] in TOWNS]
    towns = len(remembered)
    main_known = any(distance2(s, enemy) <= 64 for s in remembered)
    main_seen_empty = state['site_seen'].get(site_key(enemy), {}).get('empty', False)
    if not main_known and not main_seen_empty:
        towns += 1
    if not remembered:
        towns = max(towns, 2)
    return towns


def reconcile_projection_credits(obs, state):
    # C4: add this tick's credited tags; a credit is refunded (removed) when its tag is visible again and expires
    # after PROJECTION_CREDIT_SECONDS. Credits are keyed by enemy tag, so the dict is bounded by live credits.
    credits = state['launch_projection']['credits']
    now = state['now']
    for row in state.get('tick_enemy_killed_keys', []):
        credits[row[0]] = {'value': row[1], 'at': now}
    if not credits:
        return 0
    visible = index(obs)['enemy']
    for key in list(credits.keys()):
        if int(key) in visible or now - credits[key]['at'] > PROJECTION_CREDIT_SECONDS:
            credits.pop(key)
    return sum(r['value'] for r in credits.values())


def projection_floor_suspended(state):
    # C4: no floor in the end game or after >= 2 enemy townhall kills in the last 300 s.
    return state['phase'] == 'end_game' or len(state['enemy_town_kill_times']) >= 2


def update_launch_projection(obs, state):
    # C4: projection = max(estimate, floor), floor = max(0, 0.85 x prior(t) x town_factor - 0.7 x live credits).
    # Used only by ratio/stall/counter launch decisions; defence and production keep the parent estimate.
    proj = state['launch_projection']
    credits_sum = reconcile_projection_credits(obs, state)
    prior = projection_prior(state['now'])
    towns = assumed_enemy_towns(obs, state)
    factor = projection_town_factor(towns)
    floor = 0
    if not projection_floor_suspended(state):
        floor = max(0, PROJECTION_FLOOR_FACTOR * prior * factor - PROJECTION_CREDIT_WEIGHT * credits_sum)
    proj.update(value=max(state['estimate']['value'], floor), floor=floor, prior=prior, town_factor=factor,
                credits_sum=credits_sum, towns=towns)


def update_big_army_sighting(obs, state):
    # C5: time of the latest visible enemy army group of >= 10 supply (units within 12 of one another's seed unit).
    army = [e for e in obs['enemy_units'] if is_enemy_army(e)]
    if enemy_supply(army) < BIG_GROUP_SUPPLY:
        return
    for e in army:
        if enemy_supply(nearby(army, e, 12)) >= BIG_GROUP_SUPPLY:
            state['big_army_seen_at'] = state['now']
            return


# ---------------------------------------------------------------- resources and base model

def mineral_base_assignments(obs, state):
    found = cached(obs, 'mineral_owner')
    if found is not None:
        return found
    patches = index(obs)['minerals']
    towns = operational_townhalls(obs, state)
    coverage = {str(b['tag']): len(nearby(patches, b, 10)) for b in towns}
    mapping = {}
    for patch in patches:
        candidates = nearby(towns, patch, 10)
        if candidates:
            base = min(candidates, key=lambda b: (-coverage[str(b['tag'])], distance2(b, patch), b['tag']))
            mapping[str(patch['tag'])] = base['tag']
    return store(obs, 'mineral_owner', mapping)


def gas_supported(obs, state, gas):
    return (gas['build_progress'] >= 1 and gas['vespene_contents'] > 0 and safe(state, gas, 15)
            and bool(nearby(operational_townhalls(obs, state), gas, 12)))


def operating_extractors(obs, state):
    rows = cached(obs, 'operating_extractors')
    if rows is None:
        rows = [g for g in units(obs, 88) if gas_supported(obs, state, g)]
        store(obs, 'operating_extractors', rows)
    return rows


def update_bases(obs, state):
    patches = index(obs)['minerals']
    ownership = mineral_base_assignments(obs, state)
    bases = []
    for b in operational_townhalls(obs, state):
        local = [p for p in patches if ownership.get(str(p['tag'])) == b['tag']]
        n = len(local)
        good = base_safe(state, b)
        capacity = 16 if n >= 6 else 12 if n >= 4 else 2 * n if n > 2 else 0
        bases.append({'tag': b['tag'], 'x': b['x'], 'y': b['y'], 'patches': [p['tag'] for p in local],
                      'minerals': sum(p['mineral_contents'] for p in local), 'safe': good,
                      'capacity': capacity if good else 0, 'resource_capable': n >= 4,
                      'macro': b['tag'] in state['macro_tags']})
    state['bases'] = bases
    state['usable_bases'] = sum(1 for b in bases if b['resource_capable'] and b['safe'])
    state['mining_bases'] = sum(1 for b in bases if b['resource_capable'])
    state['full_bases'] = sum(1 for b in bases if len(b['patches']) >= 5 and b['minerals'] >= 3000)
    state['remaining_minerals'] = sum(b['minerals'] for b in bases if b['resource_capable'])
    state['mineral_capacity'] = sum(b['capacity'] for b in bases)
    # Capacity ignoring momentary base safety; read only by the post-latch worker target (A8).
    state['raw_mineral_capacity'] = sum(16 if len(b['patches']) >= 6 else 12 if len(b['patches']) >= 4 else 2 * len(b['patches']) if len(b['patches']) > 2 else 0 for b in bases)
    state['gas_capacity'] = 3 * len(operating_extractors(obs, state))
    state['capacity'] = state['mineral_capacity'] + state['gas_capacity']
    for b in bases:
        if b['resource_capable']:
            milestone(state, 'resource_base_' + str(b['tag']), {'patches': len(b['patches'])})


def record_safe_point(obs, state, loc):
    points = state['safe_points']
    if safe(state, loc, 14) and (not points or distance2(loc, points[-1]) >= 36):
        points.append({'x': loc['x'], 'y': loc['y'], 'at': state['now']})
        # Route geometry reads recent safe ground only; older points are superseded.
        state['safe_points'] = points[-24:]


def update_site_visibility(obs, state):
    now = state['now']
    for site in obs['map']['expansions']:
        key = site_key(site)
        if own_near(obs, site, 7):
            enemy_here = any(s['unit_type'] in TOWNS and distance2(s, site) <= 100 for s in state['enemy_structures'].values())
            state['site_seen'][key] = {'at': now, 'empty': not enemy_here}
    for key in list(state['site_failures'].keys()):
        rec = state['site_failures'][key]
        if now > rec['until'] and now - rec['last_at'] > 90:
            state['site_failures'].pop(key)


def prune_unit_records(obs, state):
    alive = index(obs)['own']
    for field in ['commands', 'roles', 'injured', 'queen_roles', 'worker_idle', 'slots', 'bile_at', 'burrow',
                  'detector_orders', 'spacing_steps', 'ling_flanks', 'inject_locks']:
        record = state[field]
        for key in list(record.keys()):
            if int(key) not in alive:
                record.pop(key)
    for key in list(state['heal_locks'].keys()):
        if int(key) not in alive or state['heal_locks'][key] <= state['now']:
            state['heal_locks'].pop(key)
    pending_lurkers = state['lurker_morph']['pending']
    for key in list(pending_lurkers.keys()):
        if int(key) not in alive:
            pending_lurkers.pop(key)
    state['tumors_used'] = [t for t in state['tumors_used'] if t in alive]
    state['army']['core'] = [t for t in state['army']['core'] if t in alive]
    prune_squads(obs, state)
    scouts = state['scouts']
    for name in ['overlord_watch', 'drone']:
        if scouts[name] is not None and scouts[name] not in alive:
            scouts[name] = None
    for field in ['lings', 'overlords', 'patrol']:
        for key in list(scouts[field].keys()):
            if scouts[field][key] not in alive:
                scouts[field].pop(key)
                if field == 'lings':
                    scouts['ling_loss_at'] = state['now']
    for key in list(scouts['ling_targets'].keys()):
        if key not in scouts['lings']:
            scouts['ling_targets'].pop(key)



# ---------------------------------------------------------------- workers, minerals and gas (parent retained)

def valid_mineral_targets(obs, state):
    rows = cached(obs, 'valid_minerals')
    if rows is not None:
        return rows
    ownership = mineral_base_assignments(obs, state)
    bases = {str(b['tag']): b for b in operational_townhalls(obs, state) if safe(state, b, 25)}
    per_base = {}
    for p in index(obs)['minerals']:
        owner = ownership.get(str(p['tag']))
        if owner is not None and str(owner) in bases:
            per_base.setdefault(str(owner), []).append(p)
    rows = [p for key, patches in per_base.items() if len(patches) > 2 for p in patches]
    return store(obs, 'valid_minerals', rows)


def effective_workers(obs, state, include_pending):
    visible = [str(w['tag']) for w in ready(obs, [104, 116])]
    gas_tags = [g['tag'] for g in ready(obs, [88]) if g['vespene_contents'] > 0]
    absent = [key for key, claim in state['claims'].items() if key not in visible
              and claim.get('confirmed') and claim['target'] in gas_tags
              and state['now'] - claim.get('last_seen', -999) <= 12]
    return len(visible) + len(absent) + (pending(obs, state, 104) if include_pending else 0)


def drone_count(obs, state):
    found = cached(obs, 'drones_with_pending')
    if found is None:
        found = store(obs, 'drones_with_pending', effective_workers(obs, state, True))
    return found + index(obs)['added'].get(104, 0)


def gas_load(obs, state, gas):
    confirmed = [key for key, claim in state['claims'].items() if claim['target'] == gas['tag'] and claim.get('confirmed')]
    aggregate = max(0, gas['assigned_harvesters'])
    key = str(gas['tag'])
    departure = state['gas_departures'].get(key)
    if departure and (aggregate < departure['aggregate_before'] or state['now'] - departure['at'] >= 8):
        state['gas_departures'].pop(key)
        departure = None
    load = max(aggregate - int(bool(departure)), len(confirmed))
    if aggregate > len(confirmed):
        state['gas_discrepancy'].setdefault(key, state['now'])
    else:
        state['gas_discrepancy'].pop(key, None)
    transfer = state['gas_transfers'].get(key)
    outstanding = int(bool(transfer and str(transfer['worker']) not in confirmed))
    state['gas_staffing'][key] = {'aggregate': aggregate, 'confirmed': len(confirmed), 'effective': load, 'outstanding': outstanding}
    return load + outstanding


def reconcile_workers(obs, state):
    now = state['now']
    minerals = valid_mineral_targets(obs, state)
    gases = [g for g in ready(obs, [88]) if g['vespene_contents'] > 0]
    valid = minerals + gases
    valid_by_tag = {p['tag']: p for p in valid}
    gas_tags = [g['tag'] for g in gases]
    drones = units(obs, 104)
    visible = {str(w['tag']): True for w in drones}
    mineral_owners = mineral_base_assignments(obs, state)
    building_abilities = [creation(obs, typ) for typ in BUILDINGS]
    kept = {}
    for key, claim in state['claims'].items():
        if claim['target'] not in valid_by_tag:
            continue
        if key in visible or claim['target'] in gas_tags and claim.get('confirmed') and now - claim.get('last_seen', claim['at']) <= 12:
            kept[key] = claim
    state['claims'] = kept
    for w in drones:
        key = str(w['tag'])
        claim = state['claims'].get(key)
        history = state['worker_history'].setdefault(key, {})
        history['last_seen'] = now
        building = any(o['ability_id'] in building_abilities for o in w['orders'])
        if building or state['roles'].get(key) == 'scout':
            state['claims'].pop(key, None)
            continue
        gather = [o for o in w['orders'] if o['ability_id'] in [1183, 3666] and o.get('target')
                  and o['target']['kind'] == 'unit' and o['target']['tag'] in valid_by_tag]
        returning = any(o['ability_id'] in [1184, 3667] for o in w['orders'])
        if gather:
            resource = valid_by_tag[gather[0]['target']['tag']]
            state['claims'][key] = {'target': resource['tag'], 'at': now, 'progress_at': now,
                'anchor': position(w), 'confirmed': True, 'last_seen': now, 'best_distance': distance(w, resource)}
            history.update(last_target=resource['tag'], last_gather=now)
            history['gather_base'] = mineral_owners.get(str(resource['tag'])) if resource['unit_type'] != 88 else None
        elif returning:
            if claim:
                claim.update(progress_at=now, anchor=position(w), last_seen=now)
        elif claim:
            resource = valid_by_tag[claim['target']]
            gap = distance(w, resource)
            if gap <= claim.get('best_distance', gap + 1) - 1:
                claim.update(progress_at=now, anchor=position(w), best_distance=gap)
            claim['last_seen'] = now
            if now - claim['progress_at'] >= 8:
                history['failed_target'] = claim['target']
                state['claims'].pop(key)
        if w['is_idle']:
            state['worker_idle'].setdefault(key, now)
        else:
            state['worker_idle'].pop(key, None)
    for key, transfer in list(state['gas_transfers'].items()):
        gas = next_row(gases, int(key))
        worker = own_unit(obs, transfer['worker'])
        claim = state['claims'].get(str(transfer['worker']))
        acknowledged = claim and claim['target'] == int(key) and claim.get('confirmed')
        aggregate_ack = gas and gas['assigned_harvesters'] > transfer['aggregate_before']
        if aggregate_ack and claim and claim['target'] == int(key):
            claim['confirmed'] = True
        if worker and gas:
            gap = distance(worker, gas)
            if gap <= transfer['best_distance'] - 1:
                transfer.update(best_distance=gap, progress_at=now)
        latest = state['commands'].get(str(transfer['worker']), {})
        contradicted = bool(worker and any(o['ability_id'] in building_abilities for o in worker['orders'])
                            or latest.get('at', -999) > transfer['at'] and latest.get('target') != {'kind': 'unit', 'tag': int(key)})
        if not gas or acknowledged or aggregate_ack or contradicted or now - transfer['progress_at'] >= 8:
            state['gas_transfers'].pop(key)
            if not acknowledged and not aggregate_ack and claim and not claim.get('confirmed'):
                state['claims'].pop(str(transfer['worker']), None)
    state['worker_history'] = {k: v for k, v in state['worker_history'].items() if k in visible or k in state['claims']}
    gas_keys = [str(g['tag']) for g in gases]
    for field in ['gas_staffing', 'gas_discrepancy', 'gas_departures', 'gas_targets']:
        for key in list(state[field].keys()):
            if key not in gas_keys:
                state[field].pop(key)
    for gas in gases:
        gas_load(obs, state, gas)


def selected_gas_targets(obs, state, gases):
    # E3: parent staffing floors, plus the plan's flood rule (gas>1500, minerals<400 for 20 s -> 1 per extractor)
    # and refill to 3 when a gas item is waiting and vespene < 150.
    now = state['now']
    workers = effective_workers(obs, state, False)
    if obs['vespene'] > 400 and obs['minerals'] < 200 and not tech(obs, 100):
        if state['gas_imbalance_since'] is None:
            state['gas_imbalance_since'] = now
    elif obs['vespene'] <= 250 or obs['minerals'] >= 300:
        state['gas_imbalance_since'] = None
    if obs['vespene'] > 1500 and obs['minerals'] < 400:
        if state['gas_flood_since'] is None:
            state['gas_flood_since'] = now
    elif obs['vespene'] < 1000 or obs['minerals'] >= 600:
        state['gas_flood_since'] = None
    targets = state['gas_targets']
    selected = sorted(gases, key=lambda g: g['tag'])
    minerals_available = bool(valid_mineral_targets(obs, state))
    budget = max(0, workers - 12) if minerals_available else 3 * len(gases)
    for position_index, gas in enumerate(selected):
        key = str(gas['tag'])
        floor = [12, 16, 20, 24, 30, 34, 40, 46][min(position_index, 7)]
        allowed = min(3, max(0, workers - floor - 3 * position_index)) if budget else 0
        if not minerals_available:
            allowed = 3
        targets[key] = min(targets.get(key, allowed), allowed, budget)
        budget -= targets[key]
    waiting_gas = state['ledger'].get('reserved_gas', 0) > obs['vespene'] or bool(state.get('gas_item_waiting'))
    if state['gas_flood_since'] is not None and now - state['gas_flood_since'] >= 20:
        for gas in selected:
            targets[str(gas['tag'])] = min(targets[str(gas['tag'])], 1)
    elif state['econ_rebuild']['active'] and state['econ_rebuild']['gas_cap']:
        # C3: during the rebuild, > 300 gas with < 100 minerals keeps at most 2 workers per extractor until gas < 150.
        for gas in selected:
            targets[str(gas['tag'])] = min(targets[str(gas['tag'])], 2)
    elif now >= state['gas_adjust_at']:
        if state['gas_imbalance_since'] is not None and now - state['gas_imbalance_since'] >= 10 and not waiting_gas:
            choices = [g for g in reversed(selected) if targets[str(g['tag'])] > 1]
            if choices:
                targets[str(choices[0]['tag'])] = 1
                state['gas_adjust_at'] = now + 10
        elif obs['vespene'] < 150 or waiting_gas:
            for position_index, gas in enumerate(selected):
                key = str(gas['tag'])
                floor = [12, 16, 20, 24, 30, 34, 40, 46][min(position_index, 7)]
                if targets[key] < 3 and (not minerals_available or workers - sum(targets.values()) - 1 >= floor):
                    targets[key] += 1
            state['gas_adjust_at'] = now + 10
    state['gas_targets'] = {str(g['tag']): targets[str(g['tag'])] for g in selected}
    state['gas_capacity'] = sum(state['gas_targets'].values())
    state['capacity'] = state.get('mineral_capacity', 0) + state['gas_capacity']
    return state['gas_targets']


def assign_harvester(obs, state, out, worker, resource, loads):
    key = str(worker['tag'])
    old = state['claims'].get(key)
    if not command(obs, state, out, worker, 'gather', target(resource), False):
        return False
    if old and key in loads.get(str(old['target']), []):
        loads[str(old['target'])].remove(key)
    loads[str(resource['tag'])].append(key)
    state['claims'][key] = {'target': resource['tag'], 'at': state['now'], 'progress_at': state['now'],
        'anchor': position(worker), 'confirmed': False, 'last_seen': state['now'], 'best_distance': distance(worker, resource)}
    if resource['unit_type'] == 88:
        state['gas_transfers'][str(resource['tag'])] = {'worker': worker['tag'], 'at': state['now'],
            'aggregate_before': resource['assigned_harvesters'], 'best_distance': distance(worker, resource), 'progress_at': state['now']}
    return True


def transfer_to_new_mining_base(obs, state, out, minerals, loads, transferred):
    # E7: fill a new resource base from saturated or depleted bases.
    if state['now'] < state['next_transfer'] or state['home']['quiet'] < 15:
        return transferred
    extractor_tags = [g['tag'] for g in operating_extractors(obs, state)]
    drones = [w for w in units(obs, 104) if state['roles'].get(str(w['tag'])) == 'miner' and available_actor(state, w)
              and not any(o['ability_id'] in [1184, 3667] for o in w['orders'])]
    for base in state['bases']:
        if not base['resource_capable'] or not base['safe']:
            continue
        claims_here = sum(len(loads.get(str(tag), [])) for tag in base['patches'])
        if claims_here >= 8:
            continue
        targets = [p for p in minerals if p['tag'] in base['patches'] and len(loads[str(p['tag'])]) < 2]
        donors = [w for w in drones if distance2(w, base) > 225 and state['claims'].get(str(w['tag']), {}).get('target') not in base['patches']]
        for worker in sorted(donors, key=lambda w: (distance2(w, base), w['tag'])):
            if transferred >= 4 or claims_here >= 8 or not targets:
                break
            claim = state['claims'].get(str(worker['tag']))
            if claim and claim['target'] in extractor_tags:
                continue
            source = [b for b in state['bases'] if claim and claim['target'] in b['patches']]
            # Donors come from over-saturated (>2 per patch) or depleted (<=2 patches) bases, or are unclaimed.
            if source and len(source[0]['patches']) > 2 and sum(len(loads.get(str(tag), [])) for tag in source[0]['patches']) <= 2 * len(source[0]['patches']):
                continue
            patch = min(targets, key=lambda p: (len(loads[str(p['tag'])]), distance2(worker, p), p['tag']))
            if not safe(state, toward(obs, worker, patch, min(8, distance(worker, patch)), 0), 14):
                continue
            if assign_harvester(obs, state, out, worker, patch, loads):
                transferred += 1
                claims_here += 1
                targets = [p for p in targets if len(loads[str(p['tag'])]) < 2]
    return transferred


def refill_selected_gas(obs, state, out, minerals, gases, loads, gas_targets, transferred):
    mineral_tags = [p['tag'] for p in minerals]
    miners = [w for w in units(obs, 104) if state['roles'].get(str(w['tag'])) == 'miner'
              and state['claims'].get(str(w['tag']), {}).get('target') in mineral_tags and safe(state, w, 10)]
    mineral_workers = len(miners)
    for position_index, gas in enumerate(gases):
        key = str(gas['tag'])
        floor = [12, 16, 20, 24, 30, 34, 40, 46][min(position_index, 7)]
        if gas_load(obs, state, gas) >= gas_targets.get(key, 0) or key in state['gas_transfers']:
            continue
        for worker in sorted(miners, key=lambda w: (distance2(w, gas), w['tag'])):
            if mineral_workers <= floor:
                break
            claim = state['claims'].get(str(worker['tag']))
            if not claim or claim['target'] not in mineral_tags or not available_actor(state, worker):
                continue
            if not any(o['ability_id'] in [1183, 3666] for o in worker['orders']) or any(o['ability_id'] in [1184, 3667] for o in worker['orders']):
                continue
            long_transfer = distance2(worker, gas) > 225
            if long_transfer and (state['now'] < state['next_transfer'] or transferred >= 4):
                continue
            if assign_harvester(obs, state, out, worker, gas, loads):
                mineral_workers -= 1
                transferred += int(long_transfer)
                break
    return transferred


def emergency_worker_surround(obs, state, out):
    home_point = state['home']['point']
    if not home_point or not state['home_damage']:
        return
    enemies = [e for e in nearby(obs['enemy_units'], home_point, 10) if not e['is_flying'] and is_enemy_army(e)]
    if not 1 <= len(enemies) <= 2 or any(e['unit_type'] not in [105] for e in enemies):
        return
    if any(e['unit_type'] in [9, 688, 502, 503] for e in nearby(obs['enemy_units'], home_point, 14)):
        return
    workers = [u for u in nearby(ready(obs, [104]), home_point, 8) if state['roles'].get(str(u['tag'])) == 'miner'
               and health(u) >= 0.7 and available_actor(state, u) and not any(o['ability_id'] in [1184, 3667] for o in u['orders'])]
    if len(workers) < 2 * len(enemies) or not operational_townhalls(obs, state):
        return
    for worker in sorted(workers, key=lambda u: distance2(u, home_point))[:6]:
        command(obs, state, out, worker, 'attack', target(nearest(enemies, worker)), False)
        state['roles'][str(worker['tag'])] = 'worker_defense'


def safe_home_point(obs, state, loc):
    bases = [b for b in state['bases'] if b['safe']]
    return position(nearest(bases, loc)) if bases else toward(obs, obs['map']['start'], obs['map']['center'], -5, 0)


def evacuate_abandoned_base(obs, state, out):
    # C1 fall_back: drones at the threatened base leave for the next safe base (only when one exists elsewhere).
    defense = state['home'].get('defense')
    if state['army']['mode'] != 'defend' or not defense or defense['decision'] != 'fall_back':
        return
    base = own_unit(obs, defense.get('base'))
    if base is None:
        return
    for worker in nearby(units(obs, 104), base, 10):
        key = str(worker['tag'])
        if key in state['evacuations'] or state['roles'].get(key) in ['builder', 'scout'] or not available_actor(state, worker):
            continue
        goal = safe_home_point(obs, state, worker)
        if distance2(goal, base) <= 100:
            continue
        evacuate_worker(obs, state, out, worker)


def harvest_actions(obs, state):
    out = []
    evacuate_abandoned_base(obs, state, out)
    emergency_worker_surround(obs, state, out)
    minerals = valid_mineral_targets(obs, state)
    gases = operating_extractors(obs, state)
    resources = minerals + gases
    by_tag = {p['tag']: p for p in resources}
    loads = {str(p['tag']): [] for p in resources}
    for key, claim in state['claims'].items():
        if str(claim['target']) in loads:
            loads[str(claim['target'])].append(key)
    targets = selected_gas_targets(obs, state, gases)
    transferred = 0
    gas_removed = []
    workers = sorted(units(obs, 104), key=lambda w: (not w['is_idle'], w['tag']))
    for worker in workers:
        key = str(worker['tag'])
        if state['roles'].get(key) in ['builder', 'scout', 'evacuating'] or not available_actor(state, worker):
            continue
        if not safe(state, worker, 10):
            state['roles'][key] = 'evacuating_now'
            command(obs, state, out, worker, 'move', safe_home_point(obs, state, worker), True)
            state['claims'].pop(key, None)
            continue
        state['roles'][key] = 'miner'
        if any(o['ability_id'] in [1184, 3667] for o in worker['orders']):
            continue
        claim = state['claims'].get(key)
        assigned = by_tag.get(claim['target']) if claim else None
        gas = bool(assigned and assigned['unit_type'] == 88)
        load = gas_load(obs, state, assigned) if gas else len(loads.get(str(assigned['tag']), [])) if assigned else 0
        limit = targets.get(str(assigned['tag']), 2) if assigned else 0
        keep = assigned and load <= limit
        if gas and (assigned['tag'] in gas_removed or str(assigned['tag']) in state['gas_departures']) and not worker['is_idle']:
            continue
        if keep and not worker['is_idle']:
            continue
        choices = [assigned] if keep else []
        if not choices:
            choices = [p for p in minerals if len(loads[str(p['tag'])]) - int(key in loads[str(p['tag'])]) < 2]
            if not choices:
                choices = [g for g in gases if gas_load(obs, state, g) < targets.get(str(g['tag']), 0) and str(g['tag']) not in state['gas_transfers']]
            if not choices and worker['is_idle']:
                choices = minerals
        if not choices:
            continue
        failed = state['worker_history'].get(key, {}).get('failed_target')
        choices.sort(key=lambda p: (p['tag'] == failed, distance2(worker, p), p['tag']))
        chosen = choices[0]
        long_transfer = distance2(worker, chosen) > 225
        if long_transfer and (state['now'] < state['next_transfer'] or transferred >= 4):
            continue
        if assign_harvester(obs, state, out, worker, chosen, loads):
            transferred += int(long_transfer)
            if gas and chosen['tag'] != assigned['tag']:
                gas_removed.append(assigned['tag'])
                state['gas_departures'][str(assigned['tag'])] = {'worker': worker['tag'], 'at': state['now'], 'aggregate_before': assigned['assigned_harvesters']}
    transferred = transfer_to_new_mining_base(obs, state, out, minerals, loads, transferred)
    transferred = refill_selected_gas(obs, state, out, minerals, gases, loads, targets, transferred)
    if transferred:
        state['next_transfer'] = state['now'] + 5
    return result(state, out)


# ---------------------------------------------------------------- observe_world leaf

def observe_world(obs, state):
    state['now'] = obs['game_seconds']
    index(obs)
    state['ledger'] = {'minerals': obs['minerals'], 'gas': obs['vespene'], 'supply': max(0, obs['supply_left']),
                       'actors': [], 'reserved_minerals': 0, 'reserved_gas': 0, 'reservation': None, 'reserved_supply': 0}
    state['task_outcomes'] = {}
    state['blockers'] = {}
    state['gas_item_waiting'] = False
    record_town_losses(obs, state)
    reconcile_requests(obs, state)
    reconcile_builds(obs, state)
    reconcile_morph_lineage(obs, state)
    remember_enemies(obs, state)
    record_damage(obs, state)
    record_enemy_losses(obs, state)
    reconcile_abilities(obs, state)
    update_estimate(obs, state)
    update_launch_projection(obs, state)
    update_big_army_sighting(obs, state)
    update_composition(obs, state)
    update_bases(obs, state)
    reconcile_workers(obs, state)
    update_site_visibility(obs, state)
    prune_unit_records(obs, state)
    for typ in [89, 126, 88, 97, 110, 100, 91, 90, 107, 129, 504, 502, 94, 101]:
        if ready(obs, [typ]):
            milestone(state, 'ready_' + str(typ), len(ready(obs, [typ])))
    starved = bool(tech(obs, 89) and operational_townhalls(obs, state) and obs['minerals'] >= 150 and not units(obs, 151))
    elapsed = max(0, state['now'] - state['previous_tick'])
    state['starved_samples'].append({'at': state['now'], 'duration': elapsed if starved else 0})
    state['starved_samples'] = [r for r in state['starved_samples'] if state['now'] - r['at'] <= 60]
    state['previous_tick'] = state['now']
    return result(state, [])



# ---------------------------------------------------------------- strategic assessment (choose_plan)

ENEMY_SUPPLY = {'105': 0.5, '9': 0.5, '110': 2, '118': 2, '688': 3, '107': 2, '117': 2, '502': 3, '503': 3, '126': 2,
                '108': 2, '112': 2, '109': 6, '111': 2, '127': 2, '494': 3, '493': 3, '114': 4, '499': 3}


def enemy_supply(rows):
    return sum(ENEMY_SUPPLY.get(str(e['unit_type']), 0) for e in rows)


def home_assessment(obs, state):
    # D1: any enemy army unit within 25 of one of our townhalls is a home threat.
    home = state['home']
    now = state['now']
    towns = [u for u in all_townhalls(obs) if u['build_progress'] > 0]
    drones = units(obs, 104)
    threats = []
    for e in obs['enemy_units']:
        if e['is_structure'] or e['unit_type'] in HARMLESS:
            continue
        if not any(distance2(e, b) <= 625 for b in towns):
            continue
        if e['unit_type'] in WORKERS and not any(distance2(e, w) <= 9 for w in drones):
            continue
        threats.append(e)
    home['enemies'] = [e['tag'] for e in threats]
    if threats or state['home_damage']:
        if now - home['last_threat'] > 15:
            home['defense_start'] = {'at': now, 'estimate': state['estimate']['value'], 'killed': 0, 'lost': 0}
        home['last_threat'] = now
    home['quiet'] = now - home['last_threat']
    base = towns[0] if towns else obs['map']['start']
    location = center(threats, base) if threats else None
    home['point'] = location
    defense = home.get('defense_start')
    if defense:
        defense['killed'] += state.get('tick_enemy_killed', 0)
        defense['lost'] += state.get('tick_own_lost', 0)
    if location:
        local = [u for u in nearby(army_units(obs), location, 16) if state['roles'].get(str(u['tag'])) not in ['scout', 'morph']]
        static = nearby(ready(obs, [126, 98, 99]), location, 14)
        assessment = assess(obs, state, local + static, threats)
        # group_ratio (4-ling home group + static) is a diagnostic only since C1; it never drives movement.
        home_group = [u for u in local if state['roles'].get(str(u['tag'])) == 'home'] + static
        group_assessment = assess(obs, state, home_group, threats)
        home['ratio'] = assessment['ratio']
        home['group_ratio'] = group_assessment['ratio']
        home['air'] = assessment['air']
        home['air_ratio'] = assessment['air_ratio']
        home['value'] = assessment['enemy_total']
        home['supply'] = enemy_supply([e for e in threats if is_enemy_army(e)])
        full = full_force_assessment(obs, state, threats, towns)
        town_hit = any(e['type'] in TOWNS for e in state['damage_events'] if own_unit(obs, e['tag']))
        # C1: recall the main army when the whole home force (not the 4-ling group) is insufficient.
        home['recall'] = bool(full['ratio'] < 1.2 and home['value'] > 0 or town_hit and home['value'] > full['own_power'])
        home['pressure'] = bool(home['value'] > 0 and assessment['ratio'] < 1.5 or state['home_damage'])
    else:
        home.update(ratio=999, group_ratio=999, air=0, air_ratio=999, value=0, supply=0, recall=False,
                    pressure=bool(state['home_damage']), full_ratio=999, threat_base=None, spines_alive=0,
                    threat_supply=0, defenders=0)
        home['anchor'] = None
    if home['pressure']:
        home['pressure_at'] = now
    home['pressured'] = now - home.get('pressure_at', -999) < 15
    update_preposition(obs, state, towns)
    update_defense_decision(obs, state)


def remembered_home_threats(obs, state, towns):
    # C1: enemy army seen <= 10 s ago within 30 of an own townhall that is not visible this tick.
    now = state['now']
    visible = index(obs)['enemy']
    return [e for e in state['enemy_mobile'].values() if e.get('army') and e['tag'] not in visible
            and now - e['seen'] <= 10 and any(distance2(e, b) <= 900 for b in towns)]


def defense_anchor(obs, state, base, threat_point):
    # C2: 3 tiles behind the centroid of the base's spines (toward the Hatchery); without spines 4 tiles from the
    # Hatchery toward the threat. With the natural gone, a threat outside the main is met at the main ramp top.
    start = obs['map']['start']
    own_nat = enemy_sites(obs)['own_natural']
    main = nearest(operational_townhalls(obs, state) or [base], start)
    natural = own_natural_town(obs, state)
    if natural is None and main and base['tag'] == main['tag'] and distance2(threat_point, main) > 144:
        anchor = toward(obs, start, own_nat, 10, 0)
    else:
        spines = nearby(ready(obs, [98]), base, 9)
        if spines:
            anchor = toward(obs, center(spines, base), base, 3, 0)
        else:
            anchor = toward(obs, base, threat_point, 4, 0)
    return point(obs, round(anchor['x'] * 2) / 2, round(anchor['y'] * 2) / 2)


def inner_anchor(obs, state, base):
    # C1 fall_back: natural anchor -> main ramp top -> main Hatchery, as one group.
    start = obs['map']['start']
    own_nat = enemy_sites(obs)['own_natural']
    main = nearest(operational_townhalls(obs, state), start)
    ramp = toward(obs, start, own_nat, 10, 0)
    natural = own_natural_town(obs, state)
    if main and base and base['tag'] == main['tag']:
        return toward(obs, main, own_nat, -2, 0)
    if natural and base and base['tag'] == natural['tag']:
        return ramp
    current = state['home'].get('anchor')
    if current and distance2(current, ramp) <= 9:
        return toward(obs, main or start, own_nat, -2, 0)
    if natural and natural['build_progress'] >= 1:
        return defense_anchor(obs, state, natural, state['home'].get('point') or position(natural))
    return ramp


def full_force_assessment(obs, state, threats, towns):
    # C1: defenders = army units (main/home/reinforcement, and injured units that fight in defend mode) within 35 of
    # the defence anchor, queens within 15 of it, spines/spores within 8 of the threatened base or of the anchor.
    # Threats = visible home enemies plus remembered threats (<= 10 s, within 30 of a townhall).
    home = state['home']
    remembered = remembered_home_threats(obs, state, towns)
    rows = threats + remembered
    focus = center(rows, obs['map']['start'])
    base = nearest(towns, focus) if towns else None
    if base is None:
        home.update(full_ratio=0, threat_base=None, spines_alive=0, threat_supply=enemy_supply(rows), defenders=0)
        home['anchor'] = None
        return {'ratio': 0, 'own_power': 0}
    anchor = defense_anchor(obs, state, base, focus)
    army = [u for u in nearby(army_units(obs), anchor, 35)
            if state['roles'].get(str(u['tag'])) in ['main', 'home', 'reinforcement', 'injured'] and not is_morphing(u, state)]
    queens = nearby(ready(obs, [126]), anchor, 15)
    static = [u for u in ready(obs, [98, 99]) if distance2(u, base) <= 64 or distance2(u, anchor) <= 64]
    allies = army + queens + static
    assessment = assess(obs, state, allies, rows)
    spines = len([u for u in ready(obs, [98]) if distance2(u, base) <= 64 or distance2(u, anchor) <= 64])
    home.update(full_ratio=assessment['ratio'], threat_base=base['tag'], spines_alive=spines,
                threat_supply=enemy_supply([e for e in rows if is_enemy_army(e)]), defenders=len(allies))
    home['anchor'] = anchor
    home['threat_point'] = focus
    return {'ratio': assessment['ratio'], 'own_power': assessment['own_total']}


def update_preposition(obs, state, towns):
    # C2 pre-position: an enemy army >= 6 supply within 45 of our natural that is not yet within 25 of a townhall.
    home = state['home']
    natural = own_natural_town(obs, state)
    if natural is None or home['enemies']:
        return
    group = [e for e in obs['enemy_units'] if is_enemy_army(e) and distance2(e, natural) <= 2025]
    if enemy_supply(group) < 6 or any(distance2(e, b) <= 625 for e in group for b in towns):
        return
    home['preposition_at'] = state['now']
    home['threat_point'] = center(group, natural)
    home['threat_base'] = natural['tag']
    home['anchor'] = defense_anchor(obs, state, natural, home['threat_point'])
    home['threat_supply'] = enemy_supply(group)


def preposition_active(state):
    return state['now'] - state['home'].get('preposition_at', -999) < 5


def update_defense_decision(obs, state):
    # C1: one decision for every defender: hold_fight (full_ratio >= 0.5, or >= 0.35 with >= 2 spines alive at the
    # threatened base) or fall_back. Changes at most once per 5 s unless full_ratio moved >= 0.4 since the last change.
    home = state['home']
    now = state['now']
    if home['anchor'] is None or not (home['enemies'] or preposition_active(state) or state['army']['mode'] == 'defend'):
        if home.get('defense') and state['army']['mode'] != 'defend':
            home['defense'] = None
        return
    ratio = min(999, home['full_ratio'])
    wanted = 'hold_fight' if ratio >= HOLD_RATIO or ratio >= HOLD_RATIO_WITH_SPINES and home['spines_alive'] >= 2 else 'fall_back'
    defense = home.get('defense')
    if defense is None:
        defense = {'decision': None, 'at': -999, 'ratio': ratio, 'changed_ratio': ratio}
        home['defense'] = defense
    if wanted != defense['decision']:
        settled = now - defense['at'] >= DEFENSE_HYSTERESIS_SECONDS
        # The >= 0.4 ratio-jump bypass still keeps a 3 s dwell, so a force flickering in and out of view cannot flip
        # every defender between move and attack on consecutive ticks (plan check: no alternation within 3 s).
        jump = abs(min(ratio, 5) - min(defense['changed_ratio'], 5)) >= DEFENSE_RATIO_JUMP and now - defense['at'] >= DEFENSE_JUMP_DWELL
        if defense['decision'] is None or settled or jump:
            defense.update(decision=wanted, at=now, changed_ratio=ratio)
            log_event(state, 'defense_decision', {'decision': wanted, 'full_ratio': round(min(ratio, 99), 2),
                      'anchor': [home['anchor']['x'], home['anchor']['y']], 'threat_supply': home.get('threat_supply', 0)})
    defense.update(ratio=ratio, anchor=home['anchor'], base=home['threat_base'])


def classify_early_build(obs, state):
    # BO12/A0-A2: classify from timestamped facts; before 4:30 a classification only moves toward caution.
    now = state['now']
    facts = state['facts']
    signals = []
    natural = facts.get('enemy_natural')
    # Natural absence is evaluated at classification time (2:45): a 2:10 sighting before a 2:24 hatchery is not
    # evidence; the latest observation must still be 'absent'. Warren/nest/army signals act immediately.
    if natural and natural['status'] == 'absent' and natural['at'] >= 130 and 165 <= now < 270:
        signals.append('enemy_natural_absent_at_' + str(int(natural['at'])))
    if facts.get('warren_seen_at', 999) < 165:
        signals.append('roach_warren_seen_at_' + str(int(facts['warren_seen_at'])))
    if facts.get('bane_nest_seen_at', 999) < 195:
        signals.append('baneling_nest_seen_at_' + str(int(facts['bane_nest_seen_at'])))
    if facts.get('early_lings_seen', 0) >= 8 or facts.get('early_roaches_seen', 0) >= 3:
        signals.append('early_army_outside_main_' + str(facts.get('early_lings_seen', 0)) + 'l_' + str(facts.get('early_roaches_seen', 0)) + 'r')
    current = state['early_build']
    # BO13S is entered at most once per game: after an exit, later waves are handled by A8, never by re-latching.
    if signals and now <= 270 and current != 'one_base_aggression' and state['safety'].get('exited_at') is None:
        state.update(early_build='one_base_aggression', early_evidence=signals, early_build_at=now)
        state['safety'].update(active=True, since=now, exit_reason=None, counted={}, entered_value=0, killed_value=0,
                               quiet_since=None)
        milestone(state, 'safety_latch_entered', {'evidence': signals, 'facts': early_fact_summary(state)})
        milestone(state, 'early_build_classified', {'build': 'one_base_aggression', 'evidence': signals})
        return
    if current is None and now >= 165:
        informed = any(k in facts for k in ['enemy_natural', 'pool_seen_at', 'enemy_main_seen_at', 'warren_seen_at', 'enemy_extractors'])
        if not informed:
            state.update(early_build='incomplete', early_evidence=['no_enemy_facts_by_2_45'], early_build_at=now)
        elif facts.get('enemy_third_at', 999) < 240:
            state.update(early_build='economic', early_evidence=['enemy_third_at_' + str(int(facts['enemy_third_at']))], early_build_at=now)
        else:
            state.update(early_build='standard', early_evidence=['natural_' + str(facts.get('enemy_natural', {}).get('status', 'unknown'))], early_build_at=now)
        milestone(state, 'early_build_classified', {'build': state['early_build'], 'evidence': state['early_evidence'],
                                                    'facts': early_fact_summary(state)})
    elif current in ['standard', 'incomplete'] and facts.get('enemy_third_at', 999) < 240:
        state.update(early_build='economic', early_evidence=state['early_evidence'] + ['enemy_third_at_' + str(int(facts['enemy_third_at']))])


def early_fact_summary(state):
    # C1 trace diagnostics: the facts behind a classification, for post-game comparison with replay builds.
    facts = state['facts']
    keys = ['enemy_natural', 'natural_absent_since', 'pool_seen_at', 'warren_seen_at', 'bane_nest_seen_at',
            'enemy_extractors', 'early_lings_seen', 'early_roaches_seen', 'enemy_main_seen_at', 'enemy_third_at']
    return {k: facts[k] for k in keys if k in facts}


def safety_active(state):
    return bool(state['safety']['active'])


def latch_exited(state):
    return state['safety'].get('exited_at') is not None


def home_combat_supply(obs):
    # C2 home-quiet measure: enemy combat supply (workers, overlords, overseers and changelings excluded) within 25
    # of any own townhall, including townhalls under construction. Only currently visible units count.
    rows = cached(obs, 'home_combat_supply')
    if rows is None:
        towns = [u for u in all_townhalls(obs) if u['build_progress'] > 0]
        inside = [e for e in obs['enemy_units'] if is_enemy_army(e) and any(distance2(e, b) <= 625 for b in towns)]
        rows = store(obs, 'home_combat_supply', {'supply': enemy_supply(inside), 'units': inside})
    return rows


def home_defense_power(obs, state):
    # X2: own home power (M2 model): army units, queens and spines/spores within 30 of an own townhall.
    towns = [u for u in all_townhalls(obs) if u['build_progress'] > 0]
    rows = [u for u in army_units(obs) + ready(obs, [126, 98, 99]) if any(distance2(u, b) <= 900 for b in towns)]
    return gather_power(obs, state, rows, True)


def update_attack_ledger(obs, state, inside):
    # C12: each enemy army tag adds its value once per latch episode, even after leaving memory and returning.
    # 'counted' is bounded by the latch lifetime: it is cleared on exit (exit_safety_latch).
    s = state['safety']
    for e in inside:
        key = str(e['tag'])
        if key not in s['counted']:
            s['counted'][key] = VALUE.get(str(e['unit_type']), 100)
            s['entered_value'] += s['counted'][key]
    s['killed_value'] += state.get('tick_enemy_killed_home', 0)


def update_safety_latch(obs, state):
    # BO13S completion (CR-01): the latch is a short insurance window that ends at the FIRST of X1-X4.
    s = state['safety']
    if not s['active']:
        return
    now = state['now']
    home = home_combat_supply(obs)
    update_attack_ledger(obs, state, home['units'])
    # Home quiet: <= 1 enemy combat supply within 25 of every own townhall; remembered threats do not count.
    if home['supply'] > 1:
        s['quiet_since'] = None
    elif s['quiet_since'] is None:
        s['quiet_since'] = now
    quiet = now - s['quiet_since'] if s['quiet_since'] is not None else -1
    roaches = len(ready(obs, [110]))
    estimate = state['estimate']['value']
    reason = None
    detail = {'quiet': round(quiet, 1), 'roaches': roaches, 'entered_value': s['entered_value'],
              'killed_value': s['killed_value'], 'estimate': round(estimate)}
    if s['entered_value'] >= 150 and quiet >= 40 and roaches >= 8:
        reason = 'X1_hold_confirmed'
    elif quiet >= 20 and roaches >= 10:
        power_home = home_defense_power(obs, state)
        detail['home_power'] = round(power_home)
        if power_home >= 1.2 * max(1, estimate):
            reason = 'X2_stronger'
    if reason is None:
        if now >= 360 and quiet >= 10:
            reason = 'X3_deadline_6_00_quiet'
        elif (state['facts'].get('enemy_natural_drones', 0) >= 12 or 'enemy_third_at' in state['facts']) and roaches >= 10:
            reason = 'X4_enemy_greedy'
    gate = latch_exit_gate(obs, state)
    detail.update(home_supply_40=gate['visible_supply'], remembered_supply_40=gate['remembered_supply'],
                  production_mode=state['production_mode'])
    if now >= 450:
        # C4/CR-01: the 7:30 deadline always ends the latch, wave or not.
        exit_safety_latch(obs, state, 'X3_deadline_7_30', dict(detail, gated_reason=reason))
        return
    if reason and not gate['quiet']:
        # C4: no exit while a wave is present or was seen in the last 20 s, or production is army-only.
        milestone(state, 'latch_exit_blocked_by_wave', dict(detail, reason=reason))
        return
    if reason:
        exit_safety_latch(obs, state, reason, detail)


def latch_exit_gate(obs, state):
    # C4: visible enemy army within 40 of any own townhall (< 4 supply), the same for army remembered there in the
    # last 20 s, and production_mode != army_only.
    now = state['now']
    towns = [u for u in all_townhalls(obs) if u['build_progress'] > 0]
    visible = [e for e in obs['enemy_units'] if is_enemy_army(e) and any(distance2(e, b) <= 1600 for b in towns)]
    tags = index(obs)['enemy']
    remembered = [e for e in state['enemy_mobile'].values() if e.get('army') and e['tag'] not in tags
                  and now - e['seen'] <= 20 and any(distance2(e, b) <= 1600 for b in towns)]
    visible_supply = enemy_supply(visible)
    remembered_supply = enemy_supply(remembered)
    quiet = visible_supply + remembered_supply < 4 and state['production_mode'] != 'army_only'
    return {'quiet': quiet, 'visible_supply': visible_supply, 'remembered_supply': remembered_supply}


def exit_safety_latch(obs, state, reason, detail):
    # BO13X starts on this tick: every latch restriction reads safety.active, so all of them lift together.
    s = state['safety']
    now = state['now']
    s.update(active=False, exit_reason=reason, exited_at=now, counted={}, quiet_since=None,
             natural_missing_at_exit=own_natural_town(obs, state) is None)
    detail = dict(detail, natural_missing=s['natural_missing_at_exit'])
    milestone(state, 'safety_latch_exit', dict(detail, reason=reason))
    # BO13X(7)/M3d: a counter-push is allowed only after X1/X2 with >= 12 roaches; launch_check still needs ratio 1.3.
    if reason in ['X1_hold_confirmed', 'X2_stronger'] and detail['roaches'] >= 12:
        state['army']['counter_until'] = now + 20
    # C2: the economic rebuild starts on the exit tick (the latch logic above is the parent's, unchanged).
    enter_econ_rebuild(obs, state, reason)


# ---------------------------------------------------------------- C2 post-latch economic rebuild

def completed_drones(obs, state):
    # Completed drones only (eggs excluded; drones inside extractors counted): the rebuild exit and gates read this.
    found = cached(obs, 'completed_drones')
    if found is None:
        found = store(obs, 'completed_drones', effective_workers(obs, state, False))
    return found


def rebuild_active(state):
    return bool(state['econ_rebuild']['active'])


def rebuild_gate_open(state, drones):
    # True when the rebuild does not hold an item back: rebuild inactive or completed drones >= the gate.
    return not rebuild_active(state) or state['econ_rebuild']['drones'] >= drones


def enter_econ_rebuild(obs, state, reason):
    # C2: entered on the latch exit tick (any exit reason) when completed drones < 34 and before 10:00.
    rec = state['econ_rebuild']
    drones = completed_drones(obs, state)
    if rec['active'] or drones >= REBUILD_DRONES or state['now'] >= REBUILD_UNTIL:
        return False
    # The latch exit gate (visible + 20 s remembered enemy army < 4 supply within 40, no army_only) already certifies
    # the ladder's quiet condition, so a gated exit starts the ladder on the exit tick; the 7:30 deadline exit, which
    # ignores the gate, waits for 5 s of quiet.
    quiet = latch_exit_gate(obs, state)['quiet'] and enemy_army_supply_near_towns(obs, 40) < 4
    rec.update(active=True, since=state['now'], reason=reason, suspended=False, suspended_at=None, resumes=0,
               suspensions=0, quiet_since=state['now'] - REBUILD_QUIET_SECONDS if quiet else None, exited_at=None,
               exit_reason=None, entries=rec['entries'] + 1, drones=drones, gas_cap=False)
    log_event(state, 'econ_rebuild_enter', {'reason': reason, 'drones': drones, 'larvae': len(units(obs, 151)),
                                            'minerals': obs['minerals'], 'gas': obs['vespene'],
                                            'natural_missing': state['safety'].get('natural_missing_at_exit', False)})
    return True


def exit_econ_rebuild(obs, state, reason):
    rec = state['econ_rebuild']
    rec.update(active=False, exited_at=state['now'], exit_reason=reason, suspended=False, suspended_at=None,
               quiet_since=None, gas_cap=False)
    log_event(state, 'econ_rebuild_exit', {'reason': reason, 'drones': completed_drones(obs, state),
                                           'lasted': round(state['now'] - (rec['since'] or state['now']), 1),
                                           'larvae': len(units(obs, 151)), 'minerals': obs['minerals']})


def update_econ_rebuild(obs, state):
    # C2: exit at 34 completed drones, 180 s after entry, at 10:00 or on the third wave suspension. A visible wave
    # (production_mode army_only) suspends the ladder; it resumes when army_only clears. Home quiet for the ladder:
    # no visible enemy army >= 4 supply within 40 of an own townhall for >= 5 s.
    rec = state['econ_rebuild']
    if not rec['active']:
        return
    now = state['now']
    drones = completed_drones(obs, state)
    rec['drones'] = drones
    if drones >= REBUILD_DRONES:
        exit_econ_rebuild(obs, state, 'drones_34')
        return
    if now - rec['since'] >= REBUILD_SECONDS:
        exit_econ_rebuild(obs, state, 'after_180s')
        return
    if now >= REBUILD_UNTIL:
        exit_econ_rebuild(obs, state, 'deadline_10_00')
        return
    wave = state['production_mode'] == 'army_only'
    if wave and not rec['suspended']:
        rec['suspensions'] += 1
        if rec['suspensions'] >= REBUILD_SUSPENSIONS:
            exit_econ_rebuild(obs, state, 'third_wave_suspension')
            return
        rec.update(suspended=True, suspended_at=now)
        log_event(state, 'econ_rebuild_suspended', {'drones': drones, 'suspensions': rec['suspensions']})
    elif not wave and rec['suspended']:
        rec.update(suspended=False, resumes=rec['resumes'] + 1)
        log_event(state, 'econ_rebuild_resumed', {'drones': drones, 'resumes': rec['resumes']})
    if enemy_army_supply_near_towns(obs, 40) >= 4:
        rec['quiet_since'] = None
    elif rec['quiet_since'] is None:
        rec['quiet_since'] = now
    # C3 gas staffing latch: > 300 gas with < 100 minerals caps extractors at 2 workers until gas < 150.
    if rec['suspended'] or obs['vespene'] < 150:
        rec['gas_cap'] = False
    elif obs['vespene'] > 300 and obs['minerals'] < 100:
        rec['gas_cap'] = True


def rebuild_ladder_active(state):
    # C2: the ladder spends only while the rebuild is active, not suspended and home has been quiet >= 5 s.
    rec = state['econ_rebuild']
    return bool(rec['active'] and not rec['suspended'] and rec['quiet_since'] is not None
                and state['now'] - rec['quiet_since'] >= REBUILD_QUIET_SECONDS)


def rebuild_worker_floor(obs, state):
    # C2: during the rebuild the stable worker target is at least min(34, 16 x mining bases + 6).
    if not rebuild_active(state):
        return 0
    return min(REBUILD_DRONES, 16 * max(1, state['mining_bases']) + 6)


def select_phase(obs, state):
    now = state['now']
    supply = army_supply(obs)
    phase = state['phase']
    natural_ok = any(u['build_progress'] >= 0.5 for u in all_townhalls(obs) if distance2(u, obs['map']['start']) > 64)
    depleted = now >= 600 and (state['mining_bases'] <= 2 and phase in ['late_game', 'end_game'] or state['remaining_minerals'] < 10000 and state['mining_bases'] >= 1 and now >= 900)
    enemy_towns = [s for s in state['enemy_structures'].values() if s['unit_type'] in TOWNS]
    army_seen = any(e.get('army') and now - e['seen'] <= 60 for e in state['enemy_mobile'].values())
    finishing = phase in ['late_game', 'end_game'] and len(enemy_towns) <= 2 and not army_seen and state['enemy_town_kills'] >= 2
    record = state['end_game']
    dwell = now - record['changed_at'] >= COLLAPSE_DWELL
    if phase == 'end_game':
        if record['reason'] in ['enemy_collapse', 'forced_sweep']:
            # C5: collapse mode ends only on a returning enemy army (>= 30 visible supply or estimate >= 0.5x own
            # power) after a 20 s dwell; the parent depletion/finishing exits do not apply to it.
            if dwell and enemy_collapse_over(obs, state):
                leave_end_game(state, 'collapse_over')
        elif not depleted and not finishing and state['mining_bases'] >= 3:
            reason = collapse_entry_reason(obs, state)
            if reason:
                record['reason'] = reason
            else:
                leave_end_game(state, 'parent_conditions_cleared')
    elif phase == 'late_game' and (depleted or finishing):
        enter_end_game(obs, state, 'depleted' if depleted else 'finishing')
    elif phase == 'late_game' and dwell and collapse_entry_reason(obs, state):
        enter_end_game(obs, state, collapse_entry_reason(obs, state))
    elif phase in ['mid_game', 'late_game'] and (supply >= 110 or obs['supply_used'] >= 180 or now >= 780):
        state['phase'] = 'late_game'
    elif phase in ['early_game', 'mid_game'] and (tech(obs, 100) and (len(ready(obs, [107])) >= 6 or supply >= 40)
                                                  or post_latch_catch_up_started(obs, state)):
        state['phase'] = 'mid_game' if phase != 'late_game' else phase
    elif phase == 'opening' and tech_started(obs, 89) and tech_started(obs, 97) and units(obs, 126) and natural_ok:
        state['phase'] = 'early_game'
    elif phase == 'opening' and now >= 300:
        state['phase'] = 'early_game'
    milestone(state, 'phase_' + state['phase'], {'supply': obs['supply_used']})


# ---------------------------------------------------------------- C5 collapse end game (phase side)

def own_army_power(obs, state):
    found = cached(obs, 'own_army_power')
    if found is None:
        found = store(obs, 'own_army_power', gather_power(obs, state, army_units(obs), True))
    return found


def visible_enemy_army(obs):
    found = cached(obs, 'visible_enemy_army')
    if found is None:
        found = store(obs, 'visible_enemy_army', [e for e in obs['enemy_units'] if is_enemy_army(e)])
    return found


def collapse_entry_reason(obs, state):
    # C5: 'enemy_collapse' when own army power >= 4x max(estimate, visible enemy army power) and (>= 2 enemy townhalls
    # killed in the last 300 s, or after 15:00 no enemy army group >= 10 supply seen for 60 s). 'forced_sweep' at
    # >= 32:00 with own power >= 2x the estimate.
    now = state['now']
    own = own_army_power(obs, state)
    if own <= 0:
        return None
    visible = gather_power(obs, state, visible_enemy_army(obs), False)
    enemy = max(state['estimate']['value'], visible)
    kills = len(state['enemy_town_kill_times']) >= 2
    quiet = now >= 900 and now - state['big_army_seen_at'] >= 60
    if own >= COLLAPSE_POWER_RATIO * enemy and (kills or quiet):
        return 'enemy_collapse'
    if now >= FORCED_SWEEP_AT and own >= FORCED_SWEEP_RATIO * state['estimate']['value']:
        return 'forced_sweep'
    return None


def enemy_collapse_over(obs, state):
    own = own_army_power(obs, state)
    visible = enemy_supply(visible_enemy_army(obs))
    return visible >= COLLAPSE_EXIT_VISIBLE_SUPPLY or state['estimate']['value'] >= COLLAPSE_EXIT_ESTIMATE_RATIO * max(1, own)


def enter_end_game(obs, state, reason):
    state['phase'] = 'end_game'
    state['end_game'] = {'reason': reason, 'at': state['now'], 'changed_at': state['now'], 'main_visited': False}
    log_event(state, 'end_game_enter', {'reason': reason, 'own_power': round(own_army_power(obs, state)),
                                        'estimate': round(state['estimate']['value']),
                                        'town_kills_300s': len(state['enemy_town_kill_times'])})
    # C5: the main army re-targets at once (main-first ordering in objective_candidates); a raid ends because squads
    # replace it in the end game.
    state['army']['objective'] = None
    select_objective(obs, state, False)
    if state['raid']:
        state['raid'] = None
        state['raid_after'] = state['now'] + 60


def leave_end_game(state, reason):
    record = state['end_game']
    state['phase'] = 'late_game'
    state['end_game'] = {'reason': None, 'at': record['at'], 'changed_at': state['now'], 'main_visited': False}
    log_event(state, 'end_game_exit', {'reason': reason, 'estimate': round(state['estimate']['value'])})


def update_end_game_memory(obs, state):
    # C5: the enemy main counts as visited once an own ground unit stands within 6 of the enemy start with no
    # remembered enemy structure within 25 of it (reset on every end-game entry).
    record = state['end_game']
    if state['phase'] != 'end_game' or record['main_visited']:
        return
    enemy = enemy_start(obs)
    if any(distance2(s, enemy) <= 625 for s in state['enemy_structures'].values()):
        return
    if any(not u['is_flying'] and not u['is_structure'] for u in own_near(obs, enemy, 6)):
        record['main_visited'] = True
        log_event(state, 'end_game_main_cleared', {})


def collapse_mode(state):
    return state['phase'] == 'end_game' and state['end_game']['reason'] in ['enemy_collapse', 'forced_sweep']


def post_latch_catch_up_started(obs, state):
    # C2 phase rule: the latch exited >= 60 s ago, the third (or the rebuilt natural) hatchery and the Lair have started.
    s = state['safety']
    if s.get('exited_at') is None or state['now'] - s['exited_at'] < 60 or not tech_started(obs, 100):
        return False
    if s.get('natural_missing_at_exit'):
        return own_natural_town(obs, state) is not None
    return resource_town_count(obs, state) >= 3


def worker_target(obs, state):
    # E1 stage targets (19/26/38/44/60/70, cap 72), latch 26, capacity ceiling plus headroom and builders.
    workers = drone_count(obs, state)
    if not workers and (units(obs, 151) or operational_townhalls(obs, state)):
        return 1
    home = state['home']
    if home['air'] > 0 and home['air_ratio'] < 1.2:
        return int(workers)
    resource_in_flight = resource_base_in_flight(obs, state)
    usable = state['usable_bases']
    post_latch = latch_exited(state)
    if post_latch:
        # BO13X/A8: after the latch the stage target follows completed resource bases; a wave at a base pauses
        # drones through larva allocation (E2 army-only), not by lowering the target.
        usable = max(usable, state['mining_bases'])
    goal = worker_stage_goal(obs, state, usable, resource_in_flight)
    headroom = 8 if any(u['build_progress'] >= 0.5 and u['build_progress'] < 1 and safe(state, u, 25) for u in units(obs, 86)) else 0
    builders = sum(1 for w in units(obs, 104) if state['roles'].get(str(w['tag'])) == 'builder')
    planned = 1 if state['ledger'].get('reservation') else 0
    capacity = state['capacity']
    if post_latch:
        capacity = max(capacity, state.get('raw_mineral_capacity', 0) + state['gas_capacity'])
    ceiling = capacity + headroom + builders + planned
    if usable <= 1 and resource_in_flight:
        ceiling = max(ceiling, 26)
    target = int(max(1, min(goal, ceiling)))
    if post_latch and (state['home']['enemies'] or state['production_mode'] == 'army_only'):
        target = max(target, state['worker_target'])
    return target


def worker_stage_goal(obs, state, usable, resource_in_flight):
    # E1 stage table (19/26/38/44/60/70, cap 72) with the latch cap (C3: 24) and the incomplete-scouting cap 37.
    goal = 19
    if resource_in_flight and usable <= 1:
        goal = 26
    if usable >= 2:
        goal = 38
    if usable >= 2 and resource_in_flight:
        goal = 44
    if usable >= 3:
        goal = 60
    if usable >= 4:
        goal = 70
    goal = min(goal, 72)
    if safety_active(state):
        # C3: latch drone cap 24 (20 before the warren completes, enforced in army_production).
        goal = min(goal, 24)
    if state['early_build'] == 'incomplete' and count(obs, state, 110) < 4 and state['now'] < 420:
        goal = min(goal, 37)
    return goal


def recovery_stage_target(obs, state):
    # C5: the recovery target is the stage goal over owned resource bases (not the capacity ceiling, which collapses
    # to a few drones while a base is unsafe), bounded by 16 per mining base + 6.
    usable = max(state['usable_bases'], state['mining_bases'])
    goal = worker_stage_goal(obs, state, usable, resource_base_in_flight(obs, state))
    return min(goal, 16 * max(1, state['mining_bases']) + 6)


def stable_worker_target(obs, state):
    # C10: the target changes direction at most once per 20 s outside a confirmed home attack.
    proposed = worker_target(obs, state)
    log = state['worker_target_log']
    old = log['value']
    if proposed == old:
        return old
    direction = 1 if proposed > old else -1
    attacked = bool(state['home']['enemies'])
    if direction != log['direction'] and log['direction'] != 0 and state['now'] - log['at'] < 20 and not attacked:
        return old
    log.update(value=proposed, direction=direction, at=state['now'])
    return proposed


def gas_demand(obs, state):
    workers = effective_workers(obs, state, False)
    demand = 0
    if tech_started(obs, 89) and workers >= 15:
        demand = 1
    if safety_active(state):
        return max(demand, min(1, len(units(obs, 88))))
    if workers >= 28:
        demand = 2
    if workers >= 38 or tech_started(obs, 100):
        demand = 3
    if workers >= 38 and tech_started(obs, 100):
        demand = 4
    if workers >= 52:
        demand = 6 if workers >= 56 else 5
    if workers >= 62 and state['mining_bases'] >= 4:
        demand = 8 if workers >= 66 else 7
    if state['air'] and workers >= 24:
        demand = max(demand, 3)
    if latch_exited(state) and rebuild_active(state):
        # C3: during the rebuild Extractor 2 waits for 22 drones and extractors 3-4 for 32 (the parent table, min 4,
        # applies from 32); existing extractors are never cancelled; 3 stays the minimum against air.
        if workers < REBUILD_GAS2_DRONES:
            demand = 1
        elif workers < REBUILD_GAS4_DRONES:
            demand = 2
        else:
            demand = max(demand, 4)
        if state['air'] and workers >= 24:
            demand = max(demand, 3)
        demand = max(demand, min(1, len(units(obs, 88))))
        wave = state['now'] - (state['safety'].get('a8_wave_at') or -999) <= 20
        if state['home']['pressured'] or wave:
            return min(demand, len(units(obs, 88)))
    elif latch_exited(state):
        # BO13X(4): extractor 2 at the exit, extractors 3-4 at 32 drones.
        demand = max(demand, 4 if workers >= 32 else 2)
        # C4: after the exit no new extractor starts while home is pressured or an a8 wave was seen within 20 s.
        wave = state['now'] - (state['safety'].get('a8_wave_at') or -999) <= 20
        if state['home']['pressured'] or wave:
            return min(demand, len(units(obs, 88)))
    if state['home']['pressured']:
        demand = max(1, min(demand, len(units(obs, 88))))
    return demand


def queen_target(obs, state):
    towns = len(operational_townhalls(obs, state))
    if not towns:
        return 0
    spare = 0
    if drone_count(obs, state) >= 28:
        spare = 1
    if towns >= 3 or state['air']:
        spare = 2
    goal = towns + spare
    if safety_active(state):
        # C3: latch minimum 3 queens (2 inject + 1 defensive); a 4th only with >= 300 minerals and the roach
        # schedule met (no roach deficit).
        goal = max(goal, 3)
        if obs['minerals'] >= 300 and tech(obs, 97) and latch_roach_deficit(obs, state) == 0:
            goal = max(goal, 4)
    if state['early_build'] == 'incomplete' and state['now'] < 420:
        goal = max(goal, 3)
    if rebuild_active(state):
        # C2: the rebuild keeps 3 queens (4 with air evidence) so minerals go to drones.
        goal = min(goal, 4 if state['air'] else 3)
    return min(8, goal)


def update_production_mode(obs, state):
    # E2/A3: army-only while an enemy army approaches; return to drones after 20 s quiet (hysteresis).
    now = state['now']
    towns = [u for u in all_townhalls(obs) if u['build_progress'] > 0]
    approaching = [e for e in obs['enemy_units'] if is_enemy_army(e) and any(distance2(e, b) <= 1600 for b in towns)]
    # C5 (prior CR-05): a lone scouting unit no longer switches production; it needs >= 4 enemy army supply within 25
    # with full-force ratio < 1.0, or >= 8 enemy supply within 40.
    near_supply = enemy_army_supply_near_towns(obs, 25)
    threat = enemy_supply(approaching) >= 8 or near_supply >= 4 and state['home']['full_ratio'] < 1.0
    own_power = gather_power(obs, state, army_units(obs) + ready(obs, [126, 98, 99]), True)
    estimate = state['estimate']['value']
    # C2: the estimate-only branch is skipped during the rebuild below 30 completed drones (visible-threat branches
    # and the sentinel stay).
    estimate_branch = rebuild_gate_open(state, REBUILD_ARMY_DRONES)
    if 330 <= now <= 600 and estimate >= 600 and own_power < 0.8 * estimate and not state['recovery'] and estimate_branch:
        threat = True
        state['midgame_threat_at'] = now
    sentinel = state.get('sentinel_warning_at', -999)
    if now - sentinel <= 10:
        threat = True
    if threat:
        state['production_mode'] = 'army_only'
        state['army_only_since'] = now
        if latch_exited(state):
            # A8: a post-exit wave is handled by army-only larvae (20 s hysteresis), never by re-latching.
            state['safety']['a8_wave_at'] = now
            milestone(state, 'a8_post_latch_wave', {'enemy_supply': enemy_supply(approaching), 'home_ratio': round(min(999, state['home']['ratio']), 2)})
    elif state['production_mode'] == 'army_only' and now - (state['army_only_since'] or now) >= 20:
        state['production_mode'] = 'balanced'
    supply = army_supply(obs)
    samples = state['army_peak']
    if not samples or now - samples[-1]['at'] >= 5:
        samples.append({'at': now, 'supply': supply})
    state['army_peak'] = [s for s in samples if now - s['at'] <= 60]
    peak = max([s['supply'] for s in state['army_peak']] + [supply])
    if supply <= peak - 20:
        state['refill_until'] = now + 60
        state['refill_goal'] = peak - 4
    if now < state['refill_until'] and supply >= state.get('refill_goal', 0):
        state['refill_until'] = -999
    # E7: >= 6 drones lost in 60 s -> re-drone at the E2 split once the threat clears (overrides the army refill).
    recovery = state['worker_recovery']
    if recovery is None and len(state['drone_losses']) >= 6:
        state['worker_recovery'] = {'at': now, 'lost': len(state['drone_losses'])}
        milestone(state, 'worker_loss_recovery', {'lost': len(state['drone_losses'])})
    elif recovery and (drone_count(obs, state) >= state['worker_target'] or now - recovery['at'] > 120):
        state['worker_recovery'] = None
    update_recovery(obs, state)


def update_recovery(obs, state):
    # C5 recovery mode: entered after 270 s when drones < 0.6x worker_target, a resource townhall was lost in the
    # last 60 s, or >= 8 drones died within 60 s; exits when drones reach the target or after 180 s. A drone-ratio
    # re-entry waits 60 s after an exit (anti-oscillation); base and drone losses re-enter at once.
    now = state['now']
    drones = drone_count(obs, state)
    target = recovery_stage_target(obs, state)
    rec = state['recovery']
    if rec is not None:
        if drones >= target or now - rec['since'] > 180:
            state['recovery'] = None
            state['recovery_exit_at'] = now
            log_event(state, 'recovery_exit', {'drones': drones, 'target': target, 'lasted': round(now - rec['since'], 1)})
        return
    if now < 270:
        return
    reason = None
    last_exit = state['recovery_exit_at']
    fresh_drone_losses = [t for t in state['drone_deaths'] if t > last_exit]
    if any(t > last_exit for t in state['town_losses']):
        reason = 'resource_town_lost'
    elif len(fresh_drone_losses) >= 8:
        reason = 'drones_lost_' + str(len(fresh_drone_losses))
    elif drones < 0.6 * target and now - last_exit >= 60:
        reason = 'drones_below_0_6_target'
    if reason:
        state['recovery'] = {'since': now, 'reason': reason}
        log_event(state, 'recovery_entered', {'reason': reason, 'drones': drones, 'target': target})


def assign_worker_roles(obs, state):
    active = [r['worker'] for r in state['builds'].values() if r['status'] in ['submitted', 'ordered']]
    trip = state['trip']
    if trip:
        active.append(trip['worker'])
    building_abilities = [creation(obs, t) for t in BUILDINGS]
    scout_drone = state['scouts']['drone']
    for w in units(obs, 104):
        key = str(w['tag'])
        role = state['roles'].get(key)
        if w['tag'] == scout_drone:
            state['roles'][key] = 'scout'
        elif role == 'evacuating' and key in state.get('evacuations', {}):
            continue
        elif w['tag'] in active or any(o['ability_id'] in building_abilities for o in w['orders']):
            state['roles'][key] = 'builder'
        elif role != 'worker_defense' or not state['home']['enemies']:
            state['roles'][key] = 'miner'


def assign_queen_roles(obs, state):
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
    spares = sorted([q for q in queens if str(q['tag']) not in state['queen_roles']], key=lambda q: q['tag'])
    for q in queens:
        state['roles'][str(q['tag'])] = 'inject_queen' if str(q['tag']) in state['queen_roles'] else 'creep_queen'
    # M8/Q2: up to two spare queens act as army queens for transfuse in defensive fights within 25 of a base.
    for q in spares[:2]:
        state['roles'][str(q['tag'])] = 'army_queen'


def choose_plan(obs, state):
    home_assessment(obs, state)
    classify_early_build(obs, state)
    update_safety_latch(obs, state)
    select_phase(obs, state)
    update_end_game_memory(obs, state)
    # C2: the rebuild floor lifts the stable target so that hysteresis cannot hold drones below the ladder cap.
    state['worker_target'] = max(stable_worker_target(obs, state), rebuild_worker_floor(obs, state))
    state['gas_demand'] = gas_demand(obs, state)
    state['queen_target'] = queen_target(obs, state)
    update_production_mode(obs, state)
    update_econ_rebuild(obs, state)
    expansion_plan(obs, state)
    assign_worker_roles(obs, state)
    assign_queen_roles(obs, state)
    assign_army_roles(obs, state)
    select_objective(obs, state, False)
    update_staging(obs, state)
    select_army_mode(obs, state)
    return result(state, [])



# ---------------------------------------------------------------- production primitives

def produce(obs, state, out, typ, protected):
    if not prerequisites(obs, typ) or not creation(obs, typ):
        state['blockers']['produce_' + str(typ)] = 'missing_completed_prerequisite_or_creation'
        return False
    actor = production_actor(obs, state, typ)
    if not actor:
        state['blockers']['produce_' + str(typ)] = 'no_idle_safe_current_producer'
        return False
    cost = production_cost(obs, typ)
    if str(typ) in MORPHS and obs['unit_data'].get(str(typ), {}).get('supply', 0) > state['ledger']['supply']:
        state['blockers']['produce_' + str(typ)] = 'adapter_conservative_morph_supply'
        return False
    if emit(obs, state, out, actor, 'train', {'unit_type': typ}, cost, protected):
        state['requests'][str(actor['tag'])] = {'type': typ, 'source': actor['unit_type'], 'until': state['now'] + 3, 'at': state['now']}
        note_added(obs, typ, 2 if typ == 105 else 1)
        if typ in [688, 502]:
            state['morph_lineage'][str(actor['tag'])] = {'source': actor['unit_type'], 'target': typ, 'at': state['now'], 'mode': 'train'}
            state['roles'][str(actor['tag'])] = 'morph'
        state['task_outcomes']['train_' + str(typ)] = 'proposed'
        return True
    return False


def production_actor(obs, state, typ):
    types = {126: TOWNS, 100: [86], 101: [100], 688: [110], 129: [106], 502: [107]}.get(typ, [151])
    # Per-tick cache of idle, non-morphing producers (larvae were re-filtered for every attempt, O(larvae^2) per
    # tick in late games); the ledger-dependent available_actor filter stays per call.
    key = 'idle_producers_' + str(types[0]) + '_' + str(len(types))
    idle = cached(obs, key)
    if idle is None:
        idle = store(obs, key, [u for u in ready(obs, types) if not u['orders'] and not is_morphing(u, state)])
    actors = [u for u in idle if available_actor(state, u)]
    if typ == 126:
        actors = [u for u in actors if u['build_progress'] >= 1]
    if typ == 100:
        actors = [u for u in actors if nearby(ready(obs, [126]), u, 14) or len(ready(obs, [126])) >= 2]
        actors.sort(key=lambda u: (distance2(u, obs['map']['start']), u['tag']))
    if typ in [100, 101, 129, 688, 502]:
        actors = [u for u in actors if safe(state, u, 15)]
    if typ in [129, 688]:
        actors = [u for u in actors if health(u) >= 0.8]
    if typ == 688:
        actors = [u for u in actors if elective_morph_actor(obs, state, u)]
    if typ == 502:
        actors = [u for u in actors if health(u) >= 0.7 and not nearby([e for e in obs['enemy_units'] if is_enemy_army(e)], u, 12)
                  and state['roles'].get(str(u['tag'])) not in ['scout', 'raid', 'injured', 'squad']]
    if typ == 129:
        scouts = list(state['scouts']['overlords'].values()) + [state['scouts']['overlord_watch']]
        actors.sort(key=lambda u: (u['tag'] in scouts, distance2(u, obs['map']['start']), u['tag']))
    return actors[0] if actors else None


def fund_production(obs, state, out, typ, purpose):
    actor = production_actor(obs, state, typ)
    cost = production_cost(obs, typ)
    blocked = 'missing_completed_prerequisite' if not prerequisites(obs, typ) else 'no_idle_producer' if not actor else 'actual_supply' if state['ledger']['supply'] < cost[2] else None
    if blocked:
        state['blockers'][purpose] = blocked
        return False
    owned = state['ledger']['reservation'] in [None, purpose]
    if state['ledger']['reservation'] == 'expansion':
        # C7: overlords/queens honour the expansion reservation unless supply_left <= 2 / no queen exists.
        owned = purpose == 'supply' and obs['supply_left'] <= 2 or purpose == 'queen' and not units(obs, 126)
    if produce(obs, state, out, typ, owned):
        if state['ledger']['reservation'] == purpose:
            release_reservation(state)
        return True
    if reserve_item(state, purpose, cost[0], cost[1]):
        state['ledger']['reserved_supply'] = cost[2]
    return False


def elective_morph_actor(obs, state, unit):
    role = state['roles'].get(str(unit['tag']))
    if role in ['home', 'scout', 'injured', 'raid', 'squad'] or health(unit) < 0.8 or not safe(state, unit, 15):
        return False
    if unit['tag'] in state['army']['core'] and state['army']['mode'] in ['engage', 'retreat']:
        return False
    return len([u for u in ready(obs, [110]) if not is_morphing(u, state)]) > 10


# ---------------------------------------------------------------- supply, queens

def manage_supply(obs, state, out):
    used = obs['supply_used']
    now = state['now']
    history = [h for h in state['supply_history'] if now - h['at'] <= 30]
    history.append({'at': now, 'used': used})
    state['supply_history'] = history
    growth = max(0, used - history[0]['used']) / max(1, now - history[0]['at'])
    lead = max(6 if used < 40 else 10 if used < 100 else 16, growth * 25)
    if tech(obs, 89) and count(obs, state, 126) < state['queen_target']:
        lead += 2
    pending_lords = pending(obs, state, 106) + index(obs)['added'].get(106, 0)
    prospective = obs['supply_left'] + 8 * pending_lords
    workers = drone_count(obs, state)
    # BO2 (mapped to the observed 8-drone/12-cap start): the first overlord at 9 drones.
    first = obs['supply_cap'] <= 12 and workers >= 9 and not pending_lords
    needed = max(0, int((lead - prospective + 7) // 8))
    if first:
        needed = max(1, needed)
    if workers < 9 and obs['supply_left'] >= 2:
        needed = 0
    if len(state['overlord_losses']) >= 2 and obs['supply_cap'] < 200:
        needed = max(needed, min(2, len(state['overlord_losses'])) - pending_lords + int(lead > prospective))
    for packet in range(int(needed)):
        if obs['supply_cap'] + 8 * (pending(obs, state, 106) + index(obs)['added'].get(106, 0)) >= 200:
            break
        if not fund_production(obs, state, out, 106, 'supply'):
            break


def manage_queens(obs, state, out):
    for packet in range(max(0, int(state['queen_target'] - count(obs, state, 126)))):
        if not fund_production(obs, state, out, 126, 'queen'):
            break


# ---------------------------------------------------------------- army composition (F1-F6)

def latch_roach_floor(now):
    # C3: protected latch schedule. The value is the next milestone (4 by 230 s, 8 by 270 s, 11 by 300 s, 12 after).
    for row in LATCH_ROACH_SCHEDULE:
        if now < row[0]:
            return row[1]
    return LATCH_ROACH_AFTER


def latch_roach_deficit(obs, state):
    # C3: roaches (ready + eggs) missing against the latch schedule; 0 when the warren is not complete.
    if not tech(obs, 97):
        return 0
    return max(0, latch_roach_floor(state['now']) - count(obs, state, 110))


def roach_floor(obs, state):
    now = state['now']
    if not tech(obs, 97):
        return 0
    if safety_active(state):
        return latch_roach_floor(now)
    floor = 4
    if now >= 270:
        floor = 8
    if now >= 340:
        floor = 12
    if latch_exited(state):
        # BO13X post-latch floor: roaches >= 10 at the exit, >= 12 by 6:30 (army supply 32 by 7:30 via F1).
        floor = max(floor, 12 if now >= 390 else 10)
    if state['recovery']:
        # C5: recovery mode lowers the roach floor to 8 so larvae can rebuild drones.
        floor = min(floor, 8)
    if not rebuild_gate_open(state, REBUILD_ARMY_DRONES):
        # C2: during the rebuild (below 30 completed drones) the roach floor is at most 10 (losses only).
        floor = min(floor, REBUILD_ROACHES)
    return floor


def warren_lost_in_latch(obs, state):
    # C3 recovery: the warren was completed earlier but none is ready now -> lings (floor 8) + spines until rebuilt.
    return safety_active(state) and 'ready_97' in state['milestones'] and not tech(obs, 97)


def pre_warren_ling_cap(obs, state):
    # C3: 4 zerglings during the latch before the warren completes (8 if the warren was lost); standard 6/8 pressured.
    if safety_active(state):
        return 8 if warren_lost_in_latch(obs, state) else 4
    return 8 if state['home']['pressured'] else 6


def army_supply_floor(state):
    now = state['now']
    if state['recovery']:
        # C5: army supply floors are suspended in recovery mode (the roach floor 8 and spines remain).
        return 0
    if not rebuild_gate_open(state, REBUILD_ARMY_DRONES):
        # C2: no army-supply floor during the rebuild below 30 completed drones.
        return 0
    if now >= 430:
        return 32
    if now >= 370:
        return 24
    return 0


def composition_shares(obs, state):
    comp = state['composition']
    shares = dict(SHARES[comp['mode']])
    if comp['shift']:
        unit = COUNTER_STEP.get(comp['shift'], '110')
        shares[unit] = shares[unit] + 0.10
    lurkers_possible = not state['lurker_morph']['disabled']
    if not lurkers_possible:
        lurker = shares['502']
        shares['107'] = shares['107'] + 0.6 * lurker
        shares['110'] = shares['110'] + 0.4 * lurker
        shares['502'] = 0
    total = max(0.01, sum(shares.values()))
    return {k: v / total for k, v in shares.items()}


def army_counts(obs, state):
    return {'110': count(obs, state, 110), '107': count(obs, state, 107), '688': count(obs, state, 688),
            '502': count(obs, state, 502), '112': count(obs, state, 112), '105': count(obs, state, 105)}


def desired_army(obs, state):
    counts = army_counts(obs, state)
    shares = composition_shares(obs, state)
    current = 2 * counts['110'] + 2 * counts['107'] + 3 * counts['688'] + 3 * counts['502']
    target_supply = max(40, current + 8)
    late = state['composition']['mode'] == 'late' or tech(obs, 101) or army_supply(obs) >= 110
    ravager_cap = 6
    ravager_min = 4 if late else 2
    desired = {k: shares[k] * target_supply for k in shares}
    desired['688'] = min(ravager_cap * 3, max(ravager_min * 3 if counts['110'] >= 10 else 0, desired['688']))
    if counts['110'] < 10:
        desired['688'] = 0
    if late:
        desired['502'] = min(30, max(18, desired['502'])) if shares['502'] > 0 else 0
    return {'counts': counts, 'desired': desired, 'shares': shares, 'current': current}


def next_army_type(obs, state):
    if not tech(obs, 89):
        return None
    counts = army_counts(obs, state)
    if not tech(obs, 97):
        return 105 if counts['105'] < pre_warren_ling_cap(obs, state) else None
    if state['heavy_air'] and tech(obs, 92):
        goal = max(6, min(14, 2 * state['broodlords'] + 4))
        if counts['112'] < goal:
            return 112
    if state['air'] and tech(obs, 91):
        hydra_floor = max(8, min(24, 2 * state['mutalisks']))
        if counts['107'] < hydra_floor:
            return 107
    if counts['110'] < roach_floor(obs, state) or not tech(obs, 91):
        return 110
    plan = desired_army(obs, state)
    desired = plan['desired']
    roach_need = desired['110'] + desired['688'] * 2 / 3 - 2 * counts['110'] - 2 * counts['688']
    hydra_need = desired['107'] + (desired['502'] * 2 / 3 if not state['lurker_morph']['disabled'] else 0) - 2 * counts['107'] - 2 * counts['502']
    # F4: roaches refill first when the frontline share has fallen below 25%.
    frontline = (2 * counts['110'] + 3 * counts['688']) / max(1, plan['current'])
    if frontline < 0.25:
        return 110
    return 110 if roach_need >= hydra_need else 107


def army_floor_type(obs, state):
    # F1 floors: returns the unit type that an unmet floor demands, else None.
    if not tech(obs, 89):
        return None
    counts = army_counts(obs, state)
    opening_lings = state['phase'] in ['opening', 'early_game'] and state['now'] < 330
    # C3: the latch keeps 4 opening lings (was 6 + floor 8); 8 only if the warren was lost.
    opening_goal = pre_warren_ling_cap(obs, state) if safety_active(state) else 6
    if opening_lings and counts['105'] < opening_goal and (count(obs, state, 126) > 0 or obs['minerals'] >= 200):
        return 105
    if safety_active(state) and not tech(obs, 97) and counts['105'] < pre_warren_ling_cap(obs, state):
        return 105
    if tech(obs, 97) and counts['110'] < roach_floor(obs, state):
        return 110
    if army_supply(obs) + 2 * index(obs)['added'].get(110, 0) + 2 * index(obs)['added'].get(107, 0) < army_supply_floor(state):
        return next_army_type(obs, state)
    return None


def army_production(obs, state, out):
    # E2: drone/army larva split with floors, threat switch and replenishment.
    larvae = [u for u in units(obs, 151) if available_actor(state, u)]
    if not larvae:
        return
    now = state['now']
    if any(u['build_progress'] >= 0.8 for u in units(obs, 89)) and count(obs, state, 126) < max(1, len(operational_townhalls(obs, state))):
        state['ledger']['reserved_supply'] = max(2, state['ledger'].get('reserved_supply', 0))
    if scout_replacement_due(obs, state):
        produce(obs, state, out, 105, False)
    for larva in larvae:
        if not available_actor(state, larva):
            continue
        workers = drone_count(obs, state)
        if obs['supply_cap'] <= 12 and workers >= 9 and not (pending(obs, state, 106) + index(obs)['added'].get(106, 0)):
            break
        drone_due = workers < state['worker_target']
        floor_type = army_floor_type(obs, state)
        army_type = floor_type or next_army_type(obs, state)
        redrone = state['worker_recovery'] is not None and state['home']['quiet'] >= 10
        army_mode = state['production_mode'] == 'army_only' or now < state['refill_until'] and not redrone
        recovering = recovery_drone_priority(obs, state)
        if safety_active(state):
            # C3: drones grow behind the protected roach schedule instead of freezing at 15.
            drone_due = drone_due and workers < (24 if tech(obs, 97) else 20)
            choose_drone = latch_drone_choice(obs, state, workers, drone_due, floor_type, army_mode)
        elif recovering:
            # C5: 2 drones of every 3 larvae up to min(target, 16 per mining base + 6) while home is quiet.
            drone_due = workers < recovery_drone_cap(obs, state)
            choose_drone = drone_due and state['larva_cycle'] % 3 != 2
            army_mode = False
        elif floor_type is not None or army_mode and workers >= 12:
            choose_drone = workers < 10 and drone_due
        elif workers < 30 and latch_exited(state):
            # BO13X(1): 2:1 drone:army while the post-latch army floor is met.
            choose_drone = drone_due and state['larva_cycle'] % 3 != 2
        elif workers < 30:
            choose_drone = drone_due and state['larva_cycle'] % 4 != 3
        elif workers < 60:
            choose_drone = drone_due and state['larva_cycle'] % 3 != 2
        else:
            choose_drone = drone_due and state['larva_cycle'] % 3 == 0
        if state['phase'] == 'opening' and not tech(obs, 89):
            choose_drone = drone_due
        if army_type is None and drone_due:
            choose_drone = True
        if obs['supply_used'] >= 199:
            break
        if choose_drone and produce(obs, state, out, 104, False):
            state['larva_cycle'] += 1
            continue
        if army_type is not None and produce(obs, state, out, army_type, floor_type is not None and not floor_honours_reservation(state)):
            state['larva_cycle'] += 1
            continue
        latch_blocked = safety_active(state) and latch_roach_deficit(obs, state) >= 2
        if drone_due and not choose_drone and floor_type is None and not army_mode and not latch_blocked and produce(obs, state, out, 104, False):
            state['larva_cycle'] += 1
            continue
        if floor_type is not None and state['ledger']['reservation'] is None:
            cost = production_cost(obs, floor_type)
            if obs['vespene'] >= cost[1]:
                reserve_item(state, 'army_floor', cost[0], cost[1])
            break


def free_larvae(obs, state):
    return [u for u in units(obs, 151) if available_actor(state, u)]


def rebuild_drone_cap(obs, state):
    # C2 step 4: min(34, worker_target, 16 x mining bases + 6, + 8 while a resource Hatchery is >= 50% built).
    mining = 16 * max(1, state['mining_bases']) + 6
    if any(u['build_progress'] >= 0.5 and u['build_progress'] < 1 and u['tag'] not in state['macro_tags']
           and any(distance2(u, p) <= 36 for p in obs['map']['expansions']) for u in units(obs, 86)):
        mining += 8
    return min(REBUILD_DRONES, state['worker_target'], mining)


def rebuild_natural_due(state):
    plan = state.get('expansion') or {}
    return bool(plan.get('due') and plan.get('reason') == 'natural')


def rebuild_lair(obs, state, out):
    # C2 step 2: the Lair takes the first 150 minerals when it has not started and 100 gas is banked. Returns True
    # while the Lair is waiting for minerals (drones then respect the 'tech_100' reservation).
    if tech_started(obs, 100) or obs['vespene'] < 100 or not tech(obs, 89):
        return False
    if production_actor(obs, state, 100) is None:
        state['blockers']['rebuild_lair'] = 'no_idle_safe_hatchery_with_queen'
        return False
    # Protected against every reservation except the Overlord's (step 1 outranks the Lair).
    if produce(obs, state, out, 100, state['ledger']['reservation'] != 'supply'):
        if state['ledger']['reservation'] == 'tech_100':
            release_reservation(state)
        log_event(state, 'econ_rebuild_lair', {'minerals': obs['minerals'], 'gas': obs['vespene']})
        return False
    reserve_item(state, 'tech_100', 150, 100)
    return state['ledger']['reservation'] == 'tech_100'


def rebuild_roaches(obs, state, out):
    # C2 step 3: replace roach losses up to 10 (count includes eggs). Returns True when a roach is due but waits for
    # minerals with its gas available (drones then respect the 'army_floor' reservation).
    if not tech(obs, 97):
        return False
    for larva in free_larvae(obs, state):
        if count(obs, state, 110) >= REBUILD_ROACHES:
            return False
        owned = state['ledger']['reservation'] in [None, 'army_floor']
        if produce(obs, state, out, 110, owned):
            if state['ledger']['reservation'] == 'army_floor':
                release_reservation(state)
            state['larva_cycle'] += 1
            continue
        cost = production_cost(obs, 110)
        if obs['vespene'] >= cost[1] and state['ledger']['supply'] >= cost[2]:
            reserve_item(state, 'army_floor', cost[0], cost[1])
            return state['ledger']['reservation'] == 'army_floor'
        return False
    return False


def rebuild_drones(obs, state, out, blocking):
    # C2 step 4: drones from every remaining free larva up to the cap. Drones ignore every reservation except
    # 'supply' and the ladder's own higher steps (blocking). No drone while supply_left + 8 x pending overlords < 3.
    # Natural missing: drones beyond 16 also respect the natural's 300-mineral 'expansion' reservation.
    cap = rebuild_drone_cap(obs, state)
    made = 0
    for larva in free_larvae(obs, state):
        drones = drone_count(obs, state)
        if drones >= cap or obs['supply_used'] >= 199:
            break
        pending_lords = pending(obs, state, 106) + index(obs)['added'].get(106, 0)
        if state['ledger']['supply'] + 8 * pending_lords < 3:
            state['blockers']['rebuild_drones'] = 'overlord_first'
            break
        held = list(blocking) + ['supply']
        if rebuild_natural_due(state) and drones >= 16:
            held.append('expansion')
        protected = state['ledger']['reservation'] not in held
        if not produce(obs, state, out, 104, protected):
            break
        state['larva_cycle'] += 1
        made += 1
    if made and 'econ_rebuild_first_drone' not in state['milestones']:
        milestone(state, 'econ_rebuild_first_drone', {'drones': drone_count(obs, state), 'cap': cap})
    return made


def rebuild_natural_reservation(obs, state):
    # C2: with the natural missing, its 300 minerals are taken after the Lair and before drones beyond 16.
    if not rebuild_natural_due(state) or drone_count(obs, state) < 16 or state['ledger']['reservation'] is not None:
        return
    reserve_item(state, 'expansion', 300, 0)


def rebuild_ladder(obs, state, out):
    # C2 spending ladder while rebuild_ladder_active: (1) overlords (manage_supply ran just before; drones wait while
    # supply_left + 8 x pending overlords < 3) (2) Lair (3) roach losses to 10 (4) drones to the cap (5) queens to 3
    # (4 with air). The third Hatchery, extractors, ravagers, army floors and non-wave spines are gated elsewhere.
    if not rebuild_ladder_active(state):
        return
    blocking = []
    if rebuild_lair(obs, state, out):
        blocking.append('tech_100')
    rebuild_natural_reservation(obs, state)
    if rebuild_roaches(obs, state, out):
        blocking.append('army_floor')
    rebuild_drones(obs, state, out, blocking)
    wanted = 4 if state['air'] else 3
    for packet in range(max(0, int(wanted - count(obs, state, 126)))):
        if not fund_production(obs, state, out, 126, 'queen'):
            break


def latch_drone_choice(obs, state, workers, drone_due, floor_type, army_mode):
    # C3 latch larva rule. Before the warren completes: zerglings to 4 (floor), remaining larvae drones up to 20.
    # After it completes: no drones while the roach schedule is behind by >= 2; otherwise 1 drone per 2 roaches
    # (larva_cycle % 3 == 0 -> drone) up to 24. A real wave (army_only) keeps larvae on army above 10 drones.
    if army_mode and workers >= 10:
        return False
    if not tech(obs, 97):
        return drone_due and floor_type is None
    if latch_roach_deficit(obs, state) >= 2:
        return False
    return drone_due and state['larva_cycle'] % 3 == 0


def recovery_drone_cap(obs, state):
    return recovery_stage_target(obs, state)


def recovery_drone_priority(obs, state):
    # C5: recovery drone priority applies only while no enemy army >= 4 supply is within 30 of an own townhall
    # and no army-only threat fired this tick.
    if not state['recovery']:
        return False
    if state['production_mode'] == 'army_only' and state.get('army_only_since') == state['now']:
        return False
    return enemy_army_supply_near_towns(obs, 30) < 4


def enemy_army_supply_near_towns(obs, radius):
    key = 'enemy_supply_near_towns_' + str(radius)
    found = cached(obs, key)
    if found is None:
        towns = [u for u in all_townhalls(obs) if u['build_progress'] > 0]
        limit = radius * radius
        rows = [e for e in obs['enemy_units'] if is_enemy_army(e) and any(distance2(e, b) <= limit for b in towns)]
        found = store(obs, key, enemy_supply(rows))
    return found


def floor_honours_reservation(state):
    # C7: army floors yield to a held third/fourth 'expansion' reservation (placed only when home is quiet, not in
    # defend and outside the latch). C3: during the latch the plan orders overlords, queens and spines ahead of the
    # roach schedule, so floors also yield to those reservations.
    reservation = state['ledger']['reservation']
    if reservation == 'expansion':
        return expansion_reservation_binding(state)
    return safety_active(state) and reservation in ['supply', 'queen', 'safety_spine']


def expansion_reservation_binding(state):
    # C7: the third/fourth reservation binds floor spending only while home is not pressured, the army is not
    # defending and the latch is inactive.
    plan = state.get('expansion', {})
    return (plan.get('due') and plan.get('reason') in ['third', 'fourth'] and not state['home']['pressured']
            and state['army']['mode'] != 'defend' and not safety_active(state))


def reserve_expansion_if_due(obs, state):
    # C7: when the third/fourth is due and home is quiet, reserve 300 minerals at the start of macro spending (so
    # overlords, floors, drones and tech honour it) and keep it until the foundation appears, the plan stops being
    # due, or 45 s pass without trip progress (site failure).
    now = state['now']
    rec = state['expansion_reserve']
    if not expansion_reservation_binding(state):
        state['expansion_reserve'] = None
        return False
    trip = state['trip']
    if not trip and resource_in_flight_count(obs, state) >= state['expansion'].get('max_in_flight', 1):
        state['expansion_reserve'] = None
        return False
    candidates = expansion_sites(obs, state)
    if not trip and not candidates:
        state['expansion_reserve'] = None
        return False
    if rec is None or rec['reason'] != state['expansion']['reason']:
        rec = {'since': now, 'progress_at': now, 'reason': state['expansion']['reason'], 'trip_progress_at': None}
        state['expansion_reserve'] = rec
        log_event(state, 'expansion_reserved', {'reason': rec['reason'], 'minerals': obs['minerals']})
    if trip and trip['progress_at'] != rec['trip_progress_at']:
        rec.update(trip_progress_at=trip['progress_at'], progress_at=now)
    submitted = [r for r in state['builds'].values() if r['type'] == 86 and r.get('resource') and r['status'] in ['submitted', 'ordered']]
    if submitted:
        rec['progress_at'] = now
    if now - rec['progress_at'] >= 45:
        key = trip['site_key'] if trip else candidates[0]['key']
        record_site_failure(state, key, 'expansion_reservation_no_progress_45s')
        log_event(state, 'expansion_reservation_released', {'reason': 'no_progress_45s', 'site': key})
        state['expansion_reserve'] = None
        return False
    return reserve_item(state, 'expansion', 300, 0)


def morph_actions(obs, state, out):
    # L1 lurker morph (above ravager morph, below the roach floor) and R2 ravager morph.
    floor = roach_floor(obs, state)
    if count(obs, state, 110) < floor:
        return
    plan = desired_army(obs, state)
    counts = plan['counts']
    desired = plan['desired']
    record = state['lurker_morph']
    if tech(obs, 504) and not record['disabled'] and counts['107'] >= 9 and 3 * counts['502'] < desired['502']:
        hydra = production_actor(obs, state, 502)
        pending_morphs = sum(1 for r in state['morph_lineage'].values() if r['target'] == 502 and not r.get('observed_egg'))
        if hydra and pending_morphs == 0:
            if record['mode'] == 'train':
                produce(obs, state, out, 502, False)
            else:
                cost = production_cost(obs, 502)
                if emit(obs, state, out, hydra, 'cast', {'ability_id': 2332}, cost, False):
                    state['requests'][str(hydra['tag'])] = {'type': 502, 'source': 107, 'ability': 2332, 'until': state['now'] + 3, 'at': state['now']}
                    state['morph_lineage'][str(hydra['tag'])] = {'source': 107, 'target': 502, 'at': state['now'], 'mode': 'cast'}
                    state['roles'][str(hydra['tag'])] = 'morph'
                    note_added(obs, 502, 1)
    # A ravager morph consumes a roach: never morph below the roach floor. C2: none during the rebuild below 30 drones.
    if not rebuild_gate_open(state, REBUILD_ARMY_DRONES):
        return
    if counts['110'] >= 10 and counts['110'] - 1 >= floor and 3 * counts['688'] < desired['688']:
        produce(obs, state, out, 688, False)


def scout_replacement_due(obs, state):
    # SC4/SC8: replace a lost scout ling at most once per 60 s; never during the safety latch.
    scouts = state['scouts']
    if safety_active(state) or not tech(obs, 89) or state['now'] < 150:
        return False
    spare = [u for u in ready(obs, [105]) if state['roles'].get(str(u['tag'])) not in ['scout']]
    if post_latch_scout_resume(state) and len(scouts['lings']) < 2:
        # BO13X(6): the two SC4 scout lings are made if missing right after the latch exit.
        return len(spare) == 0 and pending(obs, state, 105) == 0
    if len(scouts['lings']) >= 2 or state['now'] - scouts['ling_loss_at'] < 60 and scouts['ling_loss_at'] > 0:
        return False
    return len(spare) == 0 and pending(obs, state, 105) == 0 and state['home']['quiet'] >= 15 and scouts['ling_loss_at'] > 0


def post_latch_scout_resume(state):
    s = state['safety']
    return s.get('exited_at') is not None and state['now'] - s['exited_at'] <= 30



# ---------------------------------------------------------------- construction primitives (B1, B4, B6)

def construction_workers(obs, state):
    rows = cached(obs, 'construction_workers')
    if rows is None:
        building_abilities = [creation(obs, t) for t in BUILDINGS]
        busy = [r['worker'] for r in state['builds'].values() if r['status'] in ['submitted', 'ordered']]
        trip = state['trip']
        if trip:
            busy.append(trip['worker'])
        rows = [u for u in ready(obs, [104]) if health(u) >= 0.5 and u['tag'] not in busy
                and str(u['tag']) not in state['evacuations'] and state['roles'].get(str(u['tag'])) not in ['scout', 'evacuating', 'evacuating_now']
                and not any(o['ability_id'] in building_abilities + [1184, 3667] for o in u['orders'])]
        store(obs, 'construction_workers', rows)
    return [u for u in rows if available_actor(state, u)]


def build_structure(obs, state, out, typ, loc, key, placement, preferred, protected):
    old = state['builds'].get(key)
    if old and old['status'] in ['submitted', 'ordered', 'foundation']:
        return 'in_flight'
    if old and old['status'] == 'absent' and state['now'] - old.get('failed_at', old['at']) < (3 if old['attempt'] < 3 else 20):
        return 'retry_backoff'
    if not prerequisites(obs, typ):
        return 'waiting_prerequisite'
    # The pre-moved trip drone is reserved (excluded from the shared builder pool) but is the preferred builder here.
    chosen = own_unit(obs, preferred) if preferred else None
    if chosen and chosen['unit_type'] == 104 and available_actor(state, chosen):
        worker = chosen
    else:
        worker = nearest(construction_workers(obs, state), loc)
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
        'existing': [u['tag'] for t in (TOWNS if typ == 86 else [typ]) for u in units(obs, t)],
        'status': 'submitted', 'at': state['now'], 'attempt': old['attempt'] + 1 if old else 1, 'placement': placement,
        'window': 8 if distance2(worker, loc) <= 100 else 8 + distance(worker, loc) / 3}
    state['task_outcomes'][key] = 'proposed'
    return 'submitted'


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


def home_placement(obs, state, base, typ, attempt):
    patches = index(obs)['minerals'] + index(obs)['geysers']
    structures = [u for u in obs['own_units'] if u['is_structure'] and distance2(u, base) <= 400]
    local = nearby(patches, base, 12)
    choices = []
    for radius in [6, 7, 9, 11]:
        for direction in DIRECTIONS:
            loc = point(obs, base['x'] + radius * direction[0], base['y'] + radius * direction[1])
            if any(distance2(loc, r) < 16 for r in patches) or any(distance2(loc, b) < 16 for b in structures):
                continue
            if not corridor_clear(loc, base, local):
                continue
            choices.append(loc)
    choices.sort(key=lambda p: (-distance2(p, obs['map']['center']), p['x'], p['y']))
    return choices[attempt % len(choices)] if choices else toward(obs, base, obs['map']['center'], -7, 5)


def planned_structure_count(obs, state, typ):
    awaiting = sum(1 for r in state['builds'].values() if r['type'] == typ and r['status'] in ['submitted', 'ordered'])
    return len([u for u in units(obs, typ)]) + awaiting


def ensure_building(obs, state, out, typ, desired, protected):
    if planned_structure_count(obs, state, typ) >= desired or not prerequisites(obs, typ):
        return False
    bases = [b for b in operational_townhalls(obs, state) if safe(state, b, 20)]
    bases.sort(key=lambda b: (distance2(b, obs['map']['start']), b['tag']))
    if not bases:
        return False
    key = 'tech_' + str(typ) + '_' + str(planned_structure_count(obs, state, typ))
    old = state['builds'].get(key)
    loc = home_placement(obs, state, bases[0], typ, old['attempt'] if old else 0)
    return build_structure(obs, state, out, typ, loc, key, 'near', None, protected) == 'submitted'


def request_structure(obs, state, out, typ, desired, purpose):
    # Builds when affordable, otherwise reserves the cost for this purpose (single reservation slot).
    if planned_structure_count(obs, state, typ) >= desired or not prerequisites(obs, typ):
        return 'satisfied_or_waiting_prerequisite'
    owned = state['ledger']['reservation'] in [None, purpose]
    if ensure_building(obs, state, out, typ, desired, owned):
        if state['ledger']['reservation'] == purpose:
            release_reservation(state)
        return 'submitted'
    if construction_workers(obs, state):
        cost = production_cost(obs, typ)
        reserve_item(state, purpose, cost[0], cost[1])
        if cost[1] > obs['vespene']:
            state['gas_item_waiting'] = True
    return 'waiting'


# ---------------------------------------------------------------- expansions from map.expansions (E4-E7)

def record_site_failure(state, key, reason):
    now = state['now']
    rec = state['site_failures'].setdefault(key, {'count': 0, 'until': 0, 'last_at': -999, 'reason': None})
    if now - rec['last_at'] < 3:
        return
    rec.update(count=rec['count'] + 1, last_at=now, reason=reason)
    if rec['count'] >= 2:
        rec.update(until=now + 60, count=0)


def town_at(obs, loc, radius):
    return [u for u in all_townhalls(obs) if distance2(u, loc) <= radius * radius]


def resource_town_count(obs, state):
    count_here = 0
    for site in obs['map']['expansions']:
        if town_at(obs, site, 6):
            count_here += 1
    return count_here


def resource_base_in_flight(obs, state):
    return resource_in_flight_count(obs, state) > 0


def resource_in_flight_count(obs, state):
    found = cached(obs, 'resource_in_flight')
    if found is not None:
        return found
    total = 0
    for u in units(obs, 86):
        if u['build_progress'] < 1 and u['tag'] not in state['macro_tags'] and any(distance2(u, p) <= 36 for p in obs['map']['expansions']):
            total += 1
    for rec in state['builds'].values():
        if rec['type'] == 86 and rec.get('resource') and rec['status'] in ['submitted', 'ordered']:
            total += 1
    return store(obs, 'resource_in_flight', total)


def expansion_sites(obs, state):
    # E4: candidate sites from public map.expansions, filtered by our towns, enemy memory, threat and fresh vision.
    now = state['now']
    start = obs['map']['start']
    natural = enemy_sites(obs)['own_natural']
    towns = [u for u in all_townhalls(obs) if u['build_progress'] >= 1]
    candidates = []
    for site in obs['map']['expansions']:
        if distance2(site, start) <= 16:
            continue
        key = site_key(site)
        if town_at(obs, site, 6):
            continue
        if any(distance2(s, site) <= 100 for s in state['enemy_structures'].values()):
            continue
        if threat_near(state, site, 15, 20):
            continue
        if state['site_failures'].get(key, {}).get('until', 0) > now:
            continue
        ours = own_half(obs, site)
        seen = state['site_seen'].get(key)
        if not ours and not (seen and now - seen['at'] <= 30 and seen['empty']):
            continue
        is_natural = distance2(site, natural) <= 4
        anchor = min([distance2(site, b) for b in towns] + [distance2(site, start)])
        candidates.append({'key': key, 'x': site['x'], 'y': site['y'], 'natural': is_natural, 'ours': ours, 'anchor': anchor})
    candidates.sort(key=lambda c: (not c['natural'], not c['ours'], c['anchor'], c['x'], c['y']))
    return candidates


def expansion_plan(obs, state):
    # E6 schedule: natural, 3rd at 30 drones, 4th at 52 drones + 30 army, 5th at 66 drones or a thinning base;
    # replacement from 12:00 keeps >= 4 full mining bases; critical replacement proceeds under pressure.
    now = state['now']
    workers = drone_count(obs, state)
    towns = resource_town_count(obs, state)
    natural = enemy_sites(obs)['own_natural']
    natural_taken = bool(town_at(obs, natural, 6))
    plan = {'due': False, 'reason': None, 'critical': False, 'max_in_flight': 1}
    bases = [b for b in state['bases'] if b['resource_capable']]
    thinning = any(len(b['patches']) <= 5 or b['minerals'] < 3000 for b in bases)
    if not natural_taken and (tech_started(obs, 89) or now >= 100) and workers >= 16:
        rebuilt = 'natural_built' in state['milestones']
        # C5: a lost natural is due again after 20 s quiet; the ratio is the full-force ratio (999 with no threats).
        if not rebuilt or state['home']['quiet'] >= 20 and state['home']['full_ratio'] >= 1.0:
            plan.update(due=True, reason='natural')
    elif natural_taken:
        milestone(state, 'natural_built', {})
    if not plan['due'] and towns == 2 and not safety_active(state):
        third_drones = 26 if state['early_build'] == 'economic' else 30
        # C7: also due at 4:45 with home quiet >= 20 s and >= 24 drones.
        timed = now >= 285 and state['home']['quiet'] >= 20 and workers >= 24
        # C3: the parent's 'third due at any latch exit' becomes 'latch exited and (28 completed drones or the
        # rebuild ended)'.
        after_latch = latch_exited(state) and rebuild_gate_open(state, REBUILD_THIRD_DRONES)
        if workers >= third_drones or after_latch or state['early_build'] == 'economic' and now >= 210 or timed:
            plan.update(due=True, reason='third')
        if plan['due'] and not rebuild_gate_open(state, REBUILD_THIRD_DRONES):
            # C2/C3: no third resource Hatchery below 28 completed drones while the rebuild is active.
            plan.update(due=False, reason='deferred_econ_rebuild')
    if not plan['due'] and towns == 3 and workers >= 52 and army_supply(obs) >= 30:
        plan.update(due=True, reason='fourth')
    if not plan['due'] and towns == 4 and (workers >= 66 or thinning):
        plan.update(due=True, reason='fifth')
    if not plan['due'] and now >= 720 and towns >= 2:
        if state['full_bases'] < 4 or thinning or state['remaining_minerals'] < 12000:
            plan.update(due=True, reason='replacement')
    if state['remaining_minerals'] < 6000 or state['mining_bases'] <= 2 and now >= 600:
        plan['max_in_flight'] = 2
    if now >= 300 and state['mining_bases'] <= 1 and workers >= 8 or not operational_townhalls(obs, state) and units(obs, 104):
        plan.update(due=True, reason='critical_replacement', critical=True, max_in_flight=2)
    if obs['minerals'] > 1500 and obs['supply_used'] >= 190 and now >= 600:
        plan.update(due=True, reason=plan['reason'] or 'bank_replacement')
    # Defer only under real pressure (local ratio < 1.5 or damage in the last 15 s), not for a lone scout.
    if plan['due'] and not plan['critical'] and state['home'].get('pressured') and plan['reason'] != 'natural':
        plan.update(due=False, reason='deferred_home_pressure')
    if plan['due'] and safety_active(state) and plan['reason'] not in ['natural', 'critical_replacement']:
        plan.update(due=False, reason='deferred_safety_latch')
    state['expansion'] = plan


def mineral_income_estimate(obs, state):
    miners = sum(1 for w in units(obs, 104) if state['roles'].get(str(w['tag'])) == 'miner')
    return 0.9 * miners


def abandon_trip(obs, state, out, reason):
    trip = state['trip']
    if not trip:
        return
    worker = own_unit(obs, trip['worker'])
    state['trip'] = None
    state['task_outcomes']['expansion_trip'] = reason
    if worker and not has_order(worker, creation(obs, 86)):
        state['roles'][str(worker['tag'])] = 'miner'


def evacuate_worker(obs, state, out, worker):
    goal = safe_home_point(obs, state, worker)
    state['evacuations'][str(worker['tag'])] = {'x': goal['x'], 'y': goal['y'], 'at': state['now']}
    state['roles'][str(worker['tag'])] = 'evacuating'
    command(obs, state, out, worker, 'move', goal, True)


def recover_evacuations(obs, state, out):
    for key in list(state['evacuations'].keys()):
        rec = state['evacuations'][key]
        worker = own_unit(obs, int(key))
        if worker is None or state['now'] - rec['at'] > 30:
            state['evacuations'].pop(key)
            if worker:
                state['roles'][key] = 'miner'
            continue
        if distance2(worker, rec) <= 36 and safe(state, worker, 14):
            state['evacuations'].pop(key)
            state['roles'][key] = 'miner'
            continue
        state['roles'][key] = 'evacuating'
        command(obs, state, out, worker, 'move', point(obs, rec['x'], rec['y']), False)


def manage_expansion(obs, state, out):
    plan = state.get('expansion', {'due': False})
    trip = state['trip']
    if not plan['due']:
        if trip:
            abandon_trip(obs, state, out, 'expansion_no_longer_due')
        return 'not_due'
    if resource_in_flight_count(obs, state) >= plan['max_in_flight'] and not trip:
        return 'in_flight'
    candidates = expansion_sites(obs, state)
    site = None
    if trip:
        site = next_row([dict(c, tag=c['key']) for c in candidates], trip['site_key'])
        if site is None:
            abandon_trip(obs, state, out, 'site_no_longer_candidate')
            trip = None
    if site is None:
        if not candidates:
            state['blockers']['expansion'] = 'no_safe_unoccupied_site'
            return 'no_site'
        site = candidates[0]
    loc = point(obs, site['x'], site['y'])
    if trip is None:
        workers = construction_workers(obs, state)
        worker = nearest([w for w in workers if state['roles'].get(str(w['tag'])) == 'miner'] or workers, loc)
        if not worker:
            return 'waiting_builder'
        eta = distance(worker, loc) / 3.9
        # C7: with the 300 reservation already held, a due third/fourth pre-moves at a 200 projection (was 280).
        premove = 200 if plan['reason'] in ['third', 'fourth'] else 280
        if obs['minerals'] + mineral_income_estimate(obs, state) * eta < premove and not plan['critical']:
            return 'waiting_to_premove'
        trip = {'worker': worker['tag'], 'site_key': site['key'], 'site': {'x': loc['x'], 'y': loc['y']}, 'at': state['now'],
                'best': distance(worker, loc), 'progress_at': state['now'], 'stalls': 0, 'attempt': 0, 'reason': plan['reason']}
        state['trip'] = trip
    worker = own_unit(obs, trip['worker'])
    if worker is None:
        record_site_failure(state, trip['site_key'], 'builder_lost')
        state['trip'] = None
        return 'builder_lost'
    state['roles'][str(worker['tag'])] = 'builder'
    rec = state['builds'].get('resource_' + trip['site_key'])
    if rec and rec['status'] == 'foundation':
        state['trip'] = None
        return 'foundation'
    if not safe(state, worker, 10) or threat_near(state, loc, 12, 5):
        record_site_failure(state, trip['site_key'], 'unsafe_trip')
        state['trip'] = None
        evacuate_worker(obs, state, out, worker)
        return 'unsafe'
    gap = distance(worker, loc)
    if gap <= trip['best'] - 1:
        trip.update(best=gap, progress_at=state['now'])
    if gap > 4 and state['now'] - trip['progress_at'] >= 10:
        trip['stalls'] += 1
        trip['progress_at'] = state['now']
        if trip['stalls'] >= 2:
            record_site_failure(state, trip['site_key'], 'builder_no_progress')
            record_site_failure(state, trip['site_key'], 'builder_no_progress_repeat')
            state['trip'] = None
            evacuate_worker(obs, state, out, worker)
            return 'blocked'
    if plan['critical'] and plan['reason'] == 'critical_replacement':
        state['rally_override'] = {'x': loc['x'], 'y': loc['y'], 'at': state['now']}
    if has_order(worker, creation(obs, 86)):
        return 'ordered'
    if gap > 6 and (not rec or rec['status'] not in ['submitted', 'ordered']):
        command(obs, state, out, worker, 'move', loc, False)
        if obs['minerals'] < 300:
            reserve_item(state, 'expansion', 300, 0)
        return 'travel'
    key = 'resource_' + trip['site_key']
    placement = 'exact' if trip['attempt'] == 0 else 'near'
    owned = state['ledger']['reservation'] in [None, 'expansion'] or plan['critical']
    outcome = build_structure(obs, state, out, 86, loc, key, placement, worker['tag'], owned)
    if outcome == 'submitted':
        state['builds'][key].update(resource=True, site_key=trip['site_key'], site={'x': loc['x'], 'y': loc['y']}, window=12)
        trip['attempt'] += 1
        if state['ledger']['reservation'] == 'expansion':
            release_reservation(state)
    elif outcome == 'waiting_resources':
        reserve_item(state, 'expansion', 300, 0)
    elif outcome == 'retry_backoff' and trip['attempt'] >= 2:
        state['trip'] = None
        return 'site_failed'
    return outcome


# ---------------------------------------------------------------- gas, opening and static defense

def manage_gas(obs, state, out):
    demand = state['gas_demand']
    operating = operating_extractors(obs, state)
    outstanding = sum(1 for r in state['builds'].values() if r['type'] == 88 and r['status'] in ['submitted', 'ordered'])
    unfinished = len([u for u in units(obs, 88) if u['build_progress'] < 1])
    if len(operating) + outstanding + unfinished >= demand:
        return
    bases = operational_townhalls(obs, state)
    taken = units(obs, 88)
    geysers = [g for g in index(obs)['geysers'] if any(distance2(g, b) <= 144 for b in bases)
               and safe(state, g, 15) and not nearby(taken, g, 3)
               and not any(r['type'] == 88 and r['status'] in ['submitted', 'ordered'] and distance2(r['point'], g) < 9 for r in state['builds'].values())]
    geysers.sort(key=lambda g: (distance2(g, obs['map']['start']), g['tag']))
    if geysers:
        g = geysers[0]
        state['task_outcomes']['gas'] = build_structure(obs, state, out, 88, g, 'gas_' + str(g['tag']), 'exact', None, False)


def execute_opening(obs, state, out):
    # BO4 pool, BO6 gas, BO8 queen + lings, BO10 warren. The natural (BO7) runs through manage_expansion.
    workers = drone_count(obs, state)
    now = state['now']
    if not planned_structure_count(obs, state, 89):
        due = workers >= 15 or now >= 100 or workers >= 10 and state['home']['pressured']
        if due:
            request_structure(obs, state, out, 89, 1, 'pool')
    if tech(obs, 89):
        manage_queens(obs, state, out)
    manage_gas(obs, state, out)
    aggressive = safety_active(state)
    if tech(obs, 89) and not planned_structure_count(obs, state, 97):
        if workers >= 18 or now >= 160 or aggressive or state['home']['pressured']:
            request_structure(obs, state, out, 97, 1, 'warren')


def own_natural_town(obs, state):
    natural = enemy_sites(obs)['own_natural']
    towns = town_at(obs, natural, 6)
    return towns[0] if towns else None


def spine_direction(obs, state, base):
    # C2: face the observed approach (latest enemy army >= 4 supply within 45 of this base, <= 180 s old), else the
    # enemy natural, else the map centre. Main spines with the natural gone face the ramp toward our natural site.
    own_nat = enemy_sites(obs)['own_natural']
    if distance2(base, obs['map']['start']) <= 36 and own_natural_town(obs, state) is None:
        return own_nat
    approach = state.get('approach')
    if approach and state['now'] - approach['at'] <= 180 and distance2(approach, base) <= 2025 and distance2(approach, base) >= 4:
        return {'x': approach['x'], 'y': approach['y']}
    enemy_nat = enemy_sites(obs)['natural']
    if distance2(enemy_nat, base) >= 4:
        return enemy_nat
    return obs['map']['center']


def spine_point(obs, state, base, index_number):
    lateral = [-2.5, 2.5, 0, -5, 5][index_number % 5]
    return toward(obs, base, spine_direction(obs, state, base), 6, lateral)


def spine_point_contested(obs, loc):
    # C2: a foundation started next to >= 4 enemy army supply dies while building (game 04 L51).
    return enemy_supply([e for e in nearby(obs['enemy_units'], loc, 8) if is_enemy_army(e)]) >= 4


def place_spines(obs, state, out, base, wanted, label, protected):
    existing = len(nearby(units(obs, 98), base, 12))
    requests = sum(1 for r in state['builds'].values() if r['type'] == 98 and r['status'] in ['submitted', 'ordered'] and distance2(r['point'], base) <= 196)
    if existing + requests >= wanted:
        return 'satisfied'
    key = label + '_' + str(base['tag']) + '_' + str(existing + requests)
    loc = spine_point(obs, state, base, existing + requests)
    if spine_point_contested(obs, loc):
        state['blockers'][label] = 'spine_point_contested'
        return 'contested'
    outcome = build_structure(obs, state, out, 98, loc, key, 'near', None, protected)
    if outcome == 'waiting_resources' and construction_workers(obs, state):
        reserve_item(state, label, 100, 0)
    return outcome


def safety_structures(obs, state, out):
    # BO13S(a): 2 natural spines reserved ahead of drones; A0 insurance: 1 natural spine by 4:00.
    if not tech(obs, 89):
        return
    natural = own_natural_town(obs, state)
    base = natural if natural and natural['build_progress'] >= 1 else None
    if base is None and natural is None:
        towns = operational_townhalls(obs, state)
        base = towns[0] if towns and safety_active(state) else None
    if base is None:
        recovery_spines(obs, state, out)
        return
    if safety_active(state):
        # C3: latch spines 2-4, protected against every reservation except supply.
        protected = state['ledger']['reservation'] != 'supply'
        state['task_outcomes']['safety_spines'] = place_spines(obs, state, out, base, latch_spine_goal(obs, state), 'safety_spine', protected)
    elif state['early_build'] == 'incomplete' and state['now'] < 330:
        state['task_outcomes']['insurance_spine'] = place_spines(obs, state, out, base, 1, 'insurance_spine', False)
    recovery_spines(obs, state, out)
    if rebuild_ladder_active(state):
        # C3: no non-wave spine while the rebuild ladder runs (A8 pressure spines in defensive_structures stay).
        return
    if state['now'] - state.get('midgame_threat_at', -999) <= 30 and state['now'] <= 660:
        exposed = most_exposed_base(obs, state)
        if exposed:
            state['task_outcomes']['threat_spines'] = place_spines(obs, state, out, exposed, 2, 'threat_spine', False)


def latch_spine_goal(obs, state):
    # C3: 2 spines; a 3rd when >= 6 enemy roaches have been seen (memory maximum) or the estimate reaches 900;
    # a 4th when the estimate reaches 1300 (calibration values).
    estimate = state['estimate']['value']
    goal = 2
    if state['facts'].get('roaches_remembered_max', 0) >= 6 or estimate >= 900:
        goal = 3
    if estimate >= 1300:
        goal = 4
    return goal


def recovery_spines(obs, state, out):
    # C5: in recovery mode 2 spines at the most exposed remaining base, at most 6 spines in total.
    # C3: none while the rebuild ladder runs.
    if not state['recovery'] or len(units(obs, 98)) >= 6 or rebuild_ladder_active(state):
        return
    exposed = most_exposed_base(obs, state)
    if exposed:
        state['task_outcomes']['recovery_spines'] = place_spines(obs, state, out, exposed, 2, 'recovery_spine', False)


def most_exposed_base(obs, state):
    towns = [b for b in operational_townhalls(obs, state) if b['tag'] not in state['macro_tags']]
    if not towns:
        return None
    enemy = enemy_start(obs)
    return min(towns, key=lambda b: (distance2(b, enemy), b['tag']))


def local_air_insurance(obs, state):
    facts = state['facts']
    return state['air'] or 'spire_seen_at' in facts or any(e['unit_type'] in [108, 114] and state['now'] - e['seen'] <= 120 for e in state['enemy_mobile'].values())


def defensive_structures(obs, state, out):
    # B3: pressure spines (1, or 2 vs >1.5x ground), spores per mining base on air capability (2 vs >= 6 air).
    if not tech(obs, 89):
        return
    prune_a8_spines(obs, state)
    air_known = local_air_insurance(obs, state)
    for base in state['bases']:
        ground = [e for e in nearby(obs['enemy_units'], base, 25) if not e['is_flying'] and is_enemy_army(e)]
        air = [e for e in nearby(obs['enemy_units'], base, 14) if e['is_flying'] and is_enemy_army(e)]
        if ground and state['home']['pressured']:
            wanted = 1
            local = nearby(army_units(obs) + ready(obs, [126, 98]), base, 12)
            assessment = assess(obs, state, local, ground)
            if assessment['ground'] > 1.5 * assessment['own_ground']:
                wanted = 2
                if latch_exited(state):
                    wanted = max(wanted, a8_spine_goal(obs, state, base))
            urgent = state['ledger']['reservation'] not in ['supply']
            place_spines(obs, state, out, base, wanted, 'pressure_spine', urgent)
        if air_known and base['resource_capable']:
            wanted = 2 if len(air) >= 6 else 1
            existing = len(nearby(units(obs, 99), base, 12))
            requests = sum(1 for r in state['builds'].values() if r['type'] == 99 and r['status'] in ['submitted', 'ordered'] and distance2(r['point'], base) <= 144)
            if existing + requests < wanted:
                patches = [p for p in index(obs)['minerals'] if p['tag'] in base['patches']]
                loc = toward(obs, base, center(patches, base), 3, 2 if existing else -2)
                key = 'spore_' + str(base['tag']) + '_' + str(existing + requests)
                outcome = build_structure(obs, state, out, 99, loc, key, 'near', None, bool(air))
                if outcome == 'waiting_resources' and air and construction_workers(obs, state):
                    reserve_item(state, 'spore', 75, 0)


def a8_spine_goal(obs, state, base):
    # A8: a post-exit wave adds 1 spine to the attacked base on top of the spines it had when the wave began
    # (the latch spines would otherwise already satisfy the parent 2-spine pressure rule).
    record = state['safety']['a8_spines']
    key = str(base['tag'])
    if key not in record:
        record[key] = len(nearby(units(obs, 98), base, 12))
    return record[key] + 1


def prune_a8_spines(obs, state):
    # One baseline per attacked base per wave: removed after 20 s of home quiet or when the base is gone.
    record = state['safety']['a8_spines']
    for key in list(record.keys()):
        if state['home']['quiet'] >= 20 or own_unit(obs, int(key)) is None:
            record.pop(key)


def bank_spending(obs, state, out):
    # E10: with a large bank at max supply, fortify outer mining bases (2 spines + 1 spore each, <= 10 spines).
    if obs['minerals'] <= 1500 or obs['supply_used'] < 190:
        return
    main = nearest(operational_townhalls(obs, state), obs['map']['start'])
    total_spines = len(units(obs, 98))
    for base in state['bases']:
        if not base['resource_capable'] or main and base['tag'] == main['tag'] or total_spines >= 10:
            continue
        if len(nearby(units(obs, 98), base, 12)) < 2:
            place_spines(obs, state, out, base, 2, 'outer_spine', False)
            total_spines += 1
        if len(nearby(units(obs, 99), base, 12)) < 1:
            patches = [p for p in index(obs)['minerals'] if p['tag'] in base['patches']]
            loc = toward(obs, base, center(patches, base), 3, 0)
            build_structure(obs, state, out, 99, loc, 'outer_spore_' + str(base['tag']), 'near', None, False)


def rebuild_key_structures(obs, state, out):
    # B5: a lost key structure is rebuilt (pool > warren > den > evo > lurker den > pit) once its area is quiet.
    if state['home']['enemies']:
        return
    for typ in [89, 97, 91, 90, 504, 94]:
        if 'ready_' + str(typ) not in state['milestones'] or planned_structure_count(obs, state, typ) > 0:
            continue
        if not prerequisites(obs, typ):
            continue
        outcome = request_structure(obs, state, out, typ, 1, 'rebuild_' + str(typ))
        state['task_outcomes']['rebuild_' + str(typ)] = outcome
        return


def macro_hatchery_due(obs, state):
    # E9: larva-only hatchery when larva-starved with a bank and all injects on lock; at most 2.
    if len(state['macro_tags']) + sum(1 for r in state['builds'].values() if r.get('macro') and r['status'] in ['submitted', 'ordered']) >= 2:
        return False
    if state['expansion'].get('critical'):
        return False
    starved = sum(r['duration'] for r in state['starved_samples'])
    towns = operational_townhalls(obs, state)
    injected = all(state['inject_locks'].get(str(b['tag']), 0) > state['now'] for b in towns) if towns else False
    remax = obs['minerals'] > 1500 and len(units(obs, 151)) < 3 and obs['supply_used'] < 185 and state['now'] >= 600
    if remax:
        return True
    return drone_count(obs, state) >= 44 and starved >= 20 and obs['minerals'] >= 500 and injected


def natural_fallback_hatchery(obs, state):
    # BO7 recovery: natural blocked past 2:30 -> a main macro hatchery as larva source while retrying the natural.
    natural = enemy_sites(obs)['own_natural']
    if state['now'] < 150 or town_at(obs, natural, 6) or state['macro_tags']:
        return False
    return state['site_failures'].get(site_key(natural), {}).get('until', 0) > state['now'] and obs['minerals'] >= 300


def build_macro_hatchery(obs, state, out):
    bases = operational_townhalls(obs, state)
    if not bases:
        return
    base = nearest(bases, obs['map']['start'])
    key = 'macro_hatch_' + str(len(state['macro_tags']))
    old = state['builds'].get(key)
    loc = home_placement(obs, state, base, 86, (old['attempt'] if old else 0) + 3)
    if build_structure(obs, state, out, 86, loc, key, 'near', None, False) == 'submitted':
        state['builds'][key]['macro'] = True


def recovery_actions(obs, state, out):
    if not effective_workers(obs, state, False) and units(obs, 151):
        fund_production(obs, state, out, 104, 'last_worker')
    for rec in state['builds'].values():
        if rec['status'] in ['submitted', 'ordered'] and state['now'] - rec['at'] >= 24:
            worker = own_unit(obs, rec['worker'])
            if worker and has_order(worker, creation(obs, rec['type'])):
                command(obs, state, out, worker, 'move', safe_home_point(obs, state, worker), True)
                rec.update(status='absent', outcome='stalled_build_order_recovered', failed_at=state['now'])
    for typ in BUILDINGS:
        for unit in units(obs, typ):
            if unit['build_progress'] >= 1 or unit['unit_type'] in TOWNS and str(unit['tag']) in state['town_memory'] and state['town_memory'][str(unit['tag'])]['operational']:
                continue
            misplaced = any(r.get('tag') == unit['tag'] and r.get('misplaced') for r in state['builds'].values())
            larva_needed = not operational_townhalls(obs, state) or sum(r['duration'] for r in state['starved_samples']) >= 20
            if misplaced and unit['build_progress'] < 0.4 and not larva_needed:
                cast_ability(obs, state, out, unit, 314, None, 0, 3, 'cancel_misplaced')
                continue
            if misplaced and unit['tag'] not in state['macro_tags']:
                state['macro_tags'].append(unit['tag'])
            enemies = [e for e in nearby(obs['enemy_units'], unit, 10) if is_enemy_combat(e)]
            if health(unit) < 0.3 and enemies:
                defenders = nearby(army_units(obs) + ready(obs, [126]), unit, 12)
                if assess(obs, state, defenders, enemies)['ratio'] < 0.85:
                    cast_ability(obs, state, out, unit, 314, None, 0, 3, 'cancel_dying')



# ---------------------------------------------------------------- technology and research (T1-T5)

def detection_needed(state):
    det = state['detection']
    return det['required_since'] is not None or any(e['unit_type'] in [503, 118, 117, 127] and state['now'] - e['seen'] <= 90 for e in state['enemy_mobile'].values()) or 'lurker_den_seen_at' in state['facts']


def next_technology(obs, state):
    if not tech(obs, 97):
        return None
    now = state['now']
    workers = drone_count(obs, state)
    latch = safety_active(state)
    roaches = count(obs, state, 110)
    supply = army_supply(obs)
    if not tech_started(obs, 100) and not latch:
        standard = roaches >= 4 and count(obs, state, 126) >= 2 and workers >= 28
        economic = state['early_build'] == 'economic' and now >= 255 and roaches >= 4
        # BO13X(3): the Lair starts as soon as 100 gas is available after the exit (banked latch gas).
        after_latch = latch_exited(state)
        air = state['air'] and roaches >= 6 and workers >= 18
        if standard or economic or after_latch or air or now >= 420 and roaches >= 6:
            return {'kind': 'train', 'type': 100}
    if latch:
        return None
    if tech(obs, 100) and planned_structure_count(obs, state, 91) == 0:
        return {'kind': 'build', 'type': 91, 'desired': 1}
    if planned_structure_count(obs, state, 90) < 1 and workers >= 38:
        return {'kind': 'build', 'type': 90, 'desired': 1}
    overseers = count(obs, state, 129)
    if tech(obs, 100) and tech_started(obs, 91) and overseers < (2 if supply >= 80 or detection_needed(state) else 1):
        return {'kind': 'train', 'type': 129}
    if (state['heavy_air'] or state['mutalisks'] >= 4 or state['broodlords'] >= 1) and tech(obs, 100) and planned_structure_count(obs, state, 92) == 0:
        return {'kind': 'build', 'type': 92, 'desired': 1}
    if planned_structure_count(obs, state, 90) < 2 and workers >= 52 and supply >= 30:
        return {'kind': 'build', 'type': 90, 'desired': 2}
    lurker_delay = 480 <= now <= 540 and supply < 40
    air_first = local_air_insurance(obs, state) and len(units(obs, 99)) < max(1, state['mining_bases'])
    if tech(obs, 91) and tech(obs, 100) and planned_structure_count(obs, state, 504) == 0 and workers >= 50 \
            and len(operating_extractors(obs, state)) >= 4 and not lurker_delay and not air_first and not state['lurker_morph']['disabled']:
        return {'kind': 'build', 'type': 504, 'desired': 1}
    if tech(obs, 100) and planned_structure_count(obs, state, 94) == 0 and workers >= 55 and upgrade_started(obs, 59) and upgrade_started(obs, 56):
        return {'kind': 'build', 'type': 94, 'desired': 1}
    if tech(obs, 94) and not tech_started(obs, 101):
        return {'kind': 'train', 'type': 101}
    return None


def tech_allowed_under_pressure(obs, state, item):
    # T3/A8: tech continues during home pressure when minerals > 400; producers/sites are safety-filtered
    # (production_actor safe(15) for Lair/Hive, ensure_building uses safe bases). Overseers are always allowed.
    if not item or not state['home']['pressured']:
        return True
    return item['type'] == 129 or obs['minerals'] > 400


def tech_item_action(obs, state, out, item):
    # T3: tech never preempts floors (macro order); it reserves only after waiting 30 s for resources.
    if not item:
        state['tech_wait'] = {}
        return
    typ = item['type']
    purpose = 'tech_' + str(typ)
    key = str(typ)
    since = state['tech_wait'].get(key)
    if since is None:
        state['tech_wait'] = {key: state['now']}
        since = state['now']
    owned = state['ledger']['reservation'] == purpose
    if item['kind'] == 'build':
        done = ensure_building(obs, state, out, typ, item.get('desired', 1), owned)
        actionable = bool(construction_workers(obs, state))
    else:
        done = produce(obs, state, out, typ, owned)
        actionable = production_actor(obs, state, typ) is not None
    if done:
        if owned:
            release_reservation(state)
        state['tech_wait'] = {}
        state['task_outcomes'][purpose] = 'proposed'
        return
    cost = production_cost(obs, typ)
    if cost[1] > obs['vespene']:
        state['gas_item_waiting'] = True
    if actionable and state['now'] - since >= 30 and not state['home']['pressured']:
        reserve_item(state, purpose, cost[0], cost[1])
    state['task_outcomes'][purpose] = 'waiting_' + ('resources' if actionable else 'producer')


def upgrade_order(state):
    rows = list(UPGRADES)
    if 'ultra' in state['composition']['seen']:
        # T5/A6: armor 2/3 ahead of missile 2/3 against ultralisks.
        armor = [r for r in rows if r[0] in [57, 58]]
        rest = [r for r in rows if r[0] not in [57, 58]]
        first = [r for r in rest if r[0] not in [60, 61]]
        rows = first + armor + [r for r in rest if r[0] in [60, 61]]
    return rows


def research_eligible(obs, state, row):
    upgrade, producers, ability, minerals, gas, prior, prerequisite = row
    if upgrade in obs['upgrades'] or prior and prior not in obs['upgrades']:
        return False
    if prerequisite and not tech(obs, prerequisite):
        return False
    if state['now'] < state['research_attempts'].get(str(upgrade), {}).get('retry_at', 0):
        return False
    if upgrade_started(obs, upgrade) or any(r.get('upgrade') == upgrade for r in state['requests'].values()):
        return False
    if upgrade in [134, 135] and count(obs, state, 107) < 6:
        return False
    if upgrade == 62 and not (upgrade_started(obs, 134) and upgrade_started(obs, 135)):
        return False
    if upgrade == 293 and count(obs, state, 502) < 4:
        return False
    if upgrade in [56, 60, 57, 61, 58] and len(operating_extractors(obs, state)) < 4 and obs['vespene'] < gas + 100:
        return False
    return bool(research_producers(obs, state, producers))


def research_producers(obs, state, producers):
    main = nearest(operational_townhalls(obs, state), obs['map']['start'])
    rows = [u for u in ready(obs, producers) if not u['orders'] and available_actor(state, u) and not is_morphing(u, state) and safe(state, u, 15)]
    if 86 in producers and main:
        rows.sort(key=lambda u: (u['tag'] == main['tag'], u['tag']))
    return rows


def research_actions(obs, state, out):
    paused = state['home']['pressured'] and obs['minerals'] <= 400
    if paused or state.get('expansion', {}).get('critical'):
        return
    for key in list(state['research_wait'].keys()):
        if int(key) in obs['upgrades'] or upgrade_started(obs, int(key)):
            state['research_wait'].pop(key)
    for row in upgrade_order(state):
        if not research_eligible(obs, state, row):
            continue
        upgrade, producers, ability, minerals, gas, prior, prerequisite = row
        actor = research_producers(obs, state, producers)[0]
        purpose = 'upgrade_' + str(upgrade)
        owned = state['ledger']['reservation'] == purpose
        if emit(obs, state, out, actor, 'research', {'upgrade_id': upgrade}, [minerals, gas, 0], owned):
            if owned:
                release_reservation(state)
            state['requests'][str(actor['tag'])] = {'upgrade': upgrade, 'source': actor['unit_type'], 'ability': ability, 'until': state['now'] + 5}
            state['task_outcomes'][purpose] = 'proposed'
            continue
        if gas > obs['vespene']:
            state['gas_item_waiting'] = True
        key = str(upgrade)
        since = state['research_wait'].get(key)
        if since is None:
            state['research_wait'][key] = state['now']
        elif state['now'] - since >= 30 and state['ledger']['reservation'] is None:
            reserve_item(state, purpose, minerals, gas)
        break


# ---------------------------------------------------------------- macro_actions leaf

def macro_actions(obs, state):
    out = []
    recover_evacuations(obs, state, out)
    reserve_expansion_if_due(obs, state)
    manage_supply(obs, state, out)
    recovery_actions(obs, state, out)
    safety_structures(obs, state, out)
    # C2: the rebuild ladder spends right after supply/recovery/safety and before floors, expansion and tech.
    rebuild_ladder(obs, state, out)
    execute_opening(obs, state, out)
    floor_type = army_floor_type(obs, state)
    if floor_type is not None:
        army_production(obs, state, out)
    # Floors spend first (above); bases come next and both precede tech (T3).
    state['task_outcomes']['expansion'] = manage_expansion(obs, state, out)
    rebuild_key_structures(obs, state, out)
    defensive_structures(obs, state, out)
    item = next_technology(obs, state)
    tech_item_action(obs, state, out, item if tech_allowed_under_pressure(obs, state, item) else None)
    research_actions(obs, state, out)
    morph_actions(obs, state, out)
    army_production(obs, state, out)
    if macro_hatchery_due(obs, state) or natural_fallback_hatchery(obs, state):
        build_macro_hatchery(obs, state, out)
    bank_spending(obs, state, out)
    if state['ledger']['reservation'] is None:
        state['obligation'] = None
    return result(state, out)



# ---------------------------------------------------------------- queens: inject, transfuse, creep (Q1-Q3)

def queen_heal_target(obs, state, queen):
    bases = all_townhalls(obs)
    rows = [u for u in own_near(obs, queen, 7) if u['tag'] != queen['tag'] and not u['is_flying']
            and u['build_progress'] >= 1 and health(u) < 0.5 and u['health_max'] - u['health'] >= 75
            and any(distance2(u, b) <= 625 for b in bases)
            and state['heal_locks'].get(str(u['tag']), 0) <= state['now']]
    rank = {126: 0, 502: 1, 503: 1, 110: 2, 107: 2, 688: 2, 98: 3}
    rows.sort(key=lambda u: (rank.get(u['unit_type'], 4), health(u), u['tag']))
    return rows[0] if rows else None


def creep_destination(obs, state, base):
    trip = state['trip']
    if trip:
        return point(obs, trip['site']['x'], trip['site']['y'])
    sites = expansion_sites(obs, state)
    if sites:
        return point(obs, sites[0]['x'], sites[0]['y'])
    return position(obs['map']['center'])


def creep_point(obs, state, base, queen):
    goal = creep_destination(obs, state, base)
    structures = [u for u in obs['own_units'] if u['is_structure'] and distance2(u, base) <= 225]
    tumors = units(obs, 87) + units(obs, 137) + units(obs, 138)
    for amount in [6, 8, 5, 7, 4]:
        for lateral in [0, 3, -3]:
            loc = toward(obs, base, goal, amount, lateral)
            if any(distance2(loc, s) < 9 for s in structures):
                continue
            if any(distance2(loc, t) < 16 for t in tumors):
                continue
            if any(distance2(loc, p) < 4 for p in state['creep']['failed']):
                continue
            return loc
    return None


def queen_actions(obs, state):
    out = []
    now = state['now']
    home = state['home']
    fight_home = bool(home['enemies'])
    for queen in ready(obs, [126]):
        if not available_actor(state, queen):
            continue
        key = str(queen['tag'])
        threats = [e for e in nearby(obs['enemy_units'], queen, 10) if can_hit(e, queen) and is_enemy_combat(e)]
        if health(queen) < 0.25 and threats:
            command(obs, state, out, queen, 'move', toward(obs, queen, nearest(threats, queen), -6, 0), True)
            continue
        heal = queen_heal_target(obs, state, queen) if queen['energy'] >= 50 else None
        in_fight = bool(threats) or fight_home and home['point'] and distance2(queen, home['point']) <= 400
        if heal and in_fight and cast_ability(obs, state, out, queen, 1664, target(heal), 50, 2, 'heal_' + str(heal['tag'])):
            state['heal_locks'][str(heal['tag'])] = now + 2
            continue
        base = own_unit(obs, state['queen_roles'].get(key))
        due = base and base['build_progress'] >= 1 and state['inject_locks'].get(str(base['tag']), 0) <= now
        owner = any(c['ability'] == 251 and c['target_tag'] == (base['tag'] if base else None) and c['status'] in ['proposed', 'ordered'] for c in state['casts'].values())
        if due and queen['energy'] >= 25 and not owner:
            if distance2(queen, base) > 36:
                command(obs, state, out, queen, 'move', toward(obs, base, queen, 3, 0), False)
                continue
            if cast_ability(obs, state, out, queen, 251, target(base), 25, 5, 'inject_' + str(base['tag'])):
                continue
        if heal and cast_ability(obs, state, out, queen, 1664, target(heal), 50, 2, 'heal_' + str(heal['tag'])):
            state['heal_locks'][str(heal['tag'])] = now + 2
            continue
        role = state['roles'].get(key)
        if defensive_queen_position(obs, state, out, queen, role, base):
            continue
        if role == 'army_queen' and fight_home and home['point']:
            enemies = [e for e in nearby(obs['enemy_units'], home['point'], 12) if can_hit(queen, e) and is_enemy_combat(e)]
            goal = target(nearest(enemies, queen)) if enemies and distance2(queen, home['point']) <= 225 else home['point']
            command(obs, state, out, queen, 'attack', goal, False)
            continue
        enemies = [e for e in nearby(obs['enemy_units'], queen, 9) if can_hit(queen, e) and (is_enemy_combat(e) or e['unit_type'] in WORKERS)]
        if enemies:
            command(obs, state, out, queen, 'attack', target(nearest(enemies, queen)), False)
            continue
        if base:
            if distance2(queen, base) > 49:
                command(obs, state, out, queen, 'move', toward(obs, base, obs['map']['center'], 3, 0), False)
            continue
        if queen_creep(obs, state, out, queen):
            continue
        towns = [b for b in operational_townhalls(obs, state) if safe(state, b, 20)]
        anchor = nearest(towns, queen)
        if anchor and distance2(queen, anchor) > 81:
            command(obs, state, out, queen, 'move', toward(obs, anchor, obs['map']['center'], 4, 0), False)
    tumor_spread(obs, state, out)
    return result(state, out)


def defensive_queen_position(obs, state, out, queen, role, base):
    # C2: while the defence decision is hold_fight, defensive/spare queens stand within 4 of the anchor and fight
    # perimeter enemies near them; inject queens join only when the fight is at their own base.
    home = state['home']
    defense = home.get('defense')
    if state['army']['mode'] != 'defend' or not defense or defense['decision'] != 'hold_fight':
        return False
    anchor = home.get('anchor') or defense.get('anchor')
    if anchor is None:
        return False
    if role not in ['army_queen', 'creep_queen']:
        if not base or base['tag'] != defense.get('base'):
            return False
    targets = [e for e in defense_targets(obs, state, anchor) if can_hit(queen, e) and distance2(e, queen) <= 64]
    if targets:
        return command(obs, state, out, queen, 'attack', target(nearest(targets, queen)), False) or True
    if distance2(queen, anchor) > 16:
        return command(obs, state, out, queen, 'attack', anchor, False) or True
    return False


def queen_creep(obs, state, out, queen):
    # Q3: spare queens with >= 50 energy (25 kept for the next inject) spread creep when home has been quiet 20 s.
    if queen['energy'] < 50 or state['home']['quiet'] < 20 or not safe(state, queen, 20):
        return False
    towns = [b for b in operational_townhalls(obs, state) if safe(state, b, 20)]
    if not towns:
        return False
    natural = own_natural_town(obs, state)
    base = natural if natural and natural['build_progress'] >= 1 else nearest(towns, queen)
    loc = creep_point(obs, state, base, queen)
    if loc is None:
        return False
    if distance2(queen, loc) > 64:
        return command(obs, state, out, queen, 'move', toward(obs, loc, queen, 3, 0), False)
    purpose = 'creep_' + str(base['tag'])
    state['creep']['targets'][purpose] = 'requested'
    return cast_ability(obs, state, out, queen, 1694, loc, 25, 10, purpose)


def tumor_spread(obs, state, out):
    # Optional Q3 refinement: each burrowed tumor casts BUILD_CREEPTUMOR_TUMOR once, 8 tiles toward the next site.
    keys = ['creep_' + str(b['tag']) for b in all_townhalls(obs)]
    for key in list(state['creep']['targets'].keys()):
        if key not in keys:
            state['creep']['targets'].pop(key)
    tumors = [u for u in units(obs, 137) if u['tag'] not in state['tumors_used'] and available_actor(state, u)]
    if not tumors or state['home']['quiet'] < 10:
        return
    goal = enemy_sites(obs)['natural']
    for tumor in tumors[:4]:
        base = nearest(operational_townhalls(obs, state), tumor)
        destination = creep_destination(obs, state, base) if base else goal
        loc = toward(obs, tumor, destination, 8, 0)
        if any(distance2(loc, p) < 4 for p in state['creep']['failed']):
            loc = toward(obs, tumor, destination, 6, 3)
        if cast_ability(obs, state, out, tumor, 1733, loc, 0, 30, 'spread'):
            state['tumors_used'].append(tumor['tag'])



# ---------------------------------------------------------------- scouting (SC1-SC8)

def air_danger(obs, unit, radius):
    return [e for e in nearby(obs['enemy_units'], unit, radius) if can_hit(e, unit) and is_enemy_combat(e)]


def overlord_watch(obs, state, out):
    # SC1 (CR-04): the starting overlord watches 8 tiles short of the enemy natural, then holds as a sentinel.
    scouts = state['scouts']
    now = state['now']
    natural = enemy_sites(obs)['natural']
    watch = toward(obs, natural, obs['map']['center'], 8, 0)
    if scouts['overlord_watch'] is None and now < 300 and scouts['watch_state'] != 'sentinel':
        lords = [u for u in ready(obs, [106]) if u['tag'] not in scouts['overlords'].values() and available_actor(state, u)]
        if lords:
            chosen = nearest(lords, obs['map']['start'])
            scouts['overlord_watch'] = chosen['tag']
            scouts['watch_state'] = 'travel'
    lord = own_unit(obs, scouts['overlord_watch'])
    if lord is None or lord['unit_type'] != 106:
        return
    state['roles'][str(lord['tag'])] = 'scout'
    dangers = [e for e in nearby(obs['enemy_units'], lord, 11) if e['unit_type'] in [126, 99, 107, 108, 112] or can_hit(e, lord) and distance2(e, lord) <= 81]
    if dangers or health(lord) < 0.8:
        if scouts['watch_state'] != 'sentinel' or dangers:
            scouts['watch_state'] = 'sentinel'
            scouts['sentinel_point'] = toward(obs, lord, obs['map']['start'], 15, 0)
    if scouts['watch_state'] == 'sentinel':
        goal = scouts.get('sentinel_point') or toward(obs, watch, obs['map']['start'], 15, 0)
        command(obs, state, out, lord, 'move', goal, bool(dangers))
        enemy_army = [e for e in nearby(obs['enemy_units'], lord, 14) if is_enemy_army(e)]
        if enemy_supply(enemy_army) >= 16:
            state['sentinel_warning_at'] = now
        return
    if distance2(lord, watch) <= 4:
        scouts['watch_state'] = 'watching'
        milestone(state, 'overlord_watch_arrived', {'tag': lord['tag']})
    command(obs, state, out, lord, 'move', watch, False)


def scout_drone_points(obs):
    natural = enemy_sites(obs)['natural']
    home = enemy_start(obs)
    middle = obs['map']['center']
    return [position(natural), toward(obs, home, middle, 0, 9), toward(obs, home, middle, -9, 0), toward(obs, home, middle, 0, -9)]


def drone_scout(obs, state, out):
    # BO5/SC2: one drone at the pool foundation visits the enemy natural and loops the main; returns at 2:45 or low HP.
    scouts = state['scouts']
    now = state['now']
    if scouts['drone'] is None and not scouts['drone_done'] and scouts['drone_stage'] == 'idle' and units(obs, 89) and now < 150:
        miners = [w for w in units(obs, 104) if state['roles'].get(str(w['tag'])) == 'miner' and available_actor(state, w) and health(w) >= 0.9]
        chosen = nearest(miners, enemy_start(obs))
        if chosen:
            scouts.update(drone=chosen['tag'], drone_stage='natural', drone_index=0, drone_started=now)
            state['claims'].pop(str(chosen['tag']), None)
            milestone(state, 'drone_scout_sent', {'tag': chosen['tag']})
    drone = own_unit(obs, scouts['drone'])
    if drone is None:
        if scouts['drone_stage'] in ['natural', 'main', 'return']:
            scouts.update(drone_stage='lost', drone_done=True)
        return
    state['roles'][str(drone['tag'])] = 'scout'
    points = scout_drone_points(obs)
    seen_both = 'enemy_main_seen_at' in state['facts'] and 'enemy_natural' in state['facts'] and scouts['drone_index'] >= len(points) - 1
    if scouts['drone_stage'] != 'return' and (now >= 165 or health(drone) < 0.5 or seen_both):
        scouts['drone_stage'] = 'return'
    if scouts['drone_stage'] == 'return':
        home = safe_home_point(obs, state, drone)
        if distance2(drone, home) <= 100:
            scouts.update(drone=None, drone_stage='done', drone_done=True)
            state['roles'][str(drone['tag'])] = 'miner'
            return
        command(obs, state, out, drone, 'move', home, health(drone) < 0.5)
        return
    scouts['drone_index'] = min(scouts['drone_index'], len(points) - 1)
    goal = points[scouts['drone_index']]
    if distance2(drone, goal) <= 16:
        milestone(state, 'drone_scout_point_' + str(scouts['drone_index']), {'tag': drone['tag']})
        if scouts['drone_index'] >= len(points) - 1:
            # C8: the last point reached -> return home (the parent kept incrementing the index every tick).
            scouts['drone_stage'] = 'return'
            command(obs, state, out, drone, 'move', safe_home_point(obs, state, drone), False)
            return
        scouts['drone_index'] += 1
        scouts['drone_stage'] = 'main'
        goal = points[scouts['drone_index']]
    command(obs, state, out, drone, 'move', goal, False)


def enemy_half_sites(obs):
    enemy = enemy_start(obs)
    natural = enemy_sites(obs)['natural']
    rows = [p for p in obs['map']['expansions'] if not own_half(obs, p) and distance2(p, enemy) > 16 and distance2(p, natural) > 16]
    rows.sort(key=lambda p: (distance2(p, enemy), p['x'], p['y']))
    return rows


def ling_scouts(obs, state, out):
    # SC4: two lings watch the enemy third candidate and the route midpoint; from 5:00 they cycle enemy-half sites.
    scouts = state['scouts']
    now = state['now']
    lings = [u for u in ready(obs, [105]) if not is_morphing(u, state)]
    natural = enemy_sites(obs)['own_natural']
    if safety_active(state):
        for slot in list(scouts['lings'].keys()):
            ling = own_unit(obs, scouts['lings'][slot])
            scouts['lings'].pop(slot)
            if ling:
                command(obs, state, out, ling, 'move', toward(obs, natural, obs['map']['center'], 3, 0), False)
        return
    recent_loss = scouts['ling_loss_at'] > 0 and now - scouts['ling_loss_at'] < 60 and not post_latch_scout_resume(state)
    if not recent_loss and (len(lings) >= 3 or len(scouts['lings']) < 2 and len(lings) >= 1 and now >= 200):
        assigned = list(scouts['lings'].values())
        free = sorted([u for u in lings if u['tag'] not in assigned and state['roles'].get(str(u['tag'])) != 'raid'], key=lambda u: -u['tag'])
        for slot in ['a', 'b']:
            if slot not in scouts['lings'] and free:
                scouts['lings'][slot] = free.pop(0)['tag']
    sites = enemy_half_sites(obs)
    mid = toward(obs, natural, enemy_sites(obs)['natural'], distance(natural, enemy_sites(obs)['natural']) / 2, 0)
    for slot, tag in list(scouts['lings'].items()):
        ling = own_unit(obs, tag)
        if ling is None:
            continue
        state['roles'][str(tag)] = 'scout'
        danger = [e for e in nearby(obs['enemy_units'], ling, 8) if can_hit(e, ling) and is_enemy_army(e)]
        if danger:
            command(obs, state, out, ling, 'move', toward(obs, ling, nearest(danger, ling), -8, 0), True)
            continue
        if now < 300 or not sites:
            goal = position(sites[0]) if slot == 'a' and sites else mid
        else:
            current = scouts['ling_targets'].get(slot)
            if current is None or distance2(ling, current) <= 25:
                if current is not None:
                    state['visited_sites'][site_key(current)] = now
                ordered = sorted(sites, key=lambda p: (state['visited_sites'].get(site_key(p), -999), distance2(p, enemy_start(obs))))
                pick = ordered[0] if slot == 'a' or len(ordered) < 2 else ordered[1]
                current = {'x': pick['x'], 'y': pick['y']}
                scouts['ling_targets'][slot] = current
            goal = point(obs, current['x'], current['y'])
        if distance2(ling, goal) <= 25:
            milestone(state, 'ling_scout_' + slot + '_arrived', {'tag': tag})
        command(obs, state, out, ling, 'move', goal, False)


def overlord_posts(obs, state):
    # SC3: natural front, third site, route midpoint, then our-half sites; after overlord speed, enemy-half patrols;
    # in the end game overlords spread over every site not visited recently.
    natural = enemy_sites(obs)['own_natural']
    posts = [['front', toward(obs, natural, obs['map']['center'], 8, 0)]]
    own_sites = [p for p in obs['map']['expansions'] if own_half(obs, p) and distance2(p, obs['map']['start']) > 16 and distance2(p, natural) > 16]
    own_sites.sort(key=lambda p: (distance2(p, natural), p['x'], p['y']))
    if own_sites:
        posts.append(['third', position(own_sites[0])])
    posts.append(['route', toward(obs, natural, obs['map']['center'], distance(natural, obs['map']['center']) * 0.6, 0)])
    sweep = state['phase'] == 'end_game' and not state['air']
    for site in own_sites[1:]:
        if sweep and not town_at(obs, site, 8):
            # C5: in the end game an own-half site that is not ours is watched from directly above, so that a rebuilt
            # enemy Hatchery there is seen.
            posts.append([site_key(site), position(site)])
        else:
            posts.append([site_key(site), toward(obs, site, obs['map']['center'], 4, 0)])
    if sweep:
        for site in enemy_half_sites(obs):
            if state['now'] - state['visited_sites'].get(site_key(site), -999) > 120:
                posts.append([site_key(site), position(site)])
    return posts


def overlord_actions(obs, state, out):
    scouts = state['scouts']
    now = state['now']
    lords = [u for u in ready(obs, [106]) if u['tag'] != scouts['overlord_watch'] and available_actor(state, u)]
    posts = overlord_posts(obs, state)
    post_names = [p[0] for p in posts]
    for name in list(scouts['overlords'].keys()):
        if name not in post_names:
            scouts['overlords'].pop(name)
    assigned = list(scouts['overlords'].values()) + list(scouts['patrol'].values())
    free = sorted([u for u in lords if u['tag'] not in assigned], key=lambda u: u['tag'])
    for name, loc in posts:
        if name not in scouts['overlords'] and free:
            chosen = nearest(free, loc)
            scouts['overlords'][name] = chosen['tag']
            free = [u for u in free if u['tag'] != chosen['tag']]
    if 62 in obs['upgrades'] and not state['air']:
        for slot in ['p0', 'p1']:
            if slot not in scouts['patrol'] and free:
                scouts['patrol'][slot] = free.pop(0)['tag']
    elif state['air']:
        scouts['patrol'] = {}
    refuges = ready(obs, [99, 126]) + operational_townhalls(obs, state)
    for name, loc in posts:
        lord = own_unit(obs, scouts['overlords'].get(name))
        if lord is None or lord['unit_type'] != 106:
            continue
        danger = [e for e in nearby(obs['enemy_units'], lord, 10) if e['unit_type'] in [107, 108, 112, 126, 99] or can_hit(e, lord) and is_enemy_combat(e)]
        if danger:
            refuge = nearest(refuges, lord)
            command(obs, state, out, lord, 'move', position(refuge) if refuge else toward(obs, lord, nearest(danger, lord), -10, 0), True)
            continue
        if distance2(lord, loc) > 4:
            command(obs, state, out, lord, 'move', loc, False)
    sites = enemy_half_sites(obs)
    for slot, tag in list(scouts['patrol'].items()):
        lord = own_unit(obs, tag)
        if lord is None or not sites:
            continue
        danger = air_danger(obs, lord, 10)
        if danger:
            command(obs, state, out, lord, 'move', toward(obs, lord, nearest(danger, lord), -10, 0), True)
            continue
        ordered = sorted(sites, key=lambda p: (state['visited_sites'].get(site_key(p), -999), p['x'], p['y']))
        pick = ordered[0] if slot == 'p0' or len(ordered) < 2 else ordered[1]
        if distance2(lord, pick) <= 36:
            state['visited_sites'][site_key(pick)] = now
        command(obs, state, out, lord, 'move', position(pick), False)
    for lord in free:
        if distance2(lord, obs['map']['start']) > 225 and safe(state, lord, 10):
            command(obs, state, out, lord, 'move', toward(obs, obs['map']['start'], obs['map']['center'], -4, 0), False)


def scout_actions(obs, state):
    out = []
    overlord_watch(obs, state, out)
    drone_scout(obs, state, out)
    ling_scouts(obs, state, out)
    overlord_actions(obs, state, out)
    for key in list(state['visited_sites'].keys()):
        if state['now'] - state['visited_sites'][key] > 600:
            state['visited_sites'].pop(key)
    return result(state, out)



# ---------------------------------------------------------------- army roles, objective and staging (M1, M5, C9)

def assign_army_roles(obs, state):
    army = state['army']
    now = state['now']
    away = army['mode'] in ['advance', 'engage', 'hold', 'retreat', 'hunt']
    raid_tags = state['raid']['tags'] if state['raid'] else []
    # C5: end-game squad members keep the 'squad' role (excluded from the main army like raiders).
    raid_tags = raid_tags + squad_tags(state)
    scout_tags = list(state['scouts']['lings'].values())
    core = army['core']
    home_tags = []
    lings = sorted([u for u in ready(obs, [105]) if u['tag'] not in scout_tags], key=lambda u: u['tag'])
    home_tags.extend([u['tag'] for u in lings[:4]])
    if away and now < 360 and not safety_active(state):
        roaches = sorted([u for u in ready(obs, [110]) if u['tag'] not in core and u['tag'] not in raid_tags and not is_morphing(u, state)],
                         key=lambda u: (state['roles'].get(str(u['tag'])) != 'home', distance2(u, obs['map']['start']), u['tag']))
        home_tags.extend([u['tag'] for u in roaches[:4]])
    hydras = [u for u in ready(obs, [107]) if u['tag'] not in core and u['tag'] not in raid_tags and not is_morphing(u, state)]
    if state['air'] and (len(ready(obs, [107])) >= 8 or state['home']['air'] > 0 and state['home']['air_ratio'] < 1.2):
        hydras.sort(key=lambda u: (state['roles'].get(str(u['tag'])) != 'home', distance2(u, obs['map']['start']), u['tag']))
        home_tags.extend([u['tag'] for u in hydras[:2]])
    for u in army_units(obs) + units(obs, 687) + units(obs, 501):
        key = str(u['tag'])
        if is_morphing(u, state):
            role = 'morph'
        elif u['tag'] in scout_tags:
            role = 'scout'
        elif u['tag'] in raid_tags:
            role = 'squad' if state['raid'] is None or u['tag'] not in state['raid']['tags'] else 'raid'
        elif key in state['injured']:
            role = 'injured'
        elif u['tag'] in home_tags:
            role = 'home'
        elif away:
            role = 'main' if u['tag'] in core else 'reinforcement'
        else:
            role = 'main'
        state['roles'][key] = role
    for u in ready(obs, [129]):
        state['roles'][str(u['tag'])] = 'detector'
    army['core'] = [t for t in core if state['roles'].get(str(t)) == 'main']


def end_game_objective_candidates(obs, state):
    # C5: enemy main first (remembered structures within 25 of the enemy start, townhalls first, else the start point
    # until it has been visited since end-game entry); then remembered townhalls nearest the main army; then other
    # remembered structures nearest the army; then every expansion not ours, oldest visit first.
    enemy = enemy_start(obs)
    anchor = army_anchor(core_rows(obs, state), state['rally'] or obs['map']['start'])
    structures = list(state['enemy_structures'].values())
    main_rows = [s for s in structures if distance2(s, enemy) <= 625]
    main_rows.sort(key=lambda s: (s['unit_type'] not in TOWNS, distance2(s, enemy), s['tag']))
    main_tags = [s['tag'] for s in main_rows]
    rows = [{'id': 'building_' + str(s['tag']), 'point': position(s), 'origin': 'structure'} for s in main_rows]
    if not main_rows and not state['end_game']['main_visited']:
        rows.append({'id': 'enemy_main', 'point': position(enemy), 'origin': 'public_start'})
    rest = [s for s in structures if s['tag'] not in main_tags]
    rest.sort(key=lambda s: (s['unit_type'] not in TOWNS, distance2(s, anchor), s['tag']))
    for s in rest:
        rows.append({'id': 'building_' + str(s['tag']), 'point': position(s), 'origin': 'structure'})
    sites = [p for p in obs['map']['expansions'] if not town_at(obs, p, 8) and distance2(p, enemy) > 36]
    sites.sort(key=lambda p: (state['visited_sites'].get(site_key(p), -999), distance2(p, anchor), p['x'], p['y']))
    for p in sites:
        rows.append({'id': site_key(p), 'point': position(p), 'origin': 'search_site'})
    return rows


def objective_candidates(obs, state):
    now = state['now']
    enemy = enemy_start(obs)
    if state['phase'] == 'end_game':
        rows = [r for r in end_game_objective_candidates(obs, state) if state['objective_backoff'].get(r['id'], 0) <= now]
        avoid = state['army'].get('avoid_point')
        if avoid:
            rows = [r for r in rows if distance2(r['point'], avoid) >= 625] or rows
        return rows
    rows = []
    structures = list(state['enemy_structures'].values())
    towns = [s for s in structures if s['unit_type'] in TOWNS]
    towns.sort(key=lambda s: (-distance2(s, enemy), -s.get('first_seen', 0), s['tag']))
    for s in towns:
        rows.append({'id': 'building_' + str(s['tag']), 'point': position(s), 'origin': 'structure'})
    others = [s for s in structures if s['unit_type'] not in TOWNS]
    others.sort(key=lambda s: (distance2(s, obs['map']['start']), s['tag']))
    if state['phase'] == 'end_game':
        for s in others:
            rows.append({'id': 'building_' + str(s['tag']), 'point': position(s), 'origin': 'structure'})
    rows.append({'id': 'enemy_natural', 'point': position(enemy_sites(obs)['natural']), 'origin': 'public_site'})
    rows.append({'id': 'enemy_main', 'point': position(enemy), 'origin': 'public_start'})
    sites = enemy_half_sites(obs)
    if state['phase'] == 'end_game':
        sites = sites + [p for p in obs['map']['expansions'] if own_half(obs, p) and not town_at(obs, p, 8)]
    sites = sorted(sites, key=lambda p: (state['visited_sites'].get(site_key(p), -999), distance2(p, enemy)))
    for p in sites:
        rows.append({'id': site_key(p), 'point': position(p), 'origin': 'search_site'})
    rows = [r for r in rows if state['objective_backoff'].get(r['id'], 0) <= now]
    avoid = state['army'].get('avoid_point')
    if avoid:
        # C13: a redirected launch rotates only among objectives >= 25 from the failed force, if any remain.
        away = [r for r in rows if distance2(r['point'], avoid) >= 625]
        rows = away or rows
    return rows


def select_objective(obs, state, rotate):
    # M5: remembered outermost/newest townhall, enemy natural, enemy main, unvisited enemy-half sites.
    army = state['army']
    now = state['now']
    current = army['objective']
    for key in list(state['objective_backoff'].keys()):
        if state['objective_backoff'][key] <= now:
            state['objective_backoff'].pop(key)
    if current and not rotate:
        if current['origin'] == 'structure' and current['id'][9:] not in state['enemy_structures']:
            rotate = True
        else:
            visitors = [u for u in own_near(obs, current['point'], 6) if not u['is_flying'] and not u['is_structure']]
            remaining = [s for s in state['enemy_structures'].values() if distance2(s, current['point']) <= 100]
            if visitors and not remaining:
                state['visited_sites'][site_key(current['point'])] = now
                rotate = True
        if not rotate:
            return
    if current:
        state['objective_backoff'][current['id']] = now + (60 if rotate else 0)
    candidates = objective_candidates(obs, state)
    chosen = candidates[0] if candidates else {'id': 'map_center', 'point': position(obs['map']['center']), 'origin': 'public'}
    army['objective'] = dict(chosen, selected_at=now)
    army['objective_effect_at'] = now
    army['objective_best'] = None


def update_staging(obs, state):
    # M1: forward staging ~40% of the way from our natural to the enemy natural; rally at the outermost base.
    sites = enemy_sites(obs)
    own_nat = sites['own_natural']
    enemy_nat = sites['natural']
    stage = toward(obs, own_nat, enemy_nat, 0.4 * distance(own_nat, enemy_nat), 0)
    if not safe(state, stage, 14):
        points = [p for p in state['safe_points'] if safe(state, p, 14) and distance2(p, own_nat) < distance2(stage, own_nat)]
        best = nearest(points, stage)
        stage = position(best) if best else toward(obs, own_nat, obs['map']['center'], 8, 0)
    state['staging'] = stage
    natural = own_natural_town(obs, state)
    hold_base = natural or nearest(operational_townhalls(obs, state), own_nat)
    army = state['army']
    if army['mode'] == 'natural_hold' or safety_active(state):
        state['rally'] = toward(obs, hold_base, obs['map']['center'], 3, 0) if hold_base else toward(obs, obs['map']['start'], obs['map']['center'], 8, 0)
        if safety_active(state) and natural and health(natural) < 0.3 and state['home']['full_ratio'] < 0.6:
            # BO13S recovery: the natural is falling -> hold the top of the main ramp.
            state['rally'] = toward(obs, obs['map']['start'], own_nat, 10, 0)
    elif army.get('trade_lock'):
        state['rally'] = stage
    else:
        towns = [b for b in operational_townhalls(obs, state) if b['tag'] not in state['macro_tags'] and safe(state, b, 20)]
        outer = min(towns, key=lambda b: (distance2(b, enemy_nat), b['tag'])) if towns else None
        state['rally'] = toward(obs, outer, enemy_nat, 7, 0) if outer else toward(obs, obs['map']['start'], obs['map']['center'], 8, 0)
    override = state.get('rally_override')
    if override and state['now'] - override['at'] <= 30 and army['mode'] in ['gather']:
        state['rally'] = point(obs, override['x'], override['y'])
    elif override and state['now'] - override['at'] > 30:
        state['rally_override'] = None


# ---------------------------------------------------------------- army mode machine (M2, M3, M9, D1-D4, C9)

def enter_mode(state, mode, reason):
    army = state['army']
    if army['mode'] != mode:
        army.update(mode=mode, mode_at=state['now'])
        state['formation_version'] += 1
    army['reason'] = reason


def core_rows(obs, state):
    return [u for u in (own_unit(obs, t) for t in state['army']['core']) if u is not None and not is_morphing(u, state)]


def army_anchor(rows, fallback):
    ground = [u for u in rows if not u['is_flying']] or rows
    if not ground:
        return position(fallback)
    middle = center(ground, fallback)
    return position(nearest(ground, middle))


def contact_enemies(obs, state, rows, anchor):
    visible = [e for e in obs['enemy_units'] if is_enemy_combat(e) and (distance2(e, anchor) <= 256 or any(distance2(e, u) <= 100 for u in rows[:12]))]
    tags = [e['tag'] for e in visible]
    now = state['now']
    remembered = [e for e in state['enemy_mobile'].values() if e.get('army') and e['tag'] not in tags and now - e['seen'] <= 20 and distance2(e, anchor) <= 400]
    return visible, remembered


def engagement_view(obs, state, rows):
    anchor = army_anchor(rows, state['rally'] or obs['map']['start'])
    visible, remembered = contact_enemies(obs, state, rows, anchor)
    allies = nearby(rows, anchor, 18) or rows
    assessment = assess(obs, state, allies, visible + remembered)
    army_contact = [e for e in visible if not e['is_structure'] or e['unit_type'] in [98, 99]]
    mean_hp = sum(health(u) * SUPPLY.get(str(u['unit_type']), 1) for u in rows) / max(1, combat_supply(rows))
    return {'anchor': anchor, 'visible': visible, 'contact': bool(army_contact), 'ratio': assessment['ratio'],
            'assessment': assessment, 'mean_hp': mean_hp, 'power': gather_power(obs, state, rows, True),
            'contact_point': position(nearest(army_contact, anchor)) if army_contact else None}


def launch_check(obs, state):
    army = state['army']
    now = state['now']
    rows = [u for u in army_units(obs) if state['roles'].get(str(u['tag'])) == 'main' and health(u) >= 0.5]
    supply = combat_supply(rows)
    own = gather_power(obs, state, rows, True)
    estimate = state['estimate']['value']
    # C4: ratio/stall/counter launches compare with the projection max(estimate, 7:00-13:00 floor); the trade-lock
    # ratio keeps the parent estimate input.
    estimate_ratio = own / max(1, estimate)
    ratio = own / max(1, state['launch_projection']['value'])
    army['launch_ratio'] = ratio
    used = obs['supply_used']
    margin = 1.5 if now < army.get('margin_until', -999) else 1.3
    cooldown_ok = now - army['retreat_at'] >= 30 or ratio >= 1.5
    # C6: a counter needs >= 16 core supply at ratio >= 1.3; in recovery mode >= 24 supply at ratio >= 1.5.
    if state['recovery']:
        counter = now <= army['counter_until'] and ratio >= 1.5 and supply >= 24
    else:
        counter = now <= army['counter_until'] and ratio >= 1.3 and supply >= 16
    army_seen = any(e.get('army') and now - e['seen'] <= 60 for e in state['enemy_mobile'].values())
    kind = None
    if army['mode'] == 'natural_hold':
        kind = 'counter' if counter else None
    elif army.get('trade_lock'):
        # C13: the staging hold after 2 failed launches ends at 190 supply + 2000 minerals, ratio >= 1.0 or 90 s.
        if used >= 190 and obs['minerals'] >= 2000:
            kind = 'max'
        elif estimate_ratio >= 1.0:
            kind = 'lock_ratio'
        elif now - army.get('lock_at', now) >= 90:
            kind = 'lock_timeout'
    elif state['phase'] == 'end_game' and (not army_seen or state['end_game']['reason'] == 'forced_sweep') and supply >= 12:
        # C5: the 32:00 forced sweep hunts in up to 3 groups even with enemy army remembered.
        kind = 'hunt'
    elif used >= 185:
        kind = 'max'
    elif used >= 160 and obs['minerals'] >= 1500:
        kind = 'bank'
    elif counter:
        kind = 'counter'
    elif ratio >= margin and supply >= 30 and cooldown_ok:
        kind = 'ratio'
    elif now >= 1800 and ratio >= 1.2 and cooldown_ok:
        kind = 'stall'
    if kind and now < army.get('regroup_until', -999) and kind not in ['max', 'bank']:
        kind = None
    redirect = None
    if kind in ['max', 'bank'] and not army.get('trade_lock'):
        kind, redirect = relaunch_after_failure(obs, state, kind, own)
    if not kind or not rows:
        army['trigger_at'] = None
        army['reason'] = army['reason'] if army['mode'] == 'natural_hold' else 'gathering_no_launch_trigger'
        return
    if army.get('trigger_at') is None:
        army['trigger_at'] = now
    anchor = army_anchor(rows, state['rally'])
    cohesion = combat_supply(nearby(rows, anchor, 12)) / max(1, supply)
    if cohesion < 0.7 and now - army['trigger_at'] < 20:
        army['reason'] = 'launch_' + kind + '_waiting_cohesion'
        return
    launch(obs, state, rows, kind, redirect)


def relaunch_after_failure(obs, state, kind, own):
    # C13: within 60 s of a failed launch's retreat, a max/bank launch needs power >= 0.75x the remembered force,
    # or it is redirected to an objective >= 25 tiles from that force; otherwise it waits.
    army = state['army']
    force = army.get('failed_force')
    if army['failed_launches'] != 1 or not force or state['now'] - army['retreat_at'] >= 60:
        return kind, None
    if own >= 0.75 * max(1, force['value']):
        return kind, None
    alternative = objective_away_from(obs, state, force, 25)
    if alternative is None:
        army['reason'] = 'launch_' + kind + '_waiting_failed_force_ratio'
        return None, None
    return kind, alternative


def objective_away_from(obs, state, loc, radius):
    for row in objective_candidates(obs, state):
        if distance2(row['point'], loc) >= radius * radius:
            return row
    return None


def launch(obs, state, rows, kind, redirect):
    army = state['army']
    now = state['now']
    army['core'] = [u['tag'] for u in rows]
    for u in rows:
        state['roles'][str(u['tag'])] = 'main'
    army.update(launch_kind=kind, launch_at=now, launches=army['launches'] + 1, trigger_at=None, bad_since=None,
                hold_since=None, engage_at=None, clear_since=None, launch_killed=0, launch_lost=0, trade_lock=False)
    # C13: a redirected launch keeps avoiding the failed force's area for its objective rotations.
    army['avoid_point'] = {'x': army['failed_force']['x'], 'y': army['failed_force']['y']} if redirect else None
    if kind == 'counter':
        army['objective'] = {'id': 'enemy_natural', 'point': position(enemy_sites(obs)['natural']), 'origin': 'public_site', 'selected_at': now}
        army['objective_effect_at'] = now
    elif redirect:
        army['objective'] = dict(redirect, selected_at=now)
        army.update(objective_effect_at=now, objective_best=None)
        milestone(state, 'redirected_launch', {'objective': redirect['id']})
    else:
        select_objective(obs, state, False)
    # C4: launch record with the projection inputs (first launch milestone plus the bounded 'launch' event).
    proj = state['launch_projection']
    detail = {'kind': kind, 'supply': combat_supply(rows), 'own_power': round(gather_power(obs, state, rows, True)),
              'estimate': round(state['estimate']['value']), 'floor': round(proj['floor']), 'prior': round(proj['prior']),
              'town_factor': proj['town_factor'], 'credits_sum': round(proj['credits_sum']),
              'ratio': round(min(99, army.get('launch_ratio', 0)), 2)}
    milestone(state, 'first_launch', detail)
    log_event(state, 'launch', detail)
    enter_mode(state, 'hunt' if kind == 'hunt' else 'advance', 'launch_' + kind)


def begin_engagement(obs, state, view):
    army = state['army']
    state['engagement'] = {'at': state['now'], 'start_power': view['power'], 'enemy_value': view['assessment']['enemy_total'],
                           'own_lost': 0, 'enemy_killed': 0, 'mode': state['composition']['mode']}
    army.update(engage_at=state['now'], bad_since=None, clear_since=None)
    enter_mode(state, 'engage', 'contact_ratio_' + str(round(min(view['ratio'], 99), 2)))


def finish_engagement(obs, state, reason):
    episode = state['engagement']
    if not episode:
        return None
    state['engagement'] = None
    trade = {'at': state['now'], 'killed': episode['enemy_killed'], 'lost': episode['own_lost'], 'mode': episode['mode'],
             'reason': reason, 'source': 'engagement'}
    record_trade(obs, state, trade)
    return trade


def record_trade(obs, state, trade):
    # Trades feed A7 (two poor trades in a row) and the late-game trade lock; pseudo-trades from retreats without
    # an engagement episode (C13) count too. Only the last 4 are kept (A7 reads the last 2).
    state['trades'] = (state['trades'] + [trade])[-4:]
    last = state['trades'][-2:]
    comp = state['composition']
    army = state['army']
    if len(last) == 2 and all(t['mode'] == trade['mode'] and t['killed'] < 0.8 * max(1, t['lost']) for t in last):
        # A7: shift one step toward the counter set and demand ratio 1.5 for 120 s; at most one shift per 60 s.
        apply_counter_shift(state, trade['mode'])
        army['margin_until'] = state['now'] + 120
    if len(last) == 2 and state['phase'] in ['late_game', 'end_game'] and all(t['killed'] < t['lost'] for t in last):
        if not army['trade_lock']:
            army['lock_at'] = state['now']
        army['trade_lock'] = True
    if trade['killed'] > 0 and trade['killed'] >= trade['lost'] and army['failed_launches']:
        # C13: a successful trade resets the failed-launch counter.
        army.update(failed_launches=0, failed_force=None)


def apply_counter_shift(state, mode):
    comp = state['composition']
    if state['now'] - comp['shift_at'] >= 60:
        comp.update(shift=mode, shift_at=state['now'])


RELAUNCH_LEARNING_REASONS = ['unfavorable_contact', 'hold_timeout_ratio', 'ratio_below_0_6_for_3s']


def record_failed_launch(obs, state, trade, reason):
    # C13: failed launch = killed < 0.8x lost, or nothing killed with an unfavorable-ratio reason. The remembered
    # enemy force (centroid and power) is stored for the next max/bank relaunch decision.
    army = state['army']
    failed = trade['killed'] < 0.8 * trade['lost'] or trade['killed'] == 0 and reason in RELAUNCH_LEARNING_REASONS
    if not failed:
        return False
    rows = core_rows(obs, state)
    anchor = army_anchor(rows, state['rally'] or obs['map']['start'])
    visible, remembered = contact_enemies(obs, state, rows, anchor)
    force = [e for e in visible + remembered if is_enemy_combat(e)]
    fallback = state.get('army_view', {}).get('contact_point') or anchor
    centre = center(force, fallback) if force else position(fallback)
    value = sum(power(obs, state, e, False) for e in force)
    army['failed_force'] = {'x': centre['x'], 'y': centre['y'], 'value': max(value, state['estimate']['value'] if not force else 0),
                            'at': state['now']}
    army['failed_launches'] += 1
    milestone(state, 'failed_launch_' + str(min(army['failed_launches'], 3)), {'reason': reason, 'killed': trade['killed'], 'lost': trade['lost']})
    if army['failed_launches'] >= 2:
        # After 2 consecutive failures: trade lock, ratio 1.5 margin for 120 s, A7 shift and a staging hold.
        if not army['trade_lock']:
            army['lock_at'] = state['now']
        army.update(trade_lock=True, margin_until=state['now'] + 120)
        apply_counter_shift(state, state['composition']['mode'])
    return True


def begin_retreat(obs, state, reason):
    army = state['army']
    trade = finish_engagement(obs, state, reason)
    if trade is None and reason in RELAUNCH_LEARNING_REASONS:
        # C13 pseudo-trade: no engagement episode (advance/hold contact), so account since the launch.
        trade = {'at': state['now'], 'killed': army['launch_killed'], 'lost': army['launch_lost'],
                 'mode': state['composition']['mode'], 'reason': reason, 'source': 'since_launch'}
        record_trade(obs, state, trade)
    if trade is not None:
        record_failed_launch(obs, state, trade, reason)
    army['retreats'] += 1
    if reason in ['unfavorable_contact', 'ratio_below_0_6_for_3s', 'hold_timeout_ratio']:
        army['ratio_retreats'] += 1
    army['retreat_at'] = state['now']
    staging = state['staging']
    army['retreat_point'] = staging if staging and safe(state, staging, 14) and not state['home']['enemies'] else safe_home_point(obs, state, army_anchor(core_rows(obs, state), obs['map']['start']))
    army['quiet_since'] = None
    if state['raid']:
        state['raid'] = None
        state['raid_after'] = state['now'] + 60
    enter_mode(state, 'retreat', reason)


def record_objective_effect(obs, state, view):
    army = state['army']
    objective = army['objective']
    if not objective:
        return
    gap = distance(view['anchor'], objective['point'])
    best = army.get('objective_best')
    if best is None or gap <= best - 2:
        army['objective_best'] = gap
        army['objective_effect_at'] = state['now']
    if state.get('tick_enemy_killed', 0) > 0 or state['now'] - state.get('structure_hit_at', -999) <= 2:
        army['objective_effect_at'] = state['now']


def detection_check(obs, state, rows, view):
    # A5: burrowed/lurker contact or unexplained losses near the core need an overseer within 8 before engaging.
    det = state['detection']
    now = state['now']
    anchor = view['anchor']
    lurkers = [e for e in obs['enemy_units'] if e['unit_type'] in [503, 118, 117] and distance2(e, anchor) <= 400]
    unexplained = [e for e in state['unexplained'] if distance2(e, anchor) <= 225]
    if not lurkers and not unexplained:
        det.update(required_since=None, point=None)
        return False
    if det['required_since'] is None:
        det['required_since'] = now
    det['point'] = position(lurkers[0] if lurkers else unexplained[0])
    detectors = nearby(ready(obs, [129]), anchor, 8)
    if detectors:
        return False
    if now - det['required_since'] >= 20:
        begin_retreat(obs, state, 'no_detector_within_20s')
        det.update(required_since=None, point=None)
        return True
    return False


def track_launch_outcome(obs, state):
    # C13: enemy value killed by the core and core value lost since the launch (pseudo-trade inputs), and a
    # structure kill resets the failed-launch counter.
    army = state['army']
    if army['mode'] in ['advance', 'engage', 'hold', 'hunt', 'retreat']:
        army['launch_killed'] += state.get('tick_enemy_killed_core', 0)
        army['launch_lost'] += state.get('tick_core_lost', 0)
    if state['structure_kills'] != army['structure_kills_seen']:
        army['structure_kills_seen'] = state['structure_kills']
        if army['failed_launches']:
            army.update(failed_launches=0, failed_force=None)


def counter_window_earned(state, defense):
    # C6: a defence opens a counter window only after a real trade: killed >= 1.5x lost AND killed >= 200 value
    # (one or two zerglings no longer qualify). The latch X1/X2 window (>= 12 roaches) is opened in exit_safety_latch.
    return bool(defense and defense['killed'] >= 1.5 * max(1, defense['lost']) and defense['killed'] >= 200)


def select_army_mode(obs, state):
    army = state['army']
    now = state['now']
    home = state['home']
    track_launch_outcome(obs, state)
    if home['recall'] and home['enemies']:
        if army['mode'] != 'defend':
            finish_engagement(obs, state, 'home_recall')
            enter_mode(state, 'defend', 'home_full_ratio_below_1_2_or_town_damaged')
        return
    if preposition_active(state) and army['mode'] in ['gather', 'natural_hold']:
        # C2: an approaching army (>= 6 supply within 45 of the natural) -> hold at the natural anchor, do not walk out.
        enter_mode(state, 'defend', 'preposition_natural')
        milestone(state, 'first_preposition', {'anchor': state['home'].get('anchor'), 'supply': home.get('threat_supply', 0)})
        return
    if army['mode'] == 'defend':
        if home['enemies'] or home['quiet'] < 5 or preposition_active(state):
            return
        defense = home.get('defense_start')
        if counter_window_earned(state, defense) and state['estimate']['seen'] <= 0.6 * max(1, defense['estimate']):
            army['counter_until'] = now + 20
            milestone(state, 'counter_push_window', {'killed': defense['killed'], 'lost': defense['lost']})
        home['defense_start'] = None
        home['defense'] = None
        enter_mode(state, 'gather', 'home_quiet_after_defense')
    # C2: the latch holds at the natural while active; after its exit the army uses the standard M3 triggers
    # (no 160-supply hold). Games that never latched keep the reviewed early-game natural hold.
    early_hold = safety_active(state) or (state['phase'] in ['opening', 'early_game'] and obs['supply_used'] < 160
                                          and not latch_exited(state))
    if army['mode'] in ['gather', 'natural_hold']:
        if early_hold and army['mode'] != 'natural_hold':
            enter_mode(state, 'natural_hold', 'early_game_hold_at_natural')
        elif not early_hold and army['mode'] == 'natural_hold':
            enter_mode(state, 'gather', 'early_game_complete')
        if home['enemies'] and army['mode'] == 'gather' and not home['recall']:
            if counter_window_earned(state, home.get('defense_start')):
                army['counter_until'] = now + 20
        launch_check(obs, state)
        return
    rows = core_rows(obs, state)
    if not rows:
        finish_engagement(obs, state, 'core_lost')
        enter_mode(state, 'gather', 'core_unavailable')
        return
    view = engagement_view(obs, state, rows)
    state['army_view'] = {'ratio': view['ratio'], 'contact': view['contact'], 'mean_hp': view['mean_hp'], 'power': view['power']}
    for u in rows:
        if not u['is_flying']:
            record_safe_point(obs, state, view['anchor'])
            break
    if army['mode'] == 'retreat':
        retreat_progress(obs, state, rows)
        return
    if army['mode'] == 'hunt':
        if any(is_enemy_army(e) and any(distance2(e, u) <= 400 for u in rows[:20]) for e in obs['enemy_units']):
            enter_mode(state, 'advance', 'hunt_contact')
        else:
            return
    elif (army['mode'] == 'advance' and state['phase'] == 'end_game' and state['end_game']['reason'] == 'forced_sweep'
          and not view['contact'] and combat_supply(rows) >= 12):
        # C5: the 32:00 forced sweep splits the ground army into up to 3 hunt groups (parent hunt_actions).
        enter_mode(state, 'hunt', 'forced_sweep')
        return
    if detection_check(obs, state, rows, view):
        return
    record_objective_effect(obs, state, view)
    engagement = state['engagement']
    if engagement:
        engagement['own_lost'] += state.get('tick_own_lost', 0)
        engagement['enemy_killed'] += state.get('tick_enemy_killed', 0)
    if army['mode'] == 'engage':
        engage_progress(obs, state, rows, view)
        return
    if army['mode'] == 'hold':
        hold_progress(obs, state, rows, view)
        return
    if view['contact']:
        threshold = 0.75 if army['launch_kind'] in ['max', 'bank', 'hunt', 'stall'] else 1.0
        if view['ratio'] >= threshold:
            begin_engagement(obs, state, view)
        elif view['ratio'] >= 0.75:
            army.update(hold_since=now, hold_point=toward(obs, view['anchor'], view['contact_point'], -8, 0))
            enter_mode(state, 'hold', 'contact_ratio_between_0_75_and_1')
        else:
            begin_retreat(obs, state, 'unfavorable_contact')
        return
    objective = army['objective']
    if objective and now - army['objective_effect_at'] >= 30:
        select_objective(obs, state, True)
        army['reason'] = 'rotate_objective_no_effect_30s'
    elif objective and distance2(view['anchor'], objective['point']) <= 64:
        select_objective(obs, state, False)
    enter_mode(state, 'advance', army['reason'] if army['reason'].startswith('rotate') or army['reason'].startswith('launch') else 'advance_clear')


def engage_progress(obs, state, rows, view):
    army = state['army']
    now = state['now']
    episode = state['engagement'] or {'start_power': view['power'], 'own_lost': 0, 'enemy_killed': 0}
    if now - army['engage_at'] < 6:
        return
    if not view['contact']:
        if army.get('clear_since') is None:
            army['clear_since'] = now
        if now - army['clear_since'] >= 5:
            finish_engagement(obs, state, 'contact_cleared')
            enter_mode(state, 'advance', 'contact_cleared')
        return
    army['clear_since'] = None
    if view['ratio'] < 0.6:
        if army['bad_since'] is None:
            army['bad_since'] = now
        if now - army['bad_since'] >= 3:
            begin_retreat(obs, state, 'ratio_below_0_6_for_3s')
            return
    else:
        army['bad_since'] = None
    if episode['own_lost'] >= 0.4 * max(1, episode['start_power']) and episode['enemy_killed'] < 0.5 * episode['own_lost']:
        begin_retreat(obs, state, 'core_lost_40pct_power_poor_trade')
        return
    if view['mean_hp'] < 0.35:
        begin_retreat(obs, state, 'core_mean_hp_below_35pct')


def hold_progress(obs, state, rows, view):
    army = state['army']
    now = state['now']
    if not view['contact']:
        enter_mode(state, 'advance', 'hold_contact_cleared')
        return
    if view['ratio'] >= 1.0:
        begin_engagement(obs, state, view)
    elif view['ratio'] < 0.75:
        begin_retreat(obs, state, 'unfavorable_contact')
    elif now - army['hold_since'] >= 20:
        if view['ratio'] >= 0.9:
            begin_engagement(obs, state, view)
        else:
            begin_retreat(obs, state, 'hold_timeout_ratio')


def retreat_progress(obs, state, rows):
    army = state['army']
    now = state['now']
    destination = army['retreat_point'] or state['staging']
    if not safe(state, destination, 14):
        alternative = safe_home_point(obs, state, destination)
        if distance2(alternative, destination) >= 36:
            army['retreat_point'] = alternative
            destination = alternative
        army['quiet_since'] = None
        return
    if army['quiet_since'] is None:
        army['quiet_since'] = now
    supply = combat_supply(rows)
    arrived = combat_supply(nearby(rows, destination, 12)) >= 0.75 * max(1, supply)
    if arrived and now - army['quiet_since'] >= 5:
        enter_mode(state, 'gather', 'retreat_arrival')
        army['regroup_until'] = now + 10
        army['core'] = []


# ---------------------------------------------------------------- unit micro (M4, M8, R1, L2, L3)

PRIORITY = {'9': 0, '111': 1, '127': 1, '499': 2, '503': 3, '494': 4, '493': 4, '688': 5, '107': 6, '117': 6,
            '126': 7, '110': 8, '118': 8, '105': 9, '109': 10, '502': 6, '108': 6, '112': 9, '114': 6}
REACH = {'105': 3, '110': 6, '107': 7, '688': 8, '126': 7, '112': 8, '502': 0, '503': 10}


def target_rank(attacker, enemy):
    typ = enemy['unit_type']
    if typ in WORKERS:
        return 11
    if enemy['is_structure']:
        return 12 if typ in [98, 99] else 13
    rank = PRIORITY.get(str(typ), 9)
    if typ == 109 and attacker['unit_type'] in [110, 502, 503, 688]:
        rank = 8
    return rank


def choose_weapon_target(obs, state, unit, enemies, packets, allow_structures):
    reach = REACH.get(str(unit['unit_type']), 6)
    candidates = [e for e in nearby(enemies, unit, reach) if can_hit(unit, e) and (allow_structures or not e['is_structure'] or e['unit_type'] in [98, 99])]
    candidates = [e for e in candidates if is_enemy_combat(e) or e['unit_type'] in WORKERS or e['is_structure']]
    candidates.sort(key=lambda e: (target_rank(unit, e), e['health'] + e.get('shield', 0), distance2(unit, e), e['tag']))
    for enemy in candidates:
        key = str(enemy['tag'])
        if packets.get(key, 0) >= 1.25 * (enemy['health'] + enemy.get('shield', 0)):
            continue
        packets[key] = packets.get(key, 0) + DAMAGE.get(str(unit['unit_type']), 8)
        return enemy
    return None


def ravager_bile(obs, state, out, unit, enemies):
    # R1: range 9; burrowed lurker > infestor > static defense > stationary clump >= 3 > structure; 7 s local cooldown.
    now = state['now']
    if now - state['bile_at'].get(str(unit['tag']), -999) < 7:
        return False
    # Bile only hits ground: flying friendlies above the target do not block it.
    own = [u for u in own_near(obs, unit, 8) + own_near(obs, toward(obs, unit, center(enemies, unit), 8, 0), 8) if not u['is_flying']]
    candidates = []
    for e in nearby(enemies, unit, 9):
        memory = state['enemy_mobile'].get(str(e['tag']), {})
        stationary = e['is_structure'] or now - memory.get('stationary_since', now) >= 1
        if not stationary:
            continue
        cluster = len(nearby(enemies, e, 2))
        if not (e['unit_type'] in [503, 111, 127, 98, 99] or e['is_structure'] or cluster >= 3):
            continue
        if any(distance2(u, e) < 6.25 for u in own):
            continue
        assigned = sum(1 for c in state['casts'].values() if c['ability'] == 2338 and now - c['at'] < 2 and distance2(c['point'], e) < 9)
        if assigned >= 2:
            continue
        rank = 0 if e['unit_type'] == 503 else 1 if e['unit_type'] in [111, 127] else 2 if e['unit_type'] in [98, 99] else 3 if cluster >= 3 and not e['is_structure'] else 4
        candidates.append([rank, e['tag'], e])
    candidates.sort(key=lambda r: (r[0], r[1]))
    if candidates and cast_ability(obs, state, out, unit, 2338, position(candidates[0][2]), 0, 7, 'bile'):
        state['bile_at'][str(unit['tag'])] = now
        return True
    return False


def damaged_unit_control(obs, state, out, unit, anchor):
    key = str(unit['tag'])
    threshold = 0.30 if unit['unit_type'] == 110 else 0.40
    if unit['unit_type'] in [110, 107, 688] and health(unit) < threshold:
        state['injured'].setdefault(key, state['now'])
    if key not in state['injured']:
        return False
    if health(unit) >= 0.7 or state['army']['mode'] == 'defend' and state['now'] - state['injured'][key] >= 15:
        state['injured'].pop(key)
        return False
    enemies = [e for e in nearby(obs['enemy_units'], unit, 10) if is_enemy_army(e)]
    if enemies:
        rear = toward(obs, unit, center(enemies, unit), -5, 0)
        command(obs, state, out, unit, 'move', rear, True)
        return True
    command(obs, state, out, unit, 'move', safe_home_point(obs, state, unit), False)
    return True


def ranged_spacing_control(obs, state, out, unit, enemies, rows):
    # M8: hydras/ravagers stay 2-3 tiles behind the roach line and step back from melee contact.
    if unit['unit_type'] not in [107, 688]:
        return False
    key = str(unit['tag'])
    previous = state['spacing_steps'].get(key, -999)
    if state['now'] - previous < 4:
        return False
    screen = [u for u in nearby(rows, unit, 8) if u['unit_type'] == 110 and health(u) >= 0.5]
    melee = [e for e in nearby(enemies, unit, 2) if e['unit_type'] in [105, 9, 109]]
    if melee and screen:
        goal = toward(obs, unit, center(melee, unit), -3, 0)
        if command(obs, state, out, unit, 'move', goal, False):
            state['spacing_steps'][key] = state['now']
            return True
    threats = [e for e in enemies if potential_harm(e, unit)]
    enemy = nearest(threats, unit)
    front = nearest(screen, enemy) if enemy else None
    if front and distance(unit, enemy) + 3 < distance(front, enemy):
        goal = toward(obs, front, enemy, -3, 0)
        if command(obs, state, out, unit, 'move', goal, False):
            state['spacing_steps'][key] = state['now']
            return True
    return False


def splash_spread(obs, state, out, unit, enemies):
    # M8: against fungal/banelings/lurkers, a unit clumped with >= 3 allies steps 2 tiles away from the clump.
    if not any(e['unit_type'] in [111, 127, 9, 502, 503] for e in enemies):
        return False
    key = str(unit['tag'])
    if state['now'] - state['spacing_steps'].get(key, -999) < 3:
        return False
    clump = [u for u in own_near(obs, unit, 1.3) if u['tag'] != unit['tag'] and not u['is_structure']]
    if len(clump) < 3:
        return False
    goal = toward(obs, unit, center(clump, unit), -2, 0)
    if command(obs, state, out, unit, 'move', goal, False):
        state['spacing_steps'][key] = state['now']
        return True
    return False


def formation_slot(obs, state, unit, destination, members):
    facing = state['army']['objective']['point'] if state['army']['objective'] else obs['map']['center']
    return formation_slot_facing(obs, state, unit, destination, members, facing)


def formation_slot_facing(obs, state, unit, destination, members, facing):
    # Stateless slots: rank by tag inside the current member list; spacing 2.0 near splash, else 1.5.
    tags = sorted([u['tag'] for u in members])
    rank = tags.index(unit['tag']) if unit['tag'] in tags else 0
    size = max(1, len(tags))
    columns = int(square_root(size))
    if columns * columns < size:
        columns += 1
    splash = any(e['unit_type'] in [111, 127, 9, 502, 503] for e in nearby(obs['enemy_units'], destination, 14))
    spacing = 2.0 if splash else 1.5
    rows_count = int((size + columns - 1) // columns)
    lateral = (rank % columns - (columns - 1) / 2) * spacing
    forward = ((rows_count - 1) / 2 - rank // columns) * spacing
    if unit['unit_type'] in [502, 129]:
        forward -= 3
    return toward(obs, destination, facing, forward, lateral)


def lurker_control(obs, state, out, unit, rows, anchor):
    # L2/L3: burrow on ground contact within 9, at a defensive front or 7 from a siege structure; unburrow after
    # 3 s with no ground enemy within 11 while advancing/retreating, on retreat, or when left >15 from the core.
    army = state['army']
    mode = army['mode']
    key = str(unit['tag'])
    rec = state['burrow'].setdefault(key, {'clear_since': None})
    ground = [e for e in obs['enemy_units'] if not e['is_flying'] and (is_enemy_combat(e) or e['unit_type'] in WORKERS or e['is_structure'])]
    if unit['unit_type'] == 502:
        near9 = [e for e in nearby(ground, unit, 9) if not e['is_structure'] or e['unit_type'] in [98, 99]]
        defensive = mode in ['defend', 'natural_hold'] and nearby([e for e in ground if is_enemy_army(e)], unit, 14)
        objective = army['objective']
        siege = mode in ['advance', 'engage'] and objective and objective['origin'] == 'structure' and distance2(unit, objective['point']) <= 49
        if mode != 'retreat' and (near9 or defensive or siege):
            return cast_ability(obs, state, out, unit, 2108, None, 0, 1, 'burrow')
        return False
    near11 = nearby([e for e in ground if not e['is_structure'] or e['unit_type'] in [98, 99]], unit, 11)
    if near11:
        rec['clear_since'] = None
    elif rec['clear_since'] is None:
        rec['clear_since'] = state['now']
    left_behind = rows and distance2(unit, anchor) > 225 and mode in ['advance', 'hunt', 'gather']
    clear = rec['clear_since'] is not None and state['now'] - rec['clear_since'] >= 3
    if mode == 'retreat' or left_behind or clear and mode in ['advance', 'gather', 'hunt', 'engage', 'hold']:
        return cast_ability(obs, state, out, unit, 2110, None, 0, 1, 'unburrow')
    return True


def detector_control(obs, state, out, unit, rows, anchor):
    threats = [e for e in nearby(obs['enemy_units'], unit, 9) if potential_harm(e, unit) and is_enemy_combat(e)]
    hydras = [u for u in ready(obs, [107, 126]) if health(u) >= 0.7]
    if threats:
        enemy = nearest(threats, unit)
        covered = [u for u in hydras if distance2(u, enemy) > 81 and distance2(u, unit) <= 400]
        goal = position(nearest(covered, unit)) if covered else toward(obs, unit, enemy, -8, 0)
        command(obs, state, out, unit, 'move', goal, False)
        return
    army = state['army']
    detectors = sorted([u['tag'] for u in ready(obs, [129])])
    home_keeper = len(detectors) >= 2 and unit['tag'] == detectors[-1] and detection_needed(state) and state['home']['pressured']
    det = state['detection']
    if home_keeper and state['home']['point']:
        goal = state['home']['point']
    elif army['mode'] == 'defend' and state['home']['point']:
        goal = state['home']['point']
    elif det['required_since'] is not None and rows:
        goal = anchor
    elif rows and army['mode'] in ['advance', 'engage', 'hold', 'hunt']:
        goal = toward(obs, anchor, state['staging'] or obs['map']['start'], 5, 0)
    else:
        goal = state['rally'] or position(obs['map']['start'])
    command(obs, state, out, unit, 'move', goal, False)


def air_wing_control(obs, state, out, unit, packets):
    support = [u for u in ready(obs, [107, 126]) if health(u) >= 0.7]
    cover = nearest(support, unit)
    enemies = [e for e in nearby(obs['enemy_units'], unit, 14) if potential_harm(e, unit) and is_enemy_combat(e)]
    local = nearby(support + ready(obs, [112]), unit, 14)
    if state['army']['mode'] == 'retreat' or enemies and assess(obs, state, local, enemies)['ratio'] < 1.0:
        goal = position(cover) if cover else state['army']['retreat_point'] or state['rally']
        command(obs, state, out, unit, 'move', goal, False)
        return
    flyers = [e for e in obs['enemy_units'] if e['is_flying']]
    victim = choose_weapon_target(obs, state, unit, flyers, packets, False)
    if victim and cover and distance2(victim, cover) <= 100:
        command(obs, state, out, unit, 'attack', target(victim), False)
    else:
        goal = toward(obs, cover, state['army']['objective']['point'], 4, 0) if cover and state['army']['objective'] else state['rally']
        command(obs, state, out, unit, 'attack', goal, False)


# ---------------------------------------------------------------- raid squad (M6) and end-game hunt (C9)

def raid_actions(obs, state, out):
    raid = state['raid']
    now = state['now']
    army = state['army']
    if raid is None and now >= state['raid_after'] and state['phase'] in ['late_game', 'end_game'] and army_supply(obs) >= 100:
        ratio = army.get('launch_ratio', 0) if army['mode'] in ['gather'] else state.get('army_view', {}).get('power', 0) / max(1, state['estimate']['value'])
        air_home = state['home']['air'] > 0
        towns = [s for s in state['enemy_structures'].values() if s['unit_type'] in TOWNS]
        army_seen = [e for e in state['enemy_mobile'].values() if e.get('army') and now - e['seen'] <= 60]
        if ratio >= 1.4 and towns and not air_home:
            focus = center(army_seen, enemy_start(obs)) if army_seen else position(enemy_start(obs))
            objective = army['objective']['point'] if army['objective'] else focus
            towns = [s for s in towns if distance2(s, objective) > 400] or towns
            goal = max(towns, key=lambda s: (distance2(s, focus), s['tag']))
            members = sorted([u for u in ready(obs, [110]) if health(u) >= 0.8 and state['roles'].get(str(u['tag'])) in ['main', 'reinforcement']
                              and not (army['mode'] == 'engage' and u['tag'] in army['core'])], key=lambda u: u['tag'])[:8]
            if len(members) >= 8:
                state['raid'] = {'tags': [u['tag'] for u in members], 'point': position(goal), 'at': now, 'size': 8}
                army['core'] = [t for t in army['core'] if t not in state['raid']['tags']]
                milestone(state, 'first_raid', {'target': position(goal)})
                raid = state['raid']
    if not raid:
        return
    members = [u for u in (own_unit(obs, t) for t in raid['tags']) if u is not None]
    raid['tags'] = [u['tag'] for u in members]
    if len(members) < raid['size'] / 2:
        state['raid'] = None
        state['raid_after'] = now + 90
        return
    if now - raid['at'] >= 60 and not [e for e in obs['enemy_units'] if e['unit_type'] in WORKERS and any(distance2(e, u) <= 100 for u in members)]:
        state['raid'] = None
        state['raid_after'] = now + 30
        return
    loc = center(members, raid['point'])
    enemies = nearby(obs['enemy_units'], loc, 12)
    danger = gather_power(obs, state, [e for e in enemies if is_enemy_combat(e)], False)
    if danger > 0.8 * gather_power(obs, state, members, True):
        for u in members:
            command(obs, state, out, u, 'move', state['staging'] or state['rally'], True)
        state['raid'] = None
        state['raid_after'] = now + 90
        return
    workers = [e for e in enemies if e['unit_type'] in WORKERS]
    towns = [e for e in enemies if e['unit_type'] in TOWNS]
    for u in members:
        victim = nearest(workers, u) or nearest(towns, u)
        command(obs, state, out, u, 'attack', target(victim) if victim else raid['point'], False)


# ---------------------------------------------------------------- C5 end-game townhall squads

def squad_tags(state):
    return [t for g in state['squads']['groups'].values() for t in g['tags']]


def squad_live_members(obs, state, group):
    return [u for u in (own_unit(obs, t) for t in group['tags']) if u is not None and not is_morphing(u, state)]


def prune_squads(obs, state):
    # C6: member tags are kept only while the unit is alive; an empty group is removed at once; known_towns keeps
    # only keys still remembered as enemy structures.
    squads = state['squads']
    alive = index(obs)['own']
    for name in list(squads['groups'].keys()):
        group = squads['groups'][name]
        group['tags'] = [t for t in group['tags'] if t in alive]
        if not group['tags']:
            squads['groups'].pop(name)
    squads['known_towns'] = [k for k in squads['known_towns'] if k in state['enemy_structures']]


def squad_target_choices(obs, state, exclude):
    # C5: remembered enemy townhalls, farthest from the main army objective first; else expansions not ours, oldest
    # visit first. 'exclude' holds the other squads' target ids so two squads take different targets.
    objective = state['army']['objective']['point'] if state['army']['objective'] else position(enemy_start(obs))
    towns = [s for s in state['enemy_structures'].values() if s['unit_type'] in TOWNS
             and 'building_' + str(s['tag']) not in exclude]
    towns.sort(key=lambda s: (-distance2(s, objective), s['tag']))
    rows = [{'id': 'building_' + str(s['tag']), 'point': position(s), 'origin': 'structure'} for s in towns]
    if rows:
        return rows
    sites = [p for p in obs['map']['expansions'] if not town_at(obs, p, 8) and site_key(p) not in exclude
             and distance2(p, objective) > 225]
    sites.sort(key=lambda p: (state['visited_sites'].get(site_key(p), -999), -distance2(p, objective), p['x'], p['y']))
    return [{'id': site_key(p), 'point': position(p), 'origin': 'search_site'} for p in sites]


def squad_candidates(obs, state):
    # Healthy (>= 60% hp) roaches first, hydras if roaches are short, from the main army and reinforcements.
    taken = squad_tags(state) + (state['raid']['tags'] if state['raid'] else [])
    pool = [u for u in army_units(obs) if u['unit_type'] in [110, 107] and health(u) >= 0.6 and u['tag'] not in taken
            and not is_morphing(u, state) and state['roles'].get(str(u['tag'])) in ['main', 'reinforcement']]
    return pool


def form_squad(obs, state):
    # C5: one new squad of 8 when fewer than 2 exist, the re-form delay has passed, a target exists and the main army
    # keeps >= 60% of its power after detaching it.
    squads = state['squads']
    now = state['now']
    if len(squads['groups']) >= SQUAD_MAX or now < squads['reform_after']:
        return None
    if state['army']['mode'] in ['defend', 'retreat', 'engage']:
        return None
    pool = squad_candidates(obs, state)
    if len(pool) < SQUAD_SIZE:
        return None
    exclude = [g['target']['id'] for g in squads['groups'].values()]
    choices = squad_target_choices(obs, state, exclude)
    if not choices:
        return None
    # The 8 members are the healthy roaches nearest the target (hydras only when roaches are short).
    goal = choices[0]['point']
    roaches = sorted([u for u in pool if u['unit_type'] == 110], key=lambda u: (distance2(u, goal), u['tag']))
    hydras = sorted([u for u in pool if u['unit_type'] == 107], key=lambda u: (distance2(u, goal), u['tag']))
    members = (roaches + hydras)[:SQUAD_SIZE]
    total = sum(power(obs, state, u, True) for u in army_units(obs) if u['tag'] not in squad_tags(state))
    detached = sum(power(obs, state, u, True) for u in members)
    if total <= 0 or total - detached < SQUAD_MAIN_KEEP * total:
        return None
    squads['serial'] += 1
    name = 's' + str(squads['serial'])
    squads['groups'][name] = {'tags': [u['tag'] for u in members], 'target': dict(choices[0], selected_at=now),
                              'at': now, 'retreat': False, 'start': SQUAD_SIZE}
    state['army']['core'] = [t for t in state['army']['core'] if t not in squads['groups'][name]['tags']]
    for u in members:
        state['roles'][str(u['tag'])] = 'squad'
    log_event(state, 'squad_formed', {'squad': name, 'target': choices[0]['id'], 'members': len(members)})
    return name


def dissolve_squad(state, name, reason):
    squads = state['squads']
    group = squads['groups'].pop(name, None)
    if group is None:
        return
    for t in group['tags']:
        state['roles'][str(t)] = 'reinforcement'
    squads['reform_after'] = state['now'] + SQUAD_REFORM_SECONDS
    log_event(state, 'squad_dissolved', {'squad': name, 'reason': reason, 'members': len(group['tags'])})


def assign_new_townhalls(obs, state):
    # C5: a remembered enemy townhall first seen after end-game entry is assigned to the nearest squad at once.
    squads = state['squads']
    since = state['end_game']['at'] if state['end_game']['at'] is not None else state['now']
    for key, s in state['enemy_structures'].items():
        if s['unit_type'] not in TOWNS or key in squads['known_towns']:
            continue
        squads['known_towns'].append(key)
        if s.get('first_seen', 0) < since or not squads['groups']:
            continue
        best = None
        best_d = None
        for name, group in squads['groups'].items():
            members = squad_live_members(obs, state, group)
            if not members:
                continue
            d = distance2(center(members, s), s)
            if best is None or d < best_d:
                best = name
                best_d = d
        if best is not None:
            squads['groups'][best]['target'] = {'id': 'building_' + key, 'point': position(s), 'origin': 'structure',
                                                'selected_at': state['now']}
            squads['groups'][best]['retreat'] = False
            log_event(state, 'squad_new_townhall', {'squad': best, 'target': 'building_' + key})


def squad_target_done(obs, state, group, anchor):
    goal = group['target']
    if goal['origin'] == 'structure':
        return goal['id'][9:] not in state['enemy_structures']
    if distance2(anchor, goal['point']) <= 36 and not [s for s in state['enemy_structures'].values()
                                                       if distance2(s, goal['point']) <= 100]:
        state['visited_sites'][site_key(goal['point'])] = state['now']
        return True
    return False


def squad_victim(obs, state, unit, enemies):
    # C5 target order: workers > townhall > other structures > units in range.
    local = nearby(enemies, unit, 10)
    workers = [e for e in local if e['unit_type'] in WORKERS and can_hit(unit, e)]
    if workers:
        return nearest(workers, unit)
    towns = [e for e in local if e['unit_type'] in TOWNS]
    if towns:
        return nearest(towns, unit)
    structures = [e for e in local if e['is_structure']]
    if structures:
        return min(structures, key=lambda e: (e['unit_type'] not in [98, 99], distance2(e, unit), e['tag']))
    reach = REACH.get(str(unit['unit_type']), 6) + 1
    fighters = [e for e in nearby(local, unit, reach) if is_enemy_combat(e) and can_hit(unit, e)]
    return nearest(fighters, unit)


def squad_orders(obs, state, out, name, group, main_anchor):
    members = squad_live_members(obs, state, group)
    if len(members) < SQUAD_MIN_MEMBERS:
        dissolve_squad(state, name, 'below_4_members')
        return
    anchor = army_anchor(members, group['target']['point'])
    local = [e for e in nearby(obs['enemy_units'], anchor, 12) if is_enemy_combat(e)]
    danger = gather_power(obs, state, local, False)
    if danger > SQUAD_DANGER_RATIO * gather_power(obs, state, members, True):
        if not group['retreat']:
            group['retreat'] = True
            log_event(state, 'squad_retreat', {'squad': name, 'danger': round(danger)})
    if group['retreat']:
        if distance2(anchor, main_anchor) <= 144:
            dissolve_squad(state, name, 'rejoined_main_army')
            return
        for u in members:
            command(obs, state, out, u, 'move', main_anchor, False)
        return
    if squad_target_done(obs, state, group, anchor):
        exclude = [g['target']['id'] for n, g in state['squads']['groups'].items() if n != name]
        choices = squad_target_choices(obs, state, exclude + [group['target']['id']])
        if not choices:
            dissolve_squad(state, name, 'no_target')
            return
        group['target'] = dict(choices[0], selected_at=state['now'])
        log_event(state, 'squad_target', {'squad': name, 'target': choices[0]['id']})
    enemies = nearby(obs['enemy_units'], anchor, 14)
    goal = point(obs, group['target']['point']['x'], group['target']['point']['y'])
    for u in members:
        victim = squad_victim(obs, state, u, enemies)
        if victim is None and distance2(u, anchor) > 100:
            command(obs, state, out, u, 'move', anchor, False)
        else:
            command(obs, state, out, u, 'attack', target(victim) if victim else goal, False)


def squad_actions(obs, state, out):
    # C5: end game only; squads replace raid_actions. Outside the end game every squad dissolves into the army.
    squads = state['squads']
    if state['phase'] != 'end_game':
        for name in list(squads['groups'].keys()):
            dissolve_squad(state, name, 'phase_' + state['phase'])
        squads['known_towns'] = []
        return
    assign_new_townhalls(obs, state)
    form_squad(obs, state)
    main_anchor = army_anchor(core_rows(obs, state), state['rally'] or obs['map']['start'])
    for name in list(squads['groups'].keys()):
        squad_orders(obs, state, out, name, squads['groups'][name], main_anchor)


def hunt_targets(obs, state, groups):
    candidates = objective_candidates(obs, state)
    if not candidates:
        candidates = [{'id': 'map_center', 'point': position(obs['map']['center']), 'origin': 'public'}]
    return [candidates[i % len(candidates)] for i in range(groups)]


def hunt_actions(obs, state, out, rows, packets):
    # C9: with no enemy army seen for 60 s, split into up to 3 groups of >= 6 units over separate targets.
    ground = sorted([u for u in rows if not u['is_flying']], key=lambda u: u['tag'])
    groups = max(1, min(3, len(ground) // 6))
    targets = hunt_targets(obs, state, groups)
    hunt = {}
    for i in range(groups):
        members = [u for j, u in enumerate(ground) if j % groups == i]
        goal = targets[i]
        hunt[str(i)] = goal['id']
        anchor = army_anchor(members, goal['point'])
        if distance2(anchor, goal['point']) <= 36 and not [s for s in state['enemy_structures'].values() if distance2(s, goal['point']) <= 100]:
            state['visited_sites'][site_key(goal['point'])] = state['now']
            state['objective_backoff'][goal['id']] = state['now'] + 60
        enemies = [e for e in obs['enemy_units'] if distance2(e, anchor) <= 196]
        combat_near = any(is_enemy_army(e) for e in enemies)
        for u in members:
            if u['unit_type'] == 503:
                continue
            victim = choose_weapon_target(obs, state, u, enemies, packets, not combat_near)
            command(obs, state, out, u, 'attack', target(victim) if victim else goal['point'], False)
    state['army']['hunt'] = hunt



# ---------------------------------------------------------------- reinforcement waves (M1)

def reinforcement_waves(obs, state, out, rows, anchor, packets):
    # Reinforcements gather at staging; >= 8 supply forms a wave that walks to the core and merges within 12.
    staging = state['staging'] or state['rally']
    army = state['army']
    waves = state['waves']
    alive = {}
    for u in rows:
        alive[str(u['tag'])] = u
    in_wave = []
    for key in list(waves.keys()):
        wave = waves[key]
        members = [alive[str(t)] for t in wave['tags'] if str(t) in alive]
        merged = [u for u in members if army['mode'] in ['advance', 'engage', 'hold', 'hunt'] and distance2(u, anchor) <= 144]
        for u in merged:
            army['core'].append(u['tag'])
            state['roles'][str(u['tag'])] = 'main'
        members = [u for u in members if u not in merged]
        wave['tags'] = [u['tag'] for u in members]
        if not members or army['mode'] not in ['advance', 'engage', 'hold', 'hunt']:
            waves.pop(key)
            continue
        in_wave.extend(wave['tags'])
        local = [e for e in obs['enemy_units'] if is_enemy_combat(e) and distance2(e, center(members, anchor)) <= 196]
        if local and assess(obs, state, members, local)['ratio'] < 0.8:
            for u in members:
                command(obs, state, out, u, 'move', staging, False)
            continue
        for u in members:
            victim = choose_weapon_target(obs, state, u, local, packets, False) if local else None
            command(obs, state, out, u, 'attack', target(victim) if victim else anchor, False)
    waiting = [u for u in rows if u['tag'] not in in_wave]
    if not waiting:
        return
    gathered = nearby(waiting, staging, 8)
    if combat_supply(gathered) >= 8 and army['mode'] in ['advance', 'engage', 'hold', 'hunt'] and safe(state, staging, 14):
        state['wave_serial'] += 1
        waves[str(state['wave_serial'])] = {'tags': [u['tag'] for u in gathered], 'at': state['now']}
        for u in gathered:
            command(obs, state, out, u, 'attack', anchor, False)
        waiting = [u for u in waiting if u not in gathered]
    for u in waiting:
        local = [e for e in nearby(obs['enemy_units'], u, 8) if is_enemy_combat(e)]
        victim = choose_weapon_target(obs, state, u, local, packets, False) if local else None
        if victim:
            command(obs, state, out, u, 'attack', target(victim), False)
        elif distance2(u, staging) > 16:
            command(obs, state, out, u, 'attack', staging, False)


# ---------------------------------------------------------------- per-mode group orders (M3, M9, D1-D4)

def fight_unit(obs, state, out, unit, enemies, packets, fallback, allow_structures, rows):
    if unit['unit_type'] == 688 and ravager_bile(obs, state, out, unit, enemies):
        return
    if splash_spread(obs, state, out, unit, enemies):
        return
    if ranged_spacing_control(obs, state, out, unit, enemies, rows):
        return
    victim = choose_weapon_target(obs, state, unit, enemies, packets, allow_structures)
    command(obs, state, out, unit, 'attack', target(victim) if victim else fallback, False)


def main_army_orders(obs, state, out, rows, packets):
    army = state['army']
    mode = army['mode']
    anchor = army_anchor(rows, state['rally'] or obs['map']['start'])
    objective = army['objective']['point'] if army['objective'] else position(enemy_start(obs))
    enemies = [e for e in obs['enemy_units'] if distance2(e, anchor) <= 400]
    combat_near = [e for e in enemies if is_enemy_army(e) or e['unit_type'] in [98, 99]]
    allow_structures = not [e for e in enemies if is_enemy_combat(e) and not e['is_structure']]
    if mode == 'hunt':
        hunt_actions(obs, state, out, rows, packets)
        return
    if mode == 'retreat':
        destination = army['retreat_point'] or state['staging']
        urgent = state['now'] - army['retreat_at'] < 1
        for u in rows:
            command(obs, state, out, u, 'move', destination, urgent)
        return
    if mode == 'gather' or mode == 'natural_hold':
        rally = state['rally'] or position(obs['map']['start'])
        members = [u for u in rows if not u['is_flying']]
        latched = mode == 'natural_hold' and safety_active(state)
        for u in rows:
            local = [e for e in nearby(obs['enemy_units'], u, 10) if is_enemy_combat(e)]
            if latched:
                local = [e for e in local if d2_engageable(obs, state, e)]
            if local:
                fight_unit(obs, state, out, u, local, packets, rally, False, rows)
            elif distance2(u, rally) > 25:
                command(obs, state, out, u, 'attack', formation_slot(obs, state, u, rally, members), False)
        return
    if mode == 'hold':
        hold = army.get('hold_point') or anchor
        for u in rows:
            local = nearby(enemies, u, REACH.get(str(u['unit_type']), 6) + 1)
            if local and any(is_enemy_combat(e) for e in local):
                fight_unit(obs, state, out, u, local, packets, hold, False, rows)
            elif distance2(u, hold) > 9:
                command(obs, state, out, u, 'move', hold, False)
        return
    if mode == 'engage':
        focus = army.get('contact_point') or (position(nearest(combat_near, anchor)) if combat_near else objective)
        for u in rows:
            fight_unit(obs, state, out, u, enemies, packets, focus, allow_structures, rows)
        return
    # advance: walk as a group toward the objective; laggards close up to the anchor first.
    members = [u for u in rows if not u['is_flying']]
    step = toward(obs, anchor, objective, min(10, distance(anchor, objective)), 0)
    for u in rows:
        local = [e for e in nearby(enemies, u, 9) if is_enemy_combat(e) or e['unit_type'] in WORKERS or allow_structures and e['is_structure']]
        if local:
            fight_unit(obs, state, out, u, local, packets, objective, allow_structures, rows)
        elif distance2(u, anchor) > 100 and len(members) > 3:
            command(obs, state, out, u, 'move', anchor, False)
        elif distance2(anchor, objective) <= 100:
            command(obs, state, out, u, 'attack', objective, False)
        else:
            command(obs, state, out, u, 'attack', formation_slot(obs, state, u, step, members), False)


def d2_engageable(obs, state, enemy):
    # D2 (latched hold): engage enemies within 8 of an own spine, hatchery or queen, or within 12 of the natural;
    # nothing farther is chased.
    anchors = cached(obs, 'd2_anchors')
    if anchors is None:
        anchors = store(obs, 'd2_anchors', ready(obs, [98, 126]) + [u for u in all_townhalls(obs) if u['build_progress'] > 0])
    if any(distance2(enemy, a) <= 64 for a in anchors):
        return True
    return distance2(enemy, enemy_sites(obs)['own_natural']) <= 144


def defense_perimeter_anchors(obs):
    rows = cached(obs, 'defense_perimeter_anchors')
    if rows is None:
        rows = store(obs, 'defense_perimeter_anchors', ready(obs, [98, 99, 126]) + [u for u in all_townhalls(obs) if u['build_progress'] > 0])
    return rows


def perimeter_engageable(obs, state, enemy, anchor):
    # C2 perimeter: within 10 of an own spine/spore, queen or townhall, within 12 of the defence anchor, or near a
    # point where an own unit/structure lost HP in the last 3 s (the adapter gives no attacker identity: 7 tiles).
    if distance2(enemy, anchor) <= 144:
        return True
    if any(distance2(enemy, a) <= 100 for a in defense_perimeter_anchors(obs)):
        return True
    return any(distance2(enemy, d) <= 49 for d in state['recent_damage'])


def defense_leash(state):
    # C2 chase leash from the anchor: 12 tiles before 6:00, 18 later.
    return 12 if state['now'] < 360 else 18


def defense_targets(obs, state, anchor):
    home = state['home']
    threats = [e for e in (enemy_unit(obs, t) for t in home['enemies']) if e is not None]
    nearby_combat = [e for e in obs['enemy_units'] if is_enemy_combat(e) and distance2(e, anchor) <= 900 and e['tag'] not in home['enemies']]
    return [e for e in threats + nearby_combat if perimeter_engageable(obs, state, e, anchor)]


def hold_fight_orders(obs, state, out, rows, packets, anchor, facing):
    # C1/C2 hold_fight: every defender gets one order per tick. Perimeter enemies within 12 of the unit are fought
    # (targets restricted to the perimeter); otherwise the unit attack-moves to its slot around the anchor. Units past
    # the chase leash return to the anchor. No defender gets a fallback move in hold_fight.
    targets = defense_targets(obs, state, anchor)
    leash = defense_leash(state)
    members = [u for u in rows if not u['is_flying']]
    for u in rows:
        slot = formation_slot_facing(obs, state, u, anchor, members, facing)
        local = [e for e in targets if distance2(e, u) <= 144]
        if distance2(u, anchor) > leash * leash:
            command(obs, state, out, u, 'attack', slot, False)
        elif local:
            fight_unit(obs, state, out, u, local, packets, slot, True, rows)
        elif distance2(u, slot) > 4:
            command(obs, state, out, u, 'attack', slot, False)


def fall_back_orders(obs, state, out, rows, defense, facing):
    # C1 fall_back: all defenders move together to the next inner anchor. During the first 2 s of the decision a
    # unit whose current attack target is within 2 finishes that attack.
    home = state['home']
    base = own_unit(obs, defense.get('base'))
    inner = inner_anchor(obs, state, base)
    members = [u for u in rows if not u['is_flying']]
    fresh = state['now'] - defense['at'] < 2
    for u in rows:
        if fresh:
            close = [enemy_unit(obs, t) for t in order_tags(u)]
            if any(e is not None and distance2(e, u) <= 4 for e in close):
                continue
        command(obs, state, out, u, 'move', formation_slot_facing(obs, state, u, inner, members, facing), False)
    home['fall_back_point'] = inner


def defend_orders(obs, state, out, rows, packets):
    # C1/C2: the whole defending force acts on one decision at the threatened base's defence anchor.
    home = state['home']
    defense = home.get('defense')
    anchor = home.get('anchor') or (defense and defense.get('anchor')) or home['point'] or state['rally'] or position(obs['map']['start'])
    facing = home.get('threat_point') or home['point'] or obs['map']['center']
    if defense and defense['decision'] == 'fall_back':
        fall_back_orders(obs, state, out, rows, defense, facing)
        return
    hold_fight_orders(obs, state, out, rows, packets, anchor, facing)


def home_group_orders(obs, state, out, rows, packets):
    home = state['home']
    rally = state['rally'] or position(obs['map']['start'])
    threats = [e for e in (enemy_unit(obs, t) for t in home['enemies']) if e is not None]
    for u in rows:
        local = [e for e in threats if distance2(e, u) <= 900]
        if local:
            fight_unit(obs, state, out, u, local, packets, home['point'] or rally, True, rows)
        else:
            base = nearest(operational_townhalls(obs, state), rally)
            post = toward(obs, base, obs['map']['center'], 4, 0) if base else rally
            if distance2(u, post) > 36:
                command(obs, state, out, u, 'attack', post, False)


def combat_actions(obs, state):
    out = []
    packets = {}
    army = state['army']
    # C5: squads replace the raid in the end game (squad_actions dissolves any squad outside it).
    squad_actions(obs, state, out)
    if state['phase'] != 'end_game':
        raid_actions(obs, state, out)
    raid_tags = (state['raid']['tags'] if state['raid'] else []) + squad_tags(state)
    core = []
    reinforcements = []
    home = []
    air = []
    lurkers = []
    first_anchor = army_anchor(core_rows(obs, state), state['rally'] or obs['map']['start'])
    for u in army_units(obs):
        if is_morphing(u, state) or u['tag'] in raid_tags:
            continue
        role = state['roles'].get(str(u['tag']), 'main')
        if role in ['scout', 'morph']:
            continue
        if role != 'home' and army['mode'] != 'defend' and damaged_unit_control(obs, state, out, u, first_anchor):
            continue
        if u['unit_type'] in [502, 503]:
            lurkers.append(u)
        if u['unit_type'] == 112:
            air.append(u)
        elif u['unit_type'] == 503:
            continue
        elif role == 'home':
            home.append(u)
        elif role == 'reinforcement':
            reinforcements.append(u)
        else:
            core.append(u)
    rows = core_rows(obs, state)
    anchor = army_anchor(rows or core, state['rally'] or obs['map']['start'])
    for u in lurkers:
        lurker_control(obs, state, out, u, rows, anchor)
    if army['mode'] == 'defend':
        defend_orders(obs, state, out, core + reinforcements + home, packets)
    else:
        main_army_orders(obs, state, out, core, packets)
        reinforcement_waves(obs, state, out, reinforcements, anchor, packets)
        home_group_orders(obs, state, out, home, packets)
    for u in air:
        air_wing_control(obs, state, out, u, packets)
    for u in ready(obs, [129]):
        detector_control(obs, state, out, u, rows, anchor)
    return result(state, out)


CONDITIONS = {}

ACTIONS = {
    'observe_world': observe_world,
    'choose_plan': choose_plan,
    'macro_actions': macro_actions,
    'queen_actions': queen_actions,
    'scout_actions': scout_actions,
    'harvest_actions': harvest_actions,
    'combat_actions': combat_actions,
}
