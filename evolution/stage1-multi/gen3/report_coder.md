# Coding — stage1-multi-gen3 (repair, revision 1)

**Decision: candidate.** I repaired the reviewed draft (`input/candidate`) for the blocking issue CR-8 and the optional low-severity issue CR-9. `root.json` is unchanged. At function level, 4 functions changed, 5 were added, and none were removed. All other C1–C9 code is byte-identical to the reviewed draft.

## CR-8 (high): concentrated defense held the army at a stale rally
- **`reanchor_defense_rally`:** the rally is recomputed when `home_threat.base` changes, or when the nearest visible home enemy is more than 15 tiles from it. `since` is kept, so a base switch never extends the 15 s gather.
- **`release_defenders`:** after engagement, each defender is released when it is within 8 tiles of the rally, in contact, or within 20 tiles of the released group. Released units are never recalled. Each later arrival is judged on its own, so one cohort cannot block the others. Dead tags are pruned every tick, and the record is cleared when defend mode ends.
- **`concentrated_defense_actions`:** released units attack-move to the nearest enemy cluster (`engage_goal`). They keep one order and re-order only if the goal moves more than 4 tiles or the unit goes idle (`advance_on_threat`). Units that have not joined go to the current rally first.
- The pre-engagement gather and engage conditions (70% gathered, 15 s, enemy at the rally, structure attacked at ratio ≥ 0.8) are unchanged.

**Checks.** I replayed 06-1 up to 853.6 s and then ran a moving-unit fixture: own units move 1.125 tiles per tick toward their ordered point, with no teleporting. All 15 assertions pass:
- **(a) Frozen enemy 22–30 tiles away:** 18 of 20 defenders reach within 6 tiles by tick 33. Each unit gets at most 2 order changes before contact.
- **(b) Enemy moved to another base at tick 20:** the rally re-anchors, and 20 of 20 reach within 6 tiles 42 ticks after the move.
- **(c) Gather before engagement:** every order goes to the rally until engagement, which comes at tick 21 once 70% of the army has gathered.
- **Reinforcements:** they go to the rally, are released one by one, and reach the enemy.
- **Unit death:** the dead unit's tag is pruned on the next tick.
- **End of defense:** the record is cleared.
- **Congestion and stuck units:** no unit is recalled to the rally and orders are not spammed.

The same fixture on the unrepaired draft fails (0 of 20 reach; move/attack flips every 2 ticks).

## CR-9 (low, optional): natural departure
The natural now counts as due once the Pool is placed. Before the BO5 trigger the Drone leaves on the parent rule (minerals + income × travel ≥ 300) and nothing is reserved. From BO5 on, the C4 reservation applies.

In the replays the departure time is unchanged (89.6–96.1 s, against the parent's 71 s). The parent left earlier by counting the 200 minerals already set aside for the Pool, before the Pool was placed. Opening Drone production is unchanged. Whether the natural starts by 1:51 needs live games to show.

## CR-10 (planner-owned)
Not changed. AD12 still forces M11 in every defend episode, as plan C7 specifies.

## Verification on the final policy (sha 46cd2cab…)
- **Loader:** loads, 265 functions, name matches `request.json`. The static name and arity check is clean.
- **16-trace replay:** 0 exceptions, 0 invalid intents, 0 actors given two orders in one tick. Worst tick 56.2 ms. Ticks where the rally's base differed from the threatened base: 0–11 per game, against up to 1226 before the fix.
- **`state_growth.py`** on 05-2 and 07-1: state peaks at 177/183 KB and no new key keeps growing.

No live SC2 game was run. The fixtures use straight-line movement with no pathing or combat.
