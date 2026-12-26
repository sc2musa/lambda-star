# seed-700900016: P1 (stage2-run1-gen5) vs P2 (computer CheatInsane); P1 Victory at 23:35
P1 (stage2-run1-gen5): supply>=190 at 14:31; hatcheries started 8 (1:11, 4:24, 8:02, 12:51, ...), bases at end 9; peak army value 9300 at 21:33; peak bank 11025m/4834g at 23:35; army value killed/lost 48075/29300
P2 (computer CheatInsane): supply>=190 at 10:00; hatcheries started 13 (1:38, 5:13, 6:32, 8:05, ...), bases at end 0; peak army value 10675 at 11:04; peak bank 8454m/8313g at 14:31; army value killed/lost 29300/48111
Structures destroyed by P1: 109 worth 13700 (SpineCrawler 11:43, SporeCrawler 11:47, SpineCrawler 11:48, Hatchery 11:52, SpineCrawler 13:55 ...)
Structures destroyed by P2: 0 worth 0
Engagements: 20 (P1 lost less value in 14); first at 8:59
P1 policy after reaching 190 supply: >=half the army in the enemy half 100% of samples; modes None 100% (army_activity.jsonl)

## Every 2 min (army-value = resource value of living army units)
time | P1 workers supply army-value bank(m/g) bases | P2 same
0:00 | 8 9/12 0 0/0 1 | 8 8/12 0 50/0 1
2:00 | 16 16/20 0 30/48 2 | 17 19/20 0 332/55 2
4:00 | 24 40/48 700 205/231 2 | 27 40/40 600 879/541 2
6:00 | 37 64/76 1550 65/28 3 | 44 94/96 2300 527/58 3
8:00 | 51 104/116 3500 85/296 4 | 67 151/152 5325 524/535 5
10:00 | 57 118/152 3825 145/182 4 | 73 199/204 7675 734/1313 6
12:00 | 78 156/200 4375 45/171 4 | 71 196/196 8925 5005/4675 5
14:00 | 78 183/204 6675 510/24 5 | 74 199/208 9500 6954/7241 6
16:00 | 82 191/208 6900 50/65 6 | 65 179/180 4600 4874/6746 5
18:00 | 83 199/208 7650 810/215 6 | 60 82/96 275 5444/8879 4
20:00 | 74 199/216 8950 1435/1821 9 | 33 39/44 100 6307/10241 4
22:00 | 78 198/220 9000 5875/3582 9 | 14 20/52 0 4827/11407 2
23:35 | 78 200/220 9300 11025/4834 9 | 0 1/0 0 4477/11407 0

## Army composition
time | P1 living army units | P2 living army units
5:00 | 14 Zergling, 3 Queen, 1 Roach | 12 Zergling, 8 Roach, 2 Queen
10:00 | 6 Roach, 5 Queen, 5 Hydralisk, 4 Lurker, 1 Ravager | 18 Roach, 16 Zergling, 11 Hydralisk, 5 Queen, 5 Infestor, +5 other
15:00 | 15 Hydralisk, 8 Queen, 8 Roach, 6 Lurker, 3 Ravager, +1 other | 10 Roach, 5 Queen, 5 Corruptor, 2 Zergling, 1 Infestor, +3 other
20:00 | 21 Hydralisk, 12 Roach, 8 Queen, 6 Lurker, 6 Ravager | 2 Hydralisk, 1 Queen
23:35 | 24 Hydralisk, 11 Roach, 8 Queen, 6 Lurker, 6 Ravager | -

## Largest engagements
# start-end | where | P1 lost value: units | P2 lost value: units | P1 policy mode at start | replay.jsonl line
1. 11:39-12:29 | P2 base (58,111) | 4425: 12 Hydralisk, 5 Roach, 5 Lurker, +4 other | 3500: 15 Baneling, 7 Roach, 4 Hydralisk, +9 other | None/None | L103
2. 14:10-18:58 | P2 base (58,111) | 13150: 50 Hydralisk, 30 Roach, 10 Ravager, +4 other | 39775: 76 Roach, 47 Drone, 46 Hydralisk, +143 other | None/None | L107
3. 18:30-20:00 | P2 main (33,138) | 900: 6 Roach, 2 Hydralisk | 7600: 12 Drone, 6 SporeCrawler, 6 Overlord, +38 other | None/None | L112
4. 20:01-21:12 | P2 base (32,85) | 1400: 10 Roach, 2 Ravager | 3775: 19 Drone, 9 SpineCrawler, 7 SporeCrawler, +10 other | None/None | L114
5. 21:17-22:20 | P2 base (73,138) | 600: 6 Roach | 4375: 18 Drone, 7 SpineCrawler, 6 SporeCrawler, +20 other | None/None | L116
(15 smaller engagements omitted; replay_report.py fights lists all)

## Tech (structure starts; Lair/Hive done)
P1: Extractor 1:14, SpawningPool 2:01, RoachWarren 2:56, EvolutionChamber 4:47, Lair 5:07, HydraliskDen 5:15, LurkerDen 5:47, InfestationPit 8:42, SporeCrawler 9:02, Hive 10:31, SpineCrawler 18:33; upgrades done by 10:00/15:00/end: 5/9/13
P2: SpawningPool 1:05, Extractor 1:20, RoachWarren 2:32, Lair 4:22, InfestationPit 4:27, HydraliskDen 5:04, EvolutionChamber 5:08, SpineCrawler 5:49, SporeCrawler 6:34, LurkerDen 7:03, Spire 8:00, BanelingNest 8:36, Hive 9:12, UltraliskCavern 12:19; upgrades done by 10:00/15:00/end: 10/18/19

Source: engine replay, both players, including what the policy did not see. More: python replay_report.py --help
