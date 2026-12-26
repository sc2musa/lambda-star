# Planner: stage1-multi-gen3 (parent stage1-multi-gen1)

Decision: **plan**. `plan.json` has the full strategy, changes C1-C9 and responses to Critic recommendations R1-R7.

## Strategy in brief
The parent's working macro core and early-attack triggers stay unchanged: pool-first two-base Roach/Hydra/Ravager, a threat-clear counter at 1.3x and dominance at 1.5x against the 60 s visible estimate (R1). Last round, changing those gates cost two pairs. The plan changes only what the evidence shows failing:

- **Seed-7-type games (P1):** ported HIGH Drone-floor ledger, which met its prediction last round (C2). Symmetric post-hold counter that excludes enemy Queens, plus one `post_hold_window` launch before 9:30 (C3). A third base mandated by ~8:00 after the hold (C4).
- **Expansion starvation (P2, X4):** the departure shortfall is reserved before army, Drone and Queen spending, with a distinct blocker (C4).
- **Long games vs. Hive caster armies (P3, X3):** Pit and Hive funded through reservations instead of a bank surplus, so the Hive finishes ~12:00-12:45 instead of 15:17 or never. Ultralisk Cavern at 3 bases, level-3 upgrades at Hive and a pre-emptive Spire (C5). Gas scaled to 8 extractors, plus a mineral filler and a cap of 8 Queens; seed 8 parent was gas-bound from 16:00 to 34:00 (C6). Home defense against large armies concentrates before engaging (C7). Launches need an Overseer escort once Lurkers have been seen (C8).
- No parity mode, army-supply floor or raid form (R4). R7 (first-launch arrival doctrine) is **deferred**: Critic rated it low confidence, the parent recovered from every intercepted first launch, and it could delay the seed-4/6 wins.

## Checks run
- Read the postmortem, compared plan, parent code (threat, launch, expansion, tech, production, defense), replay timelines for seeds 7 and 8, and ID references.
- Validated `plan.json` against the output contract with a local Python check: required fields, phase order, unique change IDs, one feedback entry per R1-R7, metric names from `strategy_context`.
- No games run. All predictions are untested.

## Notes for Coding / Critic
- The C2 port must strip every candidate dependency on the peak-hold estimate, parity and the army floor.
- Values marked as needing calibration: M11 trigger at 16 WEIGHTS; BO15 at 1.2x and 570 s; E13 at 400 minerals.
- Main regression risk: earlier third bases and tech spending in macro seeds. Watch the first-launch time per seed.
