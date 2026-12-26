# scratch1-run1-gen4 (solo agent, round 4)

**Decision:** plan + candidate. Parent: scratch1-run1-gen1.

**Evidence.** The parent wins all 18 Medium–CheatVision games and loses all 6 CheatMoney/CheatInsane games. In those losses:
- the first AI wave meets defenders who arrive strung out;
- the army then flees mid-fight to the main, losing 2–4x the value it kills plus 18–40 drones;
- the late game banks 4.6–8k minerals because a negative gas budget blocked gas-free production.

**Strategy.** Retain the parent everywhere except two things:
- **Production fix in every game (C1):** `can_spend` ignores resources an item doesn't cost, depleted extractors are replaced, and production falls back to Roach/Zergling when gas runs out.
- **A sticky `strong_enemy` posture (C2):** set when visible enemy power is ≥30 and ≥1.2x ours after 4:30, or when a defense is lost. Under it:
  - staged, committed home defense with a latch, an abandon rule and a counter window (C3/C5);
  - drone evacuation from bases that can't be held (C4);
  - bastion Spines and 2 Queens per hall (C6);
  - Lurker Den, Lurker morph and burrow control (C7);
  - Ultralisk response and an economy-behind floor (C8);
  - every new state collection is pruned (C9).

**Checks.** All offline; no games were run.
- **Loader and AST:** the policy loads and has no undefined calls.
- **Synthetic fixtures:** 63/63 passed.
- **Recorded replays (9 games):** no exceptions and no invalid intents; p95 ≤ 2.1 ms.
- **`state_growth.py` on the two longest games:** state stays ≤ 9 KB.
- **Shadow comparison of the 14 non-flagged normal games:** attack and defense behave like the parent; the remaining differences come from the production fix.

**Fixes made during verification:**
- **Counter window and memory sight-clearing:** these had moved normal-game attacks 50–80 s earlier. Both now apply only under the strong posture.
- **Lurker burrow:** a Lurker that had just been ordered to burrow could be re-ordered by a later leaf, cancelling the burrow. It is now claimed for 1.5 s.

**Risks:**
- The strong flag also fires in 4 recorded wins (Harder 03/19, CheatVision 13/21). Their offline attack timing matches the parent's, but the live outcome is untested.
- Every strong-posture behaviour is an untested counterfactual until real games are played.
