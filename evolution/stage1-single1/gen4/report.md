# stage1-single1-gen4 (solo round 4)

**Decision:** plan + candidate. Editing parent: `stage1-single1-gen2`.

## What the games show
- **The parent wins.** gen2 won 8/8 against Harder Zerg in round 3, and 16/16 counting its round-2 games. In those games:
  - the army leaves home and pushes into the enemy half;
  - every 1-base rush was held.

  I kept the opening, tech, composition, scouting, attack/defend doctrine, micro and abilities unchanged.
- **The failure I found is in the economy.**
  - In all 8 games, 242–375 gas was banked at 5:00 while minerals were at 15–110 and larvae sat idle.
  - At 10:00, up to 799 gas sat beside 85 minerals.
  - The close games were the 1-base-rush seeds 5–7. They had 40–47 drones at 10:00, against 71–77 in the other games, and their first maxed attacks lost the trade.
- **gen3's fixes changed nothing.** It tried a relaunch gate and an army-floor cap; the outcomes and the fights stayed the same.

## Change
- **C1: gas workers follow the gas that is actually needed, by stage.**
  - *Before Lair:* drop to 2 workers per extractor at 150 banked gas and to 1 at 225. Go back to 3 below 100 gas.
  - *During a rush read or home threat:* never fewer than 2 workers, so Roach production cannot run out of gas.
  - *After Lair:* all extractors refill to 3 first, then cut at 350, 650 and 1200 banked gas. Go back to 3 below 200.
  - A cut can only lower the count, and the count only goes back up at the low-gas line, so drones don't bounce between gas and minerals.
  - Only facts the game reports count as "Lair started"; our own unconfirmed order does not.
- **C2: no new Extractor while the existing ones are deliberately under-staffed and at least 150 gas is banked.**
- **C3:** Everything else is the parent's code. It is renamed to gen4, and the only new state is a few single-value fields.

## Checks (offline only, no games)
- The game's policy loader accepts the files. The unit-type list and the behavior-tree leaves are identical to the parent's.
- 39/39 unit tests pass. They cover:
  - each stage's thresholds and the switch to the after-Lair stage;
  - that our own unconfirmed Lair order is ignored;
  - a flickering threat, and a gas bank swinging around a threshold;
  - pausing and building extractors;
  - pulling exactly one drone off gas.
- I replayed all 8 recorded gen2 games through the new policy:
  - no errors, 2.2–2.5 ms per tick on average and 8.6 ms at worst;
  - the first gas cut comes at 171–190 s;
  - the rush seeds use the rush setting with 2 workers per extractor.
- State size follows the number of own units and peaks at about 11 KB in the longest game.

## Not verified
- How strong it plays in real games: no SC2 games were run.
- The gas thresholds are estimates taken from gen2's game records.
- Changing the opening gas staffing alters these fixed-seed games, so the 8 known wins may not replay exactly.
- Under the selection rule this candidate cannot score better than a parent that already wins 8/8 on these seeds.
