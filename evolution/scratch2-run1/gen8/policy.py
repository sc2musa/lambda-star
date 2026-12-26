"""scratch2-run1-gen8 (edited from the parent scratch2-run1-gen6).

gen8 changes (plan.json R1-R6). Every change is gated on a state that the 14 recorded parent
wins never reach, so those games replay intent-identically (checked offline on all 14 traces):
 * rebuild crisis = crisis active and (doctrine variant is not the fortress, or the crisis began
   before 700 s). Parent crises: 00/01/02/05/06/08/12/15/22 (losses only); the one win with a
   crisis (16, fortress, 735 s) and loss 07 (fortress, 720 s) keep the parent behaviour.
 * bane guard = the scouted early-baneling or 12-pool signature (games 08/12/22 only).
R1 crisis evacuation: drones of unsafe halls spread over the safe bases farthest from the threat
   (each up to ideal + EVAC_OVERFILL) instead of all going to the base nearest the main; with no
   safe base they walk to the own hall / base site farthest from the threat and wait there
   (parent game 01: 53 drones sent into one rear base, 43 died there at 11:00).
R2 crisis economy: after CRISIS_CALM_DRONES s without enemies at our bases, every second larva is
   a drone until the safe bases are filled (at most CRISIS_REBUILD_DRONES drones).
R3 crisis retake: after CRISIS_RETAKE_CALM s calm, with fewer than CRISIS_RETAKE_BASES active
   bases, a lost base is retaken on the site expansion selection judges safe.
R4 backup hatchery: in a rebuild crisis with at most one ready resource hall left and that hall
   unsafe, a Hatchery is started on the free base site with the best refuge_score (farthest
   from the threat, the enemy start and every remembered enemy structure; game continuation
   and a comeback base; one attempt per BACKUP_COOLDOWN s).
R5 bane guard queens: against early Banelings / a ling flood the queen target is raised by
   BANE_GUARD_QUEENS (at most BANE_GUARD_MAX_QUEENS) until BANE_GUARD_UNTIL s.
R6 state: no new collection; state['crisis'] gains the fixed keys 'backup_at', 'retake_at' and
   'flee' (sticky flee point, cleared when the crisis ends).

scratch2-run1-gen6 description (retained):

gen6 (edited from the parent scratch2-run1-gen4; built on the
gen5 candidate code, which is gen4 plus the econ-first doctrine D1-D7).

gen6 changes (plan.json C1-C5):
C1 doctrine variant: a roach timing with an early ling group (>= 6 lings before 210 s) and the
   baneling / ling-flood signatures use the gen5 econ-first doctrine; a pure roach timing
   (no early lings) uses the gen4 fortress doctrine with its original release rules
   (fortress(), update_fortress_doctrine). Signature-free games are unchanged.
C2 emergency supply: in the econ stage against banelings or a ling flood a due Overlord is
   trained (or reserved) before emergency roaches and spines (emergency_supply).
C3 ling-flood worker defense: drones fight a scouted 12-pool at 3 per ling (up to 18 drones,
   up to 12 raiders) instead of 2 per ling up to 8 raiders.
C4 crisis early warning: in a crisis outside the fortress doctrine halls are judged unsafe at
   24 range and evacuated drones go to the safe base nearest our main.
C5 state: state['timing'] gains one fixed key ('variant'); no new collection.

scratch2-run1-gen5 description (retained):

gen5 changes (plan.json D1-D7): the scouted-timing doctrine becomes economy first, then army.
Without a signature (roach timing, early banelings, or the new ling flood) every intent equals
gen4 (verified by replaying the eleven recorded signature-free wins).
D1 signature: ling flood = six or more enemy Zerglings seen together before 150 s (12-pool).
D2 two stages: 'econ' from activation until 6:30 with >= 40 drones (7:30 at the latest, or 58
   drones), then 'army' until we are maxed (185 supply) or 15:00 without enemies at our bases;
   the first held push is recorded (held_at) but no longer ends the doctrine.
D3 econ stage: the parent's default drone schedule, drone target and tech; Evolution Chambers,
   Hydra/Lurker Dens, Infestation Pit and research (except Metabolic Boost) wait for 38 drones;
   Lair waits for 32 drones or 5:30; no extra timing queens.
D4 econ rescue: in the econ stage drones up to the schedule are made before queens, bases, tech
   and research reserve minerals, once the safety army stands and home is not overrun.
D5 safety army: hard floor of 8 (roach timing) / 12 (banelings, ling flood) army supply in the
   econ stage; 8 emergency Roaches and natural spines against banelings and a ling flood.
D6 army stage: hard army floor ARMY_FLOOR_V2 (20 at 6:30 to 100 at 12:00, at most 1.6 x drones),
   drones only replace losses (econ minimum = drones at the switch, at least 40), drone target
   48-66, the gen4 T3 tech (two Evos, dens, +1/+1/Glial not deferred), +2 queens, the 4+2
   spine line and the hold stance; while the army trails the floor (army_first) +2 and hydra
   upgrades do not reserve and no base beyond max(3, active) is reserved below 600 minerals.
D7 state: state['timing'] stays a fixed-size record (stage, switch time, drones at switch).

gen4 description (retained):

gen4 changes (plan.json T1-T9): a scouted timing defense. Without the timing signature
every intent equals gen3 (verified by replaying all recorded parent wins and gen3 seed 20).
T1 signature: the first enemy Roach is seen at 210-250 s after a Roach Warren sighting
   (roach timing), or a Baneling is seen before 240 s (early banelings). The doctrine ends once
   a >= 40-supply push at our bases has been held, at 12:00 without a threat, or at 185 supply.
T2 economy: drone schedule FORT_ECON and a 58-drone cap, hard army floor FORT_FLOOR (0.9 x
   drones), ready halls + 2 queens from 6:00.
T3 tech: two Evolution Chambers early, +1/+1 and Glial not deferred, Hydra/Lurker Den as soon
   as possible, 40% lurker share without enemy air.
T4 spine line 4 + 2 from 6:30, rally on creep 4.5 in front of the forward hall, 3 natural
   spines against early banelings.
T5 hold stance: the army fights at the spine line of the threatened hall and engages only at
   >= 1.4 x local power; lurkers burrow on an arc at the hold point.
T6 drone evacuation from unsafe halls (gen3 S3) also in timing defense.
T7 no attack wave into a stronger enemy before the push is held.
T9 state['timing'] and state['stance'] are fixed-size records.

gen3 changes (plan.json S1-S6). Every change is gated so that the parent's intents are
reproduced exactly until a collapse or a gas deadlock happens; all ten recorded parent
wins replay with zero intent differences (verified offline on the recorded traces).
S1 crisis trigger: a defense that stays hopeless for 14 s, or the loss of a ready resource
   townhall, between 5:00 and 15:00 (afterwards, once a crisis happened, at any time) enters
   crisis mode (update_crisis). It ends after 45 s without enemies at our bases with our
   army at >= 0.8 x the remembered enemy power, after 120 s calm, or at 180 supply.
S2 anchored crisis defense: the army, lurkers and spare queens hold a point 4.5 in front
   of an anchor hall (natural, else the safest hall nearest the main) with a 13 leash and
   engage a threat at another base only with >= 1.3 x its local power; no attack waves.
S3 drone evacuation: halls whose nearby enemy ground power exceeds their defenders are
   unsafe; their mineral, gas and idle drones go to the safe base with the most free
   mineral slots; worker assignment, transfers and gas skip unsafe bases.
S4 crisis production: larvae make army before drones (drones only below 24), up to
   ready halls + 4 queens, 4-8 spines (one more per 3 drones the safe bases cannot employ)
   plus a spore against air at the anchor; tech is
   limited to Pool/Warren/Lair/Hydra Den/extractor replacement; no research, no new bases.
S5 gas deadlock release: gas mining resumes after 100 s of continuous gas_off and the
   float rule may not switch it off again for 60 s (parent game 20: gas off 655-1465 s,
   army became 130 Zerglings).
S6 state lifecycle: hall_seen and evac are keyed by live hall tags and pruned each tick.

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

# gen3 S1: crisis trigger and exit (game seconds; calibration from the parent traces:
# hopeless spans in the ten wins are at most 11.4 s, in the first-push losses 14.6-60 s).
CRISIS_WINDOW = [300.0, 900.0]
CRISIS_HOPELESS_SECONDS = 14.0
CRISIS_CALM_EXIT = 45.0
CRISIS_CALM_FORCE = 120.0
CRISIS_MIN_SECONDS = 30.0
CRISIS_EXIT_SUPPLY = 180
# gen3 S2: hold geometry and engagement threshold away from the anchor.
CRISIS_HOLD_OFFSET = 4.5
CRISIS_LEASH = 13.0
CRISIS_AWAY_RATIO = 1.3
# gen3 S3: a hall is unsafe when enemy ground power within this radius exceeds
# max(CRISIS_DANGER_MIN, CRISIS_DANGER_RATIO x its defenders).
CRISIS_DANGER_RADIUS = 14.0
CRISIS_DANGER_MIN = 4.0
CRISIS_DANGER_RATIO = 1.2
CRISIS_EVAC_SECONDS = 15.0
# gen3 S4: production while in crisis.
CRISIS_DRONE_FLOOR = 24
CRISIS_SPINES = 4
CRISIS_MAX_SPINES = 8
CRISIS_EXTRA_QUEENS = 4
CRISIS_MAX_QUEENS = 10
CRISIS_TECH = {89: True, 88: True, 97: True, 100: True, 91: True}
# gen3 S5: gas deadlock release.
GAS_DEADLOCK_SECONDS = 100.0
GAS_RESUME_HOLD = 60.0

# gen4 T1: timing signature (game seconds; calibrated on the 24 recorded parent traces:
# roach-timing losses see the first Roach at 222-233 s after a Warren at 199-207 s, wins see
# Roaches at 194-196 s or 260-263 s; early Banelings at 203 s only in losses, 299 s in a win).
TIMING_ROACH_WINDOW = [210.0, 250.0]
TIMING_BANE_BEFORE = 240.0
# Push tracking and release.
FORT_BIG_SUPPLY = 24.0
FORT_PUSH_PEAK = 40.0
FORT_PUSH_CALM = 20.0
FORT_TIMEOUT = 720.0
FORT_RELEASE_SUPPLY = 185
# gen4 T2: economy and army floor in timing defense (calibration needed).
FORT_ECON = [[0, 0], [180, 22], [240, 32], [300, 40], [360, 46], [420, 51], [480, 55], [540, 58]]
FORT_DRONE_CAP = 58
FORT_FLOOR = [[0, 0], [300, 8], [360, 14], [420, 24], [480, 34], [540, 46], [600, 58], [660, 66]]
FORT_FLOOR_DRONE_SHARE = 0.9
FORT_QUEENS_AT = 360.0
FORT_EXTRA_QUEENS = 2
FORT_MAX_QUEENS = 8
# gen4 T3: research that is not deferred by build mode (+1 missile, +1 carapace, Glial).
FORT_RESEARCH = {59: True, 56: True, 2: True}
FORT_LURKER_SHARE = 0.40
# gen4 T4: spine line.
FORT_SPINE_START = 390.0
FORT_SPINE_FREE = 420.0
FORT_SPINES_FORWARD = 4
FORT_SPINES_SECOND = 2
FORT_RALLY_AT = 330.0
# gen4 T5: hold stance.
FORT_SMALL_THREAT = 6.0
FORT_ENGAGE = 1.4
FORT_LEAVE = 1.1
FORT_ENGAGE_DWELL = 3.0
FORT_ANCHOR_STICKY = 10.0
FORT_LEASH = 8.0
FORT_HOLD_OFFSET = 4.5
FORT_SPINE_BACKOFF = 2.5
# gen4 T7: wave gate.
FORT_WAVE_RATIO = 1.3
FORT_WAVE_MIN_ESTIMATE = 10.0

# gen5 D1: ling flood signature (game 12: six lings at 131 s; recorded wins: 162 s or later).
LING_FLOOD_BEFORE = 150.0
# gen5 D2: doctrine stages and release (game seconds).
DOCTRINE_ARMY_AT = 390.0
DOCTRINE_ARMY_LATEST = 450.0
DOCTRINE_ARMY_MIN_DRONES = 40
DOCTRINE_ARMY_DRONES = 58
DOCTRINE_RELEASE_TIME = 900.0
# gen5 D3/D4: econ stage. Tech and research wait for ECON_TECH_DRONES drones, the Lair for
# ECON_LAIR_DRONES drones or ECON_LAIR_TIME; the rescue makes drones up to the schedule minus
# ECON_RESCUE_MARGIN before reservations.
ECON_TECH_DRONES = 38
ECON_LAIR_DRONES = 32
ECON_LAIR_TIME = 330.0
ECON_RESCUE_MARGIN = 2.0
ECON_DEFERRED_TECH = {90: True, 91: True, 504: True, 94: True}
# gen5 D5: safety army supply in the econ stage by signature; emergency Roaches vs lings/banes.
SAFETY_ARMY = {'roach_timing': 8.0, 'early_banelings': 12.0, 'ling_flood': 12.0}
SAFETY_ROACHES = 8
# gen5 D6: army stage floor by game second (calibration needed), drone share cap and drones.
ARMY_FLOOR_V2 = [[390, 20], [450, 36], [510, 52], [570, 68], [630, 84], [720, 100], [900, 120]]
ARMY_FLOOR_V2_DRONE_SHARE = 1.6
ARMY_STAGE_DRONE_MIN = 48
ARMY_STAGE_DRONE_CAP = 66
ARMY_STAGE_BASE_BANK = 600

# gen6 C1: doctrine variant per signature. A roach timing seen together with an early ling
# group (>= 6 lings before 210 s: games 05/14/19) uses the gen5 economy-first doctrine
# ('econ'); a roach timing without early lings (games 02/07/16) keeps the gen4 fortress
# doctrine ('fortress'); early banelings and a ling flood use the econ doctrine.
VARIANT_ECON = 'econ'
VARIANT_FORTRESS = 'fortress'
# gen6 C3: workers fight a 12-pool ling flood at 3 drones per ling, up to this many raiders.
FLOOD_PULL_PER_RAIDER = 3
FLOOD_PULL_MAX = 18
FLOOD_MAX_RAIDERS = 12
# gen6 C4: in a crisis outside the fortress doctrine a hall is unsafe when the enemy ground
# power within this radius (instead of CRISIS_DANGER_RADIUS) outweighs its defenders.
CRISIS_WARN_RADIUS = 24.0

# gen8 R1-R5 (loss-only gates; calibration needed, no live games yet).
REBUILD_CRISIS_BEFORE = 700.0
EVAC_OVERFILL = 6
FLEE_ARRIVED = 6.0
CRISIS_CALM_DRONES = 20.0
CRISIS_REBUILD_DRONES = 50
CRISIS_REBUILD_ARMY = 12.0
CRISIS_RETAKE_CALM = 45.0
CRISIS_RETAKE_BASES = 3
CRISIS_RETAKE_COOLDOWN = 30.0
BACKUP_COOLDOWN = 60.0
BANE_GUARD_QUEENS = 2
BANE_GUARD_MAX_QUEENS = 5
BANE_GUARD_UNTIL = 360.0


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
            'gas_off': False, 'gas_off_since': -1.0, 'gas_hold_until': -1.0,
            'crisis': {'active': False, 'since': -1.0, 'count': 0, 'calm_since': -1.0,
                       'anchor': 0, 'front': None, 'reason': '', 'ended': -1.0,
                       'backup_at': -999.0, 'retake_at': -999.0, 'flee': None},
            'hall_seen': {}, 'evac': {},
            'timing': {'active': False, 'since': -1.0, 'reason': '', 'ended': -1.0, 'end_reason': '',
                       'peak': 0.0, 'last_big': -1.0, 'calm_since': -1.0,
                       'stage': '', 'switch': -1.0, 'switch_drones': 0, 'held_at': -1.0,
                       'variant': ''},
            'stance': {'anchor': 0, 'anchor_since': -1.0, 'mode': 'hold', 'good_since': -1.0,
                       'confirmed': False},
            'army': {'mode': 'gather', 'since': 0.0, 'wave': 0, 'gather_start': -1.0,
                     'wave_supply': 0.0, 'last_retreat': -999.0, 'wave_start_count': 0,
                     'last_threat': -999.0, 'threat_start': -1.0, 'target': None, 'retreats': 0}}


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
    if ctx.get('crisis') and ctx.get('crisis_hold') is not None:
        # gen3 S2: in crisis every rally user (army, queens, lurkers, overseers, creep)
        # gathers at the anchor's hold point.
        ctx['rally'] = ctx['crisis_hold']
        return ctx['rally']
    info = map_info(ctx, state)
    hall = forward_townhall(ctx, state)
    if hall is None:
        rally = toward(info['start'], info['center'], 8.0)
    elif dist2(hall, info['start']) < 9:
        rally = toward(hall, info['nat_site'], 10.0)
    elif state['posture'] == 'defensive' or (ctx.get('timing') and ctx['now'] >= FORT_RALLY_AT):
        # Defensive posture (change C6): hold on creep in front of the forward hatchery,
        # next to its spines and queens, instead of 8 out in the open. gen4 T4: the timing
        # defense gathers there from 5:30 as well.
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
    if roaches >= 1 and 'first_roach' not in intel:
        # gen4 T1: time of the first enemy Roach/Ravager sighting (timing signature input).
        intel['first_roach'] = now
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
        if now - record['seen'] > INCOMING_SECONDS:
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
    # gen3 S6: evacuation records of destroyed halls or past their expiry are never read.
    evac = state['evac']
    for tag in list(evac.keys()):
        if tag not in own or evac[tag] <= ctx['now']:
            evac.pop(tag)


# ================================================================ crisis defense (gen3)
def hall_danger(ctx, hall):
    """Enemy ground combat power (visible, non-worker) within the danger radius of a hall:
    CRISIS_DANGER_RADIUS, or CRISIS_WARN_RADIUS during an early-warning crisis (gen6 C4)."""
    power = 0.0
    radius = CRISIS_WARN_RADIUS if crisis_early_warning(ctx) else CRISIS_DANGER_RADIUS
    limit = radius * radius
    for enemy in ctx['enemy_combat']:
        if enemy['is_flying'] or dist2(enemy, hall) > limit:
            continue
        power += POWER.get(enemy['unit_type'], 0.0) * health_fraction(enemy)
    return power


def hall_defense(ctx, hall):
    """Our army and queens within 16 of a hall plus 3 per ready spine within 10."""
    bonus = ctx['power_bonus']
    near = [unit for unit in ctx['army'] + own_list(ctx, QUEEN) if dist2(unit, hall) <= 256]
    spines = [spine for spine in ready_list(ctx, SPINECRAWLER) if dist2(spine, hall) <= 100]
    return group_power(near, bonus) + 3.0 * len(spines)


def crisis_early_warning(ctx):
    """gen6 C4: a crisis outside the fortress doctrine. In every recorded game where it
    happened (gen4 00/01/05/06/08/12/15/22, gen5 00/01/05/06/08/12/15/22) we lost; drones
    left a hall only once the enemy stood within 14 of it (game 00: 21 drones lost at the
    fourth base in 8 s at 11:31). Halls are therefore judged at CRISIS_WARN_RADIUS and the
    evacuated drones go to the safe base deepest in our territory. A game whose doctrine was
    the fortress keeps the gen4 crisis even after the doctrine ended (win 16: crisis at
    12:10 after the push was held at 9:56)."""
    return bool(ctx.get('crisis')) and ctx.get('doctrine_variant') != VARIANT_FORTRESS


def rebuild_crisis(ctx, state):
    """gen8 gate: a crisis outside the fortress doctrine, or one that began before
    REBUILD_CRISIS_BEFORE. In the parent's recorded games this state exists only in losses
    (00/01/02/05/06/08/12/15/22); win 16 (fortress crisis at 735 s) and loss 07 (fortress,
    720 s) do not reach it and keep the parent's crisis behaviour."""
    if not ctx.get('crisis'):
        return False
    crisis = state['crisis']
    return ctx.get('doctrine_variant') != VARIANT_FORTRESS or crisis['since'] < REBUILD_CRISIS_BEFORE


