# stage2-run2-gen1 (solo): Roach/Ravager timing with sustained pressure

**Decision:** plan + candidate. Edited from `stage1-league1-gen5`.

## Why
- The parent went 1-7 against CheatInsane Zerg. Six losses were each decided by one home fight at 8:07–10:16 against an army 1.5–2x ours.
- In 4 games the army never entered the enemy half (`peak_army_in_enemy_half` 1/1/1/5). The traces show the army gathering at home from 0 s to 485–510 s with no attack.
- In the replays, the AI's roach builds had about 6 Zerglings, 3 Roaches and 2 Queens at 4:00, and about 12, 8 and 2 at 5:00. After that the AI's army grows faster than ours.
- The parent opened late: Pool at 2:02–2:04, Roach Warren at 2:55–3:13. It banked 200–640 gas with almost no minerals at 3:00–5:30.

## What changed (plan.json S1–S8)
- **S1 opening:** natural Hatchery at 15 drones; Extractor once it is placed; Pool at 16 drones; Roach Warren when the Pool finishes, before the second Queen.
- **S2 economy:** drone caps 28 / 34 / 44 / 58 / 70 by stage. Second gas at 22 drones, third at 30. Gas band [200,100]. Third base 45 s after the first wave.
- **S3 production:** Roaches first from 24 drones until the wave; 2 Ravagers before launch and about 20% after. Army and drones alternate through a persistent turn counter.
- **S4 attack doctrine:** stages go build_up → timing → pressure / hold.
  - First wave: 12 Roach-equivalents from 3:45, 8 from 4:45, anything from 5:45. Remembered enemy strength does not gate it.
  - Pressure waves: a forward rally point; re-attack when favourable, after a stale timer (40 s) or a forced timer (90 s).
  - Before contact, a clearly stronger enemy is not engaged; the commit window starts at contact.
  - The army retreats when it falls below 45% of its peak supply, even with no enemies nearby. Two retreats within 120 s start a 75 s hold with front spines.
- **S5 targets:** the enemy natural first (a map fact, no scouting needed); remembered townhalls next. A weaker army picks bases away from the enemy army.
- **S6 tech:** Lair after the wave, then Glial, +1 missile, Hydralisk Den.
- **S7 defence:** aggression detection now includes Banelings and drops the early-Warren trigger. Natural spine, extra Queen, defend-then-counter.
- **S8 cleanup:** removed the mirror/safe/greedy branches and the anti-scout code. Ledger, construction, workers, Queens, scouting and micro are kept from the parent.

## Checks (offline only, no games launched)
- The loader accepts the bundle and every referenced name resolves. 28/28 unit checks pass (launch thresholds, campaign transitions, re-attack reasons, retreat reasons, targets, schedules).
- I wrote a rough simulator; its fights are approximations, not predictions. Results:
  - **Scenario A:** Pool at 98 s, Warren 161 s, first Roach 226 s, launch 285 s with 12 Roaches + 2 Ravagers. Lair 361 s, Glial and +1 at ~375 s. 12–25 army units in the enemy half from 6:00.
  - **Scenario B (Zergling/Baneling rush):** spine at 202 s, rush defended, wave at 306 s.
  - **Scenario C (stronger enemy):** the wave retreated when the fight was clearly lost, regrouped and re-attacked; the 8:00 push was fought; no fast attack/retreat oscillation.
  - **Scenario D (25 minutes):** 6 enemy townhalls destroyed; state stays at 22 KB.
- Replaying all 8 recorded games' observations through the new policy: no exceptions, 0.8–2.4 ms mean per tick, state bounded (seed 2: 9–31 KB over 31 minutes).

## Risks and open items
- If the wave fails, the 6:00 economy is weaker.
- The parent's only win was against a ling/bane opener; that game could regress.
- Reinforcements walk across the map in small groups and can be intercepted.
- All thresholds are untested in real games.
- Falsified if, in 5 of 8 games, the wave loses more than twice the value it kills without destroying a townhall or 10 drones.
