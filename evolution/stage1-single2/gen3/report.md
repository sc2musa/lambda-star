# stage1-single-agent-zerg-3 — solo_agent

**Decision: no_change.** The parent, stage1-single2-gen2, stays the active policy. No policy.py, root.json or proposal.json is written.

## Why
- The parent won all 8 recorded games against the current opponent (builtin Zerg Harder, default build, AcropolisLE, step 8). The wins came at 12:32–15:41. It lost 0 structures and destroyed every enemy base.
- Those games included the Harder AI's early Roach, Baneling, Mutalisk, Lurker/Infestor and Ultralisk variants. The parent beat all of them.
- Runtime is clean. There were 0 rejected intents and no node failures. Tick p95 was 2.6–3.6 ms and state was about 21 KB.
- I re-ran `state_growth.py` on the longest parent game (03, 15:41). It covered 2635 ticks with a mean of 1.3 ms and a worst of 6.6 ms. Total state went 6 → 26 → 25 KB while own units rose from 25 to 222.
- The parent-retention rule requires evidence that an area limits winning. The selection rule needs at least 2 improved pairs and 0 regressions, so a candidate cannot be selected over an 8/8 parent unless the parent loses. Any edit would add regression risk with no demonstrated upside.

## Weaknesses kept on watch (deferred, not changed)
- P1 / D1: mid-game attacks between 7:00 and 10:30 trade about evenly. Examples: seed 05 lost 1600 for 1650, then 1300 for 1600; seed 07 lost 2925 for 2950. All of these games were still won.
- P2 / D2: 6–26 s of supply block before 10:00. Maxing still happened by 11:04–12:30.

**What would trigger a replan:** any parent defeat or time limit, or structures lost to a counterattack in the 7:00–10:30 window.

## Files
- `plan.json` (decision=no_change). It keeps the parent's full strategy unchanged and records the evidence, a per-area retention decision, priorities, the deferred ideas and what would prove the decision wrong.
- `tool_journal.json`.
