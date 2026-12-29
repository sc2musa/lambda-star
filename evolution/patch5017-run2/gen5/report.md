# patch5017-run2-gen5 (solo): candidate

**Starting point.** The parent gen2 has 16 wins, 3 losses (seeds 1, 4, 36) and 1 time limit (seed 7) against CheatInsane Zerg. The earlier candidate gen4 won seeds 4 and 36 but lost seed 34.

**Why seed 34 was lost.** It was gen4's early-wave rule (Hydralisk seen at 351 s). It fired while the parent's defence alert had already been on since 265 s. From 402 s the macro diverged, and at 418 s the army split in the 7:00 fight. The parent held that same fight with the alert alone. Seed 3 had the same overlap and the parent won it.

**Why seed 1 was lost.** In gen4's game the army survived the 5:50 timing. At 497.5 s it left the natural to defend the third against a 1-weight vanguard. It died in the open to the 84-weight army its Overlord had seen 10-17 s earlier.

## Changes (plan.json z5-C1..C4)
- **z5-C1:** gen4's scouted-timing rules are adopted unchanged: hard alert on an early Ravager, all-army macro under it, early-wave floor, and the gated anchored defence.
- **z5-C2:** `update_early_wave` ignores a Hydralisk sighting that comes after an alert has fired (`flags.early_wave_skipped`).
- **z5-C3:** in a game with a Ravager-timing alert, once that alert is over, a new outlying-base defence started before 8:30 braces at the natural. It does so whenever the army is below 1.1× the enemy field army remembered for 30 s, and the brace persists for that defence (`state.field_brace`).
- **z5-C4:** identity only. The behaviour tree and UNIT_TYPES are the parent's.

All other behaviour is the parent's: opening, economy, tech, composition, attack gates and late game.

## Checks (synthetic and replay only; no live SC2 game)
- **Replay equivalence.** I fed the recorded observations of one target trace per seed through the candidate and compared intents tick by tick. Every intent is identical to the parent's trace in 14 seeds (including 3 and 34) and to gen4's trace in seeds 4, 5, 22, 36 and 37. Seed 1 first differs at 497.5 s: the army attack-moves to the natural brace point instead of the third.
- **Fixtures:** 17/17 pass, covering the new gates, the state reset and a full-tree run of seed 1 after the divergence.
- **Loader:** `code_policy.py` loads both files.
- **State growth:** on the 40-minute trace, state stays at 8–34 KB with no growing key. Ticks take 2.7 ms on average, 15 ms at worst.

## Forecast and limits
- **Forecast:** on these seeds, 18 wins, 1 time limit and seed 1 untested, against the parent's 16 wins. Average peak army in the enemy half should rise by about 5 against the parent, almost all from seeds 4 and 36 becoming wins.
- **Determinism assumption:** the forecast relies on the games being deterministic. 13 identical-intent pairs had identical results across rounds, which supports it.
- **Calibration risk:** z5-C3 is calibrated on one game and is low-confidence.
- **Seed 7:** the time limit is deferred, unchanged.
- **Cleanup:** temporary helpers were removed with `os.remove`.
