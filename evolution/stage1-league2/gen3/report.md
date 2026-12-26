# stage1-league2-gen3 (solo: plan and implementation)

Decision: **candidate**. It is edited from stage1-league2-gen2. The plan is `plan.json` (C01-C07); the code is `policy.py` and `root.json`.

## What the evidence showed
- The parent beat the Harder AI in 7 of 8 games. Its opening, macro, tech path and attack trigger are kept.
- **Only computer loss (06):** the 4:46 push was fought 15 cells outside the natural Spine, without the Queens. After that the time-based army floor took every mineral: 2 Drones and 24 Roaches between 5:00 and 10:00, with 13-16 workers until 10:30.
- **28-35 minute wins (04, 05, 07):** the enemy's last base at (102,33) survived 7-12 minutes. When the army's target changed, `track_progress` kept the old target's best distance and skipped the new target at once. The army then parked at the enemy start because Overlords had marked every site as recently visited. This risks 40:00 draws.
- **Self-play losses:** the first mid-map trade around 10:00 was even. Defender-side fights went 1.5-1.7x in the defender's favour. The parent's +1 Missile finished only at 11-12 minutes.

## Changes
| ID | Change | Main functions |
|---|---|---|
| C01 | Each attack target gets a key. Progress resets when the target changes; progress counts distance gain or centre movement (routes around cliffs); oscillation is capped at 90 s; when every site was visited recently, the army goes to the least recently visited site instead of the enemy start. | `track_progress`, `attack_target`, `stale_site` |
| C02 | Split hunting across two remembered enemy bases at least 30 apart. After 15:00 it compares against the remembered enemy army instead of the time-based estimate. | `hunting_groups`, `split_structure_targets` |
| C03 | Economic recovery at 6:00-15:00 when drones fall well below a healthy curve and no enemy is on our half: the time-based army floor drops to 40%, and 2 natural Spines are built. | `economy_recovery_active`, `army_floor` |
| C04 | Defense engage thresholds: 0.6x inside a base; outside a base 2.0x before 7:00 and 1.1x after, counting enemies still approaching. Otherwise the army holds at a point behind the Spine and Queens join it. Hysteresis stops flip-flopping. | `defense_plan`, `defense_anchor_point`, `queen_joins_anchor` |
| C05 | Counter-attack straight after a defended push (from 6:00, at least 24 army supply, strength at least 0.9x the estimate). | `select_army_mode`, `counter_attack_ready` |
| C06 | First Evolution Chamber at 28 drones after 4:30 (about 6:15 in replays), +1 Missile first. | `technology`, `early_evolution_due` |
| C07 | New state is a few single values inside `state['army']`; nothing grows over the game. | `initial_state`, `prune_state` |

## Checks (offline only, no games run)
- **Loader:** the supplied `code_policy.py` loads the bundle.
- **Full replay:** the whole tree ran over all 32 evidence matches (39 traces) with no exceptions. p95 tick time was 1.3-4.7 ms, worst 13.9 ms, final state at most 22 KB.
- **State growth:** `state_growth.py` on the 04 and 07 games stays bounded at 7-24 KB.
- **Behavior tests:** 43 of 43 assertions pass, covering C01-C07 (details in `proposal.json`).
- **06 replay, economy:** with the candidate, the 8:00-12:00 window gives 29 Drone and 3 army train intents, against the parent's 14 and 10.
- **06 replay, defense:** the army holds at the Spine from 286 s.

## Limitations
- Every replay is open-loop: the recorded games don't react to the new commands, so movement, fight results and economic growth are not verified.
- The thresholds are untested in live games.
- The early Evolution Chamber starts at 6:13-9:40 in replays, so +1 Missile may finish just after 10:00 in slower games.
