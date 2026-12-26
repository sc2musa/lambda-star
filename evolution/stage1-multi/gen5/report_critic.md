# Critic pre-game review: stage1-multi-gen5 (parent stage1-multi-gen1)

**Verdict: approve.** The candidate matches the plan, and there are no critical or high issues (gate: high_only). This review was done before any games, so it says nothing about how the candidate will perform.

## What I checked
- **Loader and identity:** The loader accepts it and the name is stage1-multi-gen5. The bundle hash is f5e9e944…, the same as Coding reported, and UNIT_TYPES matches the parent.
- **Code differences:** Compared function by function with the parent, 79 definitions were added, 42 changed and none removed. The K1/K2 code taken from gen4 is an exact copy. The parts the plan said not to port (C3 floor, AD11 early Pit, mineral filler) appear only in comments.
- **State keys:** Every state key the code reads is set up first, including the nested ones.
- **Replay of saved games:** I fed the observations from all 16 saved games through both the candidate and the parent, 32 runs in total. There were no crashes and no invalid commands. Tick times and state size are within a few percent of the parent.
- **Plan items:**
  - **K3, keep the parent's attack timing:** First attacks are identical to the parent's: 419–473 s, 40–53 supply. Scouting the enemy third base points to the right expansion.
  - **K4, scouts no longer slow Drone production:** Between 6:00 and 15:00, scout-caused Drone caps fell from 6–36 samples per game to 0–6. Real early attacks still trigger the alarm within one sample of the parent.
  - **K1/K2, early-aggression defense and counterattack:** Counterattacks start at 301–390 s in all early-aggression games, including seed 7, which the parent lost without countering.
  - **K5, tech timing:** No Infestation Pit before 11:00 unless an enemy Hive has been seen; in 07z1 one was seen at 673 s.
  - **K6, gas:** Gas demand reaches 8 late in the game.
  - **K7, late-game attacks:** Raids on far enemy bases and the 180 s attack watchdog only start after 15:00, as specified.
- **state_growth.py** on 02-zerg-4 found no new collection that keeps growing. The record of known enemy buildings does grow, but that comes from the parent, stays bounded by the enemy's building count, and is still used for choosing targets.

## Non-blocking issues (none of them block this round)
- **CR5-1 (medium, Planner):** A late-game raid on a far enemy base that retreats without losses counts as a success, so the "two failures → fall back" rule may never trigger. The army could then cycle between attacking and retreating against a maxed enemy. Seen in the replays at 02z4 (1234 s, 1497 s) and 07z1 (942 s). Unconfirmed, because a replay of saved games can't show what the army would actually have done.
- **CR5-2 (medium, Planner):** In late games under constant raids, the army keeps getting pulled home and the Drone target stays at 22 even with 50–68 Drones, so lost Drones are never replaced. This is in 57–60% of late samples in 01z4/02z4. The parent did the same, so it is not a regression.
- **CR5-3 (low, Planner):** The third-base scout stops at the first attack (419–473 s). The enemy third usually starts at 457–484 s, so the scout rarely finds it in time.
- **CR5-4 (low, Planner):** When choosing a target, an enemy Hatchery under construction now comes before a visible enemy army the bot could beat. This follows the plan's order, but nobody has tested whether it pays off.

## Prior issues
No issues were open. CR-1, CR-2, CR-4, CR-8 and CR-9 were resolved earlier; their fixes are unchanged in the candidate, and this review does not resolve them again.
