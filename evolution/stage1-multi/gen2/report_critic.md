# Critic pre-game review: stage1-multi-gen2 (parent stage1-multi-gen1)

**Verdict: approve.** Under the high_only gate, no critical or high issues remain. The candidate follows the plan (C1–C8). No game was played; this review uses offline replays of recorded parent games only.

## What was verified (offline)
- **Identity and loading:** the bundle sha256 matches static_validation. The name matches `request.candidate_id`. UNIT_TYPES and the root structure are unchanged.
- **State growth** (`state_growth.py` on the two longest games):
  - Seed 7: 37→153→133 KB, worst tick 28 ms.
  - Seed 8: 43→179→140 KB, worst tick 42 ms.
  - No key keeps growing, and every new collection has a removal path.
- **All 8 parent games replayed through the candidate:**
  - 0 exceptions.
  - In the 4 games checked (107k intents), the intents had 0 bad actors, 0 bad targets, 0 off-map points and 0 conflicting commands.
- **HIGH-threat ledger (R1/R2):** on seed 7 the candidate proposes Drones from 198 s while it has 11–14 Drones. The parent proposed none there. No 2nd Extractor is proposed below 20 Drones, and the soft clear fires at 334 s and again at 382 s.
- **Gas-blocked filler (R4):** on seed 8 after 15:00, the candidate proposes units on 2309 of 2316 gas-blocked, larva-rich ticks.
- **Earlier fixes:** the CR-1, CR-2 and CR-4 fixes are kept (the functions are byte-identical or only renamed).
- **The army still leaves home:** on 6 of 8 recorded games the candidate launches attacks (dominance at about 7:00–8:20, counter, max-supply and raid). Real departure, arrival and destroyed structures still have to be confirmed in actual games.

## Nonblocking issues (for Planner)
- **CR-5 (medium):** the post-defense counterattack now compares our army against the enemy's 180 s peak army estimate.
  - On seed 6 this blocks the 6:30 counter that won the parent's game: ratio 1.2 against 1.3 needed.
  - The decision is made once and never re-checked.
  - **Fix:** compare against the enemy army seen in the last 60 s (W60), or re-check the counter for 60 s after the clear.
- **CR-6 (medium):** army-parity mode stays on for 37% of seed 8, a game the parent won.
  - While it is on, Hive tech is held back behind a 600 mineral / 300 gas bank, expansions stop at 4 bases and dominance attacks are off.
  - **Risk:** slower game closing, possibly a time limit.
  - **Fix:** use a fresher enemy estimate for parity, and drop the bank requirement once the economy is established.
- **CR-7 (low):** with stale scouting, there is no attack path before the max-supply attack. This was not observed in the replays.

## Limits
Replays feed recorded parent observations to the candidate without executing its commands. Everything after the first divergence is diagnostic. Real game effects such as Drone counts and holding the natural are untested.
