"""stage3-run2-gen5: late upgrades are paid for, gas starvation is answered, a broken enemy is finished in parallel.

Editing parent stage3-run2-gen3 (15 wins, 1 time limit). The late-game rules S1-S5 of
stage3-run2-gen4 are taken over unchanged: it won all 16 of the same games, including the time-limit one.
New rules, each from the recorded games of gen4:
- T1: level 2/3 weapon and armor upgrades reserve their cost from 11:00 in every game. 16 of 29 level 3
  upgrades started 2-11 minutes after Hive and level 2 allowed it, while supply averaged 154-189 of 200.
- T2: from 11:00 gas starvation asks for more extractors (or a base with geysers) in every game, not only in stalemates.
- T3: once the enemy army is broken, small home threats get a guard squad; the main army keeps attacking. Match 00 marched
  45 units to and fro between 26:35 and 30:25 in front of the last known Hatchery,
  called home twelve times by threats of 0.2-8 strength against its own 95-122.
- T4: a broken enemy is cleared by two groups at once; one group needed 189-646 s for 32-117 remaining structures.
Kept from gen4: S1 conquered sites, S2 base replacement, S3 Lurkers off Hatchery sites, S4 Zergling strikes, S5 grouped
launches in a stall. Earlier labels in comments: W1-W4 (gen3), R1-R6 (gen2), H1-H10 (gen1), L1-L7 (Lurkers,
formation, defence batching, gates), Z1-Z6 (mirror branch), C5-C8.
Pure intents only: SUCCESS means a proposal, never engine acceptance. Per-tick indexes and the spending ledger
live in obs['ctx'] (fresh every tick); every tag-keyed state map is pruned against live units each tick.
"""
POLICY_API_VERSION = 1
UNIT_TYPES = [104, 105, 106, 89, 86, 151, 103, 116, 100, 101, 88, 97, 91, 90, 126, 110, 107, 688, 687, 129, 128, 99, 98, 94, 92, 112, 87, 138, 137, 502, 503, 114, 108, 9, 118, 117, 109, 102, 8, 111, 499, 504]

TOWNS = [86, 100, 101]
DRONE = 104
LARVA = 151
EGG = 103
OVERLORD = 106
QUEEN = 126
# L1-L3: Lurker forms, cocoon, den and burrow abilities (ids.json / unit_data creation ability 2332).
LURKER = 502
LURKER_BURROWED = 503
LURKER_EGG = 501
LURKER_DEN = 504
LURKER_TYPES = [502, 503]
BURROW_LURKER = 2108
UNBURROW_LURKER = 2110
MOBILE = [105, 110, 688, 107, 112, 114, 502, 503]
ARMY_SUPPLY = {105: 0.5, 110: 2, 688: 3, 107: 2, 112: 2, 114: 4, 502: 3, 503: 3}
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
RANGES = {110: 4.0, 688: 6.0, 107: 5.0, 126: 5.0, 112: 6.0, 105: 0.5, 114: 10.0, 502: 8.0, 503: 8.0}
DAMAGE = {110: 16, 688: 16, 107: 12, 126: 8, 112: 14, 105: 5, 114: 20, 502: 20, 503: 20}
# L6: enemy detectors that reveal our burrowed Lurkers (Overseer and its siege form).
ENEMY_DETECTORS_AIR = [129, 1912]
TARGET_PRIORITY = {9: 0, 503: 1, 502: 1, 111: 1, 127: 1, 499: 1, 688: 2, 107: 2, 108: 2, 114: 2,
                   494: 2, 126: 3, 110: 3, 109: 3, 105: 4, 98: 5, 99: 6, 289: 7, 489: 7}
MORPH_COST = {100: [150, 100, 0], 101: [200, 150, 0], 688: [25, 75, 1], 129: [50, 50, 0], 114: [150, 150, 2],
              502: [50, 100, 1]}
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
            [66, [89], 1253, 100, 100, 0, 100, 40],
            [293, [504], 3709, 150, 150, 0, 100, 40],
            [127, [504], 3710, 150, 150, 0, 101, 50]]
# Weapon/armor upgrades: from this game time the minimum-drone column no longer applies.
UPGRADE_DRONE_WAIVER_AT = 720
COMBAT_UPGRADES = [59, 56, 60, 57, 61, 58]
# R4: from these times a weapon/armor upgrade that is ready but not affordable reserves its minerals and gas. The
# parent reserved gas only, and nothing for level 3: both Evolution Chambers idled 810-2400 s in seed 10, and level 3
# finished at 14:15-27:49 in the other games against 11:30-13:30 for the opponent.
FIRST_UPGRADE_SAVE_AT = 360
UPGRADE_SAVE_AT = 540
UPGRADE_SAVE_ALWAYS_AT = 720
UPGRADE_SAVE_ARMY_SHARE = 0.6
UPGRADE_SAVE_GAS_SHARE = 0.5
RESEARCH_BEFORE_MORPHS_AT = 600
# T1: after the 8:40-10:45 wave every game saves for its weapon/armor upgrades while the army holds UPGRADE_SAVE_ARMY_SHARE
# of its floor (54 supply from 15:00).
LATE_UPGRADE_SAVE_AT = 660
LATE_UPGRADE_MIN_QUEENS = 4
# R5 (calibration): minerals banked while gas is empty (seed 10 from 12:00: 300-700 minerals, 5-60 gas, 20-130 larvae).
GAS_STARVED_FROM = 560
GAS_STARVED_MINERALS = 350
GAS_STARVED_GAS = 90
GAS_STARVED_SECONDS = 10
GAS_RECOVERED_GAS = 250
GAS_RECOVERED_MINERALS = 150
GAS_STARVED_MAX_EXTRACTORS = 12
# T2: from this time the extractor part of R5 applies to every game. Matches 01, 02, 09 and 15 spent 147-406 s above 350
# minerals with at most 90 gas between 11:00 and the decision, with 8 extractors on 4 bases.
LATE_GAS_FROM = 660
GAS_LIGHT_MIN_CORE = 16
GAS_LIGHT_MAX_SUPPLY = 185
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
# Undecided openings become greedy (or mirror) at this game time.
EARLY_AGGRESSION_CUTOFF = 180
# The mirror branch ends when its first push is resolved, not before PUSH_RESOLVE_AFTER.
PUSH_RESOLVE_AFTER = 480
# H2 (rush detection): an enemy natural dated to start between these times marks a pool/gas-first
# opponent. 16 CheatInsane games: rush builds 100.3-108.5 s (8 games), macro builds 88.9-99.2 s (8).
RUSH_NAT_START_MIN = 99.8
RUSH_NAT_START_MAX = 140
# Aggression inferred from units up to RUSH_CONFIRM_BY selects the rush branch (observed 163-209 s in rush
# games, 253+ s in macro games); a suspicion without any aggression returns to greedy at RUSH_SUSPECT_UNTIL.
RUSH_CONFIRM_BY = 240
RUSH_SUSPECT_UNTIL = 285
# H2: the rush branch hands over to post_push once home is quiet after RUSH_BRANCH_END, at the latest
# at RUSH_BRANCH_FORCE_END.
RUSH_BRANCH_END = 480
RUSH_BRANCH_FORCE_END = 560
# H3 (calibration): army supply floor (units + eggs) in the rush branch. Replay waves: ~230-275 s
# 20 Zerglings + 8 Banelings or 6 Roaches, ~372-440 s 19 Zerglings + 8-12 Banelings + 4-9 Roaches.
RUSH_FLOOR = [[0, 0], [190, 0], [200, 12], [230, 18], [255, 18], [265, 8], [320, 10], [345, 22], [375, 32],
              [430, 40], [480, 46], [540, 56], [620, 70], [900, 90]]
# R2: after a very early Zergling mass the dip to 8-10 supply at 265-320 s is filled, because that variant attacks
# again at 5:30 (seed 13: 24 Zerglings, 8 Banelings, 8 Roaches) and not at 6:10.
# W2: after the 5:45 wave the floor stays level for the Lair and drones, then follows ROACH_RUSH_FLOOR: gen2 met the
# 9:07 wave of seed 13 with 46 supply (48 drones, four bases started) and lost everything.
EARLY_LING_RUSH_FLOOR = [[0, 0], [190, 0], [200, 12], [230, 18], [255, 18], [265, 16], [300, 24], [320, 30], [345, 32],
                         [410, 32], [440, 44], [480, 60], [520, 72], [560, 76], [620, 78], [900, 90]]
# R1: this many Zerglings/Banelings remembered (45 s) by LING_MASS_UNTIL mean a pool-first attack. 32 recorded
# games: 12 rush builds show 8 at 163-175 s, the other 20 show 8 at 243 s at the earliest
# (6 from 202 s).
LING_MASS_COUNT = 8
LING_MASS_UNTIL = 200
# R2: seen this early the Zerglings arrive at ~187 s, before Banelings and before our Warren (seed 13); the usual
# variant shows them at 174 s and arrives with Banelings at ~229 s.
LING_MASS_VERY_EARLY = 170
# W3: gen2 bought an Overlord (2:50) and a spine (3:05) before the second Zergling pair, met 10 Zerglings with two and
# lost both Queens; the parent had six plus four pairs in eggs, lost nothing and the wave left at 3:26.
EARLY_LINGS_WANTED = 8
EARLY_LING_WARREN_LATEST = 190
EARLY_LING_SUPPLY_MARGIN = 4
EARLY_LING_WARREN_PROGRESS = 0.5
EARLY_LING_SPINE_AT = 240
# R3: this many Roaches remembered by ROACH_MASS_UNTIL mean a Roach-first build (209 s in seeds 09/12; macro builds
# show 4 at 254 s at the earliest).
ROACH_MASS_COUNT = 4
ROACH_MASS_UNTIL = 235
# R3 (calibration): floor against the Roach-first build. Its ~60-strength army came at 8:45-9:05 (seeds 09, 12) and
# destroyed 46-48 supply; equal to RUSH_FLOOR until 6:15.
ROACH_RUSH_FLOOR = [[0, 0], [190, 0], [200, 12], [230, 18], [255, 18], [265, 8], [320, 10], [345, 22], [375, 32],
                    [430, 44], [480, 60], [520, 72], [560, 76], [620, 78], [900, 90]]
