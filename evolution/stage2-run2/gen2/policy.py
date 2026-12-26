"""stage2-run2-gen2: 2-base Roach/Ravager timing, then crippled-pressure or consolidate.

Editing parent stage2-run2-gen1 (3 wins / 1 time limit / 4 losses vs CheatInsane Zerg). The
first wave crippled ling/bane AI builds (wins) but only traded evenly against roach builds; the parent
then re-attacked an unseen, larger AI army on stale memory and kept 21-32 drones until 9:00, so the
AI's 9:00 push met 2-10 Roaches. Plan changes (plan.json):
- C1 observed enemy loss tracking (tag disappears under our vision with low HP; workers any HP).
- C2 post-wave branch: a crippling wave (>=12 workers or a completed townhall) keeps the parent
  pressure stage; otherwise the 'consolidate' stage (replaces the parent 'hold').
- C3 inferred enemy-army benchmark (replay time table minus recent kills) gates consolidate exits:
  counterattack after a defended push, strength, timeout, maxed.
- C4 consolidate economy: drones first to 44, caps 46/58/70, third base at once, Queens towns+2,
  consolidate army floor.
- C5 consolidate front Spines (2, 3 at 40 drones) + natural Spine.
- C6 home defence: no rally_threatened move-retreat near own townhalls; defend anchor when outmatched.

History of the parent (stage2-run2-gen1):
Editing parent stage1-league1-gen5 (1-7 against the CheatInsane Zerg AI on Acropolis:
5 of 7 losses decided by one home fight at 8:00-10:00 against an army 1.5-2x ours; in 4 games no
more than one army unit ever entered the enemy half). The AI's income advantage compounds, so
this candidate fights where it is weakest: roach-macro AI builds had 2-6 Zerglings, 0-3 Roaches
and 1-2 Queens at 3:00-4:00 and ~12 Zerglings + 8 Roaches at 5:00 (replay seeds 1,3,6,7).
Plan changes (plan.json):
- S1 opening: drones continue to the natural Hatchery (~15 drones), Extractor with it, Pool at 16-17
  drones (~1:25 instead of 1:59), Roach Warren at Pool completion, second Extractor with the Warren.
- S2 economy: drone cap 28 until the first wave launches, then 34, 44 (third base), 58, 70.
- S3 production: army-first Roaches from Warren completion; two Ravagers before launch, ~20% after.
- S4 campaign: build_up -> timing (first wave, committed) -> pressure (gather at a forward rally,
  re-attack on strength, on a stale timer or when maxed) / hold (after a lost wave).
- S5 targets: enemy natural first (map fact, needs no scouting), then remembered townhalls; soft
  targets (bases away from the enemy army) when our force is not superior.
- S6 tech after launch: Lair, Glial, +1 missile, Hydralisk Den, then the retained late-game path.
- S7 defence: early-aggression detection, natural spine, drone pull, defend-then-counter retained.
- S8 micro retained (focus fire, overkill budget, bile, baneling splash) plus retreat hysteresis.
The mirror/safe/greedy opening branches of gen5 were removed (never applicable to this opponent).
Pure intents only: SUCCESS means a proposal, never engine acceptance. Per-tick indexes and the
spending ledger live in obs['ctx'] (fresh every tick); every tag-keyed state map is pruned
against live units each tick.
"""
POLICY_API_VERSION = 1
UNIT_TYPES = [104, 105, 106, 89, 86, 151, 103, 116, 100, 101, 88, 97, 91, 90, 126, 110, 107, 688, 687, 129, 128, 99, 98, 94, 92, 112, 87, 138, 137, 502, 503, 114, 108, 9, 118, 117, 109, 102, 8, 111, 499]

TOWNS = [86, 100, 101]
DRONE = 104
LARVA = 151
EGG = 103
OVERLORD = 106
QUEEN = 126
MOBILE = [105, 110, 688, 107, 112, 114]
ARMY_SUPPLY = {105: 0.5, 110: 2, 688: 3, 107: 2, 112: 2, 114: 4}
WORKER_TYPES = [104, 45, 84, 116]
HARMLESS = [103, 151, 106, 128, 129, 113, 501, 8, 687, 892, 893, 12, 13, 14, 15, 16, 17, 87, 137, 138]
WEIGHTS = {105: 0.55, 9: 1.3, 110: 2.0, 118: 2.0, 688: 3.0, 107: 2.3, 117: 2.3, 126: 2.2, 108: 2.4,
           112: 2.0, 114: 5.0, 109: 6.5, 111: 3.0, 127: 3.0, 502: 4.5, 503: 4.5, 494: 2.5, 493: 2.5,
           499: 3.0, 98: 3.0, 99: 1.5, 289: 0.3, 489: 1.0, 104: 0.2, 45: 0.2, 84: 0.2}
GROUND_ATTACKERS = [105, 9, 110, 118, 688, 107, 117, 126, 108, 114, 109, 111, 127, 502, 503, 494, 493,
                    499, 98, 289, 489, 104, 45, 84]
AIR_ATTACKERS = [107, 117, 126, 108, 112, 111, 127, 499, 99]
ZERG_KNOWN = [105, 9, 110, 118, 688, 107, 117, 126, 108, 112, 114, 109, 111, 127, 502, 503, 494, 493,
              499, 98, 99, 289, 489, 104, 103, 151, 106, 128, 129, 113, 501, 8, 687, 892, 893, 87, 137, 138]
RANGES = {110: 4.0, 688: 6.0, 107: 5.0, 126: 5.0, 112: 6.0, 105: 0.5, 114: 10.0}
DAMAGE = {110: 16, 688: 16, 107: 12, 126: 8, 112: 14, 105: 5, 114: 20}
TARGET_PRIORITY = {9: 0, 503: 1, 502: 1, 111: 1, 127: 1, 499: 1, 688: 2, 107: 2, 108: 2, 114: 2,
                   494: 2, 126: 3, 110: 3, 109: 3, 105: 4, 98: 5, 99: 6, 289: 7, 489: 7}
MORPH_COST = {100: [150, 100, 0], 101: [200, 150, 0], 688: [25, 75, 1], 129: [50, 50, 0], 114: [150, 150, 2]}
QUEEN_TRAIN_ABILITY = 1632
LAIR_ABILITY = 1216
HIVE_ABILITY = 1218
INJECT = 251
TRANSFUSE = 1664
QUEEN_TUMOR = 1694
TUMOR_SPREAD = 1733
BILE = 2338
CANCEL_BUILD = 314
GATHER_ABILITIES = [1183, 3666]
RETURN_ABILITIES = [1184, 3667]
# upgrade, producer types, research ability, minerals, gas, prior upgrade, required tech type, minimum drones
# S6: Glial (Roach speed) first after the Lair, +1 missile with the first Evolution Chamber.
UPGRADES = [[2, [97], 216, 100, 100, 0, 100, 0],
            [59, [90], 1192, 100, 100, 0, 0, 28],
            [56, [90], 1189, 150, 150, 0, 0, 40],
            [134, [91], 1282, 100, 100, 0, 0, 36],
            [135, [91], 1283, 100, 100, 0, 0, 40],
            [62, [86, 100, 101], 1223, 100, 100, 0, 0, 50],
            [60, [90], 1193, 150, 150, 59, 100, 40],
            [57, [90], 1190, 225, 225, 56, 100, 44],
            [61, [90], 1194, 200, 200, 60, 101, 50],
            [58, [90], 1191, 300, 300, 57, 101, 50],
            [66, [89], 1253, 100, 100, 0, 100, 40]]
# Weapon/armor upgrades: from this game time the minimum-drone column no longer applies.
UPGRADE_DRONE_WAIVER_AT = 600
COMBAT_UPGRADES = [59, 56, 60, 57, 61, 58]
METABOLIC_BOOST = 66
GLIAL = 2
# Decaying enemy army estimate (gen3, retained).
ENEMY_ESTIMATE_DECAY_SECONDS = 180
BANKED_ATTACK_SUPPLY = 165
BANKED_ATTACK_MINERALS = 2000
# An attacking army away from home is recalled only by a threat >= this share of its strength.
HOME_RECALL_SHARE = 0.35
# Gas-starved mineral sink: Zerglings when gas is below the mark and minerals above it.
MINERAL_DUMP_MINERALS = 600
MINERAL_DUMP_EMERGENCY_MINERALS = 400
MINERAL_DUMP_GAS = 100
# Drone recovery (gen4 C7, retained): from this time, drones below this share of the target are rebuilt.
DRONE_RECOVERY_AT = 600
DRONE_RECOVERY_SHARE = 0.75
# Late expansions (gen4 C6, retained): bank that always allows one, open mineral slots that block one.
LATE_EXPAND_RICH_MINERALS = 1200
LATE_EXPAND_MAX_OPEN_SLOTS = 16
LATERALS = [0, 4, -4, 7, -7, 2, -2, 9, -9]
COMPOSITIONS = {'early': {110: 1.0, 107: 0.0, 112: 0.0},
                'mid': {110: 0.60, 107: 0.30, 112: 0.0},
                'late': {110: 0.45, 107: 0.45, 112: 0.0},
                'air': {110: 0.30, 107: 0.60, 112: 0.0},
                'swarm': {110: 0.75, 107: 0.15, 112: 0.0},
                'ultra': {110: 0.35, 107: 0.45, 112: 0.0}}
RAVAGER_SHARE = {'early': 0.15, 'mid': 0.20, 'late': 0.15, 'air': 0.10, 'swarm': 0.15, 'ultra': 0.20}
RAVAGER_CAP = 10
# S3 (calibration): army supply floor by game time; served army-first while it is unmet.
ARMY_FLOOR = [[0, 0], [170, 0], [200, 4], [240, 20], [300, 34], [360, 46], [480, 62], [600, 80], [900, 110]]
# S2 (calibration): drone caps by campaign stage (counted with eggs).
OPENING_DRONE_CAP = 28
TIMING_DRONE_CAP = 34
THIRD_BASE_DRONES = 44
MID_DRONES = 58
LATE_DRONES = 70
# S1 opening (drone counts include eggs): hatchery, pool and warren triggers.
NATURAL_AT_DRONES = 15
POOL_AT_DRONES = 16
POOL_FALLBACK_AT = 85
WARREN_AT_DRONES = 18
SECOND_GAS_DRONES = 22
THIRD_GAS_DRONES = 30
# S3: Roach-first larvae from Warren completion once this many drones exist (or from the time).
BUILD_UP_DRONES = 24
BUILD_UP_FORCE_AT = 225
# S2: third base timing relative to the first wave.
THIRD_BASE_AFTER_LAUNCH = 45
THIRD_BASE_LATEST_AT = 360
# S4 first wave (calibration): ready Roach-equivalents (Roach 1, Ravager 1.5) and launch times.
TIMING_MIN_AT = 225
TIMING_ROACH_EQ = 12
TIMING_FORCE_AT = 285
TIMING_FORCE_EQ = 8
TIMING_LATEST_AT = 345
PRE_LAUNCH_RAVAGERS = 2
# First-wave commitment: retreat only below this local ratio for this long (or a collapse).
FIRST_WAVE_RETREAT_RATIO = 0.5
FIRST_WAVE_BAD_SECONDS = 3.0
FIRST_WAVE_COMMIT_SECONDS = 15
# Pressure attacks: local retreat ratio, bad-ratio duration, hard retreat ratio, commit window.
PRESSURE_RETREAT_RATIO = 0.65
PRESSURE_BAD_SECONDS = 2.0
HARD_RETREAT_RATIO = 0.4
PRESSURE_COMMIT_SECONDS = 8
# Pre-contact engagement check (first visible enemy force) and the depletion share of the peak.
ENGAGE_RATIO_FIRST = 0.7
ENGAGE_RATIO = 0.85
DEPLETED_SHARE = 0.45
# Re-attack rules from gather (S4): favourable share, stale timer and forced timer.
FAVORABLE_SHARE = 1.1
STALE_ATTACK_SECONDS = 40
STALE_ATTACK_SUPPLY = 24
STALE_ATTACK_SHARE = 0.7
FORCED_ATTACK_SECONDS = 90
FORCED_ATTACK_SUPPLY = 40
RETREAT_COOLDOWN = 12
# Hold posture after repeated failed waves: this many retreats within the window, held this long.
HOLD_RETREATS = 2
HOLD_WINDOW = 120
HOLD_SECONDS = 75
# Forward rally: this share of the way from our staging point to the enemy natural.
FORWARD_RALLY_SHARE = 0.4
# Reinforcements join the main army once this much supply is gathered, or after the wait.
REINFORCE_JOIN_SUPPLY = 6
REINFORCE_JOIN_WAIT = 12
# C1: observed enemy losses. Resource value per enemy type (minerals + gas, calibration; default 100).
ENEMY_VALUE = {104: 50, 105: 25, 9: 50, 110: 100, 118: 100, 688: 200, 107: 150, 117: 150, 126: 150,
               108: 200, 112: 250, 114: 550, 109: 575, 111: 250, 127: 250, 499: 300, 502: 300, 503: 300,
               494: 250, 493: 250, 129: 200, 98: 100, 99: 75, 86: 300, 100: 450, 101: 650, 88: 25,
               89: 200, 97: 150, 91: 150, 90: 75, 96: 150, 94: 200, 92: 400, 504: 250}
# Types never counted as kills (no combat value, or vision/morph artefacts).
LOSS_IGNORED = [103, 151, 87, 137, 138, 106, 893, 128, 892, 113, 8, 687, 12, 13, 14, 15, 16, 17, 289, 489]
# A tag that leaves vision counts as killed only with an own unit this close to its last position.
KILL_VISION_RADIUS = 6
KILL_VISION_RADIUS_TOWN = 9
KILL_MAX_HP_FRACTION = 0.5
KILL_WORKER_MAX_HP_FRACTION = 0.95
KILL_DECAY_SECONDS = 90
# C2: a first wave (or later wave) that killed this many workers, or a completed townhall, crippled the AI.
CRIPPLE_WORKERS = 12
CRIPPLE_TOWN_PROGRESS = 0.95
# C3: inferred living AI army value when unengaged (replay stats of roach seeds 0/2/5/6, calibration).
ENEMY_ARMY_PRIOR = [[0, 0], [180, 250], [240, 850], [300, 1450], [360, 2400], [420, 3300], [480, 4200],
                    [540, 5200], [600, 6200], [660, 8500], [720, 10000], [900, 10500]]
VALUE_TO_WEIGHT = 0.017
CONSOLIDATE_MIN_SECONDS = 45
CONSOLIDATE_STRENGTH_SHARE = 1.2
CONSOLIDATE_STRENGTH_SUPPLY = 40
CONSOLIDATE_TIMEOUT_SECONDS = 240
CONSOLIDATE_TIMEOUT_SUPPLY = 70
CONSOLIDATE_TIMEOUT_SHARE = 0.75
CONSOLIDATE_COUNTER_SHARE = 0.8
COUNTER_WINDOW_SECONDS = 10
MAXED_ATTACK_SUPPLY = 180
# C4: consolidate economy (calibration): drones first to this count while the army keeps the minimum.
CONSOLIDATE_DRONE_FIRST = 44
CONSOLIDATE_MIN_ARMY = 20
CONSOLIDATE_DRONES = 46
CONSOLIDATE_THREAT_RADIUS = 50
CONSOLIDATE_FLOOR = [[0, 0], [400, 16], [450, 22], [500, 34], [540, 50], [600, 66], [660, 80], [780, 100],
                     [960, 124]]
CONSOLIDATE_QUEEN_CAP = 7
CONSOLIDATE_ECO_DRONES = 36
CONSOLIDATE_ECO_AT = 480
# C5: consolidate static defence before this time.
CONSOLIDATE_SPINES_UNTIL = 720
CONSOLIDATE_FRONT_SPINES = 2
CONSOLIDATE_FRONT_SPINES_LATE = 3
CONSOLIDATE_FRONT_SPINE_DRONES = 40
# C6: home defence. No move-retreat this close to an own townhall; anchor when outmatched.
HOME_AREA_RADIUS = 30
DEFEND_ANCHOR_SHARE = 0.9


# ----------------------------------------------------------------------------- utilities

def initial_state():
    return {'now': 0, 'phase': 'opening', 'roles': {}, 'builds': {}, 'build_fail': {}, 'site_block': {},
            'recent': [], 'recent_research': {}, 'enemy_structs': {}, 'enemy_units': {}, 'seen_types': {},
            'flags': {'late_natural': False, 'aggression_at': None, 'natural_seen_at': None, 'air': False,
                      'heavy_air': False, 'brood': False, 'lurker': False, 'ultra': False, 'swarm': False,
                      'mutas': 0, 'broods': 0, 'enemy_nat_start': None},
            'army_mode': 'gather', 'mode_at': 0, 'launch_supply': 0, 'bad_since': None, 'last_retreat': -999,
            'caution_until': 0, 'target': None, 'progress': None, 'searched': {}, 'raid': None,
            'raid_after': 0, 'hunt': None, 'last_cmd': {}, 'bile_at': {}, 'queen_home': {}, 'inject_at': {},
            'tumor_bases': {}, 'tumor_spread': {}, 'transfuse_lock': {}, 'ovi_posts': {}, 'ovi_hp': {},
            'post_block': {}, 'ling_scout': None, 'scout_after': 0, 'evac': {}, 'gas_per': 3,
            'threat_last': -999, 'defend_peak': 0, 'macro_hatch_at': -999, 'starve_since': None,
            'reinforce_since': None, 'unit_hp': {}, 'enemy_still': {}, 'natural': None, 'enemy_natural': None,
            'gas_sent': {},
            'transfer_at': -99,
            'enemy_est': {'value': 0.0, 'at': 0.0},
            'campaign': {'stage': 'build_up', 'launched_at': None, 'waves': 0, 'retreat_times': [],
                         'wave_open': False, 'crippled': False, 'crippled_at': None,
                         'wave_kills': {'workers': 0, 'towns': 0, 'army': 0.0},
                         'consolidate_at': None, 'consolidate_until': None, 'consolidations': 0,
                         'last_wave': None, 'exit_reason': None},
            'enemy_prev': {},
            'kills': {'workers': 0, 'towns': 0, 'structures': 0, 'army_value': 0.0,
                      'recent': {'value': 0.0, 'at': 0.0}},
            'larva_turn': 0, 'counter_until': 0, 'contact_at': None, 'retreat_to': None, 'rally_block_until': 0,
            'launch_ready_since': None, 'mode_reason': None, 'attack_peak': 0,
            'counts': {'attacks': 0, 'retreats': 0, 'defends': 0, 'builds_failed': 0, 'expansions': 0}}


def result(state, intents):
    return {'status': 'SUCCESS', 'state': state, 'intents': intents}


def dist2(a, b):
    dx = a['x'] - b['x']
    dy = a['y'] - b['y']
    return dx * dx + dy * dy


def square_root(value):
    if value <= 0:
        return 0
    guess = 1.0
    for step in range(12):
        if guess * guess * 4 <= value:
            guess = guess * 2
    for step in range(6):
        guess = (guess + value / guess) / 2
    return guess


def dist(a, b):
    return square_root(dist2(a, b))


def pt(obs, x, y):
    return {'kind': 'point', 'x': max(1.0, min(obs['map']['width'] - 1.5, x)),
            'y': max(1.0, min(obs['map']['height'] - 1.5, y))}


def point_of(u):
    return {'kind': 'point', 'x': u['x'], 'y': u['y']}


def unit_target(u):
    return {'kind': 'unit', 'tag': u['tag']}


def toward(obs, start, end, amount, lateral):
    dx = end['x'] - start['x']
    dy = end['y'] - start['y']
    length = max(0.01, square_root(dx * dx + dy * dy))
    return pt(obs, start['x'] + (amount * dx - lateral * dy) / length,
              start['y'] + (amount * dy + lateral * dx) / length)


def nearest(rows, loc):
    best = None
    best_d = 0
    for u in rows:
        d = dist2(u, loc)
        if best is None or d < best_d:
            best = u
            best_d = d
    return best


def within(rows, loc, radius):
    r2 = radius * radius
    return [u for u in rows if dist2(u, loc) <= r2]


def centroid(rows, fallback):
    if not rows:
        return {'kind': 'point', 'x': fallback['x'], 'y': fallback['y']}
    return {'kind': 'point', 'x': sum(u['x'] for u in rows) / len(rows), 'y': sum(u['y'] for u in rows) / len(rows)}


def hp_frac(u):
    total = u['health_max'] + (u.get('shield', 0) if u.get('shield', 0) > 0 else 0)
    return (u['health'] + max(0, u.get('shield', 0))) / max(1, total)


def interpolate(table, x):
    if x <= table[0][0]:
        return table[0][1]
    for index in range(1, len(table)):
        if x <= table[index][0]:
            left = table[index - 1]
            right = table[index]
            return left[1] + (right[1] - left[1]) * (x - left[0]) / max(1, right[0] - left[0])
    return table[-1][1]


