# stage1-single2-gen1 (solo_agent, decision: candidate)

**Strategy (plan.json, changes C1–C12):**
- **Opening:** hatch first, then gas and Pool. Drones follow a time and capacity curve.
- **Early defence:** an `early_threat` inferred from scouting raises a Queen, Spine and Roach floor. This targets the seeds 6/7 losses.
- **Army:** Roach/Ravager/Hydra with +1/+1, Lair, then Hive.
- **Doctrine:** a whole-army gather/attack/retreat/defend state machine replaces the parent's regroup gate. It launches when maxed, when stronger than the remembered enemy, or at 60 supply with no information. It retreats only on an unfavourable uncommitted contact or a lost committed fight. Relaunch is blocked for 20 s after a retreat, and reinforcements join in waves.
- **End game:** expansion targets reach 4–5+ bases. A second squad splits off to hunt bases.
- **State:** every tag-keyed collection is pruned to live tags each tick.

**Kept from the parent:** UNIT_TYPES (6 added), `home_placement` and the corridor check, overkill-budget target selection, Ravager bile targeting, ranged spacing, the upgrade table and the supply-growth lead.

**Checks I ran:**
- The validator loads the policy, and every ID exists in `ids.json`.
- The 8 recorded traces replay without errors: mean tick 0.5–2.9 ms, worst 38 ms, final state 13–31 KB.
- 56/56 synthetic checks pass: opening, early all-in, retreat/relaunch, a 1500 s state lifecycle, and crafted ability and micro fixtures.

The simulator was a temporary coarse helper and has been deleted; it is **not** live SC2. No game was launched.

**Calibrations made during testing, also written into plan.json:**
- Gas drops to 2 workers per extractor at 400/200 instead of 600/300.
- Gas is capped during `early_threat`.
- Build costs are committed while the drone walks to the site.
- 180 minerals are held while an expansion is due.
- Only one expansion is in flight at a time.
- Each tumor spreads once, with confirmed retries.
- Enemy units are forgotten when we look at their spot and they are gone.

**Limitations:** no live verification. Creep, pathing and placement cannot be queried. The `early_threat` "no enemy natural at 2:20" trigger can fire falsely.
