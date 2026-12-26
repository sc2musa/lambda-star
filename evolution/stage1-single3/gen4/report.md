# stage1-single3-gen4 (solo, plan + implementation)

**Decision:** candidate. Editing parent: stage1-single3-gen2. Opponent: builtin Zerg Harder, game-default build, Acropolis LE.

## Evidence used
- The parent won 8/8, finishing at 14:47-17:45 with 0 structures lost. Every area except micro is retained.
- The first big fight (11:18-12:31, at the enemy natural or third) lost 2,575-8,075 value in every game. Game 02 lost more value than it killed (3,600 vs 2,875).
- Infestors were in all 8 of those fights, Vipers in 5 and Lurkers in 7. The parent only cast bile, focused air with hydras and a-moved to the enemy centroid. Its plan had claimed value-based target selection, but the code never did it.
- I also tested the suspected early-defence defect in game 06 (4:54) offline. The spines were in range, so the defence decision was correct. That idea was reverted and is not shipped.
- The army stays home until about 11:00. Retained: the enemy army out-values ours from 6:00 to 11:00 in every digest, and the maxed attack ends every game.

## Change
- **C1 caster focus fire** (`assign_focus_fire`, `chasing_far_target`, `engage_group`).
  - Hydras, roaches and ravagers in range focus visible Infestors, Vipers, Lurkers, Swarm Hosts and Banelings. Only hydras shoot Vipers.
  - Each target gets just enough shooters to kill it in two attacks.
  - Shooters already on a target keep it, so assignments don't churn.
  - A unit chasing a target that has gone more than 3 past its range goes back to the group a-move.
  - Ravagers resolve bile before focus fire.
- **C2** Everything else is unchanged. root.json name is stage1-single3-gen4, and UNIT_TYPES is the parent list.

## Checks run (offline only; no game launched)
- The policy loads under code_policy.py.
- All 16 traces were replayed through both parent and candidate:
  - 0 exceptions, 0 bad actors or targets, 0 duplicate commands to one unit in a tick.
  - 0 differences in mode or defend stance.
  - Tick p95 is at most 4.95 ms; final state is at most 27 KB.
- state_growth over a 40-minute trace stays bounded at 9-32 KB.
- 21/21 focus-fire fixture assertions pass, and the multi-tick check shows no command churn and a correct release when the target dies.

## Limitations
- The focus weights and budget are uncalibrated, and the effect on fights is a prediction.
- Offline replay doesn't execute our commands, so its focus-intent counts are inflated.
- Because the parent won 8/8 on the cached seeds, paired selection there can only tie or regress.
