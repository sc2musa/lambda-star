# stage1-league1-gen4 (solo: plan + implementation)

**Decision:** candidate. Editing parent: stage1-league1-gen1. Files: plan.json, policy.py, root.json, proposal.json, static_validation.json, tool_journal.json.

## What the evidence showed
- The parent won 8/8 against Harder. gen3 beat the parent 8-0 in self-play but lost Harder seeds 6 and 7. Those are the only seeds it did not win with its push where aggression was inferred before 3:00 (aggression_at 144/150 s). In self-play aggression was inferred at 205–219 s or never.
- In game 06 gen3's greedy economy left it with 41 army supply at 505 s against the parent's 48.5. Its first push launched at 555 s instead of 505 s and failed.
- gen3's long-game rules then lost slowly:
  - the 80-supply late gate kept a 67–81-supply army at home from 650 s to 1700 s;
  - it built 9 townhalls while it had only 32–43 drones;
  - 90–140 larvae idled while every larva that was used went to army;
  - gas banked at 400–800 while minerals stayed near zero.

## Strategy (plan.json)
- **Scouting chooses the opening (C1).** If aggression is inferred by 3:00, the **safe** branch runs the parent's rules (C2): gas timing and staffing, overlord margins, Lair after 4 Roaches, Evo at 30 drones, research gated by army need. It lasts until the first push is resolved, or 15:00 at the latest. Otherwise the **greedy** branch runs gen3's economy (C3), which won the mirror.
- **Fixes adopted from gen3 in every branch (C4):** only live extractors count and dry ones are replaced; scoped resource reservations; sticky late game; small home threats no longer recall an attacking army; Metabolic Boost; late upgrade waivers.
- **New long-game rules:**
  - **C5:** the late gate drops the 80-supply floor and uses 0.6 × the decaying enemy estimate.
  - **C6:** late expansions wait until mineral slots are filled, with at most one building unless banking over 1200.
  - **C7:** drones are rebuilt from 12:00 while the army is gathering.
  - **C8:** the gas band is [400,200] from the Lair onward.
- Every other area keeps the parent's behaviour (C9). Retained/adopted/new is marked area by area in plan.json.

## Verification (offline only; no SC2 games were run)
- The bundle loads with `code_policy`. 49/49 unit checks pass.
- **Parent's safe-seed games 04–06:** gen4 makes the same macro decisions as the parent until the first push, apart from one opening drone at 11 s. Game 06 is identical through the whole game.
  - This check exposed a bug: gen3's overlord margin spent the 3:05 overlord money on Zerglings. The safe branch now uses the parent's margins.
- **Self-play and normal seeds:** gen4 makes the same decisions as gen3 in all 8 self-play traces to 8:00, and its army modes match gen3's on the normal seeds to 16:40.
- **gen3's 28-minute loss, same observations:** gen4 launches at 711 s and 1009 s where gen3 never launched, and issues 1 expansion build instead of 7.
- **Full tree over 19 traces:** 0 exceptions and 0 invalid intents. Tick time p95 ≤ 3.6 ms, max 7.8 ms. State is 14–20 KB and bounded (`state_growth.py`); the only new state keys are scalars.

## Unresolved / assumptions
- Win rates are predictions, not results: 8/8 against Harder and at least 5/8 against the parent are untested. Replays cannot execute the policy's own commands.
- The 180 s cutoff, the 0.6 estimate share, the 16-slot expansion gate and the 75% drone-recovery threshold are calibration values.
- Kiting, surrounds, Lurkers/Infestors/Vipers and burrow remain deferred.