ROACH_WAVE_FROM = 440
ROACH_WAVE_UNTIL = 600
ROACH_WAVE_SHARE = 0.92
ROACH_WAVE_DRONES = 39
ROACH_WAVE_EXTRACTORS = 4
ROACH_WAVE_EXTRACTORS_UNTIL = 530
# While the wave army is short only Glial Reconstitution and the first missile upgrade are researched.
ROACH_WAVE_UPGRADES = [2, 59]
# H1: Spawning Pool once the natural is placed and this many drones are counted, or at POOL_LATEST.
POOL_DRONES = 15
POOL_LATEST = 100
# H7 (calibration): drone pace used only to arbitrate larvae while the army need is a time floor, not an
# observed threat: the side (drones / pace or army / floor) that is relatively further behind is served.
DRONE_PACE = [[0, 12], [180, 20], [240, 25], [300, 31], [360, 39], [420, 46], [480, 52], [540, 58], [600, 62], [720, 66]]
RUSH_DRONE_PACE = [[0, 12], [180, 19], [250, 20], [300, 28], [345, 34], [420, 40], [480, 46], [540, 53], [600, 58], [720, 66]]
# H7: remembered enemy strength near our natural below which home counts as quiet.
QUIET_FIELD_STRENGTH = 8
RUSH_DRONES_BEFORE_WAVE = 20
RUSH_FIRST_SPINES = 1
RUSH_SECOND_SPINE_AT = 335
RUSH_GAS_BANK_STOP = 150
# H3: from this time until the branch ends, the third base and the Lair wait for the army floor, so the Roaches
# for the 372-475 s second wave are bought before them.
RUSH_ARMY_PRIORITY_FROM = 305
EARLY_LING_PRIORITY_FROM = 250
# H3: third base in the rush branch (30 drones fill two bases; before that 300 minerals are 6 drones).
RUSH_THIRD_BASE_DRONES = 30
# H4 (calibration): army floor without any sign of aggression. In the 8 macro games the first enemy push came at
# 525-605 s, so minerals go to drones first (a drone repays itself in ~1 min) and the army catches up by 9:00.
GREEDY_FLOOR = [[0, 0], [250, 0], [300, 4], [360, 10], [420, 30], [480, 58], [530, 72], [600, 80], [900, 90]]
# H4: larvae idle (5-24) from 4:00 to 8:00, so Queens beyond these wait, and the third base starts when two bases
# are nearly full instead of at 24 drones.
EARLY_QUEEN_CAP = 3
EARLY_QUEEN_CAP_UNTIL = 400
THIRD_BASE_DRONES = 28
RUSH_QUEENS_BEFORE_WARREN = 2
RUSH_WARREN_LATEST = 160
RUSH_WAVE_OVER_MIN = 240
RUSH_WAVE_OVER_MAX = 300
RUSH_FIELD_RADIUS = 45
RUSH_STAGING_AHEAD = 4
RUSH_STAGING_UNTIL = 330
RUSH_QUEEN_LEASH = 30
# R6 (calibration): Queens without a hatchery and the front base's Queen support the gathered army. At the 8:40 fights
# of seeds 01, 09, 12 at most one of 3-5 Queens was within 9 of the enemy (the fight is ~19 from the third base).
QUEEN_GUARD_FROM = 430
QUEEN_GUARD_UNTIL = 900
QUEEN_GUARD_RADIUS = 20
QUEEN_GUARD_MIN_ARMY = 10
QUEEN_GUARD_MIN_SHARE = 0.6
QUEEN_SAVE_TRANSFUSE_UNTIL = 640
# W4/S2: the latest attack that decided one of the 24 recorded wins started at 22:01, so a game that is still open later
# is outside the range in which the parent's rules are known to work. An estimate below STALL_RESOLVED means the
# enemy army is broken (parent rules finish such games). A gas bank (seed 16: 3600) means production keeps up.
STALL_FROM = 1330
STALL_ESTIMATE = 50
STALL_RESOLVED = 36
STALL_MAX_GAS = 600
STALL_DUMP_MINERALS = 250
STALL_DUMP_MAX_LINGS = 32
STALL_QUEEN_CAP = 11
# S2: after a stall this many bases must have more than SITE_LOW_MINERALS left (or be under construction). A full base
# holds 10800; 16 drones take ~850 per minute, so 2500 are three minutes: travel, 71 s build time and transfer.
STALL_HEALTHY_BASES = 5
SITE_LOW_MINERALS = 2500
SITE_RICH_MINERALS = 4000
STALL_MAX_BUILDING = 2
# No base beside the enemy main while its army stands.
STALL_ENEMY_HOME_RADIUS = 40
SITE_LOOK_SECONDS = 2
# S1: enemy Spine Crawlers this close to a conquered site keep it closed for our builder.
SITE_SPINE_RADIUS = 12
# S3: half the townhall footprint plus the Lurker radius.
CLAIM_CLEAR_RADIUS = 5
# S4 strike (calibration): squad size, Zerglings per point of defence (a Spine Crawler counts 3, a Queen 2.2), how old a
# townhall sighting may be, and time limits. Match 09: bases with 12+ points destroyed squads of 17-37 Zerglings.
STRIKE_SIZE = 16
STRIKE_MAX_SIZE = 32
STRIKE_LINGS_PER_DEFENSE = 6
STRIKE_SEEN_SECONDS = 90
STRIKE_ARMY_CLEARANCE = 25
STRIKE_DETOUR = 32
STRIKE_ARRIVE_RADIUS = 12
STRIKE_MAX_SECONDS = 100
STRIKE_HOLD_SECONDS = 70
STRIKE_PAUSE = 15
STRIKE_ABORT_RATIO = 1.6
STRIKE_LINGS_PER_DRONE = 3
# S5: launch conditions in a stall. 'Maxed' supply (75 drones, 8 Queens) launched 54 strength against 145 remembered at 24:05 with a
# quarter of the army still on its way.
STALL_GROUPED_SHARE = 0.7
STALL_GROUP_SECONDS = 25
STALL_MIN_RATIO = 0.75
STALL_STRENGTH_SECONDS = 60
STALL_LAUNCH_LATEST = 90
# T3 (calibration): the enemy army counts as broken when an attack has lasted FINISH_ATTACK_SECONDS, an enemy structure was
# seen in the last seconds near the army, and our mobile strength is FINISH_ENTER_RATIO times the estimate. The release
# marks are wider (hysteresis); a retreat releases at once and blocks the latch for FINISH_PAUSE.
FINISH_FROM = 840
FINISH_ATTACK_SECONDS = 20
FINISH_ESTIMATE = 40
FINISH_RELEASE_ESTIMATE = 55
FINISH_ENTER_RATIO = 2.3
FINISH_RELEASE_RATIO = 1.5
FINISH_MIN_STRENGTH = 60
FINISH_RELEASE_STRENGTH = 40
FINISH_PAUSE = 45
# T3 guard: a home threat up to this share of our mobile strength is answered by a squad of GUARD_FACTOR x its strength.
GUARD_MAX_SHARE = 0.35
GUARD_MEMORY_SECONDS = 15
GUARD_MEMORY_RADIUS = 35
GUARD_FACTOR = 2.0
GUARD_MIN_WEIGHT = 8
GUARD_MAX_WEIGHT_SHARE = 0.45
GUARD_REFILL_SHARE = 0.7
GUARD_RELEASE_SECONDS = 4
# T4 second group: half of the assembled army against a different group of buildings. The assembled supply must reach
# WING_ARMY_SUPPLY and WING_ESTIMATE_FACTOR x the enemy estimate, so either half can fight what is left.
WING_ARMY_SUPPLY = 44
WING_ESTIMATE_FACTOR = 1.6
WING_MIN_SUPPLY = 18
WING_CLUSTER_RADIUS = 18
WING_BAD_RATIO = 0.9
# A force of this share of our strength seen in the last WING_DANGER_SECONDS (a rebuilt army) reunites the groups.
WING_DANGER_SHARE = 0.25
WING_DANGER_SECONDS = 10
WING_REJOIN_RADIUS = 12
WING_PAUSE = 40
WING_STUCK_SECONDS = 25
# Roles whose units are commanded by their own squad function and never by the main army.
SQUAD_ROLES = ['scout', 'raid', 'hunt', 'strike', 'guard', 'wing']
# H6: the first launch needs FIRST_LAUNCH_SUPPLY until this time (parent: 34/48). In 5 of 8 macro games the
# 505-535 s launch lost 325-1050 for 250-375 and retreated after 15-20 s.
FIRST_LAUNCH_HOLD_UNTIL = 600
FIRST_LAUNCH_SUPPLY = 90
# H6: before FIRST_LAUNCH_HOLD_UNTIL a counterattack after a won defence needs a force that beats the enemy
# home guard (Queens, spines, next production round) and not only the remembered remains of the wave.
EARLY_COUNTER_SUPPLY = 28
EARLY_COUNTER_RATIO = 1.6
EARLY_COUNTER_HOME_GUARD = 14
LATER_COUNTER_HOME_GUARD = 30
# H5: drones leave a mineral line only for enemies this close to the townhall, and flee on the spot
# only from enemies within DRONE_FLEE_RADIUS when no other base is safe.
EVACUATE_RADIUS = 13
DRONE_FLEE_RADIUS = 7
# H10: late-game drones without a mineral or gas slot (seeds 06/07: 48-55 drones on 2-16 slots).
SURPLUS_FROM = 900
SURPLUS_MARGIN = 10
SURPLUS_SPINES = 4
# Greedy games are relabelled post_push (same rules) after their first launch or at this time.
GREEDY_LABEL_END = 600
# Drone recovery (gen4 C7): from this time, drones below this share of the target are rebuilt.
DRONE_RECOVERY_AT = 720
DRONE_RECOVERY_SHARE = 0.75
# Late expansions (gen4 C6): bank that always allows one, and open mineral slots that block one.
LATE_EXPAND_RICH_MINERALS = 1200
LATE_EXPAND_MAX_OPEN_SLOTS = 16
LATERALS = [0, 4, -4, 7, -7, 2, -2, 9, -9]
# L2: supply shares; the 110 bucket includes Ravagers, the 107 bucket includes Lurkers (and cocoons).
COMPOSITIONS = {'early': {110: 1.0, 107: 0.0, 112: 0.0},
                'mid': {110: 0.45, 107: 0.55, 112: 0.0},
                'late': {110: 0.35, 107: 0.65, 112: 0.0},
                'air': {110: 0.25, 107: 0.75, 112: 0.0},
                'swarm': {110: 0.50, 107: 0.50, 112: 0.0},
                'ultra': {110: 0.35, 107: 0.65, 112: 0.0}}
RAVAGER_SHARE = {'early': 0.12, 'mid': 0.15, 'late': 0.13, 'air': 0.10, 'swarm': 0.15, 'ultra': 0.20}
# L2: Lurker share of total army supply by composition key (calibration values).
LURKER_SHARE = {'early': 0.0, 'mid': 0.30, 'late': 0.30, 'air': 0.10, 'swarm': 0.40, 'ultra': 0.20}
LURKER_MIN = 4
LURKER_MORPH_HP = 0.7
LURKER_SAFE_RADIUS = 12
# L3: Lurker burrow control distances (game units) and timers (game seconds).
LURKER_BURROW_RANGE = 8.5
LURKER_STRUCTURE_RANGE = 7.0
LURKER_HOLD_RANGE = 9.0
LURKER_QUIET_RANGE = 10.0
LURKER_QUIET_SECONDS = 2.5
LURKER_FOLLOW_SLACK = 6.0
# A burrowed Lurker within this distance of the defence goal stays burrowed for the incoming wave.
LURKER_DEFEND_SLACK = 10.0
# In defence an approaching enemy within this range keeps a burrowed Lurker in place.
LURKER_DEFEND_QUIET_RANGE = 14.0
LURKER_RECAST_SECONDS = 2.0
# L4: gather formation geometry around the staging point.
FORMATION_LURKER_AHEAD = 3.0
FORMATION_LURKER_SPACING = 3.0
FORMATION_COLUMNS = 7
FORMATION_SPACING = 2.2
FORMATION_BACK = 1.5
FORMATION_TOLERANCE = 2.5
FORMATION_IDLE_TOLERANCE = 5.0
# L5: defence batching and brace (calibration values).
DEFEND_JOIN_RADIUS = 12
DEFEND_RALLY_BACK = 18
DEFEND_BATCH_SUPPLY = 8
DEFEND_BATCH_WAIT = 12
DEFEND_ENGAGED_RATIO = 1.1
BRACE_ENTER_RATIO = 0.5
BRACE_EXIT_RATIO = 0.75
BRACE_CORE_RADIUS = 22
STAGING_THREAT_RADIUS = 14
# L6: attack gates. The decaying-estimate gate starts here (parent: LATE_GATE_AT 720).
ESTIMATE_GATE_AT = 420
STALE_FORCE_AT = 630
STALE_FORCE_GATHER_SECONDS = 150
STALE_FORCE_SUPPLY = 110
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


# ----------------------------------------------------------------------------- utilities

def initial_state():
    return {'now': 0, 'phase': 'opening', 'roles': {}, 'builds': {}, 'build_fail': {}, 'site_block': {},
            'recent': [], 'recent_research': {}, 'enemy_structs': {}, 'enemy_units': {}, 'seen_types': {},
            'flags': {'late_natural': False, 'aggression_at': None, 'natural_seen_at': None, 'air': False,
                      'heavy_air': False, 'brood': False, 'lurker': False, 'ultra': False, 'swarm': False,
                      'mutas': 0, 'broods': 0, 'enemy_nat_start': None, 'hatch_first': False,
                      'rush_suspect': False, 'rush_wave_at': None, 'rush_wave_over': False,
                      'ling_mass_at': None, 'roach_rush': False, 'stalled_at': None, 'stall_seen': False,
                      'finish_at': None, 'finish_after': 0},
            'army_mode': 'gather', 'mode_at': 0, 'launch_supply': 0, 'bad_since': None, 'last_retreat': -999,
            'caution_until': 0, 'target': None, 'progress': None, 'searched': {}, 'raid': None,
            'raid_after': 0, 'hunt': None, 'last_cmd': {}, 'bile_at': {}, 'queen_home': {}, 'inject_at': {},
            'tumor_bases': {}, 'tumor_spread': {}, 'transfuse_lock': {}, 'ovi_posts': {}, 'ovi_hp': {},
            'post_block': {}, 'ling_scout': None, 'scout_after': 0, 'evac': {}, 'gas_per': 3,
            'threat_last': -999, 'defend_peak': 0, 'macro_hatch_at': -999, 'starve_since': None,
            'reinforce_since': None, 'unit_hp': {}, 'enemy_still': {}, 'natural': None, 'enemy_natural': None,
            'gas_sent': {}, 'gas_starved_since': None, 'strike': None, 'strike_after': 0, 'site_info': {},
            'attack_end_at': -999, 'guard': None, 'wing': None, 'wing_after': 0,
            'transfer_at': -99,
            'enemy_est': {'value': 0.0, 'at': 0.0},
            'opening_branch': 'undecided', 'mirror_push_seen': False,
            'recovery_turn': 0,
            'slot_of': {}, 'lurk': {}, 'defend_rally_since': None, 'brace': False, 'staging_last': None,
            'counts': {'attacks': 0, 'retreats': 0, 'defends': 0, 'builds_failed': 0, 'expansions': 0,
                       'braces': 0, 'forced_attacks': 0, 'lurker_morphs': 0, 'burrows': 0}}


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
    if typ in [89, 97, 91, 90, 94, 92, 88, 98, 99, 93, 96, LURKER_DEN]:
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
    if typ == LURKER:
        # L2: both Lurker forms and the cocoon; a Hydralisk with a fresh morph intent via recent.
        return (len(units_of(ctx, LURKER)) + len(units_of(ctx, LURKER_BURROWED)) + len(units_of(ctx, LURKER_EGG))
                + recent_count(state, LURKER))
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
    early_mass = note_early_mass(flags, lings, roaches, now)
    if flags['aggression_at'] is None and now < 300:
        enemy_value = enemy_army_strength(state, 60, 0.0)
        own_value = sum(weight(u) for t in MOBILE for u in units_of(ctx, t)) + 0.8 * sum(weight(q) for q in units_of(ctx, QUEEN))
        early_warren = '97' in seen and seen['97'] < 180
        massed = (now < 270 and (roaches >= 4 or lings >= 10)) or enemy_value > 1.3 * own_value + 4
        if macro_natural(flags) and enemy_field_strength(state) < QUIET_FIELD_STRENGTH:
            # H2: an opponent whose natural was dated as a macro build keeps its first Roaches at home until
            # ~8:45 (8 of 8 games); only an army that approaches our natural counts as aggression.
            massed = False
        if flags['late_natural'] or early_warren or massed or early_mass:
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


def note_early_mass(flags, lings, roaches, now):
    """R1/R3: record a Zergling or Roach mass that only the rush builds show this early. True while it is seen.

    This is direct evidence (units seen, usually by the Overlord at the enemy natural), so it overrides the dated
    natural. Two scalars; they are never reset because the opening happens once.
    """
    ling_mass = lings >= LING_MASS_COUNT and now <= LING_MASS_UNTIL
    if ling_mass and flags['ling_mass_at'] is None:
        flags['ling_mass_at'] = now
    if roaches >= ROACH_MASS_COUNT and now <= ROACH_MASS_UNTIL and flags['ling_mass_at'] is None:
        flags['roach_rush'] = True
    return ling_mass


def classify_enemy_opening(flags, started, now):
    """gen5 Z1: date the enemy natural once, at its first sighting; flag a hatch-first opponent.

    started is now - 71 s x observed build progress: exact for an unfinished hatchery and an
    upper bound (start <= now - 71) for a finished one, so a late first sighting can only miss
    the flag, never set it for a pool-first opponent. Inference, not a confirmed build label.
    """
    flags['enemy_nat_start'] = round(started, 1)
    flags['hatch_first'] = now < 300 and started <= HATCH_FIRST_START_MAX
    flags['rush_suspect'] = now < RUSH_CONFIRM_BY and RUSH_NAT_START_MIN <= started <= RUSH_NAT_START_MAX


def macro_natural(flags):
    started = flags.get('enemy_nat_start')
    return started is not None and started < RUSH_NAT_START_MIN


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


def update_site_info(obs, state, ctx):
    """S1/S2: last seen minerals per expansion site (at most one record per public site, overwritten in place).

    Own townhalls see all their patches. Elsewhere a sum is taken only with an own unit close to the centre; a zero
    needs three of them, because patches out of vision are missing from the observation.
    """
    now = state['now']
    info = state['site_info']
    for site in ctx['sites']:
        old = info.get(site['key'])
        if old and now - old['at'] < SITE_LOOK_SECONDS:
            continue
        if not site['own']:
            watchers = len(grid_query(ctx['grid'], site, 6))
            if not watchers:
                continue
        total = sum(m['mineral_contents'] for m in ctx['minerals'] if dist2(m, site) <= 121)
        if site['own']:
            if total <= 0 and site['own']['build_progress'] < 1:
                continue
        elif total <= 0 and watchers < 3:
            continue
        info[site['key']] = {'m': total, 'at': now}


def site_minerals(state, key):
    """Remembered minerals of a site; a site never seen counts as full."""
    record = state['site_info'].get(key)
    return record['m'] if record else 10800


