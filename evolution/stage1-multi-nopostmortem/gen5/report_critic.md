# Critic pre-game review: stage1-multi-nopostmortem-gen5 (parent stage1-multi-nopostmortem-gen2)

**Verdict: approve** (review gate: high_only). The plan and code match. No critical or high issues were found. CR-01 and CR-02 stay resolved.

This is an offline check, not a game postmortem. The open-loop runs replay the parent's recorded observations without executing the candidate's commands. Drone counts, launch results and fight results from them describe the parent's world, not candidate performance.

## What I checked
- **Loader and diff:** the candidate loads cleanly and root.json is the parent tree renamed. The latch and defence functions are unchanged; the only edits there are the call into the new rebuild on latch exit and a spine guard after the latch branch, which the plan's C3 asks for.
- **Open loop on 5 traces** (05/06/04-zerg-2, 01/05-zerg-4): no exceptions and no invalid intents. Ticks averaged 6.6–9.8 ms, worst 57 ms.
- **Latch seeds 05 and 06:**
  - The rebuild starts on the latch-exit tick.
  - The Lair is ordered 11.1 s and 7.5 s after the exit, and drones follow right after.
  - No third Hatchery or extra extractor is ordered while the ladder runs.
- **05-zerg-4 (latch exits before the AI wave):** the ladder paused 5 s after entry when the wave became visible, and army-only production took over.
- **C4 launch floor:** it blocks ratio launches between 7:00 and 13:00 unless the army is strong enough; one launch at 507 s passed the floor at ratio 1.34. In the latch seeds the first launch moved to about 13:00.
- **C5 end game:**
  - The army enters end game when the enemy collapses, and squads form with different targets.
  - Squads retreat and rejoin, and all of them dissolve when end game ends.
  - Newly seen enemy townhalls get assigned to a squad.
- **State growth:** `state_growth.py` on 06 shows no key growing with game time. Every new collection has a removal path.

## Issues (none block)
- **CR-03 (medium, planner):**
  - The plan pauses the rebuild ladder whenever the watch overlord sees the AI army sitting at the AI's own natural. That army is about 100 tiles from our bases.
  - In both latch seeds this cost about 35 s of the fixed 180 s window, and the 180 s clock keeps running during the pause.
  - Fix later: ignore sighting-only warnings unless that army is moving toward us, or stop the clock while paused.
- **CR-04 (low, coding):** after 32:00, the forced-sweep army can flip between hunt and advance every other tick, because the two switches use different distances. No supplied game lasted that long.
- **CR-05 (low, planner):** in 05, the end game started while the AI still had about 2750 army value and was rebuilding toward 5200. The exit fired 95 s later. It looks safe there, but it is unconfirmed.

## Things to check in the games
- MP3: at least 30 drones by 7:30 in latch seeds.
- MP6: at least 12 units in the enemy half by 13:30. This matters because the user's main concern is an army that stays at home.
- Whether the AI re-attacks between 6:00 and 8:30 while the rebuild runs, without being seen in time.
