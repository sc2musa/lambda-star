# seed-700900006: P1 (stage2-run1-gen5) vs P2 (computer CheatInsane); P1 Defeat at 38:21
P1 (stage2-run1-gen5): supply>=190 at 21:04; hatcheries started 11 (1:11, 4:24, 8:42, 12:44, ...), bases at end 0; peak army value 8400 at 21:33; peak bank 1192m/74g at 26:04; army value killed/lost 109525/73275
P2 (computer CheatInsane): supply>=190 at 9:31; hatcheries started 17 (1:29, 5:12, 6:34, 8:10, ...), bases at end 10; peak army value 10750 at 12:30; peak bank 57171m/13570g at 38:21; army value killed/lost 73275/109525
Structures destroyed by P1: 56 worth 6250 (Hatchery 15:34, SpineCrawler 17:36, SporeCrawler 17:45, SpineCrawler 17:46, Hatchery 21:20 ...)
Structures destroyed by P2: 73 worth 8675 (SporeCrawler 10:06, Hatchery 10:27, SporeCrawler 18:53, Hatchery 18:56, Extractor 19:00 ...)
Engagements: 35 (P1 lost less value in 17); first at 8:45
P1 policy after reaching 190 supply: >=half the army in the enemy half 29% of samples; modes None 100% (army_activity.jsonl)

## Every 3 min (army-value = resource value of living army units)
time | P1 workers supply army-value bank(m/g) bases | P2 same
0:00 | 8 9/12 0 0/0 1 | 8 8/12 0 50/0 1
3:00 | 20 27/32 0 60/200 2 | 22 32/32 400 263/385 2
6:00 | 32 65/76 1775 90/259 3 | 49 92/104 2550 1046/322 3
9:00 | 48 100/124 3225 70/224 4 | 75 184/184 6575 1816/1016 5
12:00 | 46 120/124 4725 37/428 3 | 70 200/208 10700 4558/3890 6
15:00 | 68 146/160 5000 62/328 5 | 75 200/200 9925 12256/9665 6
18:00 | 84 154/200 3600 32/43 6 | 74 193/196 7000 17771/13911 7
21:00 | 75 190/204 7350 97/54 6 | 71 184/164 7350 27576/19186 8
24:00 | 83 161/212 4075 47/56 7 | 74 196/208 4750 27976/15994 8
27:00 | 70 198/204 8050 526/163 7 | 69 187/196 6200 31116/16216 9
30:00 | 75 147/216 4600 461/42 8 | 75 179/180 1200 29131/10266 7
33:00 | 61 94/200 1975 146/7 8 | 75 181/176 2650 32726/7104 8
36:00 | 2 8/164 425 49/7 3 | 72 200/204 6275 44901/9310 10
38:21 | 0 0/120 100 49/7 0 | 75 199/200 6550 57171/13570 10

## Army composition
time | P1 living army units | P2 living army units
5:00 | 14 Zergling, 3 Queen, 3 Roach | 12 Zergling, 8 Roach, 2 Queen
10:00 | 11 Roach, 8 Hydralisk, 5 Queen, 5 Lurker, 2 Ravager, +2 other | 20 Roach, 16 Baneling, 12 Hydralisk, 6 Infestor, 4 Queen, +14 other
15:00 | 10 Hydralisk, 6 Queen, 6 Roach, 4 Lurker, 3 Ravager, +2 other | 16 Roach, 9 Hydralisk, 6 Queen, 6 Corruptor, 4 Zergling, +14 other
20:00 | 8 Hydralisk, 7 Queen, 7 Roach, 4 Lurker, 2 Ravager | 11 Roach, 9 Hydralisk, 8 Ultralisk, 7 Queen, 4 Infestor, +9 other
25:00 | 11 Zergling, 9 Hydralisk, 7 Queen, 7 Roach, 1 Lurker | 15 Roach, 10 Hydralisk, 8 Queen, 6 Infestor, 5 Zergling, +4 other
30:00 | 8 Queen, 7 Roach, 6 Hydralisk, 5 Lurker, 1 Ravager | 13 Roach, 6 Queen, 4 Zergling, 3 Infestor, 2 Hydralisk, +1 other
35:00 | 5 Queen | 15 Roach, 8 Queen, 7 Mutalisk, 6 Infestor, 5 Ultralisk, +12 other
38:21 | - | 13 Roach, 9 Queen, 7 Ultralisk, 6 Infestor, 5 Hydralisk, +10 other

## Largest engagements
# start-end | where | P1 lost value: units | P2 lost value: units | P1 policy mode at start | replay.jsonl line
1. 16:53-17:55 | P2 side (74,95) | 6850: 21 Hydralisk, 10 Roach, 5 Ravager, +6 other | 9750: 16 Roach, 16 Hydralisk, 8 Zergling, +21 other | None/None | L166
2. 21:20-22:25 | P2 base (73,138) | 5800: 22 Hydralisk, 10 Roach, 6 Ravager, +1 other | 11500: 16 Roach, 15 Hydralisk, 8 Ultralisk, +31 other | None/None | L173
3. 23:07-24:47 | P1 base (68,42) | 8875: 28 Hydralisk, 14 Roach, 6 Ravager, +15 other | 7200: 20 Roach, 19 Zergling, 14 Hydralisk, +11 other | None/None | L176
4. 25:55-28:04 | middle (50,51) | 7225: 68 Zergling, 18 Hydralisk, 8 Roach, +10 other | 19150: 41 Roach, 29 Hydralisk, 27 Zergling, +67 other | None/None | L178
5. 28:22-33:49 | middle (42,56) | 17675: 53 Hydralisk, 45 Roach, 33 Zergling, +34 other | 37650: 56 Roach, 39 Hydralisk, 32 Mutalisk, +105 other | None/None | L183
(30 smaller engagements omitted; replay_report.py fights lists all)

## Tech (structure starts; Lair/Hive done)
P1: Extractor 1:15, SpawningPool 2:01, RoachWarren 2:55, SpineCrawler 4:32, Lair 5:09, EvolutionChamber 5:35, HydraliskDen 5:53, LurkerDen 6:27, SporeCrawler 8:47, InfestationPit 13:07, Hive 15:38, Spire 28:44; upgrades done by 10:00/15:00/end: 6/7/13
P2: SpawningPool 1:02, Extractor 1:43, RoachWarren 2:43, Lair 4:20, InfestationPit 4:26, EvolutionChamber 5:04, HydraliskDen 5:11, SpineCrawler 5:54, SporeCrawler 6:41, LurkerDen 7:00, Spire 8:13, BanelingNest 8:30, Hive 8:59, UltraliskCavern 12:50; upgrades done by 10:00/15:00/end: 10/17/24

Source: engine replay, both players, including what the policy did not see. More: python replay_report.py --help
