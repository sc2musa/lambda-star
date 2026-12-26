# stage1-league1-gen3 (solo: plan + implementation)

**Decision:** plan + candidate. The editing base is stage1-league1-gen1. Files written: plan.json, policy.py, root.json, proposal.json, static_validation.json.

## Evidence
- The parent, gen1, won 8/8 against Harder. gen2 is the parent plus four economy and tech changes: gas timing and staffing, earlier Lair and Evolution Chamber, research gating, and supply margins. It went 7/8 against Harder and 6/8 in self-play against the parent. Its one Harder loss (game 06, 36:16) is the only regression to explain.
- Game 06 was even until about 12:00. After that, four things went wrong:
  - **Gas collapse.** Dry extractors still counted toward the gas target, so none were replaced: 8 counted, only 4 live. Gas sat at 9–53 while minerals reached 4,687 and 115–137 larvae idled.
  - **Repeated small attacks.** The army made six attack→retreat cycles at 64–73 army supply into a 158–199 supply enemy whose army was mostly unseen. Remembered enemy strength read 29–49 against about 5,500 actual army value.
  - **Bad recall.** One recall pulled the army off an engaged enemy base and lost 5,950 to 2,725.
  - **Upgrades behind.** +2 missile finished at 19:16; the enemy had 3/3 at 17:49.
- **Reservation stall.** Replaying gen2 on its own traces shows that a research gas reservation larger than the bank blocked zero-gas Drones and Zerglings on 9–108 of 1,008 ticks between 6:00 and 12:00.

## Changes (C1–C11)
- **Kept from gen2 (C1, C2, C4, part of C3):** its economy and tech package, tested 6–2 against the parent.
- **New in gen3:**
  - Only extractors that still hold gas count toward the target; dry ones are replaced, the late target is 10, and the bot expands for geysers when none are free (C5).
  - A reservation only blocks spends of the resource it reserves. Larvae blocked only by gas become Drones instead of idling (C6).
  - Zerglings soak up a gas-starved mineral bank (C7).
  - Research after 9:00 pauses only for a losing home fight. +2/+3 no longer wait on drone counts from 12:00. Metabolic Boost waits until after 10:00 (C3).
  - Late attack gate (C8): from 12:00, or after two retreats, a launch needs to beat a decaying enemy-army estimate and have at least 80 army supply. Maxed or banked armies always attack.
  - An attacking army is recalled only by a threat of at least 35% of its own strength (C9).
  - late_game no longer falls back to mid_game (C10).
- **Everything else is retained (C11).** The only new state is the two-field record `enemy_est`.

## Verification (offline only; no SC2 games)
- The supplied loader loads the policy. Replaying all 32 recorded traces gives 0 exceptions and 0 intents that would be rejected. Mean tick is 0.5–2.3 ms (worst 8.9 ms); final state is 9.5–26 KB.
- `state_growth.py` on the 36-minute game 06 trace and on sp03-p2 shows state tracking unit counts, with no key growing with game time.
- Attack/retreat sequences match gen2 on all 16 Harder and self-play traces, except game 06, where the weak launches at 714 s and 943 s are now held.
- 31/31 behavior checks pass, including a multi-tick extractor-replacement case.

## Open limitations
- The new thresholds are calibration values that have not been played in a live game.
- Home defense still engages piecemeal; the sp02 self-play loss shows this, and the fix is deferred.
- Offline checks replay recorded observations and do not prove fight outcomes.
