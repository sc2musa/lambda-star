# rewrite8-gen1 (solo: plan + implementation)

**Decision:** plan + candidate. Edited from the parent stage2-run1-gen5.

## Finding
Against CheatInsane Zerg the parent went 8 wins, 7 losses and 1 time limit.

- **No early aggression:** all 6 games were wins (seeds 1, 3, 5, 11, 15, 16).
- **Aggression flagged (8 games):** 1 win, 1 time limit and 6 losses. This covers the safe branch at 163–175 s and late flags at 209 s, plus seed 6, flagged at 253 s and lost at 38:21.
  - Drones stayed at 15–29 until 9:00, with idle larvae and 400–760 gas banked.
  - The cause is in the code. `manage_larva` put the army first and saved minerals whenever `need > 6`. That need was the time floor plus 1.25 × the remembered enemy army, so drones were never trained.
  - Early counterattacks with 9–11 Roaches died at enemy bases (seeds 2, 13, 14).

## Plan (output/plan.json)
"Defend-then-drone" applies only while early aggression is flagged and before 10:00. Games without the flag keep the parent's code paths.

- **E1 Economy:** production is sized to enemies seen near our bases in the last 20 s, times 1.2, plus a low army floor. Drones follow a time trajectory: 26 at 5:00, 38 at 7:00, 50 at 9:00. The drone hold and the third-base block apply only during a nearby threat.
- **E2 Gas and research:** the safe branch now uses the greedy larva, gas and research rules. The second extractor waits for the Lair or 30 drones.
- **E3 Defence:** four Queens unless enemies are near; 2 spines at the natural and 1 at the third base.
- **E4 Attacks:** before 9:00 a counterattack needs 1.5× the enemy benchmark; before 9:30 the first push needs at least 64 army supply. The later attack rules are kept, including the forced attack from 10:30.

## Verification (offline only, no SC2 games)
- The policy loads with `code_policy`.
- All 16 recorded games replay through the candidate with no exceptions. Mean tick time is 0.8–3.1 ms; the slowest tick took 22 ms.
- The 6 games without aggression produce intents identical to the parent's on every tick.
- In the 10 aggression games, Drone train intents between 3:00 and 10:00 are 2–8× the parent's on the same observations. The small early counterattacks are suppressed.
- 15 of 15 synthetic checks pass. They cover:
  - larva allocation with no threat, with a floor gap, with a ling/bane wave nearby, with a distant wave, and with low minerals
  - the counterattack gate
  - the push threshold
  - spines, the gas schedule and the Queen target
  - no new state keys
- `state_growth` on the 40-minute seed 7 game keeps state between 9 and 36 KB.

## Limits
- All checks are open-loop replays of the parent's observations plus synthetic fixtures. Army size and fight outcomes under the new economy have not been tested in a real game.
- The calibration numbers are reasoned from the 16 games, not tuned.
- In aggression games the army will reach the enemy half later; this is intended.
- The late-game attrition seen in seeds 6 and 7 is not addressed.
