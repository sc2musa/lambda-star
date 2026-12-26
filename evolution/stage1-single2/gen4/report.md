# solo_agent — stage1-single-agent-zerg-4: decision no_change

**Decision:** retain the editing parent `stage1-single2-gen2` unchanged. No policy.py, root.json or proposal.json is written.

## Why
- The parent won all 8 recorded games against builtin Zerg Harder on AcropolisLE (game_default build), the same configuration as the next match. The wins came at 12:32-15:41 with 0 own structures lost, and every enemy base was destroyed.
- These games already covered the AI's default variants: pool-first Roach/Lair macro, an early Baneling Nest (seed 04), a 2:00 Roach Warren (seeds 05/06), Spire/Mutalisk, Lurker/Infestor and Ultralisk tech.
- The army leaves home. ≥half of it was in the enemy half for 82-100% of late samples, and the first 12 units reached the enemy half at 422-586 s.
- The evidence is identical to round 3, which also concluded no_change, so there are no new games. Under parent retention, a change needs an observed failure, and none exists. Against a parent that scores 1.0 on every seed, the paired rule can only tie or regress.

## Checks run in this call (offline, recorded observations only)
- `state_growth.py --match 03-stage1-single2-gen2 --policy parent`: 2635 ticks, mean 1.4 ms, worst 7.4 ms, state 8→26 KB while own units rose 32→243. No key grows with elapsed time.
- A temporary helper replayed the parent over all 16 traces via `code_policy.PolicyInstance`, including the 40:00 initial games and games ending with 0 own bases. There were 0 exceptions, the worst tick was 15.5 ms and final state was ≤28 KB. The helper was deleted afterwards.
- These checks show the code doesn't crash and state stays bounded. They don't measure game strength.

## Monitored, not changed
- P1: mid-game attacks between 7:00 and 10:30 trade about evenly (for example 05-stage1 1600 vs 1650; 07-stage1 2925 vs 2950). Deferred as D1.
- P2: 6-26 s of supply block before 10:00. Deferred as D2.
- Falsification: a parent loss or time limit, a base lost after an even mid-game trade, or an unseen build (12-pool, mass air) that the parent fails to hold should trigger a replan.
