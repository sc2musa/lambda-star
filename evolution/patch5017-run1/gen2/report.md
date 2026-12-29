# patch5017-run1-gen2 (solo, plan + implementation)

**Decision:** candidate. Edited from parent patch5017-run1-gen1, which went 15 wins, 4 losses and 1 time limit against CheatInsane Zerg on Acropolis 5.0.17.

## Finding
Each of the 4 losses (games 00, 09, 18, 19) came in a rush-branch game. In each one the army was spent in a defensive fight that the enemy force we had already seen made unwinnable:
- At the start of every lost fight, the enemy army remembered over the last 45 s was 1.36–1.86x our army. Won fights started at 1.33x or less.
- **Game 18, 344 s:** the "approach the threatened base?" check only counted enemies seen in the last 8 s. It ignored 13 Roaches + 5 Ravagers seen 20 s earlier, so the army walked to the third and died there.
- **Games 00 and 09:** the brace decision used only visible enemies. The army contested the third at 0.51–0.63 of the remembered force.
- **Game 00, 10:54:** the army staged at the in-line third against 1.5x remembered strength, because the parent's natural hold ends at 8:30.
- **Game 18, spines:** natural spines waited for Roaches to be scouted (325 s), which was too late for the 5:35 push.

## Changes (plan.json C1–C4)
- **C1:** two defensive checks now use the remembered enemy force, not just what is visible:
  - **Approach to an outlying base:** compares against all enemy army seen in the last 45 s.
  - **Brace:** before 15:00, brace when defenders are below 0.65x the force remembered near the threat; release at 0.85x. The parent's visible-threat rules stay. From 15:00, behaviour is the parent's.
- **C2:** an "outmatched" latch (enemy remembered over 45 s ≥ 1.45x our army; release below 1.15x; off from 15:00). While it is set, staging and Queen posts stay at the natural front.
- **C3:** in the rush branch, 2 natural spines start at 4:20 even if no Roach push has been spotted.
- **C4:** renamed to patch5017-run1-gen2 and updated the documentation.

Opening, economy, tech, army composition, attack timing and late game are unchanged from the parent.

## Verification (offline only, no games run)
- **Loader and unit tests:** the supplied loader accepts the policy, and 29/29 unit tests pass.
- **Full-tree replay:** every tick of all 20 recorded parent games (77,658 ticks) ran without exceptions. Tick time p95 ≤ 5.7 ms, max 13.1 ms; final state ≤ 39 KB.
- **State growth:** no growing key over the 40-minute game. The new state is two scalars and one counter.
- **Shadow comparison:** replaying the parent's recorded games, the new policy braces and stays at the natural at the decisive moments of games 18, 00 and 09.

## Limitations and risks
- Thresholds are calibrated on 20 games of one map and one opponent.
- In some won games (02, 07, 08, 17) the new rules would also brace or stage at the natural, so a third the parent held might be lost.
- A game-19-type army that is never seen before contact is not addressed.
- The time-limit game (12) and the AI's upgrade lead are deferred.
