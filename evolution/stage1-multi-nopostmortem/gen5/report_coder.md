# coding_agent — stage1-multi-nopostmortem-gen5 (implement, rev 0)

Decision: **candidate**. Edited from the parent stage1-multi-nopostmortem-gen2; root.json is the parent tree renamed.

## What changed
- **C1:** Latch/defense code is byte-identical to the parent, and intents match the parent on every tick before the latch exit. CR-01 and CR-02 stay resolved.
- **C2:** Post-latch econ rebuild (`enter/update/exit_econ_rebuild`, `rebuild_ladder`). Order: Lair → natural reservation → up to 10 roaches → drones to 34 → queens to 3 (4 vs air). Ravager, extra army floor and threat spines are held back. The rebuild pauses on an army_only wave and ends on the 3rd pause, at 34 drones, after 180 s, or at 10:00.
- **C3:** The third base waits for 28 drones. Extractors: 1 below 22 drones, 2 below 32, 4 after that. Gas collection is capped at 2 extractors while banking gas.
- **C4:** Launch power ratio uses max(estimate, projection floor). Floor = 0.85 × prior(7:00–13:00) × town factor − 0.7 × kill credits. Credits are refundable and expire after 180 s. The floor is lifted after 2 townhall kills or in the end game.
- **C5:** Collapse/forced-sweep end game with a 20 s dwell. The enemy main is the first objective. Up to two 8-unit roach/hydra squads go to remote townhalls; new townhalls are assigned to squads; squads retreat when outmatched and dissolve below 4 members. Forced sweep hunts from 32:00. Overlords post over empty own-half bases.
- **C6:** New state is pruned (squads, credits, kill times), and new milestones/log events were added.

## Checks (offline only; no live SC2)
- Loader PASS. Suite part 1: 49/49. Suite part 2: 21/21.
- Open-loop replay of 8 traces: 0 exceptions, 0 invalid intents, state 124–154 KB.
- `state_growth.py` on match 05: no key keeps growing.
- Synthetic sim (05/06): 31/30 drones at 7:30 vs the parent's 20/20.

## Known risks
- The synthetic sim shows a 7.9 s supply block during the ladder.
- When minerals are low at the exit, the Lair can be 9–19 s late.
- The end game flickers between phases when the enemy army reappears.
- The projection floor may delay attacks against an opponent that is weak but unscouted.

The open-loop and simulator results are synthetic.
