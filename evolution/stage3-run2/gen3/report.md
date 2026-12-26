# stage3-run2-gen3

Candidate ready for games. No SC2 game of it was run.

**Strategy:** the parent (13-2-1) is kept wherever it wins. Four gated changes address its three non-wins.
- **W1:** scouted unit counts identify Roach-first openings and Zergling masses.
- **W2:** gen2's wave package is used only in Roach-first openings (it won both) and after Zerglings seen before 2:50.
- **W3:** against Zerglings seen before 2:50, eight Zerglings come before the Warren, spine and Overlord surplus.
- **W4:** in a gas-limited game still undecided at 22:10, upgrades and gas are paid first, raids start from a smaller army,
  and Zergling squads attack Drones away from the enemy army.

**Checked offline**
- All 32 recorded traces replay without errors. Decisions equal the parent's in 12 of its 13 wins (00-07, 10, 13-15).
  In matches 08 and 11 they equal gen2's, which won both.
- Only matches 09 and 12 would be new games on these seeds.
- Opening order, stall latch, run-by control, upgrade reservation and state size passed synthetic or replay checks.

**Limits**
- Games are deterministic given the decisions, so results on seeds 700900001-16 would mostly repeat recorded games
  and overstate strength on new seeds.
- The run-bys and the new Zergling-first order are untested live; their thresholds are calibration values.
- The adapter raised `KeyError: 4135` in match 05 of gen2 for an order with an unknown ability id. This needs an
  adapter fix and can still invalidate a game.
