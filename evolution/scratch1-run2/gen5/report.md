# scratch1-run2-gen5 (solo): candidate

**Strategy.** The parent gen4 went 19/24, and its 5 losses were all at cheat difficulties. Most of its game plan is kept: hatch-first opening, a roach/ravager wave forced at 6:00, then roach/ravager/hydra/lurker with posture, anti-feeding, waves and the end-game structure hunt.

The traces of the four losses (05, 07, 15, 23) show two failures, which this candidate fixes:

1. **The economy stalls between 4:00 and 9:00.** Drones stay flat while larvae sit idle, minerals are near 0 and 300-700 gas is banked. The causes are army floors tied 1.2:1 to drones, research/queen/spine reservations, and mining more gas than we spend. Changes C1-C3:
   - Larvae go first to a small hard army floor, then to a drone schedule, then to the parent's army floor.
   - While drones are below the schedule ("build mode"), optional tech, research, spines and extra queens wait for spare money.
   - Gas mining stops while gas floats and resumes below 150 (hysteresis).
2. **Early ling/bane or roach timings at 3:50-4:45 get the wrong answer.** We kept making Zerglings with the Roach Warren ready (game 23), or did nothing because seeing only Roaches set no flag (game 05). Change C4:
   - An early-roach flag and scouted-aggression preparation.
   - 2 reserved spines, roaches before lings, a ling cap against banelings, and a delayed third base.

Other changes:
- **C5:** an enemy army seen in our half within 15 s pauses drones and expansions and raises the army floor.
- **C6:** Infestation Pit and Hive come earlier.
- **C7:** state hygiene: one scalar and one intel flag, nothing that grows over time.

**Offline checks (synthetic only, no SC2 games run):**
- **Fixtures:** 25/25 pass, covering each rule above.
- **Trace replays:** the final policy ran over all 24 parent traces of recorded observations with 0 exceptions and 0 bad intents. Per-tick time was p95 ≤ 3.8 ms and max 20.2 ms; final state was ≤ 14.7 KB.
- **State growth:** `state_growth.py` stays bounded (≤ 17 KB) on the two longest games.
- **Toy economic model (no combat):** against a CheatInsane-like army, it gives 44/52/59/66 drones at 6-9 min versus the parent's 43/44/48/58. The cost is less army at 7:00-9:00 (about 16-36 versus 32-48 supply).

**Risks:** the main one is that the thinner army at 6:30-9:00 loses bases to mid-game pokes nobody saw coming. Tech may also come 30-60 s later. All thresholds still need tuning from real games.

Temporary helper scripts were removed with `os.remove`.
