# patch5017-run2-gen1 (solo, decision: candidate)

**Evidence.** The parent (stage3-run1-gen4) won 13 of 20 games against CheatInsane Zerg. Every loss came in a home fight that started between 3:31 and 7:33:
- five against Roach/Ravager timings (13–15 enemy Roaches by 4:30);
- one against a Zergling flood followed by a 7:33 Roach/Hydra attack.

In each loss the enemy army was about twice ours. The parent's overlords saw ≥10 Roaches before each attack, but nothing in its behaviour changed. It gathered in front of the far third (117,60) and fed units into the fight in 8-supply or 12-second batches. Rush-branch games were also supply-blocked for 30–52 s before 5:00.

**Plan (plan.json, changes C1–C7).** The parent's macro, tech, Lurker army and late game stay; they won every game that passed 9:00. Changes:
- **C1 defence alert:** fires on 6 Roaches before 3:20, 10 before 5:45, an enemy army 1.3× ours, or an unfavourable attack. It ends after a won defence or at 8:30 and never re-fires.
- **C2 Spines:** 2–3 Spine Crawlers in front of the natural during the alert, paid before Drones and never started under fire.
- **C3 alert macro:** 0.85 army share while outnumbered, gas 2→3, Drones capped at 40 on two bases, third base held while outnumbered, Lair after 10 Roaches, +1 Queen.
- **C4 positioning and defence:** staging and Queens at the natural during the alert. Defence releases on strength rather than a timer. A third-base fight braces at the natural below 0.85×. A natural fight below 0.5× falls back to the main front.
- **C5 supply:** one margin table for every branch.
- **C6 Hatchery cancel:** a Hatchery under construction is cancelled at 50% when outnumbered.
- **C7:** 5.0.17 Carapace costs.

**Checks run.** All offline; no live SC2 game was played.
- The loader (code_policy.py) accepts the bundle.
- All 20 traces replay through the full tree without exceptions. Worst tick 13.9 ms, state ≤ 39 KB.
- 42 of 42 behaviour assertions pass.
- In a closed-loop movement sim of the seed-1 failure, the army braces at the natural and commits once it outweighs the threat.
- state_growth on the longest game stays bounded (≤ 36 KB).
- The seed-36 replay showed the core fallback flapping. I fixed it with a hysteresis band, an 8 s minimum hold, and counting only fallbacks that start; it now enters 1–6 times per lost-game replay.

**Risks.** Spines and army-first larvae cost some economy in the macro games the parent won. Thresholds and hold points are calibration guesses. There is no specific counter to fungal.
