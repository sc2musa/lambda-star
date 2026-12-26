# seed-700900011: P1 (stage2-run1-gen5) vs P2 (computer CheatInsane); P1 Victory at 27:38
P1 (stage2-run1-gen5): supply>=190 at 14:03; hatcheries started 10 (1:10, 4:23, 8:22, 9:01, ...), bases at end 9; peak army value 10425 at 27:30; peak bank 5025m/3104g at 27:38; army value killed/lost 63300/49625
P2 (computer CheatInsane): supply>=190 at 10:00; hatcheries started 13 (1:38, 5:20, 6:39, 8:00, ...), bases at end 0; peak army value 10500 at 13:06; peak bank 17740m/16192g at 22:01; army value killed/lost 49625/63300
Structures destroyed by P1: 131 worth 14750 (SporeCrawler 13:22, SporeCrawler 13:24, SporeCrawler 13:27, SpineCrawler 13:28, SpineCrawler 13:29 ...)
Structures destroyed by P2: 2 worth 600 (Hatchery 8:54, Hatchery 19:05)
Engagements: 30 (P1 lost less value in 22); first at 8:54
P1 policy after reaching 190 supply: >=half the army in the enemy half 83% of samples; modes None 100% (army_activity.jsonl)

## Every 3 min (army-value = resource value of living army units)
time | P1 workers supply army-value bank(m/g) bases | P2 same
0:00 | 8 9/12 0 0/0 1 | 8 8/12 0 50/0 1
3:00 | 20 27/32 0 45/200 2 | 21 28/32 225 322/470 2
6:00 | 34 66/76 1675 10/70 3 | 43 101/104 3050 412/405 3
9:00 | 53 118/124 4425 45/288 4 | 74 180/184 6825 1701/764 5
12:00 | 71 153/160 5275 110/243 4 | 75 198/208 7525 3804/3413 6
15:00 | 76 174/204 6700 75/22 6 | 74 200/204 7475 8740/8545 5
18:00 | 85 199/200 8950 655/159 6 | 73 198/200 9125 17005/13643 7
21:00 | 77 187/212 7350 665/27 7 | 74 144/144 3775 17330/14825 7
24:00 | 72 195/208 9350 650/422 9 | 49 65/84 275 16510/16424 5
27:00 | 79 198/212 10125 3285/2212 9 | 1 6/12 200 12068/14643 2

## Army composition
time | P1 living army units | P2 living army units
5:00 | 14 Zergling, 3 Queen, 2 Roach | 12 Zergling, 10 Roach, 2 Queen
10:00 | 6 Roach, 5 Queen, 4 Lurker, 4 Hydralisk, 1 Zergling | 15 Zergling, 14 Roach, 6 Ravager, 6 Infestor, 6 Hydralisk, +9 other
15:00 | 13 Hydralisk, 8 Lurker, 7 Queen, 5 Roach, 2 Ravager, +1 other | 11 Roach, 8 Hydralisk, 5 Queen, 4 Ravager, 4 Zergling, +9 other
20:00 | 11 Hydralisk, 9 Roach, 8 Queen, 8 Lurker, 4 Corruptor, +3 other | 10 Roach, 7 Mutalisk, 4 Hydralisk, 3 Queen, 2 Zergling
25:00 | 13 Hydralisk, 9 Lurker, 8 Queen, 8 Roach, 6 Corruptor, +5 other | 1 Queen, 1 Mutalisk
27:38 | 16 Hydralisk, 10 Lurker, 8 Queen, 8 Roach, 8 Corruptor, +4 other | -

## Largest engagements
# start-end | where | P1 lost value: units | P2 lost value: units | P1 policy mode at start | replay.jsonl line
1. 8:54-9:28 | P1 base (58,111) | 3250: 12 Zergling, 9 Roach, 4 Hydralisk, +7 other | 4500: 18 Roach, 12 Zergling, 6 Hydralisk, +6 other | None/None | L116
2. 14:42-15:24 | P2 side (113,76) | 5050: 18 Hydralisk, 14 Roach, 3 Ravager, +3 other | 5375: 17 Roach, 13 Hydralisk, 5 Zergling, +8 other | None/None | L122
3. 18:04-20:38 | P2 side (126,85) | 11050: 26 Hydralisk, 17 Corruptor, 15 Roach, +7 other | 19750: 38 Roach, 24 Drone, 22 Hydralisk, +82 other | None/None | L129
4. 21:44-23:13 | P2 base (102,33) | 5375: 15 Zergling, 10 Corruptor, 9 Roach, +9 other | 12575: 29 Roach, 17 Drone, 11 SporeCrawler, +53 other | None/None | L134
5. 24:07-26:27 | P2 base (144,58) | 4175: 12 Corruptor, 7 Roach, 5 Zergling, +2 other | 13050: 33 Drone, 11 Roach, 10 SpineCrawler, +56 other | None/None | L139
(25 smaller engagements omitted; replay_report.py fights lists all)

## Tech (structure starts; Lair/Hive done)
P1: Extractor 1:14, SpawningPool 2:02, RoachWarren 2:57, EvolutionChamber 4:49, Lair 5:07, HydraliskDen 5:14, LurkerDen 5:51, InfestationPit 8:44, SporeCrawler 8:55, Hive 10:36, Spire 15:03, SpineCrawler 23:56; upgrades done by 10:00/15:00/end: 4/9/13
P2: SpawningPool 1:05, Extractor 1:19, RoachWarren 2:44, Lair 4:27, HydraliskDen 4:31, EvolutionChamber 5:11, InfestationPit 5:36, SpineCrawler 6:12, SporeCrawler 6:57, LurkerDen 6:59, Spire 8:07, BanelingNest 8:51, Hive 9:42, GreaterSpire 13:27; upgrades done by 10:00/15:00/end: 10/17/18

Source: engine replay, both players, including what the policy did not see. More: python replay_report.py --help