def healthy_bases(state, ctx):
    """S2: own resource bases (ready or building) that still have minerals for several minutes."""
    return len([s for s in ctx['sites'] if s['own'] and site_minerals(state, s['key']) > SITE_LOW_MINERALS])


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
                      'near_threat': sum(weight(e) for e in threats if dist2(e, town) <= EVACUATE_RADIUS * EVACUATE_RADIUS),
                      'defense': sum(weight(u) for u in defenders),
                      'resource': any(dist2(town, s) <= 49 for s in obs['map']['expansions'])})
    ctx['bases'] = bases
    ctx['mining_bases'] = [b for b in bases if b['ready'] and b['ideal'] >= 8]
    ctx['resource_bases'] = [b for b in bases if b['resource']]


def home_threat(obs, state, ctx):
    """Immediate threat near our structures, separate from remembered enemy buildings."""
    structures = [u for u in obs['own_units'] if u['is_structure']]
    # L5: an enemy wave that meets the gather formation at the staging point is a home threat too,
    # so a wave destroyed there still counts as a won defence (counterattack_after_defense).
    staging = state.get('staging_last')
    threats = []
    for e in obs['enemy_units']:
        if weight(e) <= 0 or e['unit_type'] in WORKER_TYPES:
            continue
        if not (attacks_ground(e['unit_type']) or e['is_flying'] and attacks_air(e['unit_type'])):
            continue
        near_town = any(dist2(e, t) <= 400 for t in ctx['towns_all'])
        near_struct = near_town or any(dist2(e, s) <= 100 for s in structures)
        if not near_struct and staging is not None and state['army_mode'] in ['gather', 'defend']:
            near_struct = dist2(e, staging) <= STAGING_THREAT_RADIUS * STAGING_THREAT_RADIUS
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
    for field in ['last_cmd', 'bile_at', 'queen_home', 'transfuse_lock', 'ovi_posts', 'ovi_hp', 'unit_hp', 'tumor_spread',
                  'slot_of']:
        state[field] = {k: v for k, v in state[field].items() if int(k) in alive}
    # L3: Lurker records only for live Lurkers (a cocoon or dead Lurker never reads them again).
    state['lurk'] = {k: v for k, v in state['lurk'].items()
                     if int(k) in alive and alive[int(k)]['unit_type'] in LURKER_TYPES}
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
    if state['strike']:
        state['strike']['tags'] = [t for t in state['strike']['tags'] if t in alive]
        if not state['strike']['tags']:
            state['strike'] = None
            state['strike_after'] = state['now'] + STRIKE_PAUSE
    for field in ['guard', 'wing']:
        if state[field]:
            state[field]['tags'] = [t for t in state[field]['tags'] if t in alive]
            if not state[field]['tags']:
                state[field] = None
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
    update_site_info(obs, state, ctx)
    assess_bases(obs, state, ctx)
    home_threat(obs, state, ctx)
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
    flags = state['flags']
    if rush_branch(state):
        return rush_hold(state)
    return flags['aggression_at'] is not None and state['now'] < 330 and ctx['notes'].get('army_need', 0) > 0


def drone_target(obs, state, ctx):
    phase = state['phase']
    towns = count_of(obs, state, 86)
    if phase == 'opening':
        target = 20
    elif phase == 'early_game':
        target = 44 if towns >= 3 else 32
    elif phase == 'mid_game':
        target = 60 if len(ctx['mining_bases']) >= 3 else 50
    else:
        target = 70
        if len(ctx['mining_bases']) >= 5 and obs['minerals'] < 300:
            target = 75
    slots = sum(b['ideal'] for b in ctx['bases'] if b['ready'])
    slots += 3 * len([g for g in ready_units(ctx, 88) if g['vespene_contents'] > 0])
    in_progress = len([b for b in ctx['bases'] if not b['ready'] and b['resource']]) + active_build_count(state, 86)
    slots += 8 + 10 * in_progress
    target = min(target, max(16, slots))
    if rush_hold(state):
        return min(target, RUSH_DRONES_BEFORE_WAVE)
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


def rush_floor_table(state):
    """R2/R3: the rush army floor for the scouted variant (Roach-first, very early Zerglings, or the usual one)."""
    flags = state['flags']
    if flags.get('roach_rush'):
        return ROACH_RUSH_FLOOR
    if very_early_lings(flags):
        return EARLY_LING_RUSH_FLOOR
    return RUSH_FLOOR


def very_early_lings(flags):
    mass_at = flags.get('ling_mass_at')
    return mass_at is not None and mass_at < LING_MASS_VERY_EARLY


def wave_opening(state):
    """W2: scouted openings whose 8:40-9:10 wave beat the parent; only they use the R3-R6 package."""
    return bool(state['flags'].get('roach_rush')) or very_early_lings(state['flags'])


def early_ling_opening(state):
    """W3: rush branch of the variant that attacks with Zerglings at ~3:08, before our Warren can be ready."""
    return rush_branch(state) and very_early_lings(state['flags'])


def update_stall(obs, state):
    """W4: latch a stalemate between attacks; released once the enemy army estimate is broken (one scalar)."""
    flags = state['flags']
    estimate = state['enemy_est']['value']
    if flags['stalled_at'] is None:
        if state['now'] >= STALL_FROM and state['army_mode'] != 'attack' and estimate >= STALL_ESTIMATE \
                and obs['vespene'] <= STALL_MAX_GAS:
            flags['stalled_at'] = state['now']
            flags['stall_seen'] = True
    elif estimate < STALL_RESOLVED:
        flags['stalled_at'] = None


def update_finish(state, ctx):
    """T3/T4: latch 'the enemy army is broken'. Only an attack that stands among enemy buildings may set it, because the
    estimate also decays while nobody looks (match 10: 37 after three minutes at home, the real army was worth 11000)."""
    flags = state['flags']
    now = state['now']
    estimate = state['enemy_est']['value']
    own = own_army_strength(ctx)
    if flags['finish_at'] is not None:
        if state['army_mode'] == 'retreat' or estimate > FINISH_RELEASE_ESTIMATE or own < FINISH_RELEASE_STRENGTH \
                or own < FINISH_RELEASE_RATIO * estimate:
            flags['finish_at'] = None
            flags['finish_after'] = now + FINISH_PAUSE
        return
    if now < max(FINISH_FROM, flags['finish_after']) or state['army_mode'] != 'attack' \
            or now - state['mode_at'] < FINISH_ATTACK_SECONDS:
        return
    if estimate > FINISH_ESTIMATE or own < FINISH_MIN_STRENGTH or own < FINISH_ENTER_RATIO * estimate:
        return
    target = state['target']
    if not target or not any(dist2(r, target) <= 400 and now - r['seen'] <= 2 for r in state['enemy_structs'].values()):
        return
    if sum(weight(u) for u in grid_query(ctx['grid'], target, 25) if u['unit_type'] in MOBILE) >= 0.3 * own:
        flags['finish_at'] = now
        state['counts']['finishes'] = state['counts'].get('finishes', 0) + 1


def finishing(state):
    return state['flags'].get('finish_at') is not None


def stalled(state):
    return state['flags'].get('stalled_at') is not None


def after_stall(state):
    """S1/S2/S4: base replacement and strikes stay active for the rest of a game that was stalled once."""
    return bool(state['flags'].get('stall_seen'))


def army_floor(state):
    """Time-based army supply insurance. H4: without rush signs no army is made before 250 s; the parent's
    14 idle Zerglings (3:00-3:40, all 8 macro games) cost 350 minerals and died in the 8:45 launch."""
    if rush_branch(state) or (wave_opening(state) and state.get('opening_branch') == 'post_push'):
        return interpolate(rush_floor_table(state), state['now'])
    if mirror_floor_active(state):
        return interpolate(MIRROR_FLOOR, state['now'])
    if state['flags']['aggression_at'] is None:
        return interpolate(GREEDY_FLOOR, state['now'])
    return interpolate(ARMY_FLOOR, state['now'])


def mirror_army_first(obs, state, drones):
    """gen5 Z2: in the mirror branch a floor-only army need is served before drones.

    gen4 alternates larvae between army and drones on a floor-only need, which is why its
    mirror army trailed its own floor (7:00: ~30-37 army supply against a 39 floor). From
    MIRROR_ARMY_FIRST_AT with MIRROR_ARMY_FIRST_DRONES counted, the mirror branch fills the
    floor first; drones resume as soon as the floor (army + eggs) is met.
    """
    return mirror_branch(state) and state['now'] >= MIRROR_ARMY_FIRST_AT and drones >= MIRROR_ARMY_FIRST_DRONES


def balanced_army_turn(state, ctx, drones):
    """H7: larva arbitration while the army need is not an immediate home danger.

    The parent alternated with a counter that restarted every tick; with minerals for one unit per tick the
    first (army) turn won every time, and a remembered enemy army (1.25x) suspended drones altogether (seeds
    08, 13, 14: 16-29 drones from 3:00 to 10:00). Here army is built only while its fulfilment (the lower of
    army / floor and strength / requirement) lags behind drones / pace.
    """
    notes = ctx['notes']
    floor = army_floor(state)
    shares = []
    if floor > 0:
        shares.append(notes['army_count'] / floor)
    if notes['requirement'] > 0:
        shares.append(notes['own_strength'] / notes['requirement'])
    if not shares:
        return False
    pace = interpolate(RUSH_DRONE_PACE if rush_branch(state) else DRONE_PACE, state['now'])
    return min(shares) <= drones / max(1, pace)


def home_quiet(state, ctx):
    """No threat at home and no remembered enemy force close to the natural: only then drones share larvae."""
    return not ctx['threat_point'] and enemy_field_strength(state) < QUIET_FIELD_STRENGTH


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
    if rush_branch(state):
        # H3: the fight is at home beside Queens and spines, so they count nearly fully and parity is enough
        # (second waves of 33-42 strength were beaten by 25-33 strength at home: seeds 04, 08, 13).
        own = own_army_strength(ctx) + eggs + 0.9 * queens + 0.8 * statics
        requirement = enemy
    need = max(floor - (supply + eggs), requirement - own)
    ctx['notes']['army_need'] = need
    # The threat part comes from observed/remembered enemy strength; the floor part is a
    # time-based insurance level and must not starve drone production on its own.
    ctx['notes']['threat_need'] = requirement - own
    ctx['notes']['army_supply'] = supply
    ctx['notes']['army_count'] = supply + eggs
    ctx['notes']['own_strength'] = own
    ctx['notes']['requirement'] = requirement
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


def lurker_gas_floor(obs, state, drones):
    """L1: live extractors wanted for Lurker gas once the Lurker Den is counted (calibration)."""
    if count_of(obs, state, LURKER_DEN) and drones >= 40:
        return 5
    return 0


