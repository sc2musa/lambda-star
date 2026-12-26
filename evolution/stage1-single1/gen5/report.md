# stage1-single1-gen5 (solo): candidate

**Parent:** stage1-single1-gen2. It won 8/8 against Harder Zerg on Acropolis, and the earlier gen3 and gen4 comparisons were also 8/8 ties.

**Kept unchanged:** the opening, rush read and response, economy, expansions, gas, tech, composition, scouting, defense and micro. The games show all of them working.

**Changed:** only how attacks are launched. The evidence comes from the traces.

1. **Hatched launches.** All 8 recorded first attacks left with 12–23 army supply still in eggs, which is 21–34% of the army. The launch decision is now taken by the parent's unchanged rule and latched. The army then waits at the rally until the eggs have hatched, for at most 25 s.
2. **Value-gated maxed relaunch.** In game 06 the bot relaunched at 13:48 with 58 ready supply. It attacked an enemy army of about 6400 that it had seen 35 s earlier and had just lost 3725 vs 1950 against. A separate 150 s memory of enemy army units now drops a unit when it vanishes within 5 of our units (counted as killed). A maxed launch then needs army value ≥ 0.75× that memory. The gate opens anyway after 75 s, or at once with 196+ supply and 1500+ minerals. The pre-max threshold push keeps the parent rule.

**Verification (offline only, no games):**
- The policy loads with `code_policy.py`, and `UNIT_TYPES` is identical to the parent.
- 27/27 synthetic behavior checks pass.
- Open-loop replays of all 16 recorded traces ran without exceptions or invalid intents. First launches come 0–25 s later than the parent's, with larger armies.
- `state_growth.py` on game 06 shows bounded state (≤ 13 KB) and tick cost equal to the parent's.

**Limitations:**
- Closed-loop effects are unverified, such as the enemy reacting to a later but larger push.
- The kill inference is a heuristic, calibrated on traces 05/06.
- Since the parent wins every seed, a candidate is selected only if the parent loses somewhere. This change targets the thinnest margins: the rush-seed fights at about 13:00.
