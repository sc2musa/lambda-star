# Planner — stage1-multi-nopostmortem-gen2 (parent stage1-multi-nopostmortem-gen1)

Decision: **plan**. No postmortem was supplied (no_postmortem ablation), so `feedback_response` is `[]`. The evidence comes directly from the 8 parent traces and replays.

## What the evidence shows
- The parent went 6 Victory and 2 Defeat. Both losses (05, 06) came from the AI's early Roach Warren (1:58-2:00) followed by a ~5:00 wave of about 17 Zerglings and 9 Roaches.
- The army was not too small: at 5:00 we had 10 Roaches, 8 Zerglings and 2 spines. The defence execution failed. `defend_orders` declares "hopeless" from `group_ratio`, which only counts the 4 home Zerglings plus static defence. In game 04 at 245 s that ratio was 0.08 while the full-force ratio was 0.92.
  - Game 06: the army walked to the main and the natural died (750 lost vs 75 killed).
  - Game 05: the army flip-flopped between fallback moves and attacks and fought split (2525 lost vs 575 killed).
- During the latch, drones were frozen at 15 from 2:00 to 5:00. In game 05 the latch exited on the same tick the wave arrived, then built three extractors during the collapse. In game 06 the army-only rule plus weak counter attacks kept drones at 12-16 until 10:00.
- Game 03: the third base was due at 5:40 but only placed at 10:20. Protected army-floor spending always used the minerals first.

## Plan
The parent's working parts are kept: opening, tech path, army composition, attack system and late game. The changes:
- **C1** Defend using the whole force as one group, with a 5 s hysteresis so it cannot flip-flop. This replaces the group_ratio "hopeless" check.
- **C2** Hold at a defence point beside the base's spines and Queens. Move there early when an enemy army approaches. Limit chasing. Place spines facing where the enemy actually came from.
- **C3** During the latch, keep drones growing (20 before the warren, cap 24) behind a protected roach schedule (4/8/11 by 3:50/4:30/5:00). Build 3 Queens and 2-4 spines.
- **C4** Do not leave the latch while a wave is present (hard deadline 7:30). Hold back extractors after the exit while home is under pressure.
- **C5** Recovery mode after economic damage: drones get priority while home is quiet. Also a stricter army-only trigger (prior note CR-05).
- **C6** Counter attacks only after real kills (>= 200 value) and with >= 16 supply.
- **C7** A due third or fourth base reserves its 300 minerals ahead of army-floor spending while home is quiet.
- **C8** Fix the drone scout's milestone spam and widen the early-army radius to 30 (prior note CR-06).
- **C9** Candidate identity and new trace markers.

## Checks for Critic
- Early-warren games: >= 20 drones at 5:00, no move-to-main orders while the natural spines are alive, first defensive trade >= 0.8.
- The latch never exits while a wave is present.
- Third base by 6:00 in >= 4 standard games.
- At least 7 of 8 wins.
- First-attack timing within +60 s of the parent.
- Paired success metrics: `ready_drones_at_300` (+1) and `ready_drones_at_600` (+3).

Several thresholds still need calibration: the full-force ratio cut-offs 0.5/0.35, the roach schedule and the 3rd/4th spine triggers. Nothing here was tested in a game; all checks above are predictions.
