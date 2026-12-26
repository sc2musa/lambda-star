# Planner: stage1-multi-nopostmortem-gen3 (parent stage1-multi-nopostmortem-gen2)

**Decision: plan.** The parent won all 8 of its games against built-in Zerg Harder on Acropolis. These parts work and are kept: the opening, the standard-path economy (26–30 drones at 5:30, max supply at 12:00–13:30), the tech path, the army composition, unit control, scouting and the whole-force early defence.

## What fails (from the traces)
1. **The economy stalls in the early-Roach-Warren games (05/06), the closest wins.** These are the seeds the earlier candidate lost.
   - From 2:00 to 5:30 the safety latch queued 2 Drones against 12 Roaches, 3 Queens and 4 Spines. The spines were started from 3:10, and drones fell from 17 to 13.
   - After the latch exit, drones stayed at 13–19 until 8:30 with 16–40 idle larvae. The income went to the third-base reservation, Lair, Queens, Hydra Den and Ravagers instead.
   - The AI went from 19 to 50 workers and maxed first.
2. **The army's attack decisions underestimate the enemy.** The enemy-army estimate used for launches is 0.1–0.6× the replay value at every launch, because it decays while units are out of sight. The result was repeated contact-then-retreat cycles, and 9 fights before 12:00 that lost more than 1.3× what they killed.
3. **Won positions take too long to finish.** Small raids recall the whole maxed army, and the end-game trigger never fires: game 05 dragged from an enemy army of 250 at 24:00 to 30:37.

## Changes
- **C1:** reorder latch spending. Drones are protected up to 20 before 3:40. The Roach schedule is kept. 2 spines start at 3:45, a 3rd only on evidence, no 4th.
- **C2:** economic rebuild after the latch exit or a recovery. Every spare larva becomes a drone up to 34. The third base waits for 26 drones (or 7:00), Lair for 28 (or 7:30), and other tech until the rebuild ends. Only a visible attack wave switches production to army.
- **C3:** a projected enemy army for offensive decisions. It adds 250 value/min per assumed enemy base while the army is unseen, minus our kills, capped at 11000. It drives the ratio launch, a new timing launch at 170 supply, and the contact check. Production and defence keep the seen-based estimate.
- **C4:** home raids get a detachment of at least 1.5× the raid's strength instead of a full army recall (also fixes CR-07).
- **C5:** the army makes a last stand at the main instead of retreating behind it (CR-08).
- **C6:** overlords are protected while the expansion reservation is held (CR-10).
- **C7:** an end-game trigger when the enemy army collapses, two hunting squads, and an overlord sweep of every expansion.
- **C8:** a guard that keeps everything else as in the parent.

## Status and checks
- `feedback_response` is empty: this ablation has no postmortem.
- CR-07, CR-08 and CR-10 are handled by C4–C6. CR-09 was checked against the games and left as is (reason in `prior_review_followup`).
- Success criteria: `ready_drones_at_600` up by at least 2, and `ready_larvae_at_600` down by at least 2.
- Key predictions: latch games reach ≥30 drones at 7:00 and end by 24:00; at most 4 losing early fights across the 8 games; all 8 games still won.
- These are untested predictions. No game was run in this call.