def live_extractors(ctx):
    """Own extractors that can still yield gas: under construction or with vespene left.

    A depleted extractor stays on the map as a unit with vespene_contents 0; it must not
    count toward the gas target (gen2 game 06: 8 extractors counted, 4 live, gas 9-53 and
    minerals 700-4500 from 20:00 while no replacement extractor was ever requested).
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


def update_opening_branch(state, ctx):
    """Opening branch from scouting; one scalar, transitions only forward (except rush -> greedy).

    'rush' (H2): the enemy natural was dated into the pool/gas-first window, or aggression was inferred
    by RUSH_CONFIRM_BY. Roaches, Queens and a spine hold the first wave, then drones are rebuilt.
    An unconfirmed suspicion returns to 'greedy' at RUSH_SUSPECT_UNTIL.
    'mirror': hatch-first opponent without aggression. 'greedy': everything else from 3:00.
    'post_push': shared mid/late-game rules after the opening branch is finished.
    """
    branch = state.get('opening_branch', 'undecided')
    now = state['now']
    flags = state['flags']
    aggression = flags['aggression_at'] is not None and flags['aggression_at'] <= RUSH_CONFIRM_BY
    if branch in ['undecided', 'greedy', 'mirror'] and now <= RUSH_CONFIRM_BY + 1 and \
            (aggression or (branch == 'undecided' and flags.get('rush_suspect'))):
        branch = 'rush'
    elif branch == 'rush':
        branch = rush_branch_progress(state, ctx, aggression)
    elif branch == 'mirror':
        branch = mirror_branch_progress(state, now)
    elif branch != 'post_push' and (state['counts']['attacks'] >= 1 or now >= GREEDY_LABEL_END):
        branch = 'post_push'
    elif branch == 'undecided' and now >= EARLY_AGGRESSION_CUTOFF:
        # gen5 Z1: a hatch-first opponent without early aggression gets the mirror branch.
        branch = 'mirror' if flags.get('hatch_first') else 'greedy'
    state['opening_branch'] = branch
    return branch


def rush_branch_progress(state, ctx, aggression):
    """H2: confirm the rush, track its first wave, and hand over to post_push when home is quiet."""
    now = state['now']
    flags = state['flags']
    if not aggression and flags['aggression_at'] is None and now >= RUSH_SUSPECT_UNTIL:
        flags['rush_suspect'] = False
        return 'greedy'
    if flags['rush_wave_at'] is None and ctx['threat_strength'] >= 4:
        flags['rush_wave_at'] = now
    if not flags['rush_wave_over'] and not ctx['threat_point'] and now - state['threat_last'] >= 4:
        field = enemy_field_strength(state)
        ctx['notes']['rush_field'] = field
        if now >= RUSH_WAVE_OVER_MAX or (flags['rush_wave_at'] is not None and now >= RUSH_WAVE_OVER_MIN and field < 5):
            flags['rush_wave_over'] = True
    if now >= RUSH_BRANCH_FORCE_END or (now >= RUSH_BRANCH_END and not ctx['threat_point']):
        return 'post_push'
    return 'rush'


def roach_wave_hold(state, ctx):
    """R3/W2: after a wave opening the army for the 8:40-9:10 wave is bought before economy and late tech."""
    if not wave_opening(state) or not ROACH_WAVE_FROM <= state['now'] < ROACH_WAVE_UNTIL:
        return False
    return ctx['notes'].get('army_count', 0) < ROACH_WAVE_SHARE * interpolate(ROACH_RUSH_FLOOR, state['now'])


def enemy_field_strength(state):
    """Remembered enemy ground army within RUSH_FIELD_RADIUS of our natural, seen in the last 15 s."""
    natural = state.get('natural')
    if not natural:
        return 0
    r2 = RUSH_FIELD_RADIUS * RUSH_FIELD_RADIUS
    return sum(r['w'] for r in state['enemy_units'].values()
               if state['now'] - r['seen'] <= 15 and r['t'] in GROUND_ATTACKERS and r['t'] not in WORKER_TYPES
               and r['t'] != QUEEN and dist2(r, natural) <= r2)


def mirror_branch_progress(state, now):
    """gen5 Z6: the mirror branch lasts until its first push is resolved or MIRROR_BRANCH_END.

    An attack seen at or after PUSH_RESOLVE_AFTER that has ended
    (army back in gather/defend/retreat) resolves it; a counterattack after a won home defence
    is such an attack. The branch never reverts.
    """
    if state['army_mode'] == 'attack' and now >= PUSH_RESOLVE_AFTER:
        state['mirror_push_seen'] = True
    resolved = state.get('mirror_push_seen') and state['army_mode'] != 'attack'
    if resolved or now >= MIRROR_BRANCH_END:
        return 'post_push'
    return 'mirror'


def rush_branch(state):
    return state.get('opening_branch') == 'rush'


def rush_hold(state):
    """H3: the rush branch before its first wave is beaten: defence first, no expansion or Lair."""
    return rush_branch(state) and not state['flags']['rush_wave_over']


def mirror_branch(state):
    """gen5: the mirror branch uses the greedy (gen3) rules plus the Z2-Z5 additions."""
    return state.get('opening_branch') == 'mirror'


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


def rush_gas_schedule(obs, state, drones):
    """H3: one extractor carries the first Roaches; the parent mined 6 of 16 drones into 600-750 idle gas."""
    if rush_hold(state) or drones < 26:
        return 1
    if drones >= 36 and count_of(obs, state, 100):
        return 4
    return 2 if drones < 34 else 3


def update_gas_starvation(obs, state):
    """R5: remember since when minerals pile up while gas is empty (one scalar, cleared on recovery)."""
    if state['now'] < GAS_STARVED_FROM or obs['vespene'] > GAS_RECOVERED_GAS or obs['minerals'] < GAS_RECOVERED_MINERALS:
        state['gas_starved_since'] = None
    elif state['gas_starved_since'] is None and obs['minerals'] >= GAS_STARVED_MINERALS \
            and obs['vespene'] <= GAS_STARVED_GAS:
        state['gas_starved_since'] = state['now']


def gas_starved(state):
    since = state.get('gas_starved_since')
    return since is not None and state['now'] - since >= GAS_STARVED_SECONDS


def gas_target(obs, state, ctx):
    """Live extractor count wanted: branch opening schedule, then the shared late schedule.

    gen3: the count excludes depleted extractors, and 10 are wanted on >=5 mining bases.
    """
    drones = drone_count(obs, state)
    if rush_branch(state):
        want = rush_gas_schedule(obs, state, drones)
    else:
        want = greedy_gas_schedule(obs, state, ctx, drones)
    if drones >= 44 and len(ctx['resource_bases']) >= 3:
        want = max(want, 6)
    if drones >= 58:
        want = max(want, 8)
    if drones >= 64 and len(ctx['mining_bases']) >= 5:
        want = max(want, 10)
    want = max(want, lurker_gas_floor(obs, state, drones))
    if aggression_hold(state, ctx):
        want = min(want, 2)
    if state['now'] < ROACH_WAVE_EXTRACTORS_UNTIL and roach_wave_hold(state, ctx):
        want = min(want, ROACH_WAVE_EXTRACTORS)
    if gas_starved(state) and (wave_opening(state) or stalled(state) or state['now'] >= LATE_GAS_FROM):
        # R5/W4/T2: two more working extractors at a time; without a free geyser this asks for another base (gas_short).
        working = len([g for g in live_extractors(ctx) if g['build_progress'] >= 1])
        want = max(want, min(GAS_STARVED_MAX_EXTRACTORS, working + 2))
    if obs['vespene'] > (RUSH_GAS_BANK_STOP if rush_branch(state) else 400):
        # Banked gas: do not spend drones and 25 minerals on another extractor yet.
        want = min(want, extractor_count(obs, state, ctx))
    return want


def queen_target(obs, state, ctx):
    towns = len([t for t in ctx['towns_all'] if t['build_progress'] >= 0.6])
    target = towns + (2 if state['now'] >= 200 else 0)
    if rush_branch(state):
        return 2 if rush_hold(state) or state['now'] < RUSH_SECOND_SPINE_AT else towns + 1
    if ctx['notes'].get('army_need', 0) > 0 and state['now'] < 300:
        target = max(min(target, 3), towns)
    if state['now'] < EARLY_QUEEN_CAP_UNTIL:
        target = min(target, EARLY_QUEEN_CAP)
    if state['flags']['air']:
        target += 1
    if after_stall(state):
        # S2: Queens cost no gas; they guard the replacement bases against Mutalisks and small raids.
        return min(STALL_QUEEN_CAP, target)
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
    if rush_hold(state):
        return [250, 150]
    if state['flags']['aggression_at'] is not None and state['now'] < 330:
        return [300, 125]
    return [175, 75]


def update_gas_staffing(obs, state, ctx):
    """Hysteresis on workers per extractor (state['gas_per'] in 0..3).

    Gas is thinned only while it is banked AND minerals are the bottleneck; it is restored
    as soon as the bank falls under the stage's low mark or minerals pile up, so a pending
    Lair/research/Roach gas cost refills the extractors instead of stalling.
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
    own_natural(obs, state)
    ctx['notes']['opening_branch'] = update_opening_branch(state, ctx)
    update_enemy_estimate(obs, state, ctx)
    update_stall(obs, state)
    compute_army_need(obs, state, ctx)
    update_finish(state, ctx)
    ctx['notes']['drone_target'] = drone_target(obs, state, ctx)
    update_gas_starvation(obs, state)
    ctx['notes']['gas_target'] = gas_target(obs, state, ctx)
    ctx['notes']['queen_target'] = queen_target(obs, state, ctx)
    ctx['notes']['composition'] = composition_key(state)
    ctx['notes']['staging'] = staging_point(obs, state, ctx)
    state['staging_last'] = {'x': ctx['notes']['staging']['x'], 'y': ctx['notes']['staging']['y']}
    update_gas_staffing(obs, state, ctx)
    return result(state, [])


def staging_point(obs, state, ctx):
    enemy = enemy_start(obs)
    bases = [b for b in ctx['bases'] if b['ready'] and b['resource']] or ctx['bases']
    if not bases:
        return toward(obs, obs['map']['start'], enemy, 6, 0)
    front = min(bases, key=lambda b: (dist2(b, enemy), b['tag']))
    if rush_branch(state) and state['now'] < RUSH_STAGING_UNTIL:
        # H3: beside the natural's spine and Queens, not 8 ahead of them.
        natural = own_natural(obs, state)
        if natural:
            return toward(obs, natural, enemy, RUSH_STAGING_AHEAD, 0)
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


def site_conquered(state, site):
    """S1: after a stall, enemy extractors, spores or tech left behind no longer close a site without townhall."""
    if site['enemy_town'] or not after_stall(state):
        return False
    r2 = SITE_SPINE_RADIUS * SITE_SPINE_RADIUS
    return not any(r['t'] == 98 and dist2(r, site) <= r2 for r in state['enemy_structs'].values())


def free_sites(obs, state, ctx):
    now = state['now']
    sites = []
    for site in ctx['sites']:
        if site['own'] or site['key'] in state['site_block'] or site['enemy'] and not site_conquered(state, site):
            continue
        if site_minerals(state, site['key']) <= 0:
            # S1: a mined-out site is no resource base (match 09 from 36:30 rebuilt only such sites).
            continue
        if stalled(state) and dist2(site, enemy_start(obs)) < STALL_ENEMY_HOME_RADIUS * STALL_ENEMY_HOME_RADIUS:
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
    required = {89: 86, 97: 89, 91: 100, 90: 89, 94: 100, 92: 100, 98: 89, 99: 89, 88: 86, 93: 101, 96: 89,
                LURKER_DEN: 91}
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


def natural_spines(obs, state):
    """Spines at the natural against early aggression (H3: the rush branch starts one once the Warren is placed)."""
    if rush_branch(state):
        if not count_of(obs, state, 97) or early_ling_opening(state) and state['now'] < EARLY_LING_SPINE_AT:
            return 0
        return 2 if state['now'] >= RUSH_SECOND_SPINE_AT else RUSH_FIRST_SPINES
    if state['flags']['aggression_at'] is None or state['now'] >= 420:
        return 0
    return 2 if sum(1 for r in state['enemy_units'].values() if r['t'] == 110) >= 6 else 1


def surplus_drones(obs, state, ctx):
    """H10: drones beyond every live mineral and gas slot once bases run dry (0 before SURPLUS_FROM)."""
    if state['now'] < SURPLUS_FROM:
        return 0
    slots = sum(b['ideal'] for b in ctx['bases'] if b['ready'])
    slots += 3 * len([g for g in ready_units(ctx, 88) if g['vespene_contents'] > 0])
    return max(0, drone_count(obs, state) - slots - SURPLUS_MARGIN)


def static_wanted(obs, state, ctx):
    """[(type, base, wanted)] for spines and spores."""
    wanted = []
    flags = state['flags']
    natural = own_natural(obs, state)
    front = front_base(obs, ctx) if mirror_branch(state) else None
    surplus = surplus_drones(obs, state, ctx)
    ctx['notes']['surplus_drones'] = surplus
    for b in ctx['bases']:
        if not b['ready']:
            continue
        spines = 0
        spores = 0
        if natural and dist2(b, natural) <= 49:
            spines = natural_spines(obs, state)
        if b['threat'] > 0 and b['threat'] > b['defense'] and state['now'] < 600:
            spines = max(spines, 1)
        if obs['minerals'] > 1500 and obs['supply_used'] >= 185 and b['resource']:
            spines = max(spines, 2)
        if surplus > 0 and b['ideal'] >= 8:
            # H10: unemployed drones become spines at the bases that still mine; each frees one army supply.
            spines = max(spines, SURPLUS_SPINES)
        if b['ideal'] >= 8 and (flags['air'] or flags['lurker']):
            spores = 2 if flags['mutas'] >= 8 else 1
        if front is not None and b['tag'] == front['tag']:
            spines = max(spines, mirror_front_spines(obs, state, ctx))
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
    H3: the rush branch prepares the supply for its first Roach round before the Warren finishes.
    """
    used = obs['supply_used']
    if early_ling_opening(state) and rush_hold(state) and used < 40 and not warren_progress(obs, EARLY_LING_WARREN_PROGRESS):
        # W3: Zerglings first; the Overlord for the Roach round is ordered while the Warren is half done.
        return EARLY_LING_SUPPLY_MARGIN
    if rush_hold(state) and used < 40:
        return 10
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
    hold = aggression_hold(state, ctx) or rush_army_priority(state, ctx)
    phase = state['phase']
    flags = state['flags']
    plan = []
    resource_towns = len(ctx['resource_bases']) + (1 if expansion_in_flight(state) else 0)
    placed = len(ctx['towns_all'])
    expand = False
    if towns < 2 and drones >= 14:
        expand = True
    early_lings = any(r['t'] == 105 and now - r['seen'] < 30 and dist2(r, obs['map']['start']) < 3600
                      for r in state['enemy_units'].values())
    # H1: the pool follows the natural directly and the first extractor follows the pool (parent: extractor
    # 74 s, pool 122 s), so Queens and the Warren can exist when the 190-230 s rush waves arrive.
    if not count_of(obs, state, 89) and ((placed >= 2 and drones >= POOL_DRONES) or now >= POOL_LATEST or early_lings):
        plan.append(['pool', 89])
    live_gas = extractor_count(obs, state, ctx)
    if live_gas < ctx['notes']['gas_target'] and (count_of(obs, state, 89) or now >= 120):
        plan.append(['gas', 88])
    if has_tech(ctx, 89) and not count_of(obs, state, 97) and warren_due(obs, state, drones):
        plan.append(['warren', 97])
    third_base_drones = RUSH_THIRD_BASE_DRONES if rush_branch(state) else THIRD_BASE_DRONES
    if towns == 2 and resource_towns < 3 and drones >= third_base_drones and now >= 165 and not hold and has_tech(ctx, 89):
        expand = True
    if expand:
        plan.insert(0, ['expand', 86])
    if lair_due(obs, state, ctx, drones, hold):
        plan.append(['lair', 100])
    if count_of(obs, state, 90) < 1 and drones >= 28 and count_of(obs, state, 100) and not hold:
        plan.append(['evo1', 90])
    if has_tech(ctx, 100) and not count_of(obs, state, 91) and hydra_den_due(state, drones):
        plan.append(['den', 91])
    wave_hold = roach_wave_hold(state, ctx)
    if lurker_den_due(obs, state, ctx, drones, hold or wave_hold):
        plan.append(['lurkerden', LURKER_DEN])
    if count_of(obs, state, 90) < 2 and drones >= 40 and (count_of(obs, state, 91) or now >= 600) and not wave_hold:
        plan.append(['evo2', 90])
    if resource_towns < 4 and drones >= 46 and towns >= 3 and not ctx['threat_point'] and not expand and not wave_hold:
        plan.append(['expand', 86])
        expand = True
    if has_tech(ctx, 100) and not count_of(obs, state, 94) and drones >= 55 and len(ctx['mining_bases']) >= 3 \
            and not mirror_tech_deferred(state) and count_of(obs, state, LURKER_DEN):
        # L1: the Pit waits for the Lurker Den so its gas does not delay the Lurker core.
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


def rush_army_priority(state, ctx):
    """H3: the rush branch still owes Roaches to its floor for the second wave."""
    begins = EARLY_LING_PRIORITY_FROM if very_early_lings(state['flags']) else RUSH_ARMY_PRIORITY_FROM
    return (rush_branch(state) and state['now'] >= begins
            and ctx['notes'].get('army_count', 0) < 0.9 * interpolate(rush_floor_table(state), state['now'] + 20))


def warren_progress(obs, share):
    return any(u['build_progress'] >= share for u in units_of(obs['ctx'], 97))


def warren_due(obs, state, drones):
    """H1/H3: against a rush right after the first Queens; otherwise the parent trigger."""
    if early_ling_opening(state):
        # W3: the 150 minerals would be reserved ahead of the Zerglings that must hatch by ~3:10.
        return count_of(obs, state, 105) >= EARLY_LINGS_WANTED or state['now'] >= EARLY_LING_WARREN_LATEST
    if rush_branch(state):
        return count_of(obs, state, QUEEN) >= RUSH_QUEENS_BEFORE_WARREN or state['now'] >= RUSH_WARREN_LATEST
    return drones >= 20 or state['flags']['aggression_at'] is not None or state['now'] >= 170


def hydra_den_due(state, drones):
    """L1: Hydralisk Den once the Lair is ready and 32 drones, enemy air or 6:00 (parent: 36 drones)."""
    return drones >= 32 or state['flags']['air'] or state['now'] >= 360


def lurker_den_due(obs, state, ctx, drones, hold):
    """L1: Lurker Den as soon as the Hydralisk Den is ready (30 drones, no aggression hold)."""
    if count_of(obs, state, LURKER_DEN) or hold or drones < 30:
        return False
    return has_tech(ctx, 91) and has_tech(ctx, 100)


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
    live_bases = [b for b in ctx['resource_bases'] if not b['ready'] or b['ideal'] > 4]
    notes['live_bases'] = len(live_bases)
    # H9: mined-out bases no longer use up the base limit (seeds 06/07: 55 drones on a 2-slot base at 36:00).
    if stall_expansion_due(state, ctx, expand):
        notes['late_expand_reason'] = 'stall_replacement'
        return True
    if resource_towns < 4 or len(live_bases) >= 9 or phase not in ['late_game', 'end_game']:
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


def stall_expansion_due(state, ctx, expand):
    """S2: after a stall, replace bases by remaining minerals instead of waiting until their slots are gone.

    Match 09: four bases ran dry within four minutes while one site at a time was allowed, and none was free later.
    """
    if not after_stall(state) or expand or ctx['notes'].get('home_unfavorable'):
        return False
    building = len([b for b in ctx['bases'] if b['resource'] and not b['ready']])
    return building < STALL_MAX_BUILDING and healthy_bases(state, ctx) < STALL_HEALTHY_BASES


def lair_due(obs, state, ctx, drones, hold):
    """Lair once the Roach Warren is done and 26 drones are counted.

    The parent also required 4 Roaches, which delayed the Lair to 6:31-8:14 while 400-700 gas
    sat in the bank. The Roach requirement is kept only when early aggression was inferred.
    Rush branch (H3): after the first wave, with 6 Roaches and 26 drones.
    """
    if not has_tech(ctx, 97) or count_of(obs, state, 100) or hold or drones < 26:
        return False
    if state['now'] < 210:
        return False
    roaches = count_of(obs, state, 110) + count_of(obs, state, 688)
    if state['flags']['aggression_at'] is not None and roaches < (6 if rush_branch(state) else 4):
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
    if upgrade not in ROACH_WAVE_UPGRADES and roach_wave_hold(state, ctx):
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
    """
    if ctx['notes'].get('home_unfavorable'):
        return True
    if state['now'] >= 540:
        # gen3: from 9:00 only an unfavorable home fight pauses research; remembered enemy
        # strength no longer does (gen2 game 06: +2 missile 19:16 vs the enemy's 3/3 at 17:49).
        return False
    return ctx['notes'].get('threat_need', 0) > 8


