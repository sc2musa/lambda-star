# scratch1-run2-gen8 (solo: plan + implementation)

**Decision:** candidate, edited from `scratch1-run2-gen5`. It carries one change, C1, which only acts in games that run past ~17:30.

## Why this change and only this
- **Parent results:** the parent won 24/24 in this comparison, including CheatInsane 07, 15 and 23 (25–28 min).
- **Games are deterministic:** game 00 is byte-identical for gen5 and gen7. Replaying the parent on its own traces reproduces every recorded intent in all 24 games.
- **Mid-game changes lost:** gen6 and gen7 changed the 5–10 min game, and each lost all three CheatInsane seeds in the 9–13 min defense. So I don't touch that window. gen6's research/Hive gate and gen7's departing-army floor and +3 reservations are not carried over.
- **The defect C1 fixes:** in 07, 15 and 23 the first extractor runs dry at 17:38–19:12. It is never replaced, because the extractor target counts mined-out extractors. Live extractors drop from 10 to 2, and the remax becomes 50+ Zerglings.

## What C1 changes
Extractors count only while under construction or still holding gas, including drones ordered to build one. Four places use this count: the extractor target clamps, the tech-construction extractor entry, the drone target and base demand. The result is that a mined-out geyser gets replaced at a newer base. Before any extractor runs dry, every count equals the parent's.

## Checks (offline only; no SC2 games)
- **Loader:** `code_policy` loads policy.py and root.json.
- **Open-loop replay (61,149 ticks, 0 exceptions):**
  - In 20 of 24 traces the candidate's intents are identical to the parent's in every tick.
  - Games 07, 15 and 23 first diverge at 1152, 1058 and 1098 s, and game 06 at 1067 s for one tick. Each time the first difference is an extractor build on a geyser holding 2000 gas.
- **Fixtures: 16/16 pass.** On game 23 at 24:00 (10 extractors, 4 live), the candidate orders one replacement extractor; the parent orders none. With all geysers refilled, the candidate equals the parent. The float and pressure clamps and the under-construction counting also pass.
- **Performance:** ticks run at p95 ≤ 4.9 ms and max ≤ 40.8 ms. The state stays ≤ 21 KB at 385 own units (state_growth on game 23). No state key was added.

## Limits
- **Can't be selected this round:** the parent scores 1.0 on every seed, so this candidate can at best tie.
- **Untested after depletion:** the closed-loop effect (extractors actually finished, gas income, fights) is unverified until games are played.
- **Risk:** from depletion on, the three CheatInsane games are new samples. The parent was trading 2–3:1 at that point.
