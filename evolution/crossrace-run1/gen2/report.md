# crossrace-run1-gen2 (solo round, parent crossrace-run1-gen1)

**Decision:** plan + candidate.

**Diagnosis (from evidence):** Against Terran and Protoss, the parent loses at the first wave (7:51–9:45). At that point it has 44–48 Drones and 93–98 supply, while the AI has 46–70 workers and 113–166 supply. Timed Spores and front Spines were destroyed without effect, and the race was only identified at 143–302 s. Zerg games (3/4 won) are kept unchanged.

**Changes (Terran/Protoss macro only, `tp_macro`):**
- D1: Drone scout at ~36 s that finds the enemy race.
- D2: Third Hatchery at 20 Drones (~2:20), Roach Warren at 34 Drones/3:30, Lair at 30 Drones/3:20.
- D3: Higher Drone targets (66–80).
- D4: Time-based army floor from 5:30 (to ~90 supply by 10:00); an enemy army seen at its own bases no longer counts as a threat before 6:00.
- D5: Wave warning that stops Drone production while an enemy army is in our half.
- D6: Queen count is towns + 2.
- D7: No timed Spores and no front Spines. Spores are built only after air or cloak evidence, or at 6:30 with 50 Drones.
- D8: Early Overseer.
- D9: Higher supply margins.
- D10: Gas schedule follows the new tech timings.

**Verified offline:**
- The loader accepts the files, and full replays of games 07/13/19 run without exceptions.
- Scout tests: 9/9 pass. Macro behaviour fixtures: 28/28 pass.
- Zerg parity with the parent on 4 games: 0 differences.
- Forced-Terran full replays run without exceptions.
- State growth stays bounded (≤32 KB).

**Limitations:**
- No live games were run.
- The D5 wave warning only starts 1–7 s before the first fights in the recorded traces, because the enemy army isn't seen earlier. It does not give early warning; the D4 time floor carries the defence (recorded in plan `capability_gaps`).
- Numeric thresholds need calibration from games.
