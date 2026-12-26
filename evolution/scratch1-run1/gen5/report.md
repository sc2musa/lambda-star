# scratch1-run1-gen5 (solo, parent scratch1-run1-gen1): candidate

## Strategy
The parent won 18/18 games against Medium through CheatVision and lost all 6 against CheatMoney and CheatInsane. In those losses the AI's army roughly doubles between 5:30 and 7:00. The parent attacks at about 7:00–7:20, and later fights at equal power go 2:1 against it.

The new plan has the same hatch-gas-pool opening, with these changes:
- The Roach Warren starts as soon as the Pool finishes.
- A Roach timing army floor applies, and drones are capped at 38.
- Ravagers are morphed from banked gas.
- The first push leaves at 32 army supply, around 5:15–5:45, and keeps getting reinforced.
- The third Hatchery, Lair and first Evolution Chamber wait until the push launches, or until 5:30–6:00 if it has not.

After the push, the parent's macro, upgrades and attack cycles take over again unchanged.

## Changes (C1–C9)
- **C1:** Fixed the stale third-base reservation. The natural's mineral patches are missing for one tick when it finishes, which held 300 minerals for 60 s.
- **C2:** Overlord timing now accounts for waiting larvae.
- **C3:** Fixed gas-budget and production correctness, ported from gen4.
- **C4–C8:** The timing build itself.
- **C9:** Home defense now commits once engaged, instead of flipping back to retreat each tick.

## Verification (offline only)
- The loader accepts the policy, and the open-loop replay of 48 traces raised no exceptions (worst tick 5.0 ms).
- `state_growth.py` shows bounded state.
- 38/38 fixture and simulator assertions pass.
- In the enemy-free simulator the candidate has 32 vs 17 army supply at 5:30 and 36 vs 31 drones at 5:00, and the push launches at 341 s.

No live game was run, so how the push does against a real defense is untested.

## Main risks
- If the push fails, the candidate has a thinner economy at 6:00–8:00 than the parent did.
- The third Hatchery and Lair come later.
- The larva-aware rule may overbuild Overlords.
