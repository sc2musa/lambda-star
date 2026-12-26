# Planner: stage1-multi-gen4 (parent stage1-multi-gen1)

Decision: **plan**. Full strategy, changes and feedback dispositions are in `plan.json`.

## Strategy in one paragraph
Keep the parent's pool-first, two-base Roach/Hydra/Ravager macro core. It went 7-1 against built-in Harder Zerg on Acropolis. Change three linked things the evidence shows failing.
1. **After a HIGH-threat hold:** port gen3's 18-Drone floor ledger. Replace the one-shot counter test with a per-tick counter window, from the soft clear until 60 s after the hard clear, accepting either the symmetric rule or the parent rule.
2. **First macro hit:** dominance launches need at least 50 army supply until 15:00. All 14 dominance launches with 40-47 supply before 15:00 retreated; the 53-supply hit won.
3. **Long games:** port the late gas ladder (7-8 extractors), an earlier Infestation Pit/Hive (from 10:00), Ultralisk Cavern at 3 bases, level-3 upgrades at Hive, and a mineral filler that only runs from 12:00 when gas is the limit.

gen3's expansion reservation, post_hold_window, concentrated defense and behind-state are not ported. They shrank the launch army or lost home fights (F03, F05, F07, F10, F14).

## Changes
- **C1** HIGH ledger / Drone floor port (R1)
- **C2** per-tick counter window (R1, R2)
- **C3** dominance floor of 50 supply until 15:00 (R3)
- **C4** Pit/Hive/Cavern/level-3/Spire timing (R4)
- **C5** late gas, worker target 72 and filler (R4)
- **C6** launch/counter logging (R5 deferred; logging only)
- **C7** identity, retained CR-1/2/4 fixes, explicit non-ports

## Feedback
- R1, R2, R3, R4: implement.
- R5: defer. The approach box is spawn-specific and C3 removes most of those low-supply hits; C6 logs contact points for the next round.

## Evidence I checked myself
- Final-state launch histories in all 16 traces gave the low-supply retreat counts.
- An offline replay of `04-stage1-multi-gen3` (trace L826-L1051) approximated the symmetric inputs. Launch supply reached 16 at 321 s. A per-tick window passes at about 321-335 s; it would not pass within 45 s of the hard clear with margin, hence the 60 s window.
- This replay is an approximation: my enemy memory does not remove killed units, so it overstates the enemy. It is not a game result.

## Predictions to check
- HIGH seeds 5/6/7 counter between 300 and 400 s and win.
- No dominance launch below 50 supply before 15:00; seed 4 still launches about 460 s with 53 supply.
- Pit starts at 10:00-11:00 and Hive is ready by about 13:00 in long games.
- Seed 8 wins earlier than 35:48 with a smaller bank.
- No time limits; rejected intents stay 0.

Main regression risk: C3 delays the first hit in seeds 1/2/3/8 by about 60-120 s. Thresholds marked "calibrate" in `boundaries` are untested values.