def crisis_calm_seconds(ctx, state):
    """Seconds since enemies were last at our bases during the current crisis (0 while some
    stand there); crisis['calm_since'] is maintained by update_crisis."""
    since = state['crisis']['calm_since']
    if since < 0 or ctx['threat']['units']:
        return 0.0
    return ctx['now'] - since


def threat_focus(ctx, state):
    """Where the danger is: the ground threat at our bases, else the crisis front, else the
    newest remembered enemy army position, else the enemy start."""
    center = ctx['threat']['ground_center']
    if center is not None:
        return center
    front = state['crisis'].get('front')
    if front is not None:
        return front
    newest = None
    for record in state['enemy_army'].values():
        if record['flying']:
            continue
        if newest is None or record['seen'] > newest['seen']:
            newest = record
    if newest is not None:
        return {'x': newest['x'], 'y': newest['y']}
    return map_info(ctx, state)['enemy']


def bane_guard(ctx):
    """gen8 gate: the scouted early-baneling / 12-pool doctrine (games 08/12/22 only)."""
    return ctx.get('timing_reason') in ('early_banelings', 'ling_flood')


def hall_unsafe(ctx, hall):
    danger = hall_danger(ctx, hall)
    return danger >= CRISIS_DANGER_MIN and danger > CRISIS_DANGER_RATIO * hall_defense(ctx, hall)


def detect_hall_loss(ctx, state):
    """True when a ready resource townhall seen before is no longer an own unit. Tags are
    never reused and a Lair/Hive morph keeps the tag, so a morph is not a loss. hall_seen
    holds only live ready resource halls (rebuilt every tick)."""
    seen = state['hall_seen']
    lost = False
    for tag in list(seen.keys()):
        if tag not in ctx['own']:
            lost = True
            seen.pop(tag)
    for hall in resource_townhalls(ctx, True):
        seen[hall['tag']] = True
    return lost


