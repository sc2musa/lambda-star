# rewrite4-gen1 (solo round 1)

Decision: plan + **candidate**. Editing parent: stage2-run1-gen5. Opponent: built-in Zerg CheatInsane, Acropolis LE.

## Finding
- The parent played 16 games: 8 wins, 7 defeats and 1 time limit. Six defeats ended at 10:42-14:24.
- I replayed every trace through the parent offline. When it scouts early aggression (the "safe" opening branch: 6 games, 1 win, 1 time limit, 4 defeats), it stays at 14-27 drones at 7:00. Its greedy-branch wins had 31-39.
- During that time 9-14 larvae sit idle, minerals stay under 125 and 440-750 gas is banked.
- Cause: `manage_larva` gives the larva to the army unit first whenever the time-based army floor or remembered enemy strength asks for army, then stops when it can't afford it. The parent's floor alternation counter resets every tick, so with a trickle of minerals a Drone is never bought. The safe branch also keeps 3 workers per extractor until gas reaches 600.

## Changes (everything else retained from the parent)
- **E1:** a minimum drone curve (23/33/43/48 drones at 5/7/9/10 min, the drone path of the weakest parent greedy win). Below the curve, and only while no enemy threat is near our structures:
  - severe deficit (below 85% of the curve): Drones first when only the time floor asks for army; Drone/army alternation when a remembered threat does;
  - moderate deficit: Drone/army alternation when only the time floor asks for army.
  
  Alternation uses one persistent scalar, `econ_turn`. Home fights keep the parent's production rules, including the army-only emergency.
- **E2:** banked gas sends gas workers back to minerals in every branch, using the parent's greedy-branch band.
- **E3:** identity: `root.json` name and module docstring.

## Verification (offline only; no games were run)
- The supplied loader accepts the policy. `UNIT_TYPES` is unchanged and every emitted intent passes validation.
- 25/25 behavior checks pass on real trace states. They reproduce the parent defect and the fix: at 80 minerals the parent trains a Roach and the candidate a Drone. With a home fight the candidate trains only Roaches; with a remembered far threat it alternates Drone and Roach across ticks; and the gas workers adjust as intended.
- On the seed-01 greedy win, the full tree's intents are identical to the parent's.
- All 16 complete traces replay without exceptions. Policy tick p95 is 1.7-7.1 ms and state stays at 6-35 KB without growth; `state_growth.py` on seed 07 is clean.
- The effect on win rate is untested.

Deferred: gating of counterattacks and first attacks (evidence conflicts: seed 04 won with the kind of small counter that lost elsewhere), and late-game trades (seeds 06/07).
