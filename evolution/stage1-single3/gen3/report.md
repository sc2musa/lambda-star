# stage1-single-agent-zerg-3 — solo_agent: decision `no_change`

**Result:** `plan.json` with `decision=no_change`. No policy.py, root.json or proposal.json was written. The parent `stage1-single3-gen2` stays the active policy, unchanged.

## Why
- **Parent at the ceiling:** the parent won all 8 games against builtin Zerg Harder on Acropolis LE (14:47–17:45).
  - It lost 0 structures in every game, and the enemy ended with 0 bases.
  - The AI's default builds varied: roach/ling all-in, ling/bane, mutalisks, infestor/viper/lurker. All were beaten.
- **No candidate can be selected this round:** comparison games for the parent are cached (`cached_from` in result.json), so the parent scores 1.0 on every seed.
  - The selection rule counts an improved pair only when the candidate scores higher, so no improvement is possible.
  - Ties keep the parent, and any defeat counts as a regression.
- **Remaining issues never decided a game:**
  - Opening: a 6 s first-overlord wait at 0:34–0:40, and the larva gap at 2:24–2:35, which is the queen/hatchery saving window.
  - First push (11–12 min): it meets an enemy army 35–40 % larger than our estimate. Three of 8 pushes lost 20–50 supply and retreated, and each game was still won after the remax.
  - Seed 700400007: one near-even home fight at 4:54 lost 1100 against 775.
  - The levers that would fix these (attack trigger, defence commit ratio) change every game's course, and no offline check can show they improve combat. A change could only tie or lose.
- **Army staying home (the main AGENTS.md concern) is resolved for this parent:**
  - 12 army units reach the enemy half at 670–746 s.
  - After 190 supply, at least half the army is in the enemy half in 100 % of samples.
  - It destroys 25–48 enemy structures per game.

## Checks run
- Read the whole parent, `compared_plan.json`, all 8 parent digests, and fights/timelines for seeds 0, 2, 6 and 7.
- Read the mode transitions in all 8 policy traces and scanned the first 300 s for supply blocks and larva gaps.
- Replayed the seed-8 trace through the parent with `state_growth.py`: 2982 ticks, mean 1.2 ms, worst 3.8 ms, state flat at 17 KB.

## Deferred, not implemented
P1 (first-push estimate and size), P2 (commit ratio before 6:00) and P3 (opening overlord timing) are recorded in `plan.json` priorities for the next round. Reopen the plan when the evaluation can detect an improvement: new seeds, a higher difficulty, or a parent defeat.
