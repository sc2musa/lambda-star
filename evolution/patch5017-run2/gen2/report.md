# patch5017-run2-gen2 (solo, from stage3-run1-gen4)

**Decision:** plan + candidate.

**Strategy.** The parent's macro Roach game (14/20 against CheatInsane Zerg) is kept. Its six losses (seeds 1, 3, 13, 18, 19, 20) were early Roach or Zergling waves. gen1 answered with a broad alert, which was on in 19/20 games and cost about 3 minutes to 190 supply. This candidate instead counts distinct scouted enemy tags (Roach, Zergling, Baneling) up to 6:00. The full alert starts only on one of four triggers:
- roach_pure: at least 10 Roaches and fewer than 8 Zerglings/Banelings, from 4:25
- roach_mass: a late Roach mass
- ling_flood: a Zergling flood before 4:00
- attacked: a real home attack

Under the alert the bot:
- defends at the natural against the remembered enemy strength
- builds two Spines before 5:30
- braces at a non-core base below 1.1x
- releases staged defenders by strength

After a survived wave (no enemy still incoming), it returns to Drones and a third base (army share at most 0.65 until 44 Drones or 9:00). The gen1 core fallback is removed: it fired only in lost games. Supply margins are unified, a threatened building Hatchery is cancelled, and Carapace costs follow 5.0.17.

**Verification (offline only):**
- **Load and identity:** the loader accepts the bundle, and root.json carries the candidate name.
- **Trace replay:** all 40 supplied traces run without exceptions (tick p95 at most 7 ms, state at most 38 KB). Replaying the parent's observations, the alert fires in all six parent losses and late in wins 7, 9 and 14; it does not fire in the other 11 seeds.
- **State growth:** state_growth.py shows no growing key.
- **Synthetic checks:** 45/45 pass, covering the tally, triggers, alert lifecycle, recovery cap, supply margins, Spines, release, brace and Hatchery cancel.

**Not verified:** live SC2 behaviour. Replayed observations do not react to the candidate's actions, and the trigger thresholds are calibrated on 20 recorded seeds. The full mapping of plan changes to functions and checks is in proposal.json.
