# seed-700900014: P1 (stage2-run1-gen5) vs P2 (computer CheatInsane); P1 Defeat at 13:11
P1 (stage2-run1-gen5): supply>=190 never; hatcheries started 2 (1:11, 7:07), bases at end 0; peak army value 3225 at 10:36; peak bank 265m/735g at 7:01; army value killed/lost 5925/9450
P2 (computer CheatInsane): supply>=190 at 12:30; hatcheries started 5 (1:41, 6:34, 9:25, 10:47, ...), bases at end 6; peak army value 10650 at 13:11; peak bank 4003m/2314g at 13:11; army value killed/lost 9450/5925
Structures destroyed by P1: 0 worth 0
Structures destroyed by P2: 16 worth 2425 (SpineCrawler 3:59, SporeCrawler 11:31, Hatchery 11:37, SpineCrawler 12:16, SpineCrawler 12:20 ...)
Engagements: 7 (P1 lost less value in 3); first at 3:50

## Every 2 min (army-value = resource value of living army units)
time | P1 workers supply army-value bank(m/g) bases | P2 same
0:00 | 8 9/12 0 0/0 1 | 8 8/12 0 50/0 1
2:00 | 17 17/20 0 10/48 2 | 15 20/20 100 76/120 2
4:00 | 18 32/40 575 40/356 2 | 18 33/48 675 230/316 2
6:00 | 23 52/56 1375 45/661 2 | 30 64/64 1900 350/440 2
8:00 | 26 72/80 1975 25/658 3 | 43 84/100 2125 579/693 3
10:00 | 26 70/108 2225 40/296 3 | 62 135/140 4325 1018/800 4
12:00 | 25 49/96 1250 25/13 2 | 74 175/196 6750 1658/564 5
13:11 | 1 1/80 100 12/35 0 | 75 196/204 10650 4003/2314 6

## Army composition
time | P1 living army units | P2 living army units
5:00 | 5 Roach, 1 Zergling, 1 Queen | 21 Zergling, 8 Baneling, 1 Queen
10:00 | 13 Roach, 3 Queen, 2 Ravager | 9 Roach, 5 Lurker, 4 Hydralisk, 4 Zergling, 3 Queen, +2 other
13:11 | - | 15 Zergling, 11 Hydralisk, 9 Roach, 8 Infestor, 7 Lurker, +18 other

## Largest engagements
# start-end | where | P1 lost value: units | P2 lost value: units | P1 policy mode at start | replay.jsonl line
1. 3:50-4:13 | P1 base (144,58) | 625: 11 Zergling, 1 SpineCrawler, 1 Queen, +1 other | 1025: 17 Zergling, 8 Baneling | None/None | L58
2. 7:14-7:30 | P2 base (58,111) | 1000: 10 Roach | 725: 12 Zergling, 3 Baneling, 2 Roach | None/None | L60
3. 9:08-9:24 | P2 side (66,94) | 1750: 17 Roach, 2 Zergling | 1650: 8 Roach, 4 Zergling, 2 Lurker, +1 other | None/None | L61
4. 10:55-12:20 | P1 base (117,60) | 5325: 27 Roach, 8 Hydralisk, 2 Zergling, +9 other | 2950: 12 Roach, 10 Baneling, 5 Hydralisk, +3 other | None/None | L63
5. 12:14-13:11 | P1 main (142,33) | 4500: 24 Drone, 4 Roach, 4 Hydralisk, +17 other | 825: 5 Zergling, 4 Baneling, 1 Roach, +1 other | None/None | L64
(2 smaller engagements omitted; replay_report.py fights lists all)

## Tech (structure starts; Lair/Hive done)
P1: Extractor 1:15, SpawningPool 2:04, RoachWarren 2:57, SpineCrawler 3:06, SporeCrawler 9:13, Lair 9:49, HydraliskDen 9:54; upgrades done by 10:00/15:00/end: 0/0/0
P2: SpawningPool 0:54, Extractor 1:01, BanelingNest 2:24, RoachWarren 4:30, Lair 5:25, HydraliskDen 5:28, EvolutionChamber 6:48, LurkerDen 7:16, SpineCrawler 7:33, SporeCrawler 8:16, Spire 9:24, InfestationPit 9:26, Hive 11:17, Lair 12:17, GreaterSpire 12:42; upgrades done by 10:00/15:00/end: 7/12/12

Source: engine replay, both players, including what the policy did not see. More: python replay_report.py --help
