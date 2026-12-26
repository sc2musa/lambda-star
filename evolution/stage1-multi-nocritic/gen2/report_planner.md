# Planner response: stage1-multi-nocritic-gen2 (parent initial)

Decision: **plan**. The machine-readable plan is in `plan.json`.

## What the evidence shows
- **Parent (initial): 2 wins, 4 losses, 2 time limits.** Its opening and economy work: it reaches 190 supply by 12-14 minutes in 6 of 8 games. Both wins came from holding the AI's attack at home and then counter-attacking.
- **Previous candidate (stage1-multi-nocritic-gen1): 8 losses, 4 paired regressions.**
  - Its early-threat latch fired on any Roach Warren seen before 4:30. That includes standard games (seeds 2 and 4).
  - The latch held drones at about 20 until 8:00-8:50.
  - Its launch at army supply 50 threw roach-only armies of 21-27 into Hydra/Infestor defenses.
- **A timing read cleanly separates all-ins from standard play.** At about 3:00 the scout sees the enemy natural:
  - All-in seeds (5, 6, 7): the natural started at 2:22-2:29, and against Roach all-ins the Warren is already finished.
  - Standard seeds: the natural is already finished and the Warren is about 10% built.
- **Proximity agrees.** Enemy army supply near our bases before 6:30 peaked at 0.5 in all 10 standard traces, versus 8.5-27 in the all-ins.
- **Long-game leaks in the parent:**
  - About 95 Overlords lost per long game, 90-97 of them on scouting duty in the enemy half. The supply cap drops below supply used (for example 164 cap vs 199 used).
  - Upgrades lag the AI: 7 vs 8-11 at 15:00.
  - The army is ordered to move, not attack, while assembling or regrouping (policy.py:2815-2817, 2833).
  - Banks of 8-28k minerals sit idle while bases mine out.

## Plan, by change
- **Kept from the parent:** opening, worker and gas targets, third-base gate, army composition, launch gate and retreat rules (C09).
- **C02 – all-in read:** a timing-based read with two tiers:
  - Tier B: 2 Spines, 3-4 Queens, 8+ Roaches, drones held at 16-22, no Lair.
  - Tier A: 1 Spine and 6 Roaches.
  - Tier B releases when the attack is repelled, at 6:30 if nothing comes, or at 7:30 at the latest. It can re-arm once, then drones rebound.
- **C03 – scouting:** dedicated Zergling scouts read the enemy natural and sweep expansions. Overlords stay out of the enemy half after 4:00. A blocked scout task may spawn only one alternate.
- **C04 – upgrades:** two Evolution Chambers at about 5:30-7:00, the parent's research gates removed, Hive at about 12:00.
- **C05 – combat:** the army shoots back while assembling or regrouping (16 leash). Infestors move up the target list, and spacing widens when Infestors are seen.
- **C06 – counter-attack:** after a won home defense, launch a counter-attack. Avoid attacking heavily fortified enemy bases.
- **C07 – bank spending:** spend the late bank on replacement bases (up to 5 mining) and static defense.
- **C08 – state pruning:** port the candidate's state pruning (about 25x smaller state, about 8x faster ticks).
- **C10 – deferred:** Lurker, Brood Lord and Viper transitions, and a larger raid squad.

## Notes
- `feedback_response` is empty: this is a no-Critic ablation, so there is no postmortem file. There are also no prior-review issues.
- **Calibration values** (marked in the plan):
  - Read thresholds: natural start 125 s, Warren start 150 s.
  - Proximity: 6 enemy army supply.
  - Counter-attack: 1500 value killed at a 1.5x ratio.
  - Bank: 800 and 2000 minerals.
- **Interface gaps** (fallbacks in the plan): no build-time data, no buff ID table, no enemy upgrade levels, no creep map, no kill attribution.
- All outcome predictions are untested forecasts; no games were run in this call.
