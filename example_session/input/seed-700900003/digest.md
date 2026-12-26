# seed-700900003: P1 (stage2-run1-gen5) vs P2 (computer CheatInsane); P1 Victory at 27:31
P1 (stage2-run1-gen5): supply>=190 at 15:36; hatcheries started 8 (1:11, 4:24, 8:29, 13:36, ...), bases at end 9; peak army value 9400 at 21:33; peak bank 16359m/7014g at 27:31; army value killed/lost 53200/34300
P2 (computer CheatInsane): supply>=190 at 9:31; hatcheries started 15 (1:39, 5:17, 6:38, 8:09, ...), bases at end 0; peak army value 11100 at 14:03; peak bank 21502m/16346g at 20:36; army value killed/lost 34300/53200
Structures destroyed by P1: 110 worth 13775 (SporeCrawler 15:43, SpineCrawler 15:49, SporeCrawler 15:50, SporeCrawler 15:55, SpineCrawler 15:56 ...)
Structures destroyed by P2: 3 worth 250 (SporeCrawler 9:50, SporeCrawler 9:58, SpineCrawler 10:06)
Engagements: 28 (P1 lost less value in 21); first at 9:11
P1 policy after reaching 190 supply: >=half the army in the enemy half 75% of samples; modes None 100% (army_activity.jsonl)

## Every 3 min (army-value = resource value of living army units)
time | P1 workers supply army-value bank(m/g) bases | P2 same
0:00 | 8 9/12 0 0/0 1 | 8 8/12 0 50/0 1
3:00 | 20 27/32 0 35/200 2 | 21 31/32 400 217/440 2
6:00 | 33 64/68 1575 65/190 3 | 42 97/104 3050 726/399 3
9:00 | 57 125/132 4625 85/257 4 | 74 184/184 7100 1247/565 5
12:00 | 59 164/168 7350 34/274 4 | 74 200/208 10475 6047/4528 6
15:00 | 76 186/212 7400 344/287 5 | 75 200/208 10100 13342/10440 6
18:00 | 85 196/208 7700 1074/276 6 | 75 199/204 7875 21247/16130 6
21:00 | 75 198/216 8800 609/991 9 | 52 92/100 625 21352/16308 5
24:00 | 79 199/220 9150 6109/3785 9 | 8 58/76 850 18327/13789 3
27:00 | 79 199/220 9250 14619/6522 9 | 1 1/4 0 14796/12883 1

## Army composition
time | P1 living army units | P2 living army units
5:00 | 14 Zergling, 3 Queen, 1 Roach | 12 Zergling, 10 Roach, 2 Queen
10:00 | 6 Hydralisk, 5 Lurker, 4 Queen, 3 Roach, 2 Ravager | 12 Roach, 12 Hydralisk, 9 Baneling, 7 Zergling, 6 Ravager, +15 other
15:00 | 13 Hydralisk, 12 Roach, 8 Lurker, 7 Queen, 2 Ravager, +1 other | 20 Roach, 14 Hydralisk, 8 Infestor, 8 Baneling, 6 Queen, +10 other
20:00 | 13 Hydralisk, 13 Roach, 9 Lurker, 8 Queen, 3 Ravager | 10 Hydralisk, 4 Queen, 3 Roach, 1 Infestor
25:00 | 17 Hydralisk, 13 Roach, 10 Lurker, 8 Queen, 4 Ravager | 9 Roach, 5 Hydralisk, 3 Zergling, 2 Infestor, 1 Queen
27:31 | 17 Hydralisk, 11 Roach, 10 Lurker, 8 Queen, 6 Ravager | -

## Largest engagements
# start-end | where | P1 lost value: units | P2 lost value: units | P1 policy mode at start | replay.jsonl line
1. 12:31-12:57 | middle (78,95) | 4675: 15 Hydralisk, 7 Roach, 4 Ravager, +4 other | 4675: 19 Baneling, 11 Roach, 8 Hydralisk, +6 other | None/None | L119
2. 16:28-17:11 | P2 base (58,111) | 5650: 14 Roach, 13 Hydralisk, 6 Lurker, +3 other | 4900: 14 Roach, 10 Drone, 10 Zergling, +18 other | None/None | L128
3. 17:47-19:38 | P2 base (47,28) | 4850: 16 Roach, 15 Hydralisk, 4 Ravager, +1 other | 15025: 30 Zergling, 30 Roach, 17 Drone, +61 other | None/None | L129
4. 19:17-20:41 | P2 side (58,84) | 2800: 10 Hydralisk, 8 Roach, 2 Ravager, +1 other | 10250: 23 Roach, 18 Hydralisk, 8 Zergling, +34 other | None/None | L131
5. 21:27-23:16 | P2 base (32,85) | 3050: 12 Roach, 11 Hydralisk, 1 Ravager | 10375: 30 Drone, 24 Roach, 13 Zergling, +44 other | None/None | L134
(23 smaller engagements omitted; replay_report.py fights lists all)

## Tech (structure starts; Lair/Hive done)
P1: Extractor 1:15, SpawningPool 2:03, RoachWarren 2:57, EvolutionChamber 4:47, Lair 5:07, HydraliskDen 5:15, LurkerDen 5:46, InfestationPit 8:57, SporeCrawler 9:11, SpineCrawler 10:05, Hive 12:42; upgrades done by 10:00/15:00/end: 4/8/13
P2: SpawningPool 1:04, Extractor 1:20, RoachWarren 2:41, Lair 4:25, HydraliskDen 4:28, EvolutionChamber 5:08, InfestationPit 5:11, SpineCrawler 6:09, SporeCrawler 6:55, LurkerDen 7:14, Spire 8:34, BanelingNest 8:47, Hive 8:53, UltraliskCavern 23:08; upgrades done by 10:00/15:00/end: 10/17/17

Source: engine replay, both players, including what the policy did not see. More: python replay_report.py --help
