"""crossrace-run2-gen5: crossrace-run2-gen4 plus a Hive/Ultralisk late game versus Terran.

Editing parent crossrace-run2-gen4 (round-4 comparison: 14 wins, 4 defeats, 2 time limits; Protoss 7/8,
Zerg 4/4, Terran 3 wins, 2 time limits, 3 defeats). Changes of this candidate (plan.json, marked 'Z5-C<n>' in comments):
- Z5-C1 versus Terran the Infestation Pit (and so the Hive) no longer waits for the end of the pre-wave window.
- Z5-C2 versus Terran an Ultralisk Cavern follows the Hive; Chitinous Plating, then Anabolic Synthesis.
- Z5-C3 versus Terran with the Cavern ready the army composition 'terran_ultra' adds Ultralisks (35% of army supply,
  Roach bucket 20%, Hydralisk/Lurker bucket 45%); a gas-starved Ultralisk larva becomes a Hydralisk or Roach; Ultralisks
  attack-move into the fight (melee cleave) instead of chasing single focus targets.
- Z5-C4 versus Terran a third Evolution Chamber researches melee weapons 1-3 for the Ultralisks.
- Z5-C5 Adaptive Talons (293) is requested only with a Hive (it completed only after the Hive in 32 of 32 games; the
  parent re-sent it every ~3 s from the Lair on).
- Z5-C6 identity; no new state (all additions are derived per tick from observed units and the enemy race).
Protoss and Zerg games keep the parent's rules: every change is gated on enemy_race 'T' or on the Cavern (Terran only).

Docstring of crossrace-run2-gen4: crossrace-run2-gen2 plus hold-for-the-wave doctrine and
low-economy fixes.

Editing parent crossrace-run2-gen2 (10 wins, 4 time limits, 6 defeats in the round-3 comparison).
Changes of this candidate (plan.json, marked 'Z4-C<n>' in comments):
- Z4-C1 versus Terran/Protoss no planned launch before the AI's first big wave is beaten at home (or 13:00);
  only that beaten wave earns the counterattack during the hold (0 of 6 games won whose first big fight was our launch).
- Z4-C2 four spines at the front base while a supply-full army holds with banked minerals.
- Z4-C3 gas thinned from 200 banked (not 400) before 10:00 while fewer than 40 Drones exist.
- Z4-C4 an air-only home threat no longer freezes Drone production; an emergency against it makes Hydralisks only.
- Z4-C5 identity; new state is scalar only (wave_met_at, hold_blocked_at, counts.hold_blocks).

Docstring of crossrace-run2-gen2: crossrace-run2-gen1 plus late army supply, collapse retreat,
air-harass answer.

Editing parent crossrace-run2-gen1 (10 of 20 CheatInsane wins: Terran 3/8 + 1 time limit, Protoss 5/8,
Zerg 2/4 + 1 time limit). Changes of this candidate (plan.json, marked 'Z2-C<n>' in comments):
- Z2-C1 late-game Drone target counts the Drones hidden inside Extractors (late target 70/72 real workers).
- Z2-C2 losing-trade retreat: an attack whose own weight fell >=35% within 10 s while the visible enemy holds withdraws.
- Z2-C3 Queens and gathering Hydralisks shoot air-to-ground harass near our structures; a cancelled tech structure
  is blocked for 30 s and re-placed elsewhere, never under a visible enemy.
- Z2-C4 identity; new state attack_trace (<= 11 samples), tech_block (expired keys removed), tech_shift (one key per type).

Docstring of crossrace-run2-gen1 (editing parent stage3-run1-gen4, 6 of 20 CheatInsane wins).
Changes of that candidate (its plan C1-C8, marked 'C<n>' in comments):
- C1 infer the enemy race from seen types; Zerg-only opening inferences need race Zerg.
- C2 'macro' opening branch versus Terran/Protoss: Drones first under Queen cover, Warren at 30 Drones,
  MACRO_FLOOR army ramp from 5:00, local-only threat need before 5:30.
- C3 Terran/Protoss unit tables (weights, ground/air attack, harmless, priorities, detectors, statics).
- C4 force ratio without the anti-air collapse (uncovered air-to-ground penalty instead of a min()).
- C5 Spores, Overseers and Lair priority against air harass and cloak.
- C6 Disruptor dodge and bile priorities for Terran/Protoss targets.
- C7 counterattack window after a won defence versus Terran/Protoss.
- C8 identity; new state is scalar only.

Parent docstring (stage3-run1-gen4):
Editing parent stage3-run1-gen1 (14 of 16 wins; games 07 and 09 lost in home fights).
- F1-F9 (plan) are the changes S1-S9 of stage3-run1-gen3, which won all 15 games it finished:
  Queens fight and heal; creep tumors are really placed; Drones first, then the army peak at the 8:20-9:45 wave;
  nothing is bought that cannot help in it; Drones join against the first Zergling wave; the army gathers at the
  approached base (comment marks T1-T6); no Corruptors or Spire for a single Brood Lord (SA-S7); late defence goes
  together (SA-S8); extra extractors (SA-S9).
- F10 (new): the six-Roach raid starts only while the main attack has held for a minute. gen3 also sent it from
  the gathering army: ten raids in nine of its fifteen games left at 9:06-10:21, when the AI's big wave is due.

Pure intents only: SUCCESS means a proposal, never engine acceptance. Per-tick indexes and the
spending ledger live in obs['ctx'] (fresh every tick); every tag-keyed state map is pruned against
live units each tick. State beyond the parent: wave_met (boolean), regroup_hub (one base tag, cleared with the
defence) and fallback (one record, expires after 20 s).
Comments that cite L1-L7, Z1-Z6, C1-C8 or zerg-N (and S1-S6 beside parent numbers) describe retained rules.
"""
POLICY_API_VERSION = 1
UNIT_TYPES = [104, 105, 106, 89, 86, 151, 103, 116, 100, 101, 88, 97, 91, 90, 126, 110, 107, 688, 687, 129, 128, 99, 98, 94, 92, 112, 87, 138, 137, 502, 503, 114, 108, 9, 118, 117, 109, 102, 8, 111, 499, 504, 93]

TOWNS = [86, 100, 101]
# C3: enemy townhalls of every race (attack targets, raid targets, enemy-held sites); TOWNS stays Zerg-only for our
# own bases and for the Zerg natural dating.
ENEMY_TOWNS = [86, 100, 101, 18, 36, 132, 134, 130, 59]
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
# Z5-C3: Ultralisk (109, 6 supply) and its Cavern (93); the Ultralisk joins every army list through MOBILE.
ULTRALISK = 109
ULTRA_CAVERN = 93
MOBILE = [105, 110, 688, 107, 112, 114, 502, 503, 109]
ARMY_SUPPLY = {105: 0.5, 110: 2, 688: 3, 107: 2, 112: 2, 114: 4, 502: 3, 503: 3, 109: 6}
WORKER_TYPES = [104, 45, 84, 116]
# C3: Observer (82/1911), Interceptor 85 and Adept shade 801 do not count as combat strength.
HARMLESS = [103, 151, 106, 128, 129, 113, 501, 8, 687, 892, 893, 12, 13, 14, 15, 16, 17, 87, 137, 138, 82, 1911, 85, 801]
# C3: combat weights in Roach-equivalents (Zerg entries are the parent's). Terran/Protoss values follow cost and
# combat role (calibration): parent treated every non-Zerg type as 2.0 (Marine = Roach = Archon = Battlecruiser).
WEIGHTS = {105: 0.55, 9: 0.9, 110: 2.0, 118: 2.0, 688: 3.0, 107: 2.3, 117: 2.3, 126: 2.2, 108: 2.4,
           112: 2.0, 114: 5.0, 109: 6.5, 111: 3.0, 127: 3.0, 502: 4.5, 503: 4.5, 494: 2.5, 493: 2.5,
           499: 3.0, 98: 3.0, 99: 1.5, 289: 0.3, 489: 1.0, 104: 0.2, 45: 0.2, 84: 0.2,
           48: 1.0, 51: 2.0, 49: 1.0, 50: 2.5, 53: 1.2, 484: 1.5, 498: 1.5, 500: 1.5, 33: 3.0, 32: 4.0,
           692: 2.5, 52: 6.0, 691: 6.0, 35: 2.0, 34: 1.5, 54: 1.0, 689: 2.5, 734: 3.5, 55: 2.5, 56: 1.5,
           57: 8.0, 73: 1.8, 311: 1.6, 74: 2.0, 77: 1.2, 75: 3.0, 76: 3.0, 141: 5.0, 83: 4.0, 4: 5.0,
           694: 3.5, 733: 2.0, 78: 2.0, 80: 3.0, 495: 2.5, 496: 4.0, 79: 7.0, 10: 8.0, 81: 0.5, 136: 0.5,
           66: 3.0, 24: 3.0, 130: 6.0, 23: 1.0, 1910: 1.0}
# C3: enemy structures that fight (weight() returns 0 for other structures).
STATIC_DEFENSE = [98, 99, 66, 24, 130, 23, 1910]
TERRAN_GROUND_ATTACKERS = [45, 48, 51, 49, 50, 53, 484, 498, 500, 33, 32, 692, 52, 691, 34, 734, 55, 57, 24, 130]
PROTOSS_GROUND_ATTACKERS = [84, 73, 311, 74, 77, 75, 76, 141, 83, 4, 694, 733, 80, 495, 496, 79, 10, 66]
# C3: parent Zerg list plus TERRAN_GROUND_ATTACKERS and PROTOSS_GROUND_ATTACKERS (literal: globals must be literals).
GROUND_ATTACKERS = [105, 9, 110, 118, 688, 107, 117, 126, 108, 114, 109, 111, 127, 502, 503, 494, 493, 499, 98, 289,
                    489, 104, 45, 84, 48, 51, 49, 50, 53, 484, 498, 500, 33, 32, 692, 52, 691, 34, 734, 55, 57, 24,
                    130, 73, 311, 74, 77, 75, 76, 141, 83, 4, 694, 733, 80, 495, 496, 79, 10, 66]
AIR_ATTACKERS = [107, 117, 126, 108, 112, 111, 127, 499, 99,
                 48, 50, 498, 500, 692, 52, 691, 35, 689, 57, 23, 24,
                 74, 77, 75, 141, 78, 80, 496, 79, 10, 66]
ZERG_KNOWN = [105, 9, 110, 118, 688, 107, 117, 126, 108, 112, 114, 109, 111, 127, 502, 503, 494, 493,
              499, 98, 99, 289, 489, 104, 103, 151, 106, 128, 129, 113, 501, 8, 687, 892, 893, 87, 137, 138]
# C1: race evidence. Units and structures only one race can own (ids.json UnitTypeId).
TERRAN_TYPES = [18, 19, 20, 21, 22, 23, 24, 25, 26, 27, 28, 29, 30, 32, 33, 34, 35, 36, 37, 38, 39, 40, 41, 42,
                43, 44, 45, 46, 47, 48, 49, 50, 51, 52, 53, 54, 55, 56, 57, 130, 132, 134, 484, 498, 500, 689,
                691, 692, 734, 5, 6]
PROTOSS_TYPES = [4, 10, 59, 60, 61, 62, 63, 64, 65, 66, 67, 68, 69, 70, 71, 72, 73, 74, 75, 76, 77, 78, 79, 80,
                 81, 82, 83, 84, 133, 136, 141, 311, 488, 495, 496, 694, 733, 801, 894, 1910, 1911]
ZERG_TYPES = [104, 105, 106, 86, 88, 89, 90, 91, 92, 93, 94, 96, 97, 98, 99, 100, 101, 102, 126, 110, 9, 108,
              107, 688, 111, 112, 114, 109, 129, 502, 503, 504, 499, 494, 128, 893, 113, 687, 118, 117, 119]
# C3: every type with explicit tables; attacks_ground() defaults to True only for types outside this list.
# (literal union of ZERG_KNOWN, TERRAN_TYPES, PROTOSS_TYPES and 85, 31, 1913, 58)
KNOWN_TYPES = [105, 9, 110, 118, 688, 107, 117, 126, 108, 112, 114, 109, 111, 127, 502, 503, 494, 493, 499, 98, 99,
               289, 489, 104, 103, 151, 106, 128, 129, 113, 501, 8, 687, 892, 893, 87, 137, 138, 18, 19, 20, 21, 22,
               23, 24, 25, 26, 27, 28, 29, 30, 32, 33, 34, 35, 36, 37, 38, 39, 40, 41, 42, 43, 44, 45, 46, 47, 48,
               49, 50, 51, 52, 53, 54, 55, 56, 57, 130, 132, 134, 484, 498, 500, 689, 691, 692, 734, 5, 6, 4, 10, 59,
               60, 61, 62, 63, 64, 65, 66, 67, 68, 69, 70, 71, 72, 73, 74, 75, 76, 77, 78, 79, 80, 81, 82, 83, 84,
               133, 136, 141, 311, 488, 495, 496, 694, 733, 801, 894, 1910, 1911, 85, 31, 1913, 58]
# C4/C5: flying units that attack ground (they need anti-air; Medivac, Viking fighter, Phoenix, Raven,
# Observer and Warp Prism do not threaten a ground army by themselves).
A2G_AIR = [108, 114, 499, 55, 57, 734, 80, 79, 496, 495, 10]
# C5: the 'air' flag (Hydralisk Den due, extra Queen, two Hydralisks kept): the parent's Zerg list [108, 114, 92, 102]
# plus Terran/Protoss air-to-ground units and air tech (Stargate 67, Fleet Beacon 64, Fusion Core 30). Vipers stay out
# of it as in the parent, so the Zerg game is unchanged.
AIR_FLAG_TYPES = [108, 114, 92, 102, 55, 57, 734, 689, 80, 79, 496, 495, 10, 67, 64, 30]
# C5: air units that harass mineral lines; Spores answer them (Terran/Protoss games; Zerg keeps the parent rule).
SPORE_AIR = [55, 57, 734, 689, 80, 79, 496, 495, 10, 108, 114]
# C5: cloak known -> two Overseers and the Lair first; mineral-line harass by cloaked units -> Spores as well.
# Burrowed Widow Mines and Ghosts fight with the army (Overseers), so they do not buy Spores.
CLOAK_TYPES = [76, 55, 500, 69, 50]
CLOAK_HARASS_TYPES = [76, 69, 55]
RANGES = {110: 4.0, 688: 6.0, 107: 5.0, 126: 5.0, 112: 6.0, 105: 0.5, 114: 10.0, 502: 8.0, 503: 8.0, 109: 1.0}
DAMAGE = {110: 16, 688: 16, 107: 12, 126: 8, 112: 14, 105: 5, 114: 20, 502: 20, 503: 20, 109: 35}
# L6: enemy detectors that reveal our burrowed Lurkers (Overseer and its siege form).
# C3: Observers (and siege form) and Ravens detect too.
ENEMY_DETECTORS_AIR = [129, 1912, 82, 1911, 56]
# C3: Terran/Protoss priorities (lower first): casters, siege and air-to-ground units before the rest.
TARGET_PRIORITY = {9: 0, 503: 1, 502: 1, 111: 1, 127: 1, 499: 1, 688: 2, 107: 2, 108: 2, 114: 2,
                   494: 2, 126: 3, 110: 3, 109: 3, 105: 4, 98: 5, 99: 6, 289: 7, 489: 7,
                   75: 1, 50: 1, 32: 1, 694: 1, 734: 1, 55: 1, 498: 1, 500: 1,
                   33: 2, 4: 2, 56: 2, 54: 2, 77: 2, 495: 2, 80: 2, 57: 2, 81: 2, 136: 2, 83: 2,
                   48: 3, 51: 3, 74: 3, 692: 3, 141: 3, 79: 3, 496: 3, 78: 3, 35: 3, 689: 3, 49: 3, 10: 3,
                   73: 4, 311: 4, 52: 4, 691: 4, 53: 4, 484: 4, 34: 4,
                   66: 5, 24: 5, 130: 5, 1910: 6, 23: 7}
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
            # Z5-C5: Adaptive Talons needs the Hive (completed only after it in 32 of 32 recorded games; parent: Lair).
            # Seismic Spines (Lurker range, 127) first: with both rows Hive-gated the first idle Lurker Den takes it.
            [127, [504], 3710, 150, 150, 0, 101, 50],
            [293, [504], 3709, 150, 150, 0, 101, 40],
            # Z5-C2: Ultralisk Cavern research (Chitinous Plating 265 -> upgrade 4, then Anabolic Synthesis 263 -> 88).
            [4, [93], 265, 150, 150, 0, 93, 0],
            [88, [93], 263, 150, 150, 4, 93, 0],
            # Z5-C4: melee weapons for the Ultralisks (abilities 1186-1188 -> upgrades 53-55); the Cavern gates them, so
            # only the Terran game researches them, on whichever Evolution Chamber is idle after missile/carapace.
            [53, [90], 1186, 100, 100, 0, 93, 0],
            [54, [90], 1187, 150, 150, 53, 93, 0],
            [55, [90], 1188, 200, 200, 54, 93, 0]]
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
# S2: game time up to which an inferred early attack (re)selects the rush branch, also from 'greedy'.
# Observed: pool-first Zergling groups 2:40-2:55, two-base Roach builds 3:15; macro builds showed at
# most 2 Zerglings before 3:05 and their first Roach at 3:45 or later.
RUSH_CUTOFF = 222
RUSH_LINGS = 4
RUSH_LING_UNTIL = 185
RUSH_ROACH_UNTIL = 218
# S2: until this time Queens of a rush game stand at the natural front.
RUSH_QUEEN_GUARD_UNTIL = 440
# S3: second extractor of a rush game: Roaches, Lair and Glial need it once the first wave is met.
RUSH_SECOND_GAS_AT = 240
RUSH_SECOND_GAS_DRONES = 21
# S2: a rush game takes its third base when two bases approach saturation (other openings: 24 Drones).
RUSH_THIRD_DRONES = 32
# S2: before this time a rush game fills its army floor before any further Drone.
RUSH_FIRST_WAVE_UNTIL = 270
# The mirror branch ends when a push at or after this time is resolved.
MIRROR_PUSH_RESOLVE_AFTER = 480
# S2: the rush floor and overlord margins apply until here.
RUSH_BRANCH_END = 600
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
                'ultra': {110: 0.35, 107: 0.65, 112: 0.0},
                # Z5-C3 (calibration): versus Terran once the Ultralisk Cavern is ready. Roaches were the largest army
                # loss against Marauders/Siege Tanks (army-only value killed/lost 0.57-0.91 in every fight location
                # versus Terran, 40 games); Ultralisks take the frontline share, the 110 bucket keeps mostly Ravagers
                # (biles on sieged Tanks), Hydralisks keep anti-air (Medivacs, Liberators, Vikings, Battlecruisers) and
                # the Lurkers stay against bio.
                'terran_ultra': {110: 0.20, 107: 0.45, 112: 0.0, 109: 0.35}}
