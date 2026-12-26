# Planner replan: stage1-multi-nopostmortem-gen1 (parent initial), revision 1

**Decision:** plan. This is the no_postmortem ablation, so `feedback_response` is empty. Review issues CR-01 to CR-04 are handled in the changes and mapped in `review_issue_resolution`.

## Why replan
- The pre-game review passed the implementation of C1–C11: IDs, state growth, opening timings, standard-path expansion, attack departure, retreat/regroup and tick cost (K1–K3, K5–K9).
- It blocked on **CR-01**, a design flaw in the plan itself: the one-base safety latch had no exit that could be reached after a held attack.
  - In the seed-5 replay the latch stayed on from 3:27 to 18:20.
  - Throughout, the policy was held at 26 drones, 1 extractor, no Lair and no third base.

## What changed (everything else in the plan is kept as reviewed)
- **C2, guaranteed exit (CR-01).** The latch is now a short insurance window that can only be entered once. It ends at the first of four conditions:
  - **X1:** an attack came in, then the home has been quiet for 40 s, with at least 8 roaches.
  - **X2:** the home has been quiet for 20 s, we have at least 10 roaches, and home power is at least 1.2× the enemy estimate.
  - **X3:** a deadline. It exits at 6:00 if we are not engaged, and unconditionally at 7:00.
  - **X4:** the enemy is scouted being greedy, and we have at least 10 roaches.
  - The 60%-killed exit and the "no enemy within 40 of the natural" exit are removed.
- **BO13X catch-up after exit:**
  - Drone target goes from 26 straight to 38–44.
  - The third base (or a rebuilt natural) starts at once.
  - The Lair starts from gas banked during the latch.
  - Extractors 2–4 follow, and scout lings resume within 20 s.
  - An army floor applies: 10 roaches at exit, 12 by 6:30, 32 army supply by 7:30.
- **Second waves and phase:**
  - A new rule, A8, handles a second wave by switching larvae to army only. It never re-enters the latch and never lowers the drone target.
  - early_game can now advance to mid_game without the latch blocking it.
- **C12, attack ledger (CR-02):**
  - Each enemy tag is counted once per latch.
  - Kills by spines and queens, and kills near a natural still under construction, are now credited.
  - The ledger now only feeds the counter-push trigger and diagnostics.
- **C13, learning after failed launches (CR-03):**
  - A retreat without an engagement episode is now recorded as a trade.
  - After 1 failed launch, the next one must either attack a base at least 25 tiles from the enemy force or wait for a 0.75 ratio.
  - After 2 failures, the army holds at the forward staging point, not at home, with trade_lock set and the composition shifted. It relaunches within 90 s at most.
- **C1, scouting watch point (CR-04):**
  - The overlord watch point moves to 8 tiles from the enemy natural, and units within 10 count as viewers.
  - Latch-entry facts are logged for checking after games.
- **C11:** the old "+25% tick time" figure is now a diagnostic rather than a pass/fail limit.

## Evidence for the thresholds (replay facts, not assumptions)
- **Standard AI builds** (seeds 1–4, 8): natural at 1:34–1:42, warren at 3:05 or later, and at most 6 enemy lings before 4:30.
- **Aggressive AI builds:** natural at 2:21–2:24, plus either a warren at 1:58–2:00 or a baneling nest at 2:51, and 10–18 lings by 3:30.
- On these 8 games the entry signals separate the two groups completely.
- After the timing, the AI's army stayed small while it teched:
  - seed 6: 9 roaches from 5:00 to 8:00;
  - seed 5: a ling/bane group that loitered from 5:30 to 8:30 without attacking.
- So holding the latch past about 7:00 only costs economy.

## Untested
- Latch entry and exit in live games, and whether the 6:00 and 7:00 deadlines are early enough.
- All thresholds need calibration.
- Coding should verify the exit by rerunning seed-5: the latch should exit before 7:00, followed by drone target above 26, a third base, and the Lair, all within 90 s.
