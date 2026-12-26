# stage3-run1-gen2

Candidate from parent `stage3-run1-gen1` (14 wins, 2 defeats). Opening order and late game are kept.

| ID | Change | Evidence |
|---|---|---|
| T1 | Queens stand with the army, fight, and save energy for Transfuse | 0-1 of 3-6 Queens were near big home fights |
| T2 | Creep tumors are really placed | the placement ghost was counted as a finished tumor, so the cast cancelled itself |
| T3 | Drones first until 7:30, then army first until the big wave is beaten | macro games were never attacked before 8:36 |
| T4 | Fourth base, Spores, Pit, Spire and slow upgrades wait for the wave; no attack before 11:30 below 180 supply | game 09 bought Spores and a Spire while the wave arrived |
| T5 | Save for Roaches; Drones join against Zerglings; no lone Queen walks into a pack | game 07 lost its natural while 21 Drones mined |
| T6 | The army gathers at the base an enemy force approaches | game 09, 12:53 |

**Checked offline:** loader, replay of all 16 recorded parent games without errors, state growth, assertions, and a simplified
simulator (not SC2). In the simulator the army at 9:05 is 87-94 supply against 59 for the parent, and losses in every tested
scenario are lower.

**Not checked:** no live SC2 game was run.

**Known limits:** in the simulated rush both early Queens still die in two of four seeds. A second wave that arrives while our
army is away still costs bases, as in the parent. The lower army floor before 7:30 is a risk if a macro opponent attacks early.