RAVAGER_SHARE = {'early': 0.16, 'mid': 0.20, 'late': 0.13, 'air': 0.10, 'swarm': 0.15, 'ultra': 0.20,
                 'terran_ultra': 0.10}
# L2: Lurker share of total army supply by composition key (calibration values).
LURKER_SHARE = {'early': 0.0, 'mid': 0.30, 'late': 0.30, 'air': 0.10, 'swarm': 0.40, 'ultra': 0.20,
                'terran_ultra': 0.25}
# Z5-C1 (calibration): versus Terran the Infestation Pit is requested from the pre-wave window on with this many Drones
# (parent: after the window, 55 Drones), so the Hive finishes ~10:00 instead of 11:16-12:25 (parent Terran games).
TERRAN_PIT_FROM = 455
TERRAN_PIT_DRONES = 50
# Z5-C4 (calibration): third Evolution Chamber for melee weapons once the Cavern is counted.
TERRAN_EVO3_DRONES = 60
# Z5-C3: an Ultralisk attack-moving to within this of its new goal (or attacking a unit) keeps its order.
ULTRA_RETARGET = 4.0
# Z5-C3 (calibration): below this hatched army supply a gas-short Ultralisk larva is substituted (Hydralisk/Roach).
ULTRA_WAIT_ARMY_SUPPLY = 60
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
STALE_FORCE_AT = 780
STALE_FORCE_GATHER_SECONDS = 150
STALE_FORCE_SUPPLY = 70
STALE_FORCE_REGROUP_SECONDS = 12
# S6: army supply needed to launch. The parent's 48-supply launches at 8:22-8:54 lost 325-1050
# value against 75-375 in 7 of 8 macro games, and its 6:27-6:44 counterattacks with 10-15 Roaches
# failed in 4 of 5 rush games; fights at home before 14:00 cost 0.57 of the enemy's losses.
LAUNCH_EARLIEST = 540
LAUNCH_SUPPLY = 84
COUNTERATTACK_SUPPLY = 60
# S1: insurance army supply by game time. Macro opponents never attacked before 8:39 (8 of 8 games).
# T3: lower until 7:30 (parent 14/24/40 at 5:30/6:30/7:30), higher from 8:20: the same wave meets more Drones' income.
ARMY_FLOOR = [[0, 0], [195, 0], [230, 4], [270, 8], [330, 11], [420, 18], [450, 26], [480, 42], [520, 64], [560, 80],
              [900, 92]]
# S2: pool-first opponents attacked at 3:50-4:35, 6:10-6:36 and 7:12-7:55.
RUSH_FLOOR = [[0, 0], [175, 0], [190, 8], [220, 14], [270, 18], [330, 22], [375, 28], [430, 32], [470, 44],
              [520, 62], [560, 76], [900, 92]]
# S4: share of larva minerals spent on army while Drones are below target.
SHARE_THREAT = 0.65
SHARE_THREAT_LOW_ECONOMY = 0.6
SHARE_FLOOR = 0.6
SHARE_FLOOR_LATE = 0.65
SHARE_RECOVERY = 0.4
SHARE_LOW_ECONOMY_DRONES = 30
SHARE_MEMORY = 0.9
# T1: parent 510; the extra Queen must exist (and hold a Transfuse) when the wave arrives.
QUEEN_SECOND_SPARE_AT = 430
# S4: an enemy army this strong, seen this recently and this close to a base, is an incoming attack.
INCOMING_WEIGHT = 6
INCOMING_SECONDS = 8
INCOMING_RADIUS = 48
# T3/T4: the AI's first big wave reached our bases at 8:30-9:45 in 15 of 16 games. From PRE_WAVE_FROM until
# it is beaten (wave_met) or PRE_WAVE_UNTIL, larvae make army and nothing is bought that cannot fight in it.
PRE_WAVE_FROM = 455
PRE_WAVE_UNTIL = 630
SHARE_PRE_WAVE = 0.85
# T3: Drones beyond this do not pay back before the wave arrives, and 60 would start the late-game rules.
PRE_WAVE_DRONES = 58
# T3: before the wave, minerals that larvae and gas cannot use become Queens (no gas, no larva) and Zerglings.
SURPLUS_QUEEN_MINERALS = 350
SURPLUS_DUMP_MINERALS = 400
WAVE_PEAK = 20
WAVE_EARLIEST = 480
# T4: before this time only a supply-180 army launches; a counterattack needs full launch strength.
FULL_LAUNCH_AT = 690
# T4: no fourth base from here on until the wave is beaten (it would be half built when the wave arrives).
FOURTH_BASE_HOLD_FROM = 300
# T4: upgrades that finish too late for the wave: +2 missile, +2 carapace, Overlord speed.
WAVE_DEFERRED_UPGRADES = [60, 57, 62]
# T1: Queens of every game stand at the front base from QUEEN_POST_FROM (rush games: from the start).
QUEEN_POST_FROM = 400
QUEEN_POST_UNTIL = 1080
# The guarded base is the one nearest the enemy among those this close to our start.
QUEEN_POST_HOME_RADIUS = 60
QUEEN_POST_SPACING = 2.4
QUEEN_POST_TOLERANCE = 5
# T1: a Queen leaves her post for a threat this strong and this close to it if the army is there too.
QUEEN_SUPPORT_THREAT = 4
QUEEN_SUPPORT_RADIUS = 24
QUEEN_SUPPORT_SHARE = 0.35
# T1: energy kept for Transfuse (50 each) before injects and tumors.
QUEEN_RESERVE = 50
QUEEN_RESERVE_PRE_WAVE = 75
# T1: injects are only useful while fewer larvae than this are idle.
INJECT_IDLE_LARVAE = 12
INJECT_POST_LARVAE = 8
INJECT_EMERGENCY_LARVAE = 3
# T1: a posted Queen walks back to inject her own base up to this far away, but not when the wave is due.
INJECT_WALK = 45
INJECT_WALK_UNTIL = 510
TRANSFUSE_HP = 0.5
# T5: relative fighting value in Zerglings: one Roach or Queen 2.1, one Drone 0.73 (root of hp x dps).
PULL_UNTIL = 480
PULL_RADIUS = 14
PULL_REACH = 34
PULL_DRONE_VALUE = 0.73
PULL_FIGHTER_VALUE = 2.1
PULL_MARGIN = 1.25
PULL_HOPELESS = 0.9
# T5: seconds before the Warren finishes from which a rush game saves minerals for its first Roaches.
WARREN_BUILD_SECONDS = 39
WARREN_SAVE_SECONDS = 14
# SA-S7: Hydralisks and Queens shoot Brood Lords; the AI never had more than three alive in 32 recorded games.
BROOD_CORRUPTOR_MIN = 4
CORRUPTOR_MAX = 8
BROOD_AIR_COMPOSITION = 2
# SA-S8: defence of a base other than main and natural from this time on.
REGROUP_FROM = 840
REGROUP_MIN_THREAT = 12
REGROUP_ENTER_RATIO = 0.8
REGROUP_EXIT_RATIO = 1.0
# At this supply waiting adds nothing, so a smaller advantage is enough to go.
REGROUP_FULL_SUPPLY = 188
REGROUP_FULL_RATIO = 0.7
REGROUP_GROUP_RADIUS = 15
REGROUP_HUB_DISTANCE = 22
REGROUP_THREAT_RADIUS = 28
REGROUP_THREAT_MEMORY = 12
# While the army is away from the threat its enemies are in fog: remember them longer before going back.
REGROUP_THREAT_MEMORY_AWAY = 30
REGROUP_SIGHT = 8
# The gathering point stays at the regroup base this long after the outlying base was given up.
REGROUP_STAGING_SECONDS = 20
# Hatched army supply for a launch at full supply, and how long the army waits for its eggs at most.
MAXED_LAUNCH_SUPPLY = 72
MAXED_LAUNCH_MINIMUM = 50
MAXED_WAIT_SECONDS = 25
# A unit of the regrouping army leaves a fight that is worse than this around it.
REGROUP_LEAVE_RATIO = 0.75
# SA-S9: two more extractors when minerals wait for gas (avg. 290-460 minerals, 65-125 gas in the long games).
EXTRA_GAS_FROM = 780
EXTRA_GAS_TARGET = 12
EXTRA_GAS_BASES = 6
EXTRA_GAS_DRONES = 66
EXTRA_GAS_MINERALS = 350
EXTRA_GAS_VESPENE = 150
# F10: seconds the main attack must have lasted before a raid leaves. Before 18:00 in 31 recorded games, raids that
# left 5-60 s after a launch lost 2.6 per value killed, raids from a gathering or defending army 1.4 (3.6 before
# 10:30 in gen3), raids later than 60 s into an attack 0.60: the main army then holds the enemy army.
RAID_ATTACK_SECONDS = 60
# T6: gather at the approached base if it is this much nearer to the enemy force than the front base.
APPROACH_MARGIN = 10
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
# C2 (calibration): 'macro' branch versus Terran/Protoss. In 16 recorded games their first real attack came at
# 7:05-10:08; the parent's Roaches of minutes 3-5 idled until then while Drones stayed at 20-24 at 4:00.
MACRO_FLOOR = [[0, 0], [300, 0], [330, 4], [390, 14], [450, 34], [480, 48], [520, 64], [560, 80], [900, 92]]
MACRO_BRANCH_END = 600
MACRO_DECIDE_AT = 180
MACRO_THIRD_DRONES = 21
MACRO_THIRD_AT = 140
MACRO_WARREN_DRONES = 30
MACRO_WARREN_AT = 240
MACRO_QUEEN_EXTRA_AT = 240
MACRO_WAVE_DRONES = 66
MACRO_DRONES = {'early_two': 36, 'early_three': 50, 'mid_two': 52, 'mid_three': 66}
# C2: before this time the macro threat need counts only enemies near our townhalls, seen this recently.
MACRO_LOCAL_THREAT_UNTIL = 330
MACRO_LOCAL_THREAT_SECONDS = 20
MACRO_LOCAL_THREAT_RADIUS = 48
# C2: larva share of a floor-only army need in the macro branch until this time.
MACRO_FLOOR_SHARE = 0.4
MACRO_FLOOR_SHARE_UNTIL = 390
# C5 (calibration): Spores answer air-to-ground units seen this recently; two per base for this many units.
SPORE_AIR_MEMORY = 90
SPORE_HARASS_RADIUS = 40
SPORE_HEAVY_AIR = 6
HEAVY_AIR_UNITS = 6
CLOAK_OVERSEERS = 2
CLOAK_LAIR_DRONES = 20
# C6: Disruptor purification nova (unit 733) dodge distance.
DISRUPTOR_DODGE = 4.5
# C6: Corrosive Bile second rank (parent: burrowed Lurker and Swarm Hosts).
BILE_PRIORITY = [503, 494, 493, 32, 734, 694, 75, 52, 691]
# C6: enemy units that cannot be attacked (Purification Nova ball).
UNTARGETABLE = [733]
# C7 (calibration): counterattack window after a won home defence versus Terran/Protoss.
COUNTER_WINDOW_SECONDS = 45
COUNTER_WINDOW_SHARE = 0.5
# Z2-C1 (calibration): late-game Drone target in real workers (visible Drones + Drones hidden inside Extractors).
# Parent 70/75 counted only visible Drones; replay workers were 82-85 from 15:00 in seven long games (trace 07, 900 s:
# 76 visible, 10 working Extractors, 85 workers in the replay).
LATE_DRONES = 70
LATE_DRONES_FIVE_BASES = 72
HIDDEN_GAS_MIN_ASSIGNED = 2
# The correction starts here; before it the parent's late target (70/75 visible) keeps the first-wave economy.
LATE_DRONE_CORRECTION_AT = 720
# Z2-C2 (calibration): losing-trade retreat. Samples of own/enemy weight near the attacking army, one per second, for
# TRADE_WINDOW seconds; retreat when own weight fell by TRADE_OWN_LOSS of the window maximum while the visible enemy
# keeps TRADE_ENEMY_SHARE of our weight and lost at most TRADE_ENEMY_LOSS_FACTOR times our loss fraction.
# Offline on parent traces: fires at 657 s in game 10 and 663/668 s in game 07, never in wins 08, 11, 12, 18.
TRADE_WINDOW = 10
TRADE_MIN_SPAN = 4
TRADE_SAMPLE_SECONDS = 1.0
TRADE_ENEMY_RADIUS = 20
TRADE_OWN_LOSS = 0.35
TRADE_ENEMY_SHARE = 0.75
TRADE_ENEMY_LOSS_FACTOR = 0.3
# Z2-C3 (calibration): air-to-ground harassers within this range of an own structure are hunted by Queens within
# QUEEN_AIR_REACH and by up to HYDRA_AIR_HUNTERS gathering Hydralisks within HYDRA_AIR_REACH (game 02: four Banshees
# 17-20 from the main Hatchery were outside the Queens' 15 anchor radius).
AIR_HARASS_STRUCTURE_RADIUS = 12
QUEEN_AIR_REACH = 26
QUEEN_AIR_SHOOT = 9
HYDRA_AIR_HUNTERS = 6
HYDRA_AIR_REACH = 40
HYDRA_AIR_SHOOT = 7
# Z2-C3: a cancelled unfinished structure type is not requested again for this long (game 02: 12 Lurker Dens placed and
# cancelled at one spot within 24 s under Banshee fire), and no Drone walks to a spot with a visible enemy this close.
TECH_REBUILD_BLOCK = 30
TECH_DANGER_RADIUS = 9
# Z4-C1 (calibration): versus Terran/Protoss (or a race not yet seen) the army makes no planned launch (threshold,
# maxed, banked, stale) before the AI's first big wave has been beaten at home (wave_met), until this game time.
# Parent and gen3 games whose first big fight was our launch into the AI (03-2, 07-2, 10-2, 15-2, 00-3, 10-3; launched
# 10:34-10:53 by the 'maxed' rule after PRE_WAVE_UNTIL) won 0 of 6 (2 time limits); every parent win met the AI's
# wave on our side first (7:40-9:58) and won the counterattack. 13:00 bounds the wait (STALE_FORCE_AT).
HOLD_FOR_WAVE_UNTIL = 780
# Z4-C2 (calibration): spines at the front base (where the holding army stands) while the maxed army holds; banked
# minerals during the hold were 1250-3300 in games 10-2/15-2 (9:44-10:34).
HOLD_FRONT_SPINES = 4
HOLD_SPINE_SUPPLY = 180
HOLD_SPINE_MINERALS = 400
# Z4-C3 (calibration): gas band while the economy is behind before 10:00 (Lair counted, fewer than 40 Drones).
# Games 01-2 (5:25-5:50: 10-120 minerals, 330-371 gas, 24-31 Drones) and 02-2 (5:00-7:00: 30-270 minerals,
# 300-485 gas, 29-33 Drones) stayed under the [400, 200] band that thins gas workers.
LOW_ECONOMY_GAS_DRONES = 40
LOW_ECONOMY_GAS_UNTIL = 600
LOW_ECONOMY_GAS_BAND = [200, 100]
# Z4-C4: a home threat whose weight is at least this share flying is air-only (Roaches/Zerglings cannot hit it).
AIR_ONLY_SHARE = 0.8


# ----------------------------------------------------------------------------- utilities

