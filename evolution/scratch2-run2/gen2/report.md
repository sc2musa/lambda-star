# scratch2-run2-gen2 (solo, edited from scratch1-run2-gen8)

Decision: **candidate**. No live SC2 games were run; checks are fixtures and shadow replays of recorded parent observations.

## Findings (evidence)
- The parent wins 10/24. Most losses come when CheatInsane maxes out (~9:30) and overruns the natural (forward base) between 8:40 and 10:30. CheatInsane collects ~1.6-1.8x per worker, so trades decide games, not drone counts.
- gen1 (2/24) had more lurkers and a passive army and still lost. So the opening, wave 1 and economy are kept.
- Gas is parked for 60-95 s from 4:25-5:45 in 14/24 games, and its flag also blocks new extractors. The Lurker Den finishes 8:02-8:25 and +1 missile ~9:30. In match 20 gas froze at 185 for 810 s (deadlock) and the army became 100-180 Zerglings.
- Wave 2 was launched in defensive posture at 8:05-8:26 (00/02/05) because the enemy estimate collapsed. Spores came only after mutalisks arrived.

## Changes (plan C1-C5)
- C1 `update_gas_float`/`extractor_target`: stop gas only at 300 banked gas before Lair, 600 after, and only after 20 s of mining. Resume below 150 gas, when minerals catch up, or after 45 s off. New extractors are held only by a hard float.
- C2 `structure_plan`/`research_upgrades`: Hydra Den when the Lair is ready, Lurker Den at 44 drones/6:30, Evo not deferred from 5:00, and +1 missile exempt from build mode.
- C3 `update_estimate_history`, `wave_ready`, `update_posture`, `track_home_defense`, `counterattack_ready`, `army_strategy`: waves after the first, and the exit from defensive posture, use max(current estimate, 0.85 × the 150 s peak). A counterattack launches after a held defense. Wave 1 and the maxed trigger are unchanged.
- C4 `preemptive_spores_due`/`spore_intents`: from 8:45, one spore per busy mineral line in big defensive games.
- C5: name `scratch2-run2-gen2`.

## Verification
- The bundle loads with `code_policy`, and 43/43 behavior fixtures pass.
- Shadow replays of 6 parent games found 0 stale intents. Gas-off runs are at most 24 s. +1 missile is first issued 1-3 min earlier. The pre-max wave 2 is suppressed in 00/02/05, and counter waves launch in 13 and 20.
- Tick time matches the parent (2.0 ms mean on match 20), and state stays bounded (`est_hist` ≤ 31 rows).

## Open limitations
- Shadow replays do not react to the candidate's commands, so live gas, tech and outcome effects are untested.
- Early ling/baneling defense (matches 12, 22) is deferred.
- Possible regressions: slightly fewer mineral drones before 7:00, and spores that cost minerals in games without mutalisks.
