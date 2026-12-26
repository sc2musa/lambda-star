# Critic pre-game review: stage1-multi-gen4 (parent stage1-multi-gen1)

**Verdict: approve.** Gate: high_only. The plan and the code match. There are no critical or high issues; three nonblocking issues are recorded below. This is a pre-game check, not a performance postmortem. No games were launched.

## What I verified
- **Identity and loading.** The name matches `request.json`. The file hashes match Coding's static validation. `UNIT_TYPES` is unchanged. The candidate loads with the supplied loader.
- **Diff against the parent.** Every change maps to Planner items C1–C7. The gen3 parts the plan excludes are absent.
- **Open-loop replays of 14 recorded traces.** These feed recorded observations to the candidate; its commands are not executed. Results: 0 exceptions and 0 intents that would be rejected.
  - **C2 counter window.** Counters were requested and launched on the same tick:
    - seed 5: 301.1 s and 315.4 s, each with 16 supply
    - seed 6: 390 s
    - seed 7: 327.5 s, and 381.8 s on the trace where the parent lost, after a pause when the threat came back
    - The one-shot counter latch is gone.
  - **C3 dominance floor.** Seeds 1, 2, 3 and 8 wait at 419–477 s with 40–46 supply. Seed 4 still launches at 460 s with 53 supply. No dominance launch below 50 supply happens before 900 s.
  - **C1 HIGH ledger.** HIGH can only be set before 390 s, so the HIGH ledger and gas pull cannot switch back on late in the game.
- **State size.** `state_growth.py` on the 40:00 trace and the 35:48 trace: total state peaks at about 160–185 KB and then levels off or falls. No key keeps growing. Every new collection has a removal path.
- **Tick time.** p95 is 8.5–24 ms per tick; the slowest tick was 59 ms.
- **Prior fixes.** The CR-1, CR-2 and CR-4 fixes are unchanged from the parent. CR-8 and CR-9 concern gen3 code that was not ported.

## Issues (all nonblocking)
- **CR-11 (medium, Planner).** The AD11 rule starts the Infestation Pit early once any enemy Infestor or Viper has been seen. The Harder AI showed Infestors at 6:48–7:45, so in all 8 macro traces I replayed the Pit is due at 8:00 (480–517 s). The plan's T10 says the Pit/Hive path never competes with the 7:00–10:00 army, and MP5 expects the Pit at 10:00–11:00. Fix: either accept an 8:00 Pit and update T10/MP5, or narrow AD11 (for example, enemy Hive/Greater Spire, or at least 2 casters after 10:00).
- **CR-12 (low, Coding).** Once the counter window has requested a counter, it never reopens. If the 45 s request is not used (army stuck in defense, or supply drops below 16), no counter happens before 600 s. This was not seen in the replays. Fix: reopen the window when an unused request expires.
- **CR-13 (low, Planner).** Two calibrations are untested:
  - The counters now leave with exactly 16 supply; the parent's winning seed-5 counter had 18.
  - The 50-supply floor moves the first non-counter hit to about 520–777 s (dominance) or 710–753 s (max timing).
  
  Watch both in the next postmortem.

## For the next postmortem
- Counter departure, arrival and results in seeds 5, 6 and 7.
- Drones from 4:00 to 6:00 under HIGH.
- Time, supply and result of the first non-counter launch.
- Pit and Hive timing.
- Army supply at 9:00 and 10:00.
- Whether filler Zerglings appear only after 12:00.
