# Coding: stage1-multi-gen2 (parent stage1-multi-gen1)

**Decision: candidate.** All eight plan changes (C1–C8) are implemented in `policy.py`; `root.json` changes only its name. All offline checks pass. No game was launched, so nothing here is a match result.

## What changed (by plan ID)
- **C1, HIGH-threat ledger** (`high_threat_ledger`, `high_ledger_item`, `ledger_fill`, `high_ledger_spare_queen`, `update_soft_clear`, `update_gas_pull`, `extractor_staffable`, `extractor_cancel_due`)
  - Funding order: Overlord → inject Queens → Roaches 1–6 (Zerglings to 8 without a Warren or gas) → Drones to 18 → natural Spines → Roaches to the floor → Drones 18–22 on 1 of 3 larvae → spare Queen.
  - Reservations are held for at most 20 s; a 50-mineral hold applies when no larva is available.
  - 18-Drone floor in `worker_target`; one extractor below 20 Drones; gas pull with a 20 s dwell and a lock after more than 4 toggles; K7 extractor cancel.
  - Soft clear with re-arm; HIGH Lair at soft clear + 45 s; reactive Spines suppressed under HIGH.
- **C2, peak-hold enemy estimate E** (`update_enemy_estimate`, `enemy_army_estimate(state, max_age)`, `own_strength`)
  - 5 s samples kept for 180 s, minus inferred kill weight; freshness and a weighted centroid.
  - E replaces the visible-only value in the threat-clear counter, launches, `enemy_army_broken` and the end-game sweep.
- **C3, parity mode and army floor** (`update_parity`, `army_supply_floor`, `army_balance_share`)
  - Parity enters at 1.4× for 10 s and exits below 1.1× for 20 s, with a 30 s dwell.
  - In parity: Drone cap max(living, 44) and Drone share 1/3 then 0; bases frozen at 4; parity-only site safety check; Spines at the forward base; Pit/Hive/Cavern only with a 600/300 bank; spare gas goes to Hydras/Ravagers/Corruptors.
  - A builder death blacklists its site for 180 s.
  - E13 army-supply floor schedule, linearly interpolated.
- **C4, gas-blocked filler** (`gas_blocked_only`, `mineral_filler`, `filler_spore`)
  - Zerglings by default; against Mutalisk-dominant enemies, Queens up to 10, then Spores, then Zerglings.
  - Filler counts feed Metabolic Boost and the melee upgrades.
  - Queen cap 8 (10 only under the anti-air gas-blocked exception); inject duty limited to 6 townhalls.
- **C5, gas and tech**
  - Gas demand 8 and 10; worker target 72 and 76.
  - T5 Hive gate in `hive_economy_ready`; gated `ultra_cavern_due`; late anti-Mutalisk shares in `composition_choice`.
  - Depleted extractors never count and never block a replacement; AD12 priority after 60 s of gas starvation.
- **C6, launch doctrine**
  - `launch_readiness` now returns `[kind, form]`: max timing with a 1.2× margin, raid form, or a normal launch when E is stale.
  - Dominance needs E seen within 60 s; opportunistic raid added.
  - New `raid_target` (M5r) and `select_launch_target`; launch records store form, centroid and E.
  - End-game time rule replaced by `time_and_strength_ready`; SC9 pre-max rescout that never delays a launch.
- **C7:** pre-emptive Spire (`preemptive_spire_due`); Zerglings trail the Roach front against swarm compositions or Banelings (`zerglings_trail_front`).
- **C8:** CR-1/CR-2/CR-4 and UNIT_TYPES unchanged. New time windows are pruned in `prune_time_windows` and where they are written. Two exact speedups: a spatial grid for watcher scans and dict membership in `effective_workers`.

## Verification (offline only)
- **Loader:** `code_policy` loads the bundle; an AST scan finds no undefined names or arity mismatches.
- **Full replays:** all 8 parent traces (23,760 observations) run through the whole tree with no exception. Final state is 55–151 KB. On seed 8: p95 24.0 ms, max 44.4 ms, mean 15.1 ms (parent 13.0 ms on the same trace).
- **R2 seed-7 replay (200–470 s):** Drone intents on 71 of 272 eligible ticks, against 8 for the parent. No extractor build while the ledger was active below 20 Drones.
- **Macro shadow, seed 1 to 6:30:** identical to the parent except one extractor deferred at 300.7 s by the E3b gate.
- **Behavior suites:** HIGH 18/18 and late game 41/41. The full list is in `proposal.json`.

## Risks found in diagnostic replays (parent observations, not games)
- **Seed 6:** the threat-clear counter would not fire at 6:30. The ratio is 1.2 against the required 1.3, because the peak-hold E is 33.3 where the parent's visible value was about 20. No other launch triggers before the recorded 10:33 end.
  - The parent won this game with that counter, so the plan's "seeds 5/6 still win" prediction is at risk. Suggested follow-up for Planner/Critic: the 1.3× threshold or which E it uses.
- **Seed 8:** parity is active in 45% of post-6:30 ticks (4 entries), in a game the parent won.
- **Seed 1:** below the E13 floor from about 10:00 to 13:00.
- **Seed 7:** parity is active in 65% of post-6:30 ticks, as intended.

## Interpretations and limits
- **E3b staffing formula:** the literal formula contradicts the plan's own 8/10 extractor ladder, so mining bases are counted up to 3 (12 × min(bases, 3)). The first extractor is exempt.
  - Because creation also requires the parent staffing floor, the medium-threat 2nd extractor waits for about 24 workers instead of "Warren ready".
- **E12:** implemented as the ledger order with the 30 s low-mineral skip. Pool and Warren are not gated by the Drone floor.
- **After the soft clear:** the worker target returns to the parent ladder; the 18 floor stays.
- **Parity launches:** max timing launches only in raid form, after 300 s of parity at ≥185 supply (AD11 valve). Stalled-home uses raid form (M4d).
- **Smaller choices:** K7 never cancels the only extractor. The enemy centroid excludes Queens. Replacement extractors prefer the base farthest from our start. Filler Zerglings are counted only when the larva is seen as an egg.
- **Gas demand fix:** `manage_gas` counts extractors that are only briefly unsafe, so a fight no longer starts a duplicate extractor (inherited parent behavior, found by a fixture).
