# crossrace-run2-gen3 (solo, task plan) — candidate

**Strategy (plan.json).** The parent's opening, wave defence and attack gates are kept. Its non-wins after 12:00 (7 of 10) come from attrition against ground-heavy Terran/Protoss armies, so:
- **C3 (versus T/P):** Spire after the wave or at 10:30 with 55 Drones, then a Greater Spire at the Hive. Next come 4 Corruptors, then a 'brood' composition (Roach 25 / Hydra-Lurker 35 / Corruptor+Brood Lord 40 % of supply).
  - Brood Lords are morphed only from healthy Corruptors that are safe from anti-air. 3–10 Corruptors are kept as escort, scaled by recently seen anti-air flyers.
  - Flyer attack upgrades start at 4 Brood Lords, and gas staffing rises to 10 Extractors.
  - Ground units pace to the Brood Lords. Corruptors shoot air and Colossi and otherwise trail the Brood Lords. Hunt groups are ground units only.
- **C2:** second Evolution Chamber with the Lair and 36 Drones; Infestation Pit at 9:00 or when the wave is met; gas reserved for the +3 rows.
- **C1:** early Lair gas band [250,120] plus a middle staffing step; supply margin 10 at 20–60 supply.
- **C4:** identity: the root.json name, the module docstring, and BroodLordCocoon (113) added to UNIT_TYPES.

Versus Zerg, the plan is the parent's apart from the C1/C2 timings.

**Verification (offline only, no SC2 launched):**
- The policy loads with code_policy.
- Full-tree replays of 7 recorded games ran with no exceptions (≤17.5 ms per tick).
- Fixtures cover the Spire→Greater Spire→Corruptor→Brood Lord chain (including cocoon counting, the escort keep and the anti-air safety gate), flyer research gating, Corruptor targeting of Colossi, escort anchoring, pacing, ground-only hunt groups, and the C1 gas/supply rules.
- One fixture's expectation (S5c) was miscalculated and is reported as such.
- state_growth on match 00 is flat (24–42 KB).
- The recorded games never contained a Spire, so the Brood Lord path was tested only with synthetic or injected units. Live morph acceptance is untested.

**Deferred:** P4, early harass losses (Adepts, cloaked Banshees, ZvZ wave).
