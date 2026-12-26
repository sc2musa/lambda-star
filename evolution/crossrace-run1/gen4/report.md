# crossrace-run1-gen4 (solo, parent crossrace-run1-gen3)

**Decision:** plan + candidate.

**What the parent showed:** Zerg 4/4 wins, Protoss 6/8 (lost 01 and 06), Terran 2/8 (4 losses, 2 time limits). The parent's opening, economy, production, Protoss/Zerg combat and macro all work and are kept. The changes below target only the observed failures.

- **E1, Terran launch discipline.** Every Terran launch needs own weight of at least 1.3 × max(60 s memory, 0.8 × decaying estimate). A maxed launch needs at least 72 hatched army supply. No relaunch within 60 s of a retreat. If the gate keeps a maxed army home for 150 s, it launches anyway (terran_hold_since). The parent stale-gather force stays as the earlier backstop, so the army keeps attacking.
- **E2, siege-contact retreat.** In attack mode near sieged Tanks (seen or remembered for 4 s), the army retreats when the local ratio stays bad for 0.5 s. Bad means below 1.0 against a lone Tank, or below 1.6 against 2 or more Tanks. This skips the 10 s commitment window.
- **E3, Protoss Templar timing.** An early raid (before 5:00, weight ≥ 6) or High Templar/Templar Archives seen before 6:30 sets a flag until the wave or 10:30. While it is set: army floor 75 s earlier, 50 Drones, +1 Queen, two Spines at 5:30/6:00, and a 60/40 Roach/Hydra mix.
- **E4.** In the late game, 20 s of gas starvation with all geysers taken triggers the fifth base.

**Verification (offline only, no live games):**
- The loader loads both files.
- 33/33 behaviour fixtures pass, using real observations from games 05 and 02 plus synthetic cases.
- The intent diff against the parent is 0 on 10 non-Terran seeds. Seeds 01 and 06 diverge from 5:36 and 5:20, as intended.
- Open-loop Terran replays show fewer, later launches and earlier siege_contact retreats.
- state_growth stays at 41 KB or less on full-length games, with a worst tick of 15.5 ms.

**Limitations:**
- Open-loop replays can't show real outcomes.
- builds_failed rises because the diverging commands never appear in the recorded observations.
- Game 07's 11:24 attack still aborts at ratio 0.97 against 4 Tanks.
- E4's effect is small: it triggers 10–20 s earlier than the parent.
