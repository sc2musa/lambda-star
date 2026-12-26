# scratch2-run1-gen8 (solo, parent gen6)

Decision: **candidate**.

**Strategy.** The parent's macro is kept. The 14 parent wins never reach the states changed here.
The changes target how the 10 losses end. When a crisis starts early (before 700 s) or outside the fortress doctrine:
- **R1:** drones of unsafe bases spread over the safe bases farthest from the threat, or wait at one refuge point.
- **R2:** after 20 s of calm, every second larva becomes a drone.
- **R3:** after 45 s of calm with fewer than 3 bases, one lost base is retaken.
- **R4:** if only one unsafe base is left, a backup hatchery goes on the safest site.

**R5:** against early banelings or a ling flood (seeds 08/12/22 only), 2 extra queens are made until 6:00.

The gen7 ideas (punish waves, bigger anchor, earlier crisis entry) converted nothing and are not reused.

**Checks run (offline, no SC2):**
- The policy loads with `code_policy.py`.
- All 14 parent-win traces replay with 0 intent differences.
- The 10 loss traces run with no exceptions, and they first differ only at the crisis start or at about 211 s.
- `state_growth.py` stays bounded.
- Behavior fixtures pass for R1–R5. One older R1 fixture could not find a qualifying tick; a fixture from game 01 replaced it.

**Limits:**
- R3 never triggers in the recorded losses.
- Flee points and backup sites use straight-line distance, because there is no pathing data.
- Whether a loss converts is untested until live games are played.
