# seed-700900005: P1 (stage2-run1-gen5) vs P2 (computer CheatInsane); P1 Victory at 37:12
P1 (stage2-run1-gen5): supply>=190 at 16:33; hatcheries started 10 (1:11, 4:25, 8:22, 13:08, ...), bases at end 9; peak army value 9650 at 29:03; peak bank 1255m/75g at 35:00; army value killed/lost 115800/89275
P2 (computer CheatInsane): supply>=190 at 10:36; hatcheries started 17 (1:29, 5:24, 6:45, 8:09, ...), bases at end 0; peak army value 10650 at 11:33; peak bank 22179m/10847g at 29:31; army value killed/lost 89275/115824
Structures destroyed by P1: 156 worth 17775 (SpineCrawler 14:58, SporeCrawler 15:00, SpineCrawler 15:06, Hatchery 16:41, SpineCrawler 16:43 ...)
Structures destroyed by P2: 6 worth 950 (Hatchery 19:03, SporeCrawler 30:18, SpineCrawler 30:19, SporeCrawler 30:25, Hatchery 30:33 ...)
Engagements: 31 (P1 lost less value in 19); first at 8:53
P1 policy after reaching 190 supply: >=half the army in the enemy half 79% of samples; modes None 100% (army_activity.jsonl)

## Every 3 min (army-value = resource value of living army units)
time | P1 workers supply army-value bank(m/g) bases | P2 same
0:00 | 8 9/12 0 0/0 1 | 8 8/12 0 50/0 1
3:00 | 20 27/32 0 50/204 2 | 22 31/32 400 386/215 2
6:00 | 34 65/76 1575 30/108 3 | 39 99/104 3450 310/304 3
9:00 | 58 115/124 3825 90/181 4 | 71 172/184 5650 658/825 5
12:00 | 61 165/176 7300 10/109 4 | 75 200/208 10250 4054/2532 6
15:00 | 75 188/188 7825 75/79 6 | 74 196/208 10150 10059/7745 6
18:00 | 85 172/208 5950 325/91 6 | 75 178/176 4725 10869/8634 6
21:00 | 81 181/212 6500 595/15 7 | 75 152/156 1150 12684/9880 7
24:00 | 80 173/200 6300 490/8 8 | 75 161/164 650 13494/10369 7
27:00 | 79 180/196 6975 590/18 9 | 74 152/152 2475 15954/9770 7
30:00 | 77 198/204 8350 760/48 9 | 63 128/128 1125 21314/10705 5
33:00 | 76 175/204 6500 715/69 9 | 19 48/68 200 13919/9439 6
36:00 | 65 192/204 8625 905/27 9 | 20 30/24 0 6968/7708 2
37:12 | 65 197/212 8300 955/17 9 | 0 0/8 0 6306/7596 0

## Army composition
time | P1 living army units | P2 living army units
5:00 | 14 Zergling, 3 Queen, 1 Roach | 12 Zergling, 10 Roach, 2 Queen
10:00 | 7 Roach, 6 Queen, 4 Lurker, 4 Hydralisk, 1 Zergling, +1 other | 17 Zergling, 15 Roach, 5 Queen, 4 Infestor, 4 Hydralisk, +5 other
15:00 | 21 Hydralisk, 8 Roach, 7 Queen, 6 Lurker, 3 Ravager, +2 other | 18 Roach, 10 Hydralisk, 7 Infestor, 7 Baneling, 5 Queen, +13 other
20:00 | 11 Hydralisk, 8 Queen, 7 Corruptor, 6 Lurker, 5 Roach, +2 other | 13 Roach, 6 Queen, 5 Infestor, 5 Hydralisk, 3 Corruptor, +7 other
25:00 | 8 Queen, 7 Lurker, 6 Hydralisk, 5 Zergling, 5 Roach, +5 other | 17 Roach, 7 Queen, 2 Corruptor, 2 Viper, 2 Zergling
30:00 | 13 Hydralisk, 8 Queen, 8 Lurker, 6 Corruptor, 5 Ravager, +1 other | 15 Roach, 4 Queen, 4 Zergling, 4 Hydralisk, 2 Ultralisk
35:00 | 71 Zergling, 10 Hydralisk, 8 Queen, 8 Lurker, 4 Corruptor, +5 other | 4 Baneling, 4 Roach, 4 Zergling, 3 Hydralisk, 2 Queen, +1 other
37:12 | 96 Zergling, 9 Hydralisk, 8 Queen, 8 Lurker, 3 Ravager, +2 other | -

## Largest engagements
# start-end | where | P1 lost value: units | P2 lost value: units | P1 policy mode at start | replay.jsonl line
1. 16:27-18:46 | P2 base (117,60) | 12125: 29 Hydralisk, 16 Corruptor, 14 Roach, +13 other | 22475: 57 Roach, 35 Zergling, 29 Hydralisk, +52 other | None/None | L162
2. 19:43-21:28 | P2 side (101,77) | 6275: 15 Hydralisk, 9 Roach, 9 Corruptor, +7 other | 16450: 34 Roach, 27 Hydralisk, 20 Zergling, +44 other | None/None | L166
3. 21:21-23:14 | P2 base (102,33) | 8700: 56 Zergling, 14 Corruptor, 14 Roach, +13 other | 10775: 38 Roach, 12 Zergling, 11 SporeCrawler, +38 other | None/None | L169
4. 23:30-28:14 | P2 base (117,60) | 17825: 89 Zergling, 28 Corruptor, 26 Hydralisk, +35 other | 31025: 98 Roach, 38 Hydralisk, 32 Zergling, +80 other | None/None | L170
5. 29:34-31:51 | P1 base (102,33) | 7200: 44 Zergling, 14 Roach, 12 Hydralisk, +16 other | 6450: 21 Drone, 17 Roach, 6 Overseer, +19 other | None/None | L175
(26 smaller engagements omitted; replay_report.py fights lists all)

## Tech (structure starts; Lair/Hive done)
P1: Extractor 1:14, SpawningPool 2:03, RoachWarren 2:56, EvolutionChamber 4:45, Lair 5:09, HydraliskDen 5:15, LurkerDen 5:47, InfestationPit 8:44, SporeCrawler 10:20, Hive 11:14, Spire 14:13, SpineCrawler 29:03; upgrades done by 10:00/15:00/end: 4/9/12
P2: SpawningPool 1:01, Extractor 1:41, RoachWarren 2:28, Lair 4:20, HydraliskDen 4:26, EvolutionChamber 5:20, InfestationPit 5:40, SpineCrawler 6:32, SporeCrawler 7:14, LurkerDen 7:41, Spire 8:12, BanelingNest 8:32, Hive 9:46, GreaterSpire 13:33, UltraliskCavern 26:47; upgrades done by 10:00/15:00/end: 9/17/18

Source: engine replay, both players, including what the policy did not see. More: python replay_report.py --help
