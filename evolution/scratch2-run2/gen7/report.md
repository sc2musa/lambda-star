# scratch2-run2-gen7 (solo, from gen4)

**Decision:** candidate. The plan (`plan.json`) and the implementation (`policy.py`, `root.json`) match.

## Strategy
- **C1, pool-first opening:** 13 overlord, 16 pool, 17 natural, gas, then a queen and 4 lings when the pool finishes, a third overlord, 19 drones and a queen at the natural. Overlords are ordered before supply runs out.
- **C2, observable opening read:** the bot only prepares for a rush when it sees a real signal before a set time:
  - roaches before 200 s, or a Roach Warren whose estimated start is before 140 s;
  - a ling flood (5 before 195 s, 8 before 235 s, or 4 in our half before 240 s);
  - a Baneling Nest or Banelings;
  - an enemy army in our half before 330 s.

  If no own unit reached the enemy main by 225 s, it prepares anyway (the parent's behaviour). The parent's rush flag went off in all 24 of its games and stalled drones even in games where the enemy played a macro build.
- **C3, economy first after a macro read:** a Hatchery still being built only counts toward supply in its last 25% of construction. Emergency defense builds a due Overlord before it spends on units.
- **C4:** the candidate's name is updated in `root.json` and the policy docstring.
- **Kept from the parent:** fortress, queens, composition, waves, micro, abilities and the end-game base hunt.

## Checks (offline only, no SC2 games)
- **Loader and behaviour tests:** the policy loads with `code_policy`, and all 39 behaviour assertions pass.
- **Replay of the 48 evidence games to 420 s:**
  - every game is read as its known build;
  - no emergency spending in the 14 macro-read games;
  - ticks average about 0.5 ms (worst 11 ms).
- **State growth on two 35-minute games:** state stays at or under 24 KB and does not grow with game time.
- **Simulator:** this is a rough model I wrote, not SC2. It gives the first Zergling at 150 s, the first Queen at 153 s and 40 drones at 300 s, against 25 for the parent in the same simulator.

## Risks
- **Roach-rush games:** the simulator has us about 3–8 drones behind the parent at 4:30–6:00.
- **Late timing after a macro read:** a timing attack that comes after a macro read is only covered by the parent's pressure rules.
- **More overlords:** the new supply rule builds a few more early overlords than the parent.
