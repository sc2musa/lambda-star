# scratch2-run1-gen7 (solo, parent gen6)

Decision: **candidate**. plan.json (changes K1-K4), policy.py, root.json and proposal.json are written.

## Strategy
The parent's full plan is kept for all signature-free and roach-timing games; its 14 wins replay intent-identically offline. Only states recorded exclusively in parent losses change:
- **K1 punish doctrine** (early banelings or a ling flood, seeds 08/12/22, lost by gen4/5/6):
  - The gen6 defense runs until 5:00.
  - Then a drone-capped (32) roach/ravager force attacks from 5:30 (forced at 6:40), with no Lair/Evo/research.
  - The gen5 army stage resumes at 8:30 or after 2 failed waves.
- **K3 early crisis**: a hopeless defense with an unsafe resource hall at 8:00-11:00 enters the crisis anchor at once. The recorded traces show this only in losses, at 530-614 s; in wins it first happens at 676 s or later.
- **K2 reinforced crisis**: applies to non-fortress crises and fortress crises before 11:40. It adds 6 + surplus/2 spines (max 12), 2 spores vs air, a 40% lurker share and 1 overseer.
- **K4**: the candidate name, plus fixed timing keys only.

## Checks (offline, synthetic; no live SC2 games)
- The loader accepts the candidate.
- All 14 win traces replay with 0 intent differences.
- Loss traces diverge where the K1-K3 gates predict, and seed 07 is unchanged.
- Open-loop runs of the losses raise no exceptions.
- 29 of 29 behavior assertions pass.
- state_growth on match 21: mean 1.6 ms, worst 14.9 ms, state ≤ 23 KB and bounded.

## Limitations
- The punish timings and crisis thresholds are calibrated from recorded traces and have not been tested live.
- The open-loop replays cannot show how the engine would respond to the new orders.
