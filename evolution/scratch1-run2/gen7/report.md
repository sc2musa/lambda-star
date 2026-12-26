# scratch1-run2-gen7 (solo, from scratch1-run2-gen5)

Decision: **candidate**. The parent won all 24 supplied games (Medium..CheatInsane). Its strategy is kept. Three observed defects are fixed (plan.json C1-C3; policy.py +125/-8 lines).

- **C1 live extractors.** Mined-out extractors no longer count toward the extractor target, the drone target or the clamps, so geysers are replaced at newer bases.
  - Evidence: in game 23 there were 10 extractors but only 1 still had gas at 27:40, and gas income fell from 1411 to 335/min.
  - The parent then made 278 Zerglings between 20:00 and 25:00. The same collapse appears in games 07 and 15.
- **C2 late +3.** Missile 3 and Carapace 3 reserve their cost from 140 supply.
  - Evidence: in game 23, Carapace 3 was never started.
- **C3 departing army.** Before 7:30, when our army isn't attacking: if an enemy army of at least 10 supply is seen advancing toward our start within the last 40 s, the hard army floor rises to that supply + 4, capped at 0.8 × drones.
  - Evidence: in game 18, 14 Roaches were seen leaving the enemy natural. The parent still trained 13 drones and lost 4050 of value against 1500 at its natural.

The opening, larva order, drone schedule, tech timing, composition, waves, posture, micro and abilities are unchanged. Zerg-6 lost 3 games after moving resources in the 6–10 min window, so that window is left alone. After 7:30 the parent's own estimate rule still applies.

## Checks (all offline; no game was run)
- The loader loads the policy. All 48 recorded traces (24 parent, 24 gen6, including 3 total losses) run open-loop with 0 exceptions. Worst tick is 12.4 ms.
- In `state_growth` on game 23, state stays bounded at 21 KB.
- 17 behavior assertions pass, covering:
  - C1: replacement extractor on the game-23 fixture; no build-intent difference before 6:00.
  - C2: gas is reserved at 150 supply but not at 120; the research intents are emitted.
  - C3: game 18 replay goes from 13 drones to 0; the synthetic tests cover attack mode, the 40 s lapse, the 90 s expiry, after 7:30, and receding units.
- C3 still changes the hard floor before 7:30 in most games for short windows (+1 to +14 supply). Its thresholds need calibration in real games.
