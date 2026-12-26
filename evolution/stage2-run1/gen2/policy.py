"""stage2-run1-gen2: defend-first fast macro against the CheatInsane Zerg AI.

Editing parent stage1-league1-gen5 (1-7 against CheatInsane Zerg; its one win came
from holding the AI's ling/bane attacks at home and counterattacking at 7:20). Changes (plan
S1-S8), everything else is the parent's code:
- S1 opening: pool right after the natural and first extractor (parent 2:02-2:04 in 8/8 games),
  Roach Warren at pool completion when aggression is inferred, third hatchery at ~2:45-3:00.
- S2 economy: time/saturation drone schedule (32 by 3:20, 48 by 5:00, 66 by 7:00) with a
  defend-first army floor that stays low before 5:00 and rises steeply 6:00-9:00, the AI's push
  window; the threat part of the army need only counts enemies seen in our half before 7:00.
- S3 defence: front spines and per-base spores before the 8:00-9:30 push, more queens.
- S4 tech: two evolution chambers by ~4:45, +1/+1 then +2/+2 with the Lair.
- S5 attack doctrine: no pre-push attack into a larger remembered AI army before 9:30; relaxed
  counterattack after a won defence; maxed attack at 170; stale-gather attack fallback; base
  trade when a home fight is hopeless.
- S6 survival: remote insurance extractors from 8:00 and townhall rebuild with no townhall.
- S7 state hygiene: every new state collection pruned each tick.

Parent header (retained for history):
stage1-league1-gen5: gen4 plus a scouted mirror branch against hatch-first opponents.

Editing parent stage1-league1-gen4 (league champion: 8/8 Harder, 8/8 self-play,
8/8 league). Every gen4 rule is retained. New in gen5 (plan changes Z1-Z6), all gated on one
scouting inference so that games against pool-first opponents (the Harder AI natural starts at
94-155 s, initial ~115 s, rush-script none) run exactly the gen4 code paths:
- Z1: the enemy natural's start time is dated from its first observed build progress; a start
  at or before HATCH_FIRST_START_MAX (mirror games: 72-73 s) flags a hatch-first opponent and,
  without early aggression by 3:00, selects opening_branch 'mirror' instead of 'greedy'.
- Z2: mirror army plan: no pre-Warren Zergling floor (hatch-first flag, ~143 s on), then a
  higher army floor (MIRROR_FLOOR) realised army-first from 5:30 once 32 drones are counted, so
  the army out-sizes a floor-tracking opponent at its ~8:25 push while drones keep growing.
- Z3: mirror hold: two spine crawlers at the front base by ~7:30 and a 64-supply first launch
  until 9:30, so an opponent push at ~8:25 meets army, queens and spines on our creep;
  counterattack after a won defence is the gen4 rule.
- Z4: scouting denial: hydralisks in gather mode and home queens shoot enemy overlords and
  overseers posted over our bases (the opponent sizes its army from what it sees).
- Z5: no 6-Zergling response to a 2-Zergling scout pair of a hatch-first opponent;
  Infestation Pit and overlord speed wait until 9:30 in the mirror branch.
- Z6: the mirror branch ends (post_push, gen4 economy) once its first push is resolved or at
  MIRROR_BRANCH_END.
Pure intents only: SUCCESS means a proposal, never engine acceptance. Per-tick indexes and the
spending ledger live in obs['ctx'] (fresh every tick); every tag-keyed state map is pruned
against live units each tick. The Z4 denial is stateless (recomputed each tick).

gen4 header (retained): scouting-branched hatch-first Roach/Ravager/Hydra macro. Early
aggression inferred by 3:00 keeps the parent's army-first rules (safe branch, C2); otherwise
the gen3 economy (greedy branch, C3); C4 fixes for every branch; C5 late attack gate, C6
saturation-gated late expansions, C7 drone recovery, C8 [400,200] gas band after the Lair.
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
UPGRADES = [[2, [97], 216, 100, 100, 0, 100, 26],
            [59, [90], 1192, 100, 100, 0, 0, 30],
            [56, [90], 1189, 150, 150, 0, 0, 38],
            [134, [91], 1282, 100, 100, 0, 0, 36],
            [135, [91], 1283, 100, 100, 0, 0, 40],
            [62, [86, 100, 101], 1223, 100, 100, 0, 0, 50],
            [60, [90], 1193, 150, 150, 59, 100, 40],
            [57, [90], 1190, 225, 225, 56, 100, 42],
            [61, [90], 1194, 200, 200, 60, 101, 50],
            [58, [90], 1191, 300, 300, 57, 101, 50],
            [66, [89], 1253, 100, 100, 0, 100, 40]]
# Weapon/armor upgrades: from this game time the minimum-drone column no longer applies.
UPGRADE_DRONE_WAIVER_AT = 720
COMBAT_UPGRADES = [59, 56, 60, 57, 61, 58]
METABOLIC_BOOST = 66
# Calibration values: decaying enemy army estimate (gen3) and late attack gate (gen4 C5).
# gen4 drops gen3's 80 army-supply floor (game 06 gen3: a 67-81 supply army with
# memory 0.6-30 never launched from 650 s to 1700 s) and lowers the estimate share.
ENEMY_ESTIMATE_DECAY_SECONDS = 180
LATE_GATE_AT = 720
LATE_GATE_RETREATS = 2
LATE_GATE_ESTIMATE_SHARE = 0.6
STALE_GATHER_SECONDS = 120
STALE_GATHER_FACTOR = 0.9
BANKED_ATTACK_SUPPLY = 165
BANKED_ATTACK_MINERALS = 2000
# An attacking army away from home is recalled only by a threat >= this share of its strength.
HOME_RECALL_SHARE = 0.35
# Gas-starved mineral sink: Zerglings when gas is below the mark and minerals above it.
MINERAL_DUMP_MINERALS = 700
MINERAL_DUMP_EMERGENCY_MINERALS = 400
MINERAL_DUMP_GAS = 100
# Opening branch (gen4 C1): aggression inferred at or before this game time selects the safe
# branch. Observed: Harder one-base builds and league rush opponents 144-150 s, mirror 205-219 s.
EARLY_AGGRESSION_CUTOFF = 180
# The safe branch ends when its first push is resolved (not before SAFE_PUSH_RESOLVE_AFTER, so an
# early counterattack after a defense does not end it) or at SAFE_BRANCH_END at the latest.
SAFE_PUSH_RESOLVE_AFTER = 480
SAFE_BRANCH_END = 900
# Greedy games are relabelled post_push (same rules) after their first launch or at this time.
GREEDY_LABEL_END = 600
# Drone recovery (gen4 C7): from this time, drones below this share of the target are rebuilt.
DRONE_RECOVERY_AT = 720
DRONE_RECOVERY_SHARE = 0.75
# Late expansions (gen4 C6): bank that always allows one, and open mineral slots that block one.
LATE_EXPAND_RICH_MINERALS = 1200
LATE_EXPAND_MAX_OPEN_SLOTS = 16
LATERALS = [0, 4, -4, 7, -7, 2, -2, 9, -9]
COMPOSITIONS = {'early': {110: 1.0, 107: 0.0, 112: 0.0},
                'mid': {110: 0.50, 107: 0.35, 112: 0.0},
                'late': {110: 0.40, 107: 0.47, 112: 0.0},
                'air': {110: 0.30, 107: 0.60, 112: 0.0},
                'swarm': {110: 0.70, 107: 0.15, 112: 0.0},
                'ultra': {110: 0.35, 107: 0.45, 112: 0.0}}
RAVAGER_SHARE = {'early': 0.12, 'mid': 0.15, 'late': 0.13, 'air': 0.10, 'swarm': 0.15, 'ultra': 0.20}
ARMY_FLOOR = [[0, 0], [150, 2], [225, 8], [270, 12], [330, 22], [390, 34], [480, 50], [600, 70], [900, 90]]
# gen5 Z1: an enemy natural dated to start at or before this game time marks a hatch-first
# opponent. Observed first sightings: mirror (gen1/gen4) 72-73 s; Harder AI 94-155 s;
# initial ~115 s. A completed natural seen first only proves start <= now - 71 s.
HATCH_FIRST_START_MAX = 85
# gen5 Z2 (calibration): army floor in the mirror branch. gen4 tracked ARMY_FLOOR and
# launched at ~505 s with 45-48 army supply in the mirror (sp00 trace replay).
# Before the Roach Warren the gen4 floor (2 at 150 s, 8 at 225 s, 12 at 270 s) is met with
# Zerglings: 14 per mirror game at 2:56-3:22 that idled until the ~8:30 fight (sp00 replay); the
# mirror floor starts at 270 s, when the Warren is ready, and then rises above ARMY_FLOOR.
MIRROR_FLOOR = [[0, 0], [270, 0], [330, 18], [390, 36], [450, 48], [510, 60], [600, 72], [900, 90]]
MIRROR_ARMY_FIRST_AT = 330
MIRROR_ARMY_FIRST_DRONES = 32
# gen5 Z3 (calibration): front-base spines and the first-launch supply before MIRROR_LAUNCH_UNTIL.
MIRROR_SPINES = [[390, 1, 34], [450, 2, 38]]
MIRROR_SPINE_UNTIL = 720
MIRROR_LAUNCH_SUPPLY = 64
MIRROR_LAUNCH_UNTIL = 570
# gen5 Z5: Infestation Pit and overlord speed wait in the mirror branch until this time.
MIRROR_TECH_DEFER_UNTIL = 570
# gen5 Z6: the mirror branch hands over to post_push at the latest here.
MIRROR_BRANCH_END = 720
# gen5 Z4: scouting denial targets (Overlord, Overseer, transport forms, cocoon, siege overseer).
SCOUT_AIR_TYPES = [106, 129, 893, 128, 892, 1912]
# The gen4 watch overlord is posted 24 from our natural toward the map centre and backs off
# to ~10 from our anti-air units, so it was observed 36 from our nearest townhall (sp00 replay).
ANTI_SCOUT_RADIUS = 42
ANTI_SCOUT_HUNTERS = 3
ANTI_SCOUT_CHASE = 30
QUEEN_ANTI_SCOUT_RANGE = 8
QUEEN_ANTI_SCOUT_LEASH = 12
# ----------------------------------------------------------------------------- gen2 (S1-S6)
# S2 (calibration): drone schedule [game seconds, drones] capped by mining slots. Parent drones
# at 300 s: 15-29 (AI 27-36); at 480 s: 23-58 (AI 41-71).
DRONE_SCHEDULE = [[0, 16], [90, 19], [150, 26], [200, 32], [240, 38], [300, 48], [360, 58], [420, 66],
                  [480, 70], [600, 75], [900, 78]]
# S2 (calibration): army supply floor (mobile units and eggs, queens excluded). Low before 5:00
# (the AI's macro builds first attacked at 8:07-9:31), steep from 6:00 to meet that push.
MACRO_FLOOR = [[0, 0], [150, 1], [200, 2], [240, 4], [300, 8], [360, 14], [420, 30], [480, 56],
               [540, 80], [600, 100], [720, 120], [900, 130]]
# The safe branch (early aggression inferred) keeps a parent-like early floor, then joins.
SAFE_FLOOR = [[0, 0], [150, 2], [200, 6], [240, 10], [300, 14], [360, 20], [420, 32], [480, 56],
              [540, 80], [600, 100], [720, 120], [900, 130]]
# S2: before this time the threat part of the army need counts only enemies seen in our half.
OWN_HALF_THREAT_UNTIL = 420
# S2: aggression_hold (drone cap) ends at this time or with this many Roaches counted.
HOLD_END = 270
HOLD_END_ROACHES = 6
# S3 (calibration): front spines [time, count] at the base nearest the enemy, second front base,
# spores per mining base from SPORE_AT (also detection against Lurkers).
FRONT_SPINES = [[360, 2], [420, 3], [480, 4]]
SECOND_FRONT_SPINES = [[450, 1], [510, 2]]
SPORE_AT = 420
# S5 (calibration): attack doctrine.
PRE_PUSH_UNTIL = 600
PRE_PUSH_FACTOR = 1.3
PRE_PUSH_ESTIMATE_SHARE = 0.8
# Prior CheatInsane army strength in weight units (~resource value / 50) by game time, from the
# parent replays' AI army value (4:00 ~800, 5:00 ~1450, 6:00 2100-3150, 7:00 4200-4750,
# 8:00 4500-6250, 9:00 ~7000). Used with PRIOR_SHARE when our sightings are thinner.
ENEMY_PRIOR = [[0, 0], [240, 16], [300, 29], [360, 50], [420, 88], [480, 107], [540, 140], [600, 160]]
PRIOR_SHARE = 0.6
RELAUNCH_AFTER_RETREAT = 25
COUNTER_ENEMY_SHARE = 0.6
MAXED_ATTACK_SUPPLY = 170
STALE_ATTACK_AFTER = 600
STALE_ATTACK_SECONDS = 150
STALE_ATTACK_SUPPLY = 110
BASE_TRADE_RATIO = 2.5
BASE_TRADE_AFTER = 420
BASE_TRADE_MIN_SUPPLY = 20
BASE_TRADE_LATCH = 45
# S6 (calibration): remote insurance extractors [time, count]; more when the position collapses.
INSURANCE = [[480, 2], [600, 4], [900, 6], [1500, 8]]
INSURANCE_LOSING = 8
INSURANCE_TASK_SECONDS = 120
INSURANCE_BLOCK_SECONDS = 90
EXTRACTOR_ABILITY = 1154


# ----------------------------------------------------------------------------- utilities

def initial_state():
    return {'now': 0, 'phase': 'opening', 'roles': {}, 'builds': {}, 'build_fail': {}, 'site_block': {},
            'recent': [], 'recent_research': {}, 'enemy_structs': {}, 'enemy_units': {}, 'seen_types': {},
            'flags': {'late_natural': False, 'aggression_at': None, 'natural_seen_at': None, 'air': False,
                      'heavy_air': False, 'brood': False, 'lurker': False, 'ultra': False, 'swarm': False,
                      'mutas': 0, 'broods': 0, 'enemy_nat_start': None, 'hatch_first': False},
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
            'opening_branch': 'undecided', 'safe_push_seen': False, 'mirror_push_seen': False,
            'recovery_turn': 0,
            'insurance': {}, 'insurance_block': {}, 'peak_towns': 0, 'trade_until': 0,
            'counts': {'attacks': 0, 'retreats': 0, 'defends': 0, 'builds_failed': 0, 'expansions': 0,
                       'counterattacks': 0, 'base_trades': 0, 'stale_attacks': 0, 'insurance_issued': 0}}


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
        # gen2 S2: only enemy army seen in our half counts as aggression by value; the parent
        # flagged the AI's home army (seeds 00/05 at 209-263 s) and switched to army-first.
        enemy_value = sum(r['w'] for r in recent_units if now - r['seen'] <= 60 and in_own_half(obs, r)
                          and r['t'] not in WORKER_TYPES and r['t'] not in HARMLESS and r['t'] != QUEEN)
        own_value = sum(weight(u) for t in MOBILE for u in units_of(ctx, t)) + 0.8 * sum(weight(q) for q in units_of(ctx, QUEEN))
        early_warren = '97' in seen and seen['97'] < 180
        if flags['late_natural'] or early_warren or (now < 270 and (roaches >= 4 or lings >= 10)) or enemy_value > 1.3 * own_value + 4:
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
    """gen5 Z1: date the enemy natural once, at its first sighting; flag a hatch-first opponent.

    started is now - 71 s x observed build progress: exact for an unfinished hatchery and an
    upper bound (start <= now - 71) for a finished one, so a late first sighting can only miss
    the flag, never set it for a pool-first opponent. Inference, not a confirmed build label.
    """
    flags['enemy_nat_start'] = round(started, 1)
    flags['hatch_first'] = now < 300 and started <= HATCH_FIRST_START_MAX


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
    prune_insurance(state, alive)
    insurers = [task['worker'] for task in state['insurance'].values()]
    roles = {}
    for key, role in state['roles'].items():
        tag = int(key)
        if tag not in alive:
            continue
        if role == 'builder' and tag not in builders:
            continue
        if role == 'insurance' and tag not in insurers:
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
    update_flags(obs, state, ctx)
    base_sites(obs, state, ctx)
    assess_bases(obs, state, ctx)
    home_threat(obs, state, ctx)
    state['peak_towns'] = max(state['peak_towns'], len(ctx['towns']))
    return result(state, [])


# ----------------------------------------------------------------------------- strategy

def select_phase(obs, state, ctx):
    now = state['now']
    drones = drone_count(obs, state)
    remembered = [r for r in state['enemy_structs'].values()]
    if now >= 1500 or (now >= 720 and not remembered and state['searched']) or \
            (now >= 900 and not ctx['mining_bases']):
        phase = 'end_game'
    elif count_of(obs, state, 101) or (drones >= 60 and len(ctx['mining_bases']) >= 3) or now >= 720:
        phase = 'late_game'
    elif has_tech(ctx, 100) or now >= 360:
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
        # gen3: late_game is sticky. Drone losses used to drop it back to mid_game
        # (game 06 gen2: late/mid flicker at 11:40-12:25), swapping drone targets and shares.
        phase = 'late_game'
    state['phase'] = phase
    return phase


def aggression_hold(state, ctx):
    """Drone cap while an inferred early attack is still unanswered (gen2 S2).

    Parent: held from the aggression flag until 330 s whenever the floor-inclusive army need
    was positive, which kept seed 03 at 18 drones from 2:30 to 6:00. Now only the observed
    threat part of the need holds drones, and the hold ends at HOLD_END or with
    HOLD_END_ROACHES Roaches counted (set in ctx notes by compute_army_need).
    """
    flags = state['flags']
    if flags['aggression_at'] is None or state['now'] >= HOLD_END:
        return False
    if ctx['notes'].get('roach_count', 0) >= HOLD_END_ROACHES:
        return False
    return ctx['notes'].get('threat_need', 0) > 0


def drone_schedule(state, towns):
    """Scheduled drones by time (gen2 S2); two-base play stops at 38 until the third exists."""
    target = interpolate(DRONE_SCHEDULE, state['now'])
    if towns < 3:
        target = min(target, 38)
    return int(target)


def drone_target(obs, state, ctx):
    towns = count_of(obs, state, 86)
    target = drone_schedule(state, towns)
    if state['phase'] in ['late_game', 'end_game'] and len(ctx['mining_bases']) >= 5 and obs['minerals'] < 300:
        target = max(target, 80)
    slots = sum(b['ideal'] for b in ctx['bases'] if b['ready'])
    slots += 3 * len([g for g in home_extractors(ctx) if g['build_progress'] >= 1 and g['vespene_contents'] > 0])
    in_progress = len([b for b in ctx['bases'] if not b['ready'] and b['resource']]) + active_build_count(state, 86)
    slots += 8 + 10 * in_progress
    target = min(target, max(16, slots))
    if aggression_hold(state, ctx) or (ctx['threat_strength'] > 0 and ctx['notes'].get('home_unfavorable')):
        target = min(target, max(22, len(units_of(ctx, DRONE))))
    return target


def mirror_floor_active(state):
    """gen5 Z2: the mirror floor applies in the mirror branch, and from the hatch-first sighting
    (~143 s) until the 3:00 decision unless early aggression was already inferred."""
    if mirror_branch(state):
        return True
    flags = state['flags']
    return state.get('opening_branch') == 'undecided' and flags.get('hatch_first') and flags['aggression_at'] is None


def army_floor(state):
    """Planned army supply by time (gen2 S2): defend-first macro floor, safe floor after aggression.

    The mirror branch never triggered against CheatInsane (hatch_first false in 8/8 parent games)
    and keeps its own table; ARMY_FLOOR is retained only for reference by older analyses.
    """
    if mirror_floor_active(state):
        return interpolate(MIRROR_FLOOR, state['now'])
    if state['flags']['aggression_at'] is not None:
        return interpolate(SAFE_FLOOR, state['now'])
    return interpolate(MACRO_FLOOR, state['now'])


def in_own_half(obs, rec):
    """Nearer our start than the enemy start (public start locations)."""
    return dist2(rec, obs['map']['start']) < dist2(rec, enemy_start(obs))


def threat_strength_for_need(obs, state):
    """Remembered enemy army value used for the threat part of the army need (gen2 S2).

    Before OWN_HALF_THREAT_UNTIL only enemies seen in our half count: the parent counted the
    AI army sitting at its own natural, which put every larva into army and kept our drones at
    23-31 at 5:00 while the AI did not attack until 8:07-9:31 in its macro builds.
    """
    if state['now'] >= OWN_HALF_THREAT_UNTIL:
        return enemy_army_strength(state, 60, 0.3)
    now = state['now']
    total = 0
    for rec in state['enemy_units'].values():
        if now - rec['seen'] > 60 or rec['t'] in WORKER_TYPES or rec['t'] in HARMLESS:
            continue
        if not in_own_half(obs, rec):
            continue
        total += rec['w'] * (0.3 if rec['t'] == QUEEN else 1.0)
    return total


def mirror_army_first(obs, state, drones):
    """gen5 Z2: in the mirror branch a floor-only army need is served before drones.

    gen4 alternates larvae between army and drones on a floor-only need, which is why its
    mirror army trailed its own floor (7:00: ~30-37 army supply against a 39 floor). From
    MIRROR_ARMY_FIRST_AT with MIRROR_ARMY_FIRST_DRONES counted, the mirror branch fills the
    floor first; drones resume as soon as the floor (army + eggs) is met.
    """
    return mirror_branch(state) and state['now'] >= MIRROR_ARMY_FIRST_AT and drones >= MIRROR_ARMY_FIRST_DRONES


def own_army_strength(ctx):
    return sum(weight(u) for t in MOBILE for u in units_of(ctx, t) if u['build_progress'] >= 1)


def compute_army_need(obs, state, ctx):
    supply = own_supply_army(ctx)
    eggs = 0
    for typ in [110, 107, 112]:
        eggs += eggs_for(obs, ctx, typ) * 2
    eggs += eggs_for(obs, ctx, 105) * 0.5
    floor = army_floor(state)
    enemy = threat_strength_for_need(obs, state)
    ctx['notes']['roach_count'] = count_of(obs, state, 110) + count_of(obs, state, 688)
    ctx['notes']['army_floor'] = floor
    queens = sum(weight(q) for q in units_of(ctx, QUEEN))
    statics = sum(weight(s) for s in ready_units(ctx, 98))
    own = own_army_strength(ctx) + eggs + 0.6 * queens + 0.5 * statics
    requirement = 1.25 * enemy if state['now'] < 600 else 1.1 * enemy
    need = max(floor - (supply + eggs), requirement - own)
    ctx['notes']['army_need'] = need
    ctx['notes']['floor_need'] = floor - (supply + eggs)
    # The threat part comes from observed/remembered enemy strength; the floor part is a
    # time-based insurance level and must not starve drone production on its own.
    ctx['notes']['threat_need'] = requirement - own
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

    A depleted extractor stays on the map as a unit with vespene_contents 0; it must not
    count toward the gas target (gen2 game 06: 8 extractors counted, 4 live, gas 9-53 and
    minerals 700-4500 from 20:00 while no replacement extractor was ever requested).
    """
    return [g for g in home_extractors(ctx) if g['build_progress'] < 1 or g['vespene_contents'] > 0]


