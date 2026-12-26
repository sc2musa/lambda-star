# stage2-run1-gen1 — solo plan + candidate

**Decision:** plan + `candidate`. Parent: `stage1-league1-gen5`. Opponent: built-in Zerg CheatInsane on AcropolisLE.

## Why change
- The parent went 1-7 against this opponent. In seeds 1 and 3 its army never attacked (`counts.attacks=0`). Elsewhere it first attacked at 410-530 s, into an AI army of 3,100-6,250 value. The AI maxed out at 9:30-12:00 and wiped us at home.
- The AI's army is only 1,250-1,750 value at 4:30-5:30. The single win (seed 8) came from an early counterattack.
- The parent's opening was slow: pool at 2:02 in 8/8 games, 14-16 idle Zerglings, 215-527 gas unspent at 5:00, and seed 4 stuck at 18 drones until 7:00.

## Strategy (plan.json)
A two-base Roach/Ravager timing, then sustained pressure.
- **Opening:** natural at about 14 drones, pool right after it, Roach Warren when the pool finishes.
- **Economy:** 32 drones on 2-3 gases, then Roaches only.
- **Launch:** decided by our own supply and the clock (24 supply from 4:30, or 14 from 5:15), not by a remembered-enemy ratio.
- **Bad fights:** the army regroups at a forward rally and re-engages when reinforcements arrive, instead of walking home.
- **Tech:** Lair, then Glial and +1 missile; Ravagers at 1 per 4 Roaches; a third base from 6:00.
- **Stages:** build → timing → sustain, moving forward only. The sustain stage keeps the parent's macro, with lower attack thresholds and a push after 75 s of gathering.
- **Removed:** the mirror branch and the overlord-shooting code. The opponent sees the whole map, so denying it scouting does nothing.
- **Coverage:** all 10 planning areas are covered, with retain/change evidence for each. `feedback_response=[]` because there was no Critic postmortem.

## Implementation (policy.py, root.json)
- Changes T1-T8 are mapped to real functions in `proposal.json` (`implementation_map`).
- The parent's construction, worker, queen, scouting, focus-fire and pruning code is kept.
- The army centre now follows the densest group, so joining reinforcements no longer pull the front army back.

## Verification (offline only; no game launched)
- **Loader:** passes. Bundle `757c3d22…`; root name `stage2-run1-gen1`; no unresolved global names.
- **Recorded games:** all 8 replayed through the policy (19,999 ticks) with no exceptions. Mean tick 0.95-2.54 ms, worst 16 ms.
- **state_growth.py** on the 31-minute game: state 6-39 KB, and no key grows with time.
- **Closed-loop simulator, 31/31 checks pass.** This is a rough approximation of SC2, not a prediction of game results.
  - Passive enemy: pool at 93 s, Warren at 146 s, 30 drones at 240 s, launch at 304 s, enemy natural killed.
  - Strong defence: the army regroups, re-engages and fires Bile.
  - Zergling rush: the policy defends, the economy recovers, and it launches at 395 s.
  - 1,100 s run with 102 unit deaths: state stays bounded.
- **Unit checks:** 27/27 pass (stage, larva, launch, regroup, threat filter, structure plan and sustain launch rules).

## Open risks
The timing values are calibrations, not tuned on games. A failed timing may lose earlier than the parent did. There is no pathing query, so rally points are straight-line points.
