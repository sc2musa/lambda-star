# stage1-league2-gen4 (solo, editing parent stage1-league2-gen3)

**Decision:** plan + candidate. Files: `plan.json`, `policy.py`, `root.json`, `proposal.json`.

## What the evidence showed
- **Computer games:** the parent won 7/8. The only loss is seed 7 (06), a 4:47 AI Roach/Zergling timing.
  - At 284 s the army engaged a ling vanguard about 21 from the natural. The 9 Roaches the Overlord had seen at the enemy natural were not counted.
  - Spines and Roaches were then lost piecemeal.
  - Droning stayed blocked until 484 s by a 150 s rush window, although the enemy had left our half by 393 s.
- **Self-play and league losses:** every one follows one pattern: attacking at parity into the opponent's Queens and Spines, or into an incoming army. The parent:
  - attacked on a pure time prior (sp03-p1 589 s),
  - attacked into a visible incoming army (655 s),
  - counter-attacked when the enemy had only withdrawn (737 s; lg00-p1 at 10:37).
- In the fight tables, the defender wins on its own side.

## What changed (plan C01-C07)
- **C01:** a target-aware enemy force. It counts:
  - remembered army without fast decay,
  - enemy Queens,
  - remembered Spines at the target,
  - and discounts the time prior by kills inferred from enemy units vanishing in our sight.
- **C02:** the parent's attack margins (1.15 / 1.0) applied to that force. Supply 180 and army 110 fallbacks are kept, plus a new anti-draw trigger after 25:00.
- **C03:** one staging regroup 24 from the target per launch. It releases on cohesion, a 12 s dwell, a 50 s timeout or contact.
- **C04:** counter-attack only after inferred kills ≥ max(6, 0.4 × peak threat) and a 1.1× advantage.
- **C05:** home defense anchored on Spines and Queens.
  - Remembered threats count when deciding whether to fight outside a base.
  - Engagement factors: 0.8 inside a base, 1.3 outside after 7:00.
  - Hold-mode units react within 9.
  - Approach hold at 0.6×.
  - Extra Queens post at the natural under early aggression.
- **C06:** recovery starts once the enemy has left our half (no stale rush window), and a third natural Spine is ordered against a Roach timing.
- **C07:** bounded state: the kills list is pruned to 180 s; stage and defend_since are scalars.
- **Kept from the parent:** opening, macro, tech, composition, scouting routes and hunting.

## Verification (offline only; no SC2 games were run)
- The loader accepts both files.
- Full-tree replay of all 48 evidence traces: no exceptions, and tick time matches the parent (p95 1.6–4.1 ms).
- `state_growth.py` on the 35-minute match: state stays 3–26 KB and no key grows over time.
- 27/27 synthetic multi-tick fixture checks pass.
- On the seed-7 trace:
  - the army holds at the Spine anchor at 285 s and engages at 290 s, inside the natural;
  - recovery starts at 410 s (parent 484 s).
- Open-loop first attacks against the AI match the parent's timing in 5 of 7 won seeds. They come later in seed 04 (+90 s) and seed 05 (+17 s).

## Risks and limits
- The new thresholds are calibration values.
- Inferred kills are an inference, not observed deaths.
- The changes' effect on actual fight outcomes is untested until games are played.