def choose_crisis_anchor(ctx, state):
    """Sticky anchor: the previous anchor while it lives; otherwise the natural when it is
    not overrun, else the safe ready resource hall nearest our main (any hall if none)."""
    crisis = state['crisis']
    current = ctx['own'].get(crisis['anchor'])
    if current is not None and current['build_progress'] >= 1.0 and current['unit_type'] in TOWNHALL_TYPES:
        return current
    info = map_info(ctx, state)
    halls = resource_townhalls(ctx, True)
    if not halls:
        halls = list(ctx['ready_townhalls'])
    if not halls:
        return None
    safe = [hall for hall in halls if not hall_unsafe(ctx, hall)]
    pool = safe if safe else halls
    nat = [hall for hall in pool if dist2(hall, info['nat_site']) <= 36]
    if nat:
        return nat[0]
    return min(pool, key=lambda hall: (dist2(hall, info['start']), hall['tag']))


def update_crisis_geometry(ctx, state):
    """Anchor, front direction and hold point; ctx['crisis_hold'] feeds rally_point."""
    crisis = state['crisis']
    info = map_info(ctx, state)
    anchor = choose_crisis_anchor(ctx, state)
    if anchor is None:
        ctx['crisis_anchor'] = None
        ctx['crisis_hold'] = None
        return
    if anchor['tag'] != crisis['anchor']:
        crisis['anchor'] = anchor['tag']
        crisis['front'] = None
    center = ctx['threat']['ground_center']
    if center is not None and dist2(center, anchor) <= 900:
        crisis['front'] = {'x': center['x'], 'y': center['y']}
    front = crisis['front'] if crisis['front'] is not None else info['center']
    if dist2(front, anchor) < 4.0:
        front = info['center']
    ctx['crisis_anchor'] = anchor
    ctx['crisis_hold'] = toward(anchor, front, CRISIS_HOLD_OFFSET)


def update_unsafe_halls(ctx, state):
    """In crisis: halls whose enemy ground power exceeds their defenders stay unsafe for
    CRISIS_EVAC_SECONDS (refreshed while the danger lasts); ctx['unsafe_halls'] lists them."""
    unsafe = {}
    if ctx['crisis'] or ctx.get('timing'):
        # gen4 T6: the timing defense evacuates overrun halls as well.
        now = ctx['now']
        evac = state['evac']
        for hall in resource_townhalls(ctx, True):
            if hall_unsafe(ctx, hall):
                evac[hall['tag']] = now + CRISIS_EVAC_SECONDS
        for tag in evac:
            if evac[tag] > now and tag in ctx['own']:
                unsafe[tag] = True
    ctx['unsafe_halls'] = unsafe


def update_crisis(ctx, state):
    """gen3 S1: enter crisis after a sustained hopeless defense or a lost resource hall;
    leave after calm at our bases. Before the first crisis nothing here changes an intent."""
    crisis = state['crisis']
    now = ctx['now']
    lost = detect_hall_loss(ctx, state)
    if not crisis['active']:
        eligible = crisis['count'] > 0 or CRISIS_WINDOW[0] <= now <= CRISIS_WINDOW[1]
        hopeless_long = state['hopeless'] and now - state['hopeless_since'] >= CRISIS_HOPELESS_SECONDS
        if eligible and (hopeless_long or lost) and ctx['supply_used'] < CRISIS_EXIT_SUPPLY:
            crisis['active'] = True
            crisis['since'] = now
            crisis['count'] += 1
            crisis['calm_since'] = -1.0
            crisis['anchor'] = 0
            crisis['front'] = None
            crisis['reason'] = 'hall_lost' if lost else 'hopeless'
            ctx['crisis_started'] = True
    else:
        if ctx['threat']['units']:
            crisis['calm_since'] = -1.0
        elif crisis['calm_since'] < 0:
            crisis['calm_since'] = now
        calm = now - crisis['calm_since'] if crisis['calm_since'] >= 0 else 0.0
        strong = ctx['posture_power'] >= 0.8 * ctx['enemy_est']['power']
        done = calm >= CRISIS_CALM_EXIT and (strong or calm >= CRISIS_CALM_FORCE)
        if (done and now - crisis['since'] >= CRISIS_MIN_SECONDS) or ctx['supply_used'] >= CRISIS_EXIT_SUPPLY:
            crisis['active'] = False
            crisis['ended'] = now
            crisis['anchor'] = 0
            crisis['front'] = None
            crisis['calm_since'] = -1.0
            crisis['flee'] = None
            state['evac'].clear()
            ctx['crisis_ended'] = True
    ctx['crisis'] = crisis['active']
    if crisis['active']:
        update_crisis_geometry(ctx, state)
    else:
        ctx['crisis_anchor'] = None
        ctx['crisis_hold'] = None
    update_unsafe_halls(ctx, state)


# ================================================================ timing defense (gen4)
def timing_signature(ctx, state):
    """gen4 T1: the reason the scouted enemy build is a timing build, or '' (confirmed
    sightings only). Roach timing: the first Roach is seen within TIMING_ROACH_WINDOW and a
    Roach Warren was seen at or before it. Early banelings: a Baneling before 240 s."""
    intel = state['intel']
    first = intel.get('first_roach')
    warren = intel.get('roach_warren')
    if (first is not None and warren is not None and warren <= first
            and TIMING_ROACH_WINDOW[0] <= first <= TIMING_ROACH_WINDOW[1]):
        return 'roach_timing'
    if intel.get('banelings', 999.0) < TIMING_BANE_BEFORE:
        return 'early_banelings'
    if intel.get('early_lings', 999.0) < LING_FLOOD_BEFORE:
        # gen5 D1: a 12-pool ling flood (six lings seen together before 2:30).
        return 'ling_flood'
    return ''


def update_timing_doctrine(ctx, state):
    """gen4 T1: activate the timing defense once when the signature is confirmed; track
    the push at our bases (peak and last >= FORT_BIG_SUPPLY sighting) and release the doctrine
    for good when the push is held, at FORT_TIMEOUT without a threat, or near max supply.
    ctx['timing'] publishes whether it is active; nothing changes intents while it is off."""
    timing = state['timing']
    now = ctx['now']
    if not timing['active'] and timing['ended'] < 0:
        reason = timing_signature(ctx, state)
        if reason:
            timing['active'] = True
            timing['since'] = now
            timing['reason'] = reason
            timing['variant'] = doctrine_variant(reason, state['intel'])
            timing['stage'] = 'econ' if timing['variant'] == VARIANT_ECON else ''
    if timing['active'] and timing['variant'] == VARIANT_FORTRESS:
        update_fortress_doctrine(ctx, timing)
    elif timing['active']:
        update_doctrine_stage(ctx, timing)
        threat_units = ctx['threat']['units']
        big = max(ctx['threat']['supply'], ctx['incoming'])
        if big >= FORT_BIG_SUPPLY:
            timing['last_big'] = now
        # The peak counts only enemies at our bases, so an army that walks into our half and
        # turns back does not count as a held push.
        if ctx['threat']['supply'] > timing['peak']:
            timing['peak'] = ctx['threat']['supply']
        if threat_units:
            timing['calm_since'] = -1.0
        elif timing['calm_since'] < 0:
            timing['calm_since'] = now
        calm = timing['calm_since'] >= 0
        end = ''
        if (timing['held_at'] < 0 and timing['peak'] >= FORT_PUSH_PEAK and calm and timing['last_big'] >= 0
                and now - timing['last_big'] >= FORT_PUSH_CALM):
            # gen5 D2: a held push is recorded; the doctrine continues because CheatInsane
            # re-maxes within about two minutes (gen4 games 05/07/19: crisis after 'held').
            timing['held_at'] = now
        if now >= DOCTRINE_RELEASE_TIME and calm:
            end = 'timeout'
        elif ctx['supply_used'] >= FORT_RELEASE_SUPPLY:
            end = 'maxed'
        if end:
            timing['active'] = False
            timing['ended'] = now
            timing['end_reason'] = end
            timing['stage'] = ''
    ctx['timing'] = timing['active']
    ctx['timing_stage'] = timing['stage'] if timing['active'] else ''
    ctx['timing_reason'] = timing['reason'] if timing['active'] else ''
    ctx['timing_variant'] = timing['variant'] if timing['active'] else ''
    # gen6 C4: the variant chosen at activation, kept after the doctrine ends.
    ctx['doctrine_variant'] = timing['variant']


def update_doctrine_stage(ctx, timing):
    """gen5 D2: the econ stage lasts until 6:30 with >= 40 drones, 7:30 at the latest, or
    DOCTRINE_ARMY_DRONES drones; the army stage then lasts until release. The drone count at
    the switch (at least DOCTRINE_ARMY_MIN_DRONES) is what the army stage replaces."""
    if timing['stage'] != 'econ':
        return
    now = ctx['now']
    drones = ctx['drones_total']
    if (drones >= DOCTRINE_ARMY_DRONES or now >= DOCTRINE_ARMY_LATEST
            or (now >= DOCTRINE_ARMY_AT and drones >= DOCTRINE_ARMY_MIN_DRONES)):
        timing['stage'] = 'army'
        timing['switch'] = now
        timing['switch_drones'] = max(drones, DOCTRINE_ARMY_MIN_DRONES)


def doctrine_variant(reason, intel):
    """gen6 C1: which doctrine answers the confirmed signature. A roach timing whose enemy
    also showed >= 6 lings together before 210 s (intel['early_lings'], recorded before the
    first Roach in every such game) gets the econ-first doctrine; a pure roach timing keeps
    the fortress doctrine of gen4; banelings and a ling flood get the econ-first doctrine."""
    if reason == 'roach_timing' and 'early_lings' not in intel:
        return VARIANT_FORTRESS
    return VARIANT_ECON


def update_fortress_doctrine(ctx, timing):
    """gen6 C1: the gen4 T1 release rules, unchanged: the fortress doctrine ends when a
    >= FORT_PUSH_PEAK push at our bases is held (FORT_PUSH_CALM s after the last big sighting),
    at FORT_TIMEOUT without a threat, or at FORT_RELEASE_SUPPLY supply. It has no stages."""
    now = ctx['now']
    big = max(ctx['threat']['supply'], ctx['incoming'])
    if big >= FORT_BIG_SUPPLY:
        timing['last_big'] = now
    if ctx['threat']['supply'] > timing['peak']:
        timing['peak'] = ctx['threat']['supply']
    if ctx['threat']['units']:
        timing['calm_since'] = -1.0
    elif timing['calm_since'] < 0:
        timing['calm_since'] = now
    calm = timing['calm_since'] >= 0
    end = ''
    if (timing['peak'] >= FORT_PUSH_PEAK and calm and timing['last_big'] >= 0
            and now - timing['last_big'] >= FORT_PUSH_CALM):
        end = 'held'
    elif now >= FORT_TIMEOUT and calm:
        end = 'timeout'
    elif ctx['supply_used'] >= FORT_RELEASE_SUPPLY:
        end = 'maxed'
    if end:
        timing['active'] = False
        timing['ended'] = now
        timing['end_reason'] = end


