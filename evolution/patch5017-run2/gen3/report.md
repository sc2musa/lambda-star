# patch5017-run2-gen3 (solo_agent)

Decision: plan + candidate. Parent patch5017-run2-gen2 (16/20 wins vs CheatInsane Zerg) is retained except for five signal-bound changes.

- z3-C1 hard alert: an enemy Ravager or cocoon first seen before 326 s (seeds 1/36 at 276/306 s; the push came at 335-352 s) starts or upgrades the alert to "hard". It ends permanently at 420 s.
- z3-C2 hard hold: while the sticky need (benchmark of at least 45) is positive and we have 26+ Drones, every larva goes to army as Roach/Ravager. There is no research or tech after the Lair, and a Drone walking to an expansion is recalled. Gas is capped at 3 Extractors, supply margin is 14, and up to 3 Spines go down until 345 s.
- z3-C3 anchored core defence: an outnumbered main/natural fight (strength below 1.2x, released at 1.5x) is held 4 from the townhall beside the Spines and Queens, instead of 10-12 in front of them (seed 36).
- z3-C4 early wave: a Hydralisk or Den seen before 360 s sets an army floor of 40 by 420 s and starts the pre-wave at 400 s (seed 4: 7:04 wave vs 59 Drones / 36 army).
- z3-C5 identity.
- The seed 7 late stalemate is deferred (P4).

Checks run offline, with no game launched:
- The policy loads.
- All 40 recorded traces were replayed with no exceptions (worst tick 17 ms, final state at most 37 KB).
- state_growth on match 06 stays bounded.
- The assertion suite passes (seed 36 hold/anchor, seed 4 floor, seed 2 unchanged, abort_expansion_trip).

Limitation: the replays reuse the parent's own observations, so they test decisions, not how the new orders play out in a game.
