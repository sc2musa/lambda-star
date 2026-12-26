# scratch1-run1-gen6 (solo, parent scratch1-run1-gen5)

**Decision:** plan + candidate. The candidate passes all offline checks. No live games were run.

## Finding
The parent won 20/24 games. It lost 06 and 14 (CheatMoney) and 07 and 15 (CheatInsane). Each loss followed the same pattern:
- The 5:40 push is repelled.
- Re-attacks and trickling reinforcements bleed units.
- At ~9:00–9:30 the AI's maxed wave, with Infestors and Lurkers, hits our third. We have 70+ drones and about half the AI's army value, and the fight is in the open: 07: 29→7 units in 20 s; 15: 19→7.
- 62–76 drones then die in the overrun bases.

## Plan (changes S1–S7, layered on the retained parent)
- **S1:** a sticky strong-opponent flag turns on when the enemy army visible at once reaches power ≥ 34. That happened in all 4 losses and in no game the parent had not already decided. An enemy-army estimate (decayed peak of visible/remembered power) goes with it.
- **S2:** under the flag, cap drones at 62 (70 after 15:00) and raise the army floor to 1.2× the estimate.
- **S3:** 3 forward Spines, a Spore against Lurkers, and +3 Queens stationed at the forward base. Spine placement pauses after 3 failures.
- **S4:** attack only with a 1.3× edge over the estimate, or when maxed, or as a counter right after a held wave, or 180 s after the last attack (anti-turtle). Retreat when an attack falls below 55 % of its peak power. Never restart within 20 s of a retreat.
- **S5:** defend 4 behind the threatened Hatchery instead of at the main ramp. Under the flag, engage at a 1.0 power ratio, or immediately once the enemy reaches our structures. The army waits between the forward Hatchery and its Spines.
- **S6:** mineral drones leave a base that is overrun while the army is not fighting there.
- **S7:** no Zerglings once Infestors are seen (treated like Banelings).

Retained unchanged: opening, timing push, macro schedule, tech and upgrades, scouting routes, focus fire and biles.

## Verification (offline only)
- The policy loads with `code_policy`. UNIT_TYPES is unchanged from the parent.
- 49 behavior assertions pass. They use multi-tick fixtures with accepted or failed orders, delayed Spine arrival, waves, counter and evacuation.
- Parent and candidate were run on the same recorded observations of all 24 parent games. In 17 of the 18 games that never trigger the flag, every tick is identical. Game 10 differs only by the Infestor rule; game 23 differs before its late trigger by drone evacuation.
- No exceptions in open-loop runs over 20 traces. Worst tick is 5.7 ms; state stays ≤ 9.1 KB with no growing key (state_growth.py on 06 and 22).

## Limits
- Open-loop replays cannot show how the new intents change a real game.
- All thresholds are calibration values: 34, 1.3, 0.55, 62, 180 s.
- The posture also triggers late in two wins (13, 23).
- Fungal dodging is not possible: Fungal effects and ability cooldowns are not observable.
