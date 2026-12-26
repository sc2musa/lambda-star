# Critic pre-game review: stage1-multi-nopostmortem-gen3 (parent stage1-multi-nopostmortem-gen2)

**Verdict: approve** (review gate is high_only). I found no critical or high issue. Five non-blocking issues are recorded below. No game was played and no new game performance is claimed.

## What was checked
- **Code matches the plan.** C1–C8 are implemented as planned. The only change to root.json is its name. The candidate loads.
- **No crashes.** I ran the candidate open loop on all 8 gen2 traces and 7 gen1 traces: no exceptions and no stale-actor intents. The worst tick was 59 ms.
- **State size is bounded.** `state_growth` on the 30-minute game 05 stays flat at about 157–161 KB once the unit count levels off. Every new collection has a removal path.
- **C1/C2 (latch spending and economic rebuild).** The latch ladder steps are logged. The rebuild starts on the latch-exit tick in games 05 and 06 and ends at 34 drones. Standard games never enter either mode.
- **The army still leaves home and attacks.** In a movement fixture started at the max-supply launch in game 05 (981.8 s), 37 units march 108 → 55 tiles from the enemy start and engage at a contact ratio of 1.77. All 8 open-loop games launch and reach the end game with two squads.
  - Destroying enemy structures cannot be shown offline; it has to be confirmed in real games.
- **C4/C6/C7 (raid response, overlord protection, end game).** Raids get detachments of up to 8 responders without the main army switching to defend. The end game starts when the enemy army collapses. Overlords sweep unseen bases.
- **Earlier fixes kept.** The latch exit (CR-01) and attack-ledger (CR-02) fixes are unchanged.

## Issues (all non-blocking)
- **CR-11 (medium, Planner): the new last-stand rule pulls the defence to the main during fights at other bases.**
  - The trigger is any defender standing behind the main Hatchery, so freshly hatched units set it off.
  - This happened during the largest home fight of game 06 (8 ticks, threat 85–89 tiles away) and during game 06-zerg-1's natural fight.
  - In a movement fixture each occurrence lasts 1–4 ticks and delays the defence by about 1.8 s.
  - This rule came from the previous Critic's repair text for CR-08.
  - Fix: apply it only when the main itself is threatened, or when the fall-back chain has actually reached the main.
- **CR-12 (medium, Planner): the new projected enemy army is reset too often.** It falls back to the old seen-based estimate whenever 20 enemy units were seen in the last minute.
  - Ratio attacks still go into armies 2–4× larger than the replay shows. Examples: game 05 at 870 s (2596 vs about 5000), game 06 at 811 s (1722 vs about 7850), game 00 at 602 s (3094 vs 5725).
- **CR-13 (low, Planner): first attacks come later.**
  - Standard games: up to +170 s later than the parent.
  - Latch games: about +280 to +360 s later.
  - After games, check that the army actually leaves, advances and kills buildings.
- **CR-14 (low, Coding): responder selection ignores whether units can hit air.** Unburrowed Lurkers are counted as responders but are still steered by the lurker control code.
- **CR-15 (low, Planner): untested defence with fewer spines.** Two latch spines plus the parent's Roach schedule were never tested against a committed 5:00 push. gen1 lost these seeds to such a push. Apply MP2's falsifier after games.

CR-03 to CR-10 come from earlier candidates and are kept in `historical_notes` because they are not registered as open issues.
