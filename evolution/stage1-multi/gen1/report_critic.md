# Critic re-review: stage1-multi-gen1 (parent initial)

**Verdict: approve.** Plan alignment: yes. Review gate: high_only. This is a pre-game review; no new game results are claimed.

## Prior issues
- **CR-1 (high): resolved.** Depletion no longer uses the transient "safe" flag. It must last 60 s with no replacement base available. Only an end_game entered by dominance or by the 25:00 rule is permanent; one entered by depletion is left after 30 s of recovery. The end-game sweep needs ≥60 army supply and no home threat, and hunter Zerglings and squads wait while the home is threatened.
  - Critic replays of all 8 recorded matches: seeds 1, 2, 4 and 5 no longer enter end_game (the prior draft did at 616–922 s). Seeds 3 and 8 enter only by dominance, at 1522.5 s and 1130.0 s.
- **CR-2 (medium): resolved.** A medium threat now clears to `macro`, so the AD1 facts can still escalate to high.
  - Seed 7 with early enemy Roaches and the Roach Warren hidden: macro at 270 s, then high at 283.2 s from `six_army_units_left_enemy_base`. worker_target drops 32 → 25 → 16.
- **CR-4 (medium): resolved.** Across all 8 replays, no squad exists while the home is threatened and the home force ratio is below 1.2 or the army is defending.
  - Perturbation on seed 8 at 1240 s, with 32 synthetic Roaches at the main: the 21-unit flank squad is dissolved on the first tick, all 21 units become home guards, and their move/attack orders target points about 4 tiles from the main.
- **CR-3 (low, Planner): still open, nonblocking.** Medium still clears at a fixed 4:30. The CR-2 fix narrows this risk, but the 270–283 s window remains.

## Other checks
- **Stability:** 0 exceptions; p95 tick 4–20 ms, worst 58 ms.
- **State size:** `state_growth.py` on seed 3 stays flat (48 → 142 → 92 KB while own units grow 43 → 299).
- **API:** no new IDs.
- **Offense:** launch triggers that need no scouting are unchanged.

## Limits
- The replays feed recorded parent observations, so the candidate's commands are not executed.
- The perturbation enemies are static and do not fight.
- The next postmortem must check that the army actually leaves home, reaches enemy structures and damages them, and must check live scouting.