def home_extractors(ctx):
    """Own extractors next to an own townhall; gen2 S6 remote insurance extractors are excluded."""
    return [g for g in units_of(ctx, 88) if not remote_structure(ctx, g)]


def remote_structure(ctx, u):
    """No own townhall (any build progress) within 12 of the structure."""
    return not any(dist2(t, u) <= 144 for t in ctx['towns_all'])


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


def update_opening_branch(state):
    """Opening branch from scouting (gen4 C1); one scalar, transitions only forward.

    'safe': aggression was inferred at or before EARLY_AGGRESSION_CUTOFF (late enemy natural,
    early Roach Warren, early enemy army). The parent's army-first rules then run until the
    first attack launches; gen3's greedy economy lost exactly these Harder seeds (games 05/06:
    41 vs 48.5 army supply at 505 s, launch 555 s vs 505-525 s).
    'greedy': no aggression by the cutoff; gen3's economy (8-0 against the parent mirror).
    'undecided' (before the cutoff) uses the greedy rules. 'post_push': the greedy/gen3
    economy and research rules for the rest of the game. A safe game becomes post_push once its
    first push is resolved (the army was attacking at or after SAFE_PUSH_RESOLVE_AFTER and has
    left attack mode) or at SAFE_BRANCH_END; in the parent's safe-seed wins the first push
    lasted until victory with army-first reinforcement. Greedy games are labelled post_push
    after their first launch or at GREEDY_LABEL_END (same rules, trace label only).
    """
    branch = state.get('opening_branch', 'undecided')
    now = state['now']
    launched = state['counts']['attacks'] >= 1
    if branch == 'safe':
        if state['army_mode'] == 'attack' and now >= SAFE_PUSH_RESOLVE_AFTER:
            state['safe_push_seen'] = True
        resolved = state.get('safe_push_seen') and state['army_mode'] != 'attack'
        if resolved or now >= SAFE_BRANCH_END:
            branch = 'post_push'
    elif branch == 'mirror':
        branch = mirror_branch_progress(state, now)
    elif branch != 'post_push' and (launched or now >= GREEDY_LABEL_END):
        branch = 'post_push'
    elif branch in ['undecided', 'greedy']:
        aggression = state['flags']['aggression_at']
        if branch == 'undecided' and aggression is not None and aggression <= EARLY_AGGRESSION_CUTOFF:
            branch = 'safe'
        elif branch == 'undecided' and now >= EARLY_AGGRESSION_CUTOFF:
            # gen5 Z1: a hatch-first opponent without early aggression gets the mirror branch.
            branch = 'mirror' if state['flags'].get('hatch_first') else 'greedy'
    state['opening_branch'] = branch
    return branch


