# scratch1-single-agent-b-zerg-9: decision no_change

**Decision:** no_change. The parent `scratch1-run2-gen5` remains the editing parent. No `policy.py`, `root.json` or `proposal.json` was written, as the solo contract requires for no_change.

**Blocker**
- The parent won 24/24 here (Medium to CheatInsane; CheatInsane at 25:09, 26:11 and 27:57). It also scored 1.0 on every seed in its admission round and in the gen6/7/8 rounds.
- Games repeat exactly per seed. In this batch, 20 of 24 parent/gen8 digest lines are identical.
- Selection needs at least 2 net improved pairs, so a candidate can at best tie.

**Why no small change either**
- gen6 lost seeds 7/16/24 and gen7 lost seeds 8/16/24, both in the 8:30-10:00 fights at cheat levels.
- gen8 tied 24/24, but its CheatInsane wins came later (25:36, 28:46 and 32:40).
- No area of the parent shows an observed failure. Runtime is healthy: p95 1.4-3.4 ms, final state ≤ 17 KB, 0 rejected intents in 23/24 games. The army reaches the enemy half by 370-735 s in every game.

**Recorded for later rounds** (plan.json priorities P2/P3)
- P2: CheatInsane games leave a 12-15 min margin to the 40:00 limit.
- P3: game 18 lost drones to a 7:02 roach attack (still won).
- A plan is warranted once a new seed, map or race produces a loss or a time limit.

**Checks run**
- Parent sha256 matches compared_policies gen5.
- plan.json required fields are present, with five phases.
- The strategy section is copied verbatim from the parent's plan.
- No games were run.
