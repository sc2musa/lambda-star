# stage3-run2-gen5

Decision: candidate, based on the parent gen3 plus the late-game rules of gen4. No SC2 game was run.

**Evidence.** gen3 won 15 of 16 games with one time limit; gen4 won all 16 on the same seeds. Openings and defence up to 11:00 are unchanged.

| Change | Reason | Rule |
|---|---|---|
| T0 | Match 09: time limit became a win | S1-S5 of gen4, unchanged |
| T1 | 16 of 29 level-3 upgrades started 2-11 minutes late near the supply cap | From 11:00 one upgrade at a time is saved for, if the army is large enough and home is quiet |
| T2 | 147-406 s with minerals but no gas in matches 01, 02, 09, 15 | More extractors, or a new base, in every game from 11:00 |
| T3 | Match 00: an army of about 110 strength called home by single units for four minutes | Once the enemy army is broken, a guard squad answers small raids |
| T4 | 189-646 s to clear a broken enemy | A second group clears other bases and rejoins if a large force appears |

**Checks.**
- All 16 recorded games replay without errors, with gen4's exact intents until 660 s.
- The "enemy broken" state was never set while the real enemy army was worth more than 900.
- In a simple movement simulator the new rules finish in 57-103 s; gen4 gets stuck for 600 s in two of the 18 cases.
- State stays at or below 42 KB, mean tick 3.2 ms.

**Limits.**
- The simulator has no terrain or enemy production. T1 and T2 are tested for timing only, not for effect on fights.
- If about 35 Roaches appear right between the two groups, the split costs more units (93 lost against 51 with gen4).
- On the same 16 seeds at most one pair can improve, below the required two. The aim is strength on new seeds.
- Every game now differs after 660 s, so earlier wins are not guaranteed to repeat.