def mirror_branch_progress(state, now):
    """gen5 Z6: the mirror branch lasts until its first push is resolved or MIRROR_BRANCH_END.

    Like the safe branch, an attack seen at or after SAFE_PUSH_RESOLVE_AFTER that has ended
    (army back in gather/defend/retreat) resolves it; a counterattack after a won home defence
    is such an attack. The branch never reverts.
    """
    if state['army_mode'] == 'attack' and now >= SAFE_PUSH_RESOLVE_AFTER:
        state['mirror_push_seen'] = True
    resolved = state.get('mirror_push_seen') and state['army_mode'] != 'attack'
    if resolved or now >= MIRROR_BRANCH_END:
        return 'post_push'
    return 'mirror'


def safe_branch(state):
    return state.get('opening_branch') == 'safe'


def mirror_branch(state):
    """gen5: the mirror branch uses the greedy (gen3) rules plus the Z2-Z5 additions."""
    return state.get('opening_branch') == 'mirror'


def safe_gas_schedule(obs, state, ctx, drones):
    """Parent (gen1) extractor schedule used by the safe branch: 2 at Warren + 21 drones."""
    want = 0
    if count_of(obs, state, 86) >= 2 or drones >= 17:
        want = 1
    if count_of(obs, state, 97) and drones >= 21:
        want = 2
    if drones >= 30 and count_of(obs, state, 100):
        want = 4
    return want


def greedy_gas_schedule(obs, state, ctx, drones):
    """gen3 extractor schedule: the second extractor waits for Lair, aggression or 30 drones.

    Evidence (parent traces, seeds 1-8): with two extractors from ~3:30 the parent banked
    400-700 gas from 4:00 to 9:00 while minerals stayed under 150 and 6-13 larvae idled.
    """
    want = 0
    if count_of(obs, state, 86) >= 2 or drones >= 17:
        want = 1
    lair = count_of(obs, state, 100)
    if count_of(obs, state, 97) and (lair or drones >= 30 or state['flags']['aggression_at'] is not None):
        want = 2
    if drones >= 34 and lair:
        want = 4
    return want


def gas_target(obs, state, ctx):
    """Live extractor count wanted: branch opening schedule, then the shared late schedule.

    gen3: the count excludes depleted extractors, and 10 are wanted on >=5 mining bases.
    """
    drones = drone_count(obs, state)
    safe = safe_branch(state)
    if safe:
        want = safe_gas_schedule(obs, state, ctx, drones)
    else:
        want = greedy_gas_schedule(obs, state, ctx, drones)
    if drones >= 44 and len(ctx['resource_bases']) >= 3:
        want = max(want, 6)
    if drones >= 58:
        want = max(want, 8)
    if drones >= 64 and len(ctx['mining_bases']) >= 5:
        want = max(want, 10)
    if aggression_hold(state, ctx):
        want = min(want, 2)
    if obs['vespene'] > (600 if safe else 400):
        # Banked gas: do not spend drones and 25 minerals on another extractor yet.
        want = min(want, extractor_count(obs, state, ctx))
    return want


