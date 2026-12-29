# patch5017-run1-gen3 (solo, parent patch5017-run1-gen1)

**Decision:** plan + candidate.

**Strategy:** the parent's macro, late game and unit control are kept (15 wins, 4 losses, 1 time limit vs CheatInsane Zerg). Three of its four losses (00/18/19) were the AI's Roach/Ravager timing, which the parent saw only at 280-320 s.

## Changes
- **R1 — earlier warning.** The Roach/Ravager timing is now predicted at 165-179 s, as an inference rather than a confirmed fact.
  - It fires against a hatch-first opponent when 6+ distinct Zerglings are seen, the early peak is ≤ 8, and no Roach, Baneling or Baneling Nest has been seen.
  - This opens the parent's existing window response about 2 minutes earlier.
  - In a predicted window the third extractor waits for 30 drones and the extra Queens wait until 240 s.
- **R2 — spines.** In a predicted window, the natural gets 2-3 spines from 250 s.
- **R3 — creep hold.** In a predicted window, when our defenders weigh less than 1.3× the threat, the army holds 4 in front of the natural. It fights only enemies within 14 of that point and pulls back units that chase farther out.
- **R4 — remembered-army guard.** Before 10:00, a threat at an outlying base also triggers a brace if a much larger army was seen near it in the last 30 s (taken from gen2).
  - This never fires on any of the 20 recorded games, so **09 is not addressed** (P2 deferred).
  - I dropped the `approach_allowed` and enemy-estimate variants because in replay they changed decisions in games the parent won.
- **R5** — identity, docstring, and new scalar state only (`flags.roach_predicted`, `flags.early_ling_peak`, `natural_hold`, `counts.creep_holds`).

## Checks (offline only; no games were run)
- The policy loads with `code_policy`: 42 UNIT_TYPES kept, and all mapped functions exist.
- **Behaviour suite: 50 of 50 pass.** It covers prediction cases, the gas/Queen gates, spine timing (first build intent at 254.6 s in 18), a multi-tick creep-hold test with unit deaths and a chasing unit, the R4 brace with a negative control, and three full games run end to end.
- **Replay comparison with the parent (20 recorded games, up to 15:00):**
  - Only 00/18/19 behave differently, first at 210/226/212 s.
  - The other 17 games produce identical commands.
  - Tick times are the same as the parent's.
- **State size (`state_growth.py` on games 12 and 19):** stays bounded at 38 KB or less, with a worst tick of 10.3 ms.

## Limitations
- After the first difference, the replay still feeds the parent's game observations. So whether the earlier Queens, Roaches and spines actually show up in-game is only predicted.
- The prediction separates the builds by only 7-12 s in these 20 games.
- When the hold starts, units may have to retreat under fire.
