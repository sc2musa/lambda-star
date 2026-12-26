# coding_agent — stage1-multi-nocritic-gen1 (implement, rev 0)

**Decision: candidate.** Planner's plan C01–C11 is implemented on parent initial. C11 is deferred by the plan and kept visible.

## What changed (policy.py, root.json)
- **C01:** root name is `stage1-multi-nocritic-gen1`.
- **C02 early-threat latch:**
  - Set from evidence: Roach Warren/Roach, Baneling Nest, early lings, one-base, or proximity.
  - Persists through vision gaps; releases only after 6:00 plus all the plan's other conditions.
  - While latched: 26-drone and 2-gas caps, roach plus spine production, a hold point at the natural, cancellation of an exposed third, and a latch counter to the enemy natural.
- **C03 economy:**
  - Pool → natural → gas, then a third base by the opening read (3:45 / 4:15).
  - Stage worker and gas targets, larva ratios, and the remax rule.
  - Expansion sites ranked by distance to start plus distance to map centre (no pathing API, G01).
- **C04 upgrades:** 11-row upgrade table with double-Evo +3/+3; Overlord speed is researched from a Hatchery.
- **C05 combat:**
  - Units attack under contact in regroup, stage and assemble.
  - Retreat only at ratio < 0.45 and core HP < 0.5 for 3 s, and not near home.
  - Bounded regroup, target priority, splash spacing.
- **C06 launches:** L1 assault / L2 maxed (supply ≥ 180) / L3 counter after a won defense / L4 latch counter; staging before contact.
- **C07 army:** army floors, revised unit shares, Ravager cap, and a 16-speedling base-denial squad that replaces the roach raid.
- **C08 bank use:** when maxed with 1500+ minerals, spines and spores at exposed bases, more bases, and a spare overlord.
- **C09 scouting:** opening read, three overlord pickets with anti-air retreat, two ling scouts (main peek and picket), and an expansion sweep every 60 s from 5:00.
- **C10 state hygiene:** `prune_state` removes each kind of record once nothing can read it again. Performance fixes: a per-tick `count`/`pending` index, a per-tick `safe` cache, an early affordability exit in `produce`, and a larva loop that stops once nothing more can be bought.

## Verification (offline only)
- The supplied loader accepts the bundle. A static scan finds no undefined names and no call-arity mismatches.
- **49/49 synthetic behavior checks pass**, including every plan verification case. They use mutated recorded observations, which do not react to our intents.
- The full tree ran over the seed-1 replay (40 min) and the seed-6 replay (every tick) with no exceptions, only valid intents, and no unit given two commands in one tick.
- `state_growth.py` on seed-700400001:
  - 6721 ticks at mean 24.5 ms, worst 84 ms. Before the performance fixes the same check measured mean 96 ms, worst 422 ms.
  - No key keeps growing; state peaks at about 510 KB with 294 units.
- The checks found a real bug, now fixed: the K03 retreat could never fire, because mean HP was computed only over units already at ≥ 70% HP.

## Risks and limitations
- Implemented as written, A01 sets the latch on the AI's ordinary ~3:20 Roach Warren. In the seed-1 replay this would cap the economy until about 6:00, which may cost economy in standard games. This is a question for Planner.
- Kill counting is inferred from enemies vanishing near our units (G06). Enemy upgrades are a time-based assumption.
- Not implemented: overlord-speed sweeps after 8:00, and a dedicated S07 rule. No live SC2 run was made.