def fortress(ctx):
    """gen6 C1: the gen4 fortress doctrine is active (pure roach timing)."""
    return ctx.get('timing_variant') == VARIANT_FORTRESS


def doctrine_econ(ctx):
    return ctx.get('timing_stage') == 'econ'


def doctrine_army(ctx):
    return ctx.get('timing_stage') == 'army'


def army_first(ctx):
    """gen5 D6: army stage with army supply still below the hard floor; larvae and money
    then go to units before further bases and late upgrades."""
    return doctrine_army(ctx) and ctx['army_supply'] < ctx.get('hard_floor', 0.0)


def home_held(ctx):
    """No enemy at our bases, or our army and queens there at least match its power."""
    threat = ctx['threat']
    if not threat['units']:
        return True
    defenders = ctx['army'] + own_list(ctx, QUEEN)
    return group_power(defenders, ctx['power_bonus']) >= threat['power']


def safety_army(ctx):
    """gen5 D5: econ-stage army supply that precedes the rescue drones."""
    return SAFETY_ARMY.get(ctx.get('timing_reason', ''), 0.0)


def reset_stance(stance):
    stance['anchor'] = 0
    stance['anchor_since'] = -1.0
    stance['mode'] = 'hold'
    stance['good_since'] = -1.0
    stance['confirmed'] = False


def stance_anchor(ctx, state, center):
    """Sticky anchor: the ready resource hall nearest the ground threat; the previous anchor is
    kept for FORT_ANCHOR_STICKY s while it lives and the threat stays within 30 of it."""
    stance = state['stance']
    halls = resource_townhalls(ctx, True)
    if not halls:
        halls = list(ctx['ready_townhalls'])
    if not halls:
        return None
    now = ctx['now']
    current = ctx['own'].get(stance['anchor'])
    valid = (current is not None and current['build_progress'] >= 1.0
             and current['unit_type'] in TOWNHALL_TYPES)
    if valid and dist2(current, center) <= 900 and now - stance['anchor_since'] < FORT_ANCHOR_STICKY:
        return current
    best = nearest(halls, center)
    if not valid or best['tag'] != current['tag']:
        # A new anchor starts in hold; the engage decision is re-confirmed there.
        stance['anchor'] = best['tag']
        stance['mode'] = 'hold'
        stance['good_since'] = -1.0
        stance['confirmed'] = False
    stance['anchor_since'] = now
    return best


def stance_local_power(ctx, units, anchor):
    """[ours, theirs] around the anchor: our army within 30, queens within 20 and 3 per
    ready spine within 12 against visible enemy combat units within 30."""
    bonus = ctx['power_bonus']
    ours_units = [unit for unit in units if dist2(unit, anchor) <= 900]
    queens = [queen for queen in ready_list(ctx, QUEEN) if dist2(queen, anchor) <= 400]
    spines = [spine for spine in ready_list(ctx, SPINECRAWLER) if dist2(spine, anchor) <= 144]
    enemies = [enemy for enemy in ctx['enemy_combat'] if dist2(enemy, anchor) <= 900]
    pair = matchup_power(ours_units + queens, enemies, bonus)
    return [pair[0] + 3.0 * len(spines), pair[1]]


def stance_hold_point(ctx, anchor, center):
    """2.5 behind the centroid of >= 2 ready spines within 12 of the anchor, else 4.5 from the
    anchor toward the threat."""
    spines = [spine for spine in ready_list(ctx, SPINECRAWLER) if dist2(spine, anchor) <= 144]
    if len(spines) >= 2:
        middle = centroid(spines)
        return toward(middle, anchor, FORT_SPINE_BACKOFF)
    return toward(anchor, center, FORT_HOLD_OFFSET)


def timing_stance(ctx, state, units):
    """gen4 T5: hold or engage at the threatened hall while the timing defense is active
    and a ground threat of >= FORT_SMALL_THREAT power stands at our bases (not in crisis).
    Engage needs >= FORT_ENGAGE x local power for FORT_ENGAGE_DWELL s and ends below
    FORT_LEAVE x; a small local threat is engaged without confirmation. Returns None when the
    stance does not apply (the parent defend behaviour then runs)."""
    stance = state['stance']
    if not ctx.get('timing') or ctx.get('crisis'):
        reset_stance(stance)
        return None
    threat = ctx['threat']
    center = threat['ground_center']
    ground_power = 0.0
    for enemy in threat['units']:
        if not enemy['is_flying']:
            ground_power += POWER.get(enemy['unit_type'], 0.0) * health_fraction(enemy)
    if center is None or ground_power < FORT_SMALL_THREAT:
        reset_stance(stance)
        return None
    anchor = stance_anchor(ctx, state, center)
    if anchor is None:
        reset_stance(stance)
        return None
    now = ctx['now']
    power = stance_local_power(ctx, units, anchor)
    ours = power[0]
    theirs = power[1]
    ratio = ours / theirs if theirs > 0 else 99.0
    if theirs < FORT_SMALL_THREAT:
        stance['mode'] = 'engage'
        stance['confirmed'] = False
        stance['good_since'] = -1.0
    else:
        if stance['mode'] == 'engage' and (not stance['confirmed'] or ratio < FORT_LEAVE):
            stance['mode'] = 'hold'
            stance['confirmed'] = False
            stance['good_since'] = -1.0
        if stance['mode'] == 'hold':
            if ratio >= FORT_ENGAGE:
                if stance['good_since'] < 0:
                    stance['good_since'] = now
                elif now - stance['good_since'] >= FORT_ENGAGE_DWELL:
                    stance['mode'] = 'engage'
                    stance['confirmed'] = True
            else:
                stance['good_since'] = -1.0
    return {'mode': stance['mode'], 'hold': stance_hold_point(ctx, anchor, center), 'anchor': anchor,
            'ratio': ratio}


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
    if doctrine_econ(ctx):
        # gen5 D5: the econ stage keeps only a safety army ahead of the drone schedule.
        value = max(value, safety_army(ctx))
    elif doctrine_army(ctx):
        # gen5 D6: army-first ramp for the scouted 8:00-9:30 push (at most 1.6 x drones).
        value = max(value, min(interpolate(ARMY_FLOOR_V2, ctx['now']),
                               max(12.0, ARMY_FLOOR_V2_DRONE_SHARE * drones)))
    elif fortress(ctx):
        # gen4 T2 (gen6 C1 fortress): anticipation floor for the scouted 8:30-9:30 push.
        value = max(value, min(interpolate(FORT_FLOOR, ctx['now']), FORT_FLOOR_DRONE_SHARE * drones))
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
    if doctrine_army(ctx):
        # gen5 D6: the army stage only replaces drones lost since the switch.
        return min(state['timing']['switch_drones'], ctx['drone_target'])
    if fortress(ctx):
        # gen4 T2 (gen6 C1 fortress): lower drone schedule while the fortress is active.
        return min(interpolate(FORT_ECON, ctx['now']), ctx['drone_target'])
    # gen5 D3: the econ stage keeps the default schedule (gen4 used FORT_ECON here).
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
    if doctrine_army(ctx):
        # gen5 D6: drones stay between the count at the switch (at least 48) and 66 while
        # the army ramps; the econ stage keeps the default target (gen4 capped it at 58).
        keep = max(state['timing']['switch_drones'], ARMY_STAGE_DRONE_MIN)
        target = min(target, keep, ARMY_STAGE_DRONE_CAP)
    elif fortress(ctx):
        # gen4 T2 (gen6 C1 fortress): drone cap until the scouted push is held.
        target = min(target, FORT_DRONE_CAP)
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
    update_timing_doctrine(ctx, state)
    update_crisis(ctx, state)
    ctx['floor'] = army_floor(ctx, state)
    ctx['hard_floor'] = hard_army_floor(ctx, state)
    ctx['drone_target'] = drone_target(ctx, state)
    ctx['econ_min'] = econ_minimum(ctx, state)
    if ctx['crisis']:
        # gen3 S4: no drone schedule while in crisis; larva_choice decides.
        ctx['econ_min'] = 0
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
    if army_first(ctx) and ctx['obs']['minerals'] < ARMY_STAGE_BASE_BANK:
        # gen5 D6: no fourth base reserved while the army stage trails its floor (drones are
        # capped at 48-66 then); a mineral bank still expands.
        want = min(want, max(3, active))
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
    guard = doctrine_guard(ctx)
    if not (ctx['pressure'] or ctx['prepare'] or guard) or not has_ready(ctx, SPAWNINGPOOL):
        return result('SUCCESS', state, [])
    intents = []
    info = map_info(ctx, state)
    if guard:
        # gen6 C2: against banelings or a ling flood the emergency roaches and spines spend
        # before supply_production runs (gen5 game 22: 40/40 from 4:54 to 5:42, 11 roaches
        # and 3 spines bought while no Overlord started); a due Overlord comes first here.
        intents.extend(emergency_supply(ctx))
    if structure_count(ctx, ROACHWARREN) == 0:
        if can_pay(ctx, ctx['cost'][ROACHWARREN]):
            intents.extend(build_tech_structure(ctx, state, ROACHWARREN))
        else:
            reserve(ctx, ctx['cost'][ROACHWARREN])
    intel = state['intel']
    banes = 'banelings' in intel or 'bane_nest' in intel
    want_spines = 2 if banes or 'early_roaches' in intel else 1
    if banes and ctx.get('timing'):
        # gen4 T4: a scouted baneling timing gets a third natural spine.
        want_spines = 3
    if ctx.get('timing_reason') == 'ling_flood':
        # gen5 D5: two natural spines against a 12-pool ling flood.
        want_spines = max(want_spines, 2)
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
    if guard:
        intents.extend(bane_guard_queens(ctx, state))
    intents.extend(emergency_units(ctx, state, banes))
    return result('SUCCESS', state, intents)


def bane_guard_queens(ctx, state):
    """gen8 R5: against early Banelings / a ling flood (econ stage, before BANE_GUARD_UNTIL)
    the queen target of queen_target is bought here, after the Warren and the natural spines
    and before emergency units, drones and the macro leaves (offline replay of 08/12/22: with
    only queen_production asking, emergency units and rescue drones spent every 50 minerals
    first and no extra queen was ever made). An unaffordable queen holds its cost."""
    if ctx['now'] >= BANE_GUARD_UNTIL or not bane_guard(ctx):
        return []
    if not state['opening_done'] or ctx['pressure']:
        # While enemies are at our bases (or in the opening) the emergency Zerglings/Roaches and
        # the opening's own queen come first (game 12: 12-pool raid at 2:42).
        return []
    if queen_count(ctx) >= queen_target(ctx, state):
        return []
    halls = idle_ready_halls(ctx)
    if not halls:
        return []
    made = train_queen_at(ctx, queen_hall_choice(ctx, state, halls))
    if not made:
        reserve(ctx, ctx['cost'][QUEEN])
    return made


