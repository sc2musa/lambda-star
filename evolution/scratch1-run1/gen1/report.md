# scratch1-run1-gen1 — solo plan + implementation

**Decision:** `plan` (plan.json) and `candidate` (proposal.json, policy.py, root.json).

## Why
The parent `rush-script` lost 23 of 24 games, including all three against Medium (evidence/DIGEST.md). In every game it:
- never started a Hatchery;
- stayed at 16 drones with no gas and no upgrades;
- banked 2–6.5k minerals;
- trickled Zerglings into Roach/Hydralisk/Baneling/Lurker armies (e.g. seed-701100014: 240 Zerglings lost in one 19-minute fight).

## Strategy (full detail in plan.json)
- **Opening:** hatch-gas-pool from the 8-drone / 12-supply start. Queens, Roach Warren ~2:55, third base and Lair ~4:00.
- **Economy:** 44 drones in the early game, up to 72 on 4–6 bases. Costs are reserved for the build order, gas has saving hysteresis, orphaned drones are reassigned.
- **Army:** Roach/Ravager, then Roach/Ravager/Hydralisk. Shares adapt to air, Banelings, Lurkers and Brood Lords. Upgrades: Glial, +1/+1 → +2/+2 → Hive +3/+3.
- **Scouting:** Overlord posts and a Zergling scout, with memory of enemy structures and units kept separate from immediate threats.
- **Army cycle (gather / defend / attack / retreat):** an attack threshold that cannot lock, plus time/supply overrides so the army attacks even without intel. It regroups, sends reinforcements in cohorts, falls back to a safe rally, and splits up to hunt remaining bases in the end game.
- **Micro and abilities:** focus fire with an overkill limit, Corrosive Bile, inject, transfusion, creep, and Overseers following the army.

## Verification (offline only; no SC2 run)
- Loads with `code_policy.py`.
- All 24 real traces (55,447 ticks) replay with no exceptions; worst tick 3.9 ms.
- `state_growth.py`: state stays at 2–6 KB.
- A temporary simulator found and fixed five bugs:
  - pre-moving builder blocked the expansion;
  - gas-blocked larva deadlock;
  - orphaned drones;
  - army floor starving drone rebuilding;
  - end-game target oscillation.
- 14/14 behavior checks pass: resource arbitration, build-failure/site-block retry, adaptation flags, pruning.
- The temporary helpers were deleted.

## Limits
- Thresholds and power values are uncalibrated.
- Hatchery-first is exposed to the AI's earliest Zergling floods.
- Engine acceptance of the morph/bile/creep casts and real combat have not been tested.
- CheatMoney/CheatInsane will probably still win most games.