def weight(u):
    t = u['unit_type']
    if t in HARMLESS:
        return 0
    if u['is_structure'] and t not in [98, 99]:
        return 0
    base = WEIGHTS.get(t, 2.0 if t not in ZERG_KNOWN else 0)
    return base * max(0.3, hp_frac(u))


def attacks_ground(t):
    return t in GROUND_ATTACKERS or (t not in ZERG_KNOWN)


def attacks_air(t):
    return t in AIR_ATTACKERS


def threat_to_ground(e):
    return weight(e) > 0 and attacks_ground(e['unit_type']) and e['unit_type'] not in WORKER_TYPES


# ----------------------------------------------------------------------------- per-tick context

def grid_key(x, y):
    return int(x / 10) * 1000 + int(y / 10)


def grid_query(grid, loc, radius):
    found = []
    r2 = radius * radius
    x0 = int((loc['x'] - radius) / 10)
    x1 = int((loc['x'] + radius) / 10)
    y0 = int((loc['y'] - radius) / 10)
    y1 = int((loc['y'] + radius) / 10)
    for gx in range(x0, x1 + 1):
        for gy in range(y0, y1 + 1):
            for u in grid.get(gx * 1000 + gy, []):
                if dist2(u, loc) <= r2:
                    found.append(u)
    return found


def build_context(obs, state):
    by_type = {}
    by_tag = {}
    grid = {}
    egg_orders = {}
    order_counts = {}
    for u in obs['own_units']:
        by_type.setdefault(u['unit_type'], []).append(u)
        by_tag[u['tag']] = u
        if u['unit_type'] not in [LARVA, EGG]:
            grid.setdefault(grid_key(u['x'], u['y']), []).append(u)
        for o in u['orders']:
            order_counts[o['ability_id']] = order_counts.get(o['ability_id'], 0) + 1
            if u['unit_type'] == EGG:
                egg_orders[o['ability_id']] = egg_orders.get(o['ability_id'], 0) + 1
    towns_all = [u for t in TOWNS for u in by_type.get(t, [])]
    towns = [u for u in towns_all if u['build_progress'] >= 1]
    enemy_by_tag = {}
    for e in obs['enemy_units']:
        enemy_by_tag[e['tag']] = e
    minerals = [n for n in obs['neutral_units'] if n['mineral_contents'] > 0]
    geysers = [n for n in obs['neutral_units'] if n['vespene_contents'] > 0]
    ctx = {'now': obs['game_seconds'], 'by_type': by_type, 'by_tag': by_tag, 'grid': grid,
           'egg_orders': egg_orders, 'order_counts': order_counts, 'towns_all': towns_all, 'towns': towns,
           'enemy_by_tag': enemy_by_tag, 'minerals': minerals, 'geysers': geysers,
           'used': {}, 'm': obs['minerals'], 'g': obs['vespene'], 'supply': max(0, obs['supply_left']),
           'reserved_m': 0, 'reserved_g': 0, 'reservations': [], 'notes': {}}
    obs['ctx'] = ctx
    return ctx


def units_of(ctx, typ):
    return ctx['by_type'].get(typ, [])


def ready_units(ctx, typ):
    return [u for u in ctx['by_type'].get(typ, []) if u['build_progress'] >= 1]


def has_tech(ctx, typ):
    if typ == 0:
        return True
    if typ == 100:
        return bool(ready_units(ctx, 100) or ready_units(ctx, 101))
    if typ == 86:
        return bool(ctx['towns'])
    return bool(ready_units(ctx, typ))


def has_order(u, ability):
    for o in u['orders']:
        if o['ability_id'] == ability:
            return True
    return False


def creation_ability(obs, typ):
    return obs['unit_data'].get(str(typ), {}).get('creation_ability_id')


def unit_cost(obs, typ):
    if typ in MORPH_COST:
        data = obs['unit_data'].get(str(typ), {})
        fixed = MORPH_COST[typ]
        return [max(fixed[0], data.get('minerals', 0)), max(fixed[1], data.get('vespene', 0)),
                max(fixed[2], data.get('supply', 0))]
    if typ == 105:
        return [50, 0, 1]
    data = obs['unit_data'].get(str(typ), {})
    return [data.get('minerals', 0), data.get('vespene', 0), max(0, data.get('supply', 0))]


def own_supply_army(ctx):
    total = 0
    for t in MOBILE:
        for u in ctx['by_type'].get(t, []):
            total += ARMY_SUPPLY.get(t, 0)
    return total


# ----------------------------------------------------------------------------- ledger and emission

def affordable(ctx, cost, protected):
    """Resources after reservations. A reservation only blocks spends of the reserved resource.

    gen3: a research gas reservation (e.g. 225 for +2 armor) larger than the bank used to make
    ctx['g'] - reserved_g negative and so blocked zero-gas Drones and Zerglings too (gen2:
    stalled larvae on 1-11% of 6:00-12:00 ticks; more often once research is ungated).
    """
    reserve_m = 0 if protected else ctx['reserved_m']
    reserve_g = 0 if protected else ctx['reserved_g']
    minerals_ok = cost[0] <= 0 or ctx['m'] - reserve_m >= cost[0]
    gas_ok = cost[1] <= 0 or ctx['g'] - reserve_g >= cost[1]
    return minerals_ok and gas_ok and ctx['supply'] >= cost[2]


def spend(ctx, cost):
    ctx['m'] -= cost[0]
    ctx['g'] -= cost[1]
    ctx['supply'] -= cost[2]


def reserve(ctx, name, cost):
    if name in ctx['reservations']:
        return
    ctx['reservations'].append(name)
    ctx['reserved_m'] += cost[0]
    ctx['reserved_g'] += cost[1]


def free(ctx, u):
    return u is not None and u['tag'] not in ctx['used']


def emit(ctx, out, actor, kind, payload):
    if actor is None or actor['tag'] in ctx['used']:
        return False
    intent = {'kind': kind, 'unit_tag': actor['tag']}
    for key, value in payload.items():
        intent[key] = value
    out.append(intent)
    ctx['used'][actor['tag']] = kind
    return True


def same_point(a, b, tolerance):
    if a is None or b is None or 'x' not in a or 'x' not in b:
        return False
    return abs(a['x'] - b['x']) <= tolerance and abs(a['y'] - b['y']) <= tolerance


def command(ctx, state, out, unit, kind, goal, urgent):
    """Move/attack/gather with duplicate suppression so ongoing orders are not cancelled."""
    if not free(ctx, unit):
        return False
    abilities = [16] if kind == 'move' else [23, 3674] if kind == 'attack' else GATHER_ABILITIES
    for o in unit['orders'][:1]:
        if o['ability_id'] in abilities and o.get('target'):
            if goal['kind'] == 'unit' and o['target'].get('kind') == 'unit' and o['target']['tag'] == goal['tag']:
                return False
            if goal['kind'] == 'point' and o['target'].get('kind') == 'point' and same_point(o['target'], goal, 1.5):
                return False
    key = str(unit['tag'])
    last = state['last_cmd'].get(key)
    if last and not urgent and last['kind'] == kind and state['now'] - last['at'] < 1.0:
        if goal['kind'] == 'unit' and last.get('tag') == goal.get('tag'):
            return False
        if goal['kind'] == 'point' and same_point(last, goal, 1.5):
            return False
    if not emit(ctx, out, unit, kind, {'target': goal}):
        return False
    record = {'kind': kind, 'at': state['now']}
    if goal['kind'] == 'unit':
        record['tag'] = goal['tag']
    else:
        record['x'] = goal['x']
        record['y'] = goal['y']
    state['last_cmd'][key] = record
    return True


def record_recent(state, actor, typ):
    state['recent'].append({'tag': actor['tag'], 'type': typ, 'from': actor['unit_type'], 'at': state['now']})


def recent_count(state, typ):
    return sum(1 for r in state['recent'] if r['type'] == typ)


def train(obs, state, ctx, out, actor, typ, protected):
    cost = unit_cost(obs, typ)
    if not free(ctx, actor) or not affordable(ctx, cost, protected):
        return False
    if emit(ctx, out, actor, 'train', {'unit_type': typ}):
        spend(ctx, cost)
        record_recent(state, actor, typ)
        return True
    return False


def cast(ctx, out, actor, ability, goal):
    payload = {'ability_id': ability}
    if goal is not None:
        payload['target'] = goal
    return emit(ctx, out, actor, 'cast', payload)


# ----------------------------------------------------------------------------- counting

def eggs_for(obs, ctx, typ):
    ability = creation_ability(obs, typ)
    if ability is None:
        return 0
    return ctx['egg_orders'].get(ability, 0) * (2 if typ == 105 else 1)


def active_build_count(state, typ):
    return sum(1 for r in state['builds'].values() if r['type'] == typ)


def count_of(obs, state, typ):
    ctx = obs['ctx']
    if typ in [89, 97, 91, 90, 94, 92, 88, 98, 99, 93, 96]:
        return len(units_of(ctx, typ)) + active_build_count(state, typ)
    if typ == 86:
        return len(ctx['towns_all']) + active_build_count(state, 86)
    if typ == 100:
        return len(units_of(ctx, 100)) + len(units_of(ctx, 101)) + ctx['order_counts'].get(LAIR_ABILITY, 0) + recent_count(state, 100)
    if typ == 101:
        return len(units_of(ctx, 101)) + ctx['order_counts'].get(HIVE_ABILITY, 0) + recent_count(state, 101)
    if typ == QUEEN:
        return len(units_of(ctx, QUEEN)) + ctx['order_counts'].get(QUEEN_TRAIN_ABILITY, 0) + recent_count(state, QUEEN)
    if typ == 688:
        return len(units_of(ctx, 688)) + len(units_of(ctx, 687)) + recent_count(state, 688)
    if typ == 129:
        # The morphing Overlord is an OVERLORDCOCOON (128) carrying order 1448 (seed 2 trace, 347 s).
        return len(units_of(ctx, 129)) + ctx['order_counts'].get(1448, 0) + recent_count(state, 129)
    if typ == 114:
        return len(units_of(ctx, 114)) + len(units_of(ctx, 113)) + recent_count(state, 114)
    per = 2 if typ == 105 else 1
    return len(units_of(ctx, typ)) + eggs_for(obs, ctx, typ) + recent_count(state, typ) * per


def drone_count(obs, state):
    return len(units_of(obs['ctx'], DRONE)) + eggs_for(obs, obs['ctx'], DRONE) + recent_count(state, DRONE)


# ----------------------------------------------------------------------------- world model

def reconcile_recent(obs, state, ctx):
    kept = []
    for r in state['recent']:
        actor = ctx['by_tag'].get(r['tag'])
        if actor is None or state['now'] - r['at'] > 1.2:
            continue
        if actor['unit_type'] != r['from']:
            continue
        ability = creation_ability(obs, r['type'])
        if ability is not None and has_order(actor, ability):
            continue
        kept.append(r)
    state['recent'] = kept
    state['recent_research'] = {k: v for k, v in state['recent_research'].items() if state['now'] - v < 3}


def remember_enemies(obs, state, ctx):
    now = state['now']
    still = state['enemy_still']
    for e in obs['enemy_units']:
        key = str(e['tag'])
        if str(e['unit_type']) not in state['seen_types']:
            state['seen_types'][str(e['unit_type'])] = now
        if e['unit_type'] in [87, 137, 138]:
            continue
        if e['is_structure']:
            state['enemy_structs'][key] = {'t': e['unit_type'], 'x': e['x'], 'y': e['y'], 'seen': now,
                                           'hp': e['health'], 'progress': e['build_progress']}
        elif e['unit_type'] not in [LARVA, EGG]:
            old = state['enemy_units'].get(key)
            if old and abs(old['x'] - e['x']) < 0.3 and abs(old['y'] - e['y']) < 0.3:
                still.setdefault(key, now)
            else:
                still.pop(key, None)
            state['enemy_units'][key] = {'t': e['unit_type'], 'x': e['x'], 'y': e['y'], 'seen': now,
                                         'hp': e['health'], 'hpmax': e['health_max'], 'fly': e['is_flying'],
                                         'w': weight(e)}
    grid = ctx['grid']
    for key, rec in list(state['enemy_structs'].items()):
        if rec['seen'] == now:
            continue
        watchers = grid_query(grid, rec, 6)
        if watchers:
            state['enemy_structs'].pop(key)
    for key, rec in list(state['enemy_units'].items()):
        if rec['seen'] == now:
            continue
        if now - rec['seen'] > 60:
            state['enemy_units'].pop(key)
            continue
        if now - rec['seen'] > 2 and grid_query(grid, rec, 4):
            state['enemy_units'].pop(key)
    for key in list(still.keys()):
        if key not in state['enemy_units'] or state['enemy_units'][key]['seen'] != now:
            still.pop(key)


def decayed_recent_kills(state):
    """C1: value of recently killed enemy army, decaying linearly over KILL_DECAY_SECONDS (one record)."""
    record = state['kills']['recent']
    elapsed = max(0.0, state['now'] - record['at'])
    return record['value'] * max(0.0, 1.0 - elapsed / KILL_DECAY_SECONDS)


def record_enemy_kill(state, rec):
    """C1: add one inferred kill to the scalar totals, the decaying recent value and the open wave."""
    typ = rec[0]
    value = ENEMY_VALUE.get(typ, 100)
    kills = state['kills']
    wave = state['campaign']['wave_kills']
    wave_open = state['campaign']['wave_open']
    if typ in WORKER_TYPES:
        kills['workers'] += 1
        if wave_open:
            wave['workers'] += 1
        return
    if rec[4]:
        kills['structures'] += 1
        if typ in TOWNS and rec[5] >= CRIPPLE_TOWN_PROGRESS:
            kills['towns'] += 1
            if wave_open:
                wave['towns'] += 1
        return
    kills['army_value'] += value
    recent = decayed_recent_kills(state)
    kills['recent'] = {'value': recent + value, 'at': state['now']}
    if wave_open:
        wave['army'] += value


def track_enemy_losses(obs, state, ctx):
    """C1: infer enemy deaths from visible tags that vanish under our vision.

    enemy_prev holds only the enemies visible on the previous tick (rebuilt every tick, so it is
    bounded by the visible enemy count). A vanished tag counts as killed when an own unit (grid:
    no larva/eggs) is within KILL_VISION_RADIUS (KILL_VISION_RADIUS_TOWN for townhalls) of its
    last position and it was a damaged worker (<= 95% HP, not next to an enemy Extractor, because
    drones entering gas or morphing into buildings vanish too), or any other unit/structure at
    <= 50% HP. This is inference: one-tick deaths from full HP are missed; burrowing at low HP is
    a false kill.
    """
    current = {}
    for e in obs['enemy_units']:
        if e['unit_type'] in LOSS_IGNORED:
            continue
        current[str(e['tag'])] = [e['unit_type'], e['x'], e['y'], hp_frac(e), e['is_structure'],
                                  e['build_progress']]
    grid = ctx['grid']
    extractors = [r for r in state['enemy_structs'].values() if r['t'] == 88]
    killed = 0
    for key, rec in state['enemy_prev'].items():
        if key in current:
            continue
        radius = KILL_VISION_RADIUS_TOWN if rec[0] in TOWNS else KILL_VISION_RADIUS
        spot = {'x': rec[1], 'y': rec[2]}
        if not grid_query(grid, spot, radius):
            continue
        if rec[0] in WORKER_TYPES:
            # A drone entering an Extractor or morphing into a structure also vanishes: count only
            # damaged workers away from enemy Extractors.
            if rec[3] > KILL_WORKER_MAX_HP_FRACTION or within(extractors, spot, 3.5):
                continue
        elif rec[3] > KILL_MAX_HP_FRACTION:
            continue
        record_enemy_kill(state, rec)
        # A counted kill is no longer a remembered enemy (it would otherwise inflate the 60 s
        # memory and block the counterattack after a defended push).
        state['enemy_units'].pop(key, None)
        state['enemy_still'].pop(key, None)
        state['enemy_structs'].pop(key, None)
        killed += 1
    state['enemy_prev'] = current
    ctx['notes']['kills_this_tick'] = killed


def enemy_army_strength(state, max_age, queen_factor):
    """Remembered enemy mobile combat value; queens are scaled because they rarely leave their bases."""
    now = state['now']
    total = 0
    for rec in state['enemy_units'].values():
        if now - rec['seen'] <= max_age and rec['t'] not in WORKER_TYPES and rec['t'] not in HARMLESS:
            total += rec['w'] * (queen_factor if rec['t'] == QUEEN else 1.0)
    return total


def update_flags(obs, state, ctx):
    now = state['now']
    flags = state['flags']
    seen = state['seen_types']
    recent_units = [r for r in state['enemy_units'].values() if now - r['seen'] <= 45]
    flags['mutas'] = sum(1 for r in recent_units if r['t'] == 108)
    flags['broods'] = sum(1 for r in recent_units if r['t'] == 114)
    air_seen = any(str(t) in seen for t in [108, 114, 92, 102])
    if air_seen and not flags['air']:
        flags['air'] = True
        flags['air_at'] = now
    flags['heavy_air'] = flags['mutas'] >= 6 or flags['broods'] >= 1 or '102' in seen
    flags['brood'] = '114' in seen or '102' in seen
    flags['lurker'] = any(str(t) in seen for t in [502, 503, 504])
    flags['ultra'] = any(str(t) in seen for t in [109, 93])
    lings = sum(1 for r in recent_units if r['t'] in [105, 9])
    roaches = sum(1 for r in recent_units if r['t'] in [110, 688])
    flags['swarm'] = lings >= 16 and lings >= 3 * max(1, roaches)
    if flags['aggression_at'] is None and now < 300:
        enemy_value = enemy_army_strength(state, 60, 0.0)
        own_value = sum(weight(u) for t in MOBILE for u in units_of(ctx, t)) + 0.8 * sum(weight(q) for q in units_of(ctx, QUEEN))
        # S7: an early enemy Roach Warren no longer counts (we open Roaches ourselves); any Baneling does.
        banes = sum(1 for r in recent_units if r['t'] == 9)
        if flags['late_natural'] or (now < 270 and (roaches >= 4 or lings >= 10 or banes >= 1)) \
                or enemy_value > 1.3 * own_value + 4:
            flags['aggression_at'] = now
    natural = enemy_natural(obs, state)
    if natural and flags['natural_seen_at'] is None:
        visible = [e for e in obs['enemy_units'] if e['unit_type'] in TOWNS and dist2(e, natural) <= 36]
        towns = [r for r in state['enemy_structs'].values() if r['t'] in TOWNS and dist2(r, natural) <= 36]
        if visible or towns:
            flags['natural_seen_at'] = now
            if visible:
                # Observed build progress dates the hatchery: 71 s build time.
                started = now - 71 * min(1.0, visible[0]['build_progress'])
                if started > 125 and now < 300:
                    flags['late_natural'] = True
                classify_enemy_opening(flags, started, now)
        elif 150 <= now <= 210 and grid_query(ctx['grid'], natural, 9):
            flags['late_natural'] = True


def classify_enemy_opening(flags, started, now):
    """Date the enemy natural once, at its first sighting (inference, not a confirmed build label).

    started is now - 71 s x observed build progress: exact for an unfinished hatchery and an
    upper bound for a finished one. Recorded for traces; a late natural marks aggression.
    """
    flags['enemy_nat_start'] = round(started, 1)


def enemy_start(obs):
    starts = obs['map']['enemy_starts']
    return starts[0] if starts else obs['map']['center']


def natural_of(obs, home, other):
    """The base location nearest the start (starts excluded).

    Evidence: the built-in AI's first hatchery (1:37-2:21) was at the location nearest its
    start, (144.5,58.5), in seeds 3, 6 and 8, while the in-line base (117.5,60.5) came ~10:00.
    """
    sites = [s for s in obs['map']['expansions'] if dist2(s, home) > 16 and dist2(s, other) > 16]
    if not sites:
        return None
    best = min(sites, key=lambda s: (dist2(s, home), s['x'], s['y']))
    return {'x': best['x'], 'y': best['y']}


def enemy_natural(obs, state):
    if state.get('enemy_natural') is None:
        state['enemy_natural'] = natural_of(obs, enemy_start(obs), obs['map']['start'])
    return state['enemy_natural']


def own_natural(obs, state):
    if state.get('natural') is None:
        state['natural'] = natural_of(obs, obs['map']['start'], enemy_start(obs))
    return state['natural']


def site_key(site):
    return str(int(site['x'])) + '_' + str(int(site['y']))


def base_sites(obs, state, ctx):
    """Classify every public expansion location: own, enemy, free."""
    sites = []
    for site in obs['map']['expansions']:
        own = [u for u in ctx['towns_all'] if dist2(u, site) <= 49]
        enemy = [r for r in state['enemy_structs'].values() if dist2(r, site) <= 100]
        sites.append({'x': site['x'], 'y': site['y'], 'key': site_key(site), 'own': own[0] if own else None,
                      'enemy': bool(enemy), 'enemy_town': any(r['t'] in TOWNS for r in enemy)})
    ctx['sites'] = sites
    return sites


