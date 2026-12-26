# scratch2-run1-gen3 (solo plan + implementation)

**Decision:** candidate, edited from `scratch1-run2-gen8`.

## Findings
- The parent won 10 of 24 games against CheatInsane Zerg. 13 of its 14 losses were collapses: early raids, or the AI's maxed push at 8:30–10:00. In those games the defense stayed "hopeless" for 14–60 s, then the parent lost one base after another, with 19–41 drones dying in the first push. Game 20 was a late gas deadlock: gas stayed off for 810 s and the army became 130 Zerglings.
- The two previous attempts changed early behavior in every game. They lost 5 and 8 parent wins, against 2 games gained each time.
- The game appears deterministic. Parent and gen2 traces of the same seeds have identical observations until their intents first differ. Replaying the parent over its own trace reproduces every intent.

## Plan (plan.json S1–S6)
Everything the parent does is kept unchanged until one of these triggers fires:
- **S1 crisis trigger:** between 5:00 and 15:00, a defense that stays hopeless for ≥ 14 s, or the loss of a resource base. On the recorded traces this happens in 13 losses and none of the wins. The crisis ends after 45–120 s of calm, or at 180 supply.
- **S2 anchored defense:** the army holds a point in front of the natural with a 13-range leash. It fights a threat at another base only with ≥ 1.3× local power. No attack waves; lurkers burrow on an arc in front of the anchor; spare queens join.
- **S3 drone evacuation:** drones leave bases whose visible enemy ground power exceeds the defenders. Worker assignment, transfers and gas skip those bases.
- **S4 crisis production:** larvae make army before drones (drones only below 24). Queen target rises to ready halls + 4. The anchor gets 4–8 spines (surplus drones become spines) and a spore against air. Tech is limited to Pool/Warren/Lair/Hydra Den; no research and no new bases during the crisis.
- **S5 gas deadlock release:** gas mining resumes after 100 s continuously off, and the float rule can't switch it off again for 60 s.
- **S6 state cleanup:** the new state collections are pruned to live bases each tick.

## Verification (offline only; no games)
- **Loader:** loads cleanly; the parent's `UNIT_TYPES` are retained.
- **Replay of all 24 parent traces:** all 10 wins give zero intent differences over the whole game. All 14 losses diverge: crisis in 13, gas release in game 20. No exceptions; worst tick 20.1 ms; final state ≤ 21.5 KB.
- **Behavior checks:** 39 of 39 pass (`static_validation.json`).
- **Robustness on the 24 gen2 traces:** no exceptions.
- **`state_growth.py` on the two longest games (08 and 21):** state stays bounded.

## Risks and limits
- Zero regressions depends on the engine being deterministic for identical commands. I inferred that from the traces; nothing guarantees it.
- Whether crisis mode actually converts losses is untested. A maxed 2× army may still overrun the anchor.
- The 14 s threshold is fitted to these 24 seeds, with a 2.6 s margin over the longest hopeless span in a win.
- No terrain or choke query is available, so the anchor is placed relative to the natural hatchery rather than at a ramp.
