# stage1-league1-gen5 (solo: plan + implementation)

**Decision:** plan → candidate. Editing parent: `stage1-league1-gen4`.

## Why this change
- gen4 has no observed failure. It won 8/8 against Harder, 8/8 in self-play and 8/8 in the league, so every gen4 rule is kept.
- Promotion needs a win over gen4 itself in self-play. Computer games can't improve (all 8 pair scores were already 1.0/1.0).
- Every gen4 mirror game was decided by the first big fight, at 8:26–10:16.
- Replaying gen4 shows its army in the mirror simply follows its time-based minimum (the "army floor"). It also sizes its army from what its overlords and lings see, and it attacks at about 8:25 with 45–48 army supply.
- Signal for spotting the mirror: we date the enemy natural from its build progress at first sighting.
  - Mirror opponents: 72–73 s.
  - Harder AI: 94–155 s.
  - initial: about 115 s.

## What changed (all gated on that hatch-first signal; changes Z1–Z6)
- **Z1:** if the enemy natural started at or before 85 s and there was no early aggression by 3:00, the game is labelled `mirror` instead of `greedy`. The early-aggression (`safe`) branch still takes precedence.
- **Z2:** no Zerglings before the Roach Warren beyond the scout pair (gen4 made 14 that sat idle). From 5:30, with at least 32 drones, a higher army floor is filled before drones.
- **Z3:** two Spine Crawlers at the front base from about 6:30 and 7:30. Before 9:30 the first attack waits for 64 army supply, so gen4's ~8:25 push hits our army, queens and spines on creep. The gen4 counterattack after a successful defence is unchanged.
- **Z4:** while the army waits at home, hydralisks (and home queens) shoot enemy overlords and overseers near our bases. This needs no stored state.
- **Z5:** a hatch-first opponent's 2-Zergling scout pair no longer triggers our 6-Zergling response. Infestation Pit and overlord speed wait until 9:30.
- **Z6:** after the first attack ends, or at 12:00, the game hands back to gen4's normal economy (`post_push`).

## Verification (offline only)
- **Loader:** policy.py and root.json load with the supplied `code_policy.py`.
- **Computer/league parity:** I replayed the 12 recorded computer and league traces (24,486 ticks) through both gen4 and the candidate. The emitted actions differed on 0 ticks.
- **No crashes:** all 16 self-play traces ran full length with no exception, and every emitted action passed the loader's format check.
- **Behaviour tests:** 44/44 pass, covering classification, branch changes, floors, larva order, spines, tech deferral, attack thresholds and overlord hunting.
- **Replays of mirror games:** the `mirror` label appears at 180 s and early Zerglings drop from 7 pairs to 1–2.
- **State and speed:** in the longest mirror game the policy state stays at 19 KB or less and grows with our own unit count. A tick takes 1.4 ms on average and 5.9 ms at worst (gen4: 1.3 / 5.8 ms).

## Limits
- No live games were run. The mirror numbers (army floor, the 64-supply hold, spine timings, how far hydras chase) are uncalibrated guesses.
- The replays use recorded observations, so the candidate's own production and the opponent's reaction can't be seen. Some actions repeat in those replays for that reason.
- The success criterion (`zerglings_seen_at_300`) is measured on the paired computer games, where play is unchanged. I expect it **not** to be met; the real test is self-play against gen4.
- No Critic postmortem was supplied, so `feedback_response` is empty.
