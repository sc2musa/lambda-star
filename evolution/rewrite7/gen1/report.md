# rewrite7-gen1 (solo)

Decision: plan + candidate. Edited from `stage2-run1-gen5`.

## Finding
The parent is 8 W / 7 L / 1 time limit against CheatInsane Zerg.
- **Games with no aggression inferred by 3:00:** it won all 6 (greedy branch).
- **Games with aggression inferred at or before 240 s** (ling/bane bust, early ling/roach): 1 win, 1 time limit, 6 losses.

In those games the first waves are held. Afterwards the economy collapses:
- Gas sits at 600–750 with 0–150 minerals and 9–17 idle larvae.
- Drones stay at 14–25 until 10:00, because every larva goes to army.
- Lair comes at about 8:00 or never.
- Roaches are thrown away in counterattacks with 17–31 army supply and in 48-supply launches before 10:00.

## Changes
All changes apply only when aggression is inferred at or before 240 s. Other games keep the parent's rules exactly.
- **E2 – gas:** the pre-Lair gas band is [200,100]. Gas workers drop to 1 or 0 per extractor when gas is banked and minerals are short.
- **E3 – drone floor:** minimum drones of 18/22/30/38/48/56/64 at 2:30–13:00. While below it, larvae alternate Drone and army across ticks unless the home fight is unfavorable.
- **E4 – front spines:** 1–2 spines at the front base from 5:30/7:00 until 12:00.
- **E5 – attack discipline:** before 9:00 a counterattack needs at least 24 army supply and at least 0.8× the decaying enemy estimate. Before 10:00 a threshold launch needs 64 army supply.
- **E1 and E6:** E1 is the rule scope; E6 adds only one scalar to state (`floor_turn`).

## Checks (offline only; no games run)
- Loads with `code_policy.py`.
- On the 8 games without early aggression, replaying the recorded observations gives 0 ticks with different intents up to 15:00.
- On the early-aggression traces, the candidate trains 56–74 drones by 12:00 where the parent trains 16–50 on the same observations.
- 21 fixture assertions cover E1–E5 and all pass.
- All 16 full traces replay without exceptions and with no intents the adapter would reject.
- `state_growth.py`: state is bounded, 2.6 ms mean tick time.
- A bug found during testing was fixed: the early 64-supply launch threshold ended at 570 s, leaving a 48-supply dip at 570–600 s.

## Limitations
- All thresholds are calibration values, untested in live SC2.
- The 0.8× counterattack gate cannot separate seed 04's winning counterattack from seed 14's losing one: both measure 0.84 in replay.
