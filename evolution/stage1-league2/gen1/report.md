# solo_agent: stage1-league2-gen1 (parent initial)

**Decision:** plan + candidate.

## Strategy (plan.json)
The opening is hatch first: Overlord at 9 supply, natural at 13 drones, then Pool and Gas. Roach Warren goes down at about 2:40, followed by two Queens per base and creep.

- **Army composition:** Roach/Ravager first, then Roach/Hydra/Ravager after Lair.
- **Upgrades:** two Evolution Chambers, missile and carapace up to +3, plus Glial, Grooved Spines, Muscular Augments and Overlord speed.
- **Bases:** 3 bases by about 3:30 and 4-5 by 7:00, up to 76 drones.
- **Army size:** an army floor keeps the army a minimum size. It grows with game time scaled by our economy, rises with the remembered enemy army (weighted by map half), and has an emergency override.
- **Defense:** a Spine at the natural as insurance, and more on the rush flag. Home fights use a hold rule: engage only when inside the main or at ≥0.8× the threat's strength. Otherwise the army holds and gathers, so units are not fed in piecemeal.
- **Attack:** triggered by strength against an estimate that includes a time-based prior, so it does not wait for perfect information. Retreat thresholds are explicit, reinforcements join in batches, and remaining bases are hunted with two groups.
- **Abilities:** Ravager Bile, Queen inject/transfuse/creep, and an Overseer.

The plan has 12 changes (C01-C12) and 4 ranked priorities. P1, the early collapse, is the selected one. feedback_response is [] because no postmortem was supplied.

## Verification (offline only; no SC2 game was run)
- **Loader:** the supplied code_policy loader accepts policy.py and root.json.
- **Fixtures:** all 28 behaviour assertions pass. They cover the opening, natural placement, extractor targeting, the rush response, the attack, retreat, hold and engage modes, Bile cooldown, inject lock, transfuse, the supply cap, builder reservation, Lair-morph safety, hunting, reinforcement batches and state pruning.
- **Replay audit:** all 8 parent traces produce zero adapter-rule problems. Ticks take 2.6 ms on average at most (worst 10.9 ms) and final state is ≤18.5 KB, compared with the parent's 85-390 ms p95 and 2.9-5.8 MB.
- **State growth:** `state_growth.py` shows state bounded by live units (peak 33 KB).
- **Synthetic simulator:** all four scenarios end with the enemy's structures destroyed:

  | Scenario | Destroyed at |
  |---|---|
  | macro | 727 s |
  | early_lings | 855 s |
  | timing | 833 s |
  | late | 2000 s |

  The timing run exposed drones stuck on a depleted mineral field. I fixed it with `reassign_orphaned_gatherers` and re-ran every check afterwards.

## Limitations
- None of this has been tested in a live game.
- The interface has no creep, cooldown or pathing queries. The fallbacks are fixed tumor offsets with failure tracking, time-based cooldowns and the adapter's placement search.
- Lurkers and Brood Lords are deferred.
- Minerals pile up unspent once the army is maxed at 200 supply.
