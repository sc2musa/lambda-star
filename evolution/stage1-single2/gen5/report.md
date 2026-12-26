# solo_agent — stage1-single-agent-zerg-5: decision no_change

**Decision:** keep the editing parent `stage1-single2-gen2` unchanged. Only `plan.json` is written. There is no `policy.py`, `root.json` or `proposal.json`, as the solo contract requires for no_change.

**Why**
- The parent won all 8 recorded games against the current setup: builtin Zerg Harder, default build, AcropolisLE, game_step 8.
  - Wins came at 12:32–15:41.
  - It lost 0 structures and finished with 6–9 bases to the opponent's 0.
  - It held every early build variant seen: Baneling nest, an early Roach Warren, Roach/Lair macro, plus Spire, Lurker and Infestor tech.
- These are the same games that rounds 3 and 4 reviewed. Both rounds ended NO_CHANGE, so no new games have been played since.
- The parent scores 1.0 on every seed. Under the paired selection rule (min 2 improved pairs, 0 regressed, a tie keeps the parent), no candidate can be selected over it. Any edit could only tie or regress.
- The leftover weaknesses never decided a game, so the parent-retention rule gives no reason to change them:
  - Mid-game trades around 7:00–10:30 were roughly even.
  - Supply was blocked for 6–26 s before 10:00.
  - The plan's `priorities` and `deferred_ideas` keep both weaknesses visible.

**Checks run this call (offline, no SC2)**
- `code_policy.bundle_identity(input/parent)` matches the identity recorded in `feedback.json` for the 8 games (bundle `e03ac41f…a5a0e`).
- 600 recorded observations from game 00 were ticked through `PolicyInstance.from_directory(input/parent)` with no exception.
- Recorded metrics for all 8 games: 0 rejected intents, tick p95 2.6–3.6 ms (max 16.3 ms), final state 20–23 KB. There is no runtime or state-growth defect to repair.
- `plan.json` passed a self-check against the Planner contract's required fields. The strategy is copied without edits from `evidence/compared_plan.json`, and all five phases are present.

**What would justify a replan:** a parent loss or time limit in a future batch, a base lost while the army is depleted after a mid-game trade, or an unseen opponent build (for example a 12-pool or a mass air switch) that the parent fails to hold.