def late_upgrade_saving(state, ctx):
    """T1: from 11:00, with a sufficient army, upgrades come before replacement units in every game.

    At 160-190 of 200 supply an upgrade is the only purchase that still adds strength: +1 gives a Hydralisk 10-12% and a
    Roach 12-14% more damage against a Roach with three armor upgrades, for the gas of two to six units.
    """
    return state['now'] >= LATE_UPGRADE_SAVE_AT and \
        ctx['notes'].get('army_count', 0) >= UPGRADE_SAVE_ARMY_SHARE * army_floor(state)


def upgrade_saving_due(state, ctx, upgrade):
    """R4/W4: whether this unaffordable weapon/armor upgrade may reserve minerals and gas this tick."""
    if upgrade not in COMBAT_UPGRADES or ctx['notes'].get('upgrade_saving') or ctx['threat_point']:
        return False
    if stalled(state) or late_upgrade_saving(state, ctx):
        return True
    if not wave_opening(state):
        return False
    if rush_branch(state) or roach_wave_hold(state, ctx):
        # Roaches for the second rush wave and for the 8:40 wave come first (parent order).
        return False
    now = state['now']
    if now < (FIRST_UPGRADE_SAVE_AT if upgrade == COMBAT_UPGRADES[0] else UPGRADE_SAVE_AT):
        return False
    return now >= UPGRADE_SAVE_ALWAYS_AT or \
        ctx['notes'].get('army_count', 0) >= UPGRADE_SAVE_ARMY_SHARE * army_floor(state)


def research_before_morphs(state, ctx):
    """R4/W4/T1: replacement Lurkers and Ravagers no longer take the gas a saved-for upgrade is waiting for."""
    return (wave_opening(state) and state['now'] >= RESEARCH_BEFORE_MORPHS_AT) or stalled(state) \
        or late_upgrade_saving(state, ctx)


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
            if upgrade_saving_due(state, ctx, row[0]):
                # R4: one upgrade at a time holds both resources, so it starts within seconds of income.
                # Minerals stay available for units until half of the gas is there.
                gas_near = ctx['g'] - ctx['reserved_g'] >= UPGRADE_SAVE_GAS_SHARE * cost[1]
                reserve(ctx, 'upgrade_' + str(row[0]), [cost[0] if gas_near else 0, cost[1], 0])
                ctx['notes']['upgrade_saving'] = row[0]
            elif row[0] in [2, 59, 56, 60, 57]:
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
    morph_lurker(obs, state, ctx, out)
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


def lurkers_desired(obs, state, ctx):
    """L2: Lurker count wanted: LURKER_SHARE of army supply (3 each), at least LURKER_MIN once the Den is ready."""
    if not has_tech(ctx, LURKER_DEN) or state['phase'] in ['opening', 'early_game']:
        return 0
    comp = ctx['notes']['composition']
    share = LURKER_SHARE.get(comp, 0.0)
    desired = int(share * max(ctx['notes']['army_supply'], 10) / 3)
    if share > 0:
        desired = max(desired, LURKER_MIN)
    return desired


def lurker_morph_candidates(obs, state, ctx):
    """Healthy Hydralisks with no enemy ground combat unit within LURKER_SAFE_RADIUS, nearest staging first."""
    staging = ctx['notes']['staging']
    r2 = LURKER_SAFE_RADIUS * LURKER_SAFE_RADIUS
    threats = [e for e in obs['enemy_units'] if threat_to_ground(e) and not e['is_flying']]
    ordered = [r['tag'] for r in state['recent'] if r['type'] == LURKER]
    rows = []
    for h in ready_units(ctx, 107):
        if not free(ctx, h) or hp_frac(h) < LURKER_MORPH_HP or h['tag'] in ordered:
            continue
        if state['roles'].get(str(h['tag'])) in SQUAD_ROLES:
            continue
        if any(dist2(e, h) <= r2 for e in threats):
            continue
        rows.append(h)
    rows.sort(key=lambda h: (dist2(h, staging), h['tag']))
    return rows


def morph_lurker(obs, state, ctx, out):
    """L2: morph one Hydralisk per tick into a Lurker while Lurkers (incl. cocoons) are below the desired count.

    Two Hydralisks are kept for anti-air once enemy air was seen. The morph is a train intent
    for 502 (creation ability 2332, 50/100, +1 supply); count_of covers the cocoon (501) and
    the 1.2-s recent ledger, so the same Hydralisk is not ordered twice.
    """
    desired = lurkers_desired(obs, state, ctx)
    ctx['notes']['lurkers_desired'] = desired
    if desired <= 0 or count_of(obs, state, LURKER) >= desired:
        return False
    candidates = lurker_morph_candidates(obs, state, ctx)
    keep = 2 if state['flags']['air'] else 0
    if len(ready_units(ctx, 107)) - 1 < keep or not candidates:
        return False
    if train(obs, state, ctx, out, candidates[0], LURKER, False):
        state['counts']['lurker_morphs'] += 1
        return True
    reserve(ctx, 'lurker_morph', [0, unit_cost(obs, LURKER)[1], 0])
    return False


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
        if rush_branch(state) and count_of(obs, state, 97) and not ctx['threat_point']:
            # H3: minerals wait for the first Roach round (Zerglings die to the Baneling half of the wave).
            return None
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
        if typ == 107:
            # L2: Lurkers (3 supply) are morphed from this bucket's Hydralisks.
            current += count_of(obs, state, LURKER) * 3
        gap = (share * total - current) / share
        if best is None or gap > best_gap:
            best = typ
            best_gap = gap
    if best == 107 and 110 in options and (gas_light_roach_due(obs, state, ctx) or roach_wave_hold(state, ctx)):
        # R3: before the 8:40 wave a Roach adds the same supply for 75/25 instead of 100/50.
        return 110
    return best if best is not None else options[0]


def gas_light_roach_due(obs, state, ctx):
    """R5: while gas is the bottleneck a Roach (75/25) turns banked minerals into army at half a Hydralisk's gas.

    A core of GAS_LIGHT_MIN_CORE supply in Hydralisks and Lurkers comes first (anti-air, splash); near the supply
    cap quality counts again.
    """
    if not wave_opening(state):
        # In 136 recorded attacks from 10:00 the Roach-heaviest quarter traded 1.49:1, the others 2.1-2.5:1.
        return False
    if not gas_starved(state) or state['flags']['heavy_air'] or obs['supply_used'] >= GAS_LIGHT_MAX_SUPPLY:
        return False
    return count_of(obs, state, 107) * 2 + count_of(obs, state, LURKER) * 3 >= GAS_LIGHT_MIN_CORE


def scout_lings_needed(obs, state, ctx):
    lings = count_of(obs, state, 105)
    if not has_tech(ctx, 89):
        return 0
    near_lings = sum(1 for r in state['enemy_units'].values() if r['t'] == 105 and dist2(r, obs['map']['start']) < 2500)
    early_threat = state['now'] < 240 and near_lings >= 1
    if rush_hold(state):
        # H3: no scout pair into the rush; emergency Zerglings come from choose_army_unit when home is attacked.
        if very_early_lings(state['flags']) and lings < EARLY_LINGS_WANTED and not has_tech(ctx, 97):
            # R2: 9-15 Zerglings reach our natural at ~190 s, before the Warren (retained parent response).
            return EARLY_LINGS_WANTED - lings
        return 0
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
    if stalled(state) and not emergency:
        # W4/S4: in the stalemates 300-700 minerals lay idle beside 5-60 gas and 60-130 larvae; what no Hatchery or
        # Queen has reserved pays the strikes, and the Zerglings fight with the army between them.
        if count_of(obs, state, 105) < STALL_DUMP_MAX_LINGS:
            return minerals_free >= STALL_DUMP_MINERALS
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
    recovery = economy_recovery_due(obs, state, ctx, drones, target)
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
            elif (threat_need <= 0 or home_quiet(state, ctx)) and not mirror_army_first(obs, state, drones) \
                    and not (drones >= ROACH_WAVE_DRONES and roach_wave_hold(state, ctx)):
                army_first = balanced_army_turn(state, ctx, drones)
        if drones >= target and unit is not None and unit != 105:
            army_first = True
        if obs['supply_used'] >= 198:
            break
        if army_first:
            if train(obs, state, ctx, out, larva, unit, emergency):
                need -= 2
                ctx['notes']['army_count'] += 2
                ctx['notes']['own_strength'] += 2
                if recovery:
                    state['recovery_turn'] = 0
                continue
            if mineral_dump_ok(obs, state, ctx, unit, emergency) and \
                    train(obs, state, ctx, out, larva, 105, emergency):
                need -= 1
                ctx['notes']['mineral_dump'] = ctx['notes'].get('mineral_dump', 0) + 1
                continue
            if emergency or (need > 6 and not gas_blocked_surplus(obs, ctx, unit)):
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
        if mineral_dump_ok(obs, state, ctx, unit, False) and \
                train(obs, state, ctx, out, larva, 105, False):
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
    research_first = late_upgrade_saving(state, ctx) and len(ready_units(ctx, QUEEN)) >= LATE_UPGRADE_MIN_QUEENS
    if research_first:
        # T1: otherwise every 150 minerals saved for the upgrade would buy another Queen first.
        manage_research(obs, state, ctx, out)
    manage_queens(obs, state, ctx, out)
    execute_structures(obs, state, ctx, out)
    manage_static_defense(obs, state, ctx, out)
    if research_before_morphs(state, ctx):
        if not research_first:
            manage_research(obs, state, ctx, out)
        manage_morphs(obs, state, ctx, out)
    else:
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
    return base['near_threat'] <= max(2.0, 0.9 * base['defense'])


def mineral_choice(ctx, base, loads):
    patches = within(ctx['minerals'], base, 11)
    if not patches:
        return None
    return min(patches, key=lambda p: (loads.get(p['tag'], 0), dist2(p, base), p['tag']))


def manage_evacuation(obs, state, ctx, out):
    for b in ctx['bases']:
        key = str(b['tag'])
        dangerous = b['near_threat'] > max(3.0, 1.2 * b['defense'])
        if dangerous:
            state['evac'][key] = state['now']
        elif key in state['evac'] and state['now'] - state['evac'][key] > 4:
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
    shelter_towns = [b for b in ctx['bases'] if b['ready'] and base_safe(state, ctx, b)]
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
            elif shelter_towns and any(t['tag'] != home['tag'] for t in shelter_towns):
                # H5: no safe base with minerals: wait at a safe town instead of dying in an overrun mineral line
                # (seed 06 at 33:00: 43 drones stayed at the overrun base because every safe base was mined out).
                shelter = nearest([t for t in shelter_towns if t['tag'] != home['tag']], d)
                command(ctx, state, out, d, 'move', point_of(shelter), False)
            elif any(dist2(e, d) <= DRONE_FLEE_RADIUS * DRONE_FLEE_RADIUS for e in ctx['threats'] if attacks_ground(e['unit_type'])):
                # H5: with no safe base only the drones actually next to the enemy stop mining.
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


def queen_guard_post(obs, state, ctx):
    """R6: the staging point while the gathered army there can carry the fight, else None (Queens stay at home)."""
    now = state['now']
    if not wave_opening(state) or rush_branch(state) or not QUEEN_GUARD_FROM <= now < QUEEN_GUARD_UNTIL \
            or state['army_mode'] not in ['gather', 'defend']:
        return None
    post = ctx['notes']['staging']
    army = sum(weight(u) for u in grid_query(ctx['grid'], post, QUEEN_GUARD_RADIUS) if u['unit_type'] in MOBILE)
    reach2 = (QUEEN_GUARD_RADIUS + 6) * (QUEEN_GUARD_RADIUS + 6)
    enemy = sum(weight(e) for e in obs['enemy_units'] if threat_to_ground(e) and dist2(e, post) <= reach2)
    if army < QUEEN_GUARD_MIN_ARMY or army < QUEEN_GUARD_MIN_SHARE * enemy:
        return None
    return post


def queen_guard_fight(obs, state, ctx, out, queen, post):
    """R6: a guarding Queen attacks enemies around the staging point, nearest valuable target in range first."""
    reach2 = QUEEN_GUARD_RADIUS * QUEEN_GUARD_RADIUS
    enemies = [e for e in obs['enemy_units'] if weight(e) > 0 and dist2(e, post) <= reach2 and dist2(e, queen) <= reach2]
    if not enemies:
        return False
    in_range = [e for e in enemies if dist2(e, queen) <= (64 if e['is_flying'] else 36)]
    if in_range:
        pick = min(in_range, key=lambda e: (TARGET_PRIORITY.get(e['unit_type'], 4), e['health'], e['tag']))
        command(ctx, state, out, queen, 'attack', unit_target(pick), False)
    else:
        command(ctx, state, out, queen, 'attack', point_of(nearest(enemies, queen)), False)
    return True


