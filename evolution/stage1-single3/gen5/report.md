# stage1-single-agent-zerg-5: solo_agent, decision no_change

**Decision:** keep the parent `stage1-single3-gen2` unchanged. No `policy.py`, `root.json` or `proposal.json` is written, as the solo contract requires for no_change.

## Why
- **Parent record:** the parent won 8 of 8 games against builtin Zerg Harder on Acropolis LE, finishing between 14:47 and 17:45. It lost 0 structures and ended every game with the enemy on 0 bases.
- **Selection cannot reward a change:** the parent's comparison games are cached (round 2, `actual_worker_started: false`), so it scores 1.0 on every seed. Paired selection needs candidate > parent, so a candidate can only tie or regress.
- **Round 4 already showed this:** the micro-only candidate `stage1-single3-gen4` tied all 8 seeds. Its metrics at 600 s match the parent's on every seed, so the seeds replay deterministically. It also did worse:
  - more army lost in 5 of 8 games (70,250 vs 56,275 in total);
  - slower wins in 6 of 8 (mean 16:36 vs 16:00).

  That is evidence that untested combat changes carry real regression risk.
- **Parent-retention rule:** no observed failure limits winning, and the rule does not allow changing an area without one.

## Checks run this call
- `PolicyInstance.from_directory('input/parent')` loads; bundle sha256 `42af9a86…`.
- `state_growth.py --match 07-stage1-single3-gen4 --policy parent` (the longest trace, 18:11): 3056 ticks, mean 1.3 ms, worst 6.2 ms. State stays flat at about 19 KB from game loop 15992 onward while own units grow from 205 to 336.
- `plan.json` was checked against the Planner contract fields: strategy areas, 5 phases, priorities and success_criteria.

## Deferred, not implemented
- **P1:** the first push at 11–12 min trades 2.6–8.1k army value. The next attempt should change the attack trigger or the enemy estimate, not focus fire.
- **P2:** at near-parity before 6:00, the home defence commits and trades badly.
- **P3:** the first overlord finishes about 6 s after 12/12 supply.

Reopen these when the evaluation can detect an improvement: new seeds, higher difficulty, another map, or a recorded parent loss.
