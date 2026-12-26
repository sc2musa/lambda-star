# Critic pre-game review: stage1-multi-nopostmortem-gen4

**Verdict: approve.** The plan and the code agree, and there are no critical or high issues. The review gate for this round is high_only. This is an offline review, not a game result.

## What I checked
- **Code identity.** The candidate is the gen3 file plus plan changes C1–C6. Compared with gen3, no function is removed, 16 are added and 17 are changed. root.json uses the name from request.json. The constants match the plan.
- **Open loop on 4 traces** (02-z3, 05-z3, 06-z2, 01-z2): no exceptions, no intents from units we don't own, no unit targets that are neither ours nor visible. Every trace launched an attack:
  - ratio launches at 588–744 s
  - 06-z2: a deadline launch at 937 s, then max and lock_ratio launches
  - end game on enemy collapse at 724–1275 s
- **State growth on 05-z2 (30:36 game):**
  - mean tick 11.2 ms, worst 45.9 ms
  - state grows from 39 to 161 KB; keys tied to live units follow the unit count
  - milestones adds one key per distinct game event, as in gen3
  - new state (credits, supply hold) has a removal path
- **C3 supply hold:**
  - It runs in the latch, rebuild and normal modes, and it cannot fire at the 200-supply cap.
  - It always releases.
  - Queens, spines and roach floors wait during the hold. The home-wave exception and critical townhall replacement still spend.
- **C1 projection floor:** it feeds only launch ratios, the contact power estimate and the collapse test. It turns off in end game, after 2 townhall kills and after 13:00.
- **C4 last stand:** in open loop it fired only for threat_at_main.
- **C5 responders:** Lurkers are excluded, and an air raid with no anti-air nearby falls back to the full recall.
- **CR-01 and CR-02 stay resolved.** The latch exit and attack-ledger functions are identical to gen3 and the parent.

## Issues (none block)
- **CR-16 (medium, planner_agent).** Kill credits remove most of the projection floor exactly when mid-game launches are decided:
  - 05-z3 at 588 s: floor 1434 with 2500 credits; without credits it would be about 3180.
  - 02-z3: launches at 616 s and 706 s still happen.

  So small ratio launches before 11:00 can still happen. Check each launch's floor and credits against the replay army value, then cap the credit term or count only confirmed kills.
- **CR-17 (low, planner_agent).** The deadline needs at least 150 supply used and 60 army supply. In the 06-z2 open loop the first launch came at 937 s instead of 12:30.
- **CR-18 (low, planner_agent).** The supply hold now uses the parent's lead during the rebuild, which may slow gen3's 34-drone rebuild. Compare its time with gen3's 35–76 s in the games.

The earlier labels CR-03 to CR-15 are recorded in historical_notes and not closed. CR-15 (the 2-spine latch hold) has still not been tested by a real push. Whether the army actually leaves home and kills enemy structures can only be checked in the games.
