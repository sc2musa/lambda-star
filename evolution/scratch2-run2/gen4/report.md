# scratch2-run2-gen4 (solo, task=plan) — candidate

**Strategy (plan.json):** keep the parent's macro opening and its late attack logic. Turn the forward third into a fortress so the AI's 8–10 minute attack, which outnumbers the parent's army (≈3000 vs ≈5500 army value), hits spines, queens and our army together instead of an open-field fight.

**Changes (policy.py, root.json):**
- C1: fortress spines at the third: 1/2/4/6 at 5:30/6:30/7:00/7:45, max 8, at fixed slots toward the map center. A spine is not started while enemies are within 15. The second base gets 1–2.
- C2: up to 4 defense queens (cap 10, or 12 vs air). They move to a defense station; during attacks of 20 supply or more, every queen within 35 joins. Transfuse also targets spines. Queens do not take the hall a pending Lair/Hive morph needs.
- C3: when ≥2 spines are ready, defense fights anchored within 12 of them and returns from chases beyond 7. Rally points sit behind a wall of ≥3 spines.
- C4: drone floor 54/58/62/66 at 7:00–10:00.
- C5: the opening Overlord is ordered at 2 free supply.
- C6: gas turns back on after 120 s or when minerals float.
- C7: +1 carapace/missile (upgrade 59) may be researched in build mode.
- C8: identity set to the candidate id.

**Checks run:**
- The loader accepts both files.
- 56 synthetic multi-tick assertions, all passing.
- Full-tree replay of 48 recorded traces: no exceptions, worst tick 22.8 ms, state ≤ 25 KB.
- state_growth.py: no growing keys.

**Not verified:** no live games were run, so this is untested in actual SC2. Replays cannot show spines or queens actually being built. The early ling/bane all-in (P4) is deferred.
