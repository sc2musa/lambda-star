# Critic pre-game review: stage1-multi-nopostmortem-gen2 (parent stage1-multi-nopostmortem-gen1)

**Verdict: approve** (gate high_only). Plan alignment: **true**. I found no critical or high issue. Two medium and two low issues are recorded as nonblocking feedback. This review claims no game performance. Every replay below feeds the parent's recorded observations to the candidate, so the candidate's commands never change the world.

## What I checked
- **Loading and identity:** the loader and API validation pass. The candidate name matches `request.json`. The tree is unchanged apart from the name.
- **State growth and speed:** `state_growth.py` ran on two 40-minute games. Mean tick time was 8.6–10.3 ms (worst 30 ms), and state peaked at about 160 KB before falling. All new collections are pruned.
- **Intent legality:** replays of 03, 05, 06 and 01-adaptive produced 0 illegal intents.
- **Defence (C1/C2):** in the game 05 and 06 waves, the candidate holds at the natural with attack/fight orders only. There is no move-to-main and no alternating between move and attack.
- **Latch (C4):** exits are blocked while a wave is present. The 7:30 deadline still always ends the latch, so CR-01 stays resolved.
- **Army-only trigger (old CR-05):** in game 00 the parent switched to army-only 5 times on lone scouting Zerglings. The candidate never does.
- **Recovery mode (C5):** it never triggers falsely in the five standard wins.
- **Drone scout (old CR-06):** each scouting point fires once.

## Issues (all nonblocking)
- **CR-07 (medium, Planner): the army can ignore a raid it is counted against.** The recall decision counts idle army units up to 35 tiles away as defenders, but outside defend mode those units only fight enemies within 10. In a test with 8 Zerglings in the main mineral line, the candidate did not recall the army. The drones fled, one Queen fought, and no army unit was ordered there. The parent recalled.
  - Fix: counted defenders must engage, or the recall test should count only units that will engage.
- **CR-08 (medium, Planner): falling back to the main never turns into a fight.** Once the main is the threatened base, defenders and new units keep getting move orders to a point behind the main Hatchery while the enemy attacks it (game 05, 344–377 s).
  - Fix: add a last-stand hold_fight at the main.
- **CR-09 (low): first attack later than predicted.** In replays the first attack comes 96–159 s later than the parent's (00, 03, 07), beyond the plan's +60 s prediction (MP7). Track it after games.
- **CR-10 (low): possible supply blocks.** While the third-base reservation is held, overlords are protected only at supply_left ≤ 2, which could cause short supply blocks. Check `supply_blocked_seconds_at_600` after games.

## Prior issues
CR-01 and CR-02 are re-confirmed as resolved. CR-03 to CR-06 are not registered for this round, so they are kept in `historical_notes`; CR-05 and CR-06 are now addressed in code.

## Not assessed
Fight outcomes, the latch economy, the third base by 6:00 and the win rate need live games. After games, real attacks must be confirmed from replay records: leaving base, advancing, contact and enemy structures destroyed.
