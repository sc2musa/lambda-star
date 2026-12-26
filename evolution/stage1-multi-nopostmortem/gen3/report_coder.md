# coding_agent: stage1-multi-nopostmortem-gen3 (candidate)

Built from parent stage1-multi-nopostmortem-gen2, covering plan changes C1–C8. The bundle loads with code_policy. All checks below are synthetic or open-loop replays; no SC2 game was run.

## What changed
- **C1 – Spending order during the latch.** The opening latch now protects drones up to 20 workers before 3:40 and 26 workers after that. Drones and roaches are made 1:1 once the roach schedule is met. Spines start at 3:45 or when an enemy move-out is seen, and there are at most 3.
- **C2 – Economic rebuild.** It starts when the latch ends or recovery begins. Larvae go to drones (up to 34) after a roach floor of 8 and one queen per base. The third base waits for 26 drones or 7:00, and the Lair for 28 drones or 7:30. An enemy wave pauses the rebuild; after a third wave it ends.
- **C3 – Projected enemy army.** Offensive decisions now use a projected enemy army instead of the last sighting. I added a 170-supply "timing" attack, a contact estimate when the army is near enemy bases, and launch logs.
  - The projection refunds a kill credit when the "killed" unit reappears (`reconcile_projection_kills`).
- **C4 – Detachments.** After 8:00, a raid worth less than 0.35× the main army is answered by a detachment (≥1.5× the raid's power, at least 4 units). The main army keeps its mode. A run-by that damages drones pulls nearby idle army units onto it.
- **C5 – Last stand.** When the threatened base is the main, or there is no anchor left behind it, defenders hold and fight at the main.
- **C6 – Overlords.** An overlord can be bought despite the expansion or army-floor reservation when supply_left ≤ 6 (≤ 8 with 3 or more bases) and no overlord is already pending.
- **C7 – End game.**
  - The end game is entered when the enemy collapses: the projection falls below 0.25× our power, plus either 2 enemy base kills or no big enemy army for 60 s after 15:00.
  - The army then splits into two hunting squads that merge again when a big enemy army appears.
  - Up to 6 overlords sweep expansions that have not been seen recently.
- **C8 – State cleanup.** New tag-keyed records (responders, squads, sweep) are pruned to living units. Kill credits expire after 120 s. Town-kill times are kept for 300 s.

## Bug fixed during checks
- **C4:** existing responders were not counted as already chosen, so each tick added 4 more (35 by 1567.9 s). That drained the main army and set off the old whole-army recall. After the fix, the 05 replay has detachments at 1565 and 1630 s, no defend ticks after 1500 s, and at most 8 responders.

## Check results
Every check in proposal.json passes except one plan target, C3, which is only partly met:

| Change | Result |
|---|---|
| C1 | Drone intents 120–225 s: 30/31 vs the parent's 2/2. First latch spine at 240/249.6 s; 3 and 2 spine placements. |
| C2 | Entered on the latch-exit tick in 05 and 06; the first spend is a drone. The wave pauses and the rebuild resumes. |
| C3 | Projection ≥ 2× the estimate at only 3 of 9 ticks. Launch kinds are correct: 165 → none, 175 → timing, 186 → max. In the movement test the army moves away from staging (28 → 59). |
| C4 | CR-07: 20 units attack the lings on the first tick. |
| C5 | Last stand holds in both fixtures, with no retreat moves for engaged units. |
| C6 | Candidate funds the overlord where the parent refused. The 02 traces show no refusals. |
| C7 | End game within 15 s of the collapse condition. Squad objectives are 85–109 apart. Sweep targets only sites not seen for 120 s or more. |
| C8 | Standard games produce exactly the parent's intents before 4:00. 12 full replays run without exceptions (worst tick 53 ms). state_growth is bounded. |

## Unresolved, for Planner and Critic
- **C3 target only partly met.** Ratio attacks still fire at 00 602/655 s and 06 811 s. At those ticks we saw at least 0.7× the projected army, and the plan's rule resets the projection to what is visible. I implemented the rule as written and did not change it.
- **The kill estimate is inflated (inherited from the parent).** Units leaving vision near our army are counted as killed. In 00 it credited 16,000 value by 660 s, while the engine shows about 100–175 enemy value killed by 7:00–8:30. This lowers the confirmed estimate the parent uses for production, defence and attacks. Only the new projection corrects for it.
- **Third-base gate counts eggs.** The 26-drone check includes drones still in eggs, as the parent's drone_count does.
- No live game has been run yet.
