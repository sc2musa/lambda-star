# stage2-run1-gen3 (solo_agent): candidate

**Plan** (`plan.json`, Z3-1..Z3-9):
- Keep the parent unchanged when the opening branch is safe; that branch produced its only win (seed 8), and both gen1 and gen2 regressed that seed.
- Harden only games whose opening was greedy or mirror ("fortify" mode). Those lost every game, with these failures:
  - Lurkers and Infestors were ignored.
  - Overseers fled the fight.
  - The army defended piecemeal at the outer base.
  - Attacks launched just before the AI's first push.
  - 69 Corruptors were built against 1–3 Brood Lords.

**Implementation** (`policy.py`, `root.json` from the parent):
- In fortify games, Lurkers and casters are targeted first and remembered when they burrow.
- Ravager biles hit Lurkers first.
- Units step back from undetected Lurkers, and Overseers escort the army onto them.
- Home defence:
  - The gathering army braces when an enemy army approaches.
  - It falls back to the natural when a fight goes badly, with hysteresis so it doesn't flip back and forth.
  - No attack launches before the first enemy push is beaten off, or before 11:00.
- Static defence: front spines on a schedule plus spores.
- Economy and army:
  - A higher army floor, with army built before drones from 6:30.
  - One extra Queen.
  - Corruptors capped at 12, built only while Brood Lords are recent (seen in the last 90 s).
- A refuge Hatchery when the bases collapse.

**Checks run** (offline only, no live games):
- The loader loads the policy.
- Safe-seed replays match the parent exactly (0 mismatches).
- Greedy replays run without exceptions at a mean of 2.3–5.3 ms/tick.
- Open-loop behaviour replays show the new behaviours firing.
- 25/25 synthetic multi-tick fixtures pass on three base states.
- `state_growth.py` shows bounded state (≤40 KB).

**Limitations:**
- The predictions are untested in live SC2.
- Holding the first attack and spending on static defence may cost economy against this opponent.
- Undetected burrowed Lurkers are invisible to the policy, so they are handled from memory only.
