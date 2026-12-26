# stage2-run2-gen5 (solo: plan + implementation)

**Decision:** plan + candidate. Parent: stage2-run2-gen1. Opponent: builtin Zerg CheatInsane on Acropolis LE.

## Strategy
- **What decides games:** the AI collects about 1.4-1.8x our income per worker, so a long macro game can't be matched. In the roach-opening games, the only non-losses came after a first wave that killed 14-22 drones and a Hatchery before 7:00:
  - parent, game 01: time limit;
  - gen4, game 00: win.
- **Where the wave falls short:** the parent's 4:48 wave wins the first field fight in every roach game. Then, between 4:45 and 7:00, it spends about 1000 minerals on Drones, the third Hatchery, a third Queen, the Lair and an Evolution Chamber, while 6-12 larvae sit idle. Only 12-15 Roaches reach the fight, and the wave dies in the mineral line to Infestors, fresh Roaches and pulled drones (games 02 and 05).
- **Plan Z1-Z5.** Everything is gated on the opening class `macro`; games classed `unknown` or `aggressive` keep the parent's exact rules.
  - **Z1 – classify the opening** from what we observe by 3:20. A false aggression flag no longer builds a natural Spine, a third Queen, or clamps drones.
  - **Z2 – committed window:** from launch until the wave ends or 7:00, every larva makes Roaches/Ravagers. No drones, third base, Lair, Evolution Chamber, extra Queen or research in that time.
  - **Z3 – kill ledger:** inferred enemy kills, plus a "crippled" latch at 12 workers killed (or a Hatchery and 8 workers) before 8:30.
  - **Z4 – after the window:** if the AI is crippled, the parent's pressure rules apply. Otherwise we consolidate at home:
    - drone targets of 40, 50 and 60;
    - Queens at townhalls + 2 and front Spines;
    - re-attacks only when we beat a benchmark that includes an estimate of the AI army's size.
  - **Z5 – wave micro:** the fight point ignores workers while enemy combat units are near. Drones attacking us in melee get high priority, Infestors/Vipers are chased by at most 3 units, and Ravager bile targets Infestors.

## Verification (offline only; no SC2 games run)
- The bundle loads with `code_policy`; the name is `stage2-run2-gen5` and all 41 parent UNIT_TYPES are kept.
- **Same behaviour in the parent's wins:** I fed the recorded games through both policies. In matches 03/04/07 the candidate's intents match the parent's on every tick, on both the parent's and gen4's traces.
- **Roach games:** the class becomes `macro` at 200 s. The window opens at 285-296 s and closes when the wave retreats or at 420 s.
- **Kill ledger vs replay truth:** 24 inferred kills against 22 real drones lost in game 01; 7 vs 6 in game 02; 3 vs 4 in game 05.
- **Behaviour tests:** 47 of 47 pass. They cover classification, opening and closing the window, production inside the window, both post-window branches, the kill ledger and the micro rules.
- **Performance:** `state_growth.py` on the 40-minute game: 2.0 ms average and 10.6 ms worst per tick, state 5-32 KB with no key that grows with game time.

## Limits
- The effect on combat is untested: recorded observations don't react to our orders.
- Kill inference can't tell a kill from a unit leaving vision at the same moment.
- Roach games are chaotic, so the parent's time-limit game (01) could still end as a loss.