def initial_state():
    return {'now': 0, 'phase': 'opening', 'roles': {}, 'builds': {}, 'build_fail': {}, 'site_block': {},
            'recent': [], 'recent_research': {}, 'enemy_structs': {}, 'enemy_units': {}, 'seen_types': {},
            'flags': {'late_natural': False, 'aggression_at': None, 'natural_seen_at': None, 'air': False,
                      'heavy_air': False, 'brood': False, 'lurker': False, 'ultra': False, 'swarm': False,
                      'mutas': 0, 'broods': 0, 'enemy_nat_start': None, 'hatch_first': False,
                      'pressure_at': None, 'air_harass_at': None, 'air_units': 0, 'cloak': False,
                      'cloak_harass': False},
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
            'opening_branch': 'undecided', 'mirror_push_seen': False,
            'spend_army': 0.0, 'spend_drone': 0.0, 'attack_end': 0, 'wave_met': False,
            'slot_of': {}, 'lurk': {}, 'defend_rally_since': None, 'brace': False, 'regroup_hub': None, 'fallback': None, 'staging_last': None,
            'enemy_race': None, 'counter_until': None,
            'attack_trace': [], 'tech_block': {}, 'tech_shift': {},
            'wave_met_at': None, 'hold_blocked_at': None, 'wave_peak': 0,
            'counts': {'attacks': 0, 'retreats': 0, 'defends': 0, 'builds_failed': 0, 'expansions': 0,
                       'braces': 0, 'regroups': 0, 'forced_attacks': 0, 'lurker_morphs': 0, 'burrows': 0,
                       'bleed_retreats': 0, 'tech_cancels': 0, 'air_hunts': 0, 'hold_blocks': 0}}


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
    if u['is_structure'] and t not in STATIC_DEFENSE:
        return 0
    base = WEIGHTS.get(t, 2.0 if t not in KNOWN_TYPES else 0)
    return base * max(0.3, hp_frac(u))


def attacks_ground(t):
    return t in GROUND_ATTACKERS or (t not in KNOWN_TYPES)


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
        if u['tag'] == 0 and u['unit_type'] in [87, 137, 138]:
            # T2: the engine shows an ordered tumor as a placeholder (tag 0) until the Queen arrives.
            continue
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


def infer_enemy_race(state):
    """C1: 'T', 'P' or 'Z' from the first race-specific enemy type seen; None until then. Never changes once set.

    A fact-based inference: seen_types holds only types that were really observed (visible enemy units).
    """
    if state.get('enemy_race') is not None:
        return state['enemy_race']
    for key in state['seen_types'].keys():
        t = int(key)
        if t in ZERG_TYPES:
            state['enemy_race'] = 'Z'
        elif t in TERRAN_TYPES:
            state['enemy_race'] = 'T'
        elif t in PROTOSS_TYPES:
            state['enemy_race'] = 'P'
        if state['enemy_race'] is not None:
            break
    return state['enemy_race']


def zerg_opponent(state):
    """C1: Zerg-specific opening inferences (late natural, hatch-first dating, rush by army comparison) need Zerg evidence."""
    return state.get('enemy_race') == 'Z'


def non_zerg_opponent(state):
    return state.get('enemy_race') in ['T', 'P']


def update_air_and_cloak_flags(state, ctx, recent_units):
    """C5: air-to-ground units and cloak, for every race (parent: only Zerg air types).

    air: any air-to-ground unit or air tech structure ever seen (Hydralisk Den due, two Hydralisks kept).
    air_harass_at: last time an air-to-ground unit was seen within SPORE_HARASS_RADIUS of one of our townhalls
    (Spore window); air units seen only at the enemy's bases do not buy Spores.
    air_units: air-to-ground units seen in the last 45 s (heavy air composition and two Spores per base).
    cloak: a cloaked unit type or Dark Shrine was seen (Overseers, Spores, Lair priority).
    """
    now = state['now']
    flags = state['flags']
    seen = state['seen_types']
    if any(str(t) in seen for t in AIR_FLAG_TYPES) and not flags['air']:
        flags['air'] = True
        flags['air_at'] = now
    air_now = [r for r in recent_units if r['t'] in SPORE_AIR]
    flags['air_units'] = len(air_now)
    r2 = SPORE_HARASS_RADIUS * SPORE_HARASS_RADIUS
    if any(r['seen'] == now and any(dist2(r, t) <= r2 for t in ctx['towns_all']) for r in air_now):
        flags['air_harass_at'] = now
    if not flags['cloak'] and any(str(t) in seen for t in CLOAK_TYPES):
        flags['cloak'] = True
    if not flags.get('cloak_harass') and any(str(t) in seen for t in CLOAK_HARASS_TYPES):
        flags['cloak_harass'] = True


def update_flags(obs, state, ctx):
    now = state['now']
    flags = state['flags']
    seen = state['seen_types']
    infer_enemy_race(state)
    recent_units = [r for r in state['enemy_units'].values() if now - r['seen'] <= 45]
    flags['mutas'] = sum(1 for r in recent_units if r['t'] == 108)
    flags['broods'] = sum(1 for r in recent_units if r['t'] == 114)
    update_air_and_cloak_flags(state, ctx, recent_units)
    # SA-S7: only units seen in the last 45 s; a Greater Spire seen once kept the Lurker share at 0.10 for good.
    # C5: also six Terran/Protoss air-to-ground units (Banshee, Liberator, Battlecruiser, Void Ray, Carrier...).
    flags['heavy_air'] = flags['mutas'] >= 6 or flags['broods'] >= BROOD_AIR_COMPOSITION or \
        (non_zerg_opponent(state) and flags['air_units'] >= HEAVY_AIR_UNITS)
    flags['brood'] = '114' in seen or '102' in seen
    flags['lurker'] = any(str(t) in seen for t in [502, 503, 504])
    flags['ultra'] = any(str(t) in seen for t in [109, 93])
    lings = sum(1 for r in recent_units if r['t'] in [105, 9])
    roaches = sum(1 for r in recent_units if r['t'] in [110, 688])
    flags['swarm'] = lings >= 16 and lings >= 3 * max(1, roaches)
    if flags['aggression_at'] is None and now < 300:
        enemy_value = enemy_army_strength(state, 60, 0.0)
        own_value = sum(weight(u) for t in MOBILE for u in units_of(ctx, t)) + 0.8 * sum(weight(q) for q in units_of(ctx, QUEEN))
        early_warren = '97' in seen and seen['97'] < 180
        compared = enemy_value > 1.3 * own_value + 4
        zerg_signs = flags['late_natural'] or early_warren or early_rush_seen(now, lings, roaches) or \
            (now < 270 and (roaches >= 4 or lings >= 10))
        if zerg_signs or (compared and zerg_opponent(state)):
            flags['aggression_at'] = now
        elif compared and flags['pressure_at'] is None:
            # C1: early Terran/Protoss units (Adepts, Reapers, Hellions) are answered by the local threat need and
            # Queens; they never select the anti-Zerg rush branch (seed 02: rush at 203 s from Adepts, lost).
            flags['pressure_at'] = now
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
        elif 150 <= now <= 210 and grid_query(ctx['grid'], natural, 9) and zerg_opponent(state):
            # C1: an empty natural is a pool-first sign only against Zerg. Terran/Protoss naturals are never Zerg
            # Hatcheries: the parent flagged 'late natural' at 150 s in seven T/P games (0 of 7 won).
            flags['late_natural'] = True


def early_rush_seen(now, lings, roaches):
    """S2: a Zergling group before 3:05 or any Roach before 3:38 marks a pool-first or two-base Roach build."""
    return (now < RUSH_LING_UNTIL and lings >= RUSH_LINGS) or (now < RUSH_ROACH_UNTIL and roaches >= 1)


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
                      'enemy': bool(enemy), 'enemy_town': any(r['t'] in ENEMY_TOWNS for r in enemy)})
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
    scout = state['ling_scout']
    if scout and scout['tag'] not in alive:
        state['ling_scout'] = None
        state['scout_after'] = state['now'] + 45
    state['searched'] = {k: v for k, v in state['searched'].items() if state['now'] - v < 240}
    # Z2-C3: expired rebuild blocks are never read again (tech_shift keeps one integer per structure type).
    state['tech_block'] = {k: v for k, v in state['tech_block'].items() if v > state['now']}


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
    """S2: tech, third base and extra gas wait only until the first wave of a rush game (parent: until 5:30)."""
    flags = state['flags']
    return flags['aggression_at'] is not None and state['now'] < RUSH_FIRST_WAVE_UNTIL and ctx['notes'].get('army_need', 0) > 0


def drone_target(obs, state, ctx):
    phase = state['phase']
    towns = count_of(obs, state, 86)
    if phase == 'opening':
        target = 20
    elif phase == 'early_game' and macro_branch(state):
        # C2: three saturated bases before the wave versus Terran/Protoss.
        target = MACRO_DRONES['early_three'] if towns >= 3 else MACRO_DRONES['early_two']
    elif phase == 'early_game':
        target = 44 if towns >= 3 else 32
    elif phase == 'mid_game' and macro_branch(state):
        target = MACRO_DRONES['mid_three'] if len(ctx['mining_bases']) >= 3 else MACRO_DRONES['mid_two']
    elif phase == 'mid_game':
        target = 60 if len(ctx['mining_bases']) >= 3 else 50
    else:
        target = late_drone_target(obs, ctx)
    slots = sum(b['ideal'] for b in ctx['bases'] if b['ready'])
    slots += 3 * len([g for g in ready_units(ctx, 88) if g['vespene_contents'] > 0])
    in_progress = len([b for b in ctx['bases'] if not b['ready'] and b['resource']]) + active_build_count(state, 86)
    slots += 8 + 10 * in_progress
    target = min(target, max(16, slots))
    if fourth_base_hold(state):
        target = min(target, MACRO_WAVE_DRONES if macro_branch(state) or non_zerg_opponent(state) else PRE_WAVE_DRONES)
    ground_threat = ctx['threat_strength'] > 0 and ctx['notes'].get('home_unfavorable') and not air_only_home_threat(ctx)
    if aggression_hold(state, ctx) or ground_threat:
        target = min(target, max(22, len(units_of(ctx, DRONE))))
    return target


def air_only_home_threat(ctx):
    """Z4-C4: the home threat is (almost) only flying units, whatever tech we have.

    Game 02-2 (5:00-6:00, two to four Banshees): the drone target froze at the current count, so every larva became
    army (3 Roaches, 2 Hydralisks, 0 Drones that minute) and Drones stayed at 29-33 until 7:00. Queens, Spores and
    Hydralisks answer air harass; Drone production continues while miners evacuate.
    """
    strength = ctx.get('threat_strength', 0)
    return strength > 0 and ctx.get('threat_air', 0) >= AIR_ONLY_SHARE * strength


def hidden_gas_workers(ctx):
    """Z2-C1: Drones inside Extractors are absent from own_units; about one per working Extractor at any moment.

    Counted: ready own Extractors with gas left and at least HIDDEN_GAS_MIN_ASSIGNED assigned harvesters (an observed
    field). Trace 07 at 900 s: 76 visible Drones, 10 such Extractors, 85 workers in the engine replay.
    """
    return len([g for g in ready_units(ctx, 88)
                if g['vespene_contents'] > 0 and g['assigned_harvesters'] >= HIDDEN_GAS_MIN_ASSIGNED])


def late_drone_target(obs, ctx):
    """Z2-C1: late/end-game target in visible Drones so that visible + hidden reach LATE_DRONES real workers.

    Parent: 70 (75 with >= 5 mining bases and < 300 minerals) visible Drones, i.e. 80-85 real workers, which left
    76-89 army supply at 190+ supply against the AI's ~123 (games 06, 07).
    """
    if obs['game_seconds'] < LATE_DRONE_CORRECTION_AT:
        # Before 12:00 (late_game can start at ~8:30 with 60 Drones on 3 bases) the parent's wave economy is kept.
        return 75 if len(ctx['mining_bases']) >= 5 and obs['minerals'] < 300 else 70
    real = LATE_DRONES
    if len(ctx['mining_bases']) >= 5 and obs['minerals'] < 300:
        real = LATE_DRONES_FIVE_BASES
    hidden = hidden_gas_workers(ctx)
    ctx['notes']['hidden_gas_workers'] = hidden
    ctx['notes']['late_real_drone_target'] = real
    return real - hidden


def mirror_floor_active(state):
    """gen5 Z2: the mirror floor applies in the mirror branch, and from the hatch-first sighting
    (~143 s) until the 3:00 decision unless early aggression was already inferred."""
    if mirror_branch(state):
        return True
    flags = state['flags']
    return state.get('opening_branch') == 'undecided' and flags.get('hatch_first') and flags['aggression_at'] is None


def army_floor(state):
    if mirror_floor_active(state):
        return interpolate(MIRROR_FLOOR, state['now'])
    if rush_branch(state):
        return interpolate(RUSH_FLOOR, state['now'])
    if macro_branch(state):
        # C2: no insurance army before 5:00 versus Terran/Protoss; a steeper ramp toward the 7:05+ wave.
        return interpolate(MACRO_FLOOR, state['now'])
    return interpolate(ARMY_FLOOR, state['now'])


def pre_wave(state):
    """T3/T4: the AI's first big wave is due (PRE_WAVE_FROM-PRE_WAVE_UNTIL) and has not been beaten yet."""
    return PRE_WAVE_FROM <= state['now'] < PRE_WAVE_UNTIL and not state['wave_met']


def note_wave_met(state):
    """T4: called when a home defence ends; one strong enough from WAVE_EARLIEST on was the big wave."""
    if state['now'] >= WAVE_EARLIEST and defence_wave_weight(state) >= WAVE_PEAK:
        if not state['wave_met']:
            state['wave_met_at'] = state['now']
        state['wave_met'] = True


def defence_wave_weight(state):
    """Z4-C1: size of the enemy force met by the current/last defence.

    The larger of the parent's defend_peak (visible threat near structures/staging at one tick) and wave_peak (enemy
    army seen in the last INCOMING_SECONDS within INCOMING_RADIUS of our townhalls during the defence). defend_peak
    alone missed won waves: game 05-2 beat 16 Marines, 9 Marauders and 6 Tanks at 9:12-9:44 with defend_peak 14-18 < 20,
    so wave_met stayed False although the wave was beaten.
    """
    return max(state['defend_peak'], state.get('wave_peak', 0))


def hold_for_wave(state):
    """Z4-C1: versus Terran/Protoss (or an unseen race) the army waits at home for the AI's first big wave.

    True until a home defence with defend_peak >= WAVE_PEAK ends (wave_met) or HOLD_FOR_WAVE_UNTIL. While true no
    planned launch starts; home defence, the counterattack after the big wave, scouting and Queens are unaffected.
    The Zerg mirror keeps the parent's launch rules (no evidence of the failure there).
    """
    if state.get('enemy_race') == 'Z' or state['wave_met']:
        return False
    return state['now'] < HOLD_FOR_WAVE_UNTIL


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
    # Z5-C3: an Ultralisk egg is 6 supply of army on the way.
    eggs += eggs_for(obs, ctx, ULTRALISK) * 6
    floor = army_floor(state)
    if macro_branch(state) and state['now'] < MACRO_LOCAL_THREAT_UNTIL:
        enemy = local_enemy_strength(state, ctx)
    else:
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
    ctx['notes']['army_supply'] = supply
    ctx['notes']['enemy_strength'] = enemy
    defense = 0
    if ctx['threat_point']:
        local = grid_query(ctx['grid'], ctx['threat_point'], 22)
        defense = sum(weight(u) for u in local if u['unit_type'] in MOBILE or u['unit_type'] in [QUEEN, 98, 99])
    ctx['notes']['home_unfavorable'] = bool(ctx['threat_point']) and defense < 1.1 * ctx['threat_strength']
    ctx['notes']['incoming'] = incoming_attack(state, ctx, own)
    return need


def local_enemy_strength(state, ctx):
    """C2: enemy army seen in the last MACRO_LOCAL_THREAT_SECONDS within MACRO_LOCAL_THREAT_RADIUS of our townhalls.

    Before 5:30 the macro branch answers only forces that are near our bases (Adepts, Reapers, Hellions, Banshees),
    not the AI army our Overlord sees at the AI's own natural.
    """
    now = state['now']
    r2 = MACRO_LOCAL_THREAT_RADIUS * MACRO_LOCAL_THREAT_RADIUS
    total = 0
    for rec in state['enemy_units'].values():
        if now - rec['seen'] > MACRO_LOCAL_THREAT_SECONDS or rec['t'] in WORKER_TYPES or rec['t'] in HARMLESS:
            continue
        if any(dist2(rec, t) <= r2 for t in ctx['towns_all']):
            total += rec['w'] * (0.3 if rec['t'] == QUEEN else 1.0)
    return total


