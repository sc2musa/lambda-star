# Coding — stage1-multi-nocritic-gen5 (parent initial)

**Decision: candidate.** The policy loads under `code_policy.py`. All 20 behavior tests pass, and all 16 supplied traces replay to the end without errors. No live SC2 game was run.

## Method
- Following plan C01, `policy.py` and `root.json` started as byte copies of stage1-multi-nocritic-gen4.
- I changed only the functions listed in `proposal.json` → implementation_map.
- `root.json` name is `stage1-multi-nocritic-gen5`. The 7-leaf parallel tree is unchanged. UNIT_TYPES is unchanged and still contains every parent ID.

## What changed
- **C02 – read branch:** the gen4 rule "gas ≥ 25 → no drones" is gone.
  - While the read is latched, `read_larva_choice` decides each larva: drones to 20 before the Warren, then the first 4 roaches, then drone/roach alternating to 22.
  - At 225 s, or when an army of ≥ 4 supply is seen within 40 of a townhall, a cut latches. After the cut it's roaches, and drones only to replace losses below 16.
  - Spines: 1 by default, 2 only with a/b/c evidence or a sighted army of ≥ 8 supply. Spines rank below the Warren, supply and the first 4 roaches.
  - 3 Queens, a 4th after 8 roaches.
  - Gas throttle: 1 worker per extractor at ≥ 200 gas, back to 3 below 100.
- **C03 – home defense:** `update_defend_target` scores threat clusters and keeps its choice with an 8 s hysteresis.
  - All home defenders use `defend_control`: gather at a staging townhall before joining a losing fight, then attack the attacked structure.
  - The leash now anchors to any own structure, not just the natural.
  - Queens join the defense except one injector per untouched base, and they don't walk alone into a losing fight.
- **C04 – workers:** the blanket evacuation is gone.
  - Drones keep mining against up to 8 lings when a defender is near.
  - With no defender near, they surround undefended ling raids with 2 drones per ling.
  - Against banelings or a heavy unfavorable threat they move to another safe base with a gather order.
  - Otherwise only drones that were just hit step away, and never to a point within 10 of a threat.
- **C05 – capacity and phase:** a base's capacity counts while its townhall lives. worker_target is never below min(drones, 16). end_game needs ≥ 1200 s, and phase labels no longer regress.
- **C06 – recovery:** the army floor uses max(E_mem, 0.5 × floor) and drops "severe" when no threat has been seen recently. Larvae split 2 drones : 1 army. A destroyed Pool, Warren or natural is rebuilt with priority, and up to 3 recovery spines are allowed.
- **C07 – state:** every new state collection has a named pruning owner, and the milestones the plan asked for are written.

## Verification (details in static_validation.json)
- **Behavior tests:** 20/20 pass (C02a–d, C03 a–d, C04 a–d, C05a, C06 a–d). They run on real 04-zerg-4 states and simulate accepted orders and movement over several ticks.
- **Full replays of 16 traces:**
  - 0 exceptions
  - worker_target never 0
  - no end_game before 20:00
  - 0 drone move orders within 10 of a threat
- **State and timing:** state levels off at 400–480 KB on the 40-minute traces. In a paired timing run (00-adaptive) p95 was 114 ms for gen5 vs 117 ms for gen4.
- **C08 comparison with gen4 on 3 standard traces:**
  - launches are identical (same kinds and first launch in all 3)
  - worker_target, gas and Lair timing differ where C05 changes usable_bases/capacity
  - a few worker_target values are off by 1, a replay artifact

## Limitations
- The replays feed in recorded observations and do not execute our own commands, so game outcomes are untested.
- The tests don't model pathing or congestion.
- Calibration choices I added are listed in `proposal.json` → deviations_and_calibrations: the switch score gap, the 300 s gate on the recovery trigger, and pre-Warren lings.
