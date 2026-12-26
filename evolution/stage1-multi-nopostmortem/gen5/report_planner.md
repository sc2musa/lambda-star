# Planner response: stage1-multi-nopostmortem-gen5 (parent stage1-multi-nopostmortem-gen2)

Decision: **plan**. Opponent: built-in Zerg Harder, default build, AcropolisLE.

## What the evidence shows
- The parent won 8/8. gen4 won 7/8 and lost seed 6 (match 05).
- The parent's two closest games are the early-Roach-Warren seeds (05/06, 30:37 and 26:50).
  - Its latch held the early wave there: 4 natural spines and 12 roaches, nothing lost before 16:00.
  - After the latch exit (X2, about 330–350 s), spending went first to a third Hatchery at 13 drones, 2 Extractors, Ravager morphs, army floors and an estimate-only army_only mode. Drones stayed at 13–16 until 7:00 with 16–39 idle larvae.
  - Workers at 9:00 were 25/29 against 50/53 for the AI, and the AI maxed first.
- gen4's cheaper latch exited at 295 s, before the AI's wave arrived. It then lost 18 Roaches and 6 Drones in its main at 5:29, which is how it lost seed 6.
- In 7/8 parent games, attacks between 8:00 and 11:34 lost 16,250 value against 10,325 killed. They launched on an estimate that decays and is reduced by enemies that only left vision (06: 1290 → 294 in 20 s with no real kills). Real AI army value at 8/9 min is about 3350/4175 (median of 16 replays).
- Late game: the army cleared outer Hatcheries while the AI rebuilt them, and the enemy main died last (05: 29:50).

## Plan
- **Kept from the parent:** opening, the latch (frozen byte-for-byte), standard economy, tech and upgrade path, composition, defence, micro and abilities.
- **C2/C3 — rebuild after the latch exit:**
  - Spending order: Overlord, then Lair, then roaches back to 10 (replacing losses only), then drones to 34.
  - Held back while it runs: third base until 28 drones, Extractor 2 until 22, and Ravagers / army floors / the estimate-only army_only mode until 30.
  - A visible enemy wave suspends it.
- **C4 — launch floor:** from 7:00 to 13:00, ratio/stall/counter launches compare our army against the larger of the estimate and a replay-calibrated floor. Kill credits against the floor are refunded when the "killed" unit is seen again.
- **C5 — collapse end game:** the enemy main is attacked first, up to 2 squads of 8 kill rebuilt Hatcheries, and a forced sweep starts at 32:00.
- **C6:** pruning and diagnostics.

## Checks for Critic
- Latch seeds: at least 30 drones by 7:30 and at least 34 by 8:00 (parent 18–22); ready_larvae_at_600 ≤ 15 (parent 32); Lair within 15 s of the exit; supply 190 by 15:00; win before 24:00.
- Losing fights before 13:00 total ≤ 9,000 value across 8 games.
- Every game launches an attack, with 12 or more units in the enemy half, by 13:30.
- 0 rejected intents.
- Success criteria: ready_drones_at_600 up by at least 3, ready_larvae_at_600 down by at least 3.

## Limits
- Every parent pair is already a win, so the tie rule may keep the parent even if this plan works.
- The early-warren behaviour is seen in only 2 of 8 seeds.
- There is no Critic postmortem this round, so feedback_response is []. CR-01 and CR-02 stay resolved and are retained.
- Calibration values are marked for retuning.
