# seed-700900009: P1 (stage2-run1-gen5) vs P2 (computer CheatInsane); P1 Defeat at 10:42
P1 (stage2-run1-gen5): supply>=190 never; hatcheries started 2 (1:10, 6:28), bases at end 0; peak army value 2525 at 7:30; peak bank 140m/234g at 8:34; army value killed/lost 2175/6250
P2 (computer CheatInsane): supply>=190 never; hatcheries started 4 (1:48, 4:53, 7:42, 9:22), bases at end 5; peak army value 7375 at 10:42; peak bank 2195m/1240g at 10:36; army value killed/lost 6250/2175
Structures destroyed by P1: 0 worth 0
Structures destroyed by P2: 14 worth 2175 (SpineCrawler 4:54, Hatchery 8:26, SpineCrawler 9:02, SpineCrawler 9:05, Hatchery 9:26 ...)
Engagements: 3 (P1 lost less value in 0); first at 4:35

## Every 2 min (army-value = resource value of living army units)
time | P1 workers supply army-value bank(m/g) bases | P2 same
0:00 | 8 9/12 0 0/0 1 | 8 8/12 0 50/0 1
2:00 | 16 16/20 0 15/48 2 | 16 18/20 0 108/85 2
4:00 | 22 40/48 800 40/218 2 | 17 40/48 1025 859/167 2
6:00 | 25 58/64 1475 50/207 2 | 32 61/72 1675 496/746 3
8:00 | 35 79/100 2100 5/135 3 | 47 106/116 2875 633/1273 4
10:00 | 35 35/80 0 25/152 0 | 66 150/160 5400 1578/1247 5
10:42 | 1 1/80 0 25/152 0 | 73 186/188 7375 2032/1030 5

## Army composition
time | P1 living army units | P2 living army units
5:00 | 3 Roach, 2 Queen | 9 Zergling, 6 Roach, 1 Queen
10:00 | - | 14 Roach, 10 Hydralisk, 6 Zergling, 4 Queen, 2 Ravager, +5 other

## Largest engagements
# start-end | where | P1 lost value: units | P2 lost value: units | P1 policy mode at start | replay.jsonl line
1. 4:35-5:13 | P1 side (133,71) | 1125: 19 Zergling, 4 Roach, 1 SpineCrawler, +1 other | 550: 22 Zergling | None/None | L48
2. 7:55-9:39 | P1 base (117,60) | 4675: 27 Roach, 4 Queen, 2 Zergling, +8 other | 1750: 10 Roach, 9 Zergling, 5 Baneling, +1 other | None/None | L49
3. 9:08-10:27 | P1 main (142,33) | 4225: 34 Drone, 7 Roach, 3 Hydralisk, +8 other | 50: 2 Zergling | None/None | L50

## Tech (structure starts; Lair/Hive done)
P1: Extractor 1:14, SpawningPool 2:01, RoachWarren 2:56, SpineCrawler 3:31, EvolutionChamber 7:19, Lair 8:01, HydraliskDen 8:48; upgrades done by 10:00/15:00/end: 0/0/0
P2: SpawningPool 0:59, Extractor 1:11, RoachWarren 1:48, BanelingNest 3:38, EvolutionChamber 5:29, Lair 5:39, HydraliskDen 5:42, SpineCrawler 7:12, SporeCrawler 8:04, LurkerDen 8:09, InfestationPit 8:17, Spire 8:49, Hive 10:38; upgrades done by 10:00/15:00/end: 6/9/9

Source: engine replay, both players, including what the policy did not see. More: python replay_report.py --help