def queen_fight(obs, state, ctx, out, queen, home):
    anchor = home or queen
    leash = RUSH_QUEEN_LEASH if rush_branch(state) else 15
    # H3: in the rush branch the main Queen joins the natural's defence (the two bases are 25 apart).
    sight = leash * leash if rush_branch(state) else 196
    enemies = [e for e in obs['enemy_units'] if weight(e) > 0 and dist2(e, anchor) <= leash * leash and dist2(e, queen) <= sight]
    if not enemies:
        return False
    in_range = [e for e in enemies if dist2(e, queen) <= (64 if e['is_flying'] else 36)]
    if in_range:
        pick = min(in_range, key=lambda e: (TARGET_PRIORITY.get(e['unit_type'], 4), e['health'], e['tag']))
        command(ctx, state, out, queen, 'attack', unit_target(pick), False)
    else:
        command(ctx, state, out, queen, 'attack', point_of(nearest(enemies, queen)), False)
    return True


def queen_creep(obs, state, ctx, out, queen, home, extra, guard):
    if home is None or home['build_progress'] < 1:
        return False
    energy_needed = 25 if extra else 50
    if guard and state['now'] < QUEEN_SAVE_TRANSFUSE_UNTIL:
        # R6: 50 energy stay for a Transfuse in the 8:40-10:00 fight.
        energy_needed = 75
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
    post = queen_guard_post(obs, state, ctx)
    front = front_base(obs, ctx) if post is not None else None
    for queen in ready_units(ctx, QUEEN):
        if not free(ctx, queen):
            continue
        key = str(queen['tag'])
        home = ctx['by_tag'].get(homes.get(key)) if key in homes else None
        extra = home is None
        guard = post is not None and (extra or (front is not None and home['tag'] == front['tag']))
        if queen_transfuse(obs, state, ctx, out, queen):
            continue
        if hp_frac(queen) < 0.3 and any(threat_to_ground(e) and dist2(e, queen) <= 49 for e in obs['enemy_units']):
            refuge = nearest([t for t in ctx['towns'] if t['tag'] != (home['tag'] if home else 0)], queen) or obs['map']['start']
            command(ctx, state, out, queen, 'move', point_of(refuge), True)
            continue
        if guard and queen_guard_fight(obs, state, ctx, out, queen, post):
            ctx['notes']['queens_guarding'] = ctx['notes'].get('queens_guarding', 0) + 1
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
        if queen_creep(obs, state, ctx, out, queen, creep_home, extra, guard):
            continue
        if guard and extra:
            # R6: spare Queens wait just behind the gathered army.
            spot = toward(obs, post, front or post, 4, 2)
            if dist2(queen, spot) > 25:
                command(ctx, state, out, queen, 'move', spot, False)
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
        lings = [l for l in ready_units(ctx, 105) if free(ctx, l) and state['roles'].get(str(l['tag'])) not in SQUAD_ROLES]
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
            if role in SQUAD_ROLES:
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
        if state['army_mode'] == 'attack':
            state['attack_end_at'] = state['now']
        if state['army_mode'] == 'defend':
            # L5: defence batching/brace scalars belong to one defence only.
            state['defend_rally_since'] = None
            state['brace'] = False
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
    if now < FIRST_LAUNCH_HOLD_UNTIL:
        # H6 (extends gen5 Z3 to every branch): meet the opponent's first large push at home or launch
        # with a clearly larger army; counterattacks have their own gate (early_counter_ready).
        base = max(base, FIRST_LAUNCH_SUPPLY)
    return base


def choose_target(obs, state, ctx, center):
    now = state['now']
    structs = [(k, r) for k, r in state['enemy_structs'].items()]
    if state['wing']:
        # T4: the second group clears its own buildings; the main army takes the others first.
        others = [(k, r) for k, r in structs if dist2(r, state['wing']) > WING_CLUSTER_RADIUS * WING_CLUSTER_RADIUS]
        structs = others or structs
    if structs:
        towns = [(k, r) for k, r in structs if r['t'] in TOWNS]
        pool = towns or structs
        if towns and stalled(state):
            key, rec = min(towns, key=lambda kr: (border_cost(obs, state, ctx, kr[1], center), kr[0]))
        else:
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


def spines_near(state, loc):
    r2 = SITE_SPINE_RADIUS * SITE_SPINE_RADIUS
    return len([r for r in state['enemy_structs'].values() if r['t'] == 98 and dist2(r, loc) <= r2])


def own_town_distance(obs, ctx, loc):
    return min([dist(t, loc) for t in ctx['towns_all']] or [dist(obs['map']['start'], loc)])


def border_cost(obs, state, ctx, town, center):
    """S5: in a stall the army first takes townhalls next to our bases: they become our replacement sites."""
    key = None
    for site in ctx['sites']:
        if dist2(site, town) <= 49:
            key = site['key']
    rich = 15 if key and site_minerals(state, key) >= SITE_RICH_MINERALS else 0
    return own_town_distance(obs, ctx, town) + 0.6 * dist(town, center) + 2 * spines_near(state, town) - rich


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
    # L6: from ESTIMATE_GATE_AT (7:00) instead of LATE_GATE_AT; pre-push 48-supply attacks with a
    # low 60-s memory lost 12-20 Roaches each (replay seeds 4-6, 8:17-8:49).
    active = now >= ESTIMATE_GATE_AT or state['counts']['retreats'] >= LATE_GATE_RETREATS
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
    army_away = dist2(center, threat) > 900
    if mode in ['gather', 'retreat'] or not army_away:
        return True
    if ctx['threat_strength'] <= 1.0 * home_def:
        return False
    if ctx['threat_strength'] >= HOME_RECALL_SHARE * own:
        return True
    ctx['notes']['home_recall_skipped'] = True
    return False


def early_counter_ready(now, supply, own, enemy_mem):
    """H6: before FIRST_LAUNCH_HOLD_UNTIL a counterattack must also beat the enemy home guard.

    Seeds 02, 13, 14: 10-11 Roaches launched at ~400-430 s died for 350-800 value at the first enemy base.
    """
    if now >= FIRST_LAUNCH_HOLD_UNTIL:
        return True
    guard = EARLY_COUNTER_HOME_GUARD if now < RUSH_BRANCH_END else LATER_COUNTER_HOME_GUARD
    return supply >= EARLY_COUNTER_SUPPLY and own >= EARLY_COUNTER_RATIO * max(enemy_mem, guard)


def stall_launch_ready(state, near, supply, own, enemy_mem):
    """S5: in a stall a launch that passed the gates also waits for the group and for a fair fight, but never long.

    The last condition counts from the end of the previous attack, so short home alarms cannot restart it forever.
    """
    now = state['now']
    if now - state['attack_end_at'] >= STALL_LAUNCH_LATEST:
        return True
    waited = now - state['mode_at']
    grouped = near >= STALL_GROUPED_SHARE * supply or waited >= STALL_GROUP_SECONDS
    return grouped and (own >= STALL_MIN_RATIO * enemy_mem or waited >= STALL_STRENGTH_SECONDS)


def stale_force_due(state, ctx, supply):
    """L6: a gathering army that stayed home STALE_FORCE_GATHER_SECONDS after STALE_FORCE_AT attacks.

    No enemy memory or scouting is required: targets fall back to remembered structures, then
    unsearched expansion sites. Never during a home threat or within 15 s of a retreat.
    """
    now = state['now']
    if now < STALE_FORCE_AT or ctx['threat_point'] or now - state['last_retreat'] < 15:
        return False
    if supply < STALE_FORCE_SUPPLY:
        return False
    return now - state['mode_at'] >= STALE_FORCE_GATHER_SECONDS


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
    if threat and guard_sufficient(state, ctx):
        # T3: the guard squad answers it; a main army that was already called home goes back to work.
        ctx['notes']['home_guard'] = True
        threat = None
        if mode == 'defend':
            state['launch_supply'] = supply
            state['target'] = None
            enter_mode(state, 'attack', 'finish_continue')
            return
    if threat and mode != 'defend':
        if home_recall_needed(state, ctx, mode, center, own, home_def):
            state['defend_peak'] = ctx['threat_strength']
            enter_mode(state, 'defend', 'home_threat')
            return
    if mode == 'defend':
        state['defend_peak'] = max(state['defend_peak'], ctx['threat_strength'])
        if threat or now - state['threat_last'] < 5:
            return
        if now >= 270 and supply >= 16 and enemy_mem < 0.4 * own and state['defend_peak'] >= 6 \
                and early_counter_ready(now, supply, own, enemy_mem):
            enter_mode(state, 'attack', 'counterattack_after_defense')
            state['launch_supply'] = supply
            state['target'] = None
            return
        enter_mode(state, 'gather', 'threat_cleared')
        return
    if mode == 'gather':
        staging = ctx['notes']['staging']
        threshold = attack_threshold(obs, state)
        banked = obs['supply_used'] >= BANKED_ATTACK_SUPPLY and obs['minerals'] >= BANKED_ATTACK_MINERALS
        maxed = obs['supply_used'] >= 180 or banked
        required = 1.4 if now < state['caution_until'] else 1.2
        gate = late_attack_gate(obs, state, ctx, own, enemy_mem, required)
        ready = (supply >= threshold and own >= required * enemy_mem and gate) or (maxed and supply >= 50)
        if now < 315 and not maxed:
            ready = False
        if now - state['last_retreat'] < 15:
            ready = False
        air_blocked = False
        if state['flags']['air'] and enemy_mem > 0:
            anti_air = sum(weight(u) for u in army if attacks_air(u['unit_type']))
            air_enemy = sum(r['w'] for r in state['enemy_units'].values() if r['fly'] and r['t'] in [108, 114, 499])
            if anti_air < 0.8 * air_enemy:
                ready = False
                air_blocked = True
        if ready:
            near = sum(ARMY_SUPPLY.get(u['unit_type'], 0) for u in within(army, staging, 14))
            if stalled(state):
                grouped = stall_launch_ready(state, near, supply, own, enemy_mem)
            else:
                grouped = near >= 0.6 * supply or now - state['mode_at'] >= 12 or maxed
            if grouped:
                state['launch_supply'] = supply
                state['target'] = None
                enter_mode(state, 'attack', 'threshold_met')
                return
        if not air_blocked and stale_force_due(state, ctx, supply):
            state['launch_supply'] = supply
            state['target'] = None
            state['counts']['forced_attacks'] += 1
            enter_mode(state, 'attack', 'stale_gather_force')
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
            if role in SQUAD_ROLES:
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
        elif e['unit_type'] in ENEMY_DETECTORS_AIR and ctx['notes'].get('own_lurkers'):
            # L6: the Overseer is what lets the AI fight our burrowed Lurkers.
            rank = 2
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


# ----------------------------------------------------------------------------- formation, defence, Lurkers

def own_lurker_count(ctx):
    return len(units_of(ctx, LURKER)) + len(units_of(ctx, LURKER_BURROWED))


def detector_targets(obs, ctx, unit, radius):
    """L6: enemy Overseers within radius while we field Lurkers (they reveal burrowed Lurkers)."""
    if not ctx['notes'].get('own_lurkers') or not attacks_air(unit['unit_type']):
        return []
    r2 = radius * radius
    return [e for e in obs['enemy_units'] if e['unit_type'] in ENEMY_DETECTORS_AIR and dist2(e, unit) <= r2]


def formation_class(unit):
    return 'L' if unit['unit_type'] in LURKER_TYPES else 'A'


def formation_slot(state, unit):
    """L4: stable slot index per unit tag and class; lowest free index; pruned with dead tags."""
    key = str(unit['tag'])
    cls = formation_class(unit)
    record = state['slot_of'].get(key)
    if record is not None and record[0] == cls:
        return record[1]
    used = [value[1] for value in state['slot_of'].values() if value[0] == cls]
    index = len(used)
    for candidate in range(len(used) + 1):
        if candidate not in used:
            index = candidate
            break
    state['slot_of'][key] = [cls, index]
    return index


