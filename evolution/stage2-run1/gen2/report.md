# stage2-run1-gen2 (solo: plan + implementation)

**Decision:** `candidate`. The opponent is CheatInsane Zerg on Acropolis LE. The editing base is parent `stage1-league1-gen5`, which went 1-7 against this opponent.

## Strategy (plan.json)
The idea is to defend first, macro fast and punish with counterattacks. Two pieces of evidence drive it:

- The parent's only win (seed 8) came from holding the AI's attacks at home and counterattacking at 7:20.
- The previous candidate's 5:00 Roach timing went 0-8, because attacking into the AI's base loses about 3:1.

Changes, each tied to replay or trace evidence:

| ID | Change | Evidence |
|---|---|---|
| S1 | Pool right after the natural (~1:25), Warren at pool completion when aggression is inferred, third hatchery ~2:50 | Parent pool 2:02-2:04 in 8/8 games; the natural died to lings at 3:05 in seed 5 |
| S2 | Drone schedule reaching 48 by 5:00 and 66 by 7:00. The army floor stays low before 5:00 and rises to 80 supply by 9:00. Before 7:00, only enemies seen in our half create army need. | The parent counted the AI's home army as a threat, which starved drones: 15-29 drones at 5:00 |
| S3 | Front spines (4 + 2) and one spore per base before the push; more queens | The 8:07-9:31 home fights were lost 3:1 with only 1-2 spines |
| S4 | Second evolution chamber at ~4:30 | The AI had 8-10 upgrades by 10:00; we had 0-6 |
| S5 | No pre-10:00 attack below 1.3x a time prior of the AI army; relaxed counterattack after a won defence; attack when maxed at 170 supply; attack after a 150 s stale gather; base trade when a home fight is hopeless | The parent's 8:17-8:41 attacks lost 2:1 into an unseen army |
| S6 | Remote insurance extractors from 8:00, and a townhall rebuild when none is left | Every loss ended 1-2 min after the last base fell; a game alive at 2,400 s scores 0.5 |
| S7 | Every new state collection is pruned each tick | — |

The army composition, micro, abilities and scouting are kept from the parent.

## Verification (offline only)
- **Loader:** loads with `code_policy`.
- **Trace replay:** all 16 recorded traces ran through the full tree with no exceptions. p95 tick 1.45-5.41 ms; state at most 40 KB.
- **State growth:** `state_growth.py` on the 31-minute game showed bounded state.
- **Behaviour fixtures:** 34 of 34 pass. They cover the opening timings, drone and threat rules, static defence, the second chamber, every attack-doctrine trigger, the insurance lifecycle, the townhall rebuild and state bounds.
- **Replayed decisions:** the parent's pre-10:00 attacks no longer launch, and the seed-8 counterattack at 411 s is kept.

## Unverified and risks
- No live games were run. Every calibration value (drone schedule, floors, spine timings, AI prior, base-trade ratio, insurance counts) is untested in play.
- How the AI reacts to base trades and remote extractors is unknown; with full map vision it may clear them quickly.
- A maxed army can still cycle between attack and retreat.
- Lurker/Burrow play is deferred.
- There is no Critic postmortem this round, so `feedback_response` is empty.
