# Critic re-review: stage1-multi-gen3 (revision 1)

**Verdict: approve.** No critical or high issue is open. The plan matches the code. This is a check before any games; it makes no claim about game results.

## Prior issues
- **CR-8 (high): resolved.** I wrote my own multi-tick fixture in which units move toward their ordered point (no teleporting). It starts from the 06-1 replay at 853.6 s.
  - **Frozen enemy:** 18 of 20 defenders reach within 6 tiles by tick 30. Each unit gets at most 5 orders and at most 1 move/attack switch. Before the repair, 0 of 20 arrived and units switched order 69 times.
  - **Enemy moves to another base:** the rally moves to the new base once. The group closes about 100 tiles at full speed and all 20 make contact.
  - **Enemy leaves and returns:** a new defense record is created and the army advances on the returning enemy.
  - **Congestion:** units keep advancing and none is called back to the rally.
  - **Moving enemy:** order counts match the parent.
  - **Cost of the gather:** the planned gather before engaging costs about 3.6 s compared with the parent.
- **CR-9 (low): resolved.** The natural is now due once the Pool is placed, which is the plan's BO5 trigger. In the 00-1 replay the natural build order comes at the same time as the parent's (108.6 s). In 06-1 the Drone leaves at 89.6 s; the parent left at 70.7 s. Live games still need to confirm the natural starts by 1:51.
- **CR-10 (low, Planner, retained):** the AD12 behind state still forces the gathered defense even against small threats, such as the weight-12 attack in the 06-1 fixture. It is nonblocking.
- **CR-1, CR-2, CR-4:** still resolved. The functions they depend on are unchanged from the parent.

## Other checks on the final policy
- **All 16 evidence traces replayed:**
  - No exceptions and no invalid intents.
  - No unit received two orders in the same tick.
  - Slowest tick: 47.8 ms.
  - The rally's base differed from the threatened base on 0–11 ticks per game, against up to 1226 before the fix.
- **`state_growth.py` on 05-2 (the 40-minute game):** total state peaks at 177 KB and ends at 108 KB. No new state collection keeps growing.

## Not yet assessed
Game results and how fights play out with real pathing and combat. My fixtures use straight-line movement.

I removed the temporary helpers (`tmp_snap.py`, `tmp_fix.py`, `tmp_all.py`, `tmp_nat.py`) from OUTPUT.