def emergency_roach_target(ctx, state):
    """Change C4: roaches wanted under real pressure (0.6 x threat supply + 2, at least 4,
    at most 16) or scouted aggression (6 against early roaches, otherwise 4)."""
    guard = SAFETY_ROACHES if doctrine_guard(ctx) else 0
    if ctx['pressure']:
        return max(guard, min(16, max(4, int(0.6 * ctx['threat']['supply'] + 2.99))))
    return max(guard, 6 if 'early_roaches' in state['intel'] else 4)


def emergency_supply(ctx):
    """gen6 C2: one Overlord from a larva when overlord_due (projected free supply below the
    shared lookahead); without a larva or money its cost is reserved so the emergency units
    and spines that follow cannot take it. train_from_larva counts the egg in ctx['orders'],
    so supply_production later in the tick sees it as pending and does not double it."""
    if not overlord_due(ctx):
        return []
    made = train_from_larva(ctx, OVERLORD)
    if not made:
        reserve(ctx, ctx['cost'][OVERLORD])
        ctx['overlord_reserved'] = True
    return made


def doctrine_guard(ctx):
    """gen5 D5: econ stage against banelings or a ling flood keeps the emergency leaf on
    (SAFETY_ROACHES Roaches and natural spines) after the parent's 5:30 'prepare' window."""
    return doctrine_econ(ctx) and ctx.get('timing_reason') in ('early_banelings', 'ling_flood')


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
    if doctrine_econ(ctx):
        # gen5 D4: the econ stage of the scouted doctrine uses the schedule-based rescue.
        return result('SUCCESS', state, econ_rescue(ctx, state))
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


def rescue_threshold(ctx):
    """gen5 D4: drones that precede every reservation in the econ stage: the default
    schedule minus ECON_RESCUE_MARGIN (bounded by the drone target), at least RECOVERY_DRONES;
    only RECOVERY_DRONES while the hard-floor army is missing."""
    threshold = RECOVERY_DRONES
    if ctx['army_supply'] >= ctx['hard_floor']:
        schedule = interpolate(ECON_MIN, ctx['now']) - ECON_RESCUE_MARGIN
        threshold = max(threshold, min(schedule, ctx['drone_target']))
    return threshold


def supply_lookahead(used):
    """Free supply wanted before the next larva burst (shared with supply_production)."""
    return 3 if used < 20 else 6 if used < 30 else 10 if used < 50 else 14 if used < 80 else 18 if used < 120 else 20


def overlord_due(ctx):
    """Projected free supply (pending Overlords +8, hatcheries +4) below the lookahead."""
    if ctx['supply_cap'] >= 200:
        return False
    pending_overlords = ctx['orders'].get(TRAIN_ABILITY[OVERLORD], 0)
    pending_halls = len([hall for hall in ctx['townhalls'] if hall['build_progress'] < 1.0])
    projected = ctx['budget']['s'] + 8 * pending_overlords + 4 * pending_halls
    if projected >= supply_lookahead(ctx['supply_used']):
        return False
    return ctx['supply_cap'] + 8 * pending_overlords < 200


def econ_rescue(ctx, state):
    """gen5 D4 (games 08/14/22: 9-45 idle larvae at 20-30 drones while tech and research
    reservations took every mineral): while home is held and the hard-floor army stands,
    drones up to rescue_threshold are made before queens, bases, tech and research reserve.
    The first two queens (injects) and a due Overlord come first: when one of them cannot be
    paid the rescue stops without reserving, and queen_production/supply_production (which
    run next) hold the cost, so nothing is reserved twice."""
    if not ctx['ready_townhalls'] or not home_held(ctx):
        return []
    threshold = rescue_threshold(ctx)
    if ctx['drones_total'] >= threshold:
        return []
    intents = []
    if has_ready(ctx, SPAWNINGPOOL) and queen_count(ctx) < min(len(ctx['ready_townhalls']), 2):
        halls = idle_ready_halls(ctx)
        if halls:
            made = train_queen_at(ctx, queen_hall_choice(ctx, state, halls))
            if not made:
                return intents
            intents.extend(made)
    if overlord_due(ctx):
        made = train_from_larva(ctx, OVERLORD)
        if not made:
            return intents
        intents.extend(made)
    for larva in list(ctx['larvae']):
        if ctx['drones_total'] >= threshold or ctx['budget']['s'] < 1:
            break
        made = train_from_larva(ctx, DRONE)
        if not made:
            break
        intents.extend(made)
    return intents


def supply_production(obs, state):
    ctx = ctx_of(obs, state)
    if ctx['supply_cap'] >= 200:
        return result('SUCCESS', state, [])
    used = ctx['supply_used']
    # Larva bursts (3 halls + injects) spend 6-10 supply in one tick, so the lookahead grows.
    lookahead = supply_lookahead(used)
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
            # Overlord is due: hold its minerals so larva spending cannot delay it into a block
            # (gen6 C2: not twice when emergency_supply already holds them this tick).
            if not ctx.get('overlord_reserved'):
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
    if (doctrine_army(ctx) or fortress(ctx)) and ctx['now'] >= FORT_QUEENS_AT:
        # gen4 T2 (gen5: army stage only): larva-free transfuse/anti-air defenders.
        target = max(target, min(FORT_MAX_QUEENS, ready + FORT_EXTRA_QUEENS))
    if ctx['crisis']:
        # gen3 S4: larva-free defenders with transfuse while larvae make army.
        target = max(target, min(CRISIS_MAX_QUEENS, ready + CRISIS_EXTRA_QUEENS))
    if bane_guard(ctx) and ctx['now'] < BANE_GUARD_UNTIL and ready >= 1:
        # gen8 R5: queens are larva-free, beat Zerglings on creep and transfuse the natural
        # spines that Banelings target (games 08/22: 22-24 lings + 7-8 banes at 3:54-4:03).
        target = max(target, min(BANE_GUARD_MAX_QUEENS, min(ready, 3) + BANE_GUARD_QUEENS))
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
    if ctx['crisis']:
        # gen3 S4: no new base (and no premoved drone) until the crisis ends.
        state['premove'] = None
        if rebuild_crisis(ctx, state):
            # gen8 R3/R4: backup hatchery when the last base falls, retake when calm.
            intents.extend(backup_hatchery_intents(ctx, state))
            if not intents:
                intents.extend(crisis_retake_intents(ctx, state))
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


def hatchery_order_pending(ctx):
    """A drone holds a Hatchery build order, or a Hatchery is under construction."""
    if ctx['orders'].get(BUILD_ABILITY[HATCHERY], 0) > 0:
        return True
    return any(hall['build_progress'] < 1.0 for hall in ctx['townhalls'])


def build_hatchery_at(ctx, state, index):
    """One Hatchery build order on expansion site index (near placement), by the mineral drone
    nearest the site; spends the cost in the tick budget so later leaves cannot reuse it."""
    if not can_pay(ctx, ctx['cost'][HATCHERY]):
        return []
    site = expansions_of(ctx)[index]
    drone = pick_drone(ctx, state, site)
    if drone is None or not claim(ctx, drone['tag']):
        return []
    spend(ctx, ctx['cost'][HATCHERY])
    return [{'kind': 'build', 'unit_tag': drone['tag'], 'unit_type': HATCHERY,
             'target': point_target(ctx, site), 'placement': 'near'}]


def backup_site(ctx, state):
    """gen8 R4: the free base site with the best refuge_score (far from the threat, the enemy
    start and every remembered enemy structure); sites within 12 of an enemy structure or
    holding our hall are skipped."""
    focus = threat_focus(ctx, state)
    structures = list(state['enemy_structures'].values())
    best = None
    best_score = None
    for index, site in enumerate(expansions_of(ctx)):
        if site_occupied(ctx, state, index, site):
            continue
        if any(dist2(record, site) <= 144 for record in structures):
            continue
        score = refuge_score(ctx, state, site, focus)
        if best is None or score > best_score:
            best = index
            best_score = score
    return best


def backup_hatchery_intents(ctx, state):
    """gen8 R4 (losses 00/01/15/22: the last bases fell within 1-3 minutes of each other and
    the game ended): with at most one ready resource hall left and that hall unsafe (or none),
    start one Hatchery on backup_site, at most once per BACKUP_COOLDOWN s."""
    crisis = state['crisis']
    now = ctx['now']
    if now - crisis['backup_at'] < BACKUP_COOLDOWN or hatchery_order_pending(ctx):
        return []
    halls = resource_townhalls(ctx, True)
    unsafe = ctx.get('unsafe_halls') or {}
    if len(halls) > 1 or (halls and halls[0]['tag'] not in unsafe):
        return []
    index = backup_site(ctx, state)
    if index is None:
        return []
    made = build_hatchery_at(ctx, state, index)
    if made:
        crisis['backup_at'] = now
    else:
        # The last base is falling: its minerals are held for the backup hatchery instead of
        # units that would die with it (offline replay: 300 minerals were never banked).
        reserve(ctx, ctx['cost'][HATCHERY])
    return made


def crisis_retake_intents(ctx, state):
    """gen8 R3: after CRISIS_RETAKE_CALM s without enemies at our bases, with fewer than
    CRISIS_RETAKE_BASES active bases and no hatchery pending, one lost base is retaken on the
    site choose_expansion_site prefers (it skips sites near remembered enemy buildings and
    recently seen enemy armies). The cost is reserved while minerals are short."""
    crisis = state['crisis']
    now = ctx['now']
    if crisis_calm_seconds(ctx, state) < CRISIS_RETAKE_CALM or ctx['incoming'] >= INCOMING_SUPPLY:
        return []
    if active_bases(ctx) >= CRISIS_RETAKE_BASES or hatchery_order_pending(ctx):
        return []
    if now - crisis['retake_at'] < CRISIS_RETAKE_COOLDOWN:
        return []
    index = choose_expansion_site(ctx, state)
    if index is None:
        return []
    made = build_hatchery_at(ctx, state, index)
    if made:
        crisis['retake_at'] = now
    else:
        reserve(ctx, ctx['cost'][HATCHERY])
    return made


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
    air = enemy_air(state)
    pool_ready = has_ready(ctx, SPAWNINGPOOL)
    plan = [[SPAWNINGPOOL, 1, True, False], [EXTRACTOR, extractor_target(ctx, state), False, False]]
    # Drone-gated tech with late time fallbacks. Change C4: the Warren comes at 28 drones or
    # 3:00 (was 30 / 3:30) so roaches exist for the 3:50-4:45 timings seen in 4 of 24 games.
    # gen5 D3/D6: the gen4 T3 tech applies in the army stage; the econ stage uses the
    # default entries, filtered by econ_stage_plan below.
    timing = doctrine_army(ctx) or fortress(ctx)
    if pool_ready and (drones >= 28 or now >= 180 or ctx['pressure'] or ctx['prepare']):
        plan.append([ROACHWARREN, 1, True, False])
    if timing and pool_ready:
        # gen4 T3: two Evolution Chambers early (reserved, never deferred) for +1/+1.
        if drones >= 30 or now >= 255:
            plan.append([EVOLUTIONCHAMBER, 1, True, False])
        if drones >= 40 or now >= 330:
            plan.append([EVOLUTIONCHAMBER, 2, True, False])
    if (structure_count(ctx, ROACHWARREN) >= 1 and queen_count(ctx) >= 2
            and (drones >= 36 or now >= 255)):
        plan.append([LAIR, 1, True, False])
    if pool_ready and ((drones >= 42 and bases >= 3) or now >= 315):
        plan.append([EVOLUTIONCHAMBER, 1, False, now < 360])
    if timing:
        # gen4 T3: Hydralisk Den as soon as the Lair is ready and Lurker Den as soon as the
        # Den is ready, so lurkers stand at the spine line before the push.
        if lair_ready(ctx):
            plan.append([HYDRALISKDEN, 1, True, now < 330 and not air])
        if has_ready(ctx, HYDRALISKDEN) and lair_ready(ctx):
            plan.append([LURKERDENMP, 1, True, now < 375])
    else:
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
    if ctx['crisis']:
        # gen3 S4: only structures that produce the defending army (and replace a lost
        # one); extractors are not added beyond the live count; spending goes to units.
        crisis_plan = []
        for entry in plan:
            if not CRISIS_TECH.get(entry[0], False):
                continue
            if entry[0] == EXTRACTOR:
                entry = [EXTRACTOR, min(entry[1], live_extractor_count(ctx)), False, False]
            crisis_plan.append(entry)
        return crisis_plan
    if doctrine_econ(ctx):
        return econ_stage_plan(ctx, plan)
    return plan


