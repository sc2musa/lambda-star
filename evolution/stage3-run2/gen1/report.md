# stage3-run2-gen1

Decision: candidate, edited from stage2-run1-gen5. No live SC2 game was run.

**Main finding.** The parent's 16 games split by when the enemy natural started: 7W-1L when it started by 99.2 s, 1W-6L-1 time limit when it started from 100.3 s (pool/gas-first rush builds). In the second group the first wave arrives at 190-275 s, before the parent has a working defence, and the Drone count stays near 25 until 10:00.

**Changes**
- Earlier pool, and a rush branch chosen at ~145 s from the dated enemy natural (H1, H2).
- Rush branch: 2 Queens, Roach Warren, one spine, Roaches; then Drones, then Roaches for the second wave (H3).
- Macro games: no idle Zerglings, third base at 28 Drones (H4); larvae go to whichever of Drones or army lags (H7).
- Drones evacuate only for close threats and shelter when no base is safe (H5).
- Stricter first launch and counterattack before 10:00 (H6); attack rules from 10:00 are the parent's.
- Mined-out bases leave the base limit, unemployed late Drones become spines (H9, H10).

**Checks.** All 16 recorded games replay open loop without errors or invalid intents, with 16/16 intended branch labels. In my simplified simulator the candidate survives 29/30 rush runs, the parent 4/30. The simulator is not SC2, and its waves were scripted from the same replays.

**Open risks**
- The rush cutoff (99.8 s) sits in a gap of only 1.1 s between the two groups.
- A rush dated as a macro build meets little army before 5:00.
- In the simulated macro push the candidate had no army advantage at 10:00.
- H9 showed no effect in the recorded late game I replayed.
