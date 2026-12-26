# 08-stage3-run1-gen4: P1 (stage3-run1-gen4) vs P2 (computer CheatInsane); P1 Victory at 21:34
P1 (stage3-run1-gen4): supply>=190 at 13:34; hatcheries started 8 (1:10, 5:53, 10:51, 12:40, ...), bases at end 9; peak army value 9300 at 21:04; peak bank 6595m/4464g at 21:34; army value killed/lost 48450/22700
P2 (computer CheatInsane): supply>=190 at 12:01; hatcheries started 8 (1:48, 5:56, 8:10, 9:30, ...), bases at end 0; peak army value 10175 at 13:34; peak bank 5372m/4627g at 13:34; army value killed/lost 22700/48450
Structures destroyed by P1: 86 worth 10725 (Hatchery 13:40, Extractor 13:46, SporeCrawler 15:08, Hatchery 15:12, SpineCrawler 15:16 ...)
Structures destroyed by P2: 0 worth 0
Engagements: 13 (P1 lost less value in 11); first at 6:31
P1 policy after reaching 190 supply: >=half the army in the enemy half 100% of samples; modes None 100% (army_activity.jsonl)

## Every 2 min (army-value = resource value of living army units)
time | P1 workers supply army-value bank(m/g) bases | P2 same
0:00 | 8 9/12 0 0/0 1 | 8 8/12 0 50/0 1
2:00 | 16 17/20 0 15/0 2 | 16 18/20 0 133/85 2
4:00 | 22 45/48 800 85/72 2 | 18 43/48 1175 769/166 2
6:00 | 33 72/80 2075 30/69 3 | 33 75/88 2350 240/751 3
8:00 | 42 98/116 3125 90/47 3 | 59 108/108 2650 1425/1296 3
10:00 | 50 128/140 5275 40/197 3 | 68 132/144 3500 2545/1651 5
12:00 | 61 172/180 7225 55/348 4 | 73 194/204 6575 3046/2580 6
14:00 | 78 173/204 6175 350/48 5 | 73 196/208 5800 4332/4524 6
16:00 | 78 194/200 6575 80/17 6 | 73 142/156 275 957/4140 5
18:00 | 80 200/200 8000 1005/929 7 | 68 99/112 325 1912/5408 2
20:00 | 78 198/208 9100 3235/3083 9 | 32 52/32 500 3112/5774 3
21:34 | 77 200/212 8900 6595/4464 9 | 8 8/48 0 3047/6206 0

## Army composition
time | P1 living army units | P2 living army units
5:00 | 11 Roach, 3 Queen, 2 Zergling, 1 Ravager | 16 Zergling, 8 Roach, 8 Baneling, 1 Queen
10:00 | 10 Roach, 9 Hydralisk, 5 Lurker, 4 Queen, 3 Ravager, +1 other | 6 Roach, 6 Zergling, 5 Hydralisk, 4 Queen, 4 Ravager, +4 other
15:00 | 14 Hydralisk, 12 Roach, 8 Lurker, 7 Queen, 3 Ravager, +2 other | 4 Queen, 3 Ultralisk, 3 Roach, 3 Hydralisk, 1 Viper
20:00 | 20 Hydralisk, 10 Roach, 8 Queen, 8 Lurker, 6 Ravager | 2 Roach, 2 Ultralisk, 1 Queen, 1 Hydralisk

## Largest engagements
# start-end | where | P1 lost value: units | P2 lost value: units | P1 policy mode at start | replay.jsonl line
1. 11:35-12:31 | P1 base (102,33) | 4375: 14 Roach, 12 Hydralisk, 5 Ravager, +3 other | 6200: 20 Roach, 14 Baneling, 11 Hydralisk, +10 other | None/None | L94
2. 13:40-16:11 | P2 base (73,138) | 9025: 32 Hydralisk, 25 Roach, 7 Ravager, +6 other | 26150: 50 Roach, 30 Hydralisk, 21 Zergling, +87 other | None/None | L95
3. 16:11-19:23 | P2 base (31,113) | 4975: 20 Roach, 11 Hydralisk, 6 Ravager, +5 other | 18425: 59 Drone, 37 Roach, 22 Zergling, +66 other | None/None | L98
4. 18:41-19:33 | P2 main (33,138) | 500: 5 Roach | 5100: 7 Overlord, 4 Zergling, 4 SpineCrawler, +25 other | None/None | L100
5. 20:13-21:34 | P2 base (29,53) | 1100: 5 Roach, 4 Hydralisk | 5025: 30 Drone, 7 SpineCrawler, 4 SporeCrawler, +16 other | None/None | L103
(8 smaller engagements omitted; replay_report.py fights lists all)

## Tech (structure starts; Lair/Hive done)
P1: Extractor 1:38, SpawningPool 1:38, RoachWarren 2:27, EvolutionChamber 5:24, Lair 5:57, HydraliskDen 6:03, LurkerDen 6:51, InfestationPit 10:51, Hive 12:38, SpineCrawler 17:34; upgrades done by 10:00/15:00/end: 3/8/13
P2: SpawningPool 0:59, Extractor 1:11, RoachWarren 1:51, BanelingNest 3:39, Lair 5:43, HydraliskDen 5:44, EvolutionChamber 5:53, InfestationPit 7:21, SpineCrawler 7:43, SporeCrawler 8:27, Spire 8:50, LurkerDen 9:10, Hive 10:03, Lair 11:00, UltraliskCavern 11:56; upgrades done by 10:00/15:00/end: 7/14/17

Source: engine replay, both players, including what the policy did not see. More: python replay_report.py --help
