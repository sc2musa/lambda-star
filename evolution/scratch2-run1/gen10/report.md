# scratch2-run1-gen10 (solo, parent scratch2-run1-gen6)

**Decision:** I'm submitting this as a candidate. The plan and policy are consistent with each other, and the offline checks pass. No games were run.

## Strategy
- **What stays:** the parent's whole-game plan. Hatch-first opening, 4-base roach/ravager/hydra/lurker macro, spines, queens, the timing doctrines, crisis mode, assessed waves and base hunting.
- **The problem:** the parent went 14-10. The first max push (8:40-9:40) decides 7 of the 10 losses.
  - In the default games 00, 01, 06 and 15 the army meets the push in front of the third base's spines.
  - Or the hopeless regroup pulls units and lurkers back to the main.
  - Drones then die at the overrun hall: 56 in game 01, 31 in 06, 24 in 00.
- **The change:** a "push hold".
  - **H1:** between 6:00 and 11:00, a visible ground push at our bases of at least 16 power and at least 1.25× our army power (plus half the queens) triggers it. The army then uses the existing gen4 hold stance: it fights at the threatened hall's spine line, engages only at 1.4× local power held for 3 s, and lurkers burrow on an arc there.
  - **H2:** when the defense is hopeless at a hall without spines or lurkers, the parent's regroup still applies.
  - **H3:** drones evacuate halls that are being overrun.
- **Supporting evidence (confounded):** in games where the timing doctrines already used the hold stance, first-push trades were 1.51 (enemy losses per our loss), against 0.85 in default games. Those doctrines also changed economy and spines, so this does not isolate the stance.

## Verification (offline only; no SC2 games)
- **Load:** the policy loads with `code_policy.py`. Root name is `scratch2-run1-gen10` and UNIT_TYPES match the parent.
- **Replay against the parent's recorded intents (24 traces):**
  - 17 games produce identical intents.
  - The other 7 diverge only when the gate fires: 00, 01, 06 and 15 (losses), and 04, 13 and 21 (wins), at 530-573 s.
- **Validity over 48 traces:** no exceptions and no invalid intents. Mean tick 0.4-2.1 ms, worst 26 ms, state at most 26 KB. `state_growth.py` on the 35-minute game shows no growing key.
- **Behaviour tests:** 18 of 18 passed. They cover the gate thresholds, window, blocking, calm release, hold geometry in game 01, the regroup in game 06, evacuation, and the lurker arc.

## Limits
- After a game diverges, replayed observations no longer reflect our orders. The fight outcomes are therefore predictions, not measurements.
- Wins 04, 13 and 21 will play out differently and are at risk.
- The early ling/bane losses (08, 12, 22) and the doctrine losses (02, 05, 07) are unchanged.
