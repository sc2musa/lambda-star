# seed-700900015: P1 (stage2-run1-gen5) vs P2 (computer CheatInsane); P1 Victory at 28:22
P1 (stage2-run1-gen5): supply>=190 at 14:03; hatcheries started 9 (1:11, 4:23, 8:13, 12:34, ...), bases at end 9; peak army value 8750 at 26:33; peak bank 9890m/6134g at 28:22; army value killed/lost 88975/50900
P2 (computer CheatInsane): supply>=190 at 9:31; hatcheries started 13 (1:38, 5:16, 6:37, 7:58, ...), bases at end 0; peak army value 10525 at 11:04; peak bank 11906m/10277g at 19:31; army value killed/lost 50900/88975
Structures destroyed by P1: 119 worth 14175 (SporeCrawler 15:35, SporeCrawler 15:47, Hatchery 15:52, SpineCrawler 15:54, Hatchery 16:54 ...)
Structures destroyed by P2: 1 worth 300 (Hatchery 17:21)
Engagements: 25 (P1 lost less value in 18); first at 8:59
P1 policy after reaching 190 supply: >=half the army in the enemy half 72% of samples; modes None 100% (army_activity.jsonl)

## Every 3 min (army-value = resource value of living army units)
time | P1 workers supply army-value bank(m/g) bases | P2 same
0:00 | 8 9/12 0 0/0 1 | 8 8/12 0 50/0 1
3:00 | 20 27/32 0 55/200 2 | 21 28/32 225 341/465 2
6:00 | 36 67/76 1575 70/104 3 | 42 90/104 2650 757/450 3
9:00 | 59 127/140 4375 95/390 4 | 73 172/176 6275 1281/954 5
12:00 | 78 158/200 4450 70/96 4 | 75 198/208 6125 2522/2702 6
15:00 | 78 193/212 6825 65/51 6 | 74 199/208 7125 7601/7552 7
18:00 | 84 193/216 6200 45/19 7 | 74 200/208 6950 7441/7282 7
21:00 | 82 198/220 6775 480/18 8 | 72 174/176 4125 7391/8177 6
24:00 | 79 200/228 7700 1345/539 9 | 74 98/96 200 10011/7177 4
27:00 | 80 198/228 8750 6445/4179 9 | 5 40/56 400 6536/6090 3
28:22 | 80 198/228 8600 9890/6134 9 | 0 0/0 0 5609/5740 0

## Army composition
time | P1 living army units | P2 living army units
5:00 | 14 Zergling, 3 Queen, 1 Roach | 12 Zergling, 8 Roach, 2 Queen
10:00 | 8 Hydralisk, 7 Roach, 6 Queen, 5 Lurker, 2 Ravager, +1 other | 19 Roach, 12 Zergling, 8 Hydralisk, 7 Infestor, 5 Queen, +12 other
15:00 | 12 Hydralisk, 9 Lurker, 7 Queen, 6 Roach, 3 Ravager | 7 Roach, 5 Hydralisk, 5 Corruptor, 4 Queen, 3 Ravager, +8 other
20:00 | 15 Hydralisk, 8 Queen, 5 Lurker, 5 Roach, 4 Ravager | 6 Hydralisk, 5 Infestor, 4 Queen, 4 Roach, 2 Viper, +2 other
25:00 | 22 Hydralisk, 10 Roach, 8 Queen, 6 Lurker, 5 Ravager | 4 Roach, 1 Queen
28:22 | 22 Hydralisk, 10 Roach, 8 Queen, 6 Lurker, 6 Ravager | -

## Largest engagements
# start-end | where | P1 lost value: units | P2 lost value: units | P1 policy mode at start | replay.jsonl line
1. 11:07-12:32 | middle (98,78) | 8875: 29 Hydralisk, 22 Roach, 5 Zergling, +10 other | 8825: 24 Roach, 16 Zergling, 15 Baneling, +23 other | None/None | L121
2. 15:27-16:08 | P2 base (58,111) | 4925: 18 Hydralisk, 10 Roach, 6 Ravager, +1 other | 7650: 14 Hydralisk, 6 Roach, 6 Ultralisk, +16 other | None/None | L126
3. 16:41-17:46 | P2 base (47,28) | 6775: 17 Hydralisk, 8 Roach, 7 Lurker, +7 other | 9400: 13 Roach, 8 Drone, 8 Hydralisk, +26 other | None/None | L127
4. 19:41-21:30 | P2 base (73,138) | 5275: 22 Hydralisk, 10 Roach, 7 Zergling, +4 other | 18775: 25 Hydralisk, 16 Roach, 14 Ultralisk, +50 other | None/None | L131
5. 21:14-25:05 | P2 side (44,102) | 8775: 31 Hydralisk, 24 Roach, 7 Ravager, +2 other | 31900: 79 Roach, 49 Hydralisk, 34 Zergling, +109 other | None/None | L133
(20 smaller engagements omitted; replay_report.py fights lists all)

## Tech (structure starts; Lair/Hive done)
P1: Extractor 1:15, SpawningPool 2:03, RoachWarren 2:56, EvolutionChamber 4:47, Lair 5:07, HydraliskDen 5:14, LurkerDen 5:48, InfestationPit 8:37, SporeCrawler 9:04, Hive 10:33, SpineCrawler 22:08; upgrades done by 10:00/15:00/end: 5/8/13
P2: SpawningPool 1:04, Extractor 1:20, RoachWarren 2:44, Lair 4:27, HydraliskDen 4:33, EvolutionChamber 5:04, InfestationPit 5:09, SpineCrawler 6:07, SporeCrawler 6:54, LurkerDen 7:07, Spire 8:01, BanelingNest 8:41, Hive 9:39, UltraliskCavern 12:29; upgrades done by 10:00/15:00/end: 10/18/19

Source: engine replay, both players, including what the policy did not see. More: python replay_report.py --help
