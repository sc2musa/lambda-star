# stage1-league2-gen2 (solo, plan + candidate)

**Decision:** plan + candidate. Editing parent: stage1-league2-gen1.

## Evidence behind the change
- **Computer games:** the parent went 7-1 against builtin Zerg Harder. Its only loss (06) began when it lost the natural at 5:32 to the AI's roach/ling timing.
- **League:** 4-4, which sits exactly on the 0.50 gate. All 4 losses were 12-pool ling floods.
  - The first wave reached our main mineral line at 3:11-3:17.
  - The parent had 0-2 lings and an empty bank at that moment.
  - Its drone pull skipped raids larger than 6 lings, and 6-15 drones died while mining.
- **Defensive positioning:** Roaches waited 7 cells ahead of the natural and were caught in the open. When outmatched, the defense walked back to the main and gave up the natural (05, lg01-larva-production-p2).
- **Natural Spine:** the planned Spine was starved by army spending and started only at 6:15 (06).
- **Gas:** vespene_at_300 was 201-234 in every computer game while minerals sat near 0.

## Plan (plan.json, C01-C09)
The parent's macro, tech, attack trigger and expansion hunting are kept, because they win once the bot survives. The changes:
- **C01:** 6 Zerglings at Pool completion. While rushed and before the Roach Warren finishes, the ling target rises to (enemy lings seen + 2).
- **C02:** the first Overlord watches the enemy natural. Adds a one-base inference that requires both candidate natural sites to be seen empty, plus earlier rush and ling-flood flags.
- **C03:** while rushed, the army floor counts the remembered enemy army, Zerglings are made before the Warren, Drones pause while we are outmatched, and Queens get +2 during a flood.
- **C04:** the drone pull scales with raid size, with no 6-ling cut-off. Pulled drones are released to mining when the raid clears, and drones evacuate instead when the raid is overwhelming.
- **C05:** defensive posture on creep:
  - the early rally is 3.5 in front of the front base;
  - a strong approaching force is met at the base;
  - the army holds at the threatened base instead of retreating to the main;
  - Queens join fights from up to 45 away.
- **C06:** the natural Spine is funded before army production.
- **C07:** before 8:00, gas drones move to minerals while gas is banked.
- **C08:** Roach-heavy army mix while a ling flood is active.
- **C09:** state stays bounded.

## Verification (offline only; no live SC2 game was run)
- The supplied loader accepts the bundle, and every emitted intent passed validate_intent.
- **Fixtures:** 20/20 pass. Two failed first and were fixed:
  - T2 found a real bug: a drone already holding the same attack order got no 'defend' role. Fixed in the policy.
  - T8 was a fixture setup problem: safety lings outrank the Spine by design, so the fixture now satisfies the ling target first.
- **False positive found and fixed:** in replays of the 8 computer games, the first one-base check fired in all 8. On Acropolis the AI expands to the site nearest its main, not the site our analysis calls its natural. It now requires both candidate sites to be seen empty and no longer fires in those games.
- **Full replay:** all 48 evidence traces run with 0 exceptions. Mean tick is 0.6-2.9 ms, worst 7.9 ms, and final state is 7-22 KB. state_growth.py shows no key growing with elapsed game time.

## Open risks
- Combat outcomes are predictions, not results.
- The calibration values (ling count, drone strength, hold radius and ratio, defense thresholds, gas thresholds) are untested in games.
- The flood flag fired in 5 of the 8 recorded computer games, so up to 3 natural Spines and 2 extra Queens would be added before 12:00 in those games.
- Banelings are deferred.
