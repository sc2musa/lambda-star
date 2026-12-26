# stage1-league1-gen1 (solo_agent): plan + candidate

**Decision:** plan.json `decision=plan`; proposal.json `decision=candidate`.

## Strategy
The strategy is a hatch-first Roach/Queen/Spine defense on our own creep that grows into a 3-4 base Roach/Hydra/Ravager army with upgrades. The army runs a defend/gather/attack/retreat state machine and finishes with an end-game hunt. Plan changes C1-C11 cover:
- build order
- early defense
- economy
- the ledger
- tech
- composition
- army control
- micro and abilities
- scouting
- state hygiene
- recovery

Priorities in order:
1. P1: the 4-5 minute timing that killed seeds 6/7.
2. P2: economic lag.
3. P3: the army staying home.
4. P4: state size and tick cost.

## Evidence-driven changes made during verification
- **Natural:** now the expansion nearest the start. Trace sightings show the AI's first hatchery at (144.5,58.5) in seeds 3, 6 and 8. The parent used the in-line base and lost it in seeds 6/7.
- **Late natural:** inferred from the observed `build_progress` of the enemy natural (start = now − 71 s × progress).
- **Bugs fixed** (found with a synthetic closed-loop simulator):
  - Walking builders lost their reservation, so the Roach Warren was never placed.
  - Creep tumors oscillated around the staging point.
  - Unit-target attacks were issued on remembered, non-visible enemies, which the adapter rejects.
  - A creep tumor blocked the rebuild of the natural.
  - Gas over-banked.
  - The time-based army floor starved drones.

## Verification
None of this has been run in a live SC2 game.
- The loader (`code_policy`) accepts the bundle.
- All 8 trace replays run without exceptions:
  - 0 targets on non-visible units
  - final state 5–24 KB (parent: 5.4 MB)
  - p95 tick ≤ 7.6 ms
- `state_growth.py` on seeds 1 and 5: state stays bounded at 5–33 KB.
- 25/25 synthetic behavior assertions pass, covering:
  - opening timings
  - rush hold and late-natural detection
  - macro milestones and the attack at 507 s
  - retreat on an overwhelming army
  - state boundedness with deaths
  - air response
  - blocked-site recovery and rebuilding of destroyed structures

The simulator is an approximation: straight-line movement, scripted enemy, no pathing or creep.

## Limitations
- Thresholds need calibration from real games.
- There is no pathing or creep query, so placement uses geometric offsets.
