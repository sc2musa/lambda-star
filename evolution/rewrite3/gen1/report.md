# rewrite3-gen1 (solo: plan + implementation)

**Decision:** plan + candidate. Editing parent: stage2-run1-gen5 (8 wins, 7 defeats, 1 time limit vs CheatInsane Zerg).

## Finding
- The AI opened with a Baneling Nest at 2:24-4:00 in 8 of 16 games (seeds 2, 4, 7, 8, 9, 12, 13, 14). The parent went 1 win, 1 time limit and 6 defeats there, against 7-1 in the other 8 games.
- In those games the parent stayed at 16-25 drones from 4:00 to 10:00. The AI reached 59-72 workers by 10:00.
- I replayed the parent on its own seed-8 trace. Three mechanisms showed up:
  - The larva loop stops whenever the wanted Roach cannot be afforded, so drones never get minerals.
  - Safe-branch gas staffing only drops workers once more than 600 gas is banked.
  - Counterattacks at about 6:40 with 17-31 supply lost 9-11 Roaches in seeds 2, 13 and 14.

## Changes (policy.py, root.json)
- **E1:** below a time-based drone floor (28 @6:00, 38 @8:00, 46 @10:00), larvae are split drones:army 3:1 or 2:1 using a persistent turn counter. This only applies when there is no home threat, a defensive core of army supply exists, and the remembered enemy army is at most 2× our defence.
- **E2:** every branch now staffs gas from the bank band. Gas is also capped at 1 worker per extractor while mineral drones are scarce.
- **E3:** before 7:30, a counterattack or threshold push needs at least 30 army supply and 1.6× the remembered or estimated enemy army.
- **E4:** after early aggression, keep 2 Queens per base (up to 6), with the third Queen protected.
- **E5:** the candidate name is applied, and the new state is integers only.

Everything else in the parent is kept: opening, branches, tech, Lurker army, micro, scouting and the late game.

## Verification (offline only; no live games)
- The policy loads through `code_policy.py`.
- 41/41 behaviour checks pass: unit cases, multi-tick fixtures built from the seed-8 400 s observation, the army-mode gate, and queen reservation.
- All 16 traces replay with no exceptions. Worst tick is 18.6 ms and state is at most 32 KB.
- `state_growth.py` on the 40-minute game shows no growing key.
- Decisions in parent wins 1, 15 and 16 are identical. Seed 10, also a win, has the floor active for 540 ticks.

## Limitations
- The calibration values (floor, core, 2.0 and 1.6 ratios) have not been tested in live games.
- The late-game losses (seeds 6 and 7) are deferred.
- Whether the extra drones survive the ~6:15 Baneling wave can only be checked in live games.
