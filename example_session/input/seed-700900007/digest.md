# seed-700900007: P1 (stage2-run1-gen5) vs P2 (computer CheatInsane); time limit (no winner) at 40:00
P1 (stage2-run1-gen5): supply>=190 at 20:36; hatcheries started 8 (1:11, 6:48, 13:44, 15:08, ...), bases at end 3; peak army value 9625 at 21:04; peak bank 915m/460g at 23:34; army value killed/lost 70750/85875
P2 (computer CheatInsane): supply>=190 at 13:06; hatcheries started 15 (1:41, 6:47, 8:47, 10:08, ...), bases at end 10; peak army value 11925 at 19:03; peak bank 71237m/24302g at 40:00; army value killed/lost 85875/70750
Structures destroyed by P1: 35 worth 4450 (Hatchery 8:26, Hatchery 16:00, Extractor 16:18, SporeCrawler 19:10, SpineCrawler 19:11 ...)
Structures destroyed by P2: 27 worth 2850 (SporeCrawler 21:40, SporeCrawler 29:00, SporeCrawler 29:52, SporeCrawler 35:14, Hatchery 35:14 ...)
Engagements: 45 (P1 lost less value in 14); first at 3:50
P1 policy after reaching 190 supply: >=half the army in the enemy half 25% of samples; modes None 100% (army_activity.jsonl)

## Every 3 min (army-value = resource value of living army units)
time | P1 workers supply army-value bank(m/g) bases | P2 same
0:00 | 8 9/12 0 0/0 1 | 8 8/12 0 50/0 1
3:00 | 18 23/32 0 5/208 2 | 15 29/32 475 249/305 2
6:00 | 25 62/64 1575 5/569 2 | 31 59/72 1925 453/448 2
9:00 | 27 74/100 2425 20/230 3 | 42 83/96 2250 535/1089 3
12:00 | 35 120/124 4525 40/30 3 | 68 172/176 7600 1434/1147 5
15:00 | 55 155/168 6900 100/261 4 | 72 200/208 10350 8722/6283 7
18:00 | 74 132/188 4650 50/403 6 | 71 187/188 9625 15282/11130 7
21:00 | 79 200/192 9625 910/157 6 | 75 200/204 10725 25402/17474 7
24:00 | 85 174/212 4750 145/7 7 | 74 198/204 9025 30267/22847 7
27:00 | 80 165/216 4900 600/43 8 | 74 197/208 7100 33477/24448 8
30:00 | 81 156/200 4250 260/15 8 | 73 174/176 5800 39402/22892 8
33:00 | 81 154/192 4250 660/107 8 | 73 184/192 5900 41912/20300 8
36:00 | 78 118/140 1925 700/82 8 | 73 196/208 9050 52317/18910 8
39:00 | 2 10/108 50 15/4 5 | 71 198/212 8800 66507/22486 10
40:00 | 0 4/76 50 15/4 3 | 74 200/216 9050 71237/24302 10

## Army composition
time | P1 living army units | P2 living army units
5:00 | 4 Roach, 2 Queen, 1 Zergling | 14 Zergling, 12 Baneling, 1 Queen
10:00 | 25 Roach, 4 Queen, 3 Zergling, 2 Ravager | 19 Roach, 4 Zergling, 3 Queen, 3 Hydralisk, 2 Infestor, +3 other
15:00 | 19 Roach, 7 Lurker, 7 Hydralisk, 6 Queen, 3 Ravager | 20 Roach, 8 Infestor, 7 Hydralisk, 6 Queen, 6 Mutalisk, +15 other
20:00 | 12 Zergling, 8 Queen, 7 Hydralisk, 6 Lurker, 5 Roach, +4 other | 14 Roach, 11 Hydralisk, 11 Infestor, 6 Queen, 4 Corruptor, +10 other
25:00 | 10 Hydralisk, 7 Queen, 2 Corruptor, 2 Lurker, 2 Roach, +1 other | 18 Zergling, 10 Hydralisk, 7 Queen, 6 Roach, 3 Viper, +4 other
30:00 | 16 Zergling, 8 Queen, 6 Hydralisk, 3 Corruptor, 2 Lurker, +3 other | 10 Roach, 8 Queen, 8 Hydralisk, 5 Viper, 3 Infestor, +4 other
35:00 | 34 Zergling, 7 Queen, 5 Corruptor | 9 Roach, 7 Queen, 7 Viper, 6 Hydralisk, 6 Infestor, +11 other
40:00 | 2 Queen | 9 Queen, 9 Roach, 8 Hydralisk, 8 Ultralisk, 7 Infestor, +8 other

## Largest engagements
# start-end | where | P1 lost value: units | P2 lost value: units | P1 policy mode at start | replay.jsonl line
1. 15:49-17:56 | P1 side (69,98) | 7800: 21 Roach, 12 Hydralisk, 8 Lurker, +7 other | 8950: 20 Roach, 7 Hydralisk, 6 Infestor, +21 other | None/None | L175
2. 23:35-24:09 | P2 base (117,60) | 5075: 13 Hydralisk, 8 Corruptor, 2 Ravager, +4 other | 2800: 6 Hydralisk, 4 Roach, 3 SporeCrawler, +9 other | None/None | L184
3. 24:18-25:54 | middle (123,124) | 7725: 17 Hydralisk, 10 Roach, 8 Corruptor, +10 other | 9925: 29 Zergling, 26 Roach, 18 Hydralisk, +18 other | None/None | L187
4. 26:12-31:04 | P1 base (107,129) | 20325: 125 Zergling, 36 Hydralisk, 28 Corruptor, +30 other | 26875: 67 Roach, 46 Hydralisk, 37 Zergling, +49 other | None/None | L188
5. 31:16-33:33 | P2 base (68,42) | 8775: 127 Zergling, 12 Corruptor, 7 Roach, +11 other | 9725: 42 Drone, 18 Hydralisk, 14 Roach, +22 other | None/None | L194
(40 smaller engagements omitted; replay_report.py fights lists all)

## Tech (structure starts; Lair/Hive done)
P1: Extractor 1:14, SpawningPool 2:02, RoachWarren 2:56, SpineCrawler 3:04, EvolutionChamber 8:57, Lair 9:48, HydraliskDen 9:54, SporeCrawler 10:03, LurkerDen 11:26, Spire 14:55, InfestationPit 15:06, Hive 16:58; upgrades done by 10:00/15:00/end: 0/3/13
P2: SpawningPool 0:54, Extractor 0:55, BanelingNest 2:23, RoachWarren 4:23, Lair 5:29, HydraliskDen 5:32, InfestationPit 6:15, EvolutionChamber 6:38, Spire 6:48, SpineCrawler 7:49, SporeCrawler 8:50, Hive 11:10, Lair 12:09, GreaterSpire 12:47, LurkerDen 12:51, Lair 29:48, UltraliskCavern 33:04; upgrades done by 10:00/15:00/end: 6/14/21

Source: engine replay, both players, including what the policy did not see. More: python replay_report.py --help
