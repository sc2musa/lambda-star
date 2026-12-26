# scratch1-run2-gen3 (solo: plan + implementation)

Decision: plan written and implemented as a candidate (`plan.json`, `policy.py`, `root.json`, `proposal.json`).

## What the evidence showed
- The parent `scratch1-run2-gen2` won 17 of 24 games, including all 15 from Medium to VeryHard. All six losses were against CheatVision (05), CheatMoney (14, 22) and CheatInsane (07, 15, 23).
- **Game 23:** after an early bane flood the economy was stuck on 11–13 drones with 20 idle larvae for over three minutes. Fixed mineral reserves for a Queen and a Hatchery left the larva budget negative, so no drone was ever trained.
- **All games:** drones returning with gas were re-ordered every tick and froze. This happened up to 1,675 times per game.
- **Games 14 and 22:** the army fought a lurker/infestor/roach/hydra army of equal or greater power in the open at the forward rally. It died within about 15 seconds, then reinforcements trickled in after it. 400–700 gas sat unspent and the Hydralisk Den started at about 7:50.
- **Game 05:** early roaches were not answered, and the policy threw 25 lings at them.
- **Game 06** was won, but took until 33:54. An enemy Extractor 8.5 cells from an expansion site was never seen, because a site counted as visited once the army's centre came within 10 cells.

## What changed (plan C1–C9)
Retained from the parent: the opening, floor table, expansion and gas schedule, the forced 6:00 wave and the upgrade path.

| ID | Area | Change |
|---|---|---|
| C1 | Economy | A recovery leaf runs first in the macro steps and makes drones whenever drones drop below 16; reserves are suppressed meanwhile. Time-based tech and expansion triggers now also need a minimum drone count. |
| C2 | Workers | Drones returning cargo are never re-tasked. |
| C3 | Scouting | An early Roach Warren or early roaches trigger the Warren, 1–2 natural spines and a third queen. |
| C4 | Home defense | Hold at the threatened hatchery unless local power is clearly superior (1.25 on entry, 1.0 to switch to hold, 1.4 to leave it), with a 20-second linger afterwards. |
| C5 | Defense | Up to 4 forward spines when the enemy army we have seen is large. |
| C6 | Army and gas | Earlier Hydralisk Den with its cost reserved, a 50/50 roach/hydra mix, and floating gas spent on hydras and ravagers. |
| C7 | Detection | Two or three overseers placed at the army front; Corrosive Bile prioritizes burrowed lurkers. |
| C8 | Attack | Wave cohesion: lings wait for the main group. |
| C9 | End game | Hunt by unit proximity, add geyser points after an empty sweep, and spread overlords to every site when no anti-air was seen recently. |

## Verification (offline only; no game was launched)
- **Loader and replay:** the bundle loads with `code_policy.py`. I replayed all 48 recorded traces through the new policy: no exceptions, no invalid actors, targets or points, and no gather orders on returning drones. The worst tick was 19.7 ms and state stayed at or below 19.4 KB. `state_growth.py` on game 06 levels off at 17–18 KB.
- **Behaviour checks:** 33 of 33 pass. They are listed in `proposal.json` and `static_validation.json`.
- **Two defects found and fixed by these checks:**
  - The first hold assessment counted only enemies within 22 of our halls, so it rated game 14's losing fight as 3.6:1 in our favour.
  - The overlord net was gated on a permanent air flag, which game 06's dead Spire would have blocked.

## Risks and unverified behaviour
- Fight outcomes, spine placement and hold-point pathing are unverified until live games.
- The power table and the hold thresholds are uncalibrated.
- Roach-prepare spines will also be built in some easy games.
- Hold mode can concede buildings that stand more than 11 cells from the hold point.
