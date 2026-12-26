# seed-700900010: P1 (stage2-run1-gen5) vs P2 (computer CheatInsane); P1 Victory at 23:25
P1 (stage2-run1-gen5): supply>=190 at 16:33; hatcheries started 8 (1:11, 4:15, 11:07, 13:19, ...), bases at end 9; peak army value 9400 at 22:30; peak bank 6530m/4249g at 23:25; army value killed/lost 46925/26400
P2 (computer CheatInsane): supply>=190 at 9:31; hatcheries started 14 (1:30, 5:35, 6:55, 8:15, ...), bases at end 0; peak army value 10425 at 11:33; peak bank 14649m/15411g at 20:00; army value killed/lost 26400/46949
Structures destroyed by P1: 104 worth 13250 (SpineCrawler 11:37, SporeCrawler 11:40, SpineCrawler 11:40, SpineCrawler 11:43, SpineCrawler 11:45 ...)
Structures destroyed by P2: 0 worth 0
Engagements: 20 (P1 lost less value in 18); first at 8:39
P1 policy after reaching 190 supply: >=half the army in the enemy half 100% of samples; modes None 100% (army_activity.jsonl)

## Every 2 min (army-value = resource value of living army units)
time | P1 workers supply army-value bank(m/g) bases | P2 same
0:00 | 8 9/12 0 0/0 1 | 8 8/12 0 50/0 1
2:00 | 17 17/20 0 15/48 2 | 17 20/20 0 159/0 2
4:00 | 25 38/48 700 295/260 2 | 28 61/64 800 253/263 2
6:00 | 28 63/76 2075 10/237 3 | 42 100/112 2800 715/225 3
8:00 | 41 97/108 3225 70/76 3 | 61 153/156 5775 1033/257 4
10:00 | 48 108/132 3750 15/259 3 | 72 181/204 6100 911/1401 6
12:00 | 60 124/164 4200 35/241 4 | 67 200/204 8875 2330/3685 5
14:00 | 69 184/184 7975 225/180 5 | 71 200/208 9925 8254/8070 6
16:00 | 77 172/204 6650 105/397 6 | 70 196/200 7700 11764/11896 7
18:00 | 79 198/208 7300 530/26 6 | 61 153/148 2700 12299/14467 5
20:00 | 77 200/200 8900 1400/649 7 | 59 76/76 250 14649/15411 3
22:00 | 76 198/212 8800 2645/2877 9 | 20 31/40 75 11229/14037 3
23:25 | 78 198/212 9200 6530/4249 9 | 0 0/8 0 10562/13700 0

## Army composition
time | P1 living army units | P2 living army units
5:00 | 14 Zergling, 3 Queen, 2 Roach | 13 Roach, 6 Zergling, 2 Queen
10:00 | 5 Queen, 5 Lurker, 5 Hydralisk, 2 Roach, 1 Zergling, +1 other | 12 Zergling, 8 Roach, 7 Hydralisk, 4 Queen, 4 Lurker, +7 other
15:00 | 8 Lurker, 7 Queen, 6 Roach, 4 Hydralisk, 1 Zergling, +1 other | 16 Hydralisk, 14 Roach, 6 Queen, 4 Viper, 2 Ravager, +5 other
20:00 | 18 Hydralisk, 12 Roach, 9 Lurker, 8 Queen, 4 Ravager | 4 Zergling, 3 Hydralisk, 2 Roach, 1 Queen
23:25 | 18 Hydralisk, 10 Lurker, 8 Queen, 8 Roach, 6 Ravager | -

## Largest engagements
# start-end | where | P1 lost value: units | P2 lost value: units | P1 policy mode at start | replay.jsonl line
1. 9:37-10:17 | P1 base (117,60) | 2450: 12 Roach, 7 Hydralisk, 1 Ravager | 5425: 20 Roach, 11 Zergling, 9 Hydralisk, +8 other | None/None | L99
2. 13:54-15:07 | P2 side (69,96) | 5900: 20 Hydralisk, 17 Roach, 4 Ravager, +2 other | 8125: 26 Roach, 15 Zergling, 11 Hydralisk, +18 other | None/None | L102
3. 16:33-18:56 | P2 base (73,138) | 7825: 30 Roach, 24 Hydralisk, 5 Ravager, +2 other | 22925: 55 Roach, 39 Hydralisk, 37 Zergling, +82 other | None/None | L105
4. 18:39-20:10 | P2 base (32,85) | 1850: 7 Roach, 5 Hydralisk, 2 Ravager | 9350: 32 Drone, 24 Roach, 11 SporeCrawler, +40 other | None/None | L107
5. 20:47-23:21 | P2 base (31,113) | 2000: 8 Roach, 8 Hydralisk | 11675: 27 Drone, 17 Zergling, 13 Hydralisk, +53 other | None/None | L111
(15 smaller engagements omitted; replay_report.py fights lists all)

## Tech (structure starts; Lair/Hive done)
P1: Extractor 1:15, SpawningPool 2:03, RoachWarren 2:56, SpineCrawler 4:25, Lair 5:03, EvolutionChamber 6:01, HydraliskDen 6:07, LurkerDen 6:41, SporeCrawler 8:53, InfestationPit 11:33, Hive 14:03; upgrades done by 10:00/15:00/end: 3/8/13
P2: SpawningPool 1:02, Extractor 1:43, RoachWarren 2:29, Lair 4:20, EvolutionChamber 5:26, HydraliskDen 5:28, InfestationPit 5:31, SpineCrawler 5:37, SporeCrawler 6:19, LurkerDen 7:01, Spire 8:28, BanelingNest 8:52, Hive 8:53, UltraliskCavern 21:20; upgrades done by 10:00/15:00/end: 9/17/17

Source: engine replay, both players, including what the policy did not see. More: python replay_report.py --help
