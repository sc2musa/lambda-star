# stage2-run1-gen4 (solo_agent, decision: plan + candidate)

**Strategy:** Keep the parent `stage1-league1-gen5` byte-identical until the home position collapses. That preserves the seed-8 win and the safe/greedy openings. Collapse means a resource base is lost under pressure, home is overrun at ≥2x for 6 s, or no resource base is left. On collapse, a sticky survival layer takes over:
- Exile drones go to 6 remote anchor bases and build 2 extractors at each.
- A refuge Hatchery is built at the safest anchor.
- Exiles flee threats and rebuild elsewhere.
- While home is hopeless, the army stops feeding the home fight. It diverts to the enemy base farthest from the enemy army and rallies at an anchor.

In greedy-origin games, 2 insurance anchors are placed from 7:00.

**Goal:** At least 2 lost seeds reach the 2,400 s limit (0.5 each), with seed 8 not regressed.

**Evidence:**
- Parent record is 1–7. All losses end 1–2 min after the last base falls.
- gen1 and gen2 regressed seed 8. gen3 tied.
- Replaying the parent through its own trace reproduces it exactly.

**Verified offline:**
- Loads with code_policy.
- Seed-8 traces show zero intent differences over 2,581 ticks.
- Other traces first differ only at insurance (420 s) or at survival activation (596/648 s).
- Tick time: p95 ≤ 2.25 ms.
- state_growth stays flat at 11–40 KB.
- 25/25 behaviour tests pass, including trigger, anchors, geyser builds, stable flee, refuge, diversion and bounded state.

**Not verified:**
- No live SC2 game was run.
- The AI's response to dispersed structures is unknown.
- Pathing for exiles and diversions is not queried.
- The attack/retreat cycle while the enemy sits on the army is a known risk.

Files: plan.json, policy.py, root.json, proposal.json, static_validation.json, tool_journal.json.
