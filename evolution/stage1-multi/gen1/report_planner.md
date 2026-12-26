# Planner: stage1-multi-gen1 (parent initial)

**Decision: plan.** 10 changes (C1–C10); all 8 Critic recommendations are implemented. The full plan is in `plan.json`.

## Strategy in brief
The parent's Roach/Hydra/Ravager macro core stays. What works is kept:
- the pool-first opening;
- reaching 190 supply by 12–14 minutes;
- Queen, inject and supply logic;
- the mid-game unit mix.

Four failures are fixed together:

1. **Early one-base Roach/Zergling all-in (seeds 6 and 7 lost by 8:04).** The first Overlord now goes to the enemy natural and arrives about 2:05.
   - **Warning signs:** a late enemy natural (started 2:21–2:24 only in the pressure games, seeds 5, 6, 7; 1:34–1:42 in every macro game) or a Roach seen by 3:55 (only seeds 6 and 7).
   - **Response:** a medium or high threat level triggers 1–3 Spines at the natural, 8–12 Roaches, a Drone hold and a delayed Lair.
   - **Rejected trigger:** the Critic's "8+ units anywhere" rule, because it also fires in the macro seeds.
2. **Economy stalls at 4 bases and mines out (seeds 1, 4, 5).** Expansion sites now come from the public `map.expansions` list, with no scouting or escort gates.
   - Target: 5–6 mining bases, with a replacement started when a base falls below 40%.
   - Spare money at max supply goes, in order, to new bases, static defense, Queens, tech, then a remax Hatchery.
3. **Attacks probe and retreat, and the finish is slow.**
   - Pushes now commit and counterattack, with separate thresholds to attack (1.0) and to keep fighting (0.7).
   - A max-supply push at about 12:30–14:00; targets are the least-defended enemy bases.
   - Damaged units are no longer held back from attacks.
   - Once the enemy army collapses, the army splits into squads that clear every expansion site. In both wins the enemy army was gone from about 26:00, but the games only ended at about 39:00.
4. **No late-game transition, and policy state keeps growing.** Hive now leads to Ultralisks plus 3/3, melee upgrades and Overlord speed. State is pruned: no recursive scout tasks, and failure logs are kept only for a recent time window.

## Feedback
| Recommendation | Change | Note |
|---|---|---|
| R1 | C1, C2 | Triggers narrowed, based on all 8 traces |
| R2 | C2 | Home units stay within 25–30 of our bases |
| R3 | C3, C4 | Expansion schedule and spending at max supply |
| R4 | C3 | Expansion gates removed |
| R5 | C9 | State pruning |
| R6 | C5, C8 | Commit/counterattack doctrine and end-game squads |
| R7 | C6 | Health gate removed |
| R8 | C7 | Ultralisks chosen; Lurkers and Vipers deferred, with reasons |

There were no prior review issues.

## Interface gaps
The game interface does not provide creep, pathing, cooldown or ability-availability data. Each has a fallback in the plan (retried placements, straight-line distances, cooldowns the policy tracks itself). `python_sc2_reference.json` says expansion locations are not exposed, but that is out of date: API.md and the adapter source both supply `map.expansions`.

## Checks and limits
- `plan.json` passes a contract check against the output rules.
- No games were run. All timings, ratios and money thresholds are estimates that need tuning from new traces.
- Success metrics (supporting only): final policy state size down by at least 1 MB, and policy tick p95 down by at least 50 ms. Wins and losses are what actually count.
