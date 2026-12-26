# seed-700900001: P1 (stage2-run1-gen5) vs P2 (computer CheatInsane); P1 Victory at 30:59
P1 (stage2-run1-gen5): supply>=190 at 13:34; hatcheries started 11 (1:11, 4:13, 8:09, 12:20, ...), bases at end 9; peak army value 10250 at 30:59; peak bank 4370m/514g at 30:59; army value killed/lost 97400/66225
P2 (computer CheatInsane): supply>=190 at 9:31; hatcheries started 14 (1:30, 5:13, 6:32, 7:52, ...), bases at end 0; peak army value 10050 at 11:04; peak bank 20322m/9355g at 25:00; army value killed/lost 66225/97400
Structures destroyed by P1: 115 worth 14100 (Hatchery 17:25, SpineCrawler 19:49, SpineCrawler 19:50, Hatchery 21:36, SporeCrawler 22:50 ...)
Structures destroyed by P2: 17 worth 1950 (Hatchery 16:28, Extractor 20:36, SporeCrawler 20:40, Hatchery 20:41, SporeCrawler 20:51 ...)
Engagements: 28 (P1 lost less value in 22); first at 9:04
P1 policy after reaching 190 supply: >=half the army in the enemy half 71% of samples; modes None 100% (army_activity.jsonl)

## Every 3 min (army-value = resource value of living army units)
time | P1 workers supply army-value bank(m/g) bases | P2 same
0:00 | 8 9/12 0 0/0 1 | 8 8/12 0 50/0 1
3:00 | 20 28/32 0 35/200 2 | 22 31/32 400 323/200 2
6:00 | 38 65/76 1575 5/80 3 | 46 93/96 2250 1035/213 3
9:00 | 59 126/132 4525 55/294 4 | 72 180/184 7000 1900/1402 5
12:00 | 78 178/192 6100 60/90 4 | 71 200/208 9100 4624/4804 6
15:00 | 81 173/204 5700 45/261 6 | 75 191/192 4975 1532/3469 6
18:00 | 83 158/192 3600 405/70 8 | 74 199/200 6675 6607/6952 7
21:00 | 79 170/204 5000 142/28 7 | 75 191/188 3900 13442/9460 8
24:00 | 84 190/216 6925 587/89 8 | 69 132/136 975 19282/8965 8
27:00 | 77 200/220 9675 607/396 9 | 58 88/88 450 19157/9930 6
30:00 | 75 198/216 8700 2905/46 9 | 5 8/20 0 12667/8174 1

## Army composition
time | P1 living army units | P2 living army units
5:00 | 14 Zergling, 3 Queen, 1 Roach | 12 Zergling, 8 Roach, 2 Queen
10:00 | 5 Queen, 5 Hydralisk, 5 Roach, 4 Lurker, 1 Zergling | 17 Roach, 15 Zergling, 5 Queen, 5 Hydralisk, 2 Ravager, +8 other
15:00 | 9 Hydralisk, 7 Lurker, 6 Queen, 4 Roach, 3 Ravager | 8 Roach, 7 Hydralisk, 6 Queen, 6 Infestor, 2 Viper, +1 other
20:00 | 9 Hydralisk, 8 Queen, 5 Roach, 4 Ravager, 1 Lurker | 11 Roach, 9 Hydralisk, 8 Ultralisk, 6 Queen, 2 Infestor, +4 other
25:00 | 17 Zergling, 15 Hydralisk, 8 Queen, 5 Lurker, 5 Ravager, +9 other | 7 Roach, 5 Queen, 4 Hydralisk, 4 Zergling, 1 Corruptor
30:00 | 24 Zergling, 17 Hydralisk, 8 Queen, 7 Lurker, 6 Ravager, +7 other | -

## Largest engagements
# start-end | where | P1 lost value: units | P2 lost value: units | P1 policy mode at start | replay.jsonl line
1. 12:16-16:06 | P2 side (69,96) | 17750: 57 Hydralisk, 39 Roach, 13 Ravager, +14 other | 34725: 62 Roach, 45 Hydralisk, 30 Zergling, +76 other | None/None | L132
2. 18:39-20:06 | middle (68,84) | 7550: 30 Zergling, 22 Hydralisk, 16 Roach, +8 other | 7175: 12 Hydralisk, 6 Infestor, 5 Ultralisk, +14 other | None/None | L136
3. 22:06-23:01 | P2 side (58,85) | 5925: 21 Hydralisk, 11 Roach, 5 Ravager, +5 other | 10925: 23 Roach, 15 Zergling, 15 Hydralisk, +34 other | None/None | L141
4. 23:10-25:10 | P2 base (73,138) | 4100: 32 Zergling, 16 Roach, 11 Hydralisk, +1 other | 14575: 32 Roach, 22 Hydralisk, 13 Zergling, +57 other | None/None | L143
5. 27:08-29:34 | P1 base (58,111) | 5825: 15 Zergling, 10 Hydralisk, 7 Corruptor, +21 other | 8625: 26 Drone, 10 Zergling, 10 Roach, +34 other | None/None | L150
(23 smaller engagements omitted; replay_report.py fights lists all)

## Tech (structure starts; Lair/Hive done)
P1: Extractor 1:15, SpawningPool 2:04, RoachWarren 2:56, EvolutionChamber 4:46, Lair 5:01, HydraliskDen 5:14, LurkerDen 5:47, InfestationPit 8:59, SporeCrawler 9:05, Hive 10:55, Spire 22:46, SpineCrawler 25:06; upgrades done by 10:00/15:00/end: 5/8/13
P2: SpawningPool 1:01, Extractor 1:43, RoachWarren 2:30, Lair 4:23, InfestationPit 4:29, HydraliskDen 5:03, EvolutionChamber 5:08, SpineCrawler 5:58, SporeCrawler 6:40, LurkerDen 7:10, Spire 7:59, BanelingNest 8:35, Hive 9:10, UltraliskCavern 12:23, GreaterSpire 20:39; upgrades done by 10:00/15:00/end: 11/17/19

Source: engine replay, both players, including what the policy did not see. More: python replay_report.py --help
