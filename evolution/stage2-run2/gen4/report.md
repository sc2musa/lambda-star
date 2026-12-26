# stage2-run2-gen4 (solo, candidate)

**What the evidence shows.** The parent wins all three games where the CheatInsane AI opens aggressively (Banelings or early Zerglings, seeds 4, 5, 8). It loses all four roach-macro games (seeds 1, 3, 6, 7) and draws seed 2 at the 40-minute limit. In the roach games it wrongly treats a peaceful AI as aggressive: an aggression flag set at 209-257 s keeps drones at 21-24 until 5:00. The first wave then leaves at 285 s with only 8-11 Roach-equivalents. Afterwards, repeated waves based on stale memory lose 700-1700 value each, and with 25-29 drones the army faces the AI's 9:00 push and dies.

**Plan (plan.json, changes M1-M6).**
- **M1:** classify the AI opening at 3:20 from what we have seen.
  - "aggressive" or "unknown": every parent rule, unchanged.
  - "macro": the changes below.
- **M2:** under "macro", drone to 32, take a third gas, then go Roach-first. The first wave leaves with 16 Roach-equivalents and 3 Ravagers at 5:00-5:30.
- **M3:** count enemy kills we can infer. A "crippled" flag after 12 enemy workers killed restores the parent's pressure.
- **M4:** under "macro", re-attack only against a benchmark built from a replay-calibrated estimate of the AI's army, and wait at home between attacks.
- **M5:** under "macro", drone caps of 40/50/60, Queens at towns+2, the Evolution Chamber and third base start with the wave, and 2-4 spines at the front base from 7:00.
- **M6:** no retreat from the forward rally while the army stands among our own buildings.

**Verification (offline only, no games run).**
- The bundle loads with `code_policy.py`.
- All 16 recorded traces replay without errors (mean tick 0.75-2 ms, worst 9.5 ms; state 10-33 KB and bounded).
- On the aggressive-seed traces, the candidate's intents are identical to the parent's on every tick, and the same holds in a simulated aggressive game.
- In a crude temporary simulator, the macro branch launched at 309 s with 17 Roach-equivalents on 32 drones and reached 70 drones by 690 s.
- 26/26 unit checks pass.
- The inferred worker kills match the replay counts closely (8/3/29 inferred vs 7/4/28 actual).
- One bug was found and fixed during testing: macro games flipped to "aggressive" when our wave saw Zerglings at about 4:30.

**Limits.** The calibrated thresholds and the AI-army estimate are untested in live play. Seed 2's time-limit result could regress. Temporary helpers were removed.
