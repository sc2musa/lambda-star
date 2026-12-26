# crossrace-run1-gen1 (solo, from stage3-run1-gen4)

**Decision:** plan + candidate.

**Main finding:** the parent won 6/20 games (Zerg 3/4, Terran 2/8, Protoss 1/8). Its townhall list contained only Zerg types, so a Terran or Protoss one-base opening looked like a late Zerg natural. As a result, 8 of 16 Terran/Protoss games fell into the rush branch (third Hatchery 5:43-6:04), and all 8 were lost. The parent also valued every Terran/Protoss unit at 2.0, counted Medivacs and Observers as ground-attacking air, and had no Spore answer to Banshees or Dark Templar.

**Changes (X1-X7):**
- **X1:** race detection and race-specific unit values.
- **X2:** opening-branch inference by race; Terran/Protoss games go to the rush branch only on a proxy or an army at our bases.
- **X3:** fixes to force_ratio and the home-threat check.
- **X4:** Spores for detection and anti-air.
- **X5:** front-base Spines before the Terran/Protoss wave.
- **X6:** Hydralisk-leaning composition against Protoss, plus the Terran/Protoss air key.
- **X7:** Terran/Protoss target priorities, Bile on static defence, and dodging Disruptor shots.

Zerg decisions, the economy, tech and the attack doctrine are unchanged from the parent.

**Checks (all offline):**
- The loader accepts the policy.
- Open-loop replays of all 20 recorded traces:
  - Terran/Protoss games stay greedy; Zerg branches match the parent.
  - No exceptions; tick p95 ≤ 5.5 ms; state ≤ 29 KB.
- state_growth stays bounded.
- 47 of 47 synthetic behaviour assertions pass.

No live games were run, so attack behaviour in real games and the calibration of the new values are untested.

**Capability gaps:** cloak state and effects such as Psionic Storm are not observable. The fallbacks are Spores, Overseers and spacing.