def formation_point(obs, state, ctx, unit, staging):
    """L4: spread gather position: Lurker arc in front of staging, other units in rows behind it."""
    enemy = enemy_start(obs)
    dx = enemy['x'] - staging['x']
    dy = enemy['y'] - staging['y']
    length = max(0.01, square_root(dx * dx + dy * dy))
    fx = dx / length
    fy = dy / length
    index = formation_slot(state, unit)
    if formation_class(unit) == 'L':
        side = 1 if index % 2 == 1 else -1
        lateral = side * ((index + 1) // 2) * FORMATION_LURKER_SPACING
        ahead = FORMATION_LURKER_AHEAD
    else:
        row = index // FORMATION_COLUMNS
        column = index % FORMATION_COLUMNS
        lateral = (column - (FORMATION_COLUMNS - 1) / 2) * FORMATION_SPACING
        ahead = -(FORMATION_BACK + row * FORMATION_SPACING)
    return pt(obs, staging['x'] + fx * ahead - fy * lateral, staging['y'] + fy * ahead + fx * lateral)


def at_formation_point(state, unit, goal):
    """Arrived: within FORMATION_TOLERANCE, or idle within FORMATION_IDLE_TOLERANCE after being sent to
    this very slot in the last 10 s (an unreachable slot does not cause a command every second)."""
    d2 = dist2(unit, goal)
    if d2 <= FORMATION_TOLERANCE * FORMATION_TOLERANCE:
        return True
    if not unit['is_idle'] or d2 > FORMATION_IDLE_TOLERANCE * FORMATION_IDLE_TOLERANCE:
        return False
    last = state['last_cmd'].get(str(unit['tag']))
    return bool(last) and 'x' in last and same_point(last, goal, 1.5) and state['now'] - last['at'] < 10


def core_town_points(obs, state, ctx):
    """Main and natural townhall positions (fallback: the public start and natural locations)."""
    points = [obs['map']['start']]
    natural = own_natural(obs, state)
    if natural:
        points.append(natural)
    return points


def plan_defense(obs, state, ctx, army):
    """L5: per-tick defence plan in defend mode (batching ring, release, brace).

    Units farther than DEFEND_JOIN_RADIUS from the threat with no enemy near hold on their own
    approach line DEFEND_RALLY_BACK from the threat until DEFEND_BATCH_SUPPLY is staged there,
    the units already at the threat out-weigh it DEFEND_ENGAGED_RATIO:1, or DEFEND_BATCH_WAIT
    seconds pass. A third-base fight with all defenders < BRACE_ENTER_RATIO of the threat braces
    in front of the natural (hysteresis to BRACE_EXIT_RATIO); the main/natural are never braced.
    """
    threat = ctx['threat_point']
    if state['army_mode'] != 'defend' or not threat:
        ctx['notes']['defense'] = None
        return None
    now = state['now']
    defenders = [u for u in army if not u['is_flying']]
    statics = [u for u in grid_query(ctx['grid'], threat, 15) if u['unit_type'] in [QUEEN, 98, 99]]
    static_w = sum(weight(u) for u in statics)
    join2 = DEFEND_JOIN_RADIUS * DEFEND_JOIN_RADIUS
    engaged_w = sum(weight(u) for u in defenders if dist2(u, threat) <= join2) + static_w
    total_w = sum(weight(u) for u in defenders) + static_w
    threat_w = max(0.1, ctx['threat_strength'])
    core = any(dist2(threat, p) <= BRACE_CORE_RADIUS * BRACE_CORE_RADIUS for p in core_town_points(obs, state, ctx))
    brace = state['brace']
    if core:
        brace = False
    elif not brace and total_w < BRACE_ENTER_RATIO * threat_w:
        brace = True
        state['counts']['braces'] += 1
    elif brace and total_w >= BRACE_EXIT_RATIO * threat_w:
        brace = False
    state['brace'] = brace
    natural = own_natural(obs, state) or obs['map']['start']
    brace_point = toward(obs, natural, threat, 6, 0)
    ring_outer = DEFEND_RALLY_BACK + 8
    staged = [u for u in defenders if join2 < dist2(u, threat) <= ring_outer * ring_outer]
    staged_supply = sum(ARMY_SUPPLY.get(u['unit_type'], 0) for u in staged)
    if staged:
        if state['defend_rally_since'] is None:
            state['defend_rally_since'] = now
    else:
        state['defend_rally_since'] = None
    waited = state['defend_rally_since'] is not None and now - state['defend_rally_since'] >= DEFEND_BATCH_WAIT
    release = staged_supply >= DEFEND_BATCH_SUPPLY or engaged_w >= DEFEND_ENGAGED_RATIO * threat_w or waited
    plan = {'threat': threat, 'brace': brace, 'brace_point': brace_point, 'release': release,
            'engaged': round(engaged_w, 1), 'total': round(total_w, 1), 'threat_w': round(threat_w, 1),
            'staged_supply': staged_supply}
    ctx['notes']['defense'] = plan
    return plan


def defense_goal(obs, state, ctx, unit, plan):
    """Where a defender without enemies nearby goes: brace point, threat, or its batching point."""
    if plan is None:
        return ctx['threat_point'] or ctx['notes']['staging']
    if plan['brace']:
        return plan['brace_point']
    threat = plan['threat']
    if plan['release'] or dist2(unit, threat) <= DEFEND_JOIN_RADIUS * DEFEND_JOIN_RADIUS:
        return threat
    return toward(obs, threat, unit, DEFEND_RALLY_BACK, 0)


def lurker_goal(obs, state, ctx, unit, center):
    mode = state['army_mode']
    staging = ctx['notes']['staging']
    role = state['roles'].get(str(unit['tag']))
    if role == 'hunt' and state['hunt'] and state['hunt'].get('site'):
        site = state['hunt']['site']
        return pt(obs, site['x'], site['y'])
    if mode == 'gather':
        return formation_point(obs, state, ctx, unit, staging)
    if mode == 'defend':
        return defense_goal(obs, state, ctx, unit, ctx['notes'].get('defense'))
    if mode == 'retreat':
        return staging
    if role == 'reinforce':
        return ctx['threat_point'] or staging
    return center


def lurker_cast(state, ctx, out, unit, ability, record):
    """Burrow/unburrow once; the same ability is not re-sent within LURKER_RECAST_SECONDS."""
    now = state['now']
    if has_order(unit, ability) or (record['cmd'] == ability and now - record['at'] < LURKER_RECAST_SECONDS):
        hold_unit(ctx, unit, 'lurker_wait')
        return False
    if cast(ctx, out, unit, ability, None):
        record['cmd'] = ability
        record['at'] = now
        if ability == BURROW_LURKER:
            state['counts']['burrows'] += 1
        return True
    return False


def on_claimed_site(state, unit):
    """S3: the unit stands where a Hatchery is being placed (match 09, 24:36: a burrowed Lurker blocked it twice).

    Applied after a stall, and in every game once a placement at that site has failed."""
    r2 = CLAIM_CLEAR_RADIUS * CLAIM_CLEAR_RADIUS
    return any(r['type'] == 86 and r['placement'] == 'exact' and dist2(unit, r['loc']) <= r2
               and (after_stall(state) or r.get('attempt', 0) >= 1) for r in state['builds'].values())


def lurker_actions(obs, state, ctx, out, center):
    """L3: burrow control for every Lurker; claims each Lurker so no other branch moves it."""
    mode = state['army_mode']
    now = state['now']
    lurkers = units_of(ctx, LURKER) + units_of(ctx, LURKER_BURROWED)
    hostile = [e for e in obs['enemy_units'] if not e['is_flying'] and weight(e) > 0]
    structures = [e for e in obs['enemy_units'] if e['is_structure']] if mode == 'attack' else []
    burrow2 = LURKER_BURROW_RANGE * LURKER_BURROW_RANGE
    hold2 = LURKER_HOLD_RANGE * LURKER_HOLD_RANGE
    quiet_range = LURKER_DEFEND_QUIET_RANGE if mode == 'defend' else LURKER_QUIET_RANGE
    quiet2 = quiet_range * quiet_range
    struct2 = LURKER_STRUCTURE_RANGE * LURKER_STRUCTURE_RANGE
    for u in lurkers:
        if not free(ctx, u):
            continue
        key = str(u['tag'])
        record = state['lurk'].get(key)
        if record is None:
            record = {'cmd': None, 'at': -99.0, 'quiet': now - LURKER_QUIET_SECONDS}
            state['lurk'][key] = record
        near_burrow = False
        near_hold = False
        near_quiet = False
        for e in hostile:
            d2 = dist2(e, u)
            if d2 <= quiet2:
                near_quiet = True
                if d2 <= hold2:
                    near_hold = True
                    if d2 <= burrow2:
                        near_burrow = True
                        break
        near_struct = any(dist2(e, u) <= struct2 for e in structures)
        if near_quiet or near_struct:
            record['quiet'] = now
        goal = lurker_goal(obs, state, ctx, u, center)
        blocking = not near_hold and on_claimed_site(state, u)
        if blocking:
            near_struct = False
            near_burrow = False
            goal = toward(obs, u, enemy_start(obs), CLAIM_CLEAR_RADIUS + 3, 0)
        if u['unit_type'] == LURKER_BURROWED:
            leave = mode == 'retreat' or blocking
            if not leave and not near_hold and not near_struct and now - record['quiet'] >= LURKER_QUIET_SECONDS:
                slack = LURKER_DEFEND_SLACK if mode == 'defend' else LURKER_FOLLOW_SLACK
                leave = dist2(u, goal) > slack * slack
            if leave:
                lurker_cast(state, ctx, out, u, UNBURROW_LURKER, record)
            else:
                hold_unit(ctx, u, 'lurker_hold')
            continue
        dig = mode != 'retreat' and (near_burrow or near_struct)
        if not dig and mode == 'gather' and not near_quiet and not blocking:
            dig = at_formation_point(state, u, goal)
        if dig:
            lurker_cast(state, ctx, out, u, BURROW_LURKER, record)
            continue
        if dist2(u, goal) > 4:
            if not command(ctx, state, out, u, 'move', goal, mode == 'retreat'):
                hold_unit(ctx, u, 'lurker_move')
        else:
            hold_unit(ctx, u, 'lurker_idle')


def control_defense(obs, state, ctx, out, army, budget):
    """L5: defend mode: fight what is close, otherwise brace, batch or join the threat."""
    plan = ctx['notes'].get('defense')
    threat = ctx['threat_point'] or ctx['notes']['staging']
    enemies = ctx['threats'] or local_enemies(obs, state, threat, 18)
    for u in army:
        if not free(ctx, u):
            continue
        near = [e for e in enemies if dist2(e, u) <= 144] + detector_targets(obs, ctx, u, 9)
        if near:
            fight_unit(obs, state, ctx, out, u, near, point_of(nearest(near, u)), budget)
            continue
        goal = defense_goal(obs, state, ctx, u, plan)
        if plan is not None and plan['brace'] and dist2(u, goal) <= 16:
            continue
        command(ctx, state, out, u, 'attack', goal, False)


def advance_group(obs, state, ctx, out, units, center, goal, budget):
    """Attack movement of one group: fight what is close, wait for stragglers, else go on to the goal."""
    enemies_near = local_enemies(obs, state, center, 16)
    fighting = [e for e in enemies_near if weight(e) > 0]
    fight_point = centroid(fighting, goal) if fighting else None
    distances = sorted([dist2(u, goal) for u in units if not u['is_flying']])
    median = distances[len(distances) // 2] if distances else 0
    lead = square_root(median)
    for u in units:
        if not free(ctx, u):
            continue
        near = [e for e in obs['enemy_units'] if (weight(e) > 0 or e['is_structure'] or e['unit_type'] in WORKER_TYPES)
                and dist2(e, u) <= 144]
        near += detector_targets(obs, ctx, u, 9)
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


def control_army(obs, state, ctx, out, army, center):
    mode = state['army_mode']
    staging = ctx['notes']['staging']
    budget = {}
    if mode == 'defend':
        control_defense(obs, state, ctx, out, army, budget)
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
            if not free(ctx, u):
                continue
            enemies = [e for e in obs['enemy_units'] if weight(e) > 0 and dist2(e, u) <= 100]
            enemies += detector_targets(obs, ctx, u, 8)
            if enemies:
                fight_unit(obs, state, ctx, out, u, enemies, point_of(nearest(enemies, u)), budget)
                continue
            slot = formation_point(obs, state, ctx, u, staging)
            if not at_formation_point(state, u, slot):
                command(ctx, state, out, u, 'attack', slot, False)
        return
    # attack
    target = update_target(obs, state, ctx, center)
    goal = pt(obs, target['x'], target['y'])
    advance_group(obs, state, ctx, out, main, center, goal, budget)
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
        if index == 1 and state['wing']:
            # T4: the second Overseer gives the second group detection.
            members = [ctx['by_tag'][t] for t in state['wing']['tags'] if t in ctx['by_tag']]
            command(ctx, state, out, o, 'move', toward(obs, army_center(members, state['wing']), home, 3, 0), False)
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
        if supply < 70 or stalled(state):
            # S5: Roaches cost the gas a stalled game lacks; its seven raids lost at least 15 of 42 and freed no base.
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


def enemy_army_center(obs, state):
    """Centre of the enemy army seen in the last 30 s, weighted by strength; None when nothing was seen."""
    rows = [r for r in state['enemy_units'].values() if state['now'] - r['seen'] <= 30 and r['w'] > 1 and r['t'] != QUEEN]
    total = sum(r['w'] for r in rows)
    if total < 8:
        return None
    return {'kind': 'point', 'x': sum(r['x'] * r['w'] for r in rows) / total,
            'y': sum(r['y'] * r['w'] for r in rows) / total}


def strike_pool(ctx, state):
    """S4: healthy Zerglings that may leave the army now; an attacking army keeps the ones it has with it."""
    roles = ['reinforce'] if state['army_mode'] == 'attack' else ['army', 'reinforce']
    return [u for u in ready_units(ctx, 105) if free(ctx, u) and hp_frac(u) >= 0.5
            and state['roles'].get(str(u['tag'])) in roles]


def town_defense(state, town):
    """S4: remembered defence of a townhall against Zerglings: Spine Crawlers, Queens and army units around it."""
    total = 3.0 * spines_near(state, town)
    for r in state['enemy_units'].values():
        if r['w'] > 0 and r['t'] in GROUND_ATTACKERS and r['t'] not in WORKER_TYPES and dist2(r, town) <= 225:
            total += r['w']
    return total


def choose_strike_target(obs, state, ctx, size):
    """The recently seen, weakly defended enemy townhall nearest to our bases; None when every one is too strong."""
    best = None
    best_cost = None
    main_id = state['target'].get('id') if state['target'] and state['army_mode'] == 'attack' else None
    for key, rec in state['enemy_structs'].items():
        if rec['t'] not in TOWNS or key == main_id or state['now'] - rec['seen'] > STRIKE_SEEN_SECONDS:
            continue
        if dist2(rec, enemy_start(obs)) <= 100:
            continue
        defense = town_defense(state, rec)
        if STRIKE_LINGS_PER_DEFENSE * defense > size:
            continue
        cost = (own_town_distance(obs, ctx, rec) + 5 * defense, key)
        if best is None or cost < best_cost:
            best = {'id': key, 'x': rec['x'], 'y': rec['y']}
            best_cost = cost
    return best


def strike_waypoint(obs, state, loc, goal):
    """A point beside the enemy army when the straight way passes it closer than STRIKE_ARMY_CLEARANCE, else None."""
    danger = enemy_army_center(obs, state)
    if not danger:
        return None
    dx = goal['x'] - loc['x']
    dy = goal['y'] - loc['y']
    length2 = max(1.0, dx * dx + dy * dy)
    along = ((danger['x'] - loc['x']) * dx + (danger['y'] - loc['y']) * dy) / length2
    if along <= 0.1 or along >= 0.9:
        return None
    passing = {'x': loc['x'] + along * dx, 'y': loc['y'] + along * dy}
    if dist2(passing, danger) >= STRIKE_ARMY_CLEARANCE * STRIKE_ARMY_CLEARANCE:
        return None
    side = 1 if dx * (danger['y'] - loc['y']) - dy * (danger['x'] - loc['x']) < 0 else -1
    return toward(obs, danger, goal, 0, side * STRIKE_DETOUR)


def start_strike(obs, state, ctx):
    """Form one squad from the gathered Zerglings when a townhall is worth it."""
    pool = strike_pool(ctx, state)
    if len(pool) < STRIKE_SIZE:
        return None
    staging = ctx['notes']['staging']
    pool.sort(key=lambda u: (dist2(u, staging), u['tag']))
    pool = pool[:STRIKE_MAX_SIZE]
    goal = choose_strike_target(obs, state, ctx, len(pool))
    if goal is None:
        return None
    way = strike_waypoint(obs, state, centroid(pool, staging), goal)
    for u in pool:
        state['roles'][str(u['tag'])] = 'strike'
    state['counts']['strikes'] = state['counts'].get('strikes', 0) + 1
    return {'tags': [u['tag'] for u in pool], 'id': goal['id'], 'x': goal['x'], 'y': goal['y'], 'at': state['now'],
            'way': {'x': way['x'], 'y': way['y']} if way else None, 'hold_at': None}


def strike_outmatched(obs, ctx, members, loc):
    """Visible fighting units and Spine Crawlers around the squad are clearly stronger than it."""
    enemies = [e for e in obs['enemy_units'] if threat_to_ground(e) and dist2(e, loc) <= 100]
    strength = sum(weight(e) for e in enemies)
    return strength > 6 and strength > STRIKE_ABORT_RATIO * sum(weight(u) for u in members)


def strike_hit(obs, state, ctx, out, members, goal, town):
    """At the target: Spine Crawlers first, then the townhall itself; a third of the squad hunts close Drones.

    Every order names a unit. An attack-move onto the centre of a Hatchery ended with idle Zerglings (match 09, 23:35).
    """
    close = [e for e in obs['enemy_units'] if not e['is_flying'] and dist2(e, goal) <= 196]
    guards = [e for e in close if e['unit_type'] == 98 and e['build_progress'] >= 1 or threat_to_ground(e) and not e['is_structure']]
    drones = [e for e in close if e['unit_type'] in WORKER_TYPES]
    hunters = len(members) // 3 if drones and (town is None or town['build_progress'] >= 1) else 0
    load = {}
    for index, u in enumerate(sorted(members, key=lambda u: u['tag'])):
        if guards:
            command(ctx, state, out, u, 'attack', unit_target(nearest(guards, u)), False)
            continue
        if index < hunters or town is None:
            options = [d for d in drones if load.get(d['tag'], 0) < STRIKE_LINGS_PER_DRONE]
            pick = nearest(options, u)
            if pick:
                load[pick['tag']] = load.get(pick['tag'], 0) + 1
                command(ctx, state, out, u, 'attack', unit_target(pick), False)
                continue
        if town is not None:
            command(ctx, state, out, u, 'attack', unit_target(town), False)
        else:
            command(ctx, state, out, u, 'attack', goal, False)


def strike_hold(obs, state, ctx, out, squad, members, goal):
    """The townhall is gone: keep rebuilding Drones away beside (not on) the footprint until our Hatchery stands."""
    now = state['now']
    own = any(dist2(t, goal) <= 49 for t in ctx['towns_all'])
    if own or now - squad['hold_at'] > STRIKE_HOLD_SECONDS:
        return False
    post = toward(obs, goal, enemy_start(obs), 7, 0)
    for u in members:
        enemies = [e for e in obs['enemy_units'] if not e['is_flying'] and dist2(e, goal) <= 196
                   and (e['unit_type'] in WORKER_TYPES or threat_to_ground(e))]
        if enemies:
            command(ctx, state, out, u, 'attack', unit_target(nearest(enemies, u)), False)
        elif dist2(u, post) > 16:
            command(ctx, state, out, u, 'move', post, False)
    return True


def advance_strike(obs, state, ctx, out, squad):
    """One tick of the squad: travel, hit, hold. False when it is finished or has to leave."""
    now = state['now']
    members = [ctx['by_tag'][t] for t in squad['tags'] if t in ctx['by_tag'] and free(ctx, ctx['by_tag'][t])]
    if not members:
        return False
    loc = army_center(members, squad)
    goal = pt(obs, squad['x'], squad['y'])
    if strike_outmatched(obs, ctx, members, loc):
        return False
    if squad['hold_at'] is not None:
        return strike_hold(obs, state, ctx, out, squad, members, goal)
    arrived = any(dist2(u, goal) <= STRIKE_ARRIVE_RADIUS * STRIKE_ARRIVE_RADIUS for u in members)
    if squad['id'] not in state['enemy_structs']:
        if not arrived:
            return False
        squad['hold_at'] = now
        return strike_hold(obs, state, ctx, out, squad, members, goal)
    if now - squad['at'] > STRIKE_MAX_SECONDS:
        return False
    if arrived:
        strike_hit(obs, state, ctx, out, members, goal, ctx['enemy_by_tag'].get(int(squad['id'])))
        return True
    if STRIKE_LINGS_PER_DEFENSE * town_defense(state, goal) > 1.5 * len(members):
        # New Spine Crawlers or an army arrived there since the squad left.
        return False
    if squad['way'] and (dist2(loc, squad['way']) <= 100 or now - squad['at'] > 25):
        squad['way'] = None
    point = pt(obs, squad['way']['x'], squad['way']['y']) if squad['way'] else goal
    for u in members:
        command(ctx, state, out, u, 'move', point, False)
    return True


def strike_actions(obs, state, ctx, out):
    """S4: after a stall, spare Zerglings destroy weakly defended townhalls near our side and keep the site free.

    Match 09: run-bys lost 407 Zerglings for 47 Drones in 13 engagements at bases with Spine Crawlers and Queens; new enemy
    Hatcheries stood without defence for about a minute and then gave the opponent the last unmined bases.
    """
    squad = state['strike']
    if squad:
        if advance_strike(obs, state, ctx, out, squad):
            return
        for t in squad['tags']:
            state['roles'][str(t)] = 'reinforce'
        state['strike'] = None
        state['strike_after'] = state['now'] + STRIKE_PAUSE
        return
    if not after_stall(state) or state['now'] < state['strike_after'] or ctx['threat_point']:
        return
    state['strike'] = start_strike(obs, state, ctx)
    if state['strike']:
        advance_strike(obs, state, ctx, out, state['strike'])


def guard_sufficient(state, ctx):
    """T3: the enemy army is broken and the home threat is small enough for a guard squad.

    Units seen near it in the last GUARD_MEMORY_SECONDS count too: a large force that is only partly in sight keeps the
    whole army at home until it is beaten.
    """
    threat = ctx['threat_point']
    if not finishing(state) or not threat:
        return False
    r2 = GUARD_MEMORY_RADIUS * GUARD_MEMORY_RADIUS
    around = sum(r['w'] for r in state['enemy_units'].values() if state['now'] - r['seen'] <= GUARD_MEMORY_SECONDS
                 and r['t'] not in WORKER_TYPES and r['t'] != QUEEN and dist2(r, threat) <= r2)
    return max(ctx['threat_strength'], around) <= GUARD_MAX_SHARE * own_army_strength(ctx)


def release_squad(state, field):
    """Give the members of a squad back to the army (they rejoin as reinforcements) and clear the record."""
    squad = state[field]
    if squad:
        for t in squad['tags']:
            state['roles'][str(t)] = 'reinforce'
        state[field] = None


def guard_actions(obs, state, ctx, out, army):
    """T3: a squad sized to the home threat, taken from the nearest units, while the main army keeps attacking."""
    guard = state['guard']
    if not guard_sufficient(state, ctx):
        # A short gap between two sightings of the same raid keeps the squad together where it stands.
        if guard and (ctx['threat_point'] or not finishing(state)
                      or state['now'] - state['threat_last'] > GUARD_RELEASE_SECONDS):
            release_squad(state, 'guard')
        return
    threat = ctx['threat_point']
    air_only = ctx['threat_air'] >= 0.9 * ctx['threat_strength']
    statics = sum(weight(u) for u in grid_query(ctx['grid'], threat, 12) if u['unit_type'] in [QUEEN, 98, 99]
                  and u['build_progress'] >= 1)
    need = min(GUARD_MAX_WEIGHT_SHARE * own_army_strength(ctx),
               max(GUARD_MIN_WEIGHT, GUARD_FACTOR * ctx['threat_strength'] - statics))
    if guard is None:
        guard = {'tags': []}
    members = [ctx['by_tag'][t] for t in guard['tags'] if t in ctx['by_tag']]
    have = sum(weight(u) for u in members if attacks_air(u['unit_type']) or not air_only)
    if not members or have < GUARD_REFILL_SHARE * need:
        pool = [u for u in army if free(ctx, u) and u['unit_type'] not in LURKER_TYPES and hp_frac(u) >= 0.4
                and (attacks_air(u['unit_type']) if air_only else attacks_ground(u['unit_type']))]
        pool.sort(key=lambda u: (dist2(u, threat), u['tag']))
        for u in pool:
            if have >= need:
                break
            have += weight(u)
            members.append(u)
            state['roles'][str(u['tag'])] = 'guard'
    guard['tags'] = [u['tag'] for u in members]
    state['guard'] = guard if members else None
    budget = {}
    for u in members:
        near = [e for e in ctx['threats'] if dist2(e, u) <= 144]
        if near:
            fight_unit(obs, state, ctx, out, u, near, point_of(nearest(near, u)), budget)
        else:
            command(ctx, state, out, u, 'attack', threat, False)


def choose_wing_target(state, loc):
    """T4: the remembered enemy building (townhalls first) nearest to loc that is not next to the main army's target."""
    main = state['target']
    radius2 = WING_CLUSTER_RADIUS * WING_CLUSTER_RADIUS
    options = [(k, r) for k, r in state['enemy_structs'].items() if not main or dist2(r, main) > radius2]
    towns = [(k, r) for k, r in options if r['t'] in TOWNS]
    if not options:
        return None
    key, rec = min(towns or options, key=lambda kr: (dist2(kr[1], loc), kr[0]))
    return {'id': key, 'x': rec['x'], 'y': rec['y'], 'best': dist2(rec, loc), 'best_at': state['now']}


def start_wing(state, ctx, army):
    """Split the assembled main army in two halves of the same composition when nothing strong is in front of it."""
    main = [u for u in army if state['roles'].get(str(u['tag'])) == 'army' and u['unit_type'] not in LURKER_TYPES]
    center = army_center(main, ctx['notes']['staging'])
    together = [u for u in within(main, center, 16) if free(ctx, u)]
    if sum(ARMY_SUPPLY.get(u['unit_type'], 0) for u in together) \
            < max(WING_ARMY_SUPPLY, WING_ESTIMATE_FACTOR * state['enemy_est']['value']):
        return None
    goal = choose_wing_target(state, center)
    if goal is None:
        return None
    half = sorted(together, key=lambda u: (u['unit_type'], u['tag']))[::2]
    for u in half:
        state['roles'][str(u['tag'])] = 'wing'
    # The collapse rule of the main army compares with its size at launch; half of it just left on purpose.
    state['launch_supply'] = 0.5 * state['launch_supply']
    state['counts']['wings'] = state['counts'].get('wings', 0) + 1
    goal['tags'] = [u['tag'] for u in half]
    goal['rejoin'] = False
    return goal


def enemy_force_seen(state, ctx):
    """T4: enough enemy units in sight or just seen that the groups must not meet them separately."""
    return enemy_army_strength(state, WING_DANGER_SECONDS, 0.3) > WING_DANGER_SHARE * own_army_strength(ctx)


def rejoin_main_army(obs, state, ctx, out, army, wing, members):
    """T4: the second group fights its way to the main army; every unit that arrives is main army again."""
    main = [u for u in army if state['roles'].get(str(u['tag'])) == 'army']
    center = army_center(main, ctx['notes']['staging'])
    budget = {}
    left = []
    for u in members:
        if not main or dist2(u, center) <= WING_REJOIN_RADIUS * WING_REJOIN_RADIUS:
            state['roles'][str(u['tag'])] = 'army' if main else 'reinforce'
            continue
        left.append(u['tag'])
        near = [e for e in obs['enemy_units'] if weight(e) > 0 and dist2(e, u) <= 64]
        if near:
            fight_unit(obs, state, ctx, out, u, near, point_of(nearest(near, u)), budget)
        else:
            command(ctx, state, out, u, 'attack', center, False)
    wing['tags'] = left
    if not left:
        state['wing'] = None
        state['wing_after'] = state['now'] + WING_PAUSE


def next_wing_target(state, wing, loc):
    """Keep the target while the group gets closer or fights there; otherwise take the next one. False without any."""
    now = state['now']
    rec = state['enemy_structs'].get(wing['id'])
    if rec is not None:
        d = dist2(loc, rec)
        if d < wing['best'] - 9 or now - rec['seen'] <= 2 and d <= 400:
            wing['best'] = min(wing['best'], d)
            wing['best_at'] = now
            return True
        if now - wing['best_at'] <= WING_STUCK_SECONDS:
            return True
        if now - rec['seen'] > 30:
            # Same rule as the main army: a building nobody can reach or see is forgotten until it is seen again.
            state['enemy_structs'].pop(wing['id'])
    goal = choose_wing_target(state, loc)
    if goal is None or rec is not None and goal['id'] == wing['id']:
        return False
    wing.update(goal)
    return True


def wing_actions(obs, state, ctx, out, army):
    """T4: while the enemy army is broken a second group clears other bases at the same time."""
    wing = state['wing']
    now = state['now']
    if wing is None:
        if not finishing(state) or state['army_mode'] != 'attack' or now < state['wing_after'] or not state['target'] \
                or enemy_force_seen(state, ctx):
            return
        wing = start_wing(state, ctx, army)
        state['wing'] = wing
        if wing is None:
            return
    members = [ctx['by_tag'][t] for t in wing['tags'] if t in ctx['by_tag']]
    if state['army_mode'] == 'attack' and (wing['rejoin'] or not finishing(state) or enemy_force_seen(state, ctx)):
        wing['rejoin'] = True
        rejoin_main_army(obs, state, ctx, out, army, wing, members)
        return
    if not finishing(state):
        # The main army is at home or retreating: meet it there.
        release_squad(state, 'wing')
        state['wing_after'] = now + WING_PAUSE
        return
    loc = army_center(members, wing)
    ratio = force_ratio(within(members, loc, 14), local_enemies(obs, state, loc, 14))
    weak = sum(ARMY_SUPPLY.get(u['unit_type'], 0) for u in members) < WING_MIN_SUPPLY
    if weak or ratio < WING_BAD_RATIO or not next_wing_target(state, wing, loc):
        release_squad(state, 'wing')
        state['wing_after'] = now + WING_PAUSE
        return
    advance_group(obs, state, ctx, out, members, loc, pt(obs, wing['x'], wing['y']), {})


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
    ctx['notes']['own_lurkers'] = own_lurker_count(ctx)
    army = army_units(ctx, state)
    main = [u for u in army if state['roles'].get(str(u['tag'])) == 'army'] or army
    center = army_center(main, ctx['notes']['staging'])
    update_army_mode(obs, state, ctx, main, center)
    assign_army_roles(obs, state, ctx)
    army = army_units(ctx, state)
    plan_defense(obs, state, ctx, army)
    main = [u for u in army if state['roles'].get(str(u['tag'])) == 'army'] or army
    lurker_actions(obs, state, ctx, out, army_center(main, ctx['notes']['staging']))
    raid_actions(obs, state, ctx, out, army)
    strike_actions(obs, state, ctx, out)
    hunt_actions(obs, state, ctx, out, army)
    guard_actions(obs, state, ctx, out, army_units(ctx, state))
    wing_actions(obs, state, ctx, out, army_units(ctx, state))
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
