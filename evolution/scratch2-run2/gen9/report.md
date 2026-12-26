# scratch2-run2-gen9 (solo, parent gen8)

**Decision:** candidate. plan.json has decision=plan.

**Problem.** The parent went 17/24 against CheatInsane Zerg. Macro reads won 12/12, but the ling-flood seeds went 0/5. In those losses the economy stayed at 20-30 drones from 4:00 to 8:30 with idle larvae, about 60 minerals and 95-220 gas. The parent's recovery leaf stopped at 20 drones, and clock-driven spines, tech, research and queens took the income.

**Changes.** The plan keeps all other parent behavior (opening, read, emergency defense, army, tactics).
- **C1 recovery schedule:** drones are rebuilt to 20 by 4:00, 30 by 5:00, 38 by 6:00 and 42 from 7:00 to 10:00, capped at mining capacity minus 4. They come ahead of spines, research, extra queens and the soft floor. Emergency defense still has priority. Inside recovery the hard army floor goes first and blocks drones when its unit is unaffordable. Overlords, two inject queens, the Lair and a third base keep their money.
- **C2 gas:** while recovering below 30 drones, at most 3 drones mine gas, and no new extractor starts below 26 drones.
- **C3 supply:** Overlords use the shared supply lookahead.
- **C4 identity.**

**Offline checks (no live games):**
- The policy loads with the supplied loader, and 25/25 behavior fixtures pass.
- All 24 recorded traces were replayed open-loop with no exceptions. 11 of 12 macro traces are identical to the parent on every tick. Trace 05 differs only in gas-worker pulls and which node orders 2 Overlords. Flood traces propose 2-7x more drones.
- state_growth shows bounded state (≤ 21 KB) and a mean tick of 1.7 ms.

**Risks:**
- Fewer fortress spines and a later Lurker Den or research in flood games.
- Deferred and unchanged: P2, the wave launched in defensive posture (game 06).
