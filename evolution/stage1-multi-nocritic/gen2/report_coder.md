# coding_agent: stage1-multi-nocritic-gen2 (parent initial)

Decision: **candidate**. Files: `policy.py` and `root.json` (name `stage1-multi-nocritic-gen2`), plus `proposal.json`, `static_validation.json` and `tool_journal.json`.

## Implemented
- **C02 all-in read and tier defense.**
  - The read uses timing signals: N_late, W_early, B_early, L_mass and P_army.
  - The read only escalates. Tier A applies before 285 s. Tier B builds 2 Spines at the natural, 3–4 Queens and 8+ Roaches, holds drones at 16–22 and allows at most 1 gas.
  - The army holds at the natural, or at the main ramp if the natural is lost.
  - Release rules: R1 (repelled + 25 s quiet), R2 (quiet at ≥390 s) or R3 (450 s). Tier B can re-arm once. A drone rebound follows release.
- **C03 scouting.**
  - Opening Overlord watches the enemy natural.
  - Two dedicated ling scouts: one goes natural → main → picket, the other watches the centre, then sweeps expansions.
  - Overlords flee anti-air. After 240 s they are kept out of enemy-half tasks.
  - Blocked tasks get one alternate at most, with per-area backoff.
- **C04 upgrades.**
  - First Evolution Chamber with the Lair, second at 38 drones.
  - Old research gates removed. The Infestation Pit and Hive come earlier.
- **C05 combat.**
  - Units shoot back while assembling or regrouping.
  - Target order: Banelings first, then Infestors, then the rest.
  - Roaches form the front rows, with wider spacing when splash units are seen.
  - No retreat starts within 20 of an own townhall under attack.
- **C06 counter-attack.** A home-defense episode ledger triggers a counter-launch, and the objective scoring skips fortified targets.
- **C07 late bank.** Spends on bases and replacement bases (including a second base in flight at ≥2000 minerals) and on statics.
- **C08 state pruning.** State is pruned by relevance. A per-tick `observation_index` speeds up `count`, `pending` and `safe`.
- **C09.** The listed parent systems are retained (AST diff below).
- **C10.** Deferred by the plan and not implemented.

## Checks (all offline)
- **Behavior tests:** 50 replay/synthetic checks pass, with every emitted intent passing `validate_intent`. They cover the plan's verification cases for C02 (a)–(e), C03, C04, C05, C06 and C07, plus tier effects, the opening Overlord and ling scouts, K03/K08/K11, and state bounds.
- **Early-read replay on all 16 traces:** every all-in game reads `allin`, at 185–286 s. No standard game gets tier B.
- **`state_growth.py`, 40-minute games:**

  | Match | Mean tick | Worst tick | State |
  |---|---|---|---|
  | 00 (parent) | 131.6 ms | 409 ms | 5658 KiB, still rising |
  | 00 (this candidate) | 50.9 ms | 226 ms | peak 590 KiB, final 311 KiB |
  | 04 (this candidate) | 46.7 ms | 159 ms | final 218 KiB |

- **Equivalence:** the indexed helpers match the original full scans in 130,525 comparisons, with 0 mismatches.
- **C09 AST diff:** only the overrides the plan states were changed.

## Limits and interface gaps
- Nothing was run in live SC2. Replays feed recorded observations that do not react to our commands.
- The observation has no ramp or creep data, so the ramp and Spine positions are geometric approximations.
- Counter-launch kill and loss values are estimates from tags disappearing near our townhalls.
- Trace predictions (Overlord losses, upgrades at 600 s, bases at 20:00, rejected intents) need games to confirm.
