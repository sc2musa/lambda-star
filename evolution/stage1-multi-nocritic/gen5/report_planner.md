# Planner — stage1-multi-nocritic-gen5 (parent initial)

**Decision: plan.** Port stage1-multi-nocritic-gen4 whole and fix the four execution failures that lost its two games.

## Evidence base
- stage1-multi-nocritic-gen4 went 6W/2L on the paired seeds. The parent went 2W/2TL/4L.
- gen4 improved 4 pairs and regressed 1. The regression was seed 5 (match 04): the parent reached the time limit and gen4 lost. That one pair is why the parent was retained.
- All 5 standard seeds were won at 15–21 min, so the standard build, macro, launch and combat rules are retained.
- The early-aggression read latched only in the 3 aggressive seeds (5, 6, 7). The read is correct; its execution failed.

## Failures found in the traces (gen4)
1. **Read branch starves the economy.** One rule set worker_due False whenever gas ≥ 25. Result: 14–17 drones from 2:20 to 5:00, 10–17 idle larvae, ~50 minerals and 250–335 unspent gas. Two spines were placed at 3:20.
2. **Home defense is leashed to the natural only.** In 04 (255–341 s) the army switched between attacking the main and the natural hold point every ~6 s. Meanwhile 4–5 lings killed the main Hatchery (5:40), then the Pool and Warren.
3. **Drone evacuation stops income.** Drones flee to a "safe" point that is still inside the threat radius. In 04 minerals stayed flat at 50 for 65 s while larvae grew to 19.
4. **Recovery stalls after a base loss.**
   - A time-table army floor (estimate 4200 vs an actual ~3150 AI army) stayed "severe" and took every larva.
   - Any nearby enemy set base capacity to 0, so worker_target became 0 and the phase read end_game at 505 s.
   - Drones stayed at 11–15 until about 12:00.

## Changes (plan.json)
- **C01:** byte-copy port of gen4 under the new candidate name.
- **C02:** read-branch economy: drone window to 20–22, then a roach cut at 225 s or when an enemy army is seen. 1–2 conditional spines, 3 queens, gas throttle.
- **C03:** defend whichever structure is being attacked, with an 8 s hysteresis. Reinforcements gather before joining a losing fight, and queens stop trickling in.
- **C04:** drones keep mining unless the threat is real and a safe base exists to transfer to. Drones fight small ling packs.
- **C05:** a nearby enemy no longer zeroes base capacity; worker_target never drops to 0; phase labels can't regress.
- **C06:** recovery economy: drones 2:1 when no threat is visible, priority rebuild of the natural, Pool and Warren, recovery spines.
- **C07:** bounded state and review milestones.
- **C08:** guard that standard-branch behavior stays as in gen4.
- **C09 (deferred):** behind-at-home fight doctrine, spellcasters, burrow.

## What to check after games
- **Read games:**
  - ≥ 20 drones at 3:30
  - ≥ 8 roaches by 4:50
  - both Hatcheries alive at 6:00 in ≥ 2 of 3
  - seed 5 reaches at least a time limit
- **Defense and economy:**
  - no zero-income window of ≥ 20 s
  - the defend target never flips more than once per 8 s
  - worker_target is never 0
- **Standard games:** unchanged wins.
- **Success metrics:** ready_drones_at_600 +8, supply_blocked_seconds_at_600 −5, ready_drones_at_300 +2.

## Limits
- There is no Critic postmortem, so feedback_response is empty, and there are no prior review issues.
- Thresholds (225 s cut, 20/22 drones, 8 s hysteresis, recovery floor 0.5 × the time table) are calibration values and untested in games.
- Interface gaps (creep, pathing, damage attribution, command acceptance) are listed in the plan with fallbacks.
