# scratch2-run2-gen5 (solo, parent scratch2-run2-gen4)

Decision: **plan + candidate**. No live SC2 games were run; all checks are offline.

## Evidence-driven changes (everything else retained from gen4)
- **C1 Queen hold.** When the local defense is below 0.45× the ground threat (threat power ≥ 12), queens stop joining the fight. Queens inside 25 of it go to the shared retreat point, and defense queens are not re-trained. The hold releases at ≥ 0.65 after 8 s, or as soon as the ground threat is gone. Behind it: game 20 lost 7 queens for 1 ling, and game 16 lost 20 queens. Replayed over all 24 parent games, the ratio never fell below 0.56 in a defense the parent held before 15:00, and fell below 0.45 in every collapsing one.
- **C2 Luxury spending scales with drones.**
  - Forward spines: at most 2 below 28 drones, at most 3 below 34.
  - Second-hall spines: from 40 drones.
  - Defense queens: at most 1 below 34 drones.
  - Second evo time fallback: from 40 drones.
  - +1 carapace from 40 drones; +2/+3 from 50 drones or 150 supply.
  - Reason: the parent won 1 of 6 games after an early hit versus 14 of 18 normal games. In the damaged games it kept building spines, queens and upgrades on 25–39 drones.
- **C3 Ling flood.** Six or more enemy lings before 185 s (four before 150 s) aborts the opening. The emergency order becomes lings first, then the natural spine, then the Roach Warren (at ≥ 8 lings or 215 s). Game 15 met 16 lings with 4–5 of ours.
- **C4 Earlier +1/+1.**
  - First evo at ≥ 26 drones from 5:00, or at 5:30. It reserves its cost and cannot be deferred.
  - An idle evo starts +1 missile before construction spends the budget. The game 06 replay showed the evo idling about 70 s.
  - +1 carapace is exempt from the build-mode gate once drones are ≥ 40.
- **C5 Supply fix.** An odd ling/baneling count lowers the supply budget by 0.5. Game 15 queued 27 roach intents that could never be trained.
- **C6 Identity.**

## Verification
- The policy loads with code_policy.py.
- 45/45 assertion fixtures pass, built on recorded states from games 15, 20, 02 and 06.
- All 24 parent games replay through the full tree with no exception.
- state_growth on match 00: 1.5 ms mean and 12.3 ms worst per tick; state 18 KB at most, with every collection bounded.
- The replays found and fixed two draft issues:
  - Flood lings kept being trained after the Warren was ready.
  - The evo trigger at 32 drones was too late, and research started after construction.

## Limitations
- Replays are open loop: candidate intents do not change the recorded observations. Closed-loop timings (evo, +1 completion, drones at 8:00) are predictions.
- Hold thresholds and drone caps are calibrated on this evidence set only.
