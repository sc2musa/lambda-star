# crossrace-run2-gen4 (solo agent, editing parent crossrace-run2-gen2)

**Decision:** candidate. The plan is in `plan.json`, the code in `policy.py` and `root.json`, and the handoff in `proposal.json`.

## What the evidence showed
- **Our first attack into the AI never won.** In 6 of the 40 recorded games the first big fight was our own launch into an AI that had not attacked yet (03-2, 07-2, 10-2, 15-2, 00-3, 10-3). Result: 0 wins, 2 time limits, 4 defeats.
  - In 10-2 and 15-2 the trigger was the parent's "maxed" rule at 630 s. We were at 199/200 supply with 1250–3300 minerals banked, and lost about 3:1 at the AI's natural.
- **Every parent win against Terran/Protoss went the other way.** The AI's wave hit our side first (7:40–9:58), we won that fight, then won the counterattack.
- **Harassed openings stalled the economy.** In 01-2 and 02-2 we had about 31 Drones at 6:00, with 300–485 gas banked but only 10–270 minerals.
  - In 02-2, Banshee harass froze the drone target. That minute the policy queued 0 Drones and 3 Roaches, which cannot shoot Banshees.

## Changes
- **Z4-C1: hold for the wave.** Against Terran/Protoss (or a race not yet seen), the army makes no planned launch until the AI's first big wave is beaten at home. The hold ends at 13:00 at the latest.
  - During the hold, only that beaten wave earns a counterattack; a small raid does not.
  - The wave size is now the larger of the parent's visible threat peak and the enemy force seen near our bases during the defence. The parent's measure missed the wave beaten in 05-2.
- **Z4-C2: front spines.** Four spines at the front base while a maxed army holds with at least 400 minerals.
- **Z4-C3: thinner gas when behind.** Before 10:00 with fewer than 40 Drones, gas workers are pulled from 200 banked gas instead of 400.
- **Z4-C4: air-only harass.** It no longer freezes Drone production, and emergency larvae become Hydralisks only.
- **Z4-C5: identity and state.** Name updated; the only new state is a few single values, no new collections.
- Everything else is the parent's code, unchanged.

## Checks (offline only; no SC2 game was launched)
- **Loader:** passes.
- **Shadow replays:** all 40 recorded traces ran through the full tree with 0 exceptions. Worst tick was 45 ms (the parent took 38 ms on the same trace); sampled state stayed at or below 48 KB.
- **Launch timing on replays:**
  - The parent's 630 s launches are held in the launch-first games.
  - Games where the AI attacked first are unchanged (12-2 identical through 700 s).
  - 05-2 now counterattacks at 588 s, earlier than the parent's 630 s.
- **Assertions:** 26 of 26 targeted checks pass.
- **State growth:** over the 40-minute game 00-2, state stays bounded at 42 KB or less and no key grows with time.

## Risks and limits
- If the AI waits past 13:00, our first attack comes later into a still-maxed AI, with a risk of more time limits.
- The constants are calibration values: 780 s hold, 4 spines, gas band [200,100], 0.8 air share.
- Late-game attrition against a maxed AI (plan priority P3) is deferred.
- No Critic postmortem was supplied, so `feedback_response` is an empty list.
