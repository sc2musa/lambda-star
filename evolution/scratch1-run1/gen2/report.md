# scratch1-run1-gen2 (solo: plan + implementation)

**Decision:** candidate. `plan.json` (changes C1–C8), `policy.py`, `root.json`, `proposal.json` and `static_validation.json` are in OUTPUT. No SC2 game was run in this call.

## Evidence
- Parent `scratch1-run1-gen1` won 18/18 games from Medium to CheatVision and lost 6/6 to CheatMoney and CheatInsane.
- Four cheat losses (06, 07, 14, 23) were decided by the enemy's 8:30–10:30 push. The policy fought whatever units were near an outer base. In 06, 12 units engaged a 20–26 unit wave while reinforcements were still at the natural; drones stayed in the fights (22: 31 drones lost).
- Two cheat losses (15, 22) lasted about 30 minutes, then income collapsed:
  - Depleted extractors kept counting toward the gas goal, so gas mining fell from 24 workers to 6 or 0.
  - Zerglings were banned once Banelings were seen, so 3,000–8,600 minerals and 35–83 larvae sat idle.

## What changed (parent behaviour retained elsewhere)
- **C1:** only extractors that still hold gas count toward the gas goal. Late game takes up to min(2 × bases, 10) geysers.
- **C2:** gas-blocked larvae fall back to Roach, then Zergling (allowed with Banelings once 600 minerals are banked). Queens go +2 when gas-starved. Fixed a parent budget bug: a negative gas or supply reservation blocked gas-free units, including Overlords.
- **C3:** the defense acts only on gathered, local strength. The army holds at a staging point in front of the main or natural and engages at 1.0× the threat's power (0.7× hysteresis, 0.5× at the core). If the whole army is at least 1.5× the wave, it engages directly, as the parent did.
- **C4:** drones leave bases they can't hold and are not sent back while the threat remains.
- **C5:** strong-opponent flag, set by a single view of enemy army power ≥ 45 or by a lost defense. It brings a 150 s enemy memory cleared by our own sight, no blind re-attack on a timer, retreats even when maxed, and a 40 s counterattack window after a won defense.
- **C6:** under that flag, 2–3 Spine Crawlers at the forward base plus one at the natural, and +2 Queens.
- **C7:** under that flag, Lurker Den and Lurkers (up to 8) with burrow/unburrow control.
- **C8:** all new state is pruned and bounded.

## Checks run (offline only)
- Loader and ID validation pass.
- All 24 parent traces replay without exceptions: p95 tick ≤ 2.4 ms, state ≤ 8 KB.
- `state_growth.py` on match 22 shows bounded state.
- 54 behaviour assertions pass, including a 70-tick movement simulation of the defense. That simulation found and led to fixing a staging-boundary oscillation.

## Risks
- The strong-opponent flag also fires in some Harder and CheatVision games, so those wins may come later.
- Lurker commands and the calibration values are untested in live games.
- Holding can give up an outer base.
