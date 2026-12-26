# scratch1-run2-gen1 (solo_agent, decision: plan + candidate)

**Diagnosis (parent rush-script, 1-23):** the parent stops at 16 drones on one hatchery with no queens or gas. It banks 2,300+ minerals by 5:00, and its zerglings trickle into a teching roach/hydra/lurker/muta AI and die.

**Strategy (plan.json):** pool-first two-hatch opening (B1-B10), then Roach Warren (~2:40-3:00), Lair (~3:00-3:30), third base at 30 drones and 60-72 drones on up to 5 active bases. The army is roach/ravager plus hydras, with overseers, spores and extra queens when air is scouted. The first wave leaves home on a supply+power rule and is forced at 6:30 with >= 20 army supply, so it never waits for scouting. Engagements are assessed locally with hysteresis, then the army retreats, regroups, reinforces and attacks again. Other parts: a home-defense detachment while the army is away, a raid group late, and end-game expansion hunting. Injects, creep, transfuse, Corrosive Bile and morphs are implemented. The parent's pool-first timing, idle-drone mining and UNIT_TYPES are kept.

**Implementation:** `policy.py` (pure functions, one per behavior) and `root.json` (parallel tree: world update → opening/macro leaves → workers/queens → army strategy → bile → scouting → army/overlord/overseer control). Changes C1-C10 are mapped to functions in proposal.json.

**Checks actually run (synthetic only; no SC2 games):**
- code_policy load: OK.
- 22/22 targeted unit checks pass.
- Crude-simulator scenarios macro/rush/strong/air (600 s) and attrition (1500 s): waves launch at 377-391 s and kill structures, and the defenses trigger. 0 rejected intents, worst tick 4.1 ms.
- `state_growth.py` on real traces: worst 3.8 ms, state ≤ 12 KB, bounded.

**Unverified / risks:** live placement and pathing are untested, and the attack/retreat thresholds are calibrated only in the simulator. VeryHard+ early all-ins may punish the two-base opening. A mineral float at 200/200 is possible. Temporary helpers were removed.
