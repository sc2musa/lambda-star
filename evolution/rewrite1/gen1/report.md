# rewrite1-gen1 (solo, task plan) — decision: candidate

**Finding.** The parent (stage2-run1-gen5) went 7/8 against CheatInsane Zerg's standard opener (pool ~1:01, Roach Warren ~2:30). It went 1 win, 1 time limit and 6 losses when aggression was inferred by 240 s (ling/bane seeds 02/04/07/08/13/14, early Warren 09/12). In those games:
- **Starved economy:** 15–25 drones until 8:00 with 350–700 gas banked and 0–100 minerals. Causes: a second extractor, the aggression drone cap, and a larva alternation counter that resets every tick and always starts with army.
- **Lost trades:** 17–33 supply counterattacks at 6:30 and 48–50 supply pushes at 9:00, each losing 9–17 Roaches.
- **Bad defence position:** a 0.75-ratio fight at a building third (seed 09).
- **No upgrades:** 0 by 10:00.

**Plan/implementation (P1–P8).** All changes apply only while `pressure_active`: aggression inferred ≤240 s and game time before 12:00.
- One extractor until the Lair, with a [100, 50] gas band.
- Drone/army alternation that carries across ticks (`larva_turn`).
- No drone pulls when Banelings are near.
- Counterattacks and the first push need a decisive army against memory, the decaying estimate and a CheatInsane army time prior.
- Brace at the natural at a 0.9 ratio, with an enemy upgrade factor.
- Evolution Chamber and +1 missile without waiting for the Lair.
- The safe branch hands over to post_push at 12:00.

Standard and hatch-first paths are unchanged.

**Verification (offline only, no games).**
- The loader accepts the bundle.
- All 16 recorded traces replay with no exceptions; the 8 standard games produce identical intents to the parent.
- 36/36 behaviour checks pass, including closed-loop economy fixtures from the 02 and 08 failure states. Candidate: 27/21 drones and 181–310 gas. Parent: 17/17 drones and 543–572 gas.
- Replays of the recorded failure states: the counterattacks and 9:00 pushes are blocked, and the seed-09 brace comes earlier.
- State stays at 7–39 KB; ticks average 2.5–3 ms with an 18 ms worst case.

**Unresolved.** The combat effects are untested in live games. The priors are calibrated from these 16 games. The late-game losses (06, 07) are not addressed.

Files: plan.json, policy.py, root.json, proposal.json, static_validation.json, tool_journal.json.
