# seed-700900013: P1 (stage2-run1-gen5) vs P2 (computer CheatInsane); P1 Defeat at 14:24
P1 (stage2-run1-gen5): supply>=190 never; hatcheries started 2 (1:11, 7:16), bases at end 0; peak army value 4500 at 11:04; peak bank 100m/748g at 7:01; army value killed/lost 3400/10475
P2 (computer CheatInsane): supply>=190 at 11:33; hatcheries started 5 (1:40, 6:01, 7:21, 9:54, ...), bases at end 6; peak army value 10225 at 12:01; peak bank 12322m/8386g at 14:24; army value killed/lost 10475/3400
Structures destroyed by P1: 0 worth 0
Structures destroyed by P2: 18 worth 2575 (SpineCrawler 3:12, SporeCrawler 12:45, Hatchery 12:48, Extractor 12:51, SpineCrawler 13:21 ...)
Engagements: 7 (P1 lost less value in 1); first at 3:12

## Every 2 min (army-value = resource value of living army units)
time | P1 workers supply army-value bank(m/g) bases | P2 same
0:00 | 8 9/12 0 0/0 1 | 8 8/12 0 50/0 1
2:00 | 17 17/20 0 15/52 2 | 15 20/20 50 96/140 2
4:00 | 18 26/32 350 80/426 2 | 22 36/48 850 272/317 2
6:00 | 24 56/56 1325 10/691 2 | 34 66/80 2000 570/727 3
8:00 | 25 72/80 2225 0/646 3 | 44 98/108 3225 511/830 4
10:00 | 29 96/108 3025 65/276 3 | 61 160/160 5725 670/1323 5
12:00 | 35 110/124 4350 85/30 3 | 74 200/204 10225 3966/2611 6
14:00 | 41 42/108 0 15/176 1 | 75 199/208 9750 11397/7632 6

## Army composition
time | P1 living army units | P2 living army units
5:00 | 4 Roach, 3 Zergling, 2 Queen | 25 Zergling, 8 Baneling, 1 Queen
10:00 | 21 Roach, 4 Queen, 1 Ravager, 1 Zergling | 19 Roach, 8 Hydralisk, 4 Zergling, 4 Infestor, 3 Queen, +3 other
14:24 | - | 18 Roach, 9 Hydralisk, 6 Queen, 6 Viper, 5 Ravager, +11 other

## Largest engagements
# start-end | where | P1 lost value: units | P2 lost value: units | P1 policy mode at start | replay.jsonl line
1. 6:12-6:22 | P1 base (31,113) | 375: 3 Zergling, 3 Roach | 1075: 19 Zergling, 8 Baneling | None/None | L63
2. 6:58-7:09 | P2 base (117,60) | 925: 9 Roach, 1 Zergling | 350: 6 Zergling, 2 Roach | None/None | L64
3. 9:11-9:28 | P2 base (117,60) | 1200: 10 Roach, 1 Ravager | 300: 2 Zergling, 1 Queen, 1 Roach | None/None | L65
4. 12:23-13:28 | P1 base (58,111) | 6025: 28 Roach, 8 Hydralisk, 4 Queen, +12 other | 1950: 12 Baneling, 6 Roach, 2 Zergling, +2 other | None/None | L67
5. 13:20-14:24 | P1 main (33,138) | 3775: 11 Drone, 4 Extractor, 3 Roach, +15 other | 900: 2 Hydralisk, 2 Infestor, 1 Baneling, +1 other | None/None | L68
(2 smaller engagements omitted; replay_report.py fights lists all)

## Tech (structure starts; Lair/Hive done)
P1: Extractor 1:14, SpawningPool 2:02, RoachWarren 2:56, SpineCrawler 3:05, EvolutionChamber 9:26, Lair 10:06, HydraliskDen 10:19, SporeCrawler 10:21, LurkerDen 11:25; upgrades done by 10:00/15:00/end: 0/2/2
P2: SpawningPool 0:55, Extractor 0:56, BanelingNest 2:53, RoachWarren 4:08, Lair 5:38, HydraliskDen 5:40, InfestationPit 5:43, EvolutionChamber 5:58, SpineCrawler 6:44, SporeCrawler 7:47, LurkerDen 8:20, Spire 9:18, Hive 10:13, Lair 11:10; upgrades done by 10:00/15:00/end: 8/13/13

Source: engine replay, both players, including what the policy did not see. More: python replay_report.py --help
