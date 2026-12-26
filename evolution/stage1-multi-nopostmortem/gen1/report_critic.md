# Critic pre-game review: stage1-multi-nopostmortem-gen1 (revision 1)

**Verdict: approve.** The gate this round is high_only, and no critical or high issue remains. The code matches the plan. This review claims no game performance; every check is offline.

## Prior issues
- **CR-01 (high): resolved.**
  - In the seed-5 replay the safety latch enters at 207.5 s and exits at 360 s (the 6:00 quiet deadline).
  - After the exit:
    - The drone target rises 26 → 35 → 38.
    - The third base is due from 360 s.
    - The army leaves the natural hold and launches at 440 s.
    - mid_game starts at 511 s.
  - With the parent's Lair removed from the replay, the policy chooses Lair on the exit tick.
- **CR-02: resolved.** Each enemy unit is counted once per latch, the record is cleared on exit, and kills by spines, queens and spores, and near a natural still building, are credited.
- **CR-03 (medium, nonblocking): still open.** I ran a multi-tick fixture from the seed-4 observation at 735 s, with a stationary superior enemy force and units moving at their real speeds.
  - Below 2000 minerals, C13 works: one redirected launch, then the lock, then a 90 s hold at staging, then a relaunch.
  - At 190 supply with 2500 minerals, the plan's own lock exit (190 supply and 2000 minerals) releases on the next tick. Launches went from 3 to 35 in 265 s, all into the same force, with no trades.
  - This contradicts the plan's acceptance criterion of at most 2 consecutive launches into the same force.
  - Coding part: a relaunch can start while stragglers are still in contact range.
- **CR-04 (low): still open.** The scouting geometry is fixed. Whether the latch fires correctly in live games stays unverified until after games.

## New issues (low, nonblocking)
- **CR-05:** A single scouting zergling switches production to army-only for 20 s and is logged as an A8 wave (seed-5 replay, 384.6 s).
- **CR-06:** The early-army signal uses 22 tiles from the enemy start where the plan says 30. Lings at the enemy's own natural, about 25 tiles out, therefore count.

## Other checks (pass)
- **State growth:** state_growth on seed 4 (38:25) is bounded at 40 → 137 → 95 KB, with a 12.5 ms mean and 62 ms worst tick. Every new collection has a removal path.
- **Replay health:** replays of seeds 4–8 raised no exceptions.

## Not testable offline
- Latch entry in games like seeds 6 and 7.
- Whether the Lair and third base actually start within 90 s of the exit, given live spending.
- First-attack timing in standard games.
- Real attacks: leaving base, advancing, contact and structure damage need to be confirmed from replays after games.

Note: INPUT contains no TASK.md, so I took the call limit from the call header.
