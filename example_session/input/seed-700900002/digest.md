# seed-700900002: P1 (stage2-run1-gen5) vs P2 (computer CheatInsane); P1 Defeat at 12:13
P1 (stage2-run1-gen5): supply>=190 never; hatcheries started 2 (1:11, 7:35), bases at end 0; peak army value 3475 at 9:31; peak bank 210m/631g at 7:30; army value killed/lost 4025/8525
P2 (computer CheatInsane): supply>=190 at 12:01; hatcheries started 5 (1:41, 6:33, 7:53, 9:49, ...), bases at end 6; peak army value 8025 at 12:13; peak bank 2976m/1709g at 12:13; army value killed/lost 8525/4025
Structures destroyed by P1: 0 worth 0
Structures destroyed by P2: 10 worth 1950 (SpineCrawler 3:55, Hatchery 10:10, SpineCrawler 11:07, Extractor 11:41, Hatchery 11:55 ...)
Engagements: 6 (P1 lost less value in 2); first at 3:49

## Every 2 min (army-value = resource value of living army units)
time | P1 workers supply army-value bank(m/g) bases | P2 same
0:00 | 8 9/12 0 0/0 1 | 8 8/12 0 50/0 1
2:00 | 17 17/20 0 10/52 2 | 15 20/20 50 77/140 2
4:00 | 18 30/40 375 30/348 2 | 18 34/48 850 324/336 2
6:00 | 25 52/56 1275 75/720 2 | 30 58/64 1900 370/404 2
8:00 | 25 58/80 1425 40/575 3 | 42 84/92 2125 361/449 4
10:00 | 24 50/100 1425 45/140 3 | 66 132/136 3925 646/1135 5
12:00 | 9 9/72 100 25/15 0 | 75 190/196 7875 2401/1149 6

## Army composition
time | P1 living army units | P2 living army units
5:00 | 4 Roach, 1 Zergling, 1 Queen | 17 Zergling, 12 Baneling, 1 Queen
10:00 | 4 Queen, 4 Hydralisk, 1 Zergling | 11 Roach, 5 Hydralisk, 4 Zergling, 3 Queen, 3 Infestor, +2 other
12:13 | - | 17 Roach, 10 Hydralisk, 5 Queen, 5 Infestor, 4 Ravager, +9 other

## Largest engagements
# start-end | where | P1 lost value: units | P2 lost value: units | P1 policy mode at start | replay.jsonl line
1. 6:21-6:30 | P1 base (31,113) | 500: 5 Roach | 1125: 12 Baneling, 9 Zergling | None/None | L55
2. 7:12-7:35 | P2 base (117,60) | 1350: 11 Roach, 2 Zergling, 1 Ravager | 800: 8 Zergling, 3 Roach, 2 Hydralisk | None/None | L56
3. 9:33-10:18 | P1 side (71,98) | 3075: 18 Roach, 2 Ravager, 2 Hydralisk, +4 other | 875: 7 Zergling, 7 Roach | None/None | L57
4. 10:40-11:22 | P1 base (31,113) | 2925: 9 Hydralisk, 8 Roach, 3 Queen, +3 other | 1375: 8 Roach, 2 Hydralisk, 1 Zergling, +1 other | None/None | L58
5. 11:26-12:13 | P1 base (31,113) | 2800: 15 Drone, 2 Hydralisk, 2 Roach, +8 other | 150: 1 Hydralisk | None/None | L59
(1 smaller engagements omitted; replay_report.py fights lists all)

## Tech (structure starts; Lair/Hive done)
P1: Extractor 1:14, SpawningPool 2:02, RoachWarren 2:57, SpineCrawler 3:06, Lair 8:20, HydraliskDen 8:23; upgrades done by 10:00/15:00/end: 0/0/0
P2: SpawningPool 0:55, Extractor 0:55, BanelingNest 2:24, RoachWarren 4:23, Lair 5:29, HydraliskDen 5:32, InfestationPit 5:46, EvolutionChamber 6:30, SpineCrawler 7:27, SporeCrawler 8:32, Spire 9:45, LurkerDen 9:54, Hive 10:43, Lair 11:43, UltraliskCavern 11:45; upgrades done by 10:00/15:00/end: 7/11/11

Source: engine replay, both players, including what the policy did not see. More: python replay_report.py --help
