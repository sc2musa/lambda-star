# scratch2-run1-gen1 (solo, round 1)

Decision: **plan + candidate**. Parent scratch1-run2-gen8 (10-14 vs CheatInsane Zerg, Acropolis LE).

## What the evidence shows
- 10 of 14 losses come from the first enemy max push, which hits our forward (third) base at 8:26-9:29. CheatInsane collects about 1.7x our income at equal workers, so we have about half its army value in every game, wins included. Every game that held this push was won.
- seed 08 trace: when the push arrived, `defend` mode sent our ~30-supply army out of a 7-spine line into the open, and it died in about 10 s. In losses, 19-42 drones died with the base.
- seed 17 trace: before the push we had 51-62 drones but only 19-26 army supply, with 12-16 idle larvae.
- In 20 of 24 games the first attack wave (7:20-7:50) lost 125-1,350 resources.
- seed 21: gas stayed off from 11:00 to 24:00 at 185 banked gas because of a reservation deadlock.
- seed 13: main drones were pulled to the natural one at a time and died.

## Changes (policy.py S1-S7; everything else retained from the parent)
- **S1 first-push window** (5:30 until a push of at least 40 supply is repelled, or 11:00): drones capped at 58, drone schedule capped at 54, an anticipation army floor (36 army supply at 8:00, 48 at 9:00), no 4th base unless minerals float, rally behind the spines.
- **S2 anchored defense:** the army holds behind the threatened base's spines. It fights only inside that zone or within weapon range, and engages in the open only at 1.5x local power against the threat plus the approaching remembered army. Lurkers burrow on an arc at the hold point.
- **S3 drone evacuation** from a base we cannot hold. That base is excluded from worker assignment.
- **S4** 4+2 spine line from 6:30.
- **S5** no attack wave inside the window unless a weaker enemy army has been scouted. The forced first wave needs at least 0.9x the remembered enemy army.
- **S6** Hydralisk Den at Lair completion, Lurker Den at Den completion, 40% lurker share against ground armies.
- **S7** gas-deadlock fix; early raids are fought with local drones only.

## Verification (offline only; no SC2 games)
- Loads with `code_policy`.
- Replayed all 24 recorded traces with no exceptions and no invalid actors, unit targets or points. Max tick 18.8 ms; state at most 29 KB and bounded (state_growth on seeds 09 and 21).
- Behaviour suite: 44/44 checks pass (hold stance, evacuation, window lifecycle, economy caps, gas, tech/spines, wave gating, early worker defense, bounded state, lurker arc).
- Targeted replays reproduce the intended decisions on the seed 08, 21, 13, 17 and 10 observations.
- Win rate is untested. All thresholds are calibration values.

Hashes: policy.py `40ab7378…2911cad`, root.json `76feabcb…edbea9b7` (full values in static_validation.json).
