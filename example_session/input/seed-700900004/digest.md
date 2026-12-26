# seed-700900004: P1 (stage2-run1-gen5) vs P2 (computer CheatInsane); P1 Victory at 13:00
P1 (stage2-run1-gen5): supply>=190 never; hatcheries started 2 (1:11, 5:31), bases at end 3; peak army value 5200 at 12:59; peak bank 55m/687g at 8:06; army value killed/lost 10225/6025
P2 (computer CheatInsane): supply>=190 never; hatcheries started 4 (1:41, 6:22, 8:47, 10:05), bases at end 0; peak army value 1950 at 6:04; peak bank 1698m/574g at 10:00; army value killed/lost 6025/10225
Structures destroyed by P1: 30 worth 4400 (Hatchery 7:21, Extractor 7:46, Hatchery 7:55, Extractor 9:58, Hatchery 10:07 ...)
Structures destroyed by P2: 0 worth 0
Engagements: 4 (P1 lost less value in 4); first at 3:50

## Every 2 min (army-value = resource value of living army units)
time | P1 workers supply army-value bank(m/g) bases | P2 same
0:00 | 8 9/12 0 0/0 1 | 8 8/12 0 50/0 1
2:00 | 17 17/20 0 15/52 2 | 14 20/20 150 71/140 2
4:00 | 19 34/40 675 45/289 2 | 18 36/48 800 189/336 2
6:00 | 28 64/72 1825 35/399 3 | 33 62/72 1950 434/501 2
8:00 | 31 82/92 2600 55/687 3 | 37 62/76 1250 1072/374 1
10:00 | 32 92/100 3900 95/181 3 | 29 49/72 675 1698/574 2
12:00 | 29 88/108 4000 95/583 3 | 22 22/40 0 1121/344 0
13:00 | 29 106/108 5200 40/418 3 | 15 15/16 0 1121/344 0

## Army composition
time | P1 living army units | P2 living army units
5:00 | 7 Zergling, 5 Roach, 2 Queen | 19 Zergling, 12 Baneling, 1 Queen
10:00 | 7 Roach, 6 Hydralisk, 4 Lurker, 3 Queen, 3 Zergling, +2 other | 4 Zergling, 2 Infestor, 1 Queen
13:00 | 11 Hydralisk, 9 Roach, 5 Lurker, 3 Queen, 2 Ravager, +1 other | -

## Largest engagements
# start-end | where | P1 lost value: units | P2 lost value: units | P1 policy mode at start | replay.jsonl line
1. 3:50-3:59 | P1 base (31,113) | 175: 7 Zergling | 725: 8 Zergling, 7 Baneling | None/None | L56
2. 6:16-6:32 | P1 base (58,111) | 450: 6 Zergling, 3 Roach | 1775: 19 Zergling, 12 Baneling, 4 Roach | None/None | L57
3. 7:01-9:29 | P2 base (144,58) | 2550: 19 Roach, 2 Zergling, 2 Hydralisk, +2 other | 5875: 14 Zergling, 11 Roach, 11 Hydralisk, +19 other | None/None | L58
4. 9:50-13:00 | P2 main (142,33) | 2900: 14 Roach, 8 Hydralisk, 4 Zergling, +1 other | 8825: 14 Zergling, 13 Drone, 6 Roach, +48 other | None/None | L59

## Tech (structure starts; Lair/Hive done)
P1: Extractor 1:14, SpawningPool 2:03, RoachWarren 2:55, SpineCrawler 3:04, EvolutionChamber 6:43, Lair 6:51, HydraliskDen 6:57, LurkerDen 8:09, SporeCrawler 10:20; upgrades done by 10:00/15:00/end: 1/1/1
P2: SpawningPool 0:54, Extractor 0:55, BanelingNest 2:24, RoachWarren 4:24, Lair 5:31, HydraliskDen 5:33, InfestationPit 5:36, EvolutionChamber 6:37, SpineCrawler 7:01, LurkerDen 7:08, SporeCrawler 10:01; upgrades done by 10:00/15:00/end: 2/2/2

Source: engine replay, both players, including what the policy did not see. More: python replay_report.py --help
