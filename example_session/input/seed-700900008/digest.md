# seed-700900008: P1 (stage2-run1-gen5) vs P2 (computer CheatInsane); P1 Defeat at 12:20
P1 (stage2-run1-gen5): supply>=190 never; hatcheries started 1 (1:10), bases at end 0; peak army value 2700 at 10:36; peak bank 65m/747g at 11:04; army value killed/lost 5025/6575
P2 (computer CheatInsane): supply>=190 never; hatcheries started 6 (1:41, 6:18, 7:38, 9:14, ...), bases at end 7; peak army value 7575 at 12:20; peak bank 1638m/2271g at 12:20; army value killed/lost 6575/5025
Structures destroyed by P1: 0 worth 0
Structures destroyed by P2: 10 worth 1375 (SpineCrawler 3:54, SpineCrawler 7:45, SpineCrawler 11:12, Hatchery 11:24, SporeCrawler 12:01 ...)
Engagements: 4 (P1 lost less value in 2); first at 3:52

## Every 2 min (army-value = resource value of living army units)
time | P1 workers supply army-value bank(m/g) bases | P2 same
0:00 | 8 9/12 0 0/0 1 | 8 8/12 0 50/0 1
2:00 | 17 17/20 0 20/52 2 | 14 20/20 150 84/140 2
4:00 | 18 30/40 475 45/360 2 | 18 36/48 825 252/337 2
6:00 | 17 36/40 875 25/613 2 | 32 58/64 1700 419/541 2
8:00 | 16 30/56 500 50/693 2 | 42 70/100 1525 399/517 4
10:00 | 16 62/64 2275 5/695 2 | 59 133/136 4100 842/739 5
12:00 | 15 19/76 0 10/761 1 | 69 184/184 7025 1388/1817 6

## Army composition
time | P1 living army units | P2 living army units
5:00 | 1 Zergling, 1 Roach | 19 Zergling, 4 Baneling, 1 Queen
10:00 | 17 Roach, 2 Queen, 1 Zergling, 1 Ravager | 13 Roach, 7 Hydralisk, 4 Queen, 4 Zergling, 2 Ravager, +1 other
12:20 | - | 17 Roach, 13 Hydralisk, 5 Queen, 4 Ravager, 4 Zergling, +7 other

## Largest engagements
# start-end | where | P1 lost value: units | P2 lost value: units | P1 policy mode at start | replay.jsonl line
1. 3:52-4:32 | P1 base (31,113) | 1075: 11 Zergling, 4 Roach, 2 Queen, +1 other | 1125: 21 Zergling, 8 Baneling | None/None | L54
2. 7:15-7:53 | P1 base (31,113) | 1850: 14 Roach, 1 Ravager, 1 Queen, +1 other | 2275: 14 Zergling, 9 Baneling, 8 Roach, +3 other | None/None | L55
3. 10:41-12:16 | P1 base (31,113) | 4075: 26 Roach, 3 Zergling, 2 Ravager, +6 other | 2200: 12 Roach, 6 Zergling, 4 Hydralisk, +1 other | None/None | L56
4. 11:48-12:20 | P1 main (33,138) | 1600: 14 Drone, 3 Roach, 2 Extractor, +4 other | 300: 1 Roach, 1 Overseer | None/None | L57

## Tech (structure starts; Lair/Hive done)
P1: Extractor 1:14, SpawningPool 2:02, RoachWarren 2:56, SpineCrawler 3:10, SporeCrawler 10:45; upgrades done by 10:00/15:00/end: 0/0/0
P2: SpawningPool 0:54, Extractor 0:55, BanelingNest 2:24, RoachWarren 4:24, Lair 5:33, HydraliskDen 5:34, EvolutionChamber 6:45, SpineCrawler 7:35, SporeCrawler 8:18, InfestationPit 8:20, LurkerDen 8:52, Spire 9:12, Hive 10:32, Lair 11:32, UltraliskCavern 11:50; upgrades done by 10:00/15:00/end: 8/11/11

Source: engine replay, both players, including what the policy did not see. More: python replay_report.py --help
