# scratch2-run2-gen10 (solo, from scratch2-run2-gen8)

Decision: **candidate**. Files: plan.json, policy.py, root.json, proposal.json, static_validation.json.

## Finding
- The parent won 17/24. It lost all 5 games where its own opening read recorded `early_lings` (08, 12, 15, 20, 22; 131-175 s). The flag appears in no other game.
- In those games the army never reached the enemy half (peak 1-2 units, versus 46-77 in every win).
- From 4:00 to 8:00 the economy sat at 20-24 drones with idle larvae, while the money went to Lair, Evolution Chamber, dens, research and spines. CheatInsane re-droned to 30-44 workers and killed us at 7:00-8:50.
- No candidate in this study won 08, 12 or 15. Pool-first (gen7) and drone-first recovery (gen9) also went 0/5 on the flood seeds.
- At 5:30-6:30 the AI's army is 21-31 power of lings/banes with 2-9 Roaches, camped at its natural front, before most of its spines.

## Plan and implementation (only after `early_lings`)
- **C1:** `state['flood']` moves through the stages off → build → attack → done. In 'build' the larvae go to the hard floor, then Drones to 24, then Roaches (up to 20).
- **C2:** the counter-attack launches at ≥ 270 s with ≥ 16 ready Roaches/Ravagers (≥ 12 from 360 s, ≥ 10 for a relaunch). It needs our army power ≥ 1.0× the remembered enemy (0.7× from 360 s) and no enemies at our bases. Everything else uses the parent's wave mechanics.
- **C3:** while attacking, Roaches reinforce until army supply reaches 1.2 × drones, then drones. The Lair and third base are allowed again. The plan ends at a retreat, a lost wave or 240 s, and the parent plan resumes.
- **C4:** while the plan is active: no Lair/Evo/Den/Pit/Hive (the Lair returns in 'attack'), no research, no fortress spines. Queens are capped at 2, or 3 under real pressure (no cap against air). No third base in 'build'.
- **C5:** identity.
- Opening, read, macro, tech, composition, micro, abilities, scouting and end game are unchanged everywhere else.

## Checks run (offline; no SC2 game)
- The loader accepts the bundle, and UNIT_TYPES matches the parent.
- Open-loop replay against the parent on all 24 gen8 streams and all 24 gen9 streams gives intents identical to the parent's on every tick of the 19 non-flood games. Flood traces enter 'build' at 131-175 s.
- 26/26 fixture assertions pass: Roach/Drone priorities, no tech, queen cap, launch and attack orders, power gate, threat block, relaunch, retreat/window/give-up endings, bounded state.
- `state_growth.py`: game 09 peaks at 23 KB, mean 1.7 ms per tick; game 20 peaks at 12 KB.

## Open
- The thresholds are untested live.
- Open-loop streams cannot show the candidate's own Roach mass or launch; those are covered by synthetic fixtures only.
- Roach-rush losses 06/23 (P2) and the defensive-posture first wave (P3) are deferred.
