# scratch1-run1-gen8 (solo, parent scratch1-run1-gen6)

Decision: **candidate**. Files: plan.json, policy.py, root.json, proposal.json, static_validation.json, tool_journal.json.

## Finding
- The parent won 22/24 games. It lost only the two CheatInsane games, 07 and 15.
- Only those two games show a visible enemy army of at least 40 POWER before 7:30: 46.0 at 365 s in 07, 46.4 at 341 s in 15. Every other parent game stays at or below 34.4 until 450 s.
- Both losses followed an attack into the larger AI army:
  - 07 at 7:20: lost 1575 vs 875 killed.
  - 15 at 11:00: lost 4900 vs 3300 killed.
- The AI's next wave then broke the depleted army.
- The one home fight behind Spines and Queens (15, 8:56) traded 5225 killed vs 2225 lost.
- gen7 tried drone-first under the broader strong-enemy flag. It lost its 9:00 fights in both games and also lost 06 and 14.

## Change (F1–F9, all inside the new posture)
A sticky "overmatch" posture (F1) turns on at that 40-POWER signal. Under it:
- **No attacking into the stronger army (F2).** A running push is pulled back. The army attacks only when the stronger condition holds:
  - maxed (190+ supply) with at least 1.2× the largest enemy army seen in the last 180 s, or
  - countering right after a crushed wave at 185+ supply.
  - A posture attack retreats once it has lost 30% of its peak power.
- **Spine walls (F3/F4).** Every forward base gets Spines, starting at 3 and adding one per 60 s, up to 7 at the front base and 4 at the others. The army holds behind the nearest walled base.
- **Tech first (F5).** A new leaf, priority_technology, funds Lair and upgrades before construction.
- **Economy (F6).** Each ready Spine counts as 1.5 army supply in the army floor, and surplus gas moves to minerals.
- **Queens (F7):** up to 12.
- **Lurkers (F8/F9).** A Lurker Den, Hydralisks morphed into Lurkers, and a lurker_control leaf that burrows them behind the front wall.

Everything else is the parent's code.

## Verification (offline only; no live games)
- **Identity:** replaying all 24 parent traces, the 22 games without the signal produce identical intents on every tick. 07 and 15 diverge only from the posture tick.
- **Synthetic checks:** 40/40 pass. Two policy bugs were found and fixed along the way:
  - a function read `idx['overmatch']`, which could raise if it ran before `observe`;
  - a maxed posture attack did not retreat.
- **State and speed:** state stays at or below 7 KB; ticks average 0.5–1.0 ms, worst 4.8 ms.

## Risks and limits
- Lurker morph and burrow have never run in a live game.
- The fortress may still fall to the AI's Hive tech (Brood Lords, Vipers, Ultralisks).
- A 40:00 time limit scores 0.5. Selection needs both 07 and 15 to improve, and no other game may regress.
