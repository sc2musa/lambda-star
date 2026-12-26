# Solo round: stage1-single1-gen1

**Decision:** plan + candidate.

**Strategy:** Roach/Ravager/Hydralisk macro that is safe against rushes, based on the parent initial. The parent went 2W/4L/2TL against Harder Zerg.
- **Unchanged from the parent:** the unit family, Queen injects and creep, and worker saturation.
- **Changes, with the evidence behind each:**
  1. **Rush read (C1/C2):** an Overlord watches the enemy natural, and the policy also checks for an early Roach Warren or Baneling Nest and for enemy army out early. On a 1-base read it builds natural Spines, a Roach floor and a 22-drone cap. This targets the seed 6/7 losses to the 4:50 Roach timing.
  2. **Economy (C3):** the worker target follows mining capacity up to 76 drones on 5–6 bases, saves 300 minerals for the next expansion, and gates late tech on the economy. This targets the long games that maxed late on 3–4 bases.
  3. **Attack rules (C4):** the army attacks when maxed, when its supply passes a time-based threshold against the estimated enemy army, after holding a defense, or for time pressure. It retreats on a local value deficit. This addresses the AGENTS.md finding that the army stays home.
  4. **C5–C8:** micro and abilities, tech and composition switches, scouting memory, and robustness (cost holds, build retry and backoff, state pruning).

**Checks I actually ran (all offline; no SC2 games):**
- Loader: the policy loads with `code_policy`.
- Simulator, three scenarios (no exceptions):
  - Quiet: 57 drones and 6 halls at 10:00, attack at 733 s.
  - Macro: the 420 s wave was held, attack at 755 s.
  - Rush: detected at 112 s, the wave was killed, the economy recovered to 76 drones, attack at 944 s.
- Trace replays of seeds 001, 006 and 008: no exceptions, at most 8.1 ms per tick.
- `state_growth.py` on seed-700400001: state stays bounded at 22 KB or less.

**Limitations:**
- The simulator's income and combat are crude, so live pathing, placement and combat outcomes are untested.
- There is no Roach kiting, because the interface exposes no weapon cooldown.
- The 56-supply early push and false rush reads are the main regression risks.
