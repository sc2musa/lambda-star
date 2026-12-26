# stage3-run1-gen1: candidate

**Finding.** The parent won 7 of 8 games against macro openings and 1 of 8 against pool-first openings. In the latter its Roaches came after the 3:50 wave, a third of its Drones banked unused gas, and every larva went to army (27 Drones at 10:00 against 49).

**Changes**
- S1: Pool right after the natural, extractor after it, Roach Warren when the Pool is ready.
- S2: four early Zerglings or an early Roach select the rush rules; Queens hold the natural together.
- S3/S4: rush games use the normal gas, Lair and upgrade rules; larvae follow a persistent army/Drone share.
- S5/S7: no Spines as a reaction to early attacks, Spores only after Mutalisks, lower Baneling weight.
- S6: no attack before 9:00, launch at 84 army supply. From 13:00 an army of 70 supply attacks 150 s after its last attack, with or without scouting.

Everything else of the parent is retained (Lurker core, formation, focus fire, expansion, raids, end-game search).

**Offline results (no SC2 game was played)**

| Simulator, 16 held-out seeds, alive at 13:00 | Parent | Candidate |
|---|---|---|
| Pool-first Zergling/Baneling | 0 | 13 |
| Roach timing | 2 | 8 |
| Macro | 15 | 15 |

- All 16 recorded games replay without exceptions or invalid commands, and the rush rule separates them 8/8 and 8/8.
- 25 of 25 fixture assertions pass, after I corrected four assertions that failed at first (details in proposal.json).

**Limits.** The simulator is crude and the constants were tuned on it with other seeds. Only about three Roaches stand at 3:50, so the first wave depends on the Queens. No gain is claimed for macro games.