def mineral_centroid(ctx, base):
    patches = within(ctx['minerals'], base, 11)
    return centroid(patches, {'x': base['x'], 'y': base['y'] + 1})


def assess_bases(obs, state, ctx):
    bases = []
    for town in ctx['towns_all']:
        threats = [e for e in obs['enemy_units'] if threat_to_ground(e) and dist2(e, town) <= 324]
        defenders = [u for u in grid_query(ctx['grid'], town, 16)
                     if u['unit_type'] in MOBILE or u['unit_type'] in [QUEEN, 98, 99]]
        bases.append({'tag': town['tag'], 'x': town['x'], 'y': town['y'], 'ready': town['build_progress'] >= 1,
                      'ideal': town['ideal_harvesters'], 'assigned': town['assigned_harvesters'],
                      'threat': sum(weight(e) for e in threats),
                      'defense': sum(weight(u) for u in defenders),
                      'resource': any(dist2(town, s) <= 49 for s in obs['map']['expansions'])})
    ctx['bases'] = bases
    ctx['mining_bases'] = [b for b in bases if b['ready'] and b['ideal'] >= 8]
    ctx['resource_bases'] = [b for b in bases if b['resource']]


def home_threat(obs, state, ctx):
    """Immediate threat near our structures, separate from remembered enemy buildings."""
    structures = [u for u in obs['own_units'] if u['is_structure']]
    threats = []
    for e in obs['enemy_units']:
        if weight(e) <= 0 or e['unit_type'] in WORKER_TYPES:
            continue
        if not (attacks_ground(e['unit_type']) or e['is_flying'] and attacks_air(e['unit_type'])):
            continue
        near_town = any(dist2(e, t) <= 400 for t in ctx['towns_all'])
        near_struct = near_town or any(dist2(e, s) <= 100 for s in structures)
        if near_struct:
            threats.append(e)
    ctx['threats'] = threats
    if threats:
        state['threat_last'] = state['now']
        focus = max(ctx['towns_all'] or structures or [obs['map']['start']],
                    key=lambda t: sum(weight(e) for e in threats if dist2(e, t) <= 625))
        local = [e for e in threats if dist2(e, focus) <= 900] or threats
        ctx['threat_point'] = centroid(local, focus)
        ctx['threat_strength'] = sum(weight(e) for e in threats)
        ctx['threat_air'] = sum(weight(e) for e in threats if e['is_flying'])
    else:
        ctx['threat_point'] = None
        ctx['threat_strength'] = 0
        ctx['threat_air'] = 0


def reconcile_builds(obs, state, ctx):
    now = state['now']
    for key, rec in list(state['builds'].items()):
        family = TOWNS if rec['type'] == 86 else [rec['type']]
        candidates = [u for t in family for u in units_of(ctx, t)
                      if u['tag'] not in rec['existing'] and u['build_progress'] < 1]
        if rec['placement'] == 'exact':
            candidates = [u for u in candidates if dist2(u, rec['loc']) <= 25]
        worker = ctx['by_tag'].get(rec['worker'])
        ability = creation_ability(obs, rec['type'])
        if candidates and (worker is None or not has_order(worker, ability)):
            state['builds'].pop(key)
            state['build_fail'].pop(key, None)
            if rec['type'] == 86:
                state['counts']['expansions'] += 1
            continue
        failed = False
        if worker is None:
            failed = True
        elif rec['status'] == 'moving':
            if now - rec['at'] > 70:
                failed = True
        elif rec['status'] == 'issued':
            if has_order(worker, ability):
                rec['status'] = 'ordered'
                rec['ordered_at'] = now
                for o in worker['orders']:
                    if o['ability_id'] == ability and o.get('target') and o['target'].get('kind') == 'point':
                        rec['loc'] = {'x': o['target']['x'], 'y': o['target']['y']}
            elif now - rec['at'] > 1.6:
                failed = True
        elif rec['status'] == 'ordered':
            if not has_order(worker, ability) or now - rec['at'] > 50:
                failed = True
        if failed:
            state['builds'].pop(key)
            fail = state['build_fail'].setdefault(key, {'n': 0, 'until': 0})
            fail['n'] += 1
            fail['until'] = now + (2 if fail['n'] < 3 else 30)
            state['counts']['builds_failed'] += 1
            if rec.get('site') and fail['n'] % 3 == 0:
                state['site_block'][rec['site']] = now + 60
            if worker is not None and state['roles'].get(str(worker['tag'])) == 'builder':
                state['roles'].pop(str(worker['tag']), None)
    for key in list(state['build_fail'].keys()):
        if now > state['build_fail'][key]['until'] + 240:
            state['build_fail'].pop(key)
    for key in list(state['site_block'].keys()):
        if now > state['site_block'][key]:
            state['site_block'].pop(key)


def prune_state(obs, state, ctx):
    alive = ctx['by_tag']
    builders = [r['worker'] for r in state['builds'].values()]
    roles = {}
    for key, role in state['roles'].items():
        tag = int(key)
        if tag not in alive:
            continue
        if role == 'builder' and tag not in builders:
            continue
        roles[key] = role
    state['roles'] = roles
    for field in ['last_cmd', 'bile_at', 'queen_home', 'transfuse_lock', 'ovi_posts', 'ovi_hp', 'unit_hp', 'tumor_spread']:
        state[field] = {k: v for k, v in state[field].items() if int(k) in alive}
    town_tags = [u['tag'] for u in ctx['towns_all']]
    for field in ['inject_at', 'tumor_bases', 'evac']:
        state[field] = {k: v for k, v in state[field].items() if int(k) in town_tags}
    state['transfuse_lock'] = {k: v for k, v in state['transfuse_lock'].items() if state['now'] - v < 3}
    state['post_block'] = {k: v for k, v in state['post_block'].items() if v > state['now']}
    if state['raid']:
        state['raid']['tags'] = [t for t in state['raid']['tags'] if t in alive]
        if not state['raid']['tags']:
            state['raid'] = None
    if state['hunt']:
        state['hunt']['tags'] = [t for t in state['hunt']['tags'] if t in alive]
        if not state['hunt']['tags']:
            state['hunt'] = None
    scout = state['ling_scout']
    if scout and scout['tag'] not in alive:
        state['ling_scout'] = None
        state['scout_after'] = state['now'] + 45
    state['searched'] = {k: v for k, v in state['searched'].items() if state['now'] - v < 240}


def observe_world(obs, state):
    state['now'] = obs['game_seconds']
    ctx = build_context(obs, state)
    reconcile_recent(obs, state, ctx)
    reconcile_builds(obs, state, ctx)
    prune_state(obs, state, ctx)
    remember_enemies(obs, state, ctx)
    track_enemy_losses(obs, state, ctx)
    update_flags(obs, state, ctx)
    base_sites(obs, state, ctx)
    assess_bases(obs, state, ctx)
    home_threat(obs, state, ctx)
    return result(state, [])


# ----------------------------------------------------------------------------- strategy

def launched(state):
    """True once the first wave has left (S4); stays true for the rest of the game."""
    return state['campaign']['launched_at'] is not None


def campaign_stage(state):
    return state['campaign']['stage']


def select_phase(obs, state, ctx):
    """opening (no Pool) -> early_game (Pool ready) -> mid_game (first wave, Lair or 5:30) ->
    late_game (Hive, 60 drones on 3 bases or 11:00) -> end_game (search/no bases/25:00)."""
    now = state['now']
    drones = drone_count(obs, state)
    remembered = [r for r in state['enemy_structs'].values()]
    if now >= 1500 or (now >= 720 and not remembered and state['searched']) or \
            (now >= 900 and not ctx['mining_bases']):
        phase = 'end_game'
    elif count_of(obs, state, 101) or (drones >= 60 and len(ctx['mining_bases']) >= 3) or now >= 660:
        phase = 'late_game'
    elif launched(state) or has_tech(ctx, 100) or now >= 330:
        phase = 'mid_game'
    elif has_tech(ctx, 89):
        phase = 'early_game'
    else:
        phase = 'opening'
    if phase == 'late_game' and state['phase'] == 'end_game' and not remembered and now >= 720:
        # Stay in the end-game search until a new enemy structure is actually seen.
        phase = 'end_game'
    if phase == 'end_game' and remembered and now < 1500:
        phase = 'late_game'
    if phase in ['opening', 'early_game', 'mid_game'] and state['phase'] in ['late_game', 'end_game']:
        # gen3: late_game is sticky (drone losses must not flip shares back to mid_game).
        phase = 'late_game'
    state['phase'] = phase
    return phase


def update_campaign(obs, state, ctx):
    """Campaign stage: build_up -> timing -> (crippled: pressure <-> timed consolidate) or
    (not crippled: consolidate -> pressure on a consolidate exit -> consolidate ...).

    Transitions only on observed mode changes (enter_mode), wave evaluation and timers; never
    back to build_up. retreat_times keeps only retreats inside HOLD_WINDOW.
    """
    c = state['campaign']
    now = state['now']
    c['retreat_times'] = [t for t in c['retreat_times'] if now - t <= HOLD_WINDOW]
    if c['stage'] == 'consolidate' and c['consolidate_until'] is not None and now >= c['consolidate_until']:
        # Crippled AI: the parent's timed hold ends in pressure.
        c['stage'] = 'pressure'
        c['consolidate_until'] = None
    if c['stage'] in ['timing', 'pressure'] and c['wave_open'] and state['army_mode'] == 'gather' \
            and now - state['mode_at'] >= 2:
        # The wave ended without a retreat (army gone, or recalled home and the threat cleared).
        end_wave(state, False)
    ctx['notes']['campaign'] = c['stage']
    ctx['notes']['crippled'] = c['crippled']
    return c['stage']


def wave_crippled(c):
    """C2: the open wave killed CRIPPLE_WORKERS workers or a completed townhall (observed kills)."""
    kills = c['wave_kills']
    return kills['workers'] >= CRIPPLE_WORKERS or kills['towns'] >= 1


def enter_consolidate(state, until):
    """C2: consolidate stage. until=None -> exits by consolidate rules only; a time -> timed hold."""
    c = state['campaign']
    if c['stage'] != 'consolidate':
        c['consolidations'] += 1
        c['consolidate_at'] = state['now']
    c['stage'] = 'consolidate'
    c['consolidate_until'] = until


def end_wave(state, retreated):
    """C2: evaluate the wave that just ended and choose pressure (crippled AI) or consolidate.

    Crippled games follow the parent exactly: the first wave becomes pressure, and two retreats
    within HOLD_WINDOW hold for HOLD_SECONDS (now a timed consolidate). Otherwise consolidate
    until a consolidate exit fires.
    """
    c = state['campaign']
    now = state['now']
    if c['wave_open']:
        c['wave_open'] = False
        if wave_crippled(c) and not c['crippled']:
            c['crippled'] = True
            c['crippled_at'] = now
        kills = c['wave_kills']
        c['last_wave'] = {'workers': kills['workers'], 'towns': kills['towns'], 'army': kills['army'],
                          'ended': now, 'retreated': retreated}
    if c['crippled']:
        if retreated:
            c['retreat_times'].append(now)
            c['retreat_times'] = [t for t in c['retreat_times'] if now - t <= HOLD_WINDOW]
            if len(c['retreat_times']) >= HOLD_RETREATS:
                enter_consolidate(state, now + HOLD_SECONDS)
                return
        if c['stage'] in ['timing', 'build_up']:
            c['stage'] = 'pressure'
        return
    if c['stage'] in ['timing', 'pressure', 'build_up']:
        enter_consolidate(state, None)


def open_wave(state):
    """C2: a new attack starts; an unevaluated wave is scored first, then the counters reset."""
    c = state['campaign']
    if c['wave_open'] and wave_crippled(c) and not c['crippled']:
        c['crippled'] = True
        c['crippled_at'] = state['now']
    c['wave_open'] = True
    c['wave_kills'] = {'workers': 0, 'towns': 0, 'army': 0.0}


def record_campaign_mode(state, mode, previous):
    """Called by enter_mode: the first attack starts the timing; the end of a wave branches (C2)."""
    c = state['campaign']
    now = state['now']
    if mode == 'attack':
        c['waves'] += 1
        open_wave(state)
        if c['stage'] == 'build_up':
            c['stage'] = 'timing'
            c['launched_at'] = now
        elif c['stage'] == 'consolidate':
            c['stage'] = 'pressure'
            c['consolidate_until'] = None
            c['exit_reason'] = state.get('mode_reason')
    elif mode == 'retreat':
        if c['wave_open']:
            end_wave(state, True)
        elif c['crippled']:
            end_wave(state, True)
        elif c['stage'] in ['timing', 'pressure', 'build_up']:
            enter_consolidate(state, None)
    elif mode == 'gather' and previous == 'attack' and c['wave_open']:
        end_wave(state, False)


def aggression_hold(state, ctx):
    flags = state['flags']
    return flags['aggression_at'] is not None and state['now'] < 300 and ctx['notes'].get('army_need', 0) > 0


def resource_bases_ready(ctx):
    return len([b for b in ctx['bases'] if b['ready'] and b['resource']])


def drone_target(obs, state, ctx):
    """S2 drone caps: 28 until the first wave, 34 during the timing/pressure on two bases,
    44 with a third base, 58 with Lair from 6:30 on 3 mining bases, 70 late.
    C4: consolidate starts at CONSOLIDATE_DRONES (46) at once (seeds 0/2/5/6 kept 21-28 drones
    with 10-26 idle larvae); always clamped to the ready mining/gas slots."""
    phase = state['phase']
    stage = campaign_stage(state)
    if not launched(state):
        target = OPENING_DRONE_CAP
    else:
        target = TIMING_DRONE_CAP
        if resource_bases_ready(ctx) >= 3:
            target = THIRD_BASE_DRONES
        if stage == 'consolidate':
            target = CONSOLIDATE_DRONES
        if has_tech(ctx, 100) and state['now'] >= 390 and len(ctx['mining_bases']) >= 3:
            target = MID_DRONES
        if phase in ['late_game', 'end_game']:
            target = LATE_DRONES
            if len(ctx['mining_bases']) >= 5 and obs['minerals'] < 300:
                target = 75
    slots = sum(b['ideal'] for b in ctx['bases'] if b['ready'])
    slots += 3 * len([g for g in ready_units(ctx, 88) if g['vespene_contents'] > 0])
    in_progress = len([b for b in ctx['bases'] if not b['ready'] and b['resource']]) + active_build_count(state, 86)
    slots += 8 + 10 * in_progress
    target = min(target, max(16, slots))
    if aggression_hold(state, ctx) or (ctx['threat_strength'] > 0 and ctx['notes'].get('home_unfavorable')):
        target = min(target, max(20, len(units_of(ctx, DRONE))))
    return target


def army_floor(state):
    """Army supply insurance level by time; C4: the consolidate stage uses CONSOLIDATE_FLOOR."""
    if campaign_stage(state) == 'consolidate':
        return interpolate(CONSOLIDATE_FLOOR, state['now'])
    return interpolate(ARMY_FLOOR, state['now'])


def near_base_threat(state, ctx):
    """C4: weight of enemy combat units remembered within 15 s and within CONSOLIDATE_THREAT_RADIUS
    of an own townhall (an enemy army at its own bases does not stop droning)."""
    now = state['now']
    towns = ctx['towns_all']
    r2 = CONSOLIDATE_THREAT_RADIUS * CONSOLIDATE_THREAT_RADIUS
    total = 0
    for rec in state['enemy_units'].values():
        if now - rec['seen'] > 15 or rec['t'] in WORKER_TYPES or rec['w'] <= 0:
            continue
        if any(dist2(rec, t) <= r2 for t in towns):
            total += rec['w']
    return total


def own_army_strength(ctx):
    return sum(weight(u) for t in MOBILE for u in units_of(ctx, t) if u['build_progress'] >= 1)


def compute_army_need(obs, state, ctx):
    supply = own_supply_army(ctx)
    eggs = 0
    for typ in [110, 107, 112]:
        eggs += eggs_for(obs, ctx, typ) * 2
    eggs += eggs_for(obs, ctx, 105) * 0.5
    floor = army_floor(state)
    enemy = enemy_army_strength(state, 60, 0.3)
    queens = sum(weight(q) for q in units_of(ctx, QUEEN))
    statics = sum(weight(s) for s in ready_units(ctx, 98))
    own = own_army_strength(ctx) + eggs + 0.6 * queens + 0.5 * statics
    requirement = 1.25 * enemy if state['now'] < 600 else 1.1 * enemy
    need = max(floor - (supply + eggs), requirement - own)
    ctx['notes']['army_need'] = need
    # The threat part comes from observed/remembered enemy strength; the floor part is a
    # time-based insurance level and must not starve drone production on its own.
    ctx['notes']['threat_need'] = requirement - own
    ctx['notes']['near_threat_need'] = 1.25 * near_base_threat(state, ctx) - own
    ctx['notes']['army_supply_eggs'] = supply + eggs
    ctx['notes']['army_supply'] = supply
    ctx['notes']['enemy_strength'] = enemy
    defense = 0
    if ctx['threat_point']:
        local = grid_query(ctx['grid'], ctx['threat_point'], 22)
        defense = sum(weight(u) for u in local if u['unit_type'] in MOBILE or u['unit_type'] in [QUEEN, 98, 99])
    ctx['notes']['home_unfavorable'] = bool(ctx['threat_point']) and defense < 1.1 * ctx['threat_strength']
    return need


def composition_key(state):
    flags = state['flags']
    phase = state['phase']
    if flags['heavy_air'] or flags['mutas'] >= 6:
        return 'air'
    if flags['ultra'] and phase in ['late_game', 'end_game']:
        return 'ultra'
    if flags['swarm']:
        return 'swarm'
    if phase in ['opening', 'early_game']:
        return 'early'
    if phase == 'mid_game':
        return 'mid'
    return 'late'


def live_extractors(ctx):
    """Own extractors that can still yield gas: under construction or with vespene left.

    A depleted extractor stays on the map with vespene_contents 0; it must not count toward
    the gas target (gen2 game 06: 8 extractors counted, 4 live).
    """
    return [g for g in units_of(ctx, 88) if g['build_progress'] < 1 or g['vespene_contents'] > 0]


def extractor_count(obs, state, ctx):
    return len(live_extractors(ctx)) + active_build_count(state, 88)


def free_geyser_count(obs, ctx):
    """Visible geysers with gas next to an own townhall (>=50% built) and no extractor on them."""
    taken = units_of(ctx, 88)
    count = 0
    for town in ctx['towns_all']:
        if town['build_progress'] < 0.5:
            continue
        for geyser in within(ctx['geysers'], town, 11):
            if not any(dist2(e, geyser) <= 2 for e in taken):
                count += 1
    return count


def gas_target(obs, state, ctx):
    """S1/S3 extractor schedule: 1 with the natural, 2 with the Warren and SECOND_GAS_DRONES,
    3 for Ravagers/Lair at launch (or 4:00), 4 with the Lair; then the retained late schedule.

    Evidence: the parent banked 200-640 gas at 3:00-5:30 with ~0 minerals (seeds 4, 5, 8). One
    extractor from ~1:35 yields ~450 gas by 4:15 (12 Roaches + 2 Ravagers); the second waits for
    22 drones so it does not take mineral drones away before the Roach stream needs it.
    """
    drones = drone_count(obs, state)
    want = 0
    if count_of(obs, state, 86) >= 2 or drones >= NATURAL_AT_DRONES:
        want = 1
    if count_of(obs, state, 97) and drones >= SECOND_GAS_DRONES:
        want = 2
    if (launched(state) or state['now'] >= 270) and drones >= THIRD_GAS_DRONES:
        want = 3
    if count_of(obs, state, 100) and drones >= 32:
        want = 4
    if drones >= 44 and len(ctx['resource_bases']) >= 3:
        want = max(want, 6)
    if drones >= 58:
        want = max(want, 8)
    if drones >= 64 and len(ctx['mining_bases']) >= 5:
        want = max(want, 10)
    if aggression_hold(state, ctx):
        want = min(want, 2)
    if obs['vespene'] > 400:
        # Banked gas: do not spend drones and 25 minerals on another extractor yet.
        want = min(want, extractor_count(obs, state, ctx))
    return want