def incoming_attack(state, ctx, own):
    """S4: a seen enemy force of at least half our strength is approaching one of our bases.

    T6: its centre is noted so the army can gather at the base it approaches (staging_point).
    """
    total = 0
    members = []
    r2 = INCOMING_RADIUS * INCOMING_RADIUS
    for rec in state['enemy_units'].values():
        if state['now'] - rec['seen'] > INCOMING_SECONDS or rec['w'] <= 0 or rec['t'] == QUEEN or rec['t'] in WORKER_TYPES:
            continue
        if any(dist2(rec, t) <= r2 for t in ctx['towns_all']):
            total += rec['w']
            members.append(rec)
    coming = total >= max(INCOMING_WEIGHT, 0.5 * own)
    # Z4-C1: the whole remembered force near our bases, for the wave size of a defence (defence_wave_weight).
    ctx['notes']['incoming_total'] = total
    ctx['notes']['incoming_center'] = centroid(members, members[0]) if coming else None
    return coming


def terran_opponent(state):
    """Z5: the Terran-only plan applies once the enemy race is a seen fact (infer_enemy_race)."""
    return state.get('enemy_race') == 'T'


def composition_key(state, ctx):
    flags = state['flags']
    phase = state['phase']
    if flags['heavy_air'] or flags['mutas'] >= 6:
        return 'air'
    if terran_opponent(state) and has_tech(ctx, ULTRA_CAVERN):
        # Z5-C3: Ultralisk frontline versus Terran bio/tank once the Cavern is ready (heavy air keeps 'air' above).
        return 'terran_ultra'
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


def update_opening_branch(state):
    """Opening branch from scouting; one scalar, transitions only forward.

    'rush' (S2, parent: 'safe'): an early attack was inferred at or before RUSH_CUTOFF; it differs
    from the default only by RUSH_FLOOR, the first-wave army priority, smaller overlord margins and
    Queens at the natural front, and ends at RUSH_BRANCH_END.
    'mirror': a hatch-first opponent without early aggression (gen5). 'greedy': everything else;
    a first Roach at 3:15 still turns it into 'rush'. 'post_push': the same economy and research
    rules for the rest of the game, after the first launch or at GREEDY_LABEL_END.
    """
    branch = state.get('opening_branch', 'undecided')
    now = state['now']
    launched = state['counts']['attacks'] >= 1
    aggression = state['flags']['aggression_at']
    if branch in ['undecided', 'greedy', 'macro'] and aggression is not None and aggression <= RUSH_CUTOFF and now < GREEDY_LABEL_END:
        branch = 'rush'
    elif branch == 'macro':
        branch = macro_branch_progress(state, now, launched)
    elif branch in ['undecided', 'greedy'] and macro_wanted(state, now):
        # C2: Terran/Protoss (or no Zerg evidence at 3:00) get the macro branch instead of the anti-Zerg script.
        branch = 'macro'
    elif branch == 'rush':
        if now >= RUSH_BRANCH_END:
            branch = 'post_push'
    elif branch == 'mirror':
        branch = mirror_branch_progress(state, now)
    elif branch != 'post_push' and (launched or now >= GREEDY_LABEL_END):
        branch = 'post_push'
    elif branch == 'undecided' and now >= EARLY_AGGRESSION_CUTOFF:
        # gen5 Z1: a hatch-first opponent without early aggression gets the mirror branch.
        branch = 'mirror' if state['flags'].get('hatch_first') else 'greedy'
    state['opening_branch'] = branch
    return branch


def mirror_branch_progress(state, now):
    """gen5 Z6: the mirror branch lasts until its first push is resolved or MIRROR_BRANCH_END.

    Like the safe branch, an attack seen at or after MIRROR_PUSH_RESOLVE_AFTER that has ended
    (army back in gather/defend/retreat) resolves it; a counterattack after a won home defence
    is such an attack. The branch never reverts.
    """
    if state['army_mode'] == 'attack' and now >= MIRROR_PUSH_RESOLVE_AFTER:
        state['mirror_push_seen'] = True
    resolved = state.get('mirror_push_seen') and state['army_mode'] != 'attack'
    if resolved or now >= MIRROR_BRANCH_END:
        return 'post_push'
    return 'mirror'


def macro_wanted(state, now):
    """C2: macro branch for a seen Terran/Protoss opponent, or at MACRO_DECIDE_AT without Zerg evidence.

    Zerg opponents always showed a Hatchery, Drone or Overlord to the first Overlord by 2:24 (seeds 05, 10, 15, 20);
    Terran/Protoss were first seen at 2:23-5:02. Before 10:00 only, so a late first sighting does not restart it.
    """
    if now >= MACRO_BRANCH_END or state['wave_met'] or state['counts']['attacks'] >= 1:
        return False
    if non_zerg_opponent(state):
        return True
    return now >= MACRO_DECIDE_AT and state.get('enemy_race') is None and not state['flags'].get('hatch_first')


def macro_branch_progress(state, now, launched):
    """C2: the macro branch ends at MACRO_BRANCH_END, when the first wave is beaten or after the first launch."""
    if now >= MACRO_BRANCH_END or state['wave_met'] or launched:
        return 'post_push'
    if zerg_opponent(state) and now >= MACRO_DECIDE_AT:
        # A Zerg seen only after 3:00 without early aggression: the parent default.
        return 'greedy'
    return 'macro'


def macro_branch(state):
    return state.get('opening_branch') == 'macro'


def rush_branch(state):
    return state.get('opening_branch') == 'rush'


def mirror_branch(state):
    """gen5: the mirror branch uses the greedy (gen3) rules plus the Z2-Z5 additions."""
    return state.get('opening_branch') == 'mirror'


def greedy_gas_schedule(obs, state, ctx, drones):
    """gen3 extractor schedule: the second extractor waits for the Lair or 30 drones; in a rush game
    for the end of the first wave (S3).

    Evidence (parent traces, seeds 1-8): with two extractors from ~3:30 the parent banked
    400-700 gas from 4:00 to 9:00 while minerals stayed under 150 and 6-13 larvae idled.
    """
    want = 0
    if count_of(obs, state, 86) >= 2 or drones >= 17:
        want = 1
    lair = count_of(obs, state, 100)
    rush_gas = rush_branch(state) and state['now'] >= RUSH_SECOND_GAS_AT and drones >= RUSH_SECOND_GAS_DRONES
    if count_of(obs, state, 97) and (lair or drones >= 30 or rush_gas):
        want = 2
    if drones >= 34 and lair:
        want = 4
    return want


def gas_target(obs, state, ctx):
    """Live extractor count wanted: branch opening schedule, then the shared late schedule.

    gen3: the count excludes depleted extractors, and 10 are wanted on >=5 mining bases.
    """
    drones = drone_count(obs, state)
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
    ctx['notes']['gas_target_regular'] = want
    if extra_gas_due(obs, state, ctx, drones):
        want = max(want, EXTRA_GAS_TARGET)
    if obs['vespene'] > 400:
        # Banked gas: do not spend drones and 25 minerals on another extractor yet.
        want = min(want, extractor_count(obs, state, ctx))
    return want


def extra_gas_due(obs, state, ctx, drones):
    """SA-S9: late game, minerals piling up while gas is empty, and enough bases and Drones for both."""
    return (state['now'] >= EXTRA_GAS_FROM and drones >= EXTRA_GAS_DRONES and len(ctx['mining_bases']) >= EXTRA_GAS_BASES
            and obs['minerals'] >= EXTRA_GAS_MINERALS and obs['vespene'] < EXTRA_GAS_VESPENE)


def queen_target(obs, state, ctx):
    towns = len([t for t in ctx['towns_all'] if t['build_progress'] >= 0.6])
    # S4: one spare Queen until QUEEN_SECOND_SPARE_AT (parent: two from 3:20); 175 minerals are 2.3 Roaches.
    target = towns + (2 if state['now'] >= QUEEN_SECOND_SPARE_AT else 1 if state['now'] >= 200 else 0)
    if macro_branch(state):
        # C2: Queens (no larva) guard the Drone-first economy: one per town from the Pool, two spare from 4:00.
        target = towns + (2 if state['now'] >= MACRO_QUEEN_EXTRA_AT else 0)
    elif ctx['notes'].get('army_need', 0) > 0 and state['now'] < 300:
        target = max(min(target, 3), towns)
    if state['flags']['air']:
        target += 1
    if pre_wave(state) and obs['minerals'] >= SURPLUS_QUEEN_MINERALS:
        target += 2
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
        if low_economy_gas(obs, state):
            return [LOW_ECONOMY_GAS_BAND[0], LOW_ECONOMY_GAS_BAND[1]]
        return [400, 200]
    return [175, 75]


def low_economy_gas(obs, state):
    """Z4-C3: before 10:00 with fewer than LOW_ECONOMY_GAS_DRONES Drones, minerals (Drones, Queens, Roaches) are the
    bottleneck, so gas is thinned from 200 banked instead of 400 (games 01-2 and 02-2 banked 300-485 gas with 10-270
    minerals and 24-33 Drones at 5:00-7:00 and never reached 42 Drones before their 7:41/9:47 defeats)."""
    return state['now'] < LOW_ECONOMY_GAS_UNTIL and drone_count(obs, state) < LOW_ECONOMY_GAS_DRONES


