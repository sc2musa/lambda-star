# patch5017-run2-gen4 (solo: plan + candidate)

**Decision:** plan + candidate. Editing parent: patch5017-run2-gen2.

## Finding
The previous candidate gen3 kept the parent and added responses to scouted timings: a hard alert on an early Ravager, all-army macro under it, and an army floor after an early Hydralisk. These won the parent's losses in seeds 4 and 36. It also added an anchored core defence that applied in every game, and that change caused both of its regressions. I replayed the recorded observations through the policies and compared their intents:
- **Seed 11:** the first action that differs from the parent is an anchor with no signal at 233.6 s. That game went on to a 6:26 loss; the parent won it.
- **Seed 34:** the armies were identical at 7:00. gen3 then switched to the anchor at 428 s, in the middle of a running fight (28.4 of 40.4 weight engaged, visible threat 50). It lost 6700 against 1850. The parent won the same fight 3350 against 2350.

## Changes
- **z4-C1:** the anchor is used only after a confirmed timing signal (hard alert or early Hydralisk wave).
- **z4-C2:** the anchor is not entered while the visible enemy main body is already fighting a real army.
- **z4-C3:** gen3's z3-C1, z3-C2 and z3-C4 are kept exactly as written.
- **z4-C4:** identity (root name `patch5017-run2-gen4`).

Everything else is the parent's behaviour: opening, economy, tech, composition, attack gates and late game.

## Verification (offline only; no SC2 games)
- **Loader:** `code_policy` loads the files; all 42 parent UNIT_TYPES are kept.
- **Shadow replay of all 40 recorded traces:**
  - 12 games are identical to the parent's intents end to end (01, 05-14, 16, including the seed-7 time limit).
  - 5 games are identical to gen3's intents end to end: seeds 4, 5, 22, 36 and 37, all gen3 wins, two of which the parent lost.
  - 3 games take new paths: seed 1 from 553.9 s (lost by both earlier policies), seed 34 from 428.2 s (the refused anchor) and seed 3 from 404.3 s (won by both).
  - No game raised an exception.
- **Behaviour checks:** 22 of 22 pass, including fixtures from the recorded traces at seed 11 @233.6 s, seed 34 @428.2 s and seed 36 @337.5 s and @539.6 s.
- **State growth (40-minute game):** mean tick 2.8 ms, worst 10.3 ms, state 13-34 KB and bounded.

## Expectation and risks
- If the next games use the same seeds, game step and version, identical intents should reproduce the recorded results. That gives +2 (seeds 4 and 36).
- Seeds 3 and 34 could regress, and seed 1 is a fresh attempt.
- On unseen seeds the change rests only on the tactical argument.
- Seed 1's post-alert fight at the third and seed 7's stalemate are deferred (plan P3 and P4).
