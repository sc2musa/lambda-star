# scratch2-run1-gen4: solo plan and implementation

**Decision: candidate.** Files: `plan.json`, `policy.py`, `root.json`, `proposal.json`, `static_validation.json`.

## Strategy
- **Base.** The code base is the gen3 policy. That is the parent plus gen3's crisis anchor and gas-deadlock release; gen3 had 0 regressed pairs and won seed 20.
- **New timing defense.** It turns on only on a scouted signature:
  - **Roach timing:** the first enemy Roach is seen at 210-250 s after a Roach Warren sighting. This happens in parent losses 02, 05, 07, 14, 16 and 19.
  - **Early Banelings:** a Baneling is seen before 240 s (losses 08 and 22).
  - **Never in a win:** neither signature appears in any of the 10 parent wins or gen3's seed 20.
- **What the defense does:**
  - two early Evolution Chambers, with +1/+1 and Glial not deferred;
  - Hydra and Lurker Dens straight after the Lair, with a 40% lurker share;
  - a 58-drone cap and an anticipation army floor;
  - 4+2 spines from 6:30 and ready halls + 2 queens;
  - a hold stance at the spine line that engages only at ≥1.4x local power after a 3 s dwell;
  - drone evacuation from overrun halls;
  - no attack waves into a stronger enemy until the push is held.
- **Release.** The defense ends when a push of 40+ supply at our bases has been held, at 12:00 if no enemies are at our bases, or at 185 supply.
- **Evidence behind it.** The only pairs gen1 and gen2 ever converted (07, 14, 19) are roach-timing seeds, so the doctrine reuses those ideas but scopes them to the signature.

## Verification (offline only; no SC2 games were run)
- **Loader:** `code_policy` loads the policy, and the root name matches the frozen candidate ID.
- **Recorded wins replay exactly.** I ticked the policy over every recorded trace and compared its intents with the recorded ones. There are zero differences in all 10 parent wins and in gen3's seed-20 game, and the doctrine never activates in them.
- **Triggered losses.** The doctrine activates at 222-233 s in the six roach-timing seeds and at 203 s in the two baneling seeds. Play first diverges only after the trigger.
- **Untriggered losses** diverge only at gen3's own crisis or gas points.
- **Synthetic fixtures:** 38 multi-tick checks, 0 failed, covering trigger and release, de-duplication, research, spines, rally, hold stance, lurker arc, evacuation and the wave gate. The fixtures found a real bug: units oscillated at the leash edge, about 40 order changes per unit. I fixed it in `hold_fight`; after the fix each unit gets 1 order change.
- **State and speed:** state stays at 5-25 KB over the 40-minute game 08, and mean tick time is 0.5-2.0 ms.

## Limitations
- Whether the triggered seeds actually convert is untested. Replays only show behaviour, not the economic outcome.
- The signature windows are calibrated on these 24 seeds.
- Win preservation relies on engine determinism. Earlier rounds observed it, but the interface does not guarantee it.
