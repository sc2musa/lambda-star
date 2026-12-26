# scratch1-run2-gen6 (solo; parent scratch1-run2-gen5)

**Decision:** I'm submitting a candidate (plan.json `decision=plan`, proposal.json `decision=candidate`). No SC2 game was run, so every game effect below is a prediction.

## What the parent's games show
- The parent won 24/24, including the three CheatInsane games, which lasted 25:09, 26:11 and 27:57.
- At cheat levels it fights the 9–21 min trades 2–3 upgrade levels behind. In game 07 it finished missile +1/+2/+3 at 10:43/13:04/17:53; the enemy finished them at 7:49/10:07/12:45.
- **Research is held back by "build mode".** Build mode is the rule that puts drones first while they trail the drone schedule. It lasted until 9–10 min in all 24 games, and in it research needs 100 spare minerals that larvae always spend first. So the Evolution Chamber was ready around 6:40, but missile +1 was first ordered at 6:00–9:50 (median about 7:35). Glial Reconstitution was delayed the same way.
- **The Hive starts late.** The Infestation Pit was ready around 10:00, but the Hive was ordered at 12:40–13:30 in games 06/07/13/15. The Hive did not reserve its cost, and the Lair kept training Queens or researching Overlord speed.
- **The opening supply block is left as is.** Every game is blocked 22–51 s at 12/12. That comes from the 8-worker start: the Overlord simply waits for 100 minerals. Moving it earlier would gain about 4 drone-seconds.

## Changes (everything else is kept from the parent)
- **C1 – research no longer waits for drones.** Metabolic Boost, Glial and missile/carapace +1 and +2 are exempt from the build-mode rule. When one of them can't be paid yet, it holds its cost, limited to one research per idle building per tick. Nothing is held while enemies are at our bases, an army is coming in, or we are under real pressure. Implemented in `research_upgrades` and `under_attack`.
- **C2 – second Evolution Chamber at 50 drones or 6:30**, and it is no longer postponed in build mode (parent: 56 drones or 7:30). Implemented in `structure_plan`.
- **C3 – the Hive starts when due.** From 10:00 with the Pit ready, the Hive holds 200/150 (except under attack). While it waits, the Lair trains no Queens and does not research Overlord speed. Implemented in `hive_due`, `hive_started`, `queen_halls`, `structure_plan` and `tech_construction`.

## Checks run
- **Loading:** the policy loads with `code_policy`, the root name matches the frozen candidate ID, and the unit-type list is unchanged from the parent.
- **Behaviour tests:** 11/11 pass. They run on real game situations from games 07 and 15 with resources or enemies changed (details in static_validation.json).
- **Trace replay:** I replayed all 24 recorded parent games through the candidate. This is open-loop: the candidate's orders are not executed, so it shows when each step first becomes allowed, not game results.
  - No exceptions, and tick time 95th percentile is at most 3.97 ms.
  - Glial, missile +1 and the Hive become allowed 90–180 s earlier than in the parent.
- **State growth** on the 28-minute game 23: total state 5–21 KB, growing only with our own unit count.

## What to watch in the next games
- **Success signs:** completed upgrades at 10:00 up by at least 1.5 on average; a Hive by about 11:00; drones at 10:00 down by no more than 3; still 24/24 wins.
- **Main risk:** the held research money delays drones or army by about 10–20 s in total between 5:30 and 8:30, and there will be 2–4 fewer Hydralisks around 8:00.
