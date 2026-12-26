# scratch2-run2-gen1 (solo, from scratch1-run2-gen8)

Decision: **candidate**. Plan in `plan.json` (C1-C9); implementation in `policy.py`/`root.json`.

## Diagnosis (parent 10-14 vs CheatInsane Zerg)
- 12 of 14 losses are decided by the enemy's 8:45-10:30 max push; economy at 8:00 is equal in wins and losses (~63 drones, 4 bases).
- Before that push the parent bleeds army: a forced 6:00 wave launched at 7:10-7:30 in 23/24 games (posture already defensive in 21) and retreated; later waves launched after the enemy estimate collapsed (90 s memory, deletion when our units passed) - seeds 01/03 lost roaches, ravagers and lurker eggs at 8:18-8:30.
- Mutas in 8/12 macro-build losses, spores only after they arrived; 41 drones died at overrun bases (seed 02).
- Gas deadlock (seed 21): `gas_off` 805 s at 185 gas, 1866 Zerglings.
- ~36 s opening supply block in 21/24 games; baneling busts lost 3/3.

## Changes
C1 persistent enemy memory with kill confirmation · C2 defend-then-counter wave gating (counter / maxed / superiority / stall-break / 15:00) · C3 gas float without deadlock · C4 pre-emptive spores + overseer spire scout · C5 Hydra Den at Lair, Lurker Den at Den, 40% lurkers on defense · C6 drone evacuation from overrun bases · C7 third overlord at 18 supply · C8 3 spines and close defend point vs banelings · C9 frozen name.
Everything else (opening order, macro, tech path, micro, abilities, end-game hunt) is the parent's.

## Verification (offline only)
- Loads with `code_policy.py`; 62/62 fixture assertions on real observations pass.
- All 24 traces replayed through the full tree: 0 exceptions, 0 invalid intents, p95 <= 5.5 ms, state <= 48 KB; `state_growth.py` on seeds 09/22 shows no growing key.
- Counterfactual decision replays found and fixed one retreat->counter flap (25 s cooldown added).
- Not verified: actual game strength; no SC2 games were run.
