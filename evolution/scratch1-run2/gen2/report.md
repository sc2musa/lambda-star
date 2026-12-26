# scratch1-run2-gen2 (solo, decision: candidate)

**Why the previous candidate failed.** scratch1-run2-gen1 voided its batch. It raised `Unit target requires a positive tag` at 5:54 and 6:12, because `own_units` contains tag-0 build/tumor placeholders. The creep Queen's `queen_home = 0` then resolved to such a placeholder, and Inject Larva was cast on tag 0. Before the crash it also starved itself: 13-15 drones from 1:00 to 4:00, Warren and Lair built on 14 drones by time triggers, and an army that never left home.

**Plan (plan.json).** Retain the roach/ravager/hydra macro design and change what failed:
- **C1 crash safety:** drop tag<=0 rows, bind injects to ready positive-tag halls, sanitize every intent.
- **C2 opening:** 9 overlord / 14 pool / 15 hatch / 16 gas / queens + 4 lings, with drone filler and no supply cap.
- **C3 economy:** drone-first larva rule, new army floor, drone-gated queens, costs from `unit_data` (Queen 175).
- **C4 tech:** gated on drone counts with late time fallbacks.
- **C5 waves:** first wave at 26 supply after 4:45, forced by 6:00 with at least 20.
- **C7 calibrations** from closed-loop checks:
  - supply lookahead;
  - Metabolic Boost from the first gas, plus a gas float limit;
  - no gas workers below 14 drones;
  - drones fight only small raids;
  - gas-starved ling fallback;
  - upgrade reservation;
  - spines from a maxed bank.
- **C6:** retain and re-verify scouting, memory, micro, abilities and pruning.

**Verification (offline only; no SC2 game was run).**
- Tag-0 placeholders injected into the recorded crash trace: the old policy reproduces the live error, and the candidate runs cleanly.
- 26 recorded traces replayed: 0 exceptions, 0 bad references, worst tick 5 ms.
- `state_growth.py` on the 35-minute trace: state stays at 2-12 KB.
- 12/12 regression tests pass; 0 ID mismatches.
- A temporary closed-loop simulator (approximate economy and combat, scripted enemies) shows:
  - pool 1:02, natural 1:31, 35 drones and 3 halls at 5:00, first wave 6:00 with attack -> retreat -> re-attack;
  - recovery after a ling flood, and a maxed late game with upgrades.

  Synthetic wins are not strength evidence.

**Open risks.** Greed against CheatInsane/VeryHard ling-bane floods. The forced 6:00 wave into Harder+ defenses. Floors and ratios are uncalibrated live.