def queen_target(obs, state, ctx):
    """One injecting Queen per townhall before the first wave (+1 against early aggression);
    one extra Queen (creep, transfuse, home defence) after it; +1 against air; at most 6."""
    towns = len([t for t in ctx['towns_all'] if t['build_progress'] >= 0.6])
    if not launched(state):
        target = towns
        if not count_of(obs, state, 97) and state['flags']['aggression_at'] is None:
            # The Roach Warren is placed before the second Queen (minerals are the bottleneck).
            target = min(target, 1)
        if state['flags']['aggression_at'] is not None and state['now'] < 300:
            target += 1
    elif campaign_stage(state) == 'consolidate':
        # C4: mineral-only home defenders (transfuse, anti-air, creep) that leave larvae to drones;
        # the second extra Queen waits for the economy (36 drones or 8:00).
        target = towns + (2 if consolidate_economy_ready(obs, state) else 1)
        if state['flags']['air']:
            target += 1
        return min(CONSOLIDATE_QUEEN_CAP, target)
    else:
        target = towns + 1
    if state['flags']['air']:
        target += 1
    return min(6, target)


def gas_bank_band(obs, state, ctx):
    """[high, low] gas bank thresholds for the current tech stage (calibration values).

    [200,100] until the Lair AND 44 drones (simulation: three extractors on 25 drones banked
    200-330 gas with 13-26 idle larvae and ~0 minerals); [400,200] afterwards.

    high: above it (with minerals short) gas workers drop to 1 per extractor, above 2*high to 0.
    low: below it, or with minerals > 900, every extractor is refilled to 3.
    """
    if (count_of(obs, state, 100) or count_of(obs, state, 101)) and drone_count(obs, state) >= 44:
        return [400, 200]
    if state['flags']['aggression_at'] is not None and state['now'] < 330:
        return [300, 125]
    return [200, 100]


def update_gas_staffing(obs, state, ctx):
    """Hysteresis on workers per extractor (state['gas_per'] in 0..3), retained from gen3.

    Gas is thinned only while it is banked AND minerals are the bottleneck; it is restored as
    soon as the bank falls under the stage's low mark or minerals pile up.
    """
    band = gas_bank_band(obs, state, ctx)
    high = band[0]
    low = band[1]
    gas = obs['vespene']
    minerals = obs['minerals']
    per = state['gas_per']
    if gas < low or minerals > 900:
        per = 3
    elif gas > 2 * high and minerals < 500:
        per = 0
    elif gas > high and minerals < 500:
        per = min(per, 1)
    state['gas_per'] = per
    ctx['notes']['gas_band'] = band
    ctx['notes']['gas_per'] = per


def update_enemy_estimate(obs, state, ctx):
    """Decaying peak of the remembered enemy army value (one scalar record, never grows).

    The 60 s unit memory forgets armies that left vision; the estimate keeps the larger of the
    current memory and the previous estimate decayed linearly over ENEMY_ESTIMATE_DECAY_SECONDS.
    """
    record = state['enemy_est']
    now = state['now']
    elapsed = max(0.0, now - record['at'])
    decayed = record['value'] * max(0.0, 1.0 - elapsed / ENEMY_ESTIMATE_DECAY_SECONDS)
    current = enemy_army_strength(state, 60, 0.7)
    record['value'] = max(decayed, current)
    record['at'] = now
    ctx['notes']['enemy_estimate'] = record['value']
    ctx['notes']['enemy_memory'] = current


def plan_strategy(obs, state):
    ctx = obs['ctx']
    select_phase(obs, state, ctx)
    update_campaign(obs, state, ctx)
    update_enemy_estimate(obs, state, ctx)
    compute_army_need(obs, state, ctx)
    ctx['notes']['drone_target'] = drone_target(obs, state, ctx)
    ctx['notes']['gas_target'] = gas_target(obs, state, ctx)
    ctx['notes']['queen_target'] = queen_target(obs, state, ctx)
    ctx['notes']['composition'] = composition_key(state)
    ctx['notes']['staging'] = staging_point(obs, state, ctx)
    ctx['notes']['rally'] = gather_point(obs, state, ctx)
    update_gas_staffing(obs, state, ctx)
    return result(state, [])


def forward_rally(obs, state, ctx):
    """S4: pressure rally FORWARD_RALLY_SHARE of the way from staging to the enemy natural.

    The enemy natural is a public map fact (nearest expansion to the enemy start), so the rally
    never waits for scouting.
    """
    staging = ctx['notes']['staging']
    goal = enemy_natural(obs, state) or enemy_start(obs)
    return toward(obs, staging, goal, FORWARD_RALLY_SHARE * dist(staging, goal), 0)


def rally_contested(obs, state, ctx, rally):
    """Remembered enemy combat units (seen in the last 10 s) within 20 of the rally whose value
    exceeds half of our ready army strength."""
    now = state['now']
    value = sum(r['w'] for r in state['enemy_units'].values()
                if now - r['seen'] <= 10 and r['t'] not in WORKER_TYPES and dist2(r, rally) <= 400)
    return value > 0.5 * own_army_strength(ctx) and value > 0


def gather_point(obs, state, ctx):
    """Where the main army and reinforcements wait: the forward rally in the pressure stage
    (unless blocked after a rally retreat, contested, or a home threat exists); home staging
    before the first wave and during a hold."""
    if campaign_stage(state) == 'pressure' and not ctx['threat_point'] \
            and state['now'] >= state.get('rally_block_until', 0):
        rally = forward_rally(obs, state, ctx)
        if not rally_contested(obs, state, ctx, rally):
            return rally
    return ctx['notes']['staging']


def staging_point(obs, state, ctx):
    enemy = enemy_start(obs)
    bases = [b for b in ctx['bases'] if b['ready'] and b['resource']] or ctx['bases']
    if not bases:
        return toward(obs, obs['map']['start'], enemy, 6, 0)
    front = min(bases, key=lambda b: (dist2(b, enemy), b['tag']))
    return toward(obs, front, enemy, 8, 0)


# ----------------------------------------------------------------------------- construction

def builder_candidates(ctx, state):
    return [d for d in ready_units(ctx, DRONE) if free(ctx, d) and hp_frac(d) >= 0.5
            and state['roles'].get(str(d['tag'])) in [None, 'miner']]


def pick_builder(ctx, state, loc):
    candidates = builder_candidates(ctx, state)
    carrying_free = [d for d in candidates if not any(o['ability_id'] in RETURN_ABILITIES for o in d['orders'])]
    return nearest(carrying_free or candidates, loc)