def queen_target(obs, state, ctx):
    """gen2 S3: one queen per townhall, +1 creep/defence queen from 2:00, +1 at 5:00 and 7:00.

    Queens cost no larva and transfuse on creep; the parent capped them at 3 while any army
    need (time floor included) existed before 5:00. The cap now applies only to an observed
    threat need, when larvae go to Zerglings/Roaches first anyway.
    """
    towns = len([t for t in ctx['towns_all'] if t['build_progress'] >= 0.6])
    now = state['now']
    target = towns + (1 if now >= 120 else 0) + (1 if now >= 300 else 0) + (1 if now >= 420 else 0)
    if ctx['notes'].get('threat_need', 0) > 4 and now < 240:
        target = max(min(target, 3), towns)
    if state['flags']['air']:
        target += 1
    return min(8, target)


def gas_bank_band(obs, state, ctx):
    """[high, low] gas bank thresholds for the current tech stage (calibration values).

    high: above it (with minerals short) gas workers drop to 1 per extractor, above 2*high to 0.
    low: below it, or with minerals > 900, every extractor is refilled to 3.
    Before Lair the only gas spends are Roaches (25) and the Lair (100); after the Lair the
    Glial/+1/Hydra Den/Hydra/Ravager demand is larger.
    gen4 C8: one [400,200] band from the Lair on. gen3's [700,350] band from Hive or 13:00
    left 400-800 gas banked with 15-375 minerals in game 06 (780-1500 s); the largest single
    late gas cost (+3, 300) still fits under 400, and a reservation larger than the bank drops
    the bank below the low mark, which refills the extractors.
    """
    if count_of(obs, state, 100) or count_of(obs, state, 101):
        return [400, 200]
    if state['flags']['aggression_at'] is not None and state['now'] < 330:
        return [300, 125]
    return [175, 75]


def update_gas_staffing(obs, state, ctx):
    """Hysteresis on workers per extractor (state['gas_per'] in 0..3).

    Gas is thinned only while it is banked AND minerals are the bottleneck; it is restored
    as soon as the bank falls under the stage's low mark or minerals pile up, so a pending
    Lair/research/Roach gas cost refills the extractors instead of stalling.
    The safe branch keeps the parent hysteresis (full extractors for the Roach timing).
    """
    if safe_branch(state):
        update_safe_gas_staffing(obs, state, ctx)
        return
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


def update_safe_gas_staffing(obs, state, ctx):
    """Parent (gen1) hysteresis: 2 per extractor only while gas is banked and minerals starve."""
    per = state['gas_per']
    if obs['vespene'] > 600 and obs['minerals'] < 300:
        per = 2
    elif obs['vespene'] < 300 or obs['minerals'] > 1000 or per < 2:
        per = 3
    state['gas_per'] = per
    ctx['notes']['gas_band'] = None
    ctx['notes']['gas_per'] = per


