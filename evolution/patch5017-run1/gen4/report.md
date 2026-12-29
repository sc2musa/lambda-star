# patch5017-run1-gen4 (solo, candidate)

Parent patch5017-run1-gen3 went 18 wins, 1 loss (09) and 1 time limit (12) against CheatInsane Zerg on AcropolisLE (5.0.17). The plan keeps the parent's strategy and changes two decisions:

- **C1 commit check (09).** At 442.5 s the army left the natural spine line to contest the third. It had 33.8 defender weight against a decaying enemy estimate of 53.5, lost 21 Roaches, and then lost the game. The new rule acts on the first tick of a non-core defence before 8:30 and the big wave. If the defenders are below 0.66x the estimate, the army braces at the natural, and the latch holds until they reach 0.85x. The other defences in the parent traces started at 0.68-1.04x and were won, so they are untouched. An every-tick estimate brace was tried, measured as diverging in 10 seeds, and rejected.
- **C2 finishing push (12).** From 34:00 to the 40:00 limit:
  - an attacking army is not recalled home;
  - it retreats only below a 0.45 local ratio, with no collapse or bad-ratio retreat;
  - it relaunches at 40+ supply 10 s after a retreat;
  - raids start with each push;
  - no Drones are made above 40.

  At 35:00 in 12 the AI had 31 workers and about 600 army value; the parent retreated and recalled, and the AI remaxed.
- **C3** covers identity and docs. The new state is three scalars.

Verification (offline only, no games):
- The policy loads with code_policy, and UNIT_TYPES matches the parent.
- 19/19 function tests pass.
- Replaying the recorded observations through the parent reproduces every recorded intent.
- In a full-length divergence replay of all 20 parent traces, only 09 (from 442.5 s) and 12 (from 2042.9 s) change; the other 18 games have identical intents.
- state_growth on 12 levels off at 41 KB or less, and tick cost matches the parent.

Unknowns: whether the natural holds in 09, and whether 12 can be finished in six minutes, can only be shown by games. The 0.66 cutoff rests on one loss. Deferred: a late-game tech switch (P3).
