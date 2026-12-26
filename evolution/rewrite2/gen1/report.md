# rewrite2-gen1 (solo): plan + candidate

**Decision:** candidate. Edited from the parent `stage2-run1-gen5`.

## What the evidence showed
- The parent went 8W/7L/1T against CheatInsane Zerg.
- In the 8 games where no early aggression was flagged it went 7-1.
- In the 8 games where aggression was flagged at 163-209 s (ling/bane or early Roach openers) it went 1-6-1.
- The parent usually held the early waves, but then:
  - its drones stalled at 14-27 until 10:00 while larvae idled and 550-760 gas sat in the bank (seed 8 trace);
  - it made 37 Roaches and 14 Drones between 5:00 and 10:00 (seed 14 replay);
  - research was blocked;
  - low-drone counterattacks and 48-supply launches lost 9-18 Roaches each;
  - the AI's 10:00-12:30 max push then broke the natural or third.

## Plan and implementation (H1-H6)
- **H1, drone floor.** Below a time-based floor, larvae become Drones before any army unit, unless a home fight is unfavorable. The floor is 18 drones at 4:30, 30 at 6:30, 40 at 8:30 and 44 at 10:00; the rule ends at 12:00.
- **H2, gas.** Every branch uses the band-based gas staffing. In the safe branch the second extractor waits for the Lair or 30 drones.
- **H3, research.** The safe branch's research gate uses the threat-based rule, so it no longer blocks upgrades all game.
- **H4, attack gate.** Before 10:00 there is no threshold launch or counterattack with fewer than 38 ready drones. Counterattacks also need at least 24 army supply.
- **H5, front spines.** When early aggression is flagged, the front base gets 1-2 spines between 7:00 and 13:00.
- **H6, identity.** The name in `root.json` is updated; `UNIT_TYPES` is unchanged and no new state collections were added.

The opening, branches, Lurker core, scouting, micro and abilities are kept from the parent.

## Verification (offline only; no live games)
- **Loader:** the supplied loader accepts `policy.py` and `root.json`.
- **Replay of all 16 traces:** no exceptions, and every intent's actor is a current own unit. Ticks are 1.35-6.09 ms at p95 and 12.6 ms at worst. State is at most 41 KB.
- **State growth:** `state_growth.py` on the 37- and 38-minute games shows no growing keys. One 50 ms outlier tick appeared there; the full replay of the same game peaked at 11.3 ms.
- **Fixtures:** 14 checks built from real trace states, all passing. They cover drones before army, army first in an unfavorable fight, the parent rule above the floor, the gas band, the extractor count, the launch and counterattack gates, front spines, research, and the floor ending at 12:00.
- **Macro games:** seeds 1, 3 and 10 launch at the same times as the parent.
- **Floor calibration:** my first floor (50-58 drones from 10:00) also bound in 3 macro wins at 9:00-13:00. I lowered it so it no longer does.

## Limitations
- The calibration values are untested in live games.
- The open-loop replay cannot show the closed-loop economic effect.
- **Main risk:** too few Roaches for the ~6:15 second wave. Watch home losses at 5:30-7:30.
