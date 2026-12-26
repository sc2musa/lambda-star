# Planner: stage1-multi-gen2 (parent stage1-multi-gen1)

**Decision: plan.** The parent won 7 of 8 games against built-in Harder Zerg on AcropolisLE. Its macro core stays: the scouting-gated threat branch, the map.expansions economy, the Roach/Hydra/Ravager → Hive Ultralisk army, commit/retreat with regroup, and the multi-squad end game. The plan changes only the parts the evidence shows failing.

## Main problems (ranked)
1. **P1 (selected): the high-threat branch starves the economy (F1, seed 7 loss).** After an even early trade, Drones stayed at 11–13 for about 3.5 minutes. Roach, Queen and Spine spending came first, structures consumed Drones, and the 2nd Extractor sat unstaffed. The 20-worker deficit never closed.
2. **P2: no balance between our army and the enemy's when behind (F2).** The bot kept making Drones while its army was half the enemy's, and it never launched an attack.
3. **P3: late game stalls on gas (F3, seed 8).** Production stopped whenever the next unit needed gas; only 6 extractors ran on 9 bases, and 100+ larvae sat idle.
4. **P4: launches into near-equal armies (F4/F5).** 16 of 23 launches retreated.

## Changes
- **C1, high-threat spending order:** Overlords, then inject Queens, then up to 6 Roaches, then Drones to a floor of 18, then 2 Spines, then the rest of the Roaches, then Drones up to 22, then a spare Queen.
  - No 2nd Extractor below 20 Drones; gas workers move to minerals when gas is banked.
  - A "soft clear" resumes Drone production 15 s after a defense ends.
  - Lair after the soft clear plus 45 s.
- **C2, one enemy-army estimate:** the highest enemy army value seen in the last 180 s, minus enemy losses we observed since. It replaces the visible-only value in the counterattack, launch and end-game rules.
- **C3, army-parity mode:** when the enemy is at least 1.4× our army, Drones stop at max(current, 44), expansion freezes at 4 bases, larvae go to army and forward Spines are added. Exit below 1.1×.
  - A time-based army-supply floor applies even with incomplete scouting: 30 supply at 8:00, 48 at 10:00, 76 at 12:00.
- **C4, mineral filler:** when only gas blocks a unit, make Zerglings instead (Queens, then Spores, if the enemy is mostly Mutalisks). Queens are capped at 8.
- **C5, gas and tech:** 8 extractors at ≥5 mining bases and 10 at ≥7; depleted ones no longer count. Worker target 72/76. Earlier Infestation Pit and Hive. The Ultralisk Cavern waits for gas infrastructure.
- **C6, launch rules:** the max-supply attack needs a 1.2× margin over the enemy estimate. Otherwise it raids the enemy base farthest from the enemy army.
  - "Dominance" launches need a sighting no older than 60 s.
  - New opportunistic raid after 6 minutes with no launch.
  - The end-game time rule compares army value with the enemy estimate instead of requiring 150 army supply.
  - The rescout before a max-supply attack never delays the attack.
- **C7:** build a Spire early when the enemy has a Greater Spire, or a Hive plus a Spire. **C8:** keep the earlier fixes (CR-1, CR-2, CR-4), state pruning and existing IDs.

All six Critic recommendations (R1–R6) are marked **implement**. R6's "scout before launching" became the non-blocking rescout, because AGENTS.md forbids scouting and attacking from waiting on each other.

## Checks for the next games
- **Seed-7-type games:** ≥16 Drones throughout 3:30–6:00 and ≥18 at 5:45; ≥36 workers at 9:00; Lair before 7:30; army value at least 0.75× the enemy's at 12:00 and 15:00.
- **Long games:** fewer than 5% of ticks gas-blocked with idle larvae after 15:00; ≥8 extractors running by about 16:00.
- **Launches:** fewer than half end in a retreat.
- **Macro games:** unchanged — Drones at 6:00 within 3 of the parent, and the wins kept.
- **Success criterion:** `ready_drones_at_300` increases by at least 1.

The thresholds are calibration values, not proven: Drone floor 18/22, parity 1.4/1.1, the army-floor schedule, launch margins 1.2/1.5, and the 180 s peak hold.

## Interface gaps
Observations do not include enemy upgrade levels, enemy worker counts, gas income, creep or pathing. Fallbacks:
- The launch margins and the time-based army floor stand in for enemy upgrades and economy.
- Operating extractors stand in for gas income.
- Creep and pathing keep the parent's existing fallbacks.

No game was run; this is a plan only. Output: `plan.json` (validated against the output contract), `response.md`, `tool_journal.json`.
