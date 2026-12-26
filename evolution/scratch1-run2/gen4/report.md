# scratch1-run2-gen4 (solo: plan + implementation)

Decision: **candidate** (plan.json decision=plan; proposal.json decision=candidate). Parent: scratch1-run2-gen2.

## Evidence used
- Parent won 18/24. All 6 losses came at CheatVision, CheatMoney or CheatInsane, each decided by one enemy attack on our forward base between 9:20 and 11:30. We lost those fights at 2.5–3.5x the value we killed, then sent reinforcements in one at a time.
- gen3's hold-at-the-hatchery change lost the same fights.
- The worker gap opens between 3:00 and 6:00. The natural went down at about 1:35, and the remembered-enemy floor produced Zerglings before the Roach Warren existed (game 03: 27 lings on 20 drones with no attack).
- 972 gather orders went to drones that were already returning cargo (game 14).
- In game 06 the last enemy Extractor was found only at 33:34, close to the 40:00 limit.

## Changes (C1–C10)
| ID | Change |
|---|---|
| C1 | Hatchery-first opening: 13 overlord, 16 hatch, 17 pool, 17 gas. |
| C2 | Floor capped at 6 army supply before the Roach Warren. Scouted aggression makes at most 8 lings, plus a queen. New `economy_recovery` leaf trains drones below 16. |
| C3 | Hydralisk Den at about 6:00, Lurker Den at about 6:45, both with reserved cost. Lurker upgrades after Hive. |
| C4 | Lurkers morphed from hydras (30% of army supply, 10% against air, at most 16). After 4 failed morphs, morphing stops for 180 s and hydras continue. |
| C5 | `lurker_control` leaf: burrow near enemies or at the hold/defend spot; unburrow to follow the army. |
| C6 | Defensive posture when the remembered enemy army outweighs ours (rally moves to the forward hatchery). Defense happens next to the hall. When a home fight is hopeless, units not in contact regroup at the main instead of feeding in. |
| C7 | In defensive posture: 3+2 forward spines and up to 8 queens. |
| C8 | Drones that are returning cargo are never re-tasked. |
| C9 | A site counts as visited only when one of our units is within 7. End-game overlords hold one site each. |
| C10 | The budget check only blocks on resources the item actually costs. |

Kept from the parent: the 6:00 forced wave, attacking when maxed, the economy/gas/expansion rules, the roach/ravager core, injects, creep, bile and scouting.

## Verification (offline only, no SC2 run)
- **Loader:** passes the supplied `code_policy` loader.
- **Replay of all 48 recorded traces:**
  - 0 exceptions and 0 units with two orders in one tick.
  - 0 gather orders to returning drones (parent: 972 in game 14).
  - Ticks average 0.71 ms (worst 17.1 ms); state stays at 16 KB or less.
- **State growth:** `state_growth.py` stays bounded on games 06 (33:54) and 19-zerg-3 (25:55).
- **Fixtures from real game states:** 23 of 23 pass. They cover:
  - the floor cap
  - the recovery leaf
  - posture and the rally anchor
  - forward spines and queen targets
  - anti-feeding across game 14's collapse
  - lurker morph confirmation and the failure fallback
  - burrow/unburrow behaviour and pruning of dead lurkers
  - the end-game overlord net and the visit rule
  - the capped prepare response
- **Simplified toy economy model (not SC2):**
  - The opening completes: natural ~19 s earlier and pool ~33 s later than the parent.
  - Drones reach 34 at 300 s (parent 30 under the same model).
  - The Den → Lurker Den → 16 lurkers chain fires.
  - It also surfaced the gas-budget defect fixed in C10.

## Unresolved
- Lurker morph and burrow are not verified in a live game.
- The toy timings are synthetic.
- The posture, hopeless and spine thresholds still need calibration in real games.