def econ_stage_plan(ctx, plan):
    """gen5 D3: in the econ stage Evolution Chambers, Hydralisk/Lurker Dens and the
    Infestation Pit wait for ECON_TECH_DRONES drones, and the Lair for ECON_LAIR_DRONES drones
    or ECON_LAIR_TIME (games 08/14/22: these reservations held drones at 20-30 for minutes)."""
    drones = ctx['drones_total']
    kept = []
    for entry in plan:
        if ECON_DEFERRED_TECH.get(entry[0], False) and drones < ECON_TECH_DRONES:
            continue
        if entry[0] == LAIR and drones < ECON_LAIR_DRONES and ctx['now'] < ECON_LAIR_TIME:
            continue
        kept.append(entry)
    return kept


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
    unsafe = ctx.get('unsafe_halls') or {}
    for hall in resource_townhalls(ctx, True):
        if any(dist2(spore, hall) <= 100 for spore in spores):
            continue
        if hall['tag'] in unsafe:
            # gen3 S3: no spore (nor a drone sent to build it) at a hall being evacuated.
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
    if ctx['crisis']:
        # gen3 S4: spines go to the anchor, not to a forward hall that is being overrun.
        intents.extend(crisis_static_defense(ctx, state))
    else:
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
    # gen5 D6: the gen4 T4 spine line belongs to the army stage of the doctrine.
    timing = doctrine_army(ctx) or fortress(ctx)
    if not (defensive or (now >= 420 and ctx['enemy_est']['supply'] >= 50)
            or (timing and now >= FORT_SPINE_START)):
        return []
    info = map_info(ctx, state)
    halls = [hall for hall in resource_townhalls(ctx, True) if dist2(hall, info['start']) > 36]
    halls.sort(key=lambda hall: (dist2(hall, info['enemy']), hall['tag']))
    intents = []
    build_mode = ctx['build_mode']
    if timing and now >= FORT_SPINE_FREE:
        # gen4 T4: the spine line is not limited by build mode from 7:00.
        build_mode = False
    for rank, hall in enumerate(halls[:2]):
        # Change C2: in build mode one unreserved spine at the forward hall only (game 15:
        # five spines on 25 drones at 6:20-7:05).
        if build_mode:
            want = 1 if rank == 0 else 0
        elif timing:
            # gen4 T4: 4 spines at the forward hall and 2 at the second-forward hall.
            want = FORT_SPINES_FORWARD if rank == 0 else FORT_SPINES_SECOND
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
        spot = offset(hall, vector, 8.0 if timing and have >= 3 else 6.0)
        made = issue_build(ctx, state, SPINECRAWLER, spot, True)
        if made:
            mark_cooldown(state, key, now)
        intents.extend(made)
    return intents


def crisis_spine_target(ctx, state):
    """CRISIS_SPINES, plus one per 3 drones beyond what the safe bases can employ
    (16 per safe resource base + 3 per live extractor), at most CRISIS_MAX_SPINES."""
    unsafe = ctx.get('unsafe_halls') or {}
    safe = len([hall for hall in resource_townhalls(ctx, True) if hall['tag'] not in unsafe])
    useful = 16 * safe + 3 * ready_live_extractor_count(ctx)
    surplus = max(0, len(own_list(ctx, DRONE)) - useful)
    return min(CRISIS_MAX_SPINES, CRISIS_SPINES + surplus // 3)


def crisis_static_defense(ctx, state):
    """gen3 S4: crisis_spine_target spines within 11 of the anchor on its threat side (the
    first two reserve their cost), and one spore beside the anchor when enemy air is known.
    One structure per 3 s; a failed placement rotates the next spot (place_try)."""
    anchor = ctx.get('crisis_anchor')
    if anchor is None or not has_ready(ctx, SPAWNINGPOOL):
        return []
    now = ctx['now']
    if not cooldown_ready(state, 'crisis_static', now, 3.0):
        return []
    info = map_info(ctx, state)
    hold = ctx['crisis_hold'] if ctx.get('crisis_hold') is not None else info['center']
    front = unit_vector(anchor, hold)
    have = spines_near(ctx, anchor, 11.0)
    if have < crisis_spine_target(ctx, state):
        cost = ctx['cost'][SPINECRAWLER]
        if not can_pay(ctx, cost):
            if have < 2:
                reserve(ctx, cost)
            return []
        tries = state['place_try'].get('crisis_spine', 0)
        rotation = ROTATIONS[[0, 1, 2, 3, 4][(have + tries) % 5]]
        # Rows: spines 1-5 at 6.0, further spines at 8.0 so they do not block each other.
        spot = offset(anchor, rotate(front, rotation), 6.0 if have < 5 else 8.0)
        made = issue_build(ctx, state, SPINECRAWLER, spot, True)
        if made:
            mark_cooldown(state, 'crisis_static', now)
            state['place_try']['crisis_spine'] = (tries + 1) % 1000
        return made
    if enemy_air(state):
        spores = [spore for spore in own_list(ctx, SPORECRAWLER) if dist2(spore, anchor) <= 81]
        if not spores and can_pay(ctx, ctx['cost'][SPORECRAWLER]):
            spot = offset(anchor, front, 3.5)
            made = issue_build(ctx, state, SPORECRAWLER, spot, True)
            if made:
                mark_cooldown(state, 'crisis_static', now)
            return made
    return []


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
    if ctx['crisis']:
        # gen3 S4: no new research (and no reservation) while the army is rebuilt.
        return result('SUCCESS', state, intents)
    for entry in RESEARCH:
        upgrade = entry[0]
        if ctx['upgrades'].get(upgrade) or ctx['orders'].get(entry[1], 0) > 0:
            continue
        if not research_allowed(ctx, state, entry[5]):
            continue
        if doctrine_econ(ctx) and upgrade != 66 and ctx['drones_total'] < ECON_TECH_DRONES:
            # gen5 D3: in the econ stage research waits for ECON_TECH_DRONES drones and does
            # not reserve before (games 22/08: +1 carapace and +2 reservations at 20 drones).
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
        if ctx['build_mode'] and upgrade != 66 and not ((doctrine_army(ctx) or fortress(ctx)) and FORT_RESEARCH.get(upgrade, False)):
            # gen4 T3 (gen5: army stage): +1 missile, +1 carapace and Glial not deferred.
            # Change C2: while drones trail the schedule, research (except Metabolic Boost)
            # neither reserves nor spends the drones' minerals; only a surplus pays for it.
            if not can_pay(ctx, [cost[0] + RESEARCH_SURPLUS, cost[1], 0]):
                continue
        elif not can_pay(ctx, cost):
            # Core upgrades hold their cost while the producer is idle, otherwise larva spending
            # takes every mineral and +2 starts minutes late (synthetic late game: +2 at 10:45).
            # gen5 D6: while the army stage is below its hard floor only +1/+1 and Glial
            # hold their cost; +2 and hydra upgrades wait for money the army does not need.
            if upgrade in (2, 59, 56, 135, 134, 60, 57) and not (army_first(ctx) and not FORT_RESEARCH.get(upgrade, False)):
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
        if ctx.get('timing'):
            # gen4 T3: more burrowed lurkers at the spine line against the scouted push.
            return {'roach': 0.35, 'hydra': 0.65, 'lurker': FORT_LURKER_SHARE}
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
    if ctx['crisis']:
        return crisis_larva_choice(ctx, state)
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


def crisis_larva_choice(ctx, state):
    """gen3 S4: army first. Drones only below CRISIS_DRONE_FLOOR while no enemy is at our
    bases, or when no army unit can be made and drones trail the target."""
    drones = ctx['drones_total']
    if drones < CRISIS_DRONE_FLOOR and not ctx['threat']['units']:
        return DRONE
    if crisis_rebuild_drone_turn(ctx, state):
        return DRONE
    choice = choose_army_unit(ctx, state)
    if choice is not None:
        return choice
    if ctx.get('hold_larva'):
        return None
    if drones < min(ctx['drone_target'], CRISIS_DRONE_FLOOR + 16):
        return DRONE
    return None


def safe_mining_capacity(ctx):
    """Drones the safe ready resource bases can employ: 16 per safe base with fields plus 3 per
    live extractor beside a safe base."""
    unsafe = ctx.get('unsafe_halls') or {}
    capacity = 0
    safe_halls = []
    for hall in resource_townhalls(ctx, True):
        if hall['tag'] in unsafe:
            continue
        if not any(dist2(field, hall) <= 100 for field in ctx['minerals']):
            continue
        safe_halls.append(hall)
        capacity += 16
    for unit in own_list(ctx, EXTRACTOR) + own_list(ctx, EXTRACTORRICH):
        if unit['build_progress'] >= 1.0 and unit['vespene_contents'] > 0:
            if any(dist2(unit, hall) <= 121 for hall in safe_halls):
                capacity += 3
    return capacity


def crisis_rebuild_drone_turn(ctx, state):
    """gen8 R2: in a rebuild crisis that has been calm for CRISIS_CALM_DRONES s, with at least
    CRISIS_REBUILD_ARMY army supply standing, every second larva of the tick becomes a drone
    while drones trail the safe mining capacity (at most CRISIS_REBUILD_DRONES). The parent made
    drones only below 24 in crisis; losses 05/00 stalled at 40-46 drones with 13-30 idle larvae
    while CheatInsane remaxed."""
    if not rebuild_crisis(ctx, state):
        return False
    if crisis_calm_seconds(ctx, state) < CRISIS_CALM_DRONES:
        return False
    if ctx['army_supply'] < CRISIS_REBUILD_ARMY:
        return False
    cap = min(CRISIS_REBUILD_DRONES, safe_mining_capacity(ctx), ctx['drone_target'])
    if ctx['drones_total'] >= cap:
        return False
    turn = ctx.get('crisis_drone_turn', True)
    ctx['crisis_drone_turn'] = not turn
    return turn


# ================================================================ workers
def base_economy(ctx):
    cached = ctx.get('bases')
    if cached is not None:
        return cached
    bases = []
    mineral_base = {}
    unsafe = ctx.get('unsafe_halls') or {}
    for hall in ctx['ready_townhalls']:
        fields = [field for field in ctx['minerals'] if dist2(field, hall) <= 100]
        record = {'hall': hall, 'fields': fields, 'assigned': hall['assigned_harvesters'],
                  'ideal': hall['ideal_harvesters'], 'incoming': 0,
                  'unsafe': hall['tag'] in unsafe}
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
    safe = [record for record in bases if not record['unsafe']]
    if safe:
        # gen3 S3: never send a drone to a base being evacuated while a safe one exists
        # (without a crisis no base is unsafe and this is the parent's list).
        bases = safe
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
        if obs['vespene'] < GAS_ON_BELOW:
            state['gas_off'] = False
        elif now - state['gas_off_since'] >= GAS_DEADLOCK_SECONDS:
            # gen3 S5: research reservations above the banked gas made every gas unit
            # unaffordable, so the bank never fell below GAS_ON_BELOW (game 20: 810 s off).
            # Resume mining and keep the float rule from switching it off for 60 s.
            state['gas_off'] = False
            state['gas_hold_until'] = now + GAS_RESUME_HOLD
    elif (obs['vespene'] >= GAS_OFF_AT and obs['vespene'] >= obs['minerals'] + GAS_OFF_MARGIN
          and now >= state['gas_hold_until']):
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
    unsafe = ctx.get('unsafe_halls') or {}
    if unsafe:
        # gen3 S3: extractors of an evacuated hall get no new gas drones (evacuate_drones
        # moves the current ones).
        halls = [ctx['own'][tag] for tag in unsafe if tag in ctx['own']]
        extractors = [unit for unit in extractors if not any(dist2(unit, hall) <= 121 for hall in halls)]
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
               and not record['unsafe']]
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


