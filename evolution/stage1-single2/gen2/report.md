# stage1-single2-gen2 — solo plan and implementation

**Decision:** candidate. plan.json, policy.py, root.json and proposal.json are in OUTPUT.

## What the evidence showed
- **Code base.** The round-1 solo candidate (stage1-single2-gen1) went 4W/4L/0TL against the parent's 2W/4L/2TL on the same seeds. The parent was kept only because seed 5 regressed. Its macro and attack doctrine wins at 16–30 min once the economy exists, so this round edits that code. The parent's metadata and micro rules are already part of it.
- **Supply bug (every game).** The start is 8 Drones at 8/12 supply. The old supply rule waited for `used >= 13`, so supply sat at 12/12 from 0:22 to 2:20. That is 143–189 s blocked by 5:00, against 0–21 s for the parent.
- **Economy freeze in the losses.** The army floor outranked Drones, so Drones stayed at 12–19 until 10:00. In seed 6 the floor also starved the Roach Warren, which was never built.
- **Dropped commands (newly found).** Zero-cost commands went through `can_pay`. In 41–72 ticks per game the ledger was negative and every unit command was dropped, some of those ticks with enemies visible.

## What changed (R0–R12)
- **Supply.** The Overlord lead now works from the 12-cap start, with a larger mid-game lead.
- **Drones.** A minimum Drone curve is kept under any army floor unless a base fight is being lost.
- **Critical purchases.** The Pool, Warren, first two Queens, Overlords and threat Spines spend at a critical level, ahead of the army floor.
- **Early-threat inference.** It now uses the enemy natural's start time. Aggressive builds started it at 2:20–2:29, macro builds at 1:37–1:50. The response is an earlier Roach floor plus Spines after the first Queen.
- **Gas.** Drones per Extractor follow the gas bank, and no new Extractor is taken while 350+ gas is banked.
- **Detection.** Overseers follow the fight and move onto known Lurkers.
- **Launches.** Non-maxed launches need 36 workers.
- **Gather-point contact.** The army fights as a group at the gather point, or falls back together if outmatched.
- **Zero-cost commands.** They now always issue.

## Verification (offline only)
- The supplied loader accepts the bundle. A static scan found no undefined names.
- **Simulator.** I built a closed-loop economic model (no combat) on the real start observation.
  - It reproduces the old 12/12 stall.
  - The new opener gives Hatchery 1:03, Pool 1:30, gas 1:33, 39 Drones at 5:00 and about 9 s blocked.
  - In the roach-rush scenario, at 5:00 there are 7 Roach, 3 Queens, 2 Spines and 26 Drones.
- 11 of 11 targeted behaviour checks pass.
- All 16 recorded traces replay with 0 exceptions and 0 emulated adapter rejections, p95 at most 7.3 ms and final state at most 28 KB.
- `state_growth.py` shows no state that keeps growing.

## Not verified
- No live games were run.
- The simulator has no combat, so it says nothing about whether fights are won.
- The thresholds are calibration values drawn from 8 seeds.
