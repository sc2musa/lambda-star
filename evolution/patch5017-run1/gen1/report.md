# patch5017-run1-gen1 (solo, editing parent stage3-run1-gen4)

Decision: **candidate**. Files: plan.json, policy.py, root.json, proposal.json, static_validation.json.

## Evidence
- The parent won 13 of 20 games against CheatInsane Zerg (5.0.17).
- All 7 losses (7:09–11:16) were home fights at 5:30–7:45.
- In 4 of them, an early Roach/Ravager push caught the army in the open at the in-line third.
- Traces for 001 and 013 show why. The staging point and the Queen posts moved to the third (on approach, or when the third finished). The army then lost 14–21 supply in 9–16 s.
- Every game was supply-blocked for 8.6–52.5 s before 5:00, because the old Overlord margins are too small for 5.0.17.

## Changes
Everything else in the parent is retained (macro, late game, micro).

| ID | What | Where |
|---|---|---|
| S1 | One Overlord margin table for every branch: 3/6/10/14/18 | supply_margin |
| S2 | Two inferred signals, latched (not confirmed builds) | classify_roach_signals |
| S3 | Roach/Ravager window economy | drone_target, army_share, army_floor, gas_target, queen_target |
| S4 | Tech and third-base gates during the window | structure_plan, lair_due |
| S5 | Spine insurance at the natural | natural_spines_wanted |
| S6 | Hold at the natural before 8:30 when out-weighed | defensive_front_base, approach_allowed |
| S7 | Early brace ratio 0.85/1.05 before 8:30 (0.5/0.75 after) | brace_ratios |
| S8 | 5.0.17 carapace costs: 200/200 and 250/250 | UPGRADES |

Details:
- **S2 signals:**
  - `roach_pressure`: 8 or more Roach+Ravager seen recently.
  - `roach_timing`: a Ravager seen before 5:50, or 10+ Roaches from 4:00 with few Zerglings/Banelings.
- **S3 window:** lasts until the push is held or 7:00. During it: 38-drone cap, army first from 30 drones, a window army floor, 3 extractors, 5–7 Queens.
- **S4:** no third hatchery during the window; Lair waits for 16 Roaches; Evolution Chamber and the Hydralisk/Lurker Dens wait.
- **S5:** 2 spines at the natural (3 during the window). No new spine is started while the natural is under attack.
- **S6:** staging and Queen posts stay at the natural. The army moves to an approached outlying base only at 1.25× the incoming strength.

## Checks
These were run offline; no live games were allowed in this call.
- **Loader:** the supplied loader accepts the bundle, and an AST check found no undefined names.
- **Trace replays:** all 20 traces replay at full length with 0 exceptions and 0 invalid intents.
- **Signal hits:** `roach_timing` fires in losses 001/003/034/036/037 and in wins 005/009, and in no other game.
- **Cost:** `state_growth` shows the same per-tick cost as the parent (mean 2.9 ms, worst 11.6 vs 11.4 ms) and no growing state keys.
- **Behaviour:** 48 of 48 fixture assertions pass. They are built from real observations and cover margins, signals, window targets, spine placement, natural staging and Queen post, approach and brace rules, the held rule and window end, and upgrade costs.

## Limits
- The replays are open-loop: they replay the parent's recorded observations, so they cannot show game outcomes.
- The thresholds are calibrated on 20 games only.
- The natural hold is also active about half the time between 4:00 and 8:30 in parent-won games. Thirds that the parent defended successfully may sometimes be conceded.