def evacuation_target(ctx, state, bases):
    """Safe base with fields and the most free mineral slots (ties: nearest our main)."""
    info = map_info(ctx, state)
    safe = [record for record in bases if not record['unsafe'] and record['fields']]
    if not safe:
        return None
    if crisis_early_warning(ctx):
        # gen6 C4: the safe base nearest our main (behind the crisis anchor), not the one
        # with free slots that may be next on the enemy's path; transfers rebalance later.
        return min(safe, key=lambda record: (dist2(record['hall'], info['start']), record['hall']['tag']))
    return min(safe, key=lambda record: (record['assigned'] + record['incoming'] - record['ideal'],
                                         dist2(record['hall'], info['start']), record['hall']['tag']))


def evacuate_drones(ctx, state):
    """gen3 S3: drones mining at, gathering gas beside, or idling within 12 of an unsafe
    hall leave for the best safe base. Builders, pulled drones and claimed drones keep their
    task; a drone already gathering at a safe base is not re-ordered."""
    unsafe = ctx.get('unsafe_halls') or {}
    if not unsafe:
        return []
    if rebuild_crisis(ctx, state):
        # gen8 R1: spread over the safe bases away from the threat, or flee.
        return evacuate_drones_spread(ctx, state)
    bases = base_economy(ctx)
    target = evacuation_target(ctx, state, bases)
    if target is None:
        return []
    halls = [ctx['own'][tag] for tag in unsafe if tag in ctx['own']]
    if not halls:
        return []
    mineral_base = ctx['mineral_base']
    pulled = state['pulled']
    intents = []
    for drone in own_list(ctx, DRONE):
        tag = drone['tag']
        if tag in ctx['claimed'] or tag in pulled:
            continue
        order = drone['orders'][0] if drone['orders'] else None
        if order is not None and BUILD_ABILITY_TYPE.get(order['ability_id']) is not None:
            continue
        near = any(dist2(drone, hall) <= 144 for hall in halls)
        gathering = None
        if (order is not None and order['ability_id'] == AB_GATHER and order['target'] is not None
                and order['target'].get('kind') == 'unit'):
            gathering = order['target']['tag']
        record = mineral_base.get(gathering) if gathering is not None else None
        if record is not None and not record['unsafe']:
            continue
        if record is None and gathering is not None and gathering in ctx['extractor_tags']:
            extractor = ctx['own'].get(gathering)
            if extractor is not None and any(dist2(extractor, hall) <= 121 for hall in halls):
                near = True
            elif not near:
                continue
        if not near and (record is None or not record['unsafe']):
            continue
        field = mineral_for_base(target)
        if field is None or not claim(ctx, tag):
            continue
        target['incoming'] += 1
        intents.append({'kind': 'gather', 'unit_tag': tag, 'target': unit_target(field)})
    return intents


def evacuee_drones(ctx, state, halls):
    """Drones that must leave the unsafe halls: mining a field of an unsafe base, gathering
    gas beside one, or standing within 12 of one. Builders, pulled and claimed drones keep
    their task (same selection as the parent's evacuate_drones)."""
    mineral_base = ctx['mineral_base']
    pulled = state['pulled']
    found = []
    for drone in own_list(ctx, DRONE):
        tag = drone['tag']
        if tag in ctx['claimed'] or tag in pulled:
            continue
        order = drone['orders'][0] if drone['orders'] else None
        if order is not None and BUILD_ABILITY_TYPE.get(order['ability_id']) is not None:
            continue
        near = any(dist2(drone, hall) <= 144 for hall in halls)
        gathering = None
        if (order is not None and order['ability_id'] == AB_GATHER and order['target'] is not None
                and order['target'].get('kind') == 'unit'):
            gathering = order['target']['tag']
        record = mineral_base.get(gathering) if gathering is not None else None
        if record is not None and not record['unsafe']:
            continue
        if record is None and gathering is not None and gathering in ctx['extractor_tags']:
            extractor = ctx['own'].get(gathering)
            if extractor is not None and any(dist2(extractor, hall) <= 121 for hall in halls):
                near = True
            elif not near:
                continue
        if not near and (record is None or not record['unsafe']):
            continue
        found.append(drone)
    return found


def refuge_score(ctx, state, pos, focus):
    """gen8 R1/R4: how far a refuge lies from danger: the smallest of its distances to the
    threat, to the enemy start and to every remembered enemy structure (an unscouted enemy
    base near the enemy start must not attract fleeing drones or a backup hatchery)."""
    info = map_info(ctx, state)
    score = min(dist(pos, focus), dist(pos, info['enemy']))
    for record in state['enemy_structures'].values():
        score = min(score, dist(pos, record))
    return score


def flee_point(ctx, state, focus):
    """gen8 R1: with no safe base, the own townhall or base site farthest from the threat.
    The previous flee point (state['crisis']['flee']) is kept while it is at least 80% as far
    from the threat as the best candidate, so evacuees do not oscillate between sites."""
    crisis = state['crisis']
    candidates = [{'x': hall['x'], 'y': hall['y']} for hall in ctx['townhalls']]
    for site in expansions_of(ctx):
        if any(dist2(record, site) <= 144 for record in state['enemy_structures'].values()):
            continue
        candidates.append({'x': site['x'], 'y': site['y']})
    if not candidates:
        return map_info(ctx, state)['start']
    best = max(candidates, key=lambda pos: (refuge_score(ctx, state, pos, focus), -pos['x'], -pos['y']))
    previous = crisis.get('flee')
    if previous is not None and refuge_score(ctx, state, previous, focus) >= 0.8 * refuge_score(ctx, state, best, focus):
        return previous
    crisis['flee'] = {'x': best['x'], 'y': best['y']}
    return crisis['flee']


def evacuate_drones_spread(ctx, state):
    """gen8 R1 (parent game 01: the base nearest the main received 53 drones and 43 died there
    at 11:00): evacuees go, one by one, to the safe base with fields that lies farthest from the
    threat and still has room (assigned + incoming below ideal + EVAC_OVERFILL); when every safe
    base is full, to the farthest safe base. With no safe base the drones walk to flee_point and
    wait there (claimed, so idle assignment does not send them back to an unsafe base)."""
    unsafe = ctx.get('unsafe_halls') or {}
    halls = [ctx['own'][tag] for tag in unsafe if tag in ctx['own']]
    if not halls:
        return []
    bases = base_economy(ctx)
    focus = threat_focus(ctx, state)
    safe = [record for record in bases if not record['unsafe'] and record['fields']]
    safe.sort(key=lambda record: (-dist2(record['hall'], focus), record['hall']['tag']))
    intents = []
    if not safe:
        point = flee_point(ctx, state, focus)
        target = point_target(ctx, point)
        for drone in own_list(ctx, DRONE):
            tag = drone['tag']
            if tag in ctx['claimed'] or tag in state['pulled']:
                continue
            order = drone['orders'][0] if drone['orders'] else None
            if order is not None and BUILD_ABILITY_TYPE.get(order['ability_id']) is not None:
                continue
            if dist2(drone, point) <= FLEE_ARRIVED * FLEE_ARRIVED:
                claim(ctx, tag)
                continue
            intents.extend(command(ctx, drone, 'move', target))
        return intents
    for drone in evacuee_drones(ctx, state, halls):
        open_bases = [record for record in safe
                      if record['assigned'] + record['incoming'] < record['ideal'] + EVAC_OVERFILL]
        record = open_bases[0] if open_bases else safe[0]
        field = mineral_for_base(record)
        if field is None or not claim(ctx, drone['tag']):
            continue
        record['incoming'] += 1
        intents.append({'kind': 'gather', 'unit_tag': drone['tag'], 'target': unit_target(field)})
    return intents


