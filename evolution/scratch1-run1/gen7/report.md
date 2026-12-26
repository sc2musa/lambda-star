# scratch1-run1-gen7 (solo, parent gen6): candidate

**Strategy.** Retain gen6's opening, Roach/Ravager timing, macro, scouting and micro. It won 21/24 games, and 19 of those games never set the strong-opponent posture. Only the posture changes. That posture fired in 06/07/13/14/15, and gen6 lost 07 and 15 against CheatInsane. Evidence:
- The army-first floor starved the economy. In 15 the bot had 34-48 drones, 6-30 idle larvae, no minerals and 300-650 banked gas. Lair came at 8:36.
- The bot attacked a time-decayed enemy estimate and lost its army (07 at 440 s, 15 at 660 s).

**Changes (all gated on `strong_enemy`):**
- **T1:** posture drone target 66, then 75 from 900 s. The army floor is 0.8× the estimate, capped at 4 + drones.
- **T2:** gas-starvation saving with hysteresis. Extractor growth pauses while saving.
- **T3:** the `posture_technology` leaf runs before construction, so Lair and upgrades are funded first.
- **T4:** observed-kill tracking. An enemy last seen at ≤ 50 % health that vanishes near our units counts as killed. The enemy estimate keeps its value with no time decay, with a floor at 0.5× its peak. The detector is calibrated against replay ground truth.
- **T5:**
  - Planned attacks need ≥ 1.3× the growth projection and ≥ the largest enemy army seen.
  - The fallback runs every 240 s and also needs ≥ the largest army seen.
  - A maxed-supply attack is allowed at ≥ 0.7× the projection.
  - Counters after defenses stay enabled.
- **T6:** Queens skip inject while ≥ 6 larvae are banked and spend energy on creep instead.
- **T7:** everything outside the posture is unchanged.

**Checks run (offline only; no game played):**
- The loader accepts the bundle.
- 47/47 synthetic behavior tests pass, including a 420-tick full-tree fixture.
- Parent and candidate produce identical intents on all 19 non-posture gen6 traces.
- The posture traces replay without exceptions. Divergence starts exactly at the flag.
- p95 tick time is ≤ 2.44 ms, and state stays ≤ 10.6 KB with no growing key.

**Limitations:**
- After the flag, the replays are open-loop.
- Kill inference and the projection are calibrated on five traces.
- The posture games may hold at home longer. 06, 13 and 14 still rely on counters and planned attacks.
