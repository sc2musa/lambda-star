# Coding repair: stage1-multi-nopostmortem-gen1 (revision 1)

**Decision: candidate.** I started from the reviewed draft (`input/candidate`) and applied the revised plan's C1, C2 (with BO13X and A8), C12 and C13. C3–C11 behaviour is kept as reviewed. `root.json` is unchanged.

## Review issues
- **CR-01 (latch had no reachable exit):**
  - I first reproduced the defect on the unchanged candidate. In the seed-5 replay the latch was still active at 580 s, with worker_target 26 and next_technology returning None.
  - `update_safety_latch` now exits at the first of these:
    - X1: the attack has been held, home quiet ≥40 s, ≥8 roaches.
    - X2: quiet ≥20 s, ≥10 roaches, home power ≥1.2× the enemy estimate.
    - X3: 6:00 with 10 s quiet, or 7:00 unconditionally.
    - X4: the enemy is greedy, with ≥10 roaches.
  - "Quiet" means no more than 1 enemy combat supply within 25 of any own townhall, counting only units visible now.
  - `exit_safety_latch` starts the BO13X catch-up on the exit tick. It changes `worker_target`, `expansion_plan`, `next_technology` (Lair right after the exit), `gas_demand`, `roach_floor`, the 2:1 larva split, and the scout lings (`scout_replacement_due`/`ling_scouts`).
  - The army leaves natural_hold on exit.
  - `select_phase` moves to mid_game once the exit is ≥60 s old and both a third (or rebuilt natural) and the Lair have started.
  - A8 handles later waves: army-only larvae, worker_target is never lowered, one extra spine at the attacked base, and the latch is never re-entered.
- **CR-02 (biased attack ledger):**
  - Each enemy tag is counted once per latch; the set is cleared on exit.
  - Kills are now credited to completed army units, queens, spines and spores within 9, including near a townhall under construction. Overlords and drones get no credit.
- **CR-03 (endless relaunch cycling):**
  - `begin_retreat` records a since-launch trade when there was no engagement episode.
  - After 1 failed launch, a max/bank relaunch within 60 s needs 0.75× the remembered force, or it is redirected to an objective at least 25 tiles from that force (`relaunch_after_failure`).
  - After 2 failures: trade_lock, a 120 s margin, the A7 shift, and a hold at the forward staging point. The hold ends at 190 supply with 2000 minerals, at ratio ≥1.0, or after 90 s.
  - A successful trade or a structure kill resets the count.
- **CR-04 (scouting geometry):**
  - The watch point is now 8 tiles from the enemy natural, and viewers count within 10.
  - Absence now needs a continuous 3 s look.
  - New trace milestones record scout arrivals, the first enemy-natural fact and the classification facts.

## Bug found during verification
My first `observe_enemy_natural` edit moved the enemy-natural drone count into the no-viewer branch, which would have broken X4. It is fixed, and the new X4 fixture covers it.

## Verification (offline only; no SC2 games)
- **Loader and static checks:** the bundle loads under `code_policy.py`. All parent UNIT_TYPES are retained, there are 0 undefined names and 0 arity mismatches, and the new IDs match ids.json.
- **Seed-5 replay:**
  - The latch enters at 207.5 s and exits at 360 s (X3_deadline_6_00_quiet).
  - worker_target is 35 on the exit tick and 38 by 380 s. Expansion reports "third" from 360 s.
  - The army launches at about 440 s, and the phase reaches mid_game at 511 s.
  - The ledger counts each tag once on all 427 latched ticks.
- **Synthetic fixtures:** 46/46 pass. They cover:
  - X1, X2, both X3 deadlines and X4.
  - The latched posture and the BO13X timings (the Lair is returned on the exit tick).
  - A second wave after exit (no re-latch, army-only larvae, worker target held, A8 spine).
  - Ledger credit.
  - A kinematic C13 run against a superior enemy group: redirect, then lock at staging, then relaunch after 90 s.
  - A hygiene check that every tag-keyed record belongs to a live unit.
- **All 8 seed replays:** 0 exceptions and 0 intent integrity problems.
- **state_growth:** seed 1 on the final build peaks at 167 KB and ends at 108 KB; seed 5 peaks at 151 KB. No key grows over time.
- **Paired seed-5 timing:** p95 70.3 ms for the candidate, 61.7 ms after the repair.

## Limitations
- **No Lair check in the seed-5 replay:** the parent's world had already started its Lair (about 5:48) before the exit, so the replay cannot show next_technology returning a Lair. The fixture covers that instead.
- **Untestable offline:** latch entry, the deadlines and the C13 thresholds cannot be checked without live games, and kills are inferred from vanished tags.
- **Weak check:** `C2d_expansion_waits_under_pressure` passes trivially, because the third base was already started in that fixture.