def tech_placement(obs, ctx, attempt):
    main = nearest(ctx['towns'], obs['map']['start']) or nearest(ctx['towns_all'], obs['map']['start'])
    if main is None:
        return None
    minerals = mineral_centroid(ctx, main)
    lateral = LATERALS[attempt % len(LATERALS)]
    return toward(obs, main, minerals, -7 - (attempt // len(LATERALS)) * 2, lateral)


def request_structure(obs, state, ctx, out, key, typ, loc, placement, geyser, protected):
    """Issue or continue a construction task. Returns a status string."""
    now = state['now']
    if key in state['builds']:
        rec = state['builds'][key]
        if rec['status'] == 'moving':
            return continue_expansion_trip(obs, state, ctx, out, key, rec, protected)
        if rec['at'] < now:
            # The engine deducts the cost only when the drone places the structure.
            reserve(ctx, key, unit_cost(obs, typ))
        return 'in_flight'
    fail = state['build_fail'].get(key)
    if fail and now < fail['until']:
        return 'backoff'
    if loc is None:
        return 'no_location'
    cost = unit_cost(obs, typ)
    worker = pick_builder(ctx, state, loc)
    if worker is None:
        return 'no_builder'
    attempts = fail['n'] if fail else 0
    if typ == 86 and dist2(worker, loc) > 100:
        if ctx['m'] - (0 if protected else ctx['reserved_m']) + 120 < cost[0] and dist2(worker, loc) < 2500:
            reserve(ctx, key, cost)
            return 'saving'
        if command(ctx, state, out, worker, 'move', pt(obs, loc['x'], loc['y']), True):
            state['builds'][key] = {'type': typ, 'worker': worker['tag'], 'loc': {'x': loc['x'], 'y': loc['y']},
                                    'status': 'moving', 'at': now, 'placement': placement, 'existing': [],
                                    'site': site_key(loc), 'attempt': attempts}
            state['roles'][str(worker['tag'])] = 'builder'
            reserve(ctx, key, cost)
            return 'moving'
        return 'no_builder'
    if not affordable(ctx, cost, protected):
        reserve(ctx, key, cost)
        return 'saving'
    if geyser is not None:
        payload = {'unit_type': typ, 'target': unit_target(geyser)}
    else:
        payload = {'unit_type': typ, 'target': pt(obs, loc['x'], loc['y']), 'placement': placement}
    family = TOWNS if typ == 86 else [typ]
    existing = [u['tag'] for t in family for u in units_of(ctx, t)]
    if emit(ctx, out, worker, 'build', payload):
        spend(ctx, cost)
        state['builds'][key] = {'type': typ, 'worker': worker['tag'], 'loc': {'x': loc['x'], 'y': loc['y']},
                                'status': 'issued', 'at': now, 'placement': placement if geyser is None else 'exact',
                                'existing': existing, 'site': site_key(loc) if typ == 86 else None, 'attempt': attempts}
        state['roles'][str(worker['tag'])] = 'builder'
        return 'issued'
    return 'no_builder'


def continue_expansion_trip(obs, state, ctx, out, key, rec, protected):
    worker = ctx['by_tag'].get(rec['worker'])
    cost = unit_cost(obs, rec['type'])
    if worker is None:
        return 'in_flight'
    loc = rec['loc']
    if dist2(worker, loc) > 16:
        reserve(ctx, key, cost)
        if not worker['orders'] or worker['is_idle']:
            command(ctx, state, out, worker, 'move', pt(obs, loc['x'], loc['y']), True)
        return 'moving'
    if not affordable(ctx, cost, protected):
        reserve(ctx, key, cost)
        return 'saving'
    family = TOWNS if rec['type'] == 86 else [rec['type']]
    if emit(ctx, out, worker, 'build', {'unit_type': rec['type'], 'target': pt(obs, loc['x'], loc['y']), 'placement': 'exact'}):
        spend(ctx, cost)
        rec.update(status='issued', at=state['now'], existing=[u['tag'] for t in family for u in units_of(ctx, t)])
        return 'issued'
    return 'moving'


def free_sites(obs, state, ctx):
    now = state['now']
    sites = []
    for site in ctx['sites']:
        if site['own'] or site['enemy'] or site['key'] in state['site_block']:
            continue
        if dist2(site, obs['map']['start']) < 9 or dist2(site, enemy_start(obs)) < 9:
            continue
        danger = any(now - r['seen'] <= 10 and dist2(r, site) <= 225 and r['t'] in GROUND_ATTACKERS
                     and r['t'] not in WORKER_TYPES for r in state['enemy_units'].values())
        if danger:
            continue
        sites.append(site)
    return sites


def choose_expansion(obs, state, ctx):
    natural = own_natural(obs, state)
    sites = free_sites(obs, state, ctx)
    if not sites:
        return None
    if natural and not any(dist2(t, natural) <= 49 for t in ctx['towns_all']):
        for s in sites:
            if dist2(s, natural) <= 4:
                return s
    towns = ctx['towns_all'] or [obs['map']['start']]
    start = obs['map']['start']
    other = enemy_start(obs)
    return min(sites, key=lambda s: (min(dist(s, t) for t in towns) + 0.3 * dist(s, start) - 0.3 * dist(s, other),
                                     s['x'], s['y']))


def expansion_in_flight(state):
    for key, rec in state['builds'].items():
        if rec['type'] == 86 and key.startswith('expand'):
            return key
    return None


def request_expansion(obs, state, ctx, out, protected):
    key = expansion_in_flight(state)
    if key:
        rec = state['builds'][key]
        return request_structure(obs, state, ctx, out, key, 86, rec['loc'], 'exact', None, protected)
    site = choose_expansion(obs, state, ctx)
    if site is None:
        return 'no_site'
    return request_structure(obs, state, ctx, out, 'expand_' + site['key'], 86, site, 'exact', None, protected)


def request_tech_building(obs, state, ctx, out, key, typ, protected):
    if not prerequisites_met(ctx, typ):
        return 'prerequisite'
    fail = state['build_fail'].get(key)
    attempt = fail['n'] if fail else 0
    loc = tech_placement(obs, ctx, attempt)
    return request_structure(obs, state, ctx, out, key, typ, loc, 'near', None, protected)


def prerequisites_met(ctx, typ):
    required = {89: 86, 97: 89, 91: 100, 90: 89, 94: 100, 92: 100, 98: 89, 99: 89, 88: 86, 93: 101, 96: 89}
    return has_tech(ctx, required.get(typ, 0))


def request_extractor(obs, state, ctx, out, protected):
    towns = sorted(ctx['towns_all'], key=lambda t: (-t['build_progress'], dist2(t, obs['map']['start']), t['tag']))
    taken = units_of(ctx, 88)
    for town in towns:
        if town['build_progress'] < 0.5:
            continue
        for geyser in sorted(within(ctx['geysers'], town, 11), key=lambda g: (dist2(g, town), g['tag'])):
            if any(dist2(e, geyser) <= 2 for e in taken):
                continue
            key = 'gas_' + str(geyser['tag'])
            if key in state['builds']:
                continue
            fail = state['build_fail'].get(key)
            if fail and fail['n'] >= 4:
                continue
            return request_structure(obs, state, ctx, out, key, 88, geyser, 'exact', geyser, protected)
    return 'no_geyser'


def request_static(obs, state, ctx, out, typ, base, index, protected):
    key = ('spine_' if typ == 98 else 'spore_') + str(base['tag']) + '_' + str(index)
    if typ == 98:
        loc = toward(obs, base, enemy_start(obs), 6, LATERALS[index % len(LATERALS)])
    else:
        loc = toward(obs, base, mineral_centroid(ctx, base), 3, LATERALS[index % len(LATERALS)] * 0.5)
    return request_structure(obs, state, ctx, out, key, typ, loc, 'near', None, protected)


def front_base(obs, ctx):
    """The ready resource base nearest the enemy start (the base staging_point stands in front of)."""
    enemy = enemy_start(obs)
    bases = [b for b in ctx['bases'] if b['ready'] and b['resource']]
    if not bases:
        return None
    return min(bases, key=lambda b: (dist2(b, enemy), b['tag']))


def consolidate_economy_ready(obs, state):
    """C4/C5: extra Queens and further Spines wait until CONSOLIDATE_ECO_DRONES drones are counted
    or CONSOLIDATE_ECO_AT (the AI push came at 9:02-9:28), so the first consolidate minute buys
    drones instead of ~1000 minerals of Queens and Spines (420 s fixture of seed 2)."""
    return drone_count(obs, state) >= CONSOLIDATE_ECO_DRONES or state['now'] >= CONSOLIDATE_ECO_AT


def consolidate_front_spines(obs, state, ctx):
    """C5: front-base spines while consolidating before CONSOLIDATE_SPINES_UNTIL.

    The AI's first big push hit the front (in-line third) base at 9:02-9:28 in all four parent
    losses; spines add 300 HP and 25 (+5 armored) damage on creep next to Queens and the army.
    1 Spine at once; 2 once the economy is ready (36 drones or 8:00); 3 at
    CONSOLIDATE_FRONT_SPINE_DRONES drones.
    """
    if campaign_stage(state) != 'consolidate' or state['now'] >= CONSOLIDATE_SPINES_UNTIL:
        return 0
    drones = drone_count(obs, state)
    if drones < 24 or not consolidate_economy_ready(obs, state):
        return 1
    if drones >= CONSOLIDATE_FRONT_SPINE_DRONES:
        return CONSOLIDATE_FRONT_SPINES_LATE
    return CONSOLIDATE_FRONT_SPINES


def consolidate_natural_spines(obs, state):
    """C5: one Spine at the natural (when it is not the front base) in a rule-based consolidate,
    once the economy is ready."""
    c = state['campaign']
    if c['stage'] != 'consolidate' or c['consolidate_until'] is not None:
        return 0
    if state['now'] >= CONSOLIDATE_SPINES_UNTIL or not consolidate_economy_ready(obs, state):
        return 0
    return 1


def static_wanted(obs, state, ctx):
    """[(type, base, wanted)] for spines and spores."""
    wanted = []
    flags = state['flags']
    natural = own_natural(obs, state)
    front = front_base(obs, ctx)
    for b in ctx['bases']:
        if not b['ready']:
            continue
        spines = 0
        spores = 0
        if flags['aggression_at'] is not None and state['now'] < 300 and natural and dist2(b, natural) <= 49 \
                and not launched(state):
            spines = 2 if sum(1 for r in state['enemy_units'].values() if r['t'] == 110) >= 6 else 1
        if b['threat'] > 0 and b['threat'] > b['defense'] and state['now'] < 600 and b['resource']:
            spines = max(spines, 1)
        if obs['minerals'] > 1500 and obs['supply_used'] >= 185 and b['resource']:
            spines = max(spines, 2)
        if b['ideal'] >= 8 and (flags['air'] or flags['lurker']):
            spores = 2 if flags['mutas'] >= 8 else 1
        if front is not None and b['tag'] == front['tag']:
            spines = max(spines, consolidate_front_spines(obs, state, ctx))
        elif natural and dist2(b, natural) <= 49 and b['resource']:
            spines = max(spines, consolidate_natural_spines(obs, state))
        wanted.append([98, b, spines])
        wanted.append([99, b, spores])
    return wanted


def manage_static_defense(obs, state, ctx, out):
    for typ, base, want in static_wanted(obs, state, ctx):
        if want <= 0:
            continue
        have = len(within(units_of(ctx, typ), base, 13))
        flying = sum(1 for k, r in state['builds'].items() if r['type'] == typ and k.split('_')[1] == str(base['tag']))
        if have + flying >= want:
            continue
        urgent = base['threat'] > 0 or (typ == 99 and state['flags']['mutas'] > 0)
        request_static(obs, state, ctx, out, typ, base, have + flying, urgent)


def cancel_dying_structures(obs, state, ctx, out):
    for u in obs['own_units']:
        if not u['is_structure'] or u['build_progress'] >= 1 or u['unit_type'] in [87, 137, 138]:
            continue
        key = str(u['tag'])
        previous = state['unit_hp'].get(key, u['health'])
        state['unit_hp'][key] = u['health']
        if u['health'] >= previous or hp_frac(u) >= 0.25:
            continue
        enemies = [e for e in obs['enemy_units'] if threat_to_ground(e) and dist2(e, u) <= 100]
        defenders = [d for d in grid_query(ctx['grid'], u, 10) if d['unit_type'] in MOBILE or d['unit_type'] == QUEEN]
        if enemies and sum(weight(d) for d in defenders) < sum(weight(e) for e in enemies):
            cast(ctx, out, u, CANCEL_BUILD, None)


# ----------------------------------------------------------------------------- macro production

def idle_townhalls(ctx):
    return [t for t in ctx['towns'] if not t['orders'] and free(ctx, t)]


def supply_margin(obs, state):
    """Free supply (including pending overlords) to keep ahead of production (calibration).

    Overlord at 9/12 (8-drone start), 4 below 30 used; 8 while Roaches (2 supply each, ~0.35
    supply/s from 2-3 injected hatcheries) are produced; 12 and 16 later. An overlord takes 18 s.
    """
    used = obs['supply_used']
    if obs['supply_cap'] <= 12:
        return 4
    if used < 26:
        return 4
    if used < 60:
        return 8
    if used < 120:
        return 12
    return 16


def manage_supply(obs, state, ctx, out):
    used = obs['supply_used']
    if obs['supply_cap'] >= 200:
        return
    margin = supply_margin(obs, state)
    pending = eggs_for(obs, ctx, OVERLORD) + recent_count(state, OVERLORD)
    prospective = obs['supply_left'] + 8 * pending
    if obs['supply_cap'] + 8 * pending >= 200 + 8:
        return
    needed = 0
    if prospective < margin:
        needed = int((margin - prospective + 7) / 8)
    if used < 20 and drone_count(obs, state) < 9 and obs['supply_left'] >= 2:
        needed = 0
    for packet in range(min(3, needed)):
        larva = [l for l in units_of(ctx, LARVA) if free(ctx, l)]
        if not larva:
            break
        if not train(obs, state, ctx, out, larva[0], OVERLORD, True):
            reserve(ctx, 'overlord', [100, 0, 0])
            break


def manage_queens(obs, state, ctx, out):
    if not has_tech(ctx, 89):
        return
    target = ctx['notes']['queen_target']
    have = count_of(obs, state, QUEEN)
    if have >= target:
        return
    homes = idle_townhalls(ctx)
    covered = list(state['queen_home'].values())
    homes.sort(key=lambda t: (t['tag'] in covered, t['tag']))
    for town in homes:
        if have >= target:
            break
        protected = have < len(ctx['towns'])
        if train(obs, state, ctx, out, town, QUEEN, protected):
            have += 1
        else:
            if protected:
                reserve(ctx, 'queen', unit_cost(obs, QUEEN))
            break


def structure_plan(obs, state, ctx):
    """Ordered structure requests: S1 opening, S6 tech after the first wave, retained late rules.

    Opening (8-drone start): natural Hatchery at NATURAL_AT_DRONES (or 75 s), Extractor once it
    is placed, Pool at POOL_AT_DRONES after the natural (or POOL_FALLBACK_AT / early Zerglings),
    Roach Warren at Pool completion. Third base after the first wave (or 5:00) with 26 drones.
    """
    now = state['now']
    drones = drone_count(obs, state)
    towns = count_of(obs, state, 86)
    hold = aggression_hold(state, ctx)
    phase = state['phase']
    flags = state['flags']
    plan = []
    resource_towns = len(ctx['resource_bases']) + (1 if expansion_in_flight(state) else 0)
    placed = len(ctx['towns_all'])
    expand = False
    if towns < 2 and (drones >= NATURAL_AT_DRONES or now >= 75):
        expand = True
    early_lings = any(r['t'] == 105 and now - r['seen'] < 30 and dist2(r, obs['map']['start']) < 3600
                      for r in state['enemy_units'].values())
    if not count_of(obs, state, 89) and ((placed >= 2 and drones >= POOL_AT_DRONES) or now >= POOL_FALLBACK_AT
                                          or early_lings):
        plan.append(['pool', 89])
    live_gas = extractor_count(obs, state, ctx)
    if live_gas < ctx['notes']['gas_target'] and (placed >= 2 or now >= 70):
        plan.append(['gas', 88])
    if has_tech(ctx, 89) and not count_of(obs, state, 97) and \
            (drones >= WARREN_AT_DRONES or flags['aggression_at'] is not None or now >= 150):
        plan.append(['warren', 97])
    if towns == 2 and resource_towns < 3 and drones >= 26 and third_base_due(state) \
            and not hold and not ctx['threat_point'] and has_tech(ctx, 89):
        expand = True
    if expand:
        plan.insert(0, ['expand', 86])
    if lair_due(obs, state, ctx, drones, hold):
        plan.append(['lair', 100])
    if count_of(obs, state, 90) < 1 and drones >= 28 and count_of(obs, state, 100) and not hold:
        plan.append(['evo1', 90])
    if has_tech(ctx, 100) and not count_of(obs, state, 91) and (drones >= 34 or flags['air'] or now >= 420):
        plan.append(['den', 91])
    if count_of(obs, state, 90) < 2 and drones >= 44 and (count_of(obs, state, 91) or now >= 600):
        plan.append(['evo2', 90])
    if resource_towns < 4 and drones >= 46 and towns >= 3 and not ctx['threat_point'] and not expand:
        plan.append(['expand', 86])
        expand = True
    if has_tech(ctx, 100) and not count_of(obs, state, 94) and drones >= 55 and len(ctx['mining_bases']) >= 3 \
            and now >= 600:
        plan.append(['pit', 94])
    if has_tech(ctx, 94) and not count_of(obs, state, 101) and has_tech(ctx, 100):
        plan.append(['hive', 101])
    if has_tech(ctx, 100) and (flags['brood'] or flags['mutas'] >= 8) and not count_of(obs, state, 92):
        plan.append(['spire', 92])
    # gen3: every geyser at our bases is taken or dry while live extractors are short.
    gas_short = live_gas < ctx['notes']['gas_target'] and free_geyser_count(obs, ctx) == 0
    ctx['notes']['gas_short'] = gas_short
    if late_expansion_due(obs, state, ctx, resource_towns, phase, expand, gas_short):
        plan.append(['expand', 86])
        expand = True
    if not expand and expansion_in_flight(state):
        plan.append(['expand', 86])
    return plan


def open_mineral_slots(ctx):
    """Unfilled mineral harvester slots on ready mining bases (ideal - assigned, never negative)."""
    return sum(max(0, b['ideal'] - b['assigned']) for b in ctx['mining_bases'])


def late_expansion_due(obs, state, ctx, resource_towns, phase, expand, gas_short):
    """Late/end-game expansion with saturation guards (gen4 C6).

    Replacement and bank reasons are retained from the parent/gen3 rule, but a base that is
    still building now counts, and open mineral slots mean drones, not hatcheries, are missing.
    Evidence: gen3 game 06 had 9 townhalls with 118-130 ideal slots but 32-43 drones and
    91-141 idle larvae (780-1500 s); game 05 started 12 hatcheries. The reason is noted in ctx.
    """
    notes = ctx['notes']
    if resource_towns < 4 or resource_towns >= 9 or phase not in ['late_game', 'end_game']:
        return False
    if ctx['threat_point'] or expand:
        return False
    if obs['minerals'] > LATE_EXPAND_RICH_MINERALS:
        notes['late_expand_reason'] = 'bank'
        return True
    building = [b for b in ctx['bases'] if b['resource'] and not b['ready']]
    if building:
        notes['late_expand_reason'] = 'wait_building'
        return False
    open_slots = open_mineral_slots(ctx)
    notes['open_mineral_slots'] = open_slots
    if open_slots > LATE_EXPAND_MAX_OPEN_SLOTS:
        notes['late_expand_reason'] = 'wait_drones'
        return False
    depleting = [b for b in ctx['bases'] if b['ready'] and b['resource'] and b['ideal'] <= 8]
    if depleting:
        notes['late_expand_reason'] = 'depleting'
        return True
    if len(ctx['mining_bases']) < 4:
        notes['late_expand_reason'] = 'replacement'
        return True
    if gas_short:
        notes['late_expand_reason'] = 'gas_short'
        return True
    return False


def third_base_due(state):
    """S2/S6: the third base waits THIRD_BASE_AFTER_LAUNCH seconds after the first wave so its
    300 minerals do not stall the first reinforcements; at once in consolidate (C4); from 6:00
    regardless."""
    c = state['campaign']
    if c['stage'] == 'consolidate' or state['now'] >= THIRD_BASE_LATEST_AT:
        return True
    return c['launched_at'] is not None and state['now'] - c['launched_at'] >= THIRD_BASE_AFTER_LAUNCH


def lair_due(obs, state, ctx, drones, hold):
    """S6: Lair once the first wave has launched (or from 5:00) with the Warren and 26 drones.

    Before the wave every gas goes into Roaches and the two pre-launch Ravagers; the Lair then
    unlocks Glial (Roach speed for sustained pressure), overseers against Lurkers and the Den.
    """
    if not has_tech(ctx, 97) or count_of(obs, state, 100) or hold or drones < 26:
        return False
    return launched(state) or state['now'] >= 300


def macro_hatch_due(obs, state, ctx):
    if len(ctx['towns']) < 2 or obs['supply_used'] >= 190:
        return False
    starving = obs['minerals'] > 800 and not units_of(ctx, LARVA)
    if starving:
        if state['starve_since'] is None:
            state['starve_since'] = state['now']
    else:
        state['starve_since'] = None
    macro = sum(1 for t in ctx['towns_all'] if not any(dist2(t, s) <= 49 for s in obs['map']['expansions']))
    return (state['starve_since'] is not None and state['now'] - state['starve_since'] >= 20
            and macro < 2 and state['now'] - state['macro_hatch_at'] >= 60)


def execute_structures(obs, state, ctx, out):
    plan = structure_plan(obs, state, ctx)
    ctx['notes']['structure_plan'] = [p[0] for p in plan]
    reserved_one = False
    for name, typ in plan:
        protected = not reserved_one
        if name == 'expand':
            status = request_expansion(obs, state, ctx, out, protected)
        elif name == 'gas':
            status = request_extractor(obs, state, ctx, out, protected)
        elif typ in [100, 101]:
            status = morph_townhall(obs, state, ctx, out, typ, protected)
        else:
            status = request_tech_building(obs, state, ctx, out, name, typ, protected)
        ctx['notes']['build_' + name] = status
        if status in ['saving', 'moving']:
            reserved_one = True
    if macro_hatch_due(obs, state, ctx):
        loc = tech_placement(obs, ctx, 3)
        key = 'macro_' + str(int(state['now'] // 60))
        if request_structure(obs, state, ctx, out, key, 86, loc, 'near', None, False) == 'issued':
            state['macro_hatch_at'] = state['now']


def morph_townhall(obs, state, ctx, out, typ, protected):
    source = 86 if typ == 100 else 100
    candidates = [t for t in ready_units(ctx, source) if not t['orders'] and free(ctx, t)]
    if typ == 101 and not has_tech(ctx, 94):
        return 'prerequisite'
    if not candidates:
        return 'no_producer'
    candidates.sort(key=lambda t: (dist2(t, obs['map']['start']), t['tag']))
    if train(obs, state, ctx, out, candidates[0], typ, protected):
        return 'issued'
    reserve(ctx, 'morph_' + str(typ), unit_cost(obs, typ))
    return 'saving'


def research_ready(obs, state, ctx, row):
    upgrade, producers, ability, minerals, gas, prior, needed, min_drones = row
    if upgrade in obs['upgrades'] or str(upgrade) in state['recent_research']:
        return None
    if prior and prior not in obs['upgrades']:
        return None
    if needed and not has_tech(ctx, needed):
        return None
    if ctx['order_counts'].get(ability, 0) > 0:
        return None
    waived = upgrade in COMBAT_UPGRADES and state['now'] >= UPGRADE_DRONE_WAIVER_AT
    if drone_count(obs, state) < min_drones and not waived:
        return None
    if upgrade == METABOLIC_BOOST and (state['now'] < 600 or (count_of(obs, state, 105) < 8 and state['now'] < 900)):
        # Never before 10:00: Roach/Ravager pressure keeps its gas.
        return None
    if upgrade == GLIAL and count_of(obs, state, 110) + count_of(obs, state, 688) < 6:
        # S6: Roach speed once a real Roach force exists (first research at the Lair).
        return None
    if upgrade in [134, 135] and count_of(obs, state, 107) < 4:
        return None
    actors = [u for t in producers for u in ready_units(ctx, t) if not u['orders'] and free(ctx, u)]
    if upgrade == 62:
        actors = [u for u in actors if len(ctx['towns']) >= 3]
    return actors[0] if actors else None


def research_blocked(state, ctx):
    """Research pauses only for an observed danger, not for the time-based army floor.

    An unfavourable home fight always pauses it. Before the first wave the remembered enemy
    strength (threat_need, 1.25x enemy value minus ours) pauses it too; after the wave Glial and
    +1 proceed while the army presses (parent: 0-3 upgrades by 10:00 vs the AI's 8-10).
    """
    if ctx['notes'].get('home_unfavorable'):
        return True
    if launched(state) or state['now'] >= 540:
        return False
    return ctx['notes'].get('threat_need', 0) > 8


def manage_research(obs, state, ctx, out):
    if research_blocked(state, ctx):
        ctx['notes']['research'] = 'blocked'
        return
    for row in UPGRADES:
        actor = research_ready(obs, state, ctx, row)
        if actor is None:
            continue
        cost = [row[3], row[4], 0]
        if not affordable(ctx, cost, False):
            if row[0] in [2, 59, 56, 60, 57]:
                reserve(ctx, 'upgrade_' + str(row[0]), [0, cost[1], 0])
            continue
        if emit(ctx, out, actor, 'research', {'upgrade_id': row[0]}):
            spend(ctx, cost)
            state['recent_research'][str(row[0])] = state['now']


def ravager_goal(obs, state, ctx):
    """S3: two Ravagers before the first wave once 8 Roaches are ready; afterwards about
    RAVAGER_SHARE of the Roach+Ravager count (bile against Queens, spines, Lurkers), capped."""
    if not has_tech(ctx, 97):
        return 0
    roaches = len(ready_units(ctx, 110))
    ravagers = count_of(obs, state, 688)
    if not launched(state):
        return PRE_LAUNCH_RAVAGERS if roaches >= 8 else 0
    share = RAVAGER_SHARE[ctx['notes']['composition']]
    return min(RAVAGER_CAP, int(share * (roaches + ravagers) + 0.5))


def manage_ravager_morphs(obs, state, ctx, out):
    """Morph one healthy Roach per tick, away from enemies, nearest the army's gather point."""
    desired = ravager_goal(obs, state, ctx)
    ctx['notes']['ravager_goal'] = desired
    if count_of(obs, state, 688) >= desired:
        return False
    rally = ctx['notes']['rally']
    safe = [r for r in ready_units(ctx, 110) if hp_frac(r) >= 0.8 and free(ctx, r)
            and not any(dist2(e, r) <= 100 for e in obs['enemy_units'] if threat_to_ground(e))
            and state['roles'].get(str(r['tag'])) not in ['scout', 'raid']]
    safe.sort(key=lambda r: (dist2(r, rally), r['tag']))
    if safe:
        return train(obs, state, ctx, out, safe[0], 688, False)
    return False


def manage_overseers(obs, state, ctx, out):
    """Detection with the army after the Lair: 1 Overseer at 16 army supply, 2 against Lurkers,
    at 80 army supply or late (retained from the parent)."""
    if not has_tech(ctx, 100):
        return False
    want = 1 if ctx['notes']['army_supply'] >= 16 else 0
    if state['flags']['lurker'] or ctx['notes']['army_supply'] >= 80:
        want = 2
    if state['phase'] in ['late_game', 'end_game']:
        want = max(want, 2)
    if count_of(obs, state, 129) >= want:
        return False
    staging = ctx['notes']['staging']
    overlords = [o for o in ready_units(ctx, OVERLORD) if free(ctx, o) and hp_frac(o) > 0.8
                 and state['ovi_posts'].get(str(o['tag'])) not in ['enemy_natural', 'enemy_watch']]
    overlords.sort(key=lambda o: (dist2(o, staging), o['tag']))
    if overlords:
        return train(obs, state, ctx, out, overlords[0], 129, False)
    return False


def manage_morphs(obs, state, ctx, out):
    manage_ravager_morphs(obs, state, ctx, out)
    manage_overseers(obs, state, ctx, out)


def choose_army_unit(obs, state, ctx):
    comp = ctx['notes']['composition']
    shares = COMPOSITIONS[comp]
    options = []
    if has_tech(ctx, 97):
        options.append(110)
    if has_tech(ctx, 91):
        options.append(107)
    corruptor_goal = 0
    if has_tech(ctx, 92) and (state['flags']['brood'] or state['flags']['mutas'] >= 8):
        corruptor_goal = max(8, 2 * state['flags']['broods'])
    if corruptor_goal and count_of(obs, state, 112) < corruptor_goal:
        return 112
    if not options:
        if has_tech(ctx, 89):
            if count_of(obs, state, 97) and ctx['notes'].get('threat_need', 0) <= 0:
                # S3: the Warren is building and nothing threatens us; minerals wait for Roaches.
                return None
            return 105
        return None
    if len(options) == 1:
        return options[0]
    total = max(10, ctx['notes']['army_supply']) + 8
    best = None
    best_gap = None
    for typ in options:
        share = shares.get(typ, 0)
        if share <= 0:
            continue
        current = count_of(obs, state, typ) * 2
        if typ == 110:
            current += count_of(obs, state, 688) * 2
        gap = (share * total - current) / share
        if best is None or gap > best_gap:
            best = typ
            best_gap = gap
    return best if best is not None else options[0]


def scout_lings_needed(obs, state, ctx):
    """Zerglings to request this tick: up to 6 against early Zergling pressure (3+ remembered
    near our start before 4:00 while fewer than 4 Roaches are ready), else a 2-Zergling scout
    pair whenever no scout is alive (until 15:00)."""
    lings = count_of(obs, state, 105)
    if not has_tech(ctx, 89):
        return 0
    near_lings = sum(1 for r in state['enemy_units'].values() if r['t'] in [105, 9] and dist2(r, obs['map']['start']) < 2500)
    early_threat = state['now'] < 240 and near_lings >= 3
    if early_threat and lings < 6 and len(ready_units(ctx, 110)) < 4:
        return 6 - lings
    if lings < 2 and state['ling_scout'] is None and state['now'] >= state['scout_after'] and state['now'] < 900:
        return 2
    return 0


def mineral_dump_ok(obs, state, ctx, unit, emergency):
    """Zerglings as a gas-free sink when the gas unit cannot be afforded but minerals are banked.

    gen2 game 06 / self-play sp03: 1800-4557 minerals with 9-53 gas from 20:00 while supply
    sat at 111-179/200. A Zergling pair (50 minerals, 1 supply) turns that bank into army.
    """
    if unit is None or unit == 105 or not has_tech(ctx, 89) or state['now'] < 360:
        return False
    if obs['supply_used'] >= 190 or ctx['supply'] < 1:
        return False
    gas_free = ctx['g'] - ctx['reserved_g']
    if gas_free >= unit_cost(obs, unit)[1] and obs['vespene'] >= MINERAL_DUMP_GAS:
        return False
    minerals_free = ctx['m'] - (0 if emergency else ctx['reserved_m'])
    return minerals_free >= (MINERAL_DUMP_EMERGENCY_MINERALS if emergency else MINERAL_DUMP_MINERALS)


def gas_blocked_surplus(obs, ctx, unit):
    """The army unit waits only for gas while minerals for it (plus a Drone) are already free.

    Saving minerals cannot speed up a gas-limited unit, so such larvae may become Drones
    (still bounded by the drone target) instead of idling. Minerals for one army unit stay.
    """
    cost = unit_cost(obs, unit)
    gas_short = cost[1] > 0 and ctx['g'] - ctx['reserved_g'] < cost[1]
    return gas_short and ctx['m'] - ctx['reserved_m'] >= cost[0] + 50


def economy_recovery_due(obs, state, ctx, drones, target):
    """Rebuild drones between fights when the economy has collapsed (gen4 C7).

    Evidence: gen3 games 05/06 kept 18-46 drones from 10:00 while the AI reached 68-75
    workers and 90-140 of our larvae idled; every larva went to army because remembered enemy
    strength exceeded ours. Only from DRONE_RECOVERY_AT, only while the army is gathering or
    retreating (never during a push or a home fight), below DRONE_RECOVERY_SHARE of the target.
    """
    if state['now'] < DRONE_RECOVERY_AT or state['phase'] not in ['late_game', 'end_game']:
        return False
    if state['army_mode'] not in ['gather', 'retreat']:
        return False
    if ctx['threat_point'] or ctx['notes'].get('home_unfavorable') or aggression_hold(state, ctx):
        return False
    if obs['supply_used'] >= 190:
        return False
    due = drones < DRONE_RECOVERY_SHARE * target
    if due:
        ctx['notes']['drone_recovery'] = True
    return due


def build_up_army_first(obs, state, ctx, drones):
    """S3: from Warren completion until the first wave every larva goes to Roaches first.

    Drones are made only when the Roach is gas-blocked with minerals spare (gas_blocked_surplus)
    and below the cap. Below BUILD_UP_DRONES (until BUILD_UP_FORCE_AT) drones still come first.
    """
    return has_tech(ctx, 97) and not launched(state) and \
        (drones >= BUILD_UP_DRONES or (state['now'] >= BUILD_UP_FORCE_AT and drones >= 18))


def consolidate_drone_first(obs, state, ctx, emergency):
    """C4: while consolidating, Drones take every larva until CONSOLIDATE_DRONE_FIRST drones.

    Only while the army (with eggs) keeps CONSOLIDATE_MIN_ARMY supply, no home threat or
    emergency exists, and enemies remembered near our townhalls (x1.25) do not exceed our
    defence. An enemy army at its own bases does not stop droning (seeds 0/2/5/6: 60 s memory of
    the AI army kept larvae on army while drones sat at 21-28).
    """
    if campaign_stage(state) != 'consolidate' or emergency or ctx['threat_point']:
        return False
    notes = ctx['notes']
    if notes.get('army_supply_eggs', 0) < CONSOLIDATE_MIN_ARMY:
        return False
    return notes.get('near_threat_need', 0) <= 0


def manage_larva(obs, state, ctx, out):
    larvae = [l for l in units_of(ctx, LARVA) if free(ctx, l)]
    if not larvae:
        return
    need = ctx['notes']['army_need']
    target = ctx['notes']['drone_target']
    drones = drone_count(obs, state)
    emergency = ctx['notes'].get('home_unfavorable') and state['now'] > 150
    lings = scout_lings_needed(obs, state, ctx)
    threat_need = ctx['notes'].get('threat_need', 0)
    recovery = economy_recovery_due(obs, state, ctx, drones, target)
    build_up = build_up_army_first(obs, state, ctx, drones)
    ctx['notes']['build_up_army_first'] = build_up
    drone_first = consolidate_drone_first(obs, state, ctx, emergency)
    ctx['notes']['consolidate_drone_first'] = drone_first
    for larva in larvae:
        if obs['supply_used'] >= 198:
            break
        if lings > 0:
            if train(obs, state, ctx, out, larva, 105, False):
                lings -= 2
                continue
        if drone_first and drones < min(target, CONSOLIDATE_DRONE_FIRST):
            if train(obs, state, ctx, out, larva, DRONE, False):
                drones += 1
                continue
            # Wait for 50 minerals instead of spending this larva on army.
            break
        unit = choose_army_unit(obs, state, ctx)
        army_first = unit is not None and (need > 0 or emergency or build_up)
        alternating = False
        if army_first and not emergency and not build_up and drones < target and not aggression_hold(state, ctx):
            if recovery or threat_need <= 0:
                # Floor-only need (or drone recovery): army and drones take turns. The turn is one
                # scalar kept across ticks and flips only when a unit is actually trained, so a
                # mineral trickle cannot starve either side (simulation: drones stuck at 25-28
                # with 13-26 idle larvae when an unaffordable floor unit blocked every drone).
                alternating = True
                army_first = state['larva_turn'] == 0
        if drones >= target and unit is not None and unit != 105:
            army_first = True
        if army_first:
            if train(obs, state, ctx, out, larva, unit, emergency):
                need -= 2
                if alternating:
                    state['larva_turn'] = 1
                continue
            if mineral_dump_ok(obs, state, ctx, unit, emergency) and train(obs, state, ctx, out, larva, 105, emergency):
                need -= 1
                ctx['notes']['mineral_dump'] = ctx['notes'].get('mineral_dump', 0) + 1
                continue
            gas_blocked = gas_blocked_surplus(obs, ctx, unit)
            if emergency or (build_up and not gas_blocked) or alternating or (need > 6 and not gas_blocked):
                break
        if drones < target:
            if train(obs, state, ctx, out, larva, DRONE, False):
                drones += 1
                if alternating or state['larva_turn'] == 1:
                    state['larva_turn'] = 0
                continue
            break
        if unit is not None and unit != 105 and train(obs, state, ctx, out, larva, unit, False):
            continue
        if mineral_dump_ok(obs, state, ctx, unit, False) and train(obs, state, ctx, out, larva, 105, False):
            ctx['notes']['mineral_dump'] = ctx['notes'].get('mineral_dump', 0) + 1
            continue
        break


def reserve_in_flight_builds(obs, state, ctx):
    """A drone walking to place a structure has not been charged yet: hold its cost every tick."""
    for key, rec in state['builds'].items():
        if rec['status'] in ['moving', 'ordered'] or (rec['status'] == 'issued' and rec['at'] < state['now']):
            reserve(ctx, key, unit_cost(obs, rec['type']))


def macro_actions(obs, state):
    ctx = obs['ctx']
    out = []
    reserve_in_flight_builds(obs, state, ctx)
    manage_supply(obs, state, ctx, out)
    cancel_dying_structures(obs, state, ctx, out)
    emergency = ctx['notes'].get('home_unfavorable') and state['now'] > 150
    if emergency:
        manage_larva(obs, state, ctx, out)
    manage_queens(obs, state, ctx, out)
    execute_structures(obs, state, ctx, out)
    manage_static_defense(obs, state, ctx, out)
    manage_morphs(obs, state, ctx, out)
    manage_research(obs, state, ctx, out)
    manage_larva(obs, state, ctx, out)
    return result(state, out)


# ----------------------------------------------------------------------------- workers

def worker_target_tag(worker):
    for o in worker['orders'][:1]:
        if o['ability_id'] in GATHER_ABILITIES and o.get('target') and o['target'].get('kind') == 'unit':
            return o['target']['tag']
    return None


def base_for_resource(ctx, resource):
    best = None
    for b in ctx['bases']:
        if b['ready'] and dist2(b, resource) <= 144:
            if best is None or dist2(b, resource) < dist2(best, resource):
                best = b
    return best


def base_safe(state, ctx, base):
    if str(base['tag']) in state['evac']:
        return False
    return base['threat'] <= max(2.0, 0.9 * base['defense'])


def mineral_choice(ctx, base, loads):
    patches = within(ctx['minerals'], base, 11)
    if not patches:
        return None
    return min(patches, key=lambda p: (loads.get(p['tag'], 0), dist2(p, base), p['tag']))


def manage_evacuation(obs, state, ctx, out):
    for b in ctx['bases']:
        key = str(b['tag'])
        dangerous = b['threat'] > max(3.0, 1.2 * b['defense'])
        if dangerous:
            state['evac'][key] = state['now']
        elif key in state['evac'] and state['now'] - state['evac'][key] > 8:
            state['evac'].pop(key)


def worker_defense(obs, state, ctx, out):
    """Pull drones only against small early ling/worker pressure when no army is near."""
    if state['now'] > 360:
        return []
    pulled = []
    for b in ctx['bases']:
        if not b['ready']:
            continue
        enemies = [e for e in obs['enemy_units'] if dist2(e, b) <= 100 and e['unit_type'] in [105, 104]
                   and not e['is_flying']]
        lings = [e for e in enemies if e['unit_type'] == 105]
        if not lings or len(lings) > 8:
            continue
        army = [u for u in grid_query(ctx['grid'], b, 12) if u['unit_type'] in MOBILE or u['unit_type'] in [QUEEN, 98]]
        if sum(weight(u) for u in army) >= sum(weight(e) for e in lings):
            continue
        drones = sorted([d for d in within(units_of(ctx, DRONE), b, 10) if free(ctx, d) and hp_frac(d) > 0.4
                         and state['roles'].get(str(d['tag'])) in [None, 'miner']],
                        key=lambda d: (-d['health'], d['tag']))
        for d in drones[:3 * len(lings)]:
            victim = nearest(lings, d)
            if command(ctx, state, out, d, 'attack', unit_target(victim), True):
                pulled.append(d['tag'])
    return pulled


def worker_actions(obs, state):
    ctx = obs['ctx']
    out = []
    manage_evacuation(obs, state, ctx, out)
    worker_defense(obs, state, ctx, out)
    drones = [d for d in ready_units(ctx, DRONE) if free(ctx, d) and state['roles'].get(str(d['tag'])) in [None, 'miner']]
    extractors = [g for g in ready_units(ctx, 88) if g['vespene_contents'] > 0]
    safe_bases = [b for b in ctx['bases'] if b['ready'] and b['ideal'] > 0 and base_safe(state, ctx, b)]
    loads = {}
    for d in units_of(ctx, DRONE):
        tag = worker_target_tag(d)
        if tag is not None:
            loads[tag] = loads.get(tag, 0) + 1
    mineral_tags = {}
    for m in ctx['minerals']:
        mineral_tags[m['tag']] = m
    gas_tags = {}
    for g in extractors:
        gas_tags[g['tag']] = g
    deficits = {}
    for b in safe_bases:
        deficits[b['tag']] = b['ideal'] - b['assigned']
    moved = 0
    # 1. evacuate drones from unsafe bases
    for d in drones:
        tag = worker_target_tag(d)
        resource = mineral_tags.get(tag) or gas_tags.get(tag)
        home = base_for_resource(ctx, resource) if resource else nearest([b for b in ctx['bases'] if b['ready']], d)
        if home is not None and not base_safe(state, ctx, home) and dist2(d, home) <= 225:
            refuge = nearest([b for b in safe_bases if b['tag'] != home['tag']], d)
            if refuge:
                patch = mineral_choice(ctx, refuge, loads)
                if patch and command(ctx, state, out, d, 'gather', unit_target(patch), True):
                    loads[patch['tag']] = loads.get(patch['tag'], 0) + 1
            else:
                retreat = toward(obs, home, ctx['threat_point'] or home, -8, 0)
                command(ctx, state, out, d, 'move', retreat, False)
    # 2. gas staffing
    gas_moves = 0
    per = state['gas_per']
    now = state['now']
    state['gas_sent'] = {k: v for k, v in state['gas_sent'].items() if now - v < 4 and int(k) in gas_tags}
    for g in extractors:
        home = base_for_resource(ctx, g)
        if home is None or not base_safe(state, ctx, home) or str(g['tag']) in state['gas_sent']:
            continue
        assigned = max(g['assigned_harvesters'], loads.get(g['tag'], 0))
        if assigned < per and gas_moves < 2:
            pool = [d for d in drones if free(ctx, d) and dist2(d, g) <= 400 and worker_target_tag(d) not in gas_tags
                    and not any(o['ability_id'] in RETURN_ABILITIES for o in d['orders'])]
            pick = nearest(pool, g)
            if pick and command(ctx, state, out, pick, 'gather', unit_target(g), False):
                gas_moves += 1
                state['gas_sent'][str(g['tag'])] = now
        elif assigned > per and gas_moves < 2:
            onboard = [d for d in drones if free(ctx, d) and worker_target_tag(d) == g['tag']]
            patch = mineral_choice(ctx, home, loads)
            if onboard and patch and command(ctx, state, out, onboard[0], 'gather', unit_target(patch), False):
                gas_moves += 1
                state['gas_sent'][str(g['tag'])] = now
    # 3. idle and oversaturated drones
    transfers_open = now - state.get('transfer_at', -99) >= 2
    for d in drones:
        if not free(ctx, d):
            continue
        tag = worker_target_tag(d)
        returning = any(o['ability_id'] in RETURN_ABILITIES for o in d['orders'])
        if tag is not None or returning:
            if tag in mineral_tags and moved < 4 and not returning and transfers_open:
                home = base_for_resource(ctx, mineral_tags[tag])
                if home and home['tag'] in deficits and deficits[home['tag']] < -1:
                    target_base = max(safe_bases, key=lambda b: (deficits.get(b['tag'], 0), -b['tag']))
                    if deficits.get(target_base['tag'], 0) > 1 and target_base['tag'] != home['tag']:
                        patch = mineral_choice(ctx, target_base, loads)
                        if patch and command(ctx, state, out, d, 'gather', unit_target(patch), False):
                            deficits[home['tag']] += 1
                            deficits[target_base['tag']] -= 1
                            loads[patch['tag']] = loads.get(patch['tag'], 0) + 1
                            moved += 1
                            state['transfer_at'] = now
            continue
        if d['orders'] and not d['is_idle']:
            continue
        candidates = [b for b in safe_bases if deficits.get(b['tag'], 0) > 0] or safe_bases
        if not candidates:
            continue
        base = min(candidates, key=lambda b: (dist2(b, d), b['tag']))
        patch = mineral_choice(ctx, base, loads)
        if patch is None:
            continue
        if command(ctx, state, out, d, 'gather', unit_target(patch), False):
            loads[patch['tag']] = loads.get(patch['tag'], 0) + 1
            deficits[base['tag']] = deficits.get(base['tag'], 0) - 1
    return result(state, out)


# ----------------------------------------------------------------------------- queens

def assign_queens(obs, state, ctx):
    queens = ready_units(ctx, QUEEN)
    homes = state['queen_home']
    taken = {}
    for q in queens:
        key = str(q['tag'])
        base = homes.get(key)
        if base is not None and base in [t['tag'] for t in ctx['towns_all']] and base not in taken:
            taken[base] = key
        else:
            homes.pop(key, None)
    for town in sorted(ctx['towns_all'], key=lambda t: t['tag']):
        if town['tag'] in taken or town['build_progress'] < 0.8:
            continue
        spare = [q for q in queens if str(q['tag']) not in homes]
        pick = nearest(spare, town)
        if pick:
            homes[str(pick['tag'])] = town['tag']
            taken[town['tag']] = str(pick['tag'])


def queen_transfuse(obs, state, ctx, out, queen):
    if queen['energy'] < 50:
        return False
    hurt = [u for u in grid_query(ctx['grid'], queen, 7) if u['tag'] != queen['tag'] and not u['is_structure']
            and (u['unit_type'] in MOBILE or u['unit_type'] == QUEEN) and hp_frac(u) < 0.45
            and u['health_max'] - u['health'] >= 75 and str(u['tag']) not in state['transfuse_lock']]
    if not hurt:
        return False
    if not any(threat_to_ground(e) and dist2(e, queen) <= 144 for e in obs['enemy_units']):
        return False
    pick = min(hurt, key=lambda u: (u['unit_type'] != QUEEN, hp_frac(u), u['tag']))
    if cast(ctx, out, queen, TRANSFUSE, unit_target(pick)):
        state['transfuse_lock'][str(pick['tag'])] = state['now']
        return True
    return False


def queen_fight(obs, state, ctx, out, queen, home):
    anchor = home or queen
    enemies = [e for e in obs['enemy_units'] if weight(e) > 0 and dist2(e, anchor) <= 225 and dist2(e, queen) <= 196]
    if not enemies:
        return False
    in_range = [e for e in enemies if dist2(e, queen) <= (64 if e['is_flying'] else 36)]
    if in_range:
        pick = min(in_range, key=lambda e: (TARGET_PRIORITY.get(e['unit_type'], 4), e['health'], e['tag']))
        command(ctx, state, out, queen, 'attack', unit_target(pick), False)
    else:
        command(ctx, state, out, queen, 'attack', point_of(nearest(enemies, queen)), False)
    return True


def queen_creep(obs, state, ctx, out, queen, home, extra):
    if home is None or home['build_progress'] < 1:
        return False
    energy_needed = 25 if extra else 50
    if queen['energy'] < energy_needed or ctx['threat_point']:
        return False
    key = str(home['tag'])
    record = state['tumor_bases'].setdefault(key, {'n': 0, 'fail': 0, 'until': 0, 'pending': None})
    now = state['now']
    if record['pending']:
        pending = record['pending']
        made = tumor_near(ctx, pending, 3) and not pending['occupied']
        if made:
            record['n'] += 1
            record['pending'] = None
        elif now - pending['at'] > 12:
            record['fail'] += 1
            record['pending'] = None
            if record['fail'] >= 3:
                record['until'] = now + 60
                record['fail'] = 0
        else:
            return False
    if now < record['until'] or record['n'] >= 6:
        return False
    goal = ctx['notes']['staging']
    loc = toward(obs, home, goal, 6 + (record['n'] % 3) * 1.5, LATERALS[(record['n'] + record['fail']) % 5])
    if blocks_expansion(obs, loc):
        loc = toward(obs, home, goal, 7, LATERALS[(record['n'] + record['fail'] + 2) % 5])
        if blocks_expansion(obs, loc):
            return False
    if cast(ctx, out, queen, QUEEN_TUMOR, loc):
        record['pending'] = {'x': loc['x'], 'y': loc['y'], 'at': now, 'occupied': tumor_near(ctx, loc, 3)}
        return True
    return False


def blocks_expansion(obs, loc):
    """A tumor inside a 5x5 townhall footprint (plus margin) would block that base."""
    return any(dist2(loc, site) < 36 for site in obs['map']['expansions'])


def tumor_near(ctx, loc, radius):
    return bool(within(units_of(ctx, 138) + units_of(ctx, 137) + units_of(ctx, 87), loc, radius))


def queen_actions(obs, state):
    ctx = obs['ctx']
    out = []
    assign_queens(obs, state, ctx)
    now = state['now']
    homes = state['queen_home']
    for queen in ready_units(ctx, QUEEN):
        if not free(ctx, queen):
            continue
        key = str(queen['tag'])
        home = ctx['by_tag'].get(homes.get(key)) if key in homes else None
        extra = home is None
        if queen_transfuse(obs, state, ctx, out, queen):
            continue
        if hp_frac(queen) < 0.3 and any(threat_to_ground(e) and dist2(e, queen) <= 49 for e in obs['enemy_units']):
            refuge = nearest([t for t in ctx['towns'] if t['tag'] != (home['tag'] if home else 0)], queen) or obs['map']['start']
            command(ctx, state, out, queen, 'move', point_of(refuge), True)
            continue
        if queen_fight(obs, state, ctx, out, queen, home or nearest(ctx['towns_all'], queen)):
            continue
        if home is not None and home['build_progress'] >= 1 and 11 not in home['buff_ids'] and queen['energy'] >= 25:
            last = state['inject_at'].get(str(home['tag']), -999)
            if now - last >= 3:
                if dist2(queen, home) > 25:
                    command(ctx, state, out, queen, 'move', toward(obs, home, queen, 3, 0), False)
                    continue
                if cast(ctx, out, queen, INJECT, unit_target(home)):
                    state['inject_at'][str(home['tag'])] = now
                    continue
        creep_home = home or nearest(ctx['towns'], queen)
        if queen_creep(obs, state, ctx, out, queen, creep_home, extra):
            continue
        rest = home or nearest(ctx['towns'], queen)
        if rest is not None and dist2(queen, rest) > 64 and not queen['orders']:
            command(ctx, state, out, queen, 'move', toward(obs, rest, ctx['notes']['staging'], 3, 0), False)
    spread_tumors(obs, state, ctx, out)
    return result(state, out)


def spread_tumors(obs, state, ctx, out):
    now = state['now']
    goal = ctx['notes']['staging']
    towns = ctx['towns_all']
    for tumor in units_of(ctx, 137):
        key = str(tumor['tag'])
        record = state['tumor_spread'].get(key)
        if record and (record['done'] or record['tries'] >= 3 or now - record['at'] < 6):
            continue
        if not any(dist2(tumor, t) <= 1600 for t in towns):
            state['tumor_spread'][key] = {'done': True, 'tries': 0, 'at': now}
            continue
        if record and 'x' in record:
            if tumor_near(ctx, record, 2.5) and not record['occupied']:
                state['tumor_spread'][key] = {'done': True, 'tries': record['tries'], 'at': now}
                continue
        tries = record['tries'] if record else 0
        distance = 8 if tries == 0 else 5
        heading = goal if dist2(tumor, goal) > 64 else enemy_start(obs)
        loc = None
        for lateral in [LATERALS[tries % 3] * 0.6, 3, -3]:
            spot = toward(obs, tumor, heading, distance, lateral)
            if not tumor_near(ctx, spot, 4) and not blocks_expansion(obs, spot):
                loc = spot
                break
        if loc is None:
            # Creep already covers every candidate: this tumor's spread adds nothing.
            state['tumor_spread'][key] = {'done': True, 'tries': tries, 'at': now}
            continue
        if cast(ctx, out, tumor, TUMOR_SPREAD, loc):
            state['tumor_spread'][key] = {'done': False, 'tries': tries + 1, 'at': now, 'x': loc['x'], 'y': loc['y'],
                                          'occupied': tumor_near(ctx, loc, 2.5)}


# ----------------------------------------------------------------------------- scouting

def overlord_posts(obs, state, ctx):
    start = obs['map']['start']
    center = obs['map']['center']
    other = enemy_start(obs)
    posts = []
    enemy_nat = enemy_natural(obs, state)
    if enemy_nat:
        if state['now'] < 210:
            posts.append(['enemy_natural', toward(obs, enemy_nat, start, 9, 0)])
        else:
            posts.append(['enemy_watch', toward(obs, enemy_nat, center, 24, 0)])
    natural = own_natural(obs, state)
    if natural:
        posts.append(['natural_front', toward(obs, natural, other, 12, 0)])
    sites = [s for s in obs['map']['expansions'] if dist2(s, start) > 16 and dist2(s, other) > 100
             and not (enemy_nat and dist2(s, enemy_nat) < 100)]
    sites.sort(key=lambda s: (dist2(s, start), s['x'], s['y']))
    for s in sites:
        posts.append(['site_' + site_key(s), pt(obs, s['x'], s['y'])])
    return [p for p in posts if p[0] not in state['post_block']]


def overlord_actions(obs, state, ctx, out):
    posts = overlord_posts(obs, state, ctx)
    post_points = {}
    for name, loc in posts:
        post_points[name] = loc
    overlords = [o for o in ready_units(ctx, OVERLORD) if free(ctx, o)]
    assigned = state['ovi_posts']
    for key in list(assigned.keys()):
        unit = ctx['by_tag'].get(int(key))
        if assigned[key] not in post_points or unit is None or unit['unit_type'] != OVERLORD:
            assigned.pop(key)
    taken = list(assigned.values())
    home = obs['map']['start']
    for o in overlords:
        key = str(o['tag'])
        previous = state['ovi_hp'].get(key, o['health'])
        state['ovi_hp'][key] = o['health']
        if o['health'] < previous - 1:
            if key in assigned:
                state['post_block'][assigned[key]] = state['now'] + 120
                assigned.pop(key)
            command(ctx, state, out, o, 'move', toward(obs, home, obs['map']['center'], -4, 0), True)
            continue
        threats = [e for e in obs['enemy_units'] if attacks_air(e['unit_type']) and dist2(e, o) <= 100]
        if threats:
            command(ctx, state, out, o, 'move', toward(obs, o, centroid(threats, o), -8, 0), True)
            continue
        if key not in assigned:
            for name, loc in posts:
                if name not in taken:
                    assigned[key] = name
                    taken.append(name)
                    break
        if key in assigned:
            goal = post_points[assigned[key]]
            if dist2(o, goal) > 4:
                command(ctx, state, out, o, 'move', goal, False)
        elif dist2(o, home) > 225 and not o['orders']:
            command(ctx, state, out, o, 'move', toward(obs, home, obs['map']['center'], -3, (o['tag'] % 7) - 3), False)


def ling_scout_actions(obs, state, ctx, out):
    scout = state['ling_scout']
    now = state['now']
    if scout is None:
        if now < state['scout_after']:
            return
        lings = [l for l in ready_units(ctx, 105) if free(ctx, l) and state['roles'].get(str(l['tag'])) not in ['raid']]
        if not lings:
            return
        ling = min(lings, key=lambda l: (dist2(l, enemy_start(obs)), l['tag']))
        nat = enemy_natural(obs, state) or enemy_start(obs)
        route = [point_of(nat), toward(obs, enemy_start(obs), nat, 12, 0),
                 toward(obs, nat, obs['map']['center'], 20, 6), toward(obs, obs['map']['center'], obs['map']['start'], 0, 0)]
        scout = {'tag': ling['tag'], 'route': route, 'index': 0, 'at': now}
        state['ling_scout'] = scout
        state['roles'][str(ling['tag'])] = 'scout'
    ling = ctx['by_tag'].get(scout['tag'])
    if ling is None or not free(ctx, ling):
        return
    state['roles'][str(ling['tag'])] = 'scout'
    threats = [e for e in obs['enemy_units'] if threat_to_ground(e) and dist2(e, ling) <= 64]
    if threats and scout['index'] < len(scout['route']) - 1:
        scout['index'] = len(scout['route']) - 1
    goal = scout['route'][scout['index']]
    if threats:
        command(ctx, state, out, ling, 'move', toward(obs, ling, centroid(threats, ling), -6, 0), True)
        return
    if dist2(ling, goal) <= 9:
        if scout['index'] < len(scout['route']) - 1:
            scout['index'] += 1
            scout['at'] = now
        elif now - scout['at'] > 60:
            state['roles'].pop(str(ling['tag']), None)
            state['ling_scout'] = None
            state['scout_after'] = now + 30
            return
    command(ctx, state, out, ling, 'move', scout['route'][scout['index']], False)


def scout_actions(obs, state):
    ctx = obs['ctx']
    out = []
    ling_scout_actions(obs, state, ctx, out)
    overlord_actions(obs, state, ctx, out)
    return result(state, out)


# ----------------------------------------------------------------------------- army

def army_units(ctx, state):
    rows = []
    for t in MOBILE:
        for u in ctx['by_type'].get(t, []):
            role = state['roles'].get(str(u['tag']))
            if role in ['scout', 'raid', 'hunt']:
                continue
            rows.append(u)
    return rows


def army_center(units, fallback):
    ground = [u for u in units if not u['is_flying']] or units
    if not ground:
        return {'kind': 'point', 'x': fallback['x'], 'y': fallback['y']}
    first = centroid(ground, fallback)
    core = within(ground, first, 18) or ground
    return centroid(core, fallback)


def force_ratio(allies, enemies):
    enemy_ground = sum(weight(e) for e in enemies if not e['is_flying'] and attacks_ground(e['unit_type'])
                       and e['unit_type'] not in WORKER_TYPES)
    enemy_air = sum(weight(e) for e in enemies if e['is_flying'] and (attacks_ground(e['unit_type']) or attacks_air(e['unit_type'])))
    enemy_total = enemy_ground + enemy_air
    if enemy_total <= 0:
        return 99.0
    own_total = sum(weight(a) for a in allies)
    own_air = sum(weight(a) for a in allies if attacks_air(a['unit_type']))
    ratio = own_total / enemy_total
    if enemy_air > 0:
        ratio = min(ratio, own_air / enemy_air)
    return ratio


def local_enemies(obs, state, loc, radius):
    visible = [e for e in obs['enemy_units'] if weight(e) > 0 and dist2(e, loc) <= radius * radius]
    tags = [e['tag'] for e in visible]
    now = state['now']
    for key, rec in state['enemy_units'].items():
        if int(key) in tags or now - rec['seen'] > 3 or rec['w'] <= 0:
            continue
        if dist2(rec, loc) <= radius * radius:
            visible.append({'tag': int(key), 'unit_type': rec['t'], 'x': rec['x'], 'y': rec['y'], 'health': rec['hp'],
                            'health_max': rec['hpmax'], 'shield': 0, 'is_flying': rec['fly'], 'is_structure': False,
                            'memory': True})
    return visible


def enter_mode(state, mode, reason):
    if state['army_mode'] != mode:
        previous = state['army_mode']
        state['mode_reason'] = reason
        state['army_mode'] = mode
        state['mode_at'] = state['now']
        state['bad_since'] = None
        state['contact_at'] = None
        if mode == 'attack':
            state['counts']['attacks'] += 1
        if mode == 'retreat':
            state['counts']['retreats'] += 1
            state['last_retreat'] = state['now']
        if mode == 'defend':
            state['counts']['defends'] += 1
        record_campaign_mode(state, mode, previous)
    state['mode_reason'] = reason


def enemy_army_centroid(obs, state):
    """Centroid of enemy combat units remembered within 30 s, or None (memory, not a threat)."""
    now = state['now']
    rows = [r for r in state['enemy_units'].values() if now - r['seen'] <= 30 and r['w'] > 1
            and r['t'] not in WORKER_TYPES and r['t'] != QUEEN]
    if not rows:
        return None
    return centroid(rows, enemy_start(obs))


def soft_target_wanted(state, ctx):
    """S5: our army is not clearly stronger than the remembered/estimated enemy army, so a base
    away from that army (drones, unfinished townhalls) is preferred over the nearest one."""
    own = ctx['notes'].get('army_strength', 0)
    est = max(enemy_army_strength(state, 60, 0.7), 0.6 * state['enemy_est']['value'])
    return own < FAVORABLE_SHARE * est


def choose_target(obs, state, ctx, center):
    """S5 attack target. Remembered enemy townhalls (or other structures) first: the nearest one
    to our army, or with soft_target_wanted the one farthest from the enemy army. Without any
    remembered structure: the enemy natural (public map fact), the enemy main, then every other
    unsearched expansion by distance from the enemy start."""
    structs = [(k, r) for k, r in state['enemy_structs'].items()]
    if structs:
        towns = [(k, r) for k, r in structs if r['t'] in TOWNS]
        pool = towns or structs
        enemy_center = enemy_army_centroid(obs, state)
        if enemy_center is not None and len(pool) >= 2 and soft_target_wanted(state, ctx):
            key, rec = min(pool, key=lambda kr: (dist(kr[1], center) - dist(kr[1], enemy_center), kr[0]))
            ctx['notes']['target_rule'] = 'soft'
        else:
            key, rec = min(pool, key=lambda kr: (dist2(kr[1], center), kr[0]))
            ctx['notes']['target_rule'] = 'nearest'
        return {'kind': 'struct', 'id': key, 'x': rec['x'], 'y': rec['y']}
    other = enemy_start(obs)
    natural = enemy_natural(obs, state)
    sites = sorted(obs['map']['expansions'], key=lambda s: (dist2(s, other), s['x'], s['y']))
    if natural is not None:
        sites = [natural] + sites
    ctx['notes']['target_rule'] = 'search'
    for s in sites:
        key = site_key(s)
        if key in state['searched']:
            continue
        if any(dist2(t, s) <= 49 for t in ctx['towns_all']):
            continue
        return {'kind': 'site', 'id': key, 'x': s['x'], 'y': s['y']}
    state['searched'] = {}
    return {'kind': 'site', 'id': site_key(other), 'x': other['x'], 'y': other['y']}


def update_target(obs, state, ctx, center):
    target = state['target']
    now = state['now']
    if target:
        if target['kind'] == 'struct' and target['id'] not in state['enemy_structs']:
            target = None
        elif target['kind'] == 'site' and dist2(center, target) <= 49:
            visible_structs = [e for e in obs['enemy_units'] if e['is_structure'] and dist2(e, target) <= 225]
            if not visible_structs:
                state['searched'][target['id']] = now
                target = None
    if target is None or (target['kind'] == 'site' and state['enemy_structs']):
        target = choose_target(obs, state, ctx, center)
        state['progress'] = {'best': dist2(center, target), 'at': now}
    progress = state['progress'] or {'best': dist2(center, target), 'at': now}
    d = dist2(center, target)
    if d < progress['best'] - 9:
        progress = {'best': d, 'at': now}
    elif now - progress['at'] > 25 and not state.get('contact_at'):
        # No progress for 25 s while not fighting: the target is unreachable or stale.
        if target['kind'] == 'site':
            state['searched'][target['id']] = now
        else:
            rec = state['enemy_structs'].get(target['id'])
            if rec and now - rec['seen'] > 30:
                state['enemy_structs'].pop(target['id'])
        target = choose_target(obs, state, ctx, center)
        progress = {'best': dist2(center, target), 'at': now}
    elif now - progress['at'] > 25:
        progress = {'best': d, 'at': now}
    state['progress'] = progress
    state['target'] = target
    return target


def home_recall_needed(state, ctx, mode, center, own, home_def):
    """Whether a home threat pulls the army into defend (retained).

    gather/retreat or an army already near the threat always defends. An attacking army more
    than 30 away defends only when the threat beats the home defenders AND is at least
    HOME_RECALL_SHARE of the army's strength; smaller raids are left to queens, static
    defense and reinforcements.
    """
    threat = ctx['threat_point']
    if not threat:
        return False
    army_away = dist2(center, threat) > 900
    if mode in ['gather', 'retreat'] or not army_away:
        return True
    if ctx['threat_strength'] <= 1.0 * home_def:
        return False
    if ctx['threat_strength'] >= HOME_RECALL_SHARE * own:
        return True
    ctx['notes']['home_recall_skipped'] = True
    return False


def near_own_town(ctx, loc, radius):
    """C6: an own townhall (any progress), Spine, Spore or Extractor lies within radius of loc
    (the remains of a base whose townhall just died still count as home)."""
    r2 = radius * radius
    if any(dist2(t, loc) <= r2 for t in ctx['towns_all']):
        return True
    return any(dist2(s, loc) <= r2 for t in [98, 99, 88] for s in units_of(ctx, t))


def roach_equivalents(army):
    """Ready Roaches count 1, Ravagers 1.5, Hydralisks 1 (first-wave size measure)."""
    total = 0
    for u in army:
        if u['unit_type'] == 110 or u['unit_type'] == 107:
            total += 1
        elif u['unit_type'] == 688:
            total += 1.5
    return total


def first_wave_ready(obs, state, ctx, army, supply):
    """S4 first-wave launch reason or None: TIMING_ROACH_EQ from TIMING_MIN_AT, TIMING_FORCE_EQ
    from TIMING_FORCE_AT, any 10 army supply from TIMING_LATEST_AT. Pending Ravager cocoons are
    awaited until TIMING_FORCE_AT. Remembered enemy strength does not gate the first wave."""
    now = state['now']
    eq = roach_equivalents(army)
    ctx['notes']['roach_eq'] = eq
    if now < TIMING_MIN_AT:
        return None
    cocoons = len(units_of(ctx, 687))
    if eq >= TIMING_ROACH_EQ and (cocoons == 0 or now >= TIMING_FORCE_AT):
        return 'timing_full'
    if now >= TIMING_FORCE_AT and eq >= TIMING_FORCE_EQ:
        return 'timing_forced'
    if now >= TIMING_LATEST_AT and supply >= 10:
        return 'timing_latest'
    return None


def anti_air_ready(state, army, enemy_mem):
    """Retained pressure check: with air seen, our anti-air must be >= 0.8x remembered air units."""
    if not state['flags']['air'] or enemy_mem <= 0:
        return True
    anti_air = sum(weight(u) for u in army if attacks_air(u['unit_type']))
    air_enemy = sum(r['w'] for r in state['enemy_units'].values() if r['fly'] and r['t'] in [108, 114, 499])
    return anti_air >= 0.8 * air_enemy


def enemy_prior_weight(state):
    """C3: inferred living AI army (weight units) from the replay time table minus recent kills.

    Inference, not observation: used only to gate consolidate exits and counterattacks while the
    AI is not crippled (0 for a crippled AI so the parent pressure logic is unchanged).
    """
    if state['campaign']['crippled']:
        return 0.0
    value = interpolate(ENEMY_ARMY_PRIOR, state['now']) - decayed_recent_kills(state)
    return max(0.0, value) * VALUE_TO_WEIGHT


def consolidate_benchmark(state, ctx, enemy_mem):
    """C3: the strength our army must beat to leave consolidate: memory, decayed peak, prior."""
    prior = enemy_prior_weight(state)
    bench = max(enemy_mem, 0.6 * state['enemy_est']['value'], prior)
    ctx['notes']['enemy_prior_weight'] = prior
    ctx['notes']['consolidate_benchmark'] = bench
    return bench


def consolidate_ready(obs, state, ctx, army, supply, own, enemy_mem):
    """C3 consolidate exits (gather mode) or None.

    maxed: supply_used >= MAXED_ATTACK_SUPPLY or banked, with 40 army supply (any time);
    consolidated_strength: CONSOLIDATE_STRENGTH_SUPPLY and own >= 1.2x the benchmark;
    consolidate_timeout: CONSOLIDATE_TIMEOUT_SECONDS in consolidate, CONSOLIDATE_TIMEOUT_SUPPLY and
    own >= 0.75x max(memory, prior). Not before CONSOLIDATE_MIN_SECONDS or within RETREAT_COOLDOWN of a
    retreat. A timed consolidate (crippled AI, parent hold) only leaves by its timer or maxed.
    The counterattack after a defended push is decided in update_army_mode (defend branch).
    """
    c = state['campaign']
    now = state['now']
    since = now - (c['consolidate_at'] if c['consolidate_at'] is not None else now)
    banked = obs['supply_used'] >= BANKED_ATTACK_SUPPLY and obs['minerals'] >= BANKED_ATTACK_MINERALS
    if (obs['supply_used'] >= MAXED_ATTACK_SUPPLY or banked) and supply >= 40:
        return 'maxed'
    bench = consolidate_benchmark(state, ctx, enemy_mem)
    if c['consolidate_until'] is not None:
        return None
    if since < CONSOLIDATE_MIN_SECONDS or now - state['last_retreat'] < RETREAT_COOLDOWN:
        return None
    if not anti_air_ready(state, army, enemy_mem):
        return None
    if supply >= CONSOLIDATE_STRENGTH_SUPPLY and own >= CONSOLIDATE_STRENGTH_SHARE * bench:
        return 'consolidated_strength'
    prior = ctx['notes']['enemy_prior_weight']
    if since >= CONSOLIDATE_TIMEOUT_SECONDS and supply >= CONSOLIDATE_TIMEOUT_SUPPLY \
            and own >= CONSOLIDATE_TIMEOUT_SHARE * max(enemy_mem, prior):
        return 'consolidate_timeout'
    return None


def counter_due(state, ctx, supply, own, enemy_mem):
    """Parent counterattack rule after a defended push (from 200 s, 16 army supply, remembered enemy
    below 40% of ours, a push of weight >= 6) plus the C3 consolidate prior gate."""
    if state['now'] < 200 or supply < 16 or enemy_mem >= 0.4 * own or state['defend_peak'] < 6:
        return False
    return counterattack_allowed(state, ctx, own)


def counterattack_allowed(state, ctx, own):
    """C3: after a defended push, a rule-based consolidate also needs own >= 0.8x the prior weight
    (the prior already subtracts the value killed in that defence)."""
    c = state['campaign']
    if c['stage'] != 'consolidate' or c['consolidate_until'] is not None:
        return True
    prior = enemy_prior_weight(state)
    ctx['notes']['counter_prior'] = prior
    return own >= CONSOLIDATE_COUNTER_SHARE * prior


def pressure_ready(obs, state, ctx, army, supply, own, enemy_mem):
    """S4 re-attack reason or None after the first wave: maxed/banked; favourable (own >=
    FAVORABLE_SHARE x estimate); stale (gathered STALE_ATTACK_SECONDS with STALE_ATTACK_SUPPLY
    and STALE_ATTACK_SHARE of the estimate); forced (gathered FORCED_ATTACK_SECONDS with
    FORCED_ATTACK_SUPPLY). Hold stage: only maxed. Never within RETREAT_COOLDOWN of a retreat."""
    now = state['now']
    gathered = now - state['mode_at']
    banked = obs['supply_used'] >= BANKED_ATTACK_SUPPLY and obs['minerals'] >= BANKED_ATTACK_MINERALS
    maxed = obs['supply_used'] >= 180 or banked
    if maxed and supply >= 40:
        return 'maxed'
    if supply < 8 or now - state['last_retreat'] < RETREAT_COOLDOWN:
        return None
    if campaign_stage(state) == 'consolidate':
        return None
    if not anti_air_ready(state, army, enemy_mem):
        return None
    est = max(enemy_mem, 0.6 * state['enemy_est']['value'])
    ctx['notes']['pressure_benchmark'] = est
    if own >= FAVORABLE_SHARE * est and supply >= 16 and gathered >= 6:
        return 'favorable'
    if gathered >= STALE_ATTACK_SECONDS and supply >= STALE_ATTACK_SUPPLY and own >= STALE_ATTACK_SHARE * est:
        return 'stale_pressure'
    if gathered >= FORCED_ATTACK_SECONDS and supply >= FORCED_ATTACK_SUPPLY:
        return 'forced_pressure'
    return None


def launch_attack(state, supply, reason):
    state['launch_supply'] = supply
    state['attack_peak'] = supply
    state['target'] = None
    state['launch_ready_since'] = None
    enter_mode(state, 'attack', reason)


def retreat_destination(obs, state, ctx, center):
    """Forward rally when the army is beyond it in the pressure stage and the rally is not
    blocked; otherwise home staging."""
    staging = ctx['notes']['staging']
    if campaign_stage(state) == 'pressure' and state['now'] >= state.get('rally_block_until', 0):
        rally = forward_rally(obs, state, ctx)
        if dist(center, staging) > dist(rally, staging) + 15:
            return {'x': rally['x'], 'y': rally['y']}
    return {'x': staging['x'], 'y': staging['y']}


def start_retreat(obs, state, ctx, center, reason):
    dest = retreat_destination(obs, state, ctx, center)
    state['retreat_to'] = dest
    state['caution_until'] = state['now'] + 60
    enter_mode(state, 'retreat', reason)


def attack_should_retreat(obs, state, ctx, army, center, supply):
    """Engagement assessment while attacking (S4/S8); returns a retreat reason or None.

    - pre-contact: the first visible enemy force near the army is clearly stronger
      (ratio < ENGAGE_RATIO_FIRST / ENGAGE_RATIO) -> do not walk into it;
    - in contact: ratio below FIRST_WAVE_RETREAT_RATIO / PRESSURE_RETREAT_RATIO for
      FIRST_WAVE_BAD_SECONDS / PRESSURE_BAD_SECONDS, after the commit window that starts at
      first contact (FIRST_WAVE_COMMIT_SECONDS / PRESSURE_COMMIT_SECONDS), or below the hard ratio;
    - depleted: army supply under DEPLETED_SHARE of this attack's peak while the remembered enemy
      army (60 s) is at least as strong; checked without local enemies, because survivors and
      reinforcements away from the lost fight otherwise kept attack-moving into it one by one
      (simulation: 14 -> 4 Roaches in 8 s, then 2 minutes of trickling reinforcements).
    """
    now = state['now']
    allies = within(army, center, 14)
    enemies = local_enemies(obs, state, center, 14)
    ratio = force_ratio(allies, enemies)
    ctx['notes']['local_ratio'] = ratio
    fighting = any(threat_to_ground(e) for e in enemies)
    first = campaign_stage(state) == 'timing'
    state['attack_peak'] = max(state.get('attack_peak', 0), supply)
    if fighting and state.get('contact_at') is None:
        state['contact_at'] = now
        if ratio < (ENGAGE_RATIO_FIRST if first else ENGAGE_RATIO):
            return 'engagement_unfavorable'
    maxed = obs['supply_used'] >= 175 and obs['minerals'] > 1000
    floor = FIRST_WAVE_RETREAT_RATIO if first else PRESSURE_RETREAT_RATIO
    if maxed:
        floor = min(floor, 0.55)
    bad_for = FIRST_WAVE_BAD_SECONDS if first else PRESSURE_BAD_SECONDS
    commit = FIRST_WAVE_COMMIT_SECONDS if first else PRESSURE_COMMIT_SECONDS
    contact = state.get('contact_at')
    committed = contact is not None and now - contact < commit and ratio >= HARD_RETREAT_RATIO
    if fighting and ratio < floor:
        if state['bad_since'] is None:
            state['bad_since'] = now
    else:
        state['bad_since'] = None
    bad_long = state['bad_since'] is not None and now - state['bad_since'] >= bad_for
    if fighting and ratio < HARD_RETREAT_RATIO:
        return 'hard_unfavorable'
    if bad_long and not committed:
        return 'unfavorable_local_force'
    own = sum(weight(u) for u in army)
    if supply < DEPLETED_SHARE * state['attack_peak'] and enemy_army_strength(state, 60, 0.7) >= own:
        return 'army_depleted'
    return None


def update_army_mode(obs, state, ctx, army, center):
    now = state['now']
    mode = state['army_mode']
    supply = sum(ARMY_SUPPLY.get(u['unit_type'], 0) for u in army)
    own = sum(weight(u) for u in army)
    enemy_mem = enemy_army_strength(state, 60, 0.7)
    threat = ctx['threat_point']
    home_def = 0
    if threat:
        near = grid_query(ctx['grid'], threat, 20)
        home_def = sum(weight(u) for u in near if u['unit_type'] in [QUEEN, 98, 99]
                       or (u['unit_type'] in MOBILE and state['roles'].get(str(u['tag'])) != 'army'))
        home_def += sum(weight(u) for u in near if u['unit_type'] in MOBILE and state['roles'].get(str(u['tag'])) == 'army')
    ctx['notes']['army_strength'] = own
    if threat and mode != 'defend':
        if home_recall_needed(state, ctx, mode, center, own, home_def):
            state['defend_peak'] = ctx['threat_strength']
            enter_mode(state, 'defend', 'home_threat')
            return
    if mode == 'defend':
        state['defend_peak'] = max(state['defend_peak'], ctx['threat_strength'])
        if threat or now - state['threat_last'] < 5:
            return
        if counter_due(state, ctx, supply, own, enemy_mem):
            launch_attack(state, supply, 'counterattack_after_defense')
            return
        enter_mode(state, 'gather', 'threat_cleared')
        if state['defend_peak'] >= 6 and campaign_stage(state) == 'consolidate':
            # C3: the counter decision stays open for a short window (memory of the dying push
            # and arriving reinforcements settle over a few seconds).
            state['counter_until'] = now + COUNTER_WINDOW_SECONDS
        return
    if mode == 'gather':
        rally = ctx['notes']['rally']
        staging = ctx['notes']['staging']
        if now < state['counter_until'] and campaign_stage(state) == 'consolidate' \
                and counter_due(state, ctx, supply, own, enemy_mem):
            state['counter_until'] = 0
            launch_attack(state, supply, 'counterattack_after_defense')
            return
        if launched(state) and army and dist2(center, staging) > 400 and not near_own_town(ctx, center, HOME_AREA_RADIUS):
            # The forward rally is not home: an unfavourable enemy force there means retreat.
            # C6: never a move-retreat inside our own base area (seed 2, 540-585 s).
            allies = within(army, center, 14)
            enemies = local_enemies(obs, state, center, 14)
            if enemies and force_ratio(allies, enemies) < PRESSURE_RETREAT_RATIO:
                state['rally_block_until'] = now + 40
                start_retreat(obs, state, ctx, center, 'rally_threatened')
                return
        if launched(state) and campaign_stage(state) == 'consolidate':
            reason = consolidate_ready(obs, state, ctx, army, supply, own, enemy_mem)
        elif launched(state):
            reason = pressure_ready(obs, state, ctx, army, supply, own, enemy_mem)
        else:
            reason = first_wave_ready(obs, state, ctx, army, supply)
        ctx['notes']['launch_reason'] = reason
        if reason is None:
            state['launch_ready_since'] = None
            return
        if state.get('launch_ready_since') is None:
            state['launch_ready_since'] = now
        near = sum(ARMY_SUPPLY.get(u['unit_type'], 0) for u in within(army, rally, 14))
        waited = now - state['launch_ready_since'] >= 15
        if near >= 0.7 * supply or waited or reason == 'maxed':
            launch_attack(state, supply, reason)
        return
    if mode == 'attack':
        if not army:
            enter_mode(state, 'gather', 'army_gone')
            return
        reason = attack_should_retreat(obs, state, ctx, army, center, supply)
        if reason is not None:
            start_retreat(obs, state, ctx, center, reason)
        return
    if mode == 'retreat':
        dest = state.get('retreat_to') or ctx['notes']['staging']
        near = sum(ARMY_SUPPLY.get(u['unit_type'], 0) for u in within(army, dest, 15))
        if near >= 0.6 * max(1, supply) or now - state['mode_at'] >= 20:
            state['retreat_to'] = None
            enter_mode(state, 'gather', 'retreat_complete')


def assign_army_roles(obs, state, ctx):
    """Every army unit is 'army' outside attack mode. During an attack new units are
    'reinforce' and wait at the rally until REINFORCE_JOIN_SUPPLY is gathered (or
    REINFORCE_JOIN_WAIT seconds with 2+ supply), then join as 'army'. Units never assigned
    stay excluded only while they are scouts, raiders or hunters."""
    mode = state['army_mode']
    rally = ctx['notes']['rally']
    for t in MOBILE:
        for u in ctx['by_type'].get(t, []):
            key = str(u['tag'])
            role = state['roles'].get(key)
            if role in ['scout', 'raid', 'hunt']:
                continue
            if mode in ['gather', 'defend', 'retreat']:
                state['roles'][key] = 'army'
            elif role is None:
                state['roles'][key] = 'reinforce'
    if mode == 'attack':
        waiting = [u for t in MOBILE for u in ctx['by_type'].get(t, []) if state['roles'].get(str(u['tag'])) == 'reinforce']
        gathered = within(waiting, rally, 14)
        supply = sum(ARMY_SUPPLY.get(u['unit_type'], 0) for u in gathered)
        if waiting:
            if state['reinforce_since'] is None:
                state['reinforce_since'] = state['now']
        else:
            state['reinforce_since'] = None
        waited = state['reinforce_since'] is not None and state['now'] - state['reinforce_since'] >= REINFORCE_JOIN_WAIT
        if supply >= REINFORCE_JOIN_SUPPLY or (supply >= 2 and waited) or obs['supply_used'] >= 185:
            for u in gathered:
                state['roles'][str(u['tag'])] = 'army'
            state['reinforce_since'] = None
    else:
        state['reinforce_since'] = None


def focus_target(obs, state, ctx, unit, enemies, budget, upgrades):
    typ = unit['unit_type']
    reach = RANGES.get(typ, 4.0)
    if typ == 107 and 134 in upgrades:
        reach += 1
    can_air = attacks_air(typ)
    can_ground = typ not in [112]
    best = None
    best_key = None
    for e in enemies:
        if e.get('memory'):
            # Remembered (not currently visible) units cannot be a unit-target order.
            continue
        if e['is_flying'] and not can_air:
            continue
        if not e['is_flying'] and not can_ground:
            continue
        r = reach + 1.0 + (1.5 if e['is_flying'] and typ == QUEEN else 0)
        if dist2(e, unit) > r * r:
            continue
        key = str(e['tag'])
        if budget.get(key, 0) >= 1.3 * (e['health'] + max(0, e.get('shield', 0))):
            continue
        if e['is_structure'] and e['unit_type'] not in [98, 99]:
            rank = 8
        elif e['unit_type'] in WORKER_TYPES:
            rank = 6
        else:
            rank = TARGET_PRIORITY.get(e['unit_type'], 4) if weight(e) > 0 else 9
        candidate = (rank, e['health'] + max(0, e.get('shield', 0)), dist2(e, unit), e['tag'])
        if best is None or candidate < best_key:
            best = e
            best_key = candidate
    if best is not None:
        key = str(best['tag'])
        budget[key] = budget.get(key, 0) + DAMAGE.get(typ, 10)
    return best


def ravager_bile(obs, state, ctx, out, unit, enemies):
    key = str(unit['tag'])
    if state['now'] - state['bile_at'].get(key, -999) < 7.5:
        return False
    in_range = [e for e in enemies if dist2(e, unit) <= 81 and not e['is_flying']]
    if not in_range:
        return False
    best = None
    best_rank = None
    for e in in_range:
        still = state['enemy_still'].get(str(e['tag']))
        stationary = e['is_structure'] or (still is not None and state['now'] - still >= 1.0)
        cluster = len([o for o in in_range if dist2(o, e) <= 4])
        if e['unit_type'] in [98, 99]:
            rank = 0
        elif e['unit_type'] in [503, 494, 493]:
            rank = 1
        elif e['is_structure']:
            rank = 3
        elif stationary and weight(e) > 0:
            rank = 2
        elif cluster >= 3:
            rank = 4
        else:
            continue
        candidate = (rank, -cluster, e['tag'])
        if best is None or candidate < best_rank:
            best = e
            best_rank = candidate
    if best is None:
        return False
    if cast(ctx, out, unit, BILE, point_of(best)):
        state['bile_at'][key] = state['now']
        return True
    return False


def avoid_splash(obs, state, ctx, out, unit, enemies):
    if unit['unit_type'] not in [107, 105, QUEEN]:
        return False
    banes = [e for e in enemies if e['unit_type'] == 9 and dist2(e, unit) <= 12.25]
    if not banes:
        return False
    return command(ctx, state, out, unit, 'move', toward(obs, unit, centroid(banes, unit), -4, 0), True)


def fight_unit(obs, state, ctx, out, unit, enemies, fight_point, budget):
    if not free(ctx, unit):
        return
    if unit['unit_type'] == 688 and ravager_bile(obs, state, ctx, out, unit, enemies):
        return
    if avoid_splash(obs, state, ctx, out, unit, enemies):
        return
    if unit['unit_type'] == 105:
        if any(e['unit_type'] == 9 for e in enemies if dist2(e, unit) <= 25):
            command(ctx, state, out, unit, 'move', toward(obs, unit, fight_point, -5, 0), True)
            return
        command(ctx, state, out, unit, 'attack', fight_point, False)
        return
    pick = focus_target(obs, state, ctx, unit, enemies, budget, obs['upgrades'])
    if pick is not None:
        command(ctx, state, out, unit, 'attack', unit_target(pick), False)
    else:
        command(ctx, state, out, unit, 'attack', fight_point, False)


def defend_anchor(obs, state, ctx, threat, defenders):
    """C6: where defenders without a nearby enemy attack-move during a home defence.

    The threat point when our whole army + 0.6 Queens + 0.5 ready statics (Spines/Spores) weigh at
    least DEFEND_ANCHOR_SHARE of the home threat; otherwise a point 4 from the townhall nearest the
    threat, toward it, so outmatched units meet the enemy next to Spines, Queens and creep instead
    of streaming one by one into the enemy army (seeds 0/2/5/6 home fights at 9:00-11:00).
    """
    own = sum(weight(u) for u in defenders)
    own += 0.6 * sum(weight(q) for q in units_of(ctx, QUEEN))
    own += 0.5 * sum(weight(s) for t in [98, 99] for s in ready_units(ctx, t))
    strength = ctx.get('threat_strength', 0) if ctx['threat_point'] else 0
    ctx['notes']['defend_ratio'] = own / strength if strength > 0 else 99.0
    if strength <= 0 or own >= DEFEND_ANCHOR_SHARE * strength or not launched(state):
        # Before the first wave the parent's early ling/bane defence is kept unchanged (seeds 3, 4, 7).
        return threat
    town = nearest(ctx['towns_all'], threat)
    if town is None:
        return threat
    ctx['notes']['defend_anchor'] = True
    return toward(obs, town, threat, 4, 0)


def control_army(obs, state, ctx, out, army, center):
    mode = state['army_mode']
    staging = ctx['notes']['staging']
    budget = {}
    if mode == 'defend':
        threat = ctx['threat_point'] or staging
        defenders = [u for u in army] + [u for t in MOBILE for u in ctx['by_type'].get(t, [])
                                         if state['roles'].get(str(u['tag'])) == 'reinforce']
        enemies = ctx['threats'] or local_enemies(obs, state, threat, 18)
        goal = defend_anchor(obs, state, ctx, threat, defenders)
        for u in defenders:
            near = [e for e in enemies if dist2(e, u) <= 144]
            if near:
                fight_unit(obs, state, ctx, out, u, near, point_of(nearest(near, u)), budget)
            else:
                command(ctx, state, out, u, 'attack', goal, False)
        return
    main = [u for u in army if state['roles'].get(str(u['tag'])) == 'army']
    waiting = [u for u in army if state['roles'].get(str(u['tag'])) == 'reinforce']
    rally = ctx['notes']['rally']
    if mode == 'retreat':
        dest = state.get('retreat_to') or staging
        goal = pt(obs, dest['x'], dest['y'])
        for u in main:
            command(ctx, state, out, u, 'move', goal, False)
        for u in waiting:
            command(ctx, state, out, u, 'attack', goal, False)
        return
    if mode == 'gather':
        for u in main + waiting:
            enemies = [e for e in obs['enemy_units'] if weight(e) > 0 and dist2(e, u) <= 100]
            if enemies:
                fight_unit(obs, state, ctx, out, u, enemies, point_of(nearest(enemies, u)), budget)
            elif dist2(u, rally) > 36:
                command(ctx, state, out, u, 'attack', rally, False)
        return
    # attack
    target = update_target(obs, state, ctx, center)
    goal = pt(obs, target['x'], target['y'])
    enemies_near = local_enemies(obs, state, center, 16)
    fighting = [e for e in enemies_near if weight(e) > 0]
    fight_point = centroid(fighting, goal) if fighting else None
    distances = sorted([dist2(u, goal) for u in main if not u['is_flying']])
    median = distances[len(distances) // 2] if distances else 0
    lead = square_root(median)
    for u in main:
        if not free(ctx, u):
            continue
        near = [e for e in obs['enemy_units'] if (weight(e) > 0 or e['is_structure'] or e['unit_type'] in WORKER_TYPES)
                and dist2(e, u) <= 144]
        if near:
            fight_unit(obs, state, ctx, out, u, near, fight_point or point_of(nearest(near, u)), budget)
            continue
        if fighting:
            command(ctx, state, out, u, 'attack', fight_point, False)
            continue
        d = square_root(dist2(u, goal))
        if d < lead - 6 or dist2(u, center) > 196:
            command(ctx, state, out, u, 'attack', center, False)
        else:
            command(ctx, state, out, u, 'attack', goal, False)
    home_goal = ctx['threat_point'] or rally
    for u in waiting:
        enemies = [e for e in obs['enemy_units'] if weight(e) > 0 and dist2(e, u) <= 100]
        if enemies:
            fight_unit(obs, state, ctx, out, u, enemies, point_of(nearest(enemies, u)), budget)
        elif dist2(u, home_goal) > 36:
            command(ctx, state, out, u, 'attack', home_goal, False)


def overseer_actions(obs, state, ctx, out, center):
    overseers = [o for o in ready_units(ctx, 129) if free(ctx, o)]
    mode = state['army_mode']
    staging = ctx['notes']['staging']
    home = nearest(ctx['towns'], obs['map']['start']) or obs['map']['start']
    for index, o in enumerate(sorted(overseers, key=lambda o: o['tag'])):
        threats = [e for e in obs['enemy_units'] if attacks_air(e['unit_type']) and dist2(e, o) <= 64]
        if threats:
            command(ctx, state, out, o, 'move', toward(obs, o, centroid(threats, o), -7, 0), True)
            continue
        if index == 1 and len(overseers) >= 2 and mode == 'attack':
            command(ctx, state, out, o, 'move', toward(obs, home, mineral_centroid(ctx, home), 2, 0), False)
            continue
        goal = ctx['notes']['rally'] if mode in ['gather', 'retreat'] else toward(obs, center, staging, 3, 0)
        if mode == 'defend' and ctx['threat_point']:
            goal = toward(obs, ctx['threat_point'], staging, 3, 0)
        if dist2(o, goal) > 9:
            command(ctx, state, out, o, 'move', goal, False)


def raid_actions(obs, state, ctx, out, army):
    now = state['now']
    raid = state['raid']
    if raid is None:
        if now < state['raid_after'] or state['army_mode'] == 'defend':
            return
        supply = sum(ARMY_SUPPLY.get(u['unit_type'], 0) for u in army)
        if supply < 70:
            return
        towns = [(k, r) for k, r in state['enemy_structs'].items() if r['t'] in TOWNS]
        armies = [r for r in state['enemy_units'].values() if now - r['seen'] <= 30 and r['w'] > 1]
        enemy_center = centroid(armies, enemy_start(obs)) if armies else enemy_start(obs)
        options = [(k, r) for k, r in towns if dist2(r, enemy_center) > 1225]
        if not options:
            return
        key, rec = min(options, key=lambda kr: (-dist2(kr[1], enemy_center), kr[0]))
        roaches = [u for u in army if u['unit_type'] == 110 and hp_frac(u) >= 0.8 and free(ctx, u)]
        roaches.sort(key=lambda u: (dist2(u, rec), u['tag']))
        if len(roaches) < 6:
            return
        state['raid'] = {'tags': [u['tag'] for u in roaches[:6]], 'id': key, 'x': rec['x'], 'y': rec['y'], 'at': now}
        for u in roaches[:6]:
            state['roles'][str(u['tag'])] = 'raid'
        raid = state['raid']
    members = [ctx['by_tag'][t] for t in raid['tags'] if t in ctx['by_tag']]
    if not members:
        state['raid'] = None
        return
    loc = centroid(members, raid)
    enemies = local_enemies(obs, state, loc, 12)
    ratio = force_ratio(members, enemies)
    done = raid['id'] not in state['enemy_structs'] and dist2(loc, raid) <= 49
    if ratio < 1.0 or done or now - raid['at'] > 120:
        for u in members:
            state['roles'][str(u['tag'])] = 'reinforce'
        state['raid'] = None
        state['raid_after'] = now + 60
        return
    goal = pt(obs, raid['x'], raid['y'])
    budget = {}
    for u in members:
        near = [e for e in obs['enemy_units'] if dist2(e, u) <= 100]
        workers = [e for e in near if e['unit_type'] in WORKER_TYPES]
        if workers:
            command(ctx, state, out, u, 'attack', unit_target(nearest(workers, u)), False)
        elif near:
            fight_unit(obs, state, ctx, out, u, near, point_of(nearest(near, u)), budget)
        else:
            command(ctx, state, out, u, 'attack', goal, False)


def hunt_actions(obs, state, ctx, out, army):
    """End game: a second group sweeps unexplored sites while the main army hunts another."""
    hunt = state['hunt']
    if state['phase'] != 'end_game' or state['army_mode'] != 'attack' or state['enemy_structs']:
        if hunt:
            for t in hunt['tags']:
                state['roles'][str(t)] = 'reinforce'
            state['hunt'] = None
        return
    if hunt is None:
        main = [u for u in army if state['roles'].get(str(u['tag'])) == 'army']
        if sum(ARMY_SUPPLY.get(u['unit_type'], 0) for u in main) < 40:
            return
        half = sorted(main, key=lambda u: u['tag'])[::2]
        state['hunt'] = {'tags': [u['tag'] for u in half], 'site': None}
        for u in half:
            state['roles'][str(u['tag'])] = 'hunt'
        hunt = state['hunt']
    members = [ctx['by_tag'][t] for t in hunt['tags'] if t in ctx['by_tag']]
    if not members:
        state['hunt'] = None
        return
    loc = centroid(members, obs['map']['center'])
    site = hunt['site']
    if site is None or dist2(loc, site) <= 49:
        if site is not None:
            state['searched'][site['id']] = state['now']
        main_target = state['target']
        options = [s for s in obs['map']['expansions'] if site_key(s) not in state['searched']
                   and not (main_target and main_target.get('id') == site_key(s))
                   and not any(dist2(t, s) <= 49 for t in ctx['towns_all'])]
        if not options:
            state['searched'] = {}
            return
        best = min(options, key=lambda s: (dist2(s, loc), s['x'], s['y']))
        hunt['site'] = {'id': site_key(best), 'x': best['x'], 'y': best['y']}
        site = hunt['site']
    budget = {}
    for u in members:
        near = [e for e in obs['enemy_units'] if dist2(e, u) <= 100 and (weight(e) > 0 or e['is_structure'] or e['unit_type'] in WORKER_TYPES)]
        if near:
            fight_unit(obs, state, ctx, out, u, near, point_of(nearest(near, u)), budget)
        else:
            command(ctx, state, out, u, 'attack', pt(obs, site['x'], site['y']), False)


def army_actions(obs, state):
    ctx = obs['ctx']
    out = []
    army = army_units(ctx, state)
    main = [u for u in army if state['roles'].get(str(u['tag'])) == 'army'] or army
    center = army_center(main, ctx['notes']['staging'])
    update_army_mode(obs, state, ctx, main, center)
    assign_army_roles(obs, state, ctx)
    army = army_units(ctx, state)
    raid_actions(obs, state, ctx, out, army)
    hunt_actions(obs, state, ctx, out, army)
    army = army_units(ctx, state)
    main = [u for u in army if state['roles'].get(str(u['tag'])) == 'army'] or army
    center = army_center(main, ctx['notes']['staging'])
    control_army(obs, state, ctx, out, army, center)
    overseer_actions(obs, state, ctx, out, center)
    return result(state, out)


CONDITIONS = {}
ACTIONS = {'observe_world': observe_world, 'plan_strategy': plan_strategy, 'macro_actions': macro_actions,
           'worker_actions': worker_actions, 'queen_actions': queen_actions, 'scout_actions': scout_actions,
           'army_actions': army_actions}
