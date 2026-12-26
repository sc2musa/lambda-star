"""scratch2-run2-gen9 (edited from scratch2-run2-gen8).

gen9 changes (plan.json C1-C4); everything else is the gen8 parent described below.
C1 economy recovery schedule: after early aggression the economy_recovery leaf makes drones
   ahead of tech, fortress spines, research, extra queens and the soft army floor until the
   drone count reaches RECOVERY_TABLE (20 until 4:00, 30 @5:00, 38 @6:00, 42 @7:00-10:00, 30
   from 11:00) bounded by the mining capacity (drone target - 4). Emergency defense still
   spends first; inside recovery the hard army floor (>= 20 drones), overlords, the first two
   inject queens and a wanted third base keep their money (recovery_target, economy_recovery,
   recovery_keep). Parent ling-flood losses 08/12/15/20/22 sat at 20-30 drones for 3-4
   minutes with 6-33 idle larvae and ~60 minerals while clock-driven spines/tech/queens took
   the income.
C2 recovery gas: while recovering below 30 drones at most 3 drones mine gas and no new
   extractor is started (gas_worker_limit, extractor_target).
C3 recovery supply: the recovery leaf orders Overlords with the supply_production lookahead
   instead of at < 2 free supply (overlord_intents shared by both leaves).
C4 identity.

gen8 changes (plan.json C1-C4); everything else is the gen4 parent described below.
C1 observable opening read: 'prepare' (drone cap, floors, emergency spines/roaches/lings) only
   on rush signals seen by our units - >= 6 Zerglings before 190 s, >= 8 before 240 s or >= 2 in
   our half before 240 s (early_lings); >= 1 Roach/Ravager before 212 s, >= 3 before 226 s, any in
   our half before 300 s or a Roach Warren whose inferred start is before 140 s (early_roaches);
   a Baneling Nest before 240 s or Banelings before 300 s (early_banes) - or when neither the enemy
   main nor its Pool/Warren was scouted by 235 s ('unscouted', treated like the parent's read).
   The parent's 'Warren seen before 210 s' rule fired in 24/24 games (read_opening).
C2 attack doctrine: the forced first wave (>= 6:00, >= 20 supply) only in normal posture; in
   defensive posture the army stays at the fortress until a major push (>= 20 supply) is
   repelled and it is at least as strong as the remembered enemy (counter-attack within 30 s),
   or posture returns to normal; no wave starts into >= 10 supply of incoming enemy army unless
   maxed (track_push_episode, wave_ready).
C3 an unfinished Hatchery adds projected supply only from 75% progress (pending_hall_supply).
C4 identity.

gen4 changes (plan.json C1-C8): a fortified forward third for CheatInsane's first max push.
C1 fortress spines: the forward resource hall gets 1/2/4/6 Spine Crawlers by 5:30/6:30/7:00/
   7:45 (8 in defensive posture), the second hall 1/2 by 7:00/7:45, on an arc toward the map
   centre (fortress_spine_intents); the forward hall reserves its next spine from 6:30.
C2 defense queens: +1/2/3/4 queens by 5:30/6:30/7:30/8:30 (cap 10, 12 vs air) that hold the
   forward hall, move to a threatened hall, are joined by every queen within 35 during a
   major push, and transfuse spines as well as units (queen_target, queen_control).
C3 anchored defense: with >= 2 ready spines at the threatened hall the army fights from just
   behind the spine line and does not chase beyond ~12 (defense_anchor, anchored_fight); the
   rally sits behind a forward hall with >= 3 spines.
C4 drone schedule 54/58/62/66 at 7:00/8:00/9:00/10:00 (was 55/61/66 to 9:00).
C5 opening Overlord at <= 2 free supply.  C6 gas float released after 120 s or when minerals
   float.  C7 +1 missile exempt from the build-mode research gate.  C8 identity.
Everything else is the scratch1-run2-gen8 parent described below.

gen8 change (plan.json C1), everything else is the gen5 parent:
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
# gen4 C4: unchanged to 6:00, then 54/58/62/66 at 7:00/8:00/9:00/10:00 (was 55/61/66 at
# 7:00/8:00/9:00) so the fortress spines and defense queens are paid before the first push.
ECON_MIN = [[0, 0], [180, 22], [240, 32], [300, 41], [360, 48], [420, 54], [480, 58], [540, 62],
            [600, 66]]
# Change C1: the remembered-enemy term of the soft floor is bounded by this x drones (was 1.2).
ESTIMATE_DRONE_SHARE = 1.0
# (The parent's RECOVERY_DRONES = 20 is replaced by RECOVERY_TABLE / RECOVERY_MIN, gen9 C1.)
# Change C2: deferrable structures in build mode need this many spare minerals beyond cost,
# and research needs RESEARCH_SURPLUS spare minerals.
BUILD_MODE_SURPLUS = 150
RESEARCH_SURPLUS = 100
# Change C3: gas float hysteresis (stop mining gas at >= GAS_OFF_AT with gas >= minerals +
# GAS_OFF_MARGIN; resume below GAS_ON_BELOW).
GAS_OFF_AT = 300
GAS_OFF_MARGIN = 200
GAS_ON_BELOW = 150
# gen4 C6: gas mining resumes at the latest this many seconds after it was switched off.
GAS_MAX_OFF = 120.0
# gen4 C5: opening Overlord at this much free supply (was 0).
OPENING_OVERLORD_LEFT = 2
# gen4 C1 fortress: [game second, spines wanted] steps for the forward resource hall and the
# second-forward hall; defensive posture raises the forward hall to FORT_MAX from FORT_POSTURE_AT.
FORT_SPINES = [[330, 1], [390, 2], [420, 4], [465, 6]]
SECOND_SPINES = [[420, 1], [465, 2]]
FORT_MAX = 8
FORT_POSTURE_AT = 465
# Before this second a build-mode economy builds at most one forward spine; from it the forward
# hall reserves its next spine.
FORT_RESERVE_AT = 390
# Spine slots: [cos, sin, distance] relative to hall -> map centre (0, +-30, +-60 degrees at 6.5,
# then 0 and +-15 degrees at 8.5).
SPINE_SLOTS = [[1.0, 0.0, 6.5], [0.866, 0.5, 6.5], [0.866, -0.5, 6.5], [0.5, 0.866, 6.5],
               [0.5, -0.866, 6.5], [1.0, 0.0, 8.5], [0.9659, 0.2588, 8.5], [0.9659, -0.2588, 8.5]]
# gen4 C2: defense queens by game second (with >= 3 ready resource halls or from 450 s).
DEFENSE_QUEENS = [[330, 1], [390, 2], [450, 3], [510, 4]]
QUEEN_CAP = 10
QUEEN_CAP_AIR = 12
QUEEN_RESERVE_AT = 390
# A home threat of this supply is a major push: every queen within QUEEN_JOIN_RADIUS joins.
MAJOR_THREAT_SUPPLY = 20.0
QUEEN_JOIN_RADIUS = 35.0
# Home threats below this power (one Roach = 2.0, a Zergling = 0.55) leave queens at their post.
STATION_MIN_POWER = 2.0
# gen4 C3 anchored defense: attack in reach within ANCHOR_FIGHT of the anchor, walk back
# beyond ANCHOR_RETURN, attack-move to enemies within ANCHOR_ENGAGE of the anchor.
ANCHOR_FIGHT = 12.0
ANCHOR_RETURN = 7.0
ANCHOR_ENGAGE = 9.0
ANCHOR_MIN_SPINES = 2
WALL_RALLY_SPINES = 3
# Change C5: remembered enemy army in our half counts as incoming for this many seconds,
# from this much supply.
INCOMING_SECONDS = 15.0
INCOMING_SUPPLY = 6.0

# Ordered hatchery-first opening (B1-B13 of plan.json, change C1): 13 overlord, 16 hatch,
# 17 pool, 17 gas, 19 overlord, queen + 4 lings at pool completion, queen at the natural.
OPENING = [['B1', 'drones', 13], ['B2', 'overlords', 2], ['B3', 'drones', 16], ['B4', 'natural', 2],
           ['B5', 'drones', 17], ['B6', 'pool', 1], ['B7', 'drones', 17], ['B8', 'extractor', 1],
           ['B9', 'drones', 19], ['B10', 'overlords', 3], ['B11', 'queen', 1], ['B12', 'lings', 4],
           ['B13', 'queen', 2]]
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

# gen8 C1 opening read. [game second, count]: the signal fires when at least `count` units
# are visible before that second. Calibrated on the first sightings of 24 parent traces:
# macro builds show <= 6 Zerglings before 240 s and Roaches only from 222 s (>= 3 from 235 s);
# roach rushes show a Roach at 194-196 s and >= 3 at 204-207 s; ling floods >= 6 at 131-175 s
# or 14-27 before 240 s and Zerglings in our half at 153-229 s.
READ_LINGS = [[190, 6], [240, 8]]
READ_LINGS_OUR_HALF = [240, 2]
READ_ROACHES = [[212, 1], [226, 3]]
READ_ROACHES_OUR_HALF = [300, 1]
READ_BANE_NEST_BEFORE = 240
READ_BANES_BEFORE = 300
# Roach Warren build time (game seconds) for inferring its start from build_progress.
WARREN_BUILD_SECONDS = 39.3
EARLY_WARREN_START = 140
# Without a rush signal and without having scouted the main (own unit within MAIN_CHECK_RADIUS of
# the enemy start, or an enemy Pool/Warren seen) by this second the read is 'unscouted'.
READ_DECIDE_AT = 235
MAIN_CHECK_RADIUS = 12.0
PREPARE_UNTIL = 330
# gen8 C2 counter-attack after a repelled major push, and no launches into an incoming army.
COUNTER_WINDOW = 30.0
COUNTER_POWER = 1.0
COUNTER_MIN_SUPPLY = 24.0
WAVE_BLOCK_INCOMING = 10.0
# gen8 C3: an unfinished townhall counts +4 projected supply only from this build progress.
HALL_SUPPLY_PROGRESS = 0.75
# gen9 C1: recovery drone count by game second (linear interpolation). Equal to the parent's
# RECOVERY_DRONES (20) until 4:00, so the opening and the macro-read games (25-26 drones at 4:00,
# 37-41 at 5:00, 44-45 at 6:00, 50+ at 7:00) are not affected; ECON_MIN - 10 from 5:00 to 7:00;
# back to 30 after 10:00 so a late lost push re-drones without starving army replacement.
RECOVERY_TABLE = [[0, 20], [240, 20], [300, 30], [360, 38], [420, 42], [600, 42], [660, 30]]
# Below this many drones recovery drones even ahead of the hard army floor (parent behaviour).
RECOVERY_MIN = 20
# Recovery stops this many drones short of the mining capacity (16 per base + 3 per extractor).
RECOVERY_CAPACITY_MARGIN = 4
# gen9 C1: a third base is kept funded by recovery from this many drones.
RECOVERY_EXPAND_DRONES = 26
# gen9 C2: gas workers while recovering below this many drones.
RECOVERY_GAS_DRONES = 30
RECOVERY_GAS_WORKERS = 3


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
            'gas_off': False, 'gas_off_since': 0.0,
            # gen8 C1: when an own unit first stood at the enemy main (-1 = never).
            'main_checked': -1.0,
            # gen8 C2: push_peak = largest home-threat supply of the current threat episode;
            # repelled_at = when the last major push ended (counter-attack window).
            'army': {'mode': 'gather', 'since': 0.0, 'wave': 0, 'gather_start': -1.0,
                     'wave_supply': 0.0, 'last_retreat': -999.0, 'wave_start_count': 0,
                     'last_threat': -999.0, 'threat_start': -1.0, 'target': None, 'retreats': 0,
                     'push_peak': 0.0, 'repelled_at': -999.0}}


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


def step_value(table, x):
    """Value of the last [time, value] step at or before x (0 before the first step)."""
    value = 0
    for entry in table:
        if x >= entry[0]:
            value = entry[1]
    return value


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
    elif ready_spines_near(ctx, hall, 12.0) >= WALL_RALLY_SPINES:
        # gen4 C3: behind the fortress spine arc (6.5 out) in every posture, so idle units and
        # lurker hold spots sit behind the wall instead of in front of it.
        rally = toward(hall, info['center'], 4.5)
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
    for unit in ctx['enemy']:
        flag = INTEL_TYPES.get(unit['unit_type'])
        if flag is not None and flag not in intel:
            intel[flag] = now
    read_opening(ctx, state)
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


def count_signal(table, now, count):
    """True when `count` visible units meet any [before_second, minimum] entry of the table."""
    for entry in table:
        if now < entry[0] and count >= entry[1]:
            return True
    return False


def in_our_half(info, unit):
    return dist2(unit, info['start']) < dist2(unit, info['enemy'])


def warren_started_early(unit, now):
    """gen8 C1: a Roach Warren whose start, inferred from build_progress x 39.3 s, lies before
    EARLY_WARREN_START. A Warren first seen complete only proves start <= now - 39.3 s."""
    started = now - unit['build_progress'] * WARREN_BUILD_SECONDS
    return started < EARLY_WARREN_START


def update_main_checked(ctx, state):
    """gen8 C1: remember the first time one of our mobile units stood at the enemy main."""
    if state['main_checked'] >= 0:
        return
    info = map_info(ctx, state)
    for unit in grid_near(ctx['own_grid'], 8.0, info['enemy'], MAIN_CHECK_RADIUS):
        if not unit['is_structure']:
            state['main_checked'] = ctx['now']
            return


def read_opening(ctx, state):
    """gen8 C1: classify the enemy opening from what our units actually see.

    Facts (first time only, never rewritten): early_lings, early_roaches, early_banes with the
    game second of the sighting. Inference at READ_DECIDE_AT without a rush fact: 'macro_read'
    when the main or the enemy Pool/Warren was scouted, otherwise 'unscouted' (safe fallback
    that behaves like the parent's always-prepare read). Replaces the parent's 'Warren seen
    before 210 s' rule, which fired in all 24 parent games."""
    now = ctx['now']
    intel = state['intel']
    if now >= PREPARE_UNTIL + 30:
        return
    info = map_info(ctx, state)
    update_main_checked(ctx, state)
    lings = 0
    lings_home = 0
    roaches = 0
    roaches_home = 0
    banes = 0
    for unit in ctx['enemy']:
        utype = unit['unit_type']
        if utype in (ZERGLING, 119):
            lings += 1
            if in_our_half(info, unit):
                lings_home += 1
        elif utype in (ROACH, RAVAGER, 118):
            roaches += 1
            if in_our_half(info, unit):
                roaches_home += 1
        elif utype in (BANELING, 115):
            banes += 1
        elif utype == ROACHWARREN and 'early_roaches' not in intel and warren_started_early(unit, now):
            intel['early_roaches'] = now
        elif utype == SPAWNINGPOOL and 'pool_seen' not in intel:
            intel['pool_seen'] = now
    if 'early_lings' not in intel:
        if count_signal(READ_LINGS, now, lings) or (now < READ_LINGS_OUR_HALF[0]
                                                    and lings_home >= READ_LINGS_OUR_HALF[1]):
            intel['early_lings'] = now
    if 'early_roaches' not in intel:
        if count_signal(READ_ROACHES, now, roaches) or (now < READ_ROACHES_OUR_HALF[0]
                                                        and roaches_home >= READ_ROACHES_OUR_HALF[1]):
            intel['early_roaches'] = now
    if 'early_banes' not in intel:
        if (now < READ_BANES_BEFORE and banes > 0) or intel.get('bane_nest', 999) < READ_BANE_NEST_BEFORE:
            intel['early_banes'] = now
    if now >= READ_DECIDE_AT and 'macro_read' not in intel and 'unscouted' not in intel:
        scouted = (state['main_checked'] >= 0 or 'roach_warren' in intel
                   or intel.get('pool_seen') is not None)
        if not rush_signal(state):
            intel['macro_read' if scouted else 'unscouted'] = now


def rush_signal(state):
    intel = state['intel']
    return 'early_lings' in intel or 'early_roaches' in intel or 'early_banes' in intel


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
    # drones. gen8 C1: only observed rush signals or the unscouted fallback prepare; a macro
    # read leaves the drone schedule in charge.
    early_flag = rush_signal(state) or 'unscouted' in intel
    ctx['prepare'] = early_flag and now < PREPARE_UNTIL


def incoming_supply(ctx, state):
    """Change C5: supply of remembered enemy army units seen within the last 15 s that stand
    in our half of the map (closer to our start than to the enemy start). Units seen at the
    enemy's own bases do not count; this separates an approaching army from enemy memory."""
    info = map_info(ctx, state)
    now = ctx['now']
    supply = 0.0
    for record in state['enemy_army'].values():
        if now - record['seen'] > INCOMING_SECONDS:
            continue
        if record['flying'] and POWER.get(record['type'], 0.0) <= 0:
            continue
        if dist2(record, info['start']) < dist2(record, info['enemy']):
            supply += SUPPLY.get(record['type'], 1)
    return supply


# ================================================================ gen4 fortress geometry
def ready_spines_near(ctx, hall, radius):
    """Completed own Spine Crawlers within radius of a point (rooted ones; uprooted spines are
    a different unit type and are not counted)."""
    limit = radius * radius
    return len([spine for spine in ready_list(ctx, SPINECRAWLER) if dist2(spine, hall) <= limit])


def threat_hall(ctx):
    """The townhall nearest the ground threat centre (air centre for air-only threats)."""
    threat = ctx['threat']
    center = threat['ground_center'] if threat['ground_center'] is not None else threat['center']
    if center is None or not ctx['townhalls']:
        return None
    return nearest(ctx['townhalls'], center)


def defense_anchor(ctx, state):
    """gen4 C3: the spine line of the hall nearest the ground threat. With >= ANCHOR_MIN_SPINES
    ready spines within 12 of that hall the anchor is 2.0 behind their centroid toward the hall,
    so defenders stand just behind the line. None without a ground threat or spine line."""
    threat = ctx['threat']
    if threat['ground_center'] is None:
        return None
    hall = threat_hall(ctx)
    if hall is None:
        return None
    spines = [spine for spine in ready_list(ctx, SPINECRAWLER) if dist2(spine, hall) <= 144]
    if len(spines) < ANCHOR_MIN_SPINES:
        return None
    return toward(centroid(spines), hall, 2.0)


def defense_station(ctx, state):
    """gen4 C2: where defending queens gather during a home threat: the spine anchor, or 3 from
    the threatened hall toward the threat. None without a home threat."""
    threat = ctx['threat']
    if not threat['units'] or threat['power'] < STATION_MIN_POWER:
        # A lone scouting ling or overseer does not pull the defense queens off their post.
        return None
    anchor = ctx.get('defense_anchor')
    if anchor is not None:
        return anchor
    hall = threat_hall(ctx)
    center = threat['ground_center'] if threat['ground_center'] is not None else threat['center']
    if hall is None:
        return center
    return toward(hall, center, min(dist(hall, center), 3.0))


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


def recovery_target(ctx, state):
    """gen9 C1: drone count the economy_recovery leaf rebuilds to ahead of tech, spines,
    research, extra queens and the soft army floor: RECOVERY_TABLE by game time, at most the
    mining capacity minus RECOVERY_CAPACITY_MARGIN (drone_target already carries the parent's
    pressure cap of 24), never below RECOVERY_MIN (the parent's constant)."""
    table = interpolate(RECOVERY_TABLE, ctx['now'])
    capacity = max(RECOVERY_MIN, ctx['drone_target'] - RECOVERY_CAPACITY_MARGIN)
    return min(table, capacity)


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
    # gen4 C2/C3: where the spine line is (anchor) and where defending queens gather.
    ctx['defense_anchor'] = defense_anchor(ctx, state)
    ctx['defense_station'] = defense_station(ctx, state)
    ctx['floor'] = army_floor(ctx, state)
    ctx['hard_floor'] = hard_army_floor(ctx, state)
    ctx['drone_target'] = drone_target(ctx, state)
    # gen9 C1: the recovery drone count and whether this tick starts below it (gas and
    # extractor limits read the flag; the recovery leaf re-checks the live drone count).
    ctx['recovery_target'] = recovery_target(ctx, state)
    ctx['recovering'] = ctx['drones_total'] < ctx['recovery_target']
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
    candidates = [drone for drone in own_list(ctx, DRONE)
                  if drone['tag'] not in ctx['claimed'] and drone['tag'] not in pulled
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


def pending_hall_supply(ctx):
    """gen8 C3: projected supply of unfinished townhalls; each counts +4 only from
    HALL_SUPPLY_PROGRESS (a Hatchery takes 71 s, an Overlord 18 s), so a hatchery that was just
    started no longer postpones the Overlord into a supply block."""
    total = 0
    for hall in ctx['townhalls']:
        if HALL_SUPPLY_PROGRESS <= hall['build_progress'] < 1.0:
            total += 4
    return total


def opening_supply_due(ctx):
    """Overlord needed in the opening: projected free supply below 3 and none in production.
    In-progress hatcheries count +4 (observed cap: Overlord 8, Hatchery 4)."""
    if ctx['supply_cap'] >= 200:
        return False
    pending_overlords = ctx['orders'].get(TRAIN_ABILITY[OVERLORD], 0)
    projected = ctx['budget']['s'] + 8 * pending_overlords + pending_hall_supply(ctx)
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
        # gen4 C5: the Overlord is ordered at two free supply (was zero), so it finishes
        # before the cap instead of starting after 100 minerals are saved at 12/12 and 19-20/20.
        if (ctx['budget']['s'] <= OPENING_OVERLORD_LEFT and pending_overlords == 0
                and ctx['supply_cap'] < 200):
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
    # gen8 C1: emergency_defense now runs only on an observed rush, the unscouted fallback or
    # real pressure; each keeps the parent's answer (its early_roaches flag was set in every
    # game, so the parent always wanted 2 spines here).
    want_spines = 2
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
    # gen8 C1: 6 as in every parent game (its early_roaches flag was always set).
    return 6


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
    """gen9 C1 (parent change C2/C1 extended): while drones are below recovery_target every
    free larva becomes a drone before queens beyond the first two, expansions beyond a wanted
    third base, tech, fortress spines, research and the soft army floor take money. It runs
    after emergency_defense (scouted/real rush answer) and is skipped while enemies at our
    bases outmatch our army and queens or an enemy army in our half outweighs our army.
    Order each tick: Overlords (supply lookahead) -> from RECOVERY_MIN drones the hard army
    floor (an unaffordable floor unit ends recovery for this tick, as in larva_choice) ->
    drones, keeping recovery_keep minerals for a due queen / Lair / third base."""
    ctx = ctx_of(obs, state)
    target = ctx['recovery_target']
    if ctx['drones_total'] >= target or not ctx['ready_townhalls']:
        return result('SUCCESS', state, [])
    if not recovery_safe(ctx):
        return result('SUCCESS', state, [])
    intents = []
    intents.extend(overlord_intents(ctx))
    if ctx['drones_total'] >= RECOVERY_MIN:
        floor_intents = recovery_hard_floor_units(ctx, state)
        intents.extend(floor_intents[0])
        if floor_intents[1]:
            return result('SUCCESS', state, intents)
    keep = recovery_keep(ctx, state)
    drone_cost = ctx['cost'][DRONE]
    for larva in list(ctx['larvae']):
        if ctx['drones_total'] >= target or ctx['budget']['s'] < 1:
            break
        if overlord_due(ctx):
            # gen9 C3: the drone burst itself makes an Overlord due; it comes before the next
            # drone (an unaffordable one holds its minerals and ends the burst).
            made = train_from_larva(ctx, OVERLORD)
            if not made:
                reserve(ctx, ctx['cost'][OVERLORD])
                break
            intents.extend(made)
            continue
        if ctx['budget']['m'] - drone_cost[0] < keep:
            break
        made = train_from_larva(ctx, DRONE)
        if not made:
            break
        intents.extend(made)
    return result('SUCCESS', state, intents)


def recovery_safe(ctx):
    """gen9 C1: recovery drones only while enemies at our bases do not outmatch our army and
    queens (parent rule) and no enemy army in our half outweighs our army supply."""
    threat = ctx['threat']
    if threat['units']:
        defenders = ctx['army'] + own_list(ctx, QUEEN)
        if group_power(defenders, ctx['power_bonus']) < threat['power']:
            return False
    if ctx['incoming'] >= INCOMING_SUPPLY and ctx['incoming'] > ctx['army_supply']:
        return False
    return True


def recovery_hard_floor_units(ctx, state):
    """gen9 C1: inside recovery (from RECOVERY_MIN drones) the hard army floor is filled
    before further drones, as larva_choice orders it. Returns [intents, blocked]: blocked is
    True when a floor unit was chosen but could not be paid (minerals, gas or supply) while a
    larva was free, so its money is not spent on drones this tick. No army choice (no Pool, or
    the parent's baneling larva hold) does not block."""
    intents = []
    for larva in list(ctx['larvae']):
        if ctx['army_supply'] >= ctx['hard_floor']:
            break
        if larva['tag'] in ctx['claimed']:
            continue
        choice = choose_army_unit(ctx, state)
        if choice is None:
            break
        made = train_from_larva(ctx, choice)
        if not made:
            return [intents, True]
        intents.extend(made)
    return [intents, False]


def recovery_keep(ctx, state):
    """gen9 C1: minerals recovery leaves for later leaves this tick, one item at a time so
    drones never wait for several: a due queen (recovery_queen_want: the inject queens plus the
    parent's extra anti-ling queen under scouted/real pressure, with an idle ready hall and a
    ready pool), otherwise a due Lair (lair_due: the parent's structure_plan trigger, gas in
    hand), otherwise a wanted base from RECOVERY_EXPAND_DRONES drones when no hall is building
    and the area is safe (queen_production / tech_construction / expansion_construction spend
    it later in the same tick)."""
    if (has_ready(ctx, SPAWNINGPOOL) and queen_count(ctx) < recovery_queen_want(ctx)
            and idle_ready_halls(ctx)):
        return ctx['cost'][QUEEN][0]
    if lair_due(ctx):
        return ctx['cost'][LAIR][0]
    if ctx['drones_total'] >= RECOVERY_EXPAND_DRONES and expansion_due(ctx, state):
        return ctx['cost'][HATCHERY][0]
    return 0


def lair_due(ctx):
    """The parent's Lair trigger (structure_plan): no Lair yet, Roach Warren started, two queens,
    36 drones or 4:15; plus an idle ready Hatchery and the Lair's gas in the budget, so kept
    minerals are only held when tech_construction can start the morph."""
    if lair_count(ctx) > 0 or structure_count(ctx, ROACHWARREN) < 1 or queen_count(ctx) < 2:
        return False
    if ctx['drones_total'] < 36 and ctx['now'] < 255:
        return False
    if ctx['budget']['g'] < ctx['cost'][LAIR][1]:
        return False
    return any(not hall['orders'] and hall['tag'] not in ctx['claimed'] for hall in ready_list(ctx, HATCHERY))


def recovery_queen_want(ctx):
    """gen9 C1: queens funded inside recovery: one inject queen per ready hall up to two, plus
    one (parent queen_target rule) while scouted aggression or real pressure lasts with two
    ready halls. Defense, creep and posture queens wait until recovery ends."""
    ready = len(ctx['ready_townhalls'])
    want = min(2, ready)
    if (ctx['prepare'] or ctx['pressure']) and ready >= 2:
        want += 1
    return want


def expansion_due(ctx, state):
    """A new resource base is wanted, none is under construction or ordered, and no enemy is at
    our bases or approaching (the expansion_construction preconditions)."""
    building = len([hall for hall in ctx['townhalls'] if hall['build_progress'] < 1.0])
    building += ctx['orders'].get(BUILD_ABILITY[HATCHERY], 0)
    if building > 0:
        return False
    if ctx['threat']['units'] or ctx['incoming'] >= INCOMING_SUPPLY:
        return False
    return active_bases(ctx) < desired_bases(ctx, state)


def supply_lookahead(ctx):
    """Free supply wanted ahead of production: larva bursts (3 halls + injects) spend 6-10
    supply in one tick, so the lookahead grows with supply used."""
    used = ctx['supply_used']
    return 3 if used < 20 else 6 if used < 30 else 10 if used < 50 else 14 if used < 80 else 18 if used < 120 else 20


def overlord_due(ctx):
    """True while projected free supply (free + 8 per Overlord egg + finishing halls) is below
    supply_lookahead and the cap (with eggs) is below 200. train_from_larva counts a new
    Overlord egg in ctx['orders'], so the projection updates within the tick."""
    if ctx['supply_cap'] >= 200:
        return False
    pending_overlords = ctx['orders'].get(TRAIN_ABILITY[OVERLORD], 0)
    if ctx['supply_cap'] + 8 * pending_overlords >= 200:
        return False
    projected = ctx['budget']['s'] + 8 * pending_overlords + pending_hall_supply(ctx)
    return projected < supply_lookahead(ctx)


def overlord_intents(ctx):
    """Up to three Overlords while overlord_due; an unaffordable due Overlord reserves its
    minerals. gen9 C3: shared by supply_production and economy_recovery (same thresholds as
    the parent's supply_production)."""
    intents = []
    for attempt in range(3):
        if not overlord_due(ctx):
            break
        made = train_from_larva(ctx, OVERLORD)
        if not made:
            # Overlord is due: hold its minerals so larva spending cannot delay it into a block.
            reserve(ctx, ctx['cost'][OVERLORD])
            break
        intents.extend(made)
    return intents


def supply_production(obs, state):
    ctx = ctx_of(obs, state)
    return result('SUCCESS', state, overlord_intents(ctx))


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
    defense = defense_queen_target(ctx, state)
    if defense > 0:
        base = min(ready, 3) + (1 if ready >= 2 and drones >= 30 else 0)
        target = max(target, base + defense)
    cap = QUEEN_CAP_AIR if enemy_air(state) else QUEEN_CAP
    return min(target, cap)


def defense_queen_target(ctx, state):
    """gen4 C2: defense queens for the forward hall by game time (1/2/3/4 at 5:30/6:30/7:30/
    8:30), +1 in defensive posture, once three resource halls are ready or from 7:30."""
    now = ctx['now']
    if ctx['drones_total'] < 30:
        # A broken economy rebuilds drones first (economy_recovery, parent queen rules).
        return 0
    if len(resource_townhalls(ctx, True)) < 3 and now < 450:
        return 0
    count = step_value(DEFENSE_QUEENS, now)
    if count > 0 and state['posture'] == 'defensive':
        count += 1
    return count


def morph_pending_hall(ctx, state):
    """Tag of the ready hall a pending Lair (Warren started, no Lair yet) or Hive (Pit ready,
    no Hive yet) morph would use, i.e. the one morph_townhall picks; None otherwise."""
    info = map_info(ctx, state)
    source = None
    if lair_count(ctx) == 0 and structure_count(ctx, ROACHWARREN) >= 1:
        source = HATCHERY
    elif (has_ready(ctx, INFESTATIONPIT) and not own_list(ctx, HIVE)
          and ctx['orders'].get(AB_HIVE, 0) == 0):
        source = LAIR
    if source is None:
        return None
    halls = ready_list(ctx, source)
    if not halls:
        return None
    return min(halls, key=lambda unit: (dist2(unit, info['start']), unit['tag']))['tag']


def queen_production(obs, state):
    ctx = ctx_of(obs, state)
    if not has_ready(ctx, SPAWNINGPOOL):
        return result('SUCCESS', state, [])
    want = queen_target(ctx, state)
    have = queen_count(ctx)
    if have >= want:
        return result('SUCCESS', state, [])
    halls = idle_ready_halls(ctx)
    if ctx['now'] >= DEFENSE_QUEENS[0][0]:
        # gen4 C2: with more queens in production the hall that a pending Lair/Hive morph
        # needs stays free, so queens never delay the tech morph.
        keep = morph_pending_hall(ctx, state)
        if keep is not None:
            halls = [hall for hall in halls if hall['tag'] != keep]
    if not halls:
        return result('SUCCESS', state, [])
    made = train_queen_at(ctx, queen_hall_choice(ctx, state, halls))
    # Inject queens (one per ready hall) hold their cost; in build mode (change C2) only the
    # first two, because idle larvae show minerals, not larvae, limit the economy then.
    reserve_until = len(ctx['ready_townhalls'])
    if ctx['build_mode']:
        reserve_until = min(reserve_until, 2)
    if ctx['now'] >= QUEEN_RESERVE_AT:
        # gen4 C2: from 6:30 every planned queen (inject, creep, defense) holds its cost while
        # an idle hall waits, so larva spending cannot postpone the fortress queens.
        reserve_until = want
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
    if ctx['recovering'] and ctx['drones_total'] < RECOVERY_EXPAND_DRONES:
        # gen9 C2: a recovering economy below 26 drones starts no further extractor (each
        # one consumes a drone; gas_worker_limit keeps at most 3 gas drones anyway).
        target = min(target, max(1, live))
    return target


def structure_plan(ctx, state):
    """Ordered [type, count, reserve, deferrable] entries; earlier entries take budget first.
    Deferrable entries (change C2) neither reserve nor build in build mode unless the budget
    holds BUILD_MODE_SURPLUS minerals beyond their cost."""
    now = ctx['now']
    drones = ctx['drones_total']
    bases = len(resource_townhalls(ctx, False))
    air = enemy_air(state)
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
    # Hydra Den ~6:00 and Lurker Den ~6:45 so lurkers exist before the 9:20-11:30 decisive
    # fights; both reserve their cost, but are deferrable in build mode before 6:30 / 7:00.
    if lair_ready(ctx) and (air or drones >= 44 or now >= 360):
        plan.append([HYDRALISKDEN, 1, True, now < 390 and not air])
    if has_ready(ctx, HYDRALISKDEN) and lair_ready(ctx) and (drones >= 48 or now >= 405):
        plan.append([LURKERDENMP, 1, True, now < 420])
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
    intents.extend(fortress_spine_intents(ctx, state))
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


def fortress_halls(ctx, state):
    """Ready resource halls except the main, nearest the enemy start first (forward, second)."""
    info = map_info(ctx, state)
    halls = [hall for hall in resource_townhalls(ctx, True) if dist2(hall, info['start']) > 36]
    halls.sort(key=lambda hall: (dist2(hall, info['enemy']), hall['tag']))
    return halls


def fortress_spine_want(ctx, state, rank):
    """gen4 C1: spines wanted at the forward (rank 0) and second (rank 1) hall by game time.
    Forward 1/2/4/6 at 5:30/6:30/7:00/7:45 (FORT_MAX in defensive posture from 7:45), second
    1/2 at 7:00/7:45; before 6:30 a build-mode economy gets one forward spine only."""
    now = ctx['now']
    if rank == 0:
        want = step_value(FORT_SPINES, now)
        if state['posture'] == 'defensive' and now >= FORT_POSTURE_AT:
            want = FORT_MAX
    else:
        want = step_value(SECOND_SPINES, now)
    if ctx['build_mode'] and now < FORT_RESERVE_AT:
        want = min(want, 1 if rank == 0 else 0)
    return want


def hall_contested(ctx, hall, radius):
    """True when an enemy combat unit (not a worker or non-static structure) stands within
    radius of the hall: a spine started there would lose its drone and minerals."""
    for enemy in grid_near(ctx['enemy_grid'], 8.0, hall, radius):
        if enemy['is_structure'] or WORKER_TYPES.get(enemy['unit_type'], False):
            continue
        if POWER.get(enemy['unit_type'], 0.0) + AIR_ONLY_POWER.get(enemy['unit_type'], 0.0) > 0:
            return True
    return False


def spine_slot(ctx, hall, have, center):
    """First SPINE_SLOTS point (arc toward the map centre) without an own spine or a pending
    spine build target within 2.2; cycles by count when every slot is taken (drifted spines)."""
    base = unit_vector(hall, center)
    taken = [spine for spine in own_list(ctx, SPINECRAWLER) if dist2(spine, hall) <= 196]
    for drone in own_list(ctx, DRONE):
        if drone['orders'] and drone['orders'][0]['ability_id'] == BUILD_ABILITY[SPINECRAWLER]:
            target = drone['orders'][0]['target']
            if target is not None and target.get('kind') == 'point':
                taken.append(target)
    points = []
    for slot in SPINE_SLOTS:
        points.append(offset(hall, rotate(base, [slot[0], slot[1]]), slot[2]))
    for point in points:
        if not any(dist2(point, spine) <= 4.84 for spine in taken):
            return point
    return points[have % len(points)]


def fortress_spine_intents(ctx, state):
    """gen4 C1 (replaces the posture-gated forward spines): time-scheduled Spine Crawlers at
    the forward and second resource halls toward the map centre. One spine per hall per 6 s;
    a hall with enemy combat units within 15 is skipped; from FORT_RESERVE_AT the forward hall
    reserves the next spine's cost so larva spending cannot postpone the wall."""
    if not has_ready(ctx, SPAWNINGPOOL):
        return []
    now = ctx['now']
    info = map_info(ctx, state)
    intents = []
    for rank, hall in enumerate(fortress_halls(ctx, state)[:2]):
        want = fortress_spine_want(ctx, state, rank)
        have = spines_near(ctx, hall, 12.0)
        if have >= want:
            continue
        if hall_contested(ctx, hall, 15.0):
            continue
        key = 'fspine_' + str(hall['tag'])
        if not cooldown_ready(state, key, now, 6.0):
            continue
        cost = ctx['cost'][SPINECRAWLER]
        if not can_pay(ctx, cost):
            if rank == 0 and now >= FORT_RESERVE_AT:
                reserve(ctx, cost)
            break
        spot = spine_slot(ctx, hall, have, info['center'])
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
        # gen4 C7: +1 missile weapons (59) is exempt like Metabolic Boost, so it starts when
        # the first Evolution Chamber is idle and completes before the ~8:45 push.
        if ctx['build_mode'] and upgrade not in (66, 59):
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


def update_gas_float(ctx, state):
    """Change C3 hysteresis (game 23: 700 gas banked with 16 drones and 0 minerals; vespene at
    5:00 was 200-400 in 20 of 24 parent games): stop mining gas at >= 300 banked gas that is
    >= minerals + 200, resume below 150."""
    obs = ctx['obs']
    now = ctx['now']
    if state['gas_off']:
        # gen4 C6: also resume when minerals are the float (gas is no longer the surplus) or
        # after GAS_MAX_OFF; a bank stuck between 150 and research reservations otherwise kept
        # every extractor empty for 13.5 minutes (parent game 20).
        if (obs['vespene'] < GAS_ON_BELOW or obs['minerals'] >= obs['vespene'] + GAS_OFF_MARGIN
                or now - state['gas_off_since'] >= GAS_MAX_OFF):
            state['gas_off'] = False
    elif obs['vespene'] >= GAS_OFF_AT and obs['vespene'] >= obs['minerals'] + GAS_OFF_MARGIN:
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


def gas_worker_limit(ctx, drones):
    """Gas workers only with a mineral economy behind them: none below 14 drones, one
    extractor's worth below 20 (change C3), then max(3, drones / 3). gen9 C2: one
    extractor's worth (RECOVERY_GAS_WORKERS) while the economy is recovering below
    RECOVERY_GAS_DRONES drones (parent ling-flood losses floated 95-220 gas on average with
    ~60 minerals and 6-16 idle larvae)."""
    if drones < 14:
        return 0
    if drones < 20:
        return 3
    if ctx['recovering'] and drones < RECOVERY_GAS_DRONES:
        return RECOVERY_GAS_WORKERS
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
    limit = gas_worker_limit(ctx, drones)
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
    """Most damaged own army unit, queen, ready townhall or (gen4 C2) ready Spine/Spore
    Crawler within 7 that is below 50% with >= 75 missing health."""
    best = None
    statics = ready_list(ctx, SPINECRAWLER) + ready_list(ctx, SPORECRAWLER)
    for unit in ctx['army'] + own_list(ctx, QUEEN) + ctx['ready_townhalls'] + statics:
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


def queen_joins_defense(queen, role, defense_point, major):
    """gen4 C2: during a home threat defense and creep queens go to the defense station; in a
    major push (>= MAJOR_THREAT_SUPPLY) every queen within QUEEN_JOIN_RADIUS of it joins."""
    if defense_point is None:
        return False
    if role in ('defense', 'creep'):
        return True
    return major and dist2(queen, defense_point) <= QUEEN_JOIN_RADIUS * QUEEN_JOIN_RADIUS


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
    defense_point = ctx.get('defense_station')
    major = ctx['threat']['supply'] >= MAJOR_THREAT_SUPPLY
    for queen in queens:
        tag = queen['tag']
        if tag in ctx['claimed'] or is_casting(queen):
            continue
        # Inject only on the bound READY townhall with a positive tag (crash fix, plan C1).
        home = ready_halls.get(homes.get(tag, 0))
        station = home if home is not None else forward
        if station is None:
            station = queen
        joining = queen_joins_defense(queen, roles.get(tag, 'defense'), defense_point, major)
        if joining:
            # gen4 C2: defense/creep queens (and every queen within 35 during a major push)
            # gather at the spine anchor / threatened hall instead of their own hall.
            station = defense_point
            home = None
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
        if joining:
            # Walking to (or waiting at) the defense station; no creep tumors meanwhile.
            if dist2(queen, station) > 16:
                intents.extend(command(ctx, queen, 'move', point_target(ctx, station)))
            else:
                claim(ctx, tag)
            continue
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
    if ctx['incoming'] >= WAVE_BLOCK_INCOMING:
        # gen8 C2: an enemy army is in our half; the fight belongs at the fortress, not in
        # the open on the way out.
        return False
    if army['wave'] == 0 and now >= 360 and supply >= 20 and state['posture'] == 'normal':
        # gen8 C2: the forced first wave only in normal posture (the parent forced it in
        # defensive posture in 20/24 games at 7:10-8:10, just before CheatInsane's first push).
        return True
    if counter_attack_ready(ctx, state, supply, our_power, estimate):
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


def counter_attack_ready(ctx, state, supply, our_power, estimate):
    """gen8 C2: within COUNTER_WINDOW of a repelled major push, attack with >= 24 army supply
    when the army is at least COUNTER_POWER x the remembered enemy army (dead attackers drop out
    of memory when our units stand where they were last seen)."""
    army = state['army']
    if ctx['now'] - army['repelled_at'] > COUNTER_WINDOW:
        return False
    if supply < COUNTER_MIN_SUPPLY:
        return False
    return our_power >= COUNTER_POWER * estimate


def track_push_episode(ctx, state):
    """gen8 C2: a push episode lasts while enemies threaten our halls (plus 4 s). push_peak is
    its largest threat supply; when a major episode (>= MAJOR_THREAT_SUPPLY) ends, repelled_at
    opens the counter-attack window. Two scalars, no growth."""
    army = state['army']
    threat = ctx['threat']
    now = ctx['now']
    if threat['units']:
        if threat['supply'] > army['push_peak']:
            army['push_peak'] = threat['supply']
        return
    if army['push_peak'] > 0 and now - army['last_threat'] >= 4.0:
        if army['push_peak'] >= MAJOR_THREAT_SUPPLY:
            army['repelled_at'] = now
        army['push_peak'] = 0.0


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
    plan = {'point': None, 'point_air': None, 'hopeless': False, 'fallback': None, 'anchor': None}
    now = ctx['now']
    if not threat['units']:
        state['hopeless'] = False
        return plan
    info = map_info(ctx, state)
    halls = ctx['townhalls']
    centers = [threat['ground_center'], threat['center']]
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
        points.append(toward(hall, center, min(gap, 9.0)))
    plan['point'] = points[0]
    plan['point_air'] = points[1]
    anchor = ctx.get('defense_anchor')
    if anchor is not None:
        # gen4 C3: ground defenders hold just behind the spine line of the threatened hall
        # (parent games 05/07: the army met the push 8-10 ahead of its spines).
        plan['point'] = anchor
    plan['anchor'] = anchor
    center = threat['center']
    bonus = ctx['power_bonus']
    queens = [queen for queen in own_list(ctx, QUEEN) if dist2(queen, center) <= 400]
    # gen4 C3: spines of the anchored line count even while the enemy stands just outside 10.
    spines = [spine for spine in ready_list(ctx, SPINECRAWLER) if dist2(spine, center) <= 100
              or (anchor is not None and dist2(spine, anchor) <= 100)]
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
    track_push_episode(ctx, state)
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
    plan['mode'] = army['mode']
    if plan['center'] is None:
        plan['center'] = centroid([unit for unit in units if roles.get(unit['tag']) == 'main'])
    defense = defense_plan(ctx, state, units)
    plan['defend_point'] = defense['point']
    plan['defend_point_air'] = defense['point_air']
    plan['anchor'] = defense['anchor']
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


def anchored_fight(ctx, state, unit, anchor, assigned, rally):
    """gen4 C3 defense on the spine line. A unit shoots the best target in weapon reach while
    within ANCHOR_FIGHT of the anchor; with nothing in reach it walks back beyond ANCHOR_RETURN;
    near the anchor it attack-moves to the nearest enemy it can hit within ANCHOR_ENGAGE of the
    anchor (melee units surround what attacks the spines), otherwise it holds."""
    enemies = grid_near(ctx['enemy_grid'], 8.0, unit, 10.0)
    if unit['unit_type'] == ZERGLING and ctx['have_roach']:
        for enemy in enemies:
            if enemy['unit_type'] in (BANELING, 115) and dist2(enemy, unit) <= 16:
                return command(ctx, unit, 'move', point_target(ctx, anchor))
    gap2 = dist2(unit, anchor)
    target = pick_target(ctx, unit, enemies, assigned)
    if target is not None and gap2 <= ANCHOR_FIGHT * ANCHOR_FIGHT:
        state['stuck'].pop(unit['tag'], None)
        return attack_unit(ctx, unit, target, assigned)
    if gap2 > ANCHOR_FIGHT * ANCHOR_FIGHT:
        # Reinforcements far from the line fight their way to it.
        return command(ctx, unit, 'attack', point_target(ctx, anchor))
    if gap2 > ANCHOR_RETURN * ANCHOR_RETURN:
        # Between the line and the leash with nothing in reach: step back to the line.
        return command(ctx, unit, 'move', point_target(ctx, anchor))
    engage = [enemy for enemy in grid_near(ctx['enemy_grid'], 8.0, anchor, ANCHOR_ENGAGE)
              if can_attack(unit, enemy) and (not enemy['is_structure']
                                              or STATIC_DEFENSE.get(enemy['unit_type'], False))]
    if engage:
        return command(ctx, unit, 'attack', point_target(ctx, nearest(engage, unit)))
    claim(ctx, unit['tag'])
    return []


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
        elif (mode == 'defend' or role == 'home') and plan['anchor'] is not None:
            # gen4 C3: fight from the spine line of the threatened hall, no long chases.
            intents.extend(anchored_fight(ctx, state, unit, plan['anchor'], assigned, rally))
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


def overseer_control(obs, state):
    ctx = ctx_of(obs, state)
    intents = []
    plan = ctx.get('army_plan')
    info = map_info(ctx, state)
    overseers = sorted(ready_list(ctx, OVERSEER), key=lambda unit: unit['tag'])
    if not overseers or plan is None:
        return result('SUCCESS', state, intents)
    rally = plan['rally']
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