def update_gas_staffing(obs, state, ctx):
    """Hysteresis on workers per extractor (state['gas_per'] in 0..3).

    Gas is thinned only while it is banked AND minerals are the bottleneck; it is restored
    as soon as the bank falls under the stage's low mark or minerals pile up, so a pending
    Lair/research/Roach gas cost refills the extractors instead of stalling.
    S3: rush games use the same rule (the parent kept 4-6 of 16 Drones on gas with 600-700 banked).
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
    ctx['notes']['opening_branch'] = update_opening_branch(state)
    update_enemy_estimate(obs, state, ctx)
    compute_army_need(obs, state, ctx)
    ctx['notes']['drone_target'] = drone_target(obs, state, ctx)
    ctx['notes']['gas_target'] = gas_target(obs, state, ctx)
    ctx['notes']['queen_target'] = queen_target(obs, state, ctx)
    ctx['notes']['composition'] = composition_key(state, ctx)
    ctx['notes']['staging'] = staging_point(obs, state, ctx)
    state['staging_last'] = {'x': ctx['notes']['staging']['x'], 'y': ctx['notes']['staging']['y']}
    update_gas_staffing(obs, state, ctx)
    return result(state, [])


def fallback_base(state, ctx):
    """SA-S8: the regroup base while it is safe, so the army does not walk back into the base it gave up."""
    record = state['fallback']
    if record is None:
        return None
    if state['now'] < record['until']:
        for b in ctx['bases']:
            if b['tag'] == record['tag'] and b['ready'] and b['threat'] <= 3:
                return b
    state['fallback'] = None
    return None


def staging_point(obs, state, ctx):
    enemy = enemy_start(obs)
    bases = [b for b in ctx['bases'] if b['ready'] and b['resource']] or ctx['bases']
    if not bases:
        return toward(obs, obs['map']['start'], enemy, 6, 0)
    held = fallback_base(state, ctx)
    if held is not None:
        return toward(obs, held, enemy, 8, 0)
    front = min(bases, key=lambda b: (dist2(b, enemy), b['tag']))
    coming = ctx['notes'].get('incoming_center')
    if coming is not None:
        # T6: the waves that hit a base 30 away from the gathered army cost the most (games 00, 09).
        approached = min(ctx['bases'], key=lambda b: (dist2(b, coming), b['tag']))
        if dist(approached, coming) + APPROACH_MARGIN < dist(front, coming):
            ctx['notes']['approached_base'] = approached['tag']
            return toward(obs, approached, coming, 8, 0)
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
    if key not in state['builds'] and state['tech_block'].get(str(typ), 0) > state['now']:
        # Z2-C3: cancelled under fire a moment ago; the enemy is probably still there.
        return 'blocked'
    fail = state['build_fail'].get(key)
    attempt = (fail['n'] if fail else 0) + state['tech_shift'].get(str(typ), 0)
    loc = tech_placement(obs, ctx, attempt)
    if key not in state['builds'] and loc is not None and spot_in_danger(obs, loc):
        # Z2-C3: no Drone walks into a visible enemy; the request is retried every tick.
        return 'danger'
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


def wave_spending_hold(state, ctx):
    """T4: no Spores, Spire, Pit or fourth base while the big wave is due or attacking.

    Game 09 bought eight Spores (9:12-9:24) and a Spire (9:36) as the wave arrived at 9:42 and lost 7575
    army value there; its ten Mutalisks flew with the wave, where Hydralisks and Queens can shoot them.
    """
    if pre_wave(state):
        return True
    return FOURTH_BASE_HOLD_FROM <= state['now'] < FULL_LAUNCH_AT and (ctx['threat_strength'] >= QUEEN_SUPPORT_THREAT or bool(ctx['notes'].get('incoming')))


def fourth_base_hold(state):
    """T4: three bases give 48 mineral and 18 gas slots, enough for the Drones of the first nine minutes."""
    return FOURTH_BASE_HOLD_FROM <= state['now'] < PRE_WAVE_UNTIL and not state['wave_met']


def static_wanted(obs, state, ctx):
    """[(type, base, wanted)] for spines and spores.

    S5: no Spine is placed because of an early or ongoing attack: each one cost 100 minerals plus a
    Drone while Roaches were unaffordable (21 ordered before 10:00 in the eight rush games of the
    parent, 17 Spines destroyed in the six of them that were lost). Spores wait for a seen Mutalisk:
    the macro games bought 3-6 before 11:00 and met no Mutalisk before 19:58.
    """
    wanted = []
    flags = state['flags']
    hold_spines = hold_front_spines(obs, state)
    front = front_base(obs, ctx) if mirror_branch(state) or hold_spines > 0 else None
    harass_spores = harass_spores_wanted(state)
    for b in ctx['bases']:
        if not b['ready']:
            continue
        spines = 0
        spores = 0
        if obs['minerals'] > 1500 and obs['supply_used'] >= 185 and b['resource']:
            spines = max(spines, 2)
        if b['ideal'] >= 8 and '108' in state['seen_types'] and not wave_spending_hold(state, ctx):
            # S5: Spores answer Mutalisks in mineral lines; Lurkers are revealed by the Overseers.
            spores = 2 if flags['mutas'] >= 8 else 1
        if b['ideal'] >= 8:
            # C5: Banshee/Oracle/Liberator/Void Ray/... harass and cloak versus Terran/Protoss, even before the wave.
            spores = max(spores, harass_spores)
        if front is not None and b['tag'] == front['tag']:
            spines = max(spines, mirror_front_spines(obs, state, ctx), hold_spines)
        wanted.append([98, b, spines])
        wanted.append([99, b, spores])
    return wanted


def hold_front_spines(obs, state):
    """Z4-C2: spines wanted at the front base while a supply-full army holds for the AI's wave (Z4-C1).

    Each spine turns 100 banked minerals and a Drone (replaced from the freed supply slot) into static defence next to
    the staging point, where the holding army, burrowed Lurkers and Queens meet the wave.
    """
    # Only from the parent's pre-wave window on (7:35), when a supply-full army is already standing at the front.
    if not hold_for_wave(state) or state['now'] < PRE_WAVE_FROM:
        return 0
    if obs['supply_used'] < HOLD_SPINE_SUPPLY or obs['minerals'] < HOLD_SPINE_MINERALS:
        return 0
    return HOLD_FRONT_SPINES


def harass_spores_wanted(state):
    """C5: Spores per mining base against Terran/Protoss air harass or cloak (0 versus Zerg: parent rule).

    Seed 03: two Banshees (cloak at 4:59) killed a Queen, a Hatchery and 19 Drones without loss; nothing answered.
    """
    if not non_zerg_opponent(state):
        return 0
    flags = state['flags']
    recent_air = flags.get('air_harass_at') is not None and state['now'] - flags['air_harass_at'] <= SPORE_AIR_MEMORY
    if flags.get('air_units', 0) >= SPORE_HEAVY_AIR and recent_air:
        return 2
    if recent_air or flags.get('cloak_harass'):
        return 1
    return 0


def manage_static_defense(obs, state, ctx, out):
    for typ, base, want in static_wanted(obs, state, ctx):
        if want <= 0 or not prerequisites_met(ctx, typ):
            continue
        have = len(within(units_of(ctx, typ), base, 13))
        flying = sum(1 for k, r in state['builds'].items() if r['type'] == typ and k.split('_')[1] == str(base['tag']))
        if have + flying >= want:
            continue
        urgent = base['threat'] > 0 or (typ == 99 and (state['flags']['mutas'] > 0 or harass_spores_wanted(state) > 0))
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
            if cast(ctx, out, u, CANCEL_BUILD, None):
                note_cancelled_structure(state, u)


def note_cancelled_structure(state, structure):
    """Z2-C3: a cancelled unfinished structure type waits TECH_REBUILD_BLOCK seconds and is re-placed one lateral
    offset further. Game 02: a Lurker Den was placed and cancelled 12 times at (42,134) under four Banshees in 24 s.
    Townhalls keep the parent's expansion retry rules (their site blocking lives in build_fail/site_block).
    """
    typ = structure['unit_type']
    if typ in TOWNS:
        return
    key = str(typ)
    if state['tech_block'].get(key, 0) <= state['now']:
        # A repeated cancel of the same dying structure before the engine removes it shifts the site only once.
        state['tech_shift'][key] = state['tech_shift'].get(key, 0) + 1
        state['counts']['tech_cancels'] += 1
    state['tech_block'][key] = state['now'] + TECH_REBUILD_BLOCK


def spot_in_danger(obs, loc):
    """Z2-C3: a visible enemy that can hit a Drone or a structure (ground attacker or air-to-ground unit) is near the spot."""
    r2 = TECH_DANGER_RADIUS * TECH_DANGER_RADIUS
    for e in obs['enemy_units']:
        if weight(e) <= 0 or e['unit_type'] in WORKER_TYPES or dist2(e, loc) > r2:
            continue
        if attacks_ground(e['unit_type']) or e['unit_type'] in A2G_AIR:
            return True
    return False


# ----------------------------------------------------------------------------- macro production

def idle_townhalls(ctx):
    return [t for t in ctx['towns'] if not t['orders'] and free(ctx, t)]


def supply_margin(obs, state):
    """Free supply (including pending overlords) to keep ahead of production.

    Parent margins 3/4/6/10/16 left 6-23 s of supply block by 10:00 in every Harder game
    (blocks at 0:34-0:40, 3:25-3:30, 5:12-5:50, 8:20). An overlord takes 18 s; with 2-3
    injected hatcheries production reaches ~0.4 supply/s at 30-60 supply. Calibration values.
    Rush branch: the smaller margins, so the minerals of the first wave's Roaches are not spent on
    overlords too early.
    """
    used = obs['supply_used']
    if pre_wave(state) and used >= 60:
        # T3: army production from ~45 minerals/s needs ~20 supply per Overlord build time (18 s).
        return 20
    if saving_for_roaches(obs, state):
        # T5: the Overlord for the first six Roaches is made while the Warren finishes.
        return 10
    if rush_branch(state) and used < 120:
        if obs['supply_cap'] <= 12:
            return 3
        if used < 20:
            return 4
        return 6 if used < 60 else 10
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
    if not macro_branch(state) and not units_of(ctx, 97) and state['now'] < 240 and \
            ctx['m'] < unit_cost(obs, QUEEN)[0] + unit_cost(obs, 97)[0]:
        # S1: the Roach Warren is paid first (also while its Drone still walks: the engine charges at
        # placement); a Queen follows as soon as both fit or the Warren is placed.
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
    early_lings = any(r['t'] == 105 and now - r['seen'] < 30 and dist2(r, obs['map']['start']) < 3600
                      for r in state['enemy_units'].values())
    pool = count_of(obs, state, 89)
    if not pool and ((placed >= 2 and drones >= 15) or now >= 105 or early_lings):
        plan.append(['pool', 89])
    live_gas = extractor_count(obs, state, ctx)
    if live_gas < ctx['notes']['gas_target'] and ((placed >= 2 and pool) or now >= 120):
        plan.append(['gas', 88])
    if has_tech(ctx, 89) and not count_of(obs, state, 97) and warren_due(obs, state, ctx, drones):
        # S1: the Warren directly follows the Pool, so Roaches hatch before the 3:50 wave (C2: macro waits).
        plan.append(['warren', 97])
    third_drones = RUSH_THIRD_DRONES if rush_branch(state) else MACRO_THIRD_DRONES if macro_branch(state) else 24
    third_at = MACRO_THIRD_AT if macro_branch(state) else 165
    if towns == 2 and resource_towns < 3 and drones >= third_drones and now >= third_at and not hold and has_tech(ctx, 89):
        expand = True
    if expand:
        plan.insert(0, ['expand', 86])
    if lair_due(obs, state, ctx, drones, hold):
        plan.append(['lair', 100])
    if count_of(obs, state, 90) < 1 and drones >= 28 and count_of(obs, state, 100) and not hold:
        plan.append(['evo1', 90])
    if has_tech(ctx, 100) and not count_of(obs, state, 91) and hydra_den_due(state, drones):
        plan.append(['den', 91])
    if lurker_den_due(obs, state, ctx, drones, hold):
        plan.append(['lurkerden', LURKER_DEN])
    wave_hold = wave_spending_hold(state, ctx)
    if not wave_hold and count_of(obs, state, 90) < 2 and drones >= 40 and (count_of(obs, state, 91) or now >= 600):
        plan.append(['evo2', 90])
    if resource_towns < 4 and drones >= 46 and towns >= 3 and not ctx['threat_point'] and not expand and not wave_hold \
            and not fourth_base_hold(state):
        # T4: the fourth base was started 60 s before the wave in every game, 30 away from the army.
        plan.append(['expand', 86])
        expand = True
    if pit_due(obs, state, ctx, drones, wave_hold):
        plan.append(['pit', 94])
    if has_tech(ctx, 94) and not count_of(obs, state, 101) and has_tech(ctx, 100):
        plan.append(['hive', 101])
    if ultra_cavern_due(obs, state, ctx):
        plan.append(['cavern', ULTRA_CAVERN])
    if third_evo_due(obs, state, ctx, drones, wave_hold):
        plan.append(['evo3', 90])
    if not wave_hold and has_tech(ctx, 100) and flags['broods'] >= BROOD_CORRUPTOR_MIN and not count_of(obs, state, 92):
        plan.append(['spire', 92])
    # gen3: every geyser at our bases is taken or dry while live extractors are short.
    # SA-S9: the two extra extractors alone are no reason for another base.
    gas_short = live_gas < min(ctx['notes']['gas_target'], ctx['notes']['gas_target_regular']) and free_geyser_count(obs, ctx) == 0
    ctx['notes']['gas_short'] = gas_short
    if late_expansion_due(obs, state, ctx, resource_towns, phase, expand, gas_short):
        plan.append(['expand', 86])
        expand = True
    if not expand and expansion_in_flight(state):
        plan.append(['expand', 86])
    return plan


def defence_spending_hold(ctx):
    """Z5: Terran tech waits while a home fight is on (the parent's research_blocked signals)."""
    return bool(ctx['notes'].get('incoming') or ctx['notes'].get('home_unfavorable'))


def pit_due(obs, state, ctx, drones, wave_hold):
    """Infestation Pit (the Hive's prerequisite).

    Parent rule (kept for Protoss/Zerg/unknown race): after the pre-wave window (wave_spending_hold, fourth_base_hold),
    55 Drones, three mining bases, the Lurker Den counted (L1) and no mirror deferral.
    Z5-C1: versus Terran from TERRAN_PIT_FROM with TERRAN_PIT_DRONES Drones even inside the pre-wave window, so the Hive
    (and the Ultralisk Cavern after it) is not 2.5 minutes late for the 12:00-20:00 fights that decided the parent's
    Terran defeats and time limits; still never while a home fight is on.
    """
    if count_of(obs, state, 94) or not has_tech(ctx, 100) or not count_of(obs, state, LURKER_DEN):
        return False
    if mirror_tech_deferred(state) or len(ctx['mining_bases']) < 3:
        return False
    if terran_opponent(state):
        return state['now'] >= TERRAN_PIT_FROM and drones >= TERRAN_PIT_DRONES and not defence_spending_hold(ctx)
    return not wave_hold and not fourth_base_hold(state) and drones >= 55


def ultra_cavern_due(obs, state, ctx):
    """Z5-C2: versus Terran the Ultralisk Cavern is requested as soon as the Hive is ready (prerequisites_met 93 -> 101).

    A destroyed Cavern is requested again (count_of counts live and in-flight Caverns only); the parent's
    tech_block/tech_shift rules re-place a cancelled one.
    """
    if not terran_opponent(state) or count_of(obs, state, ULTRA_CAVERN):
        return False
    return has_tech(ctx, 101) and not defence_spending_hold(ctx)


def third_evo_due(obs, state, ctx, drones, wave_hold):
    """Z5-C4: a third Evolution Chamber for melee weapons once the Cavern is counted versus Terran (60 Drones)."""
    if not terran_opponent(state) or wave_hold or not count_of(obs, state, ULTRA_CAVERN):
        return False
    return count_of(obs, state, 90) < 3 and drones >= TERRAN_EVO3_DRONES and not defence_spending_hold(ctx)


def warren_due(obs, state, ctx, drones):
    """C2: Roach Warren timing. Parent (every other branch): right after the Pool. Macro branch: at
    MACRO_WARREN_DRONES Drones, at MACRO_WARREN_AT, or as soon as enemies threaten our bases."""
    if not macro_branch(state):
        return True
    notes = ctx['notes']
    if notes.get('threat_need', 0) > 0 or notes.get('incoming') or ctx['threat_point']:
        return True
    return drones >= MACRO_WARREN_DRONES or state['now'] >= MACRO_WARREN_AT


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
    """Lair once the Roach Warren is done and 26 drones are counted, not before 3:30.

    After an early attack was inferred six Roaches (Ravagers included) come first (S3); the parent's
    army_need-based waits delayed the Lair of rush games to 6:00-10:06 with 400-700 gas banked.
    """
    if count_of(obs, state, 100):
        return False
    if detection_tech_due(state, ctx, drones):
        # C5: cloak or air-to-ground units seen: Overseers and Hydralisks need the Lair now.
        return True
    if not has_tech(ctx, 97) or hold or drones < 26 or state['now'] < 210:
        return False
    if macro_branch(state):
        return True
    roaches = count_of(obs, state, 110) + count_of(obs, state, 688)
    return state['flags']['aggression_at'] is None or roaches >= 6


def detection_tech_due(state, ctx, drones):
    """C5: the Lair is prioritised (Pool ready, CLOAK_LAIR_DRONES Drones) once cloak or Terran/Protoss air is known."""
    flags = state['flags']
    if not has_tech(ctx, 89) or drones < CLOAK_LAIR_DRONES:
        return False
    return flags.get('cloak') or (non_zerg_opponent(state) and flags['air'])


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
        if count_of(obs, state, 110) + count_of(obs, state, 688) < 4:
            return None
    if upgrade in [134, 135] and count_of(obs, state, 107) < 4:
        return None
    if upgrade == 62 and mirror_tech_deferred(state):
        return None
    if upgrade in WAVE_DEFERRED_UPGRADES and pre_wave(state):
        return None
    actors = [u for t in producers for u in ready_units(ctx, t) if not u['orders'] and free(ctx, u)]
    if upgrade == 62:
        actors = [u for u in actors if len(ctx['towns']) >= 3]
    return actors[0] if actors else None


def research_blocked(state, ctx):
    """Research pauses only for an observed danger, not for the time-based army floor.

    threat_need is the enemy-strength part of the army need (1.25x remembered enemy value). From
    9:00 only an unfavorable home fight pauses research (gen3). S3: rush games use the same rule
    (parent: army_need > 8 including the floor, 0-1 upgrades at 10:00 in all eight rush games).
    """
    if ctx['notes'].get('home_unfavorable') or ctx['notes'].get('incoming'):
        return True
    if state['now'] >= 540:
        return False
    return ctx['notes'].get('threat_need', 0) > 14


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
    morph_lurker(obs, state, ctx, out)
    if has_tech(ctx, 100):
        want = 1 if ctx['notes']['army_supply'] >= 16 else 0
        if state['flags']['lurker'] or ctx['notes']['army_supply'] >= 80:
            want = 2
        if state['phase'] in ['late_game', 'end_game']:
            want = max(want, 2)
        if state['flags'].get('cloak'):
            # C5: one Overseer with the army and one at home against Dark Templar / Banshees.
            want = max(want, CLOAK_OVERSEERS)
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
        if state['roles'].get(str(h['tag'])) in ['scout', 'raid', 'hunt']:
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


def corruptors_wanted(state, ctx):
    """SA-S7: Corruptors only against a real group of Brood Lords seen in the last 45 s, and few of them.

    The parent rule (any Brood Lord or Greater Spire ever seen, or 8 Mutalisks: always at least 8) replaced
    every loss for the rest of the game: 101 and 66 Corruptors (100 gas each) in the two games gen2 did not
    win, 97 in the parent's 35:46 game, against one to three Brood Lords. They cannot hit ground units.
    """
    broods = state['flags']['broods']
    if not has_tech(ctx, 92) or broods < BROOD_CORRUPTOR_MIN:
        return 0
    return min(CORRUPTOR_MAX, broods + 2)


def choose_army_unit(obs, state, ctx):
    comp = ctx['notes']['composition']
    shares = COMPOSITIONS[comp]
    options = []
    if has_tech(ctx, 97):
        options.append(110)
    if has_tech(ctx, 91):
        options.append(107)
    if has_tech(ctx, ULTRA_CAVERN) and shares.get(ULTRALISK, 0) > 0:
        # Z5-C3: only the 'terran_ultra' composition has an Ultralisk share.
        options.append(ULTRALISK)
    if count_of(obs, state, 112) < corruptors_wanted(state, ctx):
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
        current = count_of(obs, state, typ) * ARMY_SUPPLY.get(typ, 2)
        if typ == 110:
            current += count_of(obs, state, 688) * 2
        if typ == 107:
            # L2: Lurkers (3 supply) are morphed from this bucket's Hydralisks.
            current += count_of(obs, state, LURKER) * 3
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
    if pre_wave(state):
        return minerals_free >= SURPLUS_DUMP_MINERALS
    return minerals_free >= (MINERAL_DUMP_EMERGENCY_MINERALS if emergency else MINERAL_DUMP_MINERALS)


def cheaper_roach_ok(obs, ctx, unit):
    """T3: a Roach (25 gas) instead of a Hydralisk that waits for gas while its minerals are already there."""
    if unit != 107 or not has_tech(ctx, 97):
        return False
    cost = unit_cost(obs, unit)
    return ctx['g'] - ctx['reserved_g'] < cost[1] and ctx['m'] - ctx['reserved_m'] >= cost[0] + 50


def ultra_substitute(obs, ctx, unit, emergency):
    """Z5-C3: the unit an Ultralisk larva makes instead when only gas is missing (None: no substitute).

    275/200 per Ultralisk. Only an urgent need (larva emergency, incoming attack, or an army below
    ULTRA_WAIT_ARMY_SUPPLY) turns the larva into a Hydralisk (Den ready, its gas free) or a Roach (25 gas): a multi-tick
    replay of trace 00-4 with an injected Cavern made 40 substitutions and only 2 Ultralisks when every gas-short larva
    was substituted, because the substitutes spent the gas the Ultralisk waited for. Otherwise the larva waits for
    gas and the parent's mineral dump (Zerglings from MINERAL_DUMP_MINERALS) or Drone rules use the minerals.
    """
    if unit != ULTRALISK:
        return None
    notes = ctx['notes']
    urgent = emergency or bool(notes.get('incoming')) or notes.get('army_supply', 0) < ULTRA_WAIT_ARMY_SUPPLY
    if not urgent:
        return None
    cost = unit_cost(obs, ULTRALISK)
    gas_free = ctx['g'] - ctx['reserved_g']
    minerals_free = ctx['m'] - ctx['reserved_m']
    if gas_free >= cost[1]:
        return None
    hydra = unit_cost(obs, 107)
    if has_tech(ctx, 91) and gas_free >= hydra[1] and minerals_free >= hydra[0]:
        return 107
    roach = unit_cost(obs, 110)
    if has_tech(ctx, 97) and gas_free >= roach[1] and minerals_free >= roach[0]:
        return 110
    return None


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


def army_share(obs, state, ctx, drones, target, need, recovery, unit):
    """S4: wanted share of larva minerals for army units (1.0 = army only, 0.0 = Drones only)."""
    notes = ctx['notes']
    now = state['now']
    if notes.get('incoming'):
        return 1.0
    if unit == 105 and now < 300:
        # No Roach Warren yet: Zerglings only answer an approaching attack (or scout_lings_needed).
        return 0.0
    if drones >= target:
        return 1.0
    if rush_branch(state) and now < RUSH_FIRST_WAVE_UNTIL:
        return 1.0 if need > 0 else 0.0
    if recovery:
        return SHARE_RECOVERY
    if pre_wave(state) and (need > 0 or notes.get('threat_need', 0) > 0):
        return SHARE_PRE_WAVE
    if notes.get('threat_need', 0) > 0:
        return SHARE_THREAT_LOW_ECONOMY if drones < SHARE_LOW_ECONOMY_DRONES else SHARE_THREAT
    if need > 0:
        if mirror_army_first(obs, state, drones):
            return 1.0
        if macro_branch(state) and now < MACRO_FLOOR_SHARE_UNTIL:
            # C2: the first floor Roaches share larvae with the last Drones of the third base.
            return MACRO_FLOOR_SHARE
        return SHARE_FLOOR if now < 420 else SHARE_FLOOR_LATE
    return 0.0


def saving_for_roaches(obs, state):
    """T5: rush game, Warren finishing within WARREN_SAVE_SECONDS: minerals wait for Overlord and Roaches.

    Parent games of the pool-first build put 150 minerals into three Drones in these seconds and met the
    3:50 wave with four Roaches; the wave was held twice with both Queens below 25 hp and lost in game 07.
    """
    if not rush_branch(state) or state['now'] >= RUSH_FIRST_WAVE_UNTIL:
        return False
    warrens = units_of(obs['ctx'], 97)
    if not warrens or any(w['build_progress'] >= 1 for w in warrens):
        return False
    return any((1 - w['build_progress']) * WARREN_BUILD_SECONDS <= WARREN_SAVE_SECONDS for w in warrens)


def army_turn(state, share):
    """S4: whether the next larva belongs to the army, from the decayed mineral spend of both sides."""
    if share <= 0:
        return False
    return state['spend_army'] * (1.0 - share) <= state['spend_drone'] * share


def record_larva_spend(state, minerals, army):
    """S4: two scalars with geometric memory; they never grow and survive ticks (one unit per tick)."""
    state['spend_army'] = state['spend_army'] * SHARE_MEMORY + (minerals if army else 0)
    state['spend_drone'] = state['spend_drone'] * SHARE_MEMORY + (0 if army else minerals)


def manage_larva(obs, state, ctx, out):
    """Larvae: scouting Zerglings, then army and Drones by army_share until the Drone target is met.

    When it is the army's turn and only minerals are missing, the larvae wait for them; when only
    gas is missing they become Drones (or Zerglings from a large bank), never idle.
    """
    larvae = [l for l in units_of(ctx, LARVA) if free(ctx, l)]
    if not larvae:
        return
    notes = ctx['notes']
    target = notes['drone_target']
    drones = drone_count(obs, state)
    emergency = larva_emergency(state, ctx)
    lings = scout_lings_needed(obs, state, ctx)
    need = notes['army_need']
    recovery = economy_recovery_due(obs, state, ctx, drones, target)
    saving = saving_for_roaches(obs, state) and not emergency
    # Z4-C4: an emergency against air-only harass (Hydralisk Den ready; air_only_threat excludes the rest) makes
    # Hydralisks only: Roaches and Zerglings cannot shoot up.
    anti_air_only = emergency and air_only_home_threat(ctx) and has_tech(ctx, 91)
    for larva in larvae:
        if lings > 0:
            if train(obs, state, ctx, out, larva, 105, False):
                lings -= 2
                continue
        if obs['supply_used'] >= 198 or saving:
            break
        unit = 107 if anti_air_only else choose_army_unit(obs, state, ctx)
        share = 1.0 if emergency else army_share(obs, state, ctx, drones, target, need, recovery, unit)
        notes['army_share'] = share
        if unit is not None and army_turn(state, share):
            if train(obs, state, ctx, out, larva, unit, emergency):
                record_larva_spend(state, unit_cost(obs, unit)[0], True)
                need -= 2
                continue
            if anti_air_only:
                break
            substitute = ultra_substitute(obs, ctx, unit, emergency)
            if substitute is not None and train(obs, state, ctx, out, larva, substitute, emergency):
                # Z5-C3: a gas-short Ultralisk larva still reinforces the army.
                record_larva_spend(state, unit_cost(obs, substitute)[0], True)
                need -= 2
                notes['ultra_substitute'] = notes.get('ultra_substitute', 0) + 1
                continue
            if cheaper_roach_ok(obs, ctx, unit) and train(obs, state, ctx, out, larva, 110, emergency):
                record_larva_spend(state, unit_cost(obs, 110)[0], True)
                need -= 2
                continue
            if mineral_dump_ok(obs, state, ctx, unit, emergency) and train(obs, state, ctx, out, larva, 105, emergency):
                record_larva_spend(state, unit_cost(obs, 105)[0], True)
                need -= 1
                notes['mineral_dump'] = notes.get('mineral_dump', 0) + 1
                continue
            if emergency or not gas_blocked_surplus(obs, ctx, unit):
                break
        if drones >= target or not train(obs, state, ctx, out, larva, DRONE, False):
            break
        drones += 1
        record_larva_spend(state, unit_cost(obs, DRONE)[0], False)


def air_only_threat(ctx):
    """C5: the home threat is (almost) only air units and we have no Hydralisk Den: larvae cannot answer it."""
    return air_only_home_threat(ctx) and not has_tech(ctx, 91)


def larva_emergency(state, ctx):
    """Parent: an unfavourable home fight makes every larva army. C5: not against an air-only threat that Roaches and
    Zerglings cannot hit (seed 03 Banshees); Queens, Spores and Overseers answer it instead."""
    return bool(ctx['notes'].get('home_unfavorable')) and state['now'] > 150 and not air_only_threat(ctx)


def manage_detection_priority(obs, state, ctx, out):
    """C5: harass Spores and cloak Overseers first in the macro order (the later regular calls skip what is in flight)."""
    if harass_spores_wanted(state) > 0:
        manage_static_defense(obs, state, ctx, out)
    if state['flags'].get('cloak') and has_tech(ctx, 100) and count_of(obs, state, 129) < CLOAK_OVERSEERS:
        overlords = [o for o in ready_units(ctx, OVERLORD) if free(ctx, o) and hp_frac(o) > 0.8
                     and state['ovi_posts'].get(str(o['tag'])) not in ['enemy_natural', 'enemy_watch']]
        overlords.sort(key=lambda o: (dist2(o, ctx['notes']['staging']), o['tag']))
        if overlords:
            train(obs, state, ctx, out, overlords[0], 129, True)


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
    # C5: Spores and the cloak Overseers are bought before an emergency spends every mineral on larvae.
    manage_detection_priority(obs, state, ctx, out)
    emergency = larva_emergency(state, ctx)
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


def pull_enemies(obs, ctx):
    """T5: Zerglings (and workers) in or next to our mineral bases; None if Drones must not engage.

    Banelings kill whole groups of Drones, and Roaches or Hydralisks are fought by the army only.
    """
    towns = [b for b in ctx['bases'] if b['ready']]
    queens = units_of(ctx, QUEEN)
    r2 = PULL_RADIUS * PULL_RADIUS
    rows = []
    for e in obs['enemy_units']:
        if e['is_flying'] or weight(e) <= 0:
            continue
        close = any(dist2(e, b) <= r2 for b in towns)
        if not close and e['unit_type'] == 105:
            close = any(dist2(e, q) <= 49 and any(dist2(q, b) <= 324 for b in towns) for q in queens)
        if not close:
            if e['unit_type'] == 9 and any(dist2(e, b) <= 484 for b in towns):
                return None
            continue
        if e['unit_type'] not in [105, 104]:
            return None
        rows.append(e)
    return rows


def pull_size(lings, fighters, available, engaged):
    """T5: Drones needed beside the army to beat the Zerglings, 0 if none are needed or it is hopeless."""
    if lings <= 0:
        return 0
    army = PULL_FIGHTER_VALUE * fighters
    missing = PULL_MARGIN * lings - army
    if missing <= 0 and not engaged:
        return 0
    needed = int(max(0, missing) / PULL_DRONE_VALUE + 0.99)
    if needed > available and army + PULL_DRONE_VALUE * available < PULL_HOPELESS * lings:
        return 0
    # Once engaged the group stays until the Zerglings are gone, so it does not fight piecemeal.
    return min(available, max(needed, engaged))


def worker_defense(obs, state, ctx, out):
    """T5: Drones of the main and natural join Roaches and Queens against Zerglings without Banelings.

    Game 07: 8-13 Zerglings fought our Roaches one by one in the natural from 3:59 to 4:57 while 21
    Drones mined in the main. The parent only pulled against at most eight, and only from that base.
    """
    if state['now'] > PULL_UNTIL:
        return []
    enemies = pull_enemies(obs, ctx)
    if not enemies:
        return []
    lings = [e for e in enemies if e['unit_type'] == 105]
    if not lings:
        return []
    center = centroid(lings, lings[0])
    fighters = [u for u in grid_query(ctx['grid'], center, PULL_RADIUS)
                if u['unit_type'] in [110, 688, 107, QUEEN] and hp_frac(u) > 0.15 and u['build_progress'] >= 1]
    pool = [d for d in within(ready_units(ctx, DRONE), center, PULL_REACH) if free(ctx, d) and hp_frac(d) > 0.4
            and state['roles'].get(str(d['tag'])) in [None, 'miner']]
    engaged = [d for d in pool if attacking(d)]
    count = pull_size(len(lings), len(fighters), len(pool), len(engaged))
    ctx['notes']['drone_pull'] = count
    pool.sort(key=lambda d: (not attacking(d), dist2(d, center), d['tag']))
    pulled = []
    for d in pool[:count]:
        victim = nearest(lings, d)
        if dist2(victim, d) <= 9:
            command(ctx, state, out, d, 'attack', unit_target(victim), True)
        else:
            command(ctx, state, out, d, 'attack', point_of(nearest(lings, d)), False)
        hold_unit(ctx, d, 'drone_pull')
        pulled.append(d['tag'])
    return pulled


def attacking(unit):
    """The unit's current order is an attack."""
    return any(o['ability_id'] in [23, 3674] for o in unit['orders'][:1])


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
        if d['orders'] and not d['is_idle'] and not attacking(d):
            # T5: a Drone released from the defence still has its attack order and goes back to mining.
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
    """Transfuse in a fight; T1: also Queens and Lurkers between fights, so they meet the next wave healed."""
    if queen['energy'] < 50:
        return False
    fighting = any(threat_to_ground(e) and dist2(e, queen) <= 196 for e in obs['enemy_units'])
    hurt = []
    for u in grid_query(ctx['grid'], queen, 7 if fighting else 10):
        if u['tag'] == queen['tag'] or u['is_structure'] or str(u['tag']) in state['transfuse_lock']:
            continue
        missing = u['health_max'] - u['health']
        if fighting:
            wanted = (u['unit_type'] in MOBILE or u['unit_type'] == QUEEN) and hp_frac(u) < TRANSFUSE_HP and missing >= 70
        else:
            wanted = u['unit_type'] in [QUEEN, LURKER, LURKER_BURROWED] and missing >= 90
        if wanted:
            hurt.append(u)
    if not hurt:
        return False
    pick = min(hurt, key=lambda u: (u['unit_type'] not in [QUEEN, LURKER, LURKER_BURROWED], hp_frac(u), u['tag']))
    if cast(ctx, out, queen, TRANSFUSE, unit_target(pick)):
        state['transfuse_lock'][str(pick['tag'])] = state['now']
        return True
    return False


def queen_fight(obs, state, ctx, out, queen, anchors):
    """Fight enemies close to the queen that are within 15 of one of the points it protects."""
    enemies = [e for e in obs['enemy_units'] if weight(e) > 0 and dist2(e, queen) <= 196
               and any(dist2(e, a) <= 225 for a in anchors)]
    if not enemies:
        return False
    in_range = [e for e in enemies if dist2(e, queen) <= (64 if e['is_flying'] else 36) and e['unit_type'] not in UNTARGETABLE]
    if in_range:
        pick = min(in_range, key=lambda e: (TARGET_PRIORITY.get(e['unit_type'], 4), e['health'], e['tag']))
        command(ctx, state, out, queen, 'attack', unit_target(pick), False)
    else:
        command(ctx, state, out, queen, 'attack', point_of(nearest(enemies, queen)), False)
    return True


def guarded_base(obs, ctx):
    """T1: the ready resource base nearest the enemy among those near our start (staging is in front of it)."""
    start = obs['map']['start']
    enemy = enemy_start(obs)
    reach = QUEEN_POST_HOME_RADIUS * QUEEN_POST_HOME_RADIUS
    bases = [b for b in ctx['bases'] if b['ready'] and b['resource'] and dist2(b, start) <= reach]
    if not bases:
        return None
    return min(bases, key=lambda b: (dist2(b, enemy), b['tag']))


def queen_guard_active(state):
    """T1: rush games from the first Queen (parent: only until 7:20); all games from QUEEN_POST_FROM."""
    if state['now'] >= QUEEN_POST_UNTIL:
        return False
    return rush_branch(state) or state['now'] >= QUEEN_POST_FROM


def queen_guard_point(obs, state, ctx):
    """T1: the point 4 in front of the guarded base, inside the army's gather formation."""
    if not queen_guard_active(state):
        return None
    front = guarded_base(obs, ctx)
    if front is None:
        return None
    return toward(obs, front, enemy_start(obs), 4, 0)


def keeper_queen(obs, state, ctx):
    """T1: with three or more Queens the one assigned to the main stays there to inject (not in the
    first minutes of a rush game, when every Queen holds the natural)."""
    queens = ready_units(ctx, QUEEN)
    if len(queens) < 3 or (rush_branch(state) and state['now'] < RUSH_QUEEN_GUARD_UNTIL):
        return None
    main = nearest(ctx['towns'], obs['map']['start'])
    if main is None:
        return None
    for q in queens:
        if state['queen_home'].get(str(q['tag'])) == main['tag']:
            return q['tag']
    return None


def queen_post(obs, ctx, guard, index, count):
    """T1: posts in a line across the front, so one Baneling or bile does not hit every Queen."""
    lateral = (index - (count - 1) / 2) * QUEEN_POST_SPACING
    return toward(obs, guard, enemy_start(obs), 0, lateral)


def queen_support_goal(ctx, post):
    """T1: the threat point if the army is fighting there within reach of the post, else None."""
    threat = ctx['threat_point']
    if post is None or threat is None or ctx['threat_strength'] < QUEEN_SUPPORT_THREAT:
        return None
    if dist2(threat, post) > QUEEN_SUPPORT_RADIUS * QUEEN_SUPPORT_RADIUS:
        return None
    friends = sum(weight(u) for u in grid_query(ctx['grid'], threat, 13) if u['unit_type'] in MOBILE)
    if friends < QUEEN_SUPPORT_SHARE * ctx['threat_strength']:
        return None
    return threat


def queen_outnumbered(obs, state, ctx, queen, guard):
    """T5: before 5:00 a Queen must not meet a Zergling pack alone (game 12 lost two that way at 3:22-3:36)."""
    if guard is None or state['now'] >= 300:
        return False
    hostile = sum(weight(e) for e in obs['enemy_units'] if threat_to_ground(e)
                  and (dist2(e, queen) <= 196 or dist2(e, guard) <= 144))
    if hostile <= 0:
        return False
    friends = sum(weight(u) for u in grid_query(ctx['grid'], guard, 11) if u['unit_type'] in MOBILE or u['unit_type'] == QUEEN)
    if dist2(queen, guard) > 121:
        friends += weight(queen)
    return hostile > 1.6 * friends


def queen_fall_back(obs, state, ctx, out, queen):
    """T5: hold beside the mineral line of the nearest town; Drones help there; shoot what is in range."""
    town = nearest(ctx['towns'], queen)
    if town is None:
        return False
    enemies = [e for e in obs['enemy_units'] if weight(e) > 0 and dist2(e, queen) <= 36 and e['unit_type'] not in UNTARGETABLE]
    spot = toward(obs, town, mineral_centroid(ctx, town), 4, 0)
    if enemies and dist2(queen, spot) <= 25:
        pick = min(enemies, key=lambda e: (TARGET_PRIORITY.get(e['unit_type'], 4), e['health'], e['tag']))
        command(ctx, state, out, queen, 'attack', unit_target(pick), False)
    elif dist2(queen, spot) > 4:
        command(ctx, state, out, queen, 'move', spot, False)
    return True


def queen_energy_reserve(state, on_post):
    """T1: energy a Queen keeps for Transfuse. A rush game saves from the first Queen on (25 at birth, 50
    after 32 s, so one Transfuse exists at the 3:50 wave); posted Queens save more before the big wave."""
    if rush_branch(state) and state['now'] < RUSH_QUEEN_GUARD_UNTIL:
        return QUEEN_RESERVE
    if not on_post:
        return 0
    return QUEEN_RESERVE_PRE_WAVE if pre_wave(state) else QUEEN_RESERVE


def inject_wanted(state, ctx, queen, home, post):
    """T1: inject while larvae are short, keeping the Transfuse reserve; minerals, not larvae, limited the
    parent (10-20 idle larvae from 5:00 on). A posted Queen walks to a far base only in a larva emergency."""
    larvae = len(units_of(ctx, LARVA))
    if larvae < INJECT_EMERGENCY_LARVAE and not ctx['threat_point'] and not ctx['notes'].get('incoming'):
        return True
    if post is not None and dist2(home, post) > 144:
        if dist2(home, post) > INJECT_WALK * INJECT_WALK or ctx['threat_point'] or ctx['notes'].get('incoming'):
            return False
        if INJECT_WALK_UNTIL <= state['now'] < PRE_WAVE_UNTIL and not state['wave_met']:
            return False
    if queen['energy'] < 25 + queen_energy_reserve(state, post is not None):
        return False
    if post is None and state['now'] >= DRONE_RECOVERY_AT:
        return True
    return larvae < (INJECT_IDLE_LARVAE if post is None else INJECT_POST_LARVAE)


def creep_limit(state):
    """T2: Queen tumors per base; every tumor spreads by itself, so few are enough before the first wave."""
    return 2 if state['now'] < PRE_WAVE_FROM else 6


def queen_creep(obs, state, ctx, out, queen, home, energy_needed):
    """One tumor at a time per base toward staging. T2: counted only when the tumor itself is seen."""
    if home is None or home['build_progress'] < 1:
        return False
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
    if now < record['until'] or record['n'] >= creep_limit(state):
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


def queen_duties(obs, state, ctx, out, queen, home, post):
    """Inject, first tumor, anti-scout and further tumors in this order; True if the Queen got a command."""
    now = state['now']
    if has_order(queen, QUEEN_TUMOR) and not ctx['threat_point']:
        # T2: the Queen is walking to place a tumor; any other command would cancel it.
        hold_unit(ctx, queen, 'placing_tumor')
        return True
    reserve_energy = queen_energy_reserve(state, post is not None)
    creep_home = (home if post is None or home is None or dist2(home, post) <= 144 else None) or nearest(ctx['towns'], queen)
    planted = creep_home is not None and state['tumor_bases'].get(str(creep_home['tag']), {}).get('n', 0) > 0
    if not planted and queen_creep(obs, state, ctx, out, queen, creep_home, 25 + reserve_energy):
        return True
    if home is not None and home['build_progress'] >= 1 and 11 not in home['buff_ids'] and queen['energy'] >= 25 \
            and inject_wanted(state, ctx, queen, home, post):
        last = state['inject_at'].get(str(home['tag']), -999)
        if now - last >= 3:
            if dist2(queen, home) > 25:
                command(ctx, state, out, queen, 'move', toward(obs, home, queen, 3, 0), False)
                return True
            if cast(ctx, out, queen, INJECT, unit_target(home)):
                state['inject_at'][str(home['tag'])] = now
                return True
    if queen_anti_scout(obs, state, ctx, out, queen, home):
        return True
    return queen_creep(obs, state, ctx, out, queen, creep_home, max(25 if home is None else 50, 25 + reserve_energy))


def queen_actions(obs, state):
    """T1: posted Queens hold the line at the guarded base and join the army's fight; the others stay home."""
    ctx = obs['ctx']
    out = []
    assign_queens(obs, state, ctx)
    homes = state['queen_home']
    guard = queen_guard_point(obs, state, ctx)
    keeper = keeper_queen(obs, state, ctx)
    queens = ready_units(ctx, QUEEN)
    posted = [q['tag'] for q in queens if guard is not None and q['tag'] != keeper]
    ctx['notes']['posted_queens'] = len(posted)
    harassers = air_harassers(obs, ctx)
    for queen in queens:
        if not free(ctx, queen):
            continue
        key = str(queen['tag'])
        home = ctx['by_tag'].get(homes.get(key)) if key in homes else None
        post = queen_post(obs, ctx, guard, posted.index(queen['tag']), len(posted)) if queen['tag'] in posted else None
        if queen_transfuse(obs, state, ctx, out, queen):
            continue
        if hp_frac(queen) < 0.3 and any(threat_to_ground(e) and dist2(e, queen) <= 49 for e in obs['enemy_units']):
            refuge = nearest([t for t in ctx['towns'] if t['tag'] != (home['tag'] if home else 0)], queen) or obs['map']['start']
            command(ctx, state, out, queen, 'move', point_of(refuge), True)
            continue
        if queen_air_defense(obs, state, ctx, out, queen, harassers, post):
            continue
        if queen_outnumbered(obs, state, ctx, queen, post) and queen_fall_back(obs, state, ctx, out, queen):
            continue
        support = queen_support_goal(ctx, post)
        anchors = [home or nearest(ctx['towns_all'], queen) or queen] + ([post] if post else []) + ([support] if support else [])
        if queen_fight(obs, state, ctx, out, queen, anchors):
            continue
        if support is not None and dist2(queen, support) > 25:
            command(ctx, state, out, queen, 'attack', support, False)
            continue
        if post is not None and ctx['notes'].get('incoming') and dist2(queen, post) > 9:
            command(ctx, state, out, queen, 'move', post, False)
            continue
        if queen_duties(obs, state, ctx, out, queen, home, post):
            continue
        if post is not None:
            if dist2(queen, post) > QUEEN_POST_TOLERANCE * QUEEN_POST_TOLERANCE:
                command(ctx, state, out, queen, 'move', post, False)
            continue
        rest = home or nearest(ctx['towns'], queen)
        if rest is not None and dist2(queen, rest) > 64 and not queen['orders']:
            command(ctx, state, out, queen, 'move', toward(obs, rest, ctx['notes']['staging'], 3, 0), False)
    spread_tumors(obs, state, ctx, out)
    return result(state, out)


def air_harassers(obs, ctx):
    """Z2-C3: visible enemy air-to-ground units within AIR_HARASS_STRUCTURE_RADIUS of one of our structures (cached per tick).

    Game 02: four Banshees at 17-20 from the main Hatchery killed a Hatchery, a Warren and cancelled Lurker Dens for
    two minutes while the Queens' fight anchors (15 around home/post) never included them.
    """
    cached = ctx['notes'].get('air_harassers')
    if cached is not None:
        return cached
    structures = [u for u in obs['own_units'] if u['is_structure'] and u['tag'] != 0]
    r2 = AIR_HARASS_STRUCTURE_RADIUS * AIR_HARASS_STRUCTURE_RADIUS
    rows = []
    for e in obs['enemy_units']:
        if not e['is_flying'] or e['unit_type'] not in A2G_AIR or weight(e) <= 0:
            continue
        if any(dist2(e, s) <= r2 for s in structures):
            rows.append(e)
    ctx['notes']['air_harassers'] = rows
    return rows


def queen_air_defense(obs, state, ctx, out, queen, harassers, post):
    """Z2-C3: a Queen shoots an air-to-ground harasser near our structures within QUEEN_AIR_REACH of her.

    Not while an incoming ground wave is due at her post (she holds the line there). Unit target within QUEEN_AIR_SHOOT
    (Queen anti-air range 7 plus approach), else attack-move to the harasser. Returns True when the Queen is claimed.
    """
    if not harassers:
        return False
    if post is not None and ctx['notes'].get('incoming'):
        return False
    reach2 = QUEEN_AIR_REACH * QUEEN_AIR_REACH
    near = [e for e in harassers if dist2(e, queen) <= reach2]
    if not near:
        return False
    shoot2 = QUEEN_AIR_SHOOT * QUEEN_AIR_SHOOT
    in_range = [e for e in near if dist2(e, queen) <= shoot2]
    if in_range:
        pick = min(in_range, key=lambda e: (e['health'] + max(0, e.get('shield', 0)), e['tag']))
        command(ctx, state, out, queen, 'attack', unit_target(pick), False)
    else:
        command(ctx, state, out, queen, 'attack', point_of(nearest(near, queen)), False)
    hold_unit(ctx, queen, 'air_defense')
    ctx['notes']['queen_air_defense'] = ctx['notes'].get('queen_air_defense', 0) + 1
    return True


def hydra_air_defense(obs, state, ctx, out, army):
    """Z2-C3: up to HYDRA_AIR_HUNTERS free Hydralisks of a gathering army within HYDRA_AIR_REACH shoot each harasser.

    Stateless: the claim lasts one tick; when the harasser dies or leaves the structure radius they rejoin the formation.
    """
    if state['army_mode'] != 'gather':
        return 0
    harassers = air_harassers(obs, ctx)
    if not harassers:
        return 0
    hydras = [u for u in army if u['unit_type'] == 107 and free(ctx, u) and hp_frac(u) >= 0.3]
    reach2 = HYDRA_AIR_REACH * HYDRA_AIR_REACH
    shoot2 = HYDRA_AIR_SHOOT * HYDRA_AIR_SHOOT
    claimed = 0
    for e in sorted(harassers, key=lambda r: (r['health'] + max(0, r.get('shield', 0)), r['tag'])):
        pool = [h for h in hydras if free(ctx, h) and dist2(h, e) <= reach2]
        pool.sort(key=lambda h: (dist2(h, e), h['tag']))
        for h in pool[:HYDRA_AIR_HUNTERS]:
            goal = unit_target(e) if dist2(h, e) <= shoot2 else point_of(e)
            command(ctx, state, out, h, 'attack', goal, False)
            hold_unit(ctx, h, 'air_defense')
            claimed += 1
    if claimed:
        state['counts']['air_hunts'] += 1
    ctx['notes']['hydra_air_defense'] = claimed
    return claimed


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
    """C4: own weight / (enemy ground + air-to-ground air + 0.3 x other air + air-to-ground air we cannot cover).

    Parent: min(own/enemy, own_air/enemy_air), which was 0 for a Roach army facing one Liberator: seed 06 retreated
    40-51-unit armies (weight 90-115) from 1-3 Liberators at 935-1040 s. Medivacs, Vikings, Phoenixes, Ravens and
    Warp Prisms do not hurt a ground army by themselves; Battlecruisers or Carriers that nothing can shoot still
    count twice, so a large unanswered air fleet keeps the ratio low.
    """
    enemy_ground = 0
    enemy_a2g = 0
    enemy_other_air = 0
    for e in enemies:
        w = weight(e)
        if w <= 0 or e['unit_type'] in WORKER_TYPES:
            continue
        if e['is_flying']:
            if e['unit_type'] in A2G_AIR:
                enemy_a2g += w
            else:
                enemy_other_air += w
        elif attacks_ground(e['unit_type']):
            enemy_ground += w
    enemy_total = enemy_ground + enemy_a2g + 0.3 * enemy_other_air
    if enemy_total <= 0:
        return 99.0
    own_total = sum(weight(a) for a in allies)
    own_air = sum(weight(a) for a in allies if attacks_air(a['unit_type']))
    uncovered = max(0.0, enemy_a2g - own_air)
    return own_total / (enemy_total + uncovered)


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
        # Z2-C2: the trade samples belong to one attack only.
        state['attack_trace'] = []
        if state['army_mode'] == 'attack':
            state['attack_end'] = state['now']
        if state['army_mode'] == 'defend':
            # L5: defence batching/brace scalars belong to one defence only.
            state['defend_rally_since'] = None
            state['brace'] = False
            state['regroup_hub'] = None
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
    """S6: army supply for a normal launch; None while no launch is wanted (before LAUNCH_EARLIEST).

    A supply-maxed army still launches through the 'maxed' rule, and stale_force_due sends an army
    that has waited at home for STALE_FORCE_GATHER_SECONDS whatever was scouted.
    """
    now = state['now']
    if mirror_branch(state) and now < MIRROR_LAUNCH_UNTIL:
        # gen5 Z3: hold for the opponent's ~8:25 push (or launch with a clearly larger army).
        return MIRROR_LAUNCH_SUPPLY
    if now < FULL_LAUNCH_AT:
        # T4: the AI rebuilds ~5000 army value within a minute of its lost wave; we use that time for Drones.
        return None
    return LAUNCH_SUPPLY


def choose_target(obs, state, ctx, center):
    now = state['now']
    structs = [(k, r) for k, r in state['enemy_structs'].items()]
    if structs:
        towns = [(k, r) for k, r in structs if r['t'] in ENEMY_TOWNS]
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


def stale_force_due(state, ctx, supply):
    """L6: from STALE_FORCE_AT an army STALE_FORCE_GATHER_SECONDS after its last attack goes again.

    S6: the wait counts from the end of the last attack (0:00 if none), so short home alarms, which
    restart the gather mode, cannot keep postponing it (parent: time since entering gather).
    No enemy memory or scouting is required: targets fall back to remembered structures, then
    unsearched expansion sites. Never during a home threat or within 15 s of a retreat.
    """
    now = state['now']
    if now < STALE_FORCE_AT or ctx['threat_point'] or now - state['last_retreat'] < 15:
        return False
    if supply < STALE_FORCE_SUPPLY:
        return False
    return now - state['attack_end'] >= STALE_FORCE_GATHER_SECONDS and now - state['mode_at'] >= STALE_FORCE_REGROUP_SECONDS


def open_counter_window(state):
    """C7: after a won home defence against a big Terran/Protoss wave, gather mode may counterattack for a while.

    Parent: the counterattack was checked on the single tick the defence ended, while the retreating wave was still
    remembered; Terran/Protoss losses had 0-1 attacks per game.
    """
    if non_zerg_opponent(state) and state['now'] >= LAUNCH_EARLIEST and defence_wave_weight(state) >= WAVE_PEAK:
        state['counter_until'] = state['now'] + COUNTER_WINDOW_SECONDS


def counter_window_ready(state, supply, own, enemy_mem):
    """C7: launch inside the window with COUNTERATTACK_SUPPLY and remembered enemy army below COUNTER_WINDOW_SHARE of ours."""
    until = state.get('counter_until')
    if until is None:
        return False
    now = state['now']
    if now >= until:
        state['counter_until'] = None
        return False
    if now - state['last_retreat'] < 15:
        return False
    return supply >= COUNTERATTACK_SUPPLY and enemy_mem < COUNTER_WINDOW_SHARE * own


def maxed_launch_supply(state):
    """SA-S8: hatched army supply for a launch of a supply-full army.

    At 180 used supply up to half of the army can still be eggs. Over 32 games attacks launched with less than
    60 hatched army supply lost 0.67-0.77 per value killed, those with 75 or more 0.44-0.62; eggs need 19-24 s.
    """
    if state['now'] >= REGROUP_FROM and state['now'] - state['mode_at'] < MAXED_WAIT_SECONDS:
        return MAXED_LAUNCH_SUPPLY
    return MAXED_LAUNCH_MINIMUM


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
            state['wave_peak'] = ctx['notes'].get('incoming_total', 0)
            enter_mode(state, 'defend', 'home_threat')
            return
    if mode == 'defend':
        state['defend_peak'] = max(state['defend_peak'], ctx['threat_strength'])
        state['wave_peak'] = max(state.get('wave_peak', 0), ctx['notes'].get('incoming_total', 0))
        if threat or now - state['threat_last'] < 5:
            return
        note_wave_met(state)
        counter_supply = COUNTERATTACK_SUPPLY if now >= FULL_LAUNCH_AT else LAUNCH_SUPPLY
        # Z4-C1: during the hold only the beaten big wave (wave_met) earns a counterattack, not a small raid.
        if now >= LAUNCH_EARLIEST and supply >= counter_supply and enemy_mem < 0.4 * own and state['defend_peak'] >= 6 \
                and not hold_for_wave(state):
            enter_mode(state, 'attack', 'counterattack_after_defense')
            state['launch_supply'] = supply
            state['target'] = None
            state['counter_until'] = None
            return
        open_counter_window(state)
        enter_mode(state, 'gather', 'threat_cleared')
        return
    if mode == 'gather':
        staging = ctx['notes']['staging']
        threshold = attack_threshold(obs, state)
        banked = obs['supply_used'] >= BANKED_ATTACK_SUPPLY and obs['minerals'] >= BANKED_ATTACK_MINERALS
        # T4: a maxed army also waits for the big wave at home, where Queens, Lurkers and creep fight with it.
        maxed = (obs['supply_used'] >= 180 or banked) and not pre_wave(state)
        required = 1.4 if now < state['caution_until'] else 1.2
        gate = late_attack_gate(obs, state, ctx, own, enemy_mem, required)
        ready = (threshold is not None and supply >= threshold and own >= required * enemy_mem and gate) or (maxed and supply >= maxed_launch_supply(state))
        if now < 315 and not maxed:
            ready = False
        if now - state['last_retreat'] < 15:
            ready = False
        holding = hold_for_wave(state)
        ctx['notes']['hold_for_wave'] = holding
        if holding:
            # Z4-C1: the army waits at the front base for the AI's wave instead of attacking into it.
            if ready:
                state['hold_blocked_at'] = now
                state['counts']['hold_blocks'] += 1
            ready = False
        air_blocked = False
        if state['flags']['air'] and enemy_mem > 0:
            anti_air = sum(weight(u) for u in army if attacks_air(u['unit_type']))
            # C4: every air-to-ground type (parent: Mutalisk, Brood Lord, Viper only).
            air_enemy = sum(r['w'] for r in state['enemy_units'].values() if r['fly'] and r['t'] in A2G_AIR)
            if anti_air < 0.8 * air_enemy:
                ready = False
                air_blocked = True
        if not ready and not air_blocked and counter_window_ready(state, supply, own, enemy_mem):
            state['launch_supply'] = supply
            state['target'] = None
            state['counter_until'] = None
            enter_mode(state, 'attack', 'counter_window')
            return
        if ready:
            near = sum(ARMY_SUPPLY.get(u['unit_type'], 0) for u in within(army, staging, 14))
            if near >= 0.6 * supply or now - state['mode_at'] >= 12 or maxed:
                state['launch_supply'] = supply
                state['target'] = None
                enter_mode(state, 'attack', 'threshold_met')
                return
        if not air_blocked and not holding and stale_force_due(state, ctx, supply):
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
        if losing_trade(obs, state, ctx, army, center):
            state['caution_until'] = now + 60
            state['counts']['bleed_retreats'] += 1
            enter_mode(state, 'retreat', 'losing_trade')
            return
        return
    if mode == 'retreat':
        staging = ctx['notes']['staging']
        near = sum(ARMY_SUPPLY.get(u['unit_type'], 0) for u in within(army, staging, 15))
        if near >= 0.6 * max(1, supply) or now - state['mode_at'] >= 20:
            enter_mode(state, 'gather', 'retreat_complete')


def trade_enemy_weight(obs, state, center):
    """Z2-C2: visible (and 3-s remembered) enemy combat weight within TRADE_ENEMY_RADIUS of the army centre.

    Static defence counts (weight() is 0 for other structures); workers count at their small weight. Radius 20, not
    the ratio's 14: in game 10 the sieged tanks and bio that killed the army stood 15-20 from its centre.
    """
    return sum(weight(e) for e in local_enemies(obs, state, center, TRADE_ENEMY_RADIUS))


def losing_trade(obs, state, ctx, army, center):
    """Z2-C2: whether the ongoing attack loses decisively: own weight fell >= TRADE_OWN_LOSS of the window maximum
    while the visible enemy keeps >= TRADE_ENEMY_SHARE of our remaining weight and lost <= TRADE_ENEMY_LOSS_FACTOR of
    our loss fraction. One [t, own, enemy] sample per TRADE_SAMPLE_SECONDS for the last TRADE_WINDOW seconds (<= 11).

    The unit weights under-rate stimmed bio with Medivacs and sieged tanks: game 10's local ratio read 1.5-5.6 while 51
    units fell to 19 in 11 s, and the parent retreated only at 11 units.
    """
    now = state['now']
    trace = state['attack_trace']
    own = sum(weight(u) for u in army)
    enemy = trade_enemy_weight(obs, state, center)
    if not trace or now - trace[-1][0] >= TRADE_SAMPLE_SECONDS:
        trace.append([now, own, enemy])
    trace = [row for row in trace if now - row[0] <= TRADE_WINDOW]
    state['attack_trace'] = trace
    ctx['notes']['trade_samples'] = len(trace)
    if not trace or now - trace[0][0] < TRADE_MIN_SPAN:
        return False
    own_max = max(row[1] for row in trace)
    enemy_max = max(row[2] for row in trace)
    if own_max <= 0 or enemy_max <= 0:
        return False
    own_loss = (own_max - own) / own_max
    enemy_loss = (enemy_max - enemy) / enemy_max
    ctx['notes']['trade'] = [round(own_loss, 2), round(enemy_loss, 2), round(own, 1), round(enemy, 1)]
    return own_loss >= TRADE_OWN_LOSS and enemy >= TRADE_ENEMY_SHARE * own and \
        enemy_loss <= TRADE_ENEMY_LOSS_FACTOR * own_loss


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
        if e.get('memory') or e['unit_type'] in UNTARGETABLE:
            # Remembered (not currently visible) units cannot be a unit-target order; C6: nor a Disruptor ball.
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
    # C6: a Liberator in AG mode (734) is a stationary flying target the bile can hit.
    in_range = [e for e in enemies if dist2(e, unit) <= 81 and (not e['is_flying'] or e['unit_type'] == 734)]
    if not in_range:
        return False
    best = None
    best_rank = None
    for e in in_range:
        still = state['enemy_still'].get(str(e['tag']))
        stationary = e['is_structure'] or (still is not None and state['now'] - still >= 1.0)
        cluster = len([o for o in in_range if dist2(o, e) <= 4])
        if e['unit_type'] in STATIC_DEFENSE:
            # C6: Cannons, Bunkers, Planetary Fortresses and Turrets too (parent: Spine/Spore).
            rank = 0
        elif e['unit_type'] in BILE_PRIORITY:
            # C6: burrowed Zerg plus sieged Tanks, Liberators in AG mode, Disruptors, High Templar, Thors.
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
    if dodge_disruptor(obs, state, ctx, out, unit):
        return True
    if unit['unit_type'] not in [107, 105, QUEEN]:
        return False
    banes = [e for e in enemies if e['unit_type'] == 9 and dist2(e, unit) <= 12.25]
    if not banes:
        return False
    return command(ctx, state, out, unit, 'move', toward(obs, unit, centroid(banes, unit), -4, 0), True)


def dodge_disruptor(obs, state, ctx, out, unit):
    """C6: step away from a visible Purification Nova ball (unit 733) before it detonates (145 damage, radius 1.5).

    Disruptors fought in seeds 04, 09, 14 and 17. Burrowed Lurkers stay (they are handled by the Lurker leaf).
    """
    if unit['unit_type'] in LURKER_TYPES:
        return False
    limit = DISRUPTOR_DODGE * DISRUPTOR_DODGE
    balls = [e for e in obs['enemy_units'] if e['unit_type'] == 733 and dist2(e, unit) <= limit]
    if not balls:
        return False
    return command(ctx, state, out, unit, 'move', toward(obs, unit, centroid(balls, unit), -5, 0), True)


def escort_army(ctx, state, out, unit, enemies):
    """SA-S7: a Corruptor without a flying target stays behind the army instead of leading into its enemies."""
    if unit['unit_type'] != 112 or any(e['is_flying'] and weight(e) > 0 for e in enemies):
        return False
    anchor = ctx['notes'].get('army_center') or ctx['notes']['staging']
    if dist2(unit, anchor) > 9:
        command(ctx, state, out, unit, 'move', anchor, False)
    return True


def ultralisk_fight(obs, state, ctx, out, unit, enemies, fight_point):
    """Z5-C3: Ultralisk control. A melee unit with cleave gains nothing from the ranged focus/overkill budget and loses
    time chasing a chosen target, so it attack-moves into the visible ground enemy it can reach first.

    The goal is the nearest visible ground combat enemy (not air: Ultralisks cannot hit it), else the fight point;
    the attack-move order lets the engine pick targets on the way, and command() suppresses repeated orders.
    """
    ground = [e for e in enemies if not e.get('memory') and not e['is_flying'] and weight(e) > 0
              and e['unit_type'] not in UNTARGETABLE]
    goal = point_of(nearest(ground, unit)) if ground else fight_point
    ground_tags = [e['tag'] for e in ground]
    for o in unit['orders'][:1]:
        target = o.get('target') or {}
        if o['ability_id'] in [23, 3674] and ((target.get('kind') == 'unit' and target.get('tag') in ground_tags) or
                                               (target.get('kind') == 'point' and same_point(target, goal, ULTRA_RETARGET))):
            # Already attacking a combat unit, or attack-moving close to the same goal: a new order would only reset it.
            hold_unit(ctx, unit, 'ultra_engaged')
            return False
    return command(ctx, state, out, unit, 'attack', goal, False)


def fight_unit(obs, state, ctx, out, unit, enemies, fight_point, budget):
    if not free(ctx, unit):
        return
    if escort_army(ctx, state, out, unit, enemies):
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
    if unit['unit_type'] == ULTRALISK:
        ultralisk_fight(obs, state, ctx, out, unit, enemies, fight_point)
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


def remembered_threat(state, ctx, threat):
    """SA-S8: ground-capable enemies near the threat seen in the last REGROUP_THREAT_MEMORY (_AWAY) seconds.

    The visible part of one army jumped between 16 and 68 within 10 s (game 05), so it cannot decide alone.
    Units that were last seen where we can see now are left out, so kills do not count as a threat.
    """
    total = 0
    memory = REGROUP_THREAT_MEMORY if state['regroup_hub'] is None else REGROUP_THREAT_MEMORY_AWAY
    for rec in state['enemy_units'].values():
        if rec['seen'] != state['now'] and grid_query(ctx['grid'], rec, REGROUP_SIGHT):
            # Its last position is in our sight and it is not there: killed or moved, not a hidden enemy.
            continue
        if state['now'] - rec['seen'] <= memory and rec['t'] not in WORKER_TYPES and attacks_ground(rec['t']) \
                and dist2(rec, threat) <= REGROUP_THREAT_RADIUS * REGROUP_THREAT_RADIUS:
            total += rec['w']
    return total


def regroup_base(obs, state, ctx, threat):
    """SA-S8: the safe base on the way from our start to the threat; kept while it stays safe."""
    far = REGROUP_HUB_DISTANCE * REGROUP_HUB_DISTANCE
    start = obs['map']['start']
    safe = [b for b in ctx['bases'] if b['ready'] and b['threat'] <= 3 and dist2(b, threat) >= far
            and dist2(b, start) < dist2(threat, start)]
    for b in safe:
        if b['tag'] == state['regroup_hub']:
            return b
    if not safe:
        return None
    return min(safe, key=lambda b: (dist(b, threat) + 0.7 * dist(b, start), b['tag']))


def largest_group_weight(units, reach):
    """Weight of the strongest group: units within sqrt(reach) of one of them."""
    rows = [(u, weight(u)) for u in units]
    best = 0
    for center in units:
        best = max(best, sum(row[1] for row in rows if dist2(row[0], center) <= reach))
    return best


def update_regroup(obs, state, ctx, defenders, threat, threat_w, engaged_w):
    """SA-S8: whether the army gathers at a safe base before it fights for an outlying one. Returns the base.

    Evidence: games 02 (22:36-25:00, base (128,144)) and 05 (22:37-25:00, base (68,42)) of gen2 sent every
    new unit alone into an army of weight 40-90 for two minutes: 34350 and 25200 value died at less than 0.7
    of the local enemy strength, 0-4200 in the fourteen other games. The batching rule released at 8 supply.
    """
    weight_near = max(threat_w, remembered_threat(state, ctx, threat))
    ctx['notes']['regroup_threat'] = round(weight_near, 1)
    if state['now'] < REGROUP_FROM or weight_near < REGROUP_MIN_THREAT:
        state['regroup_hub'] = None
        return None
    hub = regroup_base(obs, state, ctx, threat)
    if hub is None:
        state['regroup_hub'] = None
        return None
    reach = REGROUP_GROUP_RADIUS * REGROUP_GROUP_RADIUS
    if state['regroup_hub'] is None:
        together = largest_group_weight(defenders, reach)
        ctx['notes']['regroup_gathered'] = round(together, 1)
        if max(together, engaged_w) >= REGROUP_ENTER_RATIO * weight_near:
            return None
        state['counts']['regroups'] += 1
    else:
        rally = toward(obs, hub, threat, 5, 0)
        gathered = sum(weight(u) for u in defenders if dist2(u, rally) <= reach)
        needed = REGROUP_FULL_RATIO if obs['supply_used'] >= REGROUP_FULL_SUPPLY else REGROUP_EXIT_RATIO
        ctx['notes']['regroup_gathered'] = round(gathered, 1)
        if max(gathered, engaged_w) >= needed * weight_near:
            state['regroup_hub'] = None
            state['fallback'] = None
            return None
    state['regroup_hub'] = hub['tag']
    state['fallback'] = {'tag': hub['tag'], 'until': state['now'] + REGROUP_STAGING_SECONDS}
    return hub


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
    hub = None if core else update_regroup(obs, state, ctx, defenders, threat, threat_w, engaged_w)
    if core:
        state['regroup_hub'] = None
    if hub is not None:
        brace_point = toward(obs, hub, threat, 5, 0)
    release = staged_supply >= DEFEND_BATCH_SUPPLY or engaged_w >= DEFEND_ENGAGED_RATIO * threat_w or waited
    plan = {'threat': threat, 'brace': brace or hub is not None, 'regroup': hub is not None, 'brace_point': brace_point, 'release': release,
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
        if u['unit_type'] == LURKER_BURROWED:
            leave = mode == 'retreat'
            if not leave and not near_hold and not near_struct and now - record['quiet'] >= LURKER_QUIET_SECONDS:
                slack = LURKER_DEFEND_SLACK if mode == 'defend' else LURKER_FOLLOW_SLACK
                leave = dist2(u, goal) > slack * slack
            if leave:
                lurker_cast(state, ctx, out, u, UNBURROW_LURKER, record)
            else:
                hold_unit(ctx, u, 'lurker_hold')
            continue
        dig = mode != 'retreat' and (near_burrow or near_struct)
        if not dig and mode == 'gather' and not near_quiet:
            dig = at_formation_point(state, u, goal)
        if dig:
            lurker_cast(state, ctx, out, u, BURROW_LURKER, record)
            continue
        if dist2(u, goal) > 4:
            if not command(ctx, state, out, u, 'move', goal, mode == 'retreat'):
                hold_unit(ctx, u, 'lurker_move')
        else:
            hold_unit(ctx, u, 'lurker_idle')


def leaves_lost_fight(ctx, unit, near, rally):
    """SA-S8: while the army regroups, a unit walks to the rally point if its own surroundings are outnumbered."""
    if dist2(unit, rally) <= 196:
        return False
    friends = sum(weight(a) for a in grid_query(ctx['grid'], unit, 10)
                  if a['unit_type'] in MOBILE or a['unit_type'] in [QUEEN, 98])
    return friends < REGROUP_LEAVE_RATIO * sum(weight(e) for e in near)


def control_defense(obs, state, ctx, out, army, budget):
    """L5: defend mode: fight what is close, otherwise brace, batch or join the threat."""
    plan = ctx['notes'].get('defense')
    threat = ctx['threat_point'] or ctx['notes']['staging']
    enemies = ctx['threats'] or local_enemies(obs, state, threat, 18)
    for u in army:
        if not free(ctx, u):
            continue
        near = [e for e in enemies if dist2(e, u) <= 144] + detector_targets(obs, ctx, u, 9)
        if near and plan is not None and plan['regroup'] and leaves_lost_fight(ctx, u, near, plan['brace_point']):
            command(ctx, state, out, u, 'move', plan['brace_point'], False)
            continue
        if near:
            fight_unit(obs, state, ctx, out, u, near, point_of(nearest(near, u)), budget)
            continue
        goal = defense_goal(obs, state, ctx, u, plan)
        if plan is not None and plan['brace'] and dist2(u, goal) <= 16:
            continue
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
        if index == 1 and len(overseers) >= 2 and (mode == 'attack' or (state['flags'].get('cloak') and mode != 'defend')):
            # C5: with cloak known the second Overseer covers the mineral line of the most recently threatened base.
            guard = cloak_guard_town(ctx, home) if state['flags'].get('cloak') else home
            spot = toward(obs, guard, mineral_centroid(ctx, guard), 2, 0)
            if dist2(o, spot) > 9:
                command(ctx, state, out, o, 'move', spot, False)
            continue
        goal = staging if mode in ['gather', 'retreat'] else toward(obs, center, staging, 3, 0)
        if mode == 'defend' and ctx['threat_point']:
            goal = toward(obs, ctx['threat_point'], staging, 3, 0)
        if dist2(o, goal) > 9:
            command(ctx, state, out, o, 'move', goal, False)


def cloak_guard_town(ctx, home):
    """C5: the ready base with the largest current threat (the main when none is threatened)."""
    threatened = [b for b in ctx['bases'] if b['ready'] and b['threat'] > 0]
    if not threatened:
        return home
    best = max(threatened, key=lambda b: (b['threat'], -b['tag']))
    return ctx['by_tag'].get(best['tag']) or home


def raid_start_allowed(state):
    """F10: a raid leaves only while the main attack has lasted RAID_ATTACK_SECONDS, in no other army mode.

    A gathering army of 70 supply exists since gen3 before the AI's big wave, so six of its Roaches walked into
    that wave or died at an enemy base while the rest defended (ten raids, 4600 value lost, 1275 killed).
    """
    if state['army_mode'] != 'attack' or state['now'] < state['raid_after']:
        return False
    return state['now'] - state['mode_at'] >= RAID_ATTACK_SECONDS


def raid_actions(obs, state, ctx, out, army):
    now = state['now']
    raid = state['raid']
    if raid is None:
        if not raid_start_allowed(state):
            return
        supply = sum(ARMY_SUPPLY.get(u['unit_type'], 0) for u in army)
        if supply < 70:
            return
        towns = [(k, r) for k, r in state['enemy_structs'].items() if r['t'] in ENEMY_TOWNS]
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
    ctx['notes']['own_lurkers'] = own_lurker_count(ctx)
    army = army_units(ctx, state)
    main = [u for u in army if state['roles'].get(str(u['tag'])) == 'army'] or army
    center = army_center(main, ctx['notes']['staging'])
    ctx['notes']['army_center'] = center
    update_army_mode(obs, state, ctx, main, center)
    assign_army_roles(obs, state, ctx)
    army = army_units(ctx, state)
    plan_defense(obs, state, ctx, army)
    main = [u for u in army if state['roles'].get(str(u['tag'])) == 'army'] or army
    lurker_actions(obs, state, ctx, out, army_center(main, ctx['notes']['staging']))
    raid_actions(obs, state, ctx, out, army)
    hunt_actions(obs, state, ctx, out, army)
    army = army_units(ctx, state)
    deny_enemy_scouts(obs, state, ctx, out, army)
    # Z2-C3: gathering Hydralisks shoot Banshees/Oracles/Liberators over our structures before the formation pulls them back.
    hydra_air_defense(obs, state, ctx, out, army)
    main = [u for u in army if state['roles'].get(str(u['tag'])) == 'army'] or army
    center = army_center(main, ctx['notes']['staging'])
    control_army(obs, state, ctx, out, army, center)
    overseer_actions(obs, state, ctx, out, center)
    return result(state, out)


CONDITIONS = {}
ACTIONS = {'observe_world': observe_world, 'plan_strategy': plan_strategy, 'macro_actions': macro_actions,
           'worker_actions': worker_actions, 'queen_actions': queen_actions, 'scout_actions': scout_actions,
           'army_actions': army_actions}