def update_enemy_estimate(obs, state, ctx):
    """Decaying peak of the remembered enemy army value (one scalar record, never grows).

    The 60 s unit memory forgets armies that left vision, so late attacks were launched at
    64-73 army supply into a 170-199 supply enemy (gen2 game 06, 15:45-22:30, six
    attack->retreat cycles). The estimate keeps the larger of the current memory and the
    previous estimate decayed by dt/ENEMY_ESTIMATE_DECAY_SECONDS per tick (~exp decay).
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
    ctx['notes']['opening_branch'] = update_opening_branch(state)
    update_enemy_estimate(obs, state, ctx)
    compute_army_need(obs, state, ctx)
    ctx['notes']['drone_target'] = drone_target(obs, state, ctx)
    ctx['notes']['gas_target'] = gas_target(obs, state, ctx)
    ctx['notes']['queen_target'] = queen_target(obs, state, ctx)
    ctx['notes']['composition'] = composition_key(state)
    ctx['notes']['staging'] = staging_point(obs, state, ctx)
    update_gas_staffing(obs, state, ctx)
    return result(state, [])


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


def mirror_front_spines(obs, state, ctx):
    """gen5 Z3: spines wanted at the front base while the mirror branch lasts (calibration).

    The opponent's first push (gen4 mirror: ~505 s, 45-48 army supply) targets our nearest
    townhall; spines 6 tiles toward the enemy start add 300 HP / 25+5 armored damage each to
    the home defence it does not count in its own attack gate (only mobile units are remembered).
    """
    if not mirror_branch(state) or state['now'] >= MIRROR_SPINE_UNTIL:
        return 0
    drones = drone_count(obs, state)
    want = 0
    for row in MIRROR_SPINES:
        if state['now'] >= row[0] and drones >= row[2]:
            want = row[1]
    return want


def front_bases(obs, ctx):
    """Ready resource bases ordered nearest the enemy start first."""
    enemy = enemy_start(obs)
    bases = [b for b in ctx['bases'] if b['ready'] and b['resource']]
    return sorted(bases, key=lambda b: (dist2(b, enemy), b['tag']))


def push_defense_spines(obs, state, ctx, base):
    """gen2 S3: spines before the AI's 8:00-9:30 push at the two bases nearest the enemy.

    Parent home fights at 8:07-9:31 lost 6,600-9,275 value against 1,600-2,900 with at most one
    spine per base. Spines cost no supply, which matters against a maxed opponent. Calibration:
    FRONT_SPINES for the nearest base, SECOND_FRONT_SPINES for the next one (not the main when
    three or more bases exist). Needs 36 drones so the economy is not cut for static defence.
    """
    if drone_count(obs, state) < 36 or len(ctx['towns']) < 2:
        return 0
    order = front_bases(obs, ctx)
    if len(order) >= 3:
        main = nearest(ctx['towns'], obs['map']['start'])
        order = [b for b in order if main is None or b['tag'] != main['tag']] or order
    now = state['now']
    if order and order[0]['tag'] == base['tag']:
        return int(lookup_step(FRONT_SPINES, now))
    if len(order) >= 2 and order[1]['tag'] == base['tag']:
        return int(lookup_step(SECOND_FRONT_SPINES, now))
    return 0


def lookup_step(table, x):
    """Step lookup: value of the last row whose key is <= x (0 before the first row)."""
    value = 0
    for row in table:
        if x >= row[0]:
            value = row[1]
    return value


def static_wanted(obs, state, ctx):
    """[(type, base, wanted)] for spines and spores."""
    wanted = []
    flags = state['flags']
    natural = own_natural(obs, state)
    front = front_base(obs, ctx) if mirror_branch(state) else None
    for b in ctx['bases']:
        if not b['ready']:
            continue
        spines = 0
        spores = 0
        if flags['aggression_at'] is not None and state['now'] < 420 and natural and dist2(b, natural) <= 49:
            spines = 2 if sum(1 for r in state['enemy_units'].values() if r['t'] == 110) >= 6 else 1
        if b['threat'] > 0 and b['threat'] > b['defense'] and state['now'] < 600:
            spines = max(spines, 1)
        if obs['minerals'] > 1500 and obs['supply_used'] >= 185 and b['resource']:
            spines = max(spines, 2)
        if b['ideal'] >= 8 and (flags['air'] or flags['lurker']):
            spores = 2 if flags['mutas'] >= 8 else 1
        if b['ideal'] >= 8 and b['resource'] and state['now'] >= SPORE_AT:
            # gen2 S3: one spore per mining base before the push (AI Spire 6:13-8:18, Lurker
            # Den 5:12-8:33 in the parent games); it also detects burrowed Lurkers.
            spores = max(spores, 1)
        if front is not None and b['tag'] == front['tag']:
            spines = max(spines, mirror_front_spines(obs, state, ctx))
        if b['resource']:
            spines = max(spines, push_defense_spines(obs, state, ctx, b))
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
    """Free supply (including pending overlords) to keep ahead of production.

    Parent margins 3/4/6/10/16 left 6-23 s of supply block by 10:00 in every Harder game
    (blocks at 0:34-0:40, 3:25-3:30, 5:12-5:50, 8:20). An overlord takes 18 s; with 2-3
    injected hatcheries production reaches ~0.4 supply/s at 30-60 supply. Calibration values.
    Safe branch (gen4 C2): the parent margins. Replaying the parent's games 04-06 showed the
    gen3 margin (4 at 20-30 used, 8/12 above) spending the 3:05 overlord minerals on Zerglings
    and later Roach minerals on extra overlords.
    """
    used = obs['supply_used']
    if safe_branch(state):
        if obs['supply_cap'] <= 12:
            return 3
        if used < 20:
            return 4
        if used < 60:
            return 6
        if used < 120:
            return 10
        return 16
    if obs['supply_cap'] <= 12:
        return 4
    if used < 30:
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
    """Ordered structure requests derived from the build order and tech schedule."""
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
    if towns < 2 and drones >= 14:
        expand = True
    if placed == 0 and active_build_count(state, 86) == 0 and units_of(ctx, DRONE):
        # gen2 S6: no townhall left: rebuild one with any surviving drone.
        expand = True
        ctx['notes']['rebuild_town'] = True
    early_lings = any(r['t'] == 105 and now - r['seen'] < 30 and dist2(r, obs['map']['start']) < 3600
                      for r in state['enemy_units'].values())
    if not count_of(obs, state, 89) and pool_due(state, placed, drones, early_lings):
        plan.append(['pool', 89])
    live_gas = extractor_count(obs, state, ctx)
    if live_gas < ctx['notes']['gas_target'] and (placed >= 2 or now >= 120):
        plan.append(['gas', 88])
    if has_tech(ctx, 89) and not count_of(obs, state, 97) and (drones >= 20 or flags['aggression_at'] is not None or now >= 170):
        plan.append(['warren', 97])
    if third_base_due(obs, state, ctx, towns, resource_towns, drones, hold):
        expand = True
    if expand:
        plan.insert(0, ['expand', 86])
    if lair_due(obs, state, ctx, drones, hold):
        plan.append(['lair', 100])
    evo1_drones = 30 if safe_branch(state) else 28
    if count_of(obs, state, 90) < 1 and drones >= evo1_drones and count_of(obs, state, 100) and not hold:
        plan.append(['evo1', 90])
    if has_tech(ctx, 100) and not count_of(obs, state, 91) and (drones >= 36 or flags['air']):
        plan.append(['den', 91])
    # gen2 S4: the second evolution chamber no longer waits for the Hydralisk Den/10:00
    # (parent: AI 8-10 upgrades by 10:00 against our 0-6).
    if count_of(obs, state, 90) == 1 and drones >= 38 and now >= 240 and not hold:
        plan.append(['evo2', 90])
    if resource_towns < 4 and drones >= 46 and towns >= 3 and not ctx['threat_point'] and not expand:
        plan.append(['expand', 86])
        expand = True
    if has_tech(ctx, 100) and not count_of(obs, state, 94) and drones >= 55 and len(ctx['mining_bases']) >= 3 \
            and not mirror_tech_deferred(state):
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


def pool_due(state, placed, drones, early_lings):
    """gen2 S1: the pool follows the natural hatchery (and first extractor) instead of 16 drones.

    Parent: (placed >= 2 and drones >= 16) or 105 s, which started every pool at 2:02-2:04;
    the AI's 0:47 pool then killed our natural at 3:05 (seed 04) before our first Zergling.
    """
    if early_lings:
        return True
    if placed >= 2 and drones >= 15:
        return True
    return state['now'] >= 80


def third_base_due(obs, state, ctx, towns, resource_towns, drones, hold):
    """gen2 S1: third hatchery at ~2:45-3:00 (parent 4:15-8:53).

    Requires the pool, 20 drones, 150 s, no live home threat and no aggression hold. After
    inferred early aggression (safe branch) it also waits for 6 Roaches or 270 s without a
    home threat in the last 20 s, because the ling/bane AI builds attacked at 3:05-3:49.
    """
    if towns != 2 or resource_towns >= 3 or not has_tech(ctx, 89):
        return False
    if drones < 20 or state['now'] < 150 or hold or ctx['threat_point']:
        return False
    if state['flags']['aggression_at'] is not None:
        quiet = state['now'] - state['threat_last'] >= 20
        return quiet and (state['now'] >= 270 or ctx['notes'].get('roach_count', 0) >= 6)
    return True


def mirror_tech_deferred(state):
    """gen5 Z5: Infestation Pit and overlord speed wait in the mirror branch until 9:30.

    gen4 mirror games started the Pit at 7:59-8:51 and overlord speed finished at 8:33, 200
    minerals/200 gas that did not fight in the 8:25-10:00 engagement that decided each game.
    """
    return mirror_branch(state) and state['now'] < MIRROR_TECH_DEFER_UNTIL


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


def lair_due(obs, state, ctx, drones, hold):
    """Lair once the Roach Warren is done and 26 drones are counted.

    The parent also required 4 Roaches, which delayed the Lair to 6:31-8:14 while 400-700 gas
    sat in the bank. The Roach requirement is kept only when early aggression was inferred.
    Safe branch (gen4 C2): the parent rule (4 Roaches counted, 26 drones, no hold).
    """
    if not has_tech(ctx, 97) or count_of(obs, state, 100) or hold or drones < 26:
        return False
    if safe_branch(state):
        return count_of(obs, state, 110) >= 4
    if state['now'] < 210:
        return False
    roaches = count_of(obs, state, 110) + count_of(obs, state, 688)
    if state['flags']['aggression_at'] is not None and roaches < 4:
        return False
    return True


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
        # Never before 10:00, so the 8-10 minute Roach/Hydra timing keeps its gas.
        return None
    if upgrade == 2:
        # Safe branch keeps the parent's 6-Roach Glial gate; otherwise gen3's 4 Roaches+Ravagers.
        if safe_branch(state) and count_of(obs, state, 110) < 6:
            return None
        if count_of(obs, state, 110) + count_of(obs, state, 688) < 4:
            return None
    if upgrade in [134, 135] and count_of(obs, state, 107) < 4:
        return None
    if upgrade == 62 and mirror_tech_deferred(state):
        return None
    actors = [u for t in producers for u in ready_units(ctx, t) if not u['orders'] and free(ctx, u)]
    if upgrade == 62:
        actors = [u for u in actors if len(ctx['towns']) >= 3]
    return actors[0] if actors else None


def research_blocked(state, ctx):
    """Research pauses only for an observed danger, not for the time-based army floor.

    The parent paused on army_need > 8, which includes the time floor (34 supply at 6:30,
    50 at 8:00) and so held +1/Glial back for minutes (game 05: 0 upgrades by 10:00).
    threat_need is the enemy-strength part of the army need (1.25x remembered enemy value).
    Safe branch (gen4 C2): the parent gate (army_need > 8, floor included) until the push.
    """
    if ctx['notes'].get('home_unfavorable'):
        return True
    if safe_branch(state):
        return ctx['notes'].get('army_need', 0) > 8
    if state['now'] >= 540:
        # gen3: from 9:00 only an unfavorable home fight pauses research; remembered enemy
        # strength no longer does (gen2 game 06: +2 missile 19:16 vs the enemy's 3/3 at 17:49).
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


def manage_morphs(obs, state, ctx, out):
    comp = ctx['notes']['composition']
    army_supply = ctx['notes']['army_supply']
    if has_tech(ctx, 97) and state['now'] >= 280:
        ravagers = count_of(obs, state, 688)
        roaches = len(ready_units(ctx, 110))
        desired = int(RAVAGER_SHARE[comp] * max(army_supply, 10) / 3)
        if state['phase'] == 'early_game':
            desired = min(desired, 4, roaches // 5)
        if ravagers < desired and roaches >= 5:
            safe = [r for r in ready_units(ctx, 110) if hp_frac(r) >= 0.8 and free(ctx, r)
                    and not any(dist2(e, r) <= 100 for e in obs['enemy_units'] if threat_to_ground(e))
                    and state['roles'].get(str(r['tag'])) not in ['scout', 'raid']]
            safe.sort(key=lambda r: (dist2(r, obs['map']['start']), r['tag']))
            if safe:
                train(obs, state, ctx, out, safe[0], 688, False)
    if has_tech(ctx, 100):
        want = 1 if ctx['notes']['army_supply'] >= 16 else 0
        if state['flags']['lurker'] or ctx['notes']['army_supply'] >= 80:
            want = 2
        if state['phase'] in ['late_game', 'end_game']:
            want = max(want, 2)
        if count_of(obs, state, 129) < want:
            staging = ctx['notes']['staging']
            overlords = [o for o in ready_units(ctx, OVERLORD) if free(ctx, o) and hp_frac(o) > 0.8
                         and state['ovi_posts'].get(str(o['tag'])) not in ['enemy_natural', 'enemy_watch']]
            overlords.sort(key=lambda o: (dist2(o, staging), o['tag']))
            if overlords:
                train(obs, state, ctx, out, overlords[0], 129, False)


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
    lings = count_of(obs, state, 105)
    if not has_tech(ctx, 89):
        return 0
    near_lings = sum(1 for r in state['enemy_units'].values() if r['t'] == 105 and dist2(r, obs['map']['start']) < 2500)
    early_threat = state['now'] < 240 and near_lings >= 1
    if state['flags'].get('hatch_first') and near_lings < 3:
        # gen5 Z5: a hatch-first opponent's 2-Zergling scout pair is not an attack; the six
        # response Zerglings (300 minerals at ~3:20) went into drones' place in every mirror game.
        early_threat = False
    if early_threat and lings < 6 and not has_tech(ctx, 97):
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
    # Safe branch (gen4 C2): no gas-blocked drone substitution and no Zergling sink, as in the parent.
    greedy_rules = not safe_branch(state)
    recovery = economy_recovery_due(obs, state, ctx, drones, target)
    floor_turn = 0
    for larva in larvae:
        if lings > 0:
            if train(obs, state, ctx, out, larva, 105, False):
                lings -= 2
                continue
        unit = choose_army_unit(obs, state, ctx)
        army_first = unit is not None and (need > 0 or emergency)
        if army_first and not emergency and drones < target and not aggression_hold(state, ctx):
            if recovery:
                # Drone recovery alternates across ticks (one scalar), so a mineral trickle that
                # affords one unit per tick still yields drones and army in turn.
                army_first = state['recovery_turn'] == 1
            elif threat_need <= 0 and not mirror_army_first(obs, state, drones):
                # Floor-only need: alternate larvae between army and drones.
                floor_turn += 1
                army_first = floor_turn % 2 == 1
        if drones >= target and unit is not None and unit != 105:
            army_first = True
        if obs['supply_used'] >= 198:
            break
        if army_first:
            if train(obs, state, ctx, out, larva, unit, emergency):
                need -= 2
                if recovery:
                    state['recovery_turn'] = 0
                continue
            if greedy_rules and mineral_dump_ok(obs, state, ctx, unit, emergency) and \
                    train(obs, state, ctx, out, larva, 105, emergency):
                need -= 1
                ctx['notes']['mineral_dump'] = ctx['notes'].get('mineral_dump', 0) + 1
                continue
            if emergency or (need > 6 and not (greedy_rules and gas_blocked_surplus(obs, ctx, unit))):
                break
        if drones < target:
            if train(obs, state, ctx, out, larva, DRONE, False):
                drones += 1
                if recovery:
                    state['recovery_turn'] = 1
                continue
            break
        if unit is not None and unit != 105 and train(obs, state, ctx, out, larva, unit, False):
            continue
        if greedy_rules and mineral_dump_ok(obs, state, ctx, unit, False) and \
                train(obs, state, ctx, out, larva, 105, False):
            ctx['notes']['mineral_dump'] = ctx['notes'].get('mineral_dump', 0) + 1
            continue
        break


# ----------------------------------------------------------------------------- gen2 S6 survival

def insurance_count(ctx):
    """Remote own extractors (no own townhall within 12): structures that keep us in the game."""
    return len([g for g in units_of(ctx, 88) if remote_structure(ctx, g)])


def position_collapsing(obs, state, ctx):
    """Two or more townhalls lost from the peak, or one townhall left after 8:00."""
    towns = len(ctx['towns'])
    if state['peak_towns'] >= 3 and towns <= state['peak_towns'] - 2:
        return True
    return state['now'] >= 480 and towns <= 1


def insurance_target(obs, state, ctx):
    """Wanted remote extractors: INSURANCE by time, INSURANCE_LOSING when collapsing.

    Parent losses ended 10:47-12:41 (one at 31:24) once every structure in our 3-4 bases died;
    a game still running at the 2,400 s limit scores 0.5 instead of 0, and every minute alive
    keeps counterattacks possible. 25 minerals and a drone each; none before 8:00.
    """
    if state['now'] < INSURANCE[0][0]:
        return 0
    if position_collapsing(obs, state, ctx):
        return INSURANCE_LOSING
    if len(units_of(ctx, DRONE)) < 20:
        return 0
    return int(lookup_step(INSURANCE, state['now']))


def insurance_sites(obs, state, ctx):
    """Public expansion sites for insurance extractors, safest first.

    Excluded: own/enemy-claimed sites, blocked sites, sites within 30 of an own townhall or 40 of
    the enemy start, sites with an enemy ground army seen within 15 in the last 20 s, and sites
    already holding two remote extractors or an open task. Ranked by distance to the nearest
    remembered enemy structure or the enemy start (largest first).
    """
    now = state['now']
    other = enemy_start(obs)
    enemy_points = [r for r in state['enemy_structs'].values()] + [other]
    remote = [g for g in units_of(ctx, 88) if remote_structure(ctx, g)]
    options = []
    for site in ctx['sites']:
        key = site['key']
        if site['own'] or site['enemy'] or key in state['insurance_block'] or key in state['insurance']:
            continue
        if any(dist2(t, site) < 900 for t in ctx['towns_all']) or dist2(site, other) < 1600:
            continue
        if len(within(remote, site, 12)) >= 2:
            continue
        danger = any(now - r['seen'] <= 20 and dist2(r, site) <= 225 and r['t'] in GROUND_ATTACKERS
                     and r['t'] not in WORKER_TYPES for r in state['enemy_units'].values())
        if danger:
            continue
        safety = min(dist2(p, site) for p in enemy_points)
        options.append([-safety, len(within(remote, site, 12)), key, site])
    options.sort(key=lambda row: (row[1], row[0], row[2]))
    return [row[3] for row in options]


def prune_insurance(state, alive):
    """Drop tasks whose drone is gone (issued: the drone became the extractor; else block the site)."""
    now = state['now']
    for key in list(state['insurance'].keys()):
        task = state['insurance'][key]
        if task['worker'] not in alive:
            if task['status'] != 'issued':
                state['insurance_block'][key] = now + INSURANCE_BLOCK_SECONDS
            state['insurance'].pop(key)
    state['insurance_block'] = {k: v for k, v in state['insurance_block'].items() if v > now}


def drop_insurance_task(state, key, block):
    task = state['insurance'].pop(key, None)
    if task is not None:
        state['roles'].pop(str(task['worker']), None)
    if block:
        state['insurance_block'][key] = state['now'] + INSURANCE_BLOCK_SECONDS


def release_insurance_drone(obs, state, ctx, out, worker):
    """A drone whose insurance task ended goes back to mining at the nearest safe ready base."""
    if worker is None or worker['unit_type'] != DRONE:
        return False
    bases = [b for b in ctx['bases'] if b['ready'] and b['ideal'] > 0 and base_safe(state, ctx, b)]
    base = nearest(bases, worker)
    if base is None:
        return False
    patch = mineral_choice(ctx, base, {})
    if patch is None:
        return False
    return command(ctx, state, out, worker, 'gather', unit_target(patch), True)


def free_geysers_at(obs, ctx, site):
    """Visible geysers with gas within 12 of the site and no own or visible enemy structure on them."""
    own_gas = units_of(ctx, 88)
    enemy_structs = [e for e in obs['enemy_units'] if e['is_structure']]
    rows = []
    for g in within(ctx['geysers'], site, 12):
        if any(dist2(e, g) <= 2 for e in own_gas) or any(dist2(e, g) <= 2 for e in enemy_structs):
            continue
        rows.append(g)
    return rows


def advance_insurance_task(obs, state, ctx, out, key, task, worker):
    now = state['now']
    if worker['unit_type'] != DRONE:
        # The tag now belongs to the morphing structure: the extractor was started.
        drop_insurance_task(state, key, False)
        return
    site = {'x': task['x'], 'y': task['y']}
    if task['status'] == 'issued':
        if has_order(worker, EXTRACTOR_ABILITY):
            hold_unit(ctx, worker, 'insurance')
            return
        if now - task['issued_at'] < 2:
            hold_unit(ctx, worker, 'insurance')
            return
        task['status'] = 'moving'
        task['tries'] += 1
        if task['tries'] >= 3:
            drop_insurance_task(state, key, True)
            release_insurance_drone(obs, state, ctx, out, worker)
            return
    away = not any(dist2(t, worker) <= 225 for t in ctx['towns_all'])
    if away and dist2(worker, site) > 100 and any(threat_to_ground(e) and dist2(e, worker) <= 64 for e in obs['enemy_units']):
        # Intercepted on the road: abandon this site for a while; the drone returns to mining.
        drop_insurance_task(state, key, True)
        release_insurance_drone(obs, state, ctx, out, worker)
        return
    geysers = free_geysers_at(obs, ctx, site)
    if geysers and dist2(worker, site) <= 400:
        geyser = min(geysers, key=lambda g: (dist2(g, worker), g['tag']))
        cost = [25, 0, 0]
        if not affordable(ctx, cost, position_collapsing(obs, state, ctx)):
            reserve(ctx, 'insurance_' + key, cost)
            hold_unit(ctx, worker, 'insurance')
            return
        if emit(ctx, out, worker, 'build', {'unit_type': 88, 'target': unit_target(geyser)}):
            spend(ctx, cost)
            task['status'] = 'issued'
            task['issued_at'] = now
            state['counts']['insurance_issued'] += 1
        return
    if dist2(worker, site) <= 16 and not geysers:
        # Arrived and no free geyser is visible (taken or depleted): try another site later.
        drop_insurance_task(state, key, True)
        release_insurance_drone(obs, state, ctx, out, worker)
        return
    command(ctx, state, out, worker, 'move', pt(obs, site['x'], site['y']), False)


def manage_insurance(obs, state, ctx, out):
    """Keep remote insurance extractors (gen2 S6). One drone task per site key."""
    now = state['now']
    tasks = state['insurance']
    for key in list(tasks.keys()):
        task = tasks[key]
        worker = ctx['by_tag'].get(task['worker'])
        if worker is None:
            continue
        if now - task['at'] > INSURANCE_TASK_SECONDS:
            drop_insurance_task(state, key, True)
            release_insurance_drone(obs, state, ctx, out, worker)
            continue
        advance_insurance_task(obs, state, ctx, out, key, task, worker)
    target = insurance_target(obs, state, ctx)
    have = insurance_count(ctx)
    ctx['notes']['insurance'] = [have, len(tasks), target]
    if target <= 0 or have + len(tasks) >= target:
        return
    reserved = 0 if position_collapsing(obs, state, ctx) else ctx['reserved_m']
    if ctx['m'] - reserved < 25:
        return
    sites = insurance_sites(obs, state, ctx)
    if not sites:
        return
    site = sites[0]
    worker = pick_builder(ctx, state, site)
    if worker is None:
        return
    tasks[site['key']] = {'worker': worker['tag'], 'x': site['x'], 'y': site['y'], 'at': now,
                          'status': 'moving', 'tries': 0}
    state['roles'][str(worker['tag'])] = 'insurance'
    command(ctx, state, out, worker, 'move', pt(obs, site['x'], site['y']), True)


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
    manage_insurance(obs, state, ctx, out)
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


def hold_unit(ctx, unit, reason):
    """Claim a unit for this tick without a new intent (its current order already does the job)."""
    if free(ctx, unit):
        ctx['used'][unit['tag']] = reason


def scout_air_near(obs, loc, radius):
    """Visible enemy overlords/overseers within radius of loc (weight 0, so the fight code ignores them)."""
    return [e for e in obs['enemy_units'] if e['unit_type'] in SCOUT_AIR_TYPES and dist2(e, loc) <= radius * radius]


def queen_anti_scout(obs, state, ctx, out, queen, home):
    """gen5 Z4: a home queen shoots an enemy overlord/overseer posted over its base.

    Mirror branch only, never during a home threat (fighting and transfuse come first) and
    after its inject. The target must be within QUEEN_ANTI_SCOUT_RANGE of the queen and within
    QUEEN_ANTI_SCOUT_LEASH of the queen's home, so the queen never walks off creep after it.
    A damaged gen4 overlord flees home and its post stays blocked for 120 s.
    """
    if not mirror_branch(state) or ctx['threat_point']:
        return False
    anchor = home or queen
    scouts = [e for e in scout_air_near(obs, queen, QUEEN_ANTI_SCOUT_RANGE)
              if dist2(e, anchor) <= QUEEN_ANTI_SCOUT_LEASH * QUEEN_ANTI_SCOUT_LEASH]
    if not scouts:
        return False
    pick = min(scouts, key=lambda e: (dist2(e, queen), e['tag']))
    if not command(ctx, state, out, queen, 'attack', unit_target(pick), False):
        hold_unit(ctx, queen, 'anti_scout')
    ctx['notes']['queen_anti_scout'] = ctx['notes'].get('queen_anti_scout', 0) + 1
    return True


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
        if queen_anti_scout(obs, state, ctx, out, queen, home):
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
        state['army_mode'] = mode
        state['mode_at'] = state['now']
        state['bad_since'] = None
        if mode == 'attack':
            state['counts']['attacks'] += 1
        if mode == 'retreat':
            state['counts']['retreats'] += 1
            state['last_retreat'] = state['now']
        if mode == 'defend':
            state['counts']['defends'] += 1
    state['mode_reason'] = reason


def attack_threshold(obs, state):
    now = state['now']
    if now < 420:
        base = 34
    elif now < 600:
        base = 48
    else:
        base = 64
    if state['flags'].get('aggression_at') is None and len([r for r in state['enemy_structs'].values() if r['t'] in TOWNS]) >= 3 and now < 420:
        base = 28
    if mirror_branch(state) and now < MIRROR_LAUNCH_UNTIL:
        # gen5 Z3: hold for the opponent's ~8:25 push (or launch with a clearly larger army);
        # the counterattack after a won home defence does not use this threshold.
        base = max(base, MIRROR_LAUNCH_SUPPLY)
    return base


def choose_target(obs, state, ctx, center):
    now = state['now']
    structs = [(k, r) for k, r in state['enemy_structs'].items()]
    if structs:
        towns = [(k, r) for k, r in structs if r['t'] in TOWNS]
        pool = towns or structs
        key, rec = min(pool, key=lambda kr: (dist2(kr[1], center), kr[0]))
        return {'kind': 'struct', 'id': key, 'x': rec['x'], 'y': rec['y']}
    other = enemy_start(obs)
    sites = sorted(obs['map']['expansions'], key=lambda s: (dist2(s, other), s['x'], s['y']))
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
    elif now - progress['at'] > 25:
        if target['kind'] == 'site':
            state['searched'][target['id']] = now
        else:
            rec = state['enemy_structs'].get(target['id'])
            if rec and now - rec['seen'] > 30:
                state['enemy_structs'].pop(target['id'])
        target = choose_target(obs, state, ctx, center)
        progress = {'best': dist2(center, target), 'at': now}
    state['progress'] = progress
    state['target'] = target
    return target


def late_attack_gate(obs, state, ctx, own, enemy_mem, required):
    """Late or after repeated retreats: compare against the decaying enemy estimate too.

    Active from LATE_GATE_AT game seconds or after LATE_GATE_RETREATS retreats. The army must
    reach required x max(remembered enemy value, LATE_GATE_ESTIMATE_SHARE x decaying peak).
    After STALE_GATHER_SECONDS in gather the factor drops to STALE_GATHER_FACTOR; maxed or
    banked armies and counterattacks after a won defense bypass this gate.
    gen4 C5: no army-supply floor beyond the normal attack threshold (gen3 required 80:
    game 06 kept a 67-81 supply army with memory 0.6-30 at home from 650 s to 1700 s), and
    the estimate share is 0.6 instead of 0.75.
    """
    now = state['now']
    active = now >= LATE_GATE_AT or state['counts']['retreats'] >= LATE_GATE_RETREATS
    ctx['notes']['late_gate_active'] = active
    if not active:
        return True
    benchmark = max(enemy_mem, LATE_GATE_ESTIMATE_SHARE * state['enemy_est']['value'])
    factor = required
    if now - state['mode_at'] >= STALE_GATHER_SECONDS:
        factor = min(factor, STALE_GATHER_FACTOR)
    ctx['notes']['late_gate_benchmark'] = benchmark
    ok = own >= factor * benchmark
    ctx['notes']['late_gate_ok'] = ok
    return ok


def pre_push_gate(state, ctx, own, enemy_mem):
    """gen2 S5: before PRE_PUSH_UNTIL a launch needs 1.3x the largest of current memory,
    0.8x the decaying peak estimate and PRIOR_SHARE x the time prior of the AI army. Parent
    launches at 7:00-8:41 into the AI army lost 1,225-1,425 vs 600-1,000 (seeds 04/05) and
    invited the AI's counter-push; replaying those observations showed the estimate near zero
    (the AI army was rarely sighted), so missing intel is replaced by the prior instead of
    being read as a weak enemy. Counterattacks, maxed and stale attacks bypass this gate.
    """
    if state['now'] >= PRE_PUSH_UNTIL:
        return True
    prior = PRIOR_SHARE * interpolate(ENEMY_PRIOR, state['now'])
    benchmark = max(enemy_mem, PRE_PUSH_ESTIMATE_SHARE * state['enemy_est']['value'], prior)
    ok = own >= PRE_PUSH_FACTOR * benchmark
    ctx['notes']['pre_push_gate'] = ok
    ctx['notes']['pre_push_benchmark'] = round(benchmark, 1)
    return ok


def counterattack_due(state, supply, own, enemy_mem):
    """gen2 S5: counterattack after a won defence (parent share 0.4, now COUNTER_ENEMY_SHARE).

    The parent's only win (seed 07) came from such a counterattack at 7:20 after the AI lost
    1,925 value attacking into our base.
    """
    if state['now'] < 270 or supply < 16 or state['defend_peak'] < 6:
        return False
    return enemy_mem < COUNTER_ENEMY_SHARE * own


def stale_attack_due(state, ctx, supply):
    """gen2 S5: a large army that has gathered for STALE_ATTACK_SECONDS attacks anyway.

    Executable without enemy intel; the attack-mode local-force check still retreats from a
    losing fight. No home threat may have been seen in the last 20 s.
    """
    now = state['now']
    if now < STALE_ATTACK_AFTER or now - state['mode_at'] < STALE_ATTACK_SECONDS:
        return False
    if supply < STALE_ATTACK_SUPPLY or now - state['threat_last'] < 20:
        return False
    return True


def base_trade_due(obs, state, ctx, army, supply, own, home_def):
    """gen2 S5: a hopeless home fight becomes a base trade.

    Hopeless: the visible threat is >= BASE_TRADE_RATIO x (army + queens/static near the
    threat), after BASE_TRADE_AFTER, with an army of BASE_TRADE_MIN_SUPPLY that is not yet in
    contact (centre > 15 from the threat) and a remembered enemy townhall to hit. Parent home
    fights at these ratios lost 6,600-9,275 value against 1,600-2,900 and then the game.
    """
    now = state['now']
    threat = ctx['threat_point']
    if threat is None or now < BASE_TRADE_AFTER or supply < BASE_TRADE_MIN_SUPPLY:
        return False
    if state['army_mode'] == 'attack' and state.get('mode_reason') == 'base_trade':
        return False
    if now < state['trade_until'] + 45:
        return False
    if not any(r['t'] in TOWNS for r in state['enemy_structs'].values()):
        return False
    statics = sum(weight(u) for u in grid_query(ctx['grid'], threat, 20) if u['unit_type'] in [QUEEN, 98, 99])
    defense = own + statics
    if ctx['threat_strength'] < BASE_TRADE_RATIO * max(1.0, defense):
        return False
    center = army_center(army, ctx['notes']['staging'])
    if dist2(center, threat) <= 225:
        return False
    ctx['notes']['base_trade_ratio'] = round(ctx['threat_strength'] / max(1.0, defense), 2)
    return True


def start_base_trade(state, supply):
    state['trade_until'] = state['now'] + BASE_TRADE_LATCH
    state['launch_supply'] = supply
    state['target'] = None
    state['counts']['base_trades'] += 1
    enter_mode(state, 'attack', 'base_trade')


def home_recall_needed(state, ctx, mode, center, own, home_def):
    """Whether a home threat pulls the army into defend.

    gather/retreat or an army already near the threat always defends. An attacking army more
    than 30 away defends only when the threat beats the home defenders AND is at least
    HOME_RECALL_SHARE of the army's strength; smaller raids are left to queens, static
    defense and reinforcements (gen2 game 06 18:50: attack->defend recall at the enemy base,
    lost 5950 vs 2725).
    """
    threat = ctx['threat_point']
    if not threat:
        return False
    if mode == 'attack' and state.get('mode_reason') == 'base_trade':
        # gen2 S5: a base trade is not recalled while the home fight is still hopeless.
        if state['now'] < state['trade_until'] or ctx['threat_strength'] > 1.2 * max(1.0, own + home_def):
            ctx['notes']['home_recall_skipped'] = 'base_trade'
            return False
        return True
    army_away = dist2(center, threat) > 900
    if mode in ['gather', 'retreat'] or not army_away:
        return True
    if ctx['threat_strength'] <= 1.0 * home_def:
        return False
    if ctx['threat_strength'] >= HOME_RECALL_SHARE * own:
        return True
    ctx['notes']['home_recall_skipped'] = True
    return False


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
    if threat and mode != 'defend' and base_trade_due(obs, state, ctx, army, supply, own, home_def):
        start_base_trade(state, supply)
        return
    if threat and mode != 'defend':
        if home_recall_needed(state, ctx, mode, center, own, home_def):
            state['defend_peak'] = ctx['threat_strength']
            enter_mode(state, 'defend', 'home_threat')
            return
    if mode == 'defend':
        state['defend_peak'] = max(state['defend_peak'], ctx['threat_strength'])
        if threat and base_trade_due(obs, state, ctx, army, supply, own, home_def):
            start_base_trade(state, supply)
            return
        if threat or now - state['threat_last'] < 5:
            return
        if counterattack_due(state, supply, own, enemy_mem):
            enter_mode(state, 'attack', 'counterattack_after_defense')
            state['counts']['counterattacks'] += 1
            state['launch_supply'] = supply
            state['target'] = None
            return
        enter_mode(state, 'gather', 'threat_cleared')
        return
    if mode == 'gather':
        staging = ctx['notes']['staging']
        threshold = attack_threshold(obs, state)
        banked = obs['supply_used'] >= BANKED_ATTACK_SUPPLY and obs['minerals'] >= BANKED_ATTACK_MINERALS
        maxed = obs['supply_used'] >= MAXED_ATTACK_SUPPLY or banked
        required = 1.4 if now < state['caution_until'] else 1.2
        gate = late_attack_gate(obs, state, ctx, own, enemy_mem, required)
        ready = (supply >= threshold and own >= required * enemy_mem and gate) or (maxed and supply >= 50)
        if not maxed and not pre_push_gate(state, ctx, own, enemy_mem):
            ready = False
        if not ready and stale_attack_due(state, ctx, supply):
            ready = True
            state['mode_reason'] = 'stale_gather'
            ctx['notes']['stale_attack'] = True
        if now < 315 and not maxed:
            ready = False
        if now - state['last_retreat'] < RELAUNCH_AFTER_RETREAT:
            ready = False
        if state['flags']['air'] and enemy_mem > 0:
            anti_air = sum(weight(u) for u in army if attacks_air(u['unit_type']))
            air_enemy = sum(r['w'] for r in state['enemy_units'].values() if r['fly'] and r['t'] in [108, 114, 499])
            if anti_air < 0.8 * air_enemy:
                ready = False
        if ready:
            near = sum(ARMY_SUPPLY.get(u['unit_type'], 0) for u in within(army, staging, 14))
            if near >= 0.6 * supply or now - state['mode_at'] >= 12 or maxed:
                state['launch_supply'] = supply
                state['target'] = None
                if ctx['notes'].get('stale_attack'):
                    state['counts']['stale_attacks'] += 1
                    enter_mode(state, 'attack', 'stale_gather')
                else:
                    enter_mode(state, 'attack', 'maxed' if maxed else 'threshold_met')
        return
    if mode == 'attack':
        if not army:
            enter_mode(state, 'gather', 'army_gone')
            return
        allies = within(army, center, 14)
        enemies = local_enemies(obs, state, center, 14)
        ratio = force_ratio(allies, enemies)
        ctx['notes']['local_ratio'] = ratio
        maxed = obs['supply_used'] >= 175 and obs['minerals'] > 1000
        floor = 0.55 if maxed else 0.7
        committed = now - state['mode_at'] < 10
        if ratio < floor:
            if state['bad_since'] is None:
                state['bad_since'] = now
        else:
            state['bad_since'] = None
        bad_long = state['bad_since'] is not None and now - state['bad_since'] >= 1.5
        collapse = supply < 0.45 * max(1, state['launch_supply']) and ratio < 1.0 and enemies
        if (bad_long and not committed) or ratio < 0.45 or collapse:
            state['caution_until'] = now + 60
            enter_mode(state, 'retreat', 'unfavorable_local_force')
            return
        return
    if mode == 'retreat':
        staging = ctx['notes']['staging']
        near = sum(ARMY_SUPPLY.get(u['unit_type'], 0) for u in within(army, staging, 15))
        if near >= 0.6 * max(1, supply) or now - state['mode_at'] >= 20:
            enter_mode(state, 'gather', 'retreat_complete')


def assign_army_roles(obs, state, ctx):
    mode = state['army_mode']
    staging = ctx['notes']['staging']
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
        gathered = within(waiting, staging, 14)
        supply = sum(ARMY_SUPPLY.get(u['unit_type'], 0) for u in gathered)
        if waiting:
            if state['reinforce_since'] is None:
                state['reinforce_since'] = state['now']
        else:
            state['reinforce_since'] = None
        waited = state['reinforce_since'] is not None and state['now'] - state['reinforce_since'] >= 20
        if supply >= 8 or (supply >= 4 and waited) or obs['supply_used'] >= 185:
            for u in gathered:
                state['roles'][str(u['tag'])] = 'army'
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


def control_army(obs, state, ctx, out, army, center):
    mode = state['army_mode']
    staging = ctx['notes']['staging']
    budget = {}
    if mode == 'defend':
        threat = ctx['threat_point'] or staging
        defenders = [u for u in army] + [u for t in MOBILE for u in ctx['by_type'].get(t, [])
                                         if state['roles'].get(str(u['tag'])) == 'reinforce']
        enemies = ctx['threats'] or local_enemies(obs, state, threat, 18)
        for u in defenders:
            near = [e for e in enemies if dist2(e, u) <= 144]
            if near:
                fight_unit(obs, state, ctx, out, u, near, point_of(nearest(near, u)), budget)
            else:
                command(ctx, state, out, u, 'attack', threat, False)
        return
    main = [u for u in army if state['roles'].get(str(u['tag'])) == 'army']
    waiting = [u for u in army if state['roles'].get(str(u['tag'])) == 'reinforce']
    if mode == 'retreat':
        for u in main:
            command(ctx, state, out, u, 'move', staging, False)
        for u in waiting:
            command(ctx, state, out, u, 'attack', staging, False)
        return
    if mode == 'gather':
        for u in main + waiting:
            enemies = [e for e in obs['enemy_units'] if weight(e) > 0 and dist2(e, u) <= 100]
            if enemies:
                fight_unit(obs, state, ctx, out, u, enemies, point_of(nearest(enemies, u)), budget)
            elif dist2(u, staging) > 36:
                command(ctx, state, out, u, 'attack', staging, False)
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
    home_goal = ctx['threat_point'] or staging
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
        goal = staging if mode in ['gather', 'retreat'] else toward(obs, center, staging, 3, 0)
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


def deny_enemy_scouts(obs, state, ctx, out, army):
    """gen5 Z4: hydralisks of a gathering army shoot enemy overlords posted over our bases.

    Mirror branch only and only in gather mode. Targets: visible overlords/overseers within
    ANTI_SCOUT_RADIUS of an own townhall with no enemy ground threat within 12 of them. Up to
    ANTI_SCOUT_HUNTERS healthy hydras within ANTI_SCOUT_CHASE of each target attack it; a
    hydra already attacking that target keeps its order and is claimed so control_army does
    not pull it back to staging. Stateless: once the overlord dies or flees out of the radius
    the hydras rejoin staging on the next tick. Returns the number of hunters claimed.
    """
    if not mirror_branch(state) or state['army_mode'] != 'gather':
        return 0
    towns = ctx['towns_all']
    if not towns:
        return 0
    r2 = ANTI_SCOUT_RADIUS * ANTI_SCOUT_RADIUS
    targets = []
    for e in obs['enemy_units']:
        if e['unit_type'] not in SCOUT_AIR_TYPES:
            continue
        home_d = min(dist2(e, t) for t in towns)
        if home_d > r2:
            continue
        if any(threat_to_ground(o) and dist2(o, e) <= 144 for o in obs['enemy_units']):
            continue
        targets.append([home_d, e['tag'], e])
    if not targets:
        return 0
    targets.sort(key=lambda row: (row[0], row[1]))
    hydras = [u for u in army if u['unit_type'] == 107 and hp_frac(u) >= 0.5]
    target_tags = [row[1] for row in targets]
    hunters = {}
    claimed = 0
    # Keep current hunters on their overlord (no re-targeting churn while several are in range).
    for h in hydras:
        current = current_attack_unit(h)
        if current in target_tags and free(ctx, h) and hunters.get(current, 0) < ANTI_SCOUT_HUNTERS:
            hold_unit(ctx, h, 'anti_scout')
            hunters[current] = hunters.get(current, 0) + 1
            claimed += 1
    for row in targets:
        e = row[2]
        slots = ANTI_SCOUT_HUNTERS - hunters.get(e['tag'], 0)
        if slots <= 0:
            continue
        pool = [h for h in hydras if free(ctx, h) and dist2(h, e) <= ANTI_SCOUT_CHASE * ANTI_SCOUT_CHASE]
        pool.sort(key=lambda h: (dist2(h, e), h['tag']))
        for h in pool[:slots]:
            if not command(ctx, state, out, h, 'attack', unit_target(e), False):
                hold_unit(ctx, h, 'anti_scout')
            hunters[e['tag']] = hunters.get(e['tag'], 0) + 1
            claimed += 1
    ctx['notes']['anti_scout'] = claimed
    return claimed


def current_attack_unit(unit):
    """Tag of the unit an own unit's first order attacks, or None."""
    for o in unit['orders'][:1]:
        if o['ability_id'] in [23, 3674] and o.get('target') and o['target'].get('kind') == 'unit':
            return o['target']['tag']
    return None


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
    deny_enemy_scouts(obs, state, ctx, out, army)
    main = [u for u in army if state['roles'].get(str(u['tag'])) == 'army'] or army
    center = army_center(main, ctx['notes']['staging'])
    control_army(obs, state, ctx, out, army, center)
    overseer_actions(obs, state, ctx, out, center)
    return result(state, out)


CONDITIONS = {}
ACTIONS = {'observe_world': observe_world, 'plan_strategy': plan_strategy, 'macro_actions': macro_actions,
           'worker_actions': worker_actions, 'queen_actions': queen_actions, 'scout_actions': scout_actions,
           'army_actions': army_actions}
