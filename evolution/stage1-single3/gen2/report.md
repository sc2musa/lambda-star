# stage1-single3-gen2 (solo, decision: candidate)

**Base.** The editing parent is initial. Last round, stage1-single3-gen1 went 6–2 on the same seeds, where the parent went 2 wins, 4 defeats and 2 time limits. So that policy is the code base (justified in `plan.json` parent_retention), and only the areas with observed failures change.

**Why stage1-1 lost seeds 700400001 and 700400004** (traces and replays):
- Supply-blocked at 20/20–24/24 from about 2:10 to 2:53, because the unfinished natural counted as +6 supply. supply_blocked_seconds_at_300 was 58–62 in all 8 games.
- 600–1250 gas banked from 6:00 while minerals stayed below 120.
- The army stayed at 24–26 supply from 5:30 to 8:30. One fresh enemy sighting dropped the enemy estimate to 0.4× its prior.
- The Harder roach/hydra attack (8:20–9:30, 39–57 supply) wiped the army in 15 s. Reinforcements then died 2–10 supply at a time.

**Changes:**
- **C1 Supply:** the buffer ignores unfinished hatcheries and accounts for larva and queens.
- **C2 Gas:** workers per extractor follow the gas bank with hysteresis; extractors are gated; banked gas goes into ravagers.
- **C3 Army floor:** grows 30/42/54/60/72 supply through 6:00–11:00. A non-collapsing enemy estimate based on the replays. Leaving early needs 1.6× the estimate before 9:30. New bases are gated on the floor. Spines rise to 2–3.
- **C4 Defence:** commit when the whole force reaches 0.85× the threat; otherwise the army and queens mass at a hold point near the main.
- **C5 Watch zergling:** one zergling watches the enemy attack path from 5:00.
- **C6 Retained:** everything else from stage1-1 is unchanged.

**Verification (offline only, no games):**
- The policy loads with `code_policy.py`.
- 16 of 16 behavior checks pass. They replay the lost game's observations plus synthetic cases: supply, gas, floor, estimate, hold/commit, hysteresis, watch roles, maxed attack, and a 40-minute run where state stays bounded.
- All 16 evidence traces replay through the tree without exceptions: mean tick 0.6–2.5 ms, worst 12 ms, final state at most 36 KB.

**Untested assumptions:** all thresholds come from 16 replays and are untested live. The hold point and watch post use no pathing or terrain data.
