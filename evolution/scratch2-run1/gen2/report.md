# scratch2-run1-gen2 (solo, round 2)

**Decision:** plan + candidate. Edited from parent `scratch1-run2-gen8`.

**Strategy:** Keep the parent's roach/hydra/lurker macro, its economy and its attack waves. Change only the areas where the traces show losses:
- **C2:** hold the first big push 4.5 from the hall, next to the spines, with a target leash. Engage only at 1.4x power held for 3 s.
- **C3:** move drones off a hall that is about to be overrun.
- **C1:** start Evo #1 at about 4:15, ahead of the Lair, then +1/+1 and Glial.
- **C6:** cap gas-off time at 45 s.
- **C7:** take the 2nd overlord at 10 supply, cutting the 29 s opening supply block to about 8 s.
- **C4:** make 6 lings before the Roach Warren against early lings, and add more spines against banelings.
- **C5:** keep overseers alive.

The round-1 drone cap and wave gating were not carried over, because that candidate went 6/24.

**Checks (offline only):**
- The loader accepts the candidate.
- Behavior fixtures pass: opening 3/3, behaviors 21/21, early game 8/8.
- Replaying all 48 recorded traces (scratch1 and scratch2-zerg-1) gives 0 exceptions, 0 duplicate intents and 0 bad tags.
- Per-tick time is p95 ≤ 6.1 ms and max 21.7 ms, comparable to the parent. State stays at or below 31 KB.
- `state_growth` finds no growing key.

**Limits:** No live game was run. The replays are open-loop, so they cannot show the enemy reacting to our commands. The hold, evacuation and engage thresholds (1.4/1.1/1.5/1.2, leash 10) still need calibration in real games.