def worker_management(obs, state):
    ctx = ctx_of(obs, state)
    intents = []
    base_economy(ctx)
    if ctx['crisis'] or ctx.get('timing'):
        # gen3 S3 / gen4 T6: drones leave halls that cannot be held.
        intents.extend(evacuate_drones(ctx, state))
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
        max_raiders, per_raider, most = 8, 2, 12
        if ctx.get('timing_reason') == 'ling_flood':
            # gen6 C3: against a scouted 12-pool (game 12: five lings killed 8 drones at
            # 2:42 while 10 drones were pulled) drones fight at 3 per ling.
            max_raiders, per_raider, most = FLOOD_MAX_RAIDERS, FLOOD_PULL_PER_RAIDER, FLOOD_PULL_MAX
        if ours < theirs and len(raiders) <= max_raiders and not banes:
            want = min(most, per_raider * len(raiders))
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
    unsafe = ctx.get('unsafe_halls') or {}
    crisis_hold = ctx.get('crisis_hold') if ctx.get('crisis') else None
    for queen in queens:
        tag = queen['tag']
        if tag in ctx['claimed'] or is_casting(queen):
            continue
        # Inject only on the bound READY townhall with a positive tag (crash fix, plan C1).
        home = ready_halls.get(homes.get(tag, 0))
        if home is not None and home['tag'] in unsafe:
            # gen3 S3: the queen of an evacuated hall joins the anchor instead of dying there.
            home = None
        station = home if home is not None else forward
        if crisis_hold is not None and (home is None or roles.get(tag) == 'defense'):
            station = crisis_hold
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
        if role == 'defense' and forward is not None and crisis_hold is None:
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


def timing_wave_ready(ctx, state, units, our_power, supply):
    """gen4 T7: before the scouted push is held a wave starts only near max supply, or
    against a remembered army of >= 10 supply that ours outweighs 1.3 x with the parent
    minimum wave supply; no forced 6:00 wave and no stall-break."""
    army = state['army']
    now = ctx['now']
    estimate = ctx['enemy_est']
    if army['retreats'] > 0 and now - army['last_retreat'] < 25:
        return False
    if ctx['supply_used'] >= 185 and supply >= 40:
        return True
    if army['wave'] == 0:
        if now < 285:
            return False
        minimum = 18 if 'greedy' in state['intel'] else 26
    elif now >= 600:
        minimum = 50
    else:
        minimum = 30
    if army['retreats'] > 0:
        minimum = max(minimum, min(army['wave_supply'] * 1.2, 80.0))
    if supply < minimum or estimate['supply'] < FORT_WAVE_MIN_ESTIMATE:
        return False
    if enemy_lurker(state) and lair_ready(ctx) and not own_list(ctx, OVERSEER) and now - army['since'] < 40:
        return False
    return our_power >= FORT_WAVE_RATIO * estimate['power']


def wave_ready(ctx, state, units, our_power):
    army = state['army']
    now = ctx['now']
    supply = sum(SUPPLY.get(unit['unit_type'], 1) for unit in units)
    if ctx.get('timing'):
        return timing_wave_ready(ctx, state, units, our_power, supply)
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


def crisis_away_engagement(ctx, state, units):
    """gen3 S2: a ground threat at another base is engaged only when our army and queens
    have >= CRISIS_AWAY_RATIO x the threat's power within 14 of its centre."""
    threat = ctx['threat']
    hold = ctx['crisis_hold']
    center = threat['ground_center']
    if center is None or hold is None or dist2(center, hold) <= 256:
        return None
    local = [enemy for enemy in threat['units'] if dist2(enemy, center) <= 196]
    bonus = ctx['power_bonus']
    ours, theirs = matchup_power(units + ready_list(ctx, QUEEN), local, bonus)
    if theirs <= 0 or ours >= CRISIS_AWAY_RATIO * theirs:
        return center
    return None


def crisis_army_plan(ctx, state, units, rally):
    """gen3 S2: anchored crisis doctrine. No waves; every army unit holds the anchor's
    hold point (leash CRISIS_LEASH) unless crisis_away_engagement allows a defense
    elsewhere. army_strategy has already returned wave/raid/home roles to 'rally'."""
    army = state['army']
    now = ctx['now']
    threat = ctx['threat']
    if threat['units']:
        army['last_threat'] = now
    away = crisis_away_engagement(ctx, state, units)
    mode = 'defend' if threat['units'] else 'gather'
    if army['mode'] != mode:
        set_mode(army, mode, now)
    army['gather_start'] = -1.0
    defense = defense_plan(ctx, state, units)
    point = away if away is not None else rally
    return {'mode': mode, 'rally': rally, 'target': None, 'center': None, 'raid_target': None,
            'threat_center': threat['center'], 'ground_threat_center': threat['ground_center'],
            'ratio': defense.get('ratio'), 'defend_point': point, 'defend_point_air': point,
            'hopeless': False, 'fallback': rally, 'posture': 'crisis', 'crisis': True,
            'away': away is not None, 'hold': rally}


def army_strategy(obs, state):
    ctx = ctx_of(obs, state)
    army = state['army']
    roles = state['roles']
    now = ctx['now']
    units = [unit for unit in ctx['army'] if roles.get(unit['tag']) != 'scout']
    assign_new_army_roles(ctx, state, units)
    rally = rally_point(ctx, state)
    if ctx['crisis'] and ctx.get('crisis_hold') is not None:
        for unit in units:
            if roles.get(unit['tag']) in ('main', 'reinforce', 'raid', 'home'):
                roles[unit['tag']] = 'rally'
                state['rally_since'][unit['tag']] = now
        ctx['army_plan'] = crisis_army_plan(ctx, state, units, rally)
        ctx['army_units'] = units
        return result('SUCCESS', state, [])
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
    plan['mode'] = army['mode']
    if plan['center'] is None:
        plan['center'] = centroid([unit for unit in units if roles.get(unit['tag']) == 'main'])
    defense = defense_plan(ctx, state, units)
    plan['defend_point'] = defense['point']
    plan['defend_point_air'] = defense['point_air']
    plan['hopeless'] = defense['hopeless']
    plan['fallback'] = defense['fallback']
    plan['posture'] = state['posture']
    stance = timing_stance(ctx, state, units)
    if stance is not None:
        plan['stance_ratio'] = stance['ratio']
        if plan['mode'] == 'defend' and stance['mode'] == 'hold':
            # gen4 T5: fight at the spine line of the threatened hall, do not chase.
            plan['stance'] = 'hold'
            plan['hold'] = stance['hold']
            plan['hold_anchor'] = stance['anchor']
            plan['defend_point'] = stance['hold']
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
    if plan.get('crisis'):
        return result('SUCCESS', state, crisis_army_control(ctx, state, plan, units))
    if plan.get('stance') == 'hold':
        return result('SUCCESS', state, hold_army_control(ctx, state, plan, units))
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


def crisis_army_control(ctx, state, plan, units):
    """gen3 S2: hold or defend-away micro. Holding: a unit beyond CRISIS_LEASH of the hold
    point walks back (move, no chasing); inside it fights with the parent's target choice
    (priority, low health, overkill guard, ling-vs-baneling step back) toward the hold
    point. Away: fight toward the engaged threat centre."""
    intents = []
    roles = state['roles']
    hold = plan['hold']
    assigned = {}
    leash2 = CRISIS_LEASH * CRISIS_LEASH
    for unit in units:
        tag = unit['tag']
        if tag in ctx['claimed'] or is_casting(unit):
            continue
        if roles.get(tag) == 'scout':
            continue
        if plan['away']:
            intents.extend(fight(ctx, state, unit, plan['defend_point'], assigned, hold, False))
            continue
        if dist2(unit, hold) > leash2:
            intents.extend(command(ctx, unit, 'move', point_target(ctx, hold)))
            continue
        if grid_near(ctx['enemy_grid'], 8.0, unit, 10.0):
            intents.extend(fight(ctx, state, unit, hold, assigned, hold, False))
        elif dist2(unit, hold) > 16:
            intents.extend(command(ctx, unit, 'attack', point_target(ctx, hold)))
        else:
            claim(ctx, tag)
    return intents


def hold_fight(ctx, state, unit, hold, assigned):
    """gen4 T5: one unit in the hold stance. Beyond FORT_LEASH of the hold point it walks
    back (move, no chasing). Inside, it shoots the retained target choice (priority, low
    health, overkill guard) only when that target stands within FORT_LEASH + 2 of the hold
    point, attack-moves onto enemies that entered the hold zone, and otherwise returns to the
    hold point; it never attack-moves toward enemies outside the zone (that oscillated at the
    leash edge in the fixture)."""
    leash2 = FORT_LEASH * FORT_LEASH
    gap2 = dist2(unit, hold)
    if gap2 > leash2:
        return command(ctx, unit, 'move', point_target(ctx, hold))
    enemies = grid_near(ctx['enemy_grid'], 8.0, unit, 10.0)
    if unit['unit_type'] == ZERGLING and ctx['have_roach']:
        for enemy in enemies:
            if enemy['unit_type'] in (BANELING, 115) and dist2(enemy, unit) <= 16:
                return command(ctx, unit, 'move', point_target(ctx, toward(hold, enemy, -3.0)))
    zone = (FORT_LEASH + 2.0) * (FORT_LEASH + 2.0)
    reachable = [enemy for enemy in enemies if dist2(enemy, hold) <= zone]
    target = pick_target(ctx, unit, reachable, assigned)
    if target is not None:
        state['stuck'].pop(unit['tag'], None)
        return attack_unit(ctx, unit, target, assigned)
    inside = [enemy for enemy in enemies if can_attack(unit, enemy) and dist2(enemy, hold) <= leash2]
    if inside:
        return command(ctx, unit, 'attack', point_target(ctx, nearest(inside, unit)))
    if gap2 > 4.0:
        return command(ctx, unit, 'attack', point_target(ctx, hold))
    claim(ctx, unit['tag'])
    return []


def hold_army_control(ctx, state, plan, units):
    """gen4 T5: every non-scout army unit holds the spine line of the threatened hall
    (defend mode with stance 'hold'); the hold replaces the hopeless regroup."""
    intents = []
    roles = state['roles']
    hold = plan['hold']
    assigned = {}
    for unit in units:
        tag = unit['tag']
        if tag in ctx['claimed'] or is_casting(unit):
            continue
        if roles.get(tag) == 'scout':
            continue
        intents.extend(hold_fight(ctx, state, unit, hold, assigned))
    return intents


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
    if ctx.get('crisis') and ctx.get('crisis_anchor') is not None:
        # gen3 S2: in crisis the arc is drawn in front of the anchor hall.
        hall = ctx['crisis_anchor']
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


def arc_spots(origin, center, count):
    """gen4 T5: lurker spots on an arc across the approach at the hold point (5 per row,
    2.2 apart, further rows 1.5 behind toward the anchor hall)."""
    forward = unit_vector(origin, center)
    side = [-forward[1], forward[0]]
    spots = []
    for index in range(count):
        lane = (index % 5) - 2
        row = index // 5
        base = offset(center, forward, -1.5 * row)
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
    if plan.get('crisis'):
        # gen3 S2: lurkers burrow on the arc in front of the anchor; they leave it only
        # for an away defense the army can win.
        if plan['away'] and plan['defend_point'] is not None:
            return [plan['defend_point'], True]
        return [hold_spot, True]
    if plan.get('stance') == 'hold':
        # gen4 T5: burrow on the arc at the hold point of the threatened hall.
        return [hold_spot, True]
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
    if plan.get('stance') == 'hold':
        # gen4 T5: the arc is centred on the hold point, facing away from the anchor hall.
        spots = arc_spots(plan['hold_anchor'], plan['hold'], len(lurkers))
    else:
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
