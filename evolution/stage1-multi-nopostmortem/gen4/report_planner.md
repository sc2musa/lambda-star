# Planner — stage1-multi-nopostmortem-gen4 (parent stage1-multi-nopostmortem-gen2)

Decision: **plan** (see plan.json).

## What the evidence shows
- Both the parent (gen2) and the compared candidate (gen3) won 8/8 against built-in Zerg Harder on Acropolis. gen3 was not promoted only because every pair tied.
- gen3 fixed the parent's two closest games in real play (seeds 05/06: 30:37/26:50 became 16:45/11:56). Its latch ladder and economic rebuild reached 34 drones within 35–76 s in all 3 latch games, the collapse end game fired at 671–905 s, and it lost no structure in any game.
- Still failing in gen3 games:
  - **Projection too low (CR-12).** The mid-game projection still collapsed to the decaying estimate, about 0.45x the real AI army (median over 22 launches). As a result, 40–70 supply groups attacked the AI natural at parity and lost 1400–3050 value per fight (01 9:48; 02 8:11 and 10:40; 07 9:28).
  - **Supply blocks.** 05 at 340 s blocked for 19.6 s with no overlord pending. Seed 02 had 32.9 s of block in both versions.
  - **Review findings.** CR-11 (the last-stand anchor jumps to the main during fights elsewhere) and CR-14 (detachment responders ignore air/ground and include Lurkers).

## Plan
The parent's roach → ravager/hydra → lurker macro plan, opening, standard economy and composition stay. Changes:
- **C0:** port gen3's C1–C7 (latch ladder, rebuild, detachments, last stand, overlord protection, collapse end game with squads and overlord sweep).
- **C1:** fix the projection. Drop the 20-unit reset. Add a game-time floor for 7:00–13:00, calibrated on the replays: 0.85 × the AI's median army value × a town factor, minus 0.7 × kills credited to us. Tested offline against the 22 logged launches, it blocks every losing or even ratio launch and keeps the ones that decided games.
- **C2:** new 12:30 "deadline" launch, so the army always attacks.
- **C3:** a due overlord takes minerals ahead of everything else, and every build mode uses the parent's lead formula.
- **C4 / C5:** fixes for CR-11 and CR-14.
- **C6:** retention guard: nothing else changes, no new unit types or abilities, new state stays bounded.

## Checks for the Critic
- Still 8/8 wins.
- At most 2 pre-12:00 fights where we lose ≥800 value and >1.3x the enemy's loss (gen3 had 4, the parent 9).
- 12 army units in the enemy half and a structure kill by about 13:00 in every game.
- Supply block ≤5 s by 10:00 in at least 7 of 8 games.
- Drones at 10:00 at least 2 above the parent.

Main risk: the army staying home longer. Falsifier: an army that has not launched by 12:30 below 185 supply.

## Notes
- No Critic postmortem exists in this ablation, so `feedback_response` is `[]`.
- CR-11 to CR-15 are handled in the changes and in `prior_review_followup`. CR-15 (the 2-spine latch hold) is still untested by a real push.
- The floor table and all thresholds are calibration values that need checking against games.
- Nothing here was run in a game. All checks were offline reads of the supplied traces and replays.
