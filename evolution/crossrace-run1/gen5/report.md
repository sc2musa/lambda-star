# crossrace-run1-gen5 (solo, parent crossrace-run1-gen3)

Decision: **plan** + **candidate**. Files: plan.json, policy.py, root.json, proposal.json, static_validation.json.

## Diagnosis (from the supplied traces)
- Parent: Zerg 4/4, Protoss 6/8 (01, 06 lost ~10:15), Terran 2 wins / 4 losses / 2 time limits. Sibling gen4 (attack restraint, siege abort, Templar prep) tied 18/20 pairs.
- Decisive failure: outnumbered home defences feed new units into a stronger, often sieged army in groups of 1-8 (game 02, 700-790 s at the third: 12350 lost vs 2675; same in 12, 05, Protoss 01/06). The parent's regroup exists only from 14:00 and never at the natural.
- Terran late game: Hive done ~12:10-13:00 but unused; maxed army value 6-8k vs the AI's 10-13k.

## Changes
- **G1** (Terran/Protoss): outnumbered defence (largest group < 0.6 of threat before 14:00) gathers at a safe base, the natural included (rally in front of the main), and engages together at 1.0x (0.8 after 45 s, 0.7 when maxed). Zerg unchanged.
- **U1** (Terran): Ultralisk Cavern after the Hive, Chitinous Plating then Anabolic Synthesis, Ultralisks 30% of army supply (cap 10; off against heavy air; only when affordable in emergencies); Ultralisks attack-move and dive sieged Tanks within 8.
- Everything else retained from the parent.

## Verification (offline, open-loop; no games run)
- Loads with code_policy; 20 traces replayed through parent and candidate: no exceptions, 0 invalid references, Zerg and Protoss wins 08/11/13/18 byte-identical intents; first divergences are G1 regroup entries or the Cavern request after the Hive.
- 23/23 behaviour fixtures pass (rally orders, patience, race/time gates, Cavern/research/training, ULTRA_MAX, Tank dive, emergency/air gates).
- state_growth on the 40-min game 07: state 1-38 KB, bounded by units; p95 tick <= 8.3 ms.

## Limits
Outcome effects of regrouping and of Ultralisks are untested in live games. Deferred: Terran upgrade timing and the mined-out end-game economy (07/17).
