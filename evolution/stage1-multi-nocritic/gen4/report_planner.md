# Planner response: stage1-multi-nocritic-gen4 (parent initial)

**Decision:** plan. The machine-readable handoff is `plan.json`.

## Situation
- **Parent initial:** 2 wins, 2 time limits, 4 losses.
- **stage1-multi-nocritic-gen3 (same seeds):** 4 wins, 4 losses. It improved 3 pairs (s1, s2, s5) and regressed 1 (s3). The paired rule allows no regressions, so it was not promoted.
- **No Critic this round:** there is no postmortem, so `feedback_response` is `[]`. There are no prior_review issues to resolve.

## What the traces show
1. **Feeding before the max (selected priority P1).** From about 6:00, gen3 sends 24-35 supply "recon" armies into the enemy natural. It commits as soon as 25% of the army is in range of any visible unit, sometimes only 0.5-2.5 enemy supply, and then the AI's 40-90 supply army arrives.
   - In 02-zerg-3 (the s3 regression) and 03-zerg-3, killed/lost by 10:00 was 1375/3075 and 1525/2900.
   - The parent won s3 by holding the AI's 12:17 attack at home (5800 killed vs 3000 lost) and then counter-attacking.
2. **The all-in defense is never carried out (P2).**
   - The read itself is correct on all 8 seeds: it latched at 145-171 s in s6/s7 and never fired in a standard seed.
   - But no Spine Crawler build intent was ever issued in 05 or 06. Drones were capped at 16, leaving 254 gas unspent at 4:00.
   - Roaches chased lings off creep to (106,70), two Queens stayed idle in the main, and reinforcements arrived one at a time. We lost 14 roaches, 8 lings and 2 queens for 17 enemy lings.
3. **Thin standard economy (P3).**
   - We had 24-33 workers at 6:00 against the AI's 39-49, and our third base started at 7:34-8:24.
   - The cause is `worker_target` staying at 28 on two bases, plus a third-base gate that waits for a Hydralisk Den.
   - The AI never attacked our side before 10:57 in any standard seed, so there was room to drone harder.

## Plan in brief
- **Kept from gen3 as-is:** the opening, in-range targeting, regroup self-defense, the all-in read, Overlord safety, the composition and Ultralisks, max-and-trade, and state pruning.
- **C02 (launch discipline):** the 24- and 44-supply launches are removed. The army now launches only when one of these holds:
  - it has an advantage over an enemy-army estimate (remembered enemy units plus a time-based floor);
  - it is maxed;
  - it has just won a defense (counter-launch);
  - the anti-stall rule fires (now needs 60 supply);
  - the time guarantee fires (15:00 or later).
  None of these depend on scouting information, so the army still leaves home without it.
- **C03 (commit check):** the decision to commit counts enemies remembered from the last 30 s, plus an unseen reserve when fighting near an enemy base (not for maxed launches).
- **C04 (all-in defense):** 24 drones, two spines that are actually built and checked by test, every Queen joining the natural fight, roaches held on a leash near the natural on creep, and a fallback to the main ramp if the natural falls.
- **C05 (standard economy):** 38-44 drones on two bases, third base at about 4:30, and an army floor tied to the enemy estimate.
- **C06:** keep the trace and state cleanup.
- **C07 (deferred):** late-game casters and the base-denial squad.

## Untested assumptions (calibration values)
- The time-floor table for the enemy army, built from 8 replays.
- The 1.35x and 1.1x launch margins.
- That an AI with a standard build will not punish the faster droning before about 8:00.
- That the leash and Queen orders work through the adapter. The spine fix must be proven with a synthetic-observation test.

## Interface gaps and fallbacks
| Gap | Fallback |
|---|---|
| No creep, pathing or ramp data | Spines placed by fixed offsets from the natural Hatchery, with retries |
| No ability availability or cooldowns | Energy fields plus cast locks |
| Enemy upgrades and hidden units not visible | Time-floor estimate of the enemy army |
| Adapter results not in the next observation | Confirm by observing the foundation or unit, then retry |
| No death events | Infer losses from tags that disappear |
