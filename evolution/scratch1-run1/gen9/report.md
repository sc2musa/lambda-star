# scratch1-run1-gen9 (solo, plan + candidate)

**Decision:** candidate. Parent: scratch1-run1-gen6, which won 22 of 24 games. Its two losses are the CheatInsane games 07 (seed 701100008) and 15 (seed 701100016).

## Diagnosis
- **Signal:** only 07 and 15 show at least 40 visible enemy army power by 7:30 (46.0 and 46.4). The 22 wins stay at or below 34.4.
- **15 (parent):** the AI's first max wave at about 9:00 was held at home, trading 5225 killed for 2225 lost. The army had 61.5 supply, 6-7 Queens and Spines, on 40 drones. The 11:00 fallback attack then lost the army, and the AI broke every base.
- **07 (parent):**
  - A 7:25 attack lost about 25 army supply.
  - Army production then sat at 32 supply for 70 s while larvae made drones (Hydralisks were gas-blocked).
  - The 9:21 wave was fought in the open beside the new fourth Hatchery and lost.
- **gen8 (no attacks, Spine walls, Lurkers):** met the same wave with 51-53 drones, 3 Queens and 53-56 army supply, and lost it in 15-20 s.

## Changes
Everything is gated on the overmatch flag: at least 40 enemy army power visible by 450 s.
- **O1:** the flag itself, plus an enemy-army estimate taken from the largest army seen in the last 240 s, without decay.
- **O2:** no attack below 185 supply or without a 1.25x edge; a timing attack already running turns home when the flag fires. A counter-attack is allowed only when our army is at least 1.2x the wave's peak. Attacks retreat at 0.6x their peak power at any supply.
- **O3/O7:** drones capped at 44 and bases at 3 until the first wave is held (or 12:00). After that the cap is 56 drones, then 66 after 15:00.
- **O4/O5:** army floor at 1.2x the estimate. A gas-blocked Hydralisk becomes a Roach, and a gas-blocked mineral bank goes into Queens (cap 12).
- **O6:** second Evolution Chamber, with +1 missile and +1 carapace researched together; one idle Hatchery is kept for the Lair; a fourth Extractor; earlier gas-to-mineral rebalancing.
- **O8:** a fight is forced only by enemies at a ready Hatchery or Spine. Elsewhere the army engages at an equal or better force ratio, and otherwise holds behind the base.

## Verification (offline only, no games run)
- The loader accepts the bundle (`scratch1-run1-gen9`, UNIT_TYPES unchanged).
- I replayed the candidate over all 24 parent traces. The 22 games without the flag produce exactly the parent's intents (0 mismatched ticks). 07 and 15 diverge only from the moment the flag fires.
- On the 07 and 15 observations the posture behaves as planned:
  - The running attack retreats, and the parent's later attacks do not start.
  - Drones are capped at 44 and bases at 3 until 15's wave is held at 560 s.
  - 15's winning defense is still engaged.
  - 07's open-field fight at the fourth Hatchery is no longer forced.
- 36 of 36 synthetic checks pass.
- State stays at or below about 11 KB, with a worst tick of 3.8 ms.

## Limits
- The thresholds are calibrated on two traces and have not been tested in live games.
- Holding the 9:00 wave depends on force margins that the offline replays cannot reproduce.
- Selection needs both 07 and 15 to improve (a win or a 40:00 time limit); I expect at least one to.
