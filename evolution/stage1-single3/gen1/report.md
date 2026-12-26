# stage1-single3-gen1 (solo round 1): candidate

**Plan** (`plan.json`, changes C1–C9). Roach-first safety into a 4–5 base roach/ravager/hydra army, with ultralisks once the cavern is up, and continuous ranged upgrades. The army attacks based on a strength estimate, keeps reinforcing, and hunts every remembered or unscouted expansion until the game ends.

It targets three parent failures (evidence/DIGEST.md):
- early defeats at 7:55 and 8:04 (seeds 6, 7);
- 40:00 timeouts with the enemy on 12 bases, plus late defeats after maxing (seeds 1, 2, 4, 5);
- policy state of 3–6 MB with p95 tick times of 85–270 ms.

The plan keeps the parent's working worker/gas basics and hatch-first opening, and records retain/change per area.

**Implementation** (`policy.py`, `root.json`): a new pure-intent policy with 12 parallel leaves:
- assess
- supply
- structures
- tech
- queens
- units
- morphs
- workers
- queen actions
- scouting
- army
- ling scouts

It uses a per-tick ledger, dedups commands, and prunes state by live tags.

**Checks run (offline only, no live games):**
- The supplied loader loads the bundle.
- 26/26 behaviour tests pass, including fixtures from the recorded seed-6 failure.
- All 8 parent traces replay without exceptions.
- `state_growth.py` on seed-700400001: 6721 ticks, mean 2.8 ms, worst 10.4 ms, state 23–31 KB, no growing collection.
- No adapter-shape violations on seeds 3 and 6.
- A crude closed-loop simulator showed the opening, the home wave held, attacks and hunting.

**Limitations:**
- No live SC2 validation, so combat, pathing, placement and creep are untested in the engine.
- Ability timers are heuristics, because buffs and cooldowns are not observed.
- Kiting, infestors and vipers are deferred (capability_gaps).

Temporary helpers were removed.
