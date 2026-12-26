# stage1-single1-gen2 (solo round): candidate

## Diagnosis from the supplied evidence
- gen1 won 4 of the 8 parent seeds with committed attacks and survived the 1-base Roach rushes. It lost seeds 3, 4 and 8 to the macro AI.
- **Root cause:** gen1 looked for the enemy natural at the wrong site.
  - The enemy natural is the closest site, (144.5, 58.5). The scout Overlord watched (117.5, 60.5) instead.
  - Every game got a false rush read at about 118 s (trace 02-opus: `no_enemy_natural_hatchery_by_118`).
  - That capped drones at 22 until 5:30: 20 drones at 5:00 in all 8 games, against the AI's 25-48.
- **Hatchery spam:** after the main dropped below 4000 minerals, it built 9 halls with 38 drones, including forward halls in the enemy half. The army then died defending (68, 42) (seed 4: lost 6300 vs 2725 value).
- **Resources:** 650-900 gas banked at 10:00 with about 0 minerals, and 16-30 s of supply blocks.

## Plan and implementation
The base is gen1's code, keeping the parent's UNIT_TYPES, opening timings and tech path.
- **C1:** the scout reads the enemy natural at the closest site. Its start time is back-dated from build progress (rush if it started at 125 s or later), with labelled fallback triggers.
- **C2:** expansions are paced by mining saturation, one hall in flight at a time, preferring sites in our half.
- **C3:** gas grows with the drone count, with bank hysteresis.
- **C4:** the supply buffer scales with larva producers.
- **C5:** main and natural are always defended; remote bases only when the fight is winnable, otherwise the army holds at the core.
- **C6:** everything else from gen1 is retained.

## Verification (offline only; no SC2 games were run)
- **Loader and unit checks:** the bundle loads with the supplied loader, and 26/26 unit checks pass.
- **Trace replays with a synthetic scout:**
  - Macro traces: no false rush read.
  - Rush traces: rush flagged at 141-142 s.
- **Crude simulator** (no combat, so mid-game numbers are optimistic):
  - 27 drones at 5:00 (gen1 gives 20 in the same simulator, matching its live games), 4 halls until 10:37, and the rush scenario is held.
- **State and speed** on long real traces: state stays at or below 19 KB, worst tick 6.7 ms.

## Limits
- Live behavior is untested.
- The Ultralisk-heavy late game still has no dedicated counter.
- The core-hold defense may concede remote bases.
