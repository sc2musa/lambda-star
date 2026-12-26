# stage1-league1-gen2 (solo: plan + implementation)

Decision: plan + candidate. Editing parent: stage1-league1-gen1, which went 8/8 vs Harder Zerg, 8/8 in self-play and 8/8 in the league.

## What the evidence shows
- The parent has no losses, so its working rules are retained: defense, attack state machine, scouting, micro and abilities.
- Its measurable weakness is the economy. At 5:00 it banks 459-694 gas while minerals are at 20-110 and 6-12 larvae sit idle (all 8 Harder games). Traces show gas at 400-700 from ~4:00 to 9:00.
- Lair, Glial Reconstitution and +1 attack come late (Lair 6:31-8:14). This is caused by a 4-Roach Lair gate and by research pausing on the time-based army floor.
- The parent was supply blocked for 6-23 s by 10:00.

## Changes (plan.json C1-C5)
- **C1:** The second extractor waits for the Lair, inferred aggression or 30 drones. Gas workers per extractor (0-3) follow stage-dependent bank thresholds with hysteresis.
- **C2:** The Lair starts at Warren + 26 drones + 3:30; it still waits for 4 Roaches when aggression is inferred. The Evolution Chamber comes at 28 drones; Glial needs 4 Roaches.
- **C3:** Research pauses only for observed threat (threat_need > 8) or an unfavorable home fight.
- **C4:** Larger overlord margins (4/4/8/12/16).
- **C5:** Everything else is retained.

## Verification (offline only; no SC2 game launched)
- The loader accepts the bundle; UNIT_TYPES are identical to the parent.
- Open-loop replay of 48 recorded traces (116,228 ticks): 0 exceptions, 0 invalid actors or targets, worst tick 16 ms, state ≤ 34 KB. state_growth.py over a 40-minute game shows no growing key.
- 21/21 targeted behavior checks pass: gas hysteresis and worker moves, extractor gating, Lair gating, research gating, supply margins, and a multi-tick tree run with unit deaths.

## Limitations
- The replays are open loop, so the economic gain, the threshold calibration and the mirror outcome are untested predictions.
- The predictions are in plan.json measurable_predictions.
