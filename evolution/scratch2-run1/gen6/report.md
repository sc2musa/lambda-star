# scratch2-run1-gen6 (solo, parent scratch2-run1-gen4)

Decision: plan + candidate. Opponent: built-in Zerg CheatInsane on Acropolis LE.

## Evidence
- Parent gen4 won 12/24. gen5 won 14 and 19 but lost 16, a net of +1 pair, so the parent was retained.
- Six seeds are roach timings: 02, 05, 07, 14, 16 and 19.
  - In 05, 14 and 19 an early ling group (6 or more lings before 210 s) was scouted before the first Roach. gen5's economy-first doctrine won 14 and 19.
  - In 02, 07 and 16 no such group was seen. gen4's fortress doctrine won 16.
- Identical intents reproduce a recorded game. Replaying gen5 over gen4 trace 16 gives the same intents until 267.5 s.

## Changes (policy.py, root.json)
- **C1:** the doctrine is chosen once, when it activates. A pure roach timing gets the fortress doctrine with gen4's release rules. A roach timing with early lings, banelings or a ling flood gets the econ-first doctrine.
- **C2:** against banelings or a ling flood, a due Overlord is trained, or its cost reserved, before emergency roaches and spines. In gen5 game 22 supply sat at 40/40 for about 50 s.
- **C3:** against a scouted 12-pool, drones fight at 3 per ling (up to 18 drones). In game 12, 8 drones were lost to 5 lings.
- **C4:** in a crisis outside the fortress doctrine, a hall counts as unsafe when the enemy is within 24 (the parent uses 14). Evacuated drones go to the main. In game 00, 21 drones died in 8 s at the base they had been evacuated to.
- **C5:** state gains one fixed key. No new collection.

## Verification (offline only, no games)
- Replays of all 48 traces, with no exceptions:
  - The 12 parent wins and fortress losses 02 and 07 have zero intent differences from gen4.
  - gen5 wins 14 and 19 have zero intent differences from gen5.
- The first replay pass caught a C4 gate that fired in win 16. I fixed it and the second pass is clean.
- 17/17 behaviour checks pass for C1–C4.
- State stays at or below 20 KB over the longest game. Tick p95 is at or below 5.5 ms.

## Prediction and limits
- Expected result is 14/24 wins (+2 pairs). That depends on live games being as deterministic as the recorded ones.
- C2–C4 only fire in recorded losses. Their effect is untested.
- The early-ling split is an empirical calibration on these 24 seeds, not an observed enemy intention.
