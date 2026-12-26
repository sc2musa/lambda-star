# crossrace-run2-gen5 (solo round 5): candidate

**Decision.** This is a candidate built from the parent crossrace-run2-gen4 (14 wins, 4 defeats, 2 time limits).

**Problem.** Terran accounts for 5 of the parent's 6 non-wins (3 wins, 2 time limits, 3 defeats). Against Terran, the army-only value killed/lost after 12:00 is 0.57–0.91 at every fight location. The figure comes from replay fights across all 40 games, and Roaches are the biggest loss. Against Marauder/Tank/Medivac armies, our Hive finished at 11:16–12:25 and our upgrades fell behind (10 vs 15–18).

**Changes (plan.json Z5-C1..C6).**
- **Earlier Hive vs Terran:** the Infestation Pit starts from 7:35 (≥50 Drones), except during a fight at home.
- **Ultralisk tech vs Terran:** Ultralisk Cavern after the Hive, then Chitinous Plating and Anabolic Synthesis.
- **New army mix vs Terran (`terran_ultra`):** Ultralisks 35%, Hydralisks/Lurkers 45%, Roaches/Ravagers 20%.
  - When gas is short, a larva meant for an Ultralisk waits for gas. It becomes a Hydralisk or Roach only when the need is urgent.
  - Ultralisks attack-move into the nearest ground enemy.
- **Melee upgrades vs Terran:** a third Evolution Chamber researches melee weapons 1–3.
- **All races:** Adaptive Talons now needs the Hive, and Lurker range is researched first. Replays showed the upgrade only ever completed after the Hive, while the parent re-requested it every ~3 s.
- **Protoss/Zerg:** behaviour is otherwise the parent's. Every new rule requires a seen Terran or the Cavern.

**Checks run (offline only; no games).**
- Loader and ID checks pass.
- Shadow replay of all 40 recorded traces against the parent:
  - 153,275 ticks with no exceptions; worst tick 39.8 ms.
  - Protoss/Zerg differences are limited to the Adaptive Talons change and the larva spends it frees.
  - In Terran traces the Pit is requested at 456–503 s.
- 29/29 synthetic fixtures pass.
- A multi-tick Ultralisk injection test with unit deaths left no stale tags in state.
- `state_growth.py` on a 40-minute game: state stays at 25–42 KB.

**Limitations.**
- Replays are open-loop: no real Ultralisk fights, gas balance or game outcome has been tested.
- Possible regressions: a smaller army at the first Terran wave, and the AI adapting with Marauders/Ghosts/Thors.
- The early-collapse seeds (01 Protoss, 02 Terran) are deferred.
