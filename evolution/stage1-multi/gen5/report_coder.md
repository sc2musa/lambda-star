# coding_agent — stage1-multi-gen5

Decision: **candidate**

I started from the parent stage1-multi-gen1. The tempo doctrine is unchanged, and the parent's CR-1/2/4/8/9 fixes are kept. I implemented plan changes K1-K9:

- **K1/K2:** I ported gen4's HIGH-threat ledger and post-hold counter window. The ported functions are AST-identical to gen4. The ledger covers the Drone floor of 18/22, soft clear, gas pull, Extractor cancel and the hold rescout. The counter window uses enemy_army_memory.
- **K3:** The first launch now aims at an enemy Hatchery under construction. An Overlord also checks the enemy third base.
- **K4:** Pressure and base safety now come only from meaningful threats (weight ≥ 2 and defenders not favourable) or from damage taken. A single scout no longer caps Drones.
- **K5:** No AD11 branch. The Pit/Hive waits until 11:00 with 60 workers and 80 army supply, or until the enemy reaches Hive tech. The Cavern needs 80 army supply.
- **K6:** Late gas rises to 7-8 Extractors, depleted geysers are replaced, and the worker target is 72.
- **K7:** After 15:00 there is a memory-gated base_strike with aborts, and a 180 s watchdog forces a launch.
- **K8:** Launch inputs, launch outcomes and milestones are recorded for the Critic.
- **K9:** Identity, retained fixes, explicit non-ports and state hygiene.

## Checks (offline only; no live SC2)
- The loader loads both files. Bundle sha256 f5e9e944….
- I replayed 16 saved traces with 0 exceptions and 0 invalid intents. Paired p95 timing is within 6% of the parent.
- Probes for each change K1-K8 and 14/14 synthetic tests pass. Details and numbers are in proposal.json and static_validation.json.
- Hygiene invariants hold, and state_growth.py on two long matches shows no runaway key.

## Limitations
- Replays are open loop, so engine acceptance and game results are unverified.
- The K4 thresholds are not calibrated.
- A base_strike abort with zero losses can cycle back into a relaunch.
