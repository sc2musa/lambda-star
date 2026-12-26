# stage2-run2-gen3 (solo: plan + implementation)

**Decision:** plan + candidate. The editing parent is stage2-run2-gen1. No SC2 game was run in this call.

## Finding
The parent won 3 games (seeds 3, 4, 7: the AI opened ling/bane or early pool), reached the time limit once (seed 1) and lost 4 (seeds 0, 2, 5, 6: the AI opened roach-macro). gen2 tried post-wave consolidation and lost every roach seed.

The traces show the parent's 4:45 Roach/Ravager wave beating the AI army around 5:30. For example, in seeds 2 and 5 the AI was down to about 5 Roaches + 2 Queens while 9–10 Roaches and 2–3 Ravagers of ours were still alive. Even so, the wave killed only 4–6 drones, for three reasons:
- **Strung out.** Only 50–65% of the Roaches were near the front. In seed 1, the wave that did kill 22 drones had 70–80% there.
- **Backward regroup.** Front units were ordered back to the centre of the strung-out army (seed 2, 320–345 s).
- **Wrong retreat trigger.** The wave left the enemy mineral line on a global, memory-based `army_depleted` rule (seed 2 at 375 s, seed 5 at 395 s).

## Plan (plan.json)
The full-game strategy is kept from the parent: opening, economy, tech, composition, scouting, Queens and the late game. Changes:
- **C1 – one body:** the attack is anchored on the army's densest cluster. Units that get ahead wait for the body, and stragglers catch up to it.
- **C2 – pre-contact regroup:** the body holds for up to 8 s within 45 of the target, once per target.
- **C3 – retreat on local strength only:** `army_depleted` does not fire while the body is winning locally next to enemy workers or structures.
- **C4 – forward reinforcements:** new units during an attack gather at the forward rally, then catch up to the body as a group.
- **C5 – harvest drones:** when no enemy ground threat is near, the body attack-moves onto the enemy workers.
- **C6 – home defence:** a gathered army among our own bases no longer retreats with `rally_threatened`.
- **Deferred – P3:** the stale-memory re-attack benchmark. gen2's consolidation alternative did not win these games either.

## Checks (offline)
- **Loader:** `code_policy` loads the candidate.
- **All 16 traces through the full tree:** no exceptions, 0 stale or invisible targets, 0 off-map points.
  - Tick time p95 is 1.56–5.03 ms; the parent on the same observations is 1.62–4.94 ms.
  - Final state is 9.9–32.2 KB, the same as the parent. On the 40-minute game, `state_growth` sizes are identical to the parent's.
- **Seed-2 command replay:** 0 backward orders to front units, against 10 for the parent.
- **Behaviour checks:** 21/21 pass, covering the body, regroup, depletion vs. harvest, the hard retreat, C6 and the reinforcement rally.
- **Kinematic simulation:** no stalls or retreat loops. It uses straight-line movement, so it cannot reproduce the live stringing. Treat it as a no-stall check, not proof of cohesion in SC2.

## Open limitations
- Without path queries, chokes and ramps may still split the army.
- Whether a cohesive wave actually cripples the AI is only predicted. The falsification rule is in plan.json.
