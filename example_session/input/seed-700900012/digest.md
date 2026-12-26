# seed-700900012: P1 (stage2-run1-gen5) vs P2 (computer CheatInsane); P1 Defeat at 12:57
P1 (stage2-run1-gen5): supply>=190 never; hatcheries started 2 (1:10, 5:55), bases at end 0; peak army value 3875 at 10:00; peak bank 85m/380g at 11:33; army value killed/lost 5375/9375
P2 (computer CheatInsane): supply>=190 at 11:04; hatcheries started 6 (1:48, 5:53, 7:34, 8:56, ...), bases at end 7; peak army value 8950 at 12:57; peak bank 5388m/4026g at 12:57; army value killed/lost 9375/5375
Structures destroyed by P1: 0 worth 0
Structures destroyed by P2: 22 worth 2875 (SpineCrawler 4:37, SpineCrawler 10:31, SporeCrawler 11:03, Extractor 11:08, Hatchery 11:11 ...)
Engagements: 5 (P1 lost less value in 1); first at 4:10

## Every 2 min (army-value = resource value of living army units)
time | P1 workers supply army-value bank(m/g) bases | P2 same
0:00 | 8 9/12 0 0/0 1 | 8 8/12 0 50/0 1
2:00 | 17 17/20 0 25/48 2 | 16 18/20 0 151/90 2
4:00 | 20 36/48 750 60/214 2 | 18 43/56 1125 897/231 2
6:00 | 26 62/64 1650 25/195 3 | 32 69/80 1950 375/508 3
8:00 | 30 73/100 2325 120/66 3 | 53 116/116 3300 588/409 4
10:00 | 44 108/116 3875 65/83 3 | 72 164/168 6000 1528/1430 5
12:00 | 48 66/100 750 50/275 1 | 75 194/208 8575 2506/2410 7
12:57 | 1 1/80 0 135/279 0 | 74 198/212 8950 5388/4026 7

## Army composition
time | P1 living army units | P2 living army units
5:00 | 7 Roach, 2 Queen, 1 Zergling | 24 Zergling, 6 Roach, 1 Queen
10:00 | 14 Roach, 5 Queen, 5 Hydralisk, 2 Ravager, 2 Zergling, +1 other | 20 Roach, 8 Hydralisk, 4 Queen, 4 Infestor, 4 Baneling, +6 other
12:57 | - | 19 Roach, 14 Zergling, 11 Hydralisk, 6 Queen, 6 Infestor, +9 other

## Largest engagements
# start-end | where | P1 lost value: units | P2 lost value: units | P1 policy mode at start | replay.jsonl line
1. 4:10-4:38 | P1 side (127,69) | 575: 15 Zergling, 1 Roach, 1 SpineCrawler | 450: 4 Roach, 2 Zergling | None/None | L56
2. 7:12-7:32 | P1 base (117,60) | 1175: 10 Roach, 1 Queen, 1 Zergling | 1500: 16 Zergling, 8 Baneling, 5 Roach | None/None | L57
3. 10:05-10:31 | P1 side (105,72) | 3275: 14 Roach, 3 Lurker, 2 Hydralisk, +5 other | 2000: 13 Roach, 4 Zergling, 4 Baneling, +2 other | None/None | L58
4. 10:54-12:14 | P1 base (144,58) | 4800: 11 Roach, 9 Hydralisk, 5 Queen, +15 other | 2150: 15 Zergling, 5 Roach, 3 Mutalisk, +5 other | None/None | L59
5. 12:12-12:51 | P1 main (142,33) | 4675: 46 Drone, 2 Queen, 2 Extractor, +11 other | 150: 1 Hydralisk | None/None | L60

## Tech (structure starts; Lair/Hive done)
P1: Extractor 1:14, SpawningPool 2:02, RoachWarren 2:55, SpineCrawler 3:33, EvolutionChamber 6:34, Lair 7:13, HydraliskDen 7:19, LurkerDen 8:24, SporeCrawler 10:19; upgrades done by 10:00/15:00/end: 1/3/3
P2: SpawningPool 0:57, Extractor 1:10, RoachWarren 1:46, BanelingNest 4:00, Lair 5:38, HydraliskDen 5:43, InfestationPit 5:46, EvolutionChamber 6:52, SpineCrawler 8:14, Spire 8:40, LurkerDen 8:59, SporeCrawler 9:01, Hive 10:32, Lair 11:29, UltraliskCavern 12:08; upgrades done by 10:00/15:00/end: 8/13/13

Source: engine replay, both players, including what the policy did not see. More: python replay_report.py --help
