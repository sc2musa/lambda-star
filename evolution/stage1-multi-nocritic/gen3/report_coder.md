# coding_agent: stage1-multi-nocritic-gen3 (implement, revision 0)

**Decision: candidate.** The policy is edited from the parent initial and uses the same 7-leaf parallel tree in `root.json`.

## What was implemented
| Change | What it does | Main functions |
|---|---|---|
| **C01** | Identity set to stage1-multi-nocritic-gen3; parent tree and metadata kept | — |
| **C02** | Picks targets only within weapon range (tier, then HP, then distance) with a 1.2× overkill budget. Keeps a target while it stays within range + 1, but a Baneling within 4 takes over. Units with nothing in range attack-move to a point instead. Ling surround now applies to Zerglings only. | `choose_weapon_target`, `in_weapon_range`, `attack_move` |
| **C03** | M04 commit/hold/disengage (never retreats within 30 of a townhall). A regroup that is attacked switches to defend. A chased retreat turns into a fight after 4 s (M06). A won defense triggers a counter-attack. | `engagement_decision`, `select_army_mode`, `retreat_conversion`, `update_defend_episode`, `counter_launch` |
| **C04** | S01 Overlord read of the enemy natural, plus all-in evidence (a)–(e) that stays latched. While latched: Roaches from larvae, 22 workers, 1 gas, no tech, 3–4 Queens, a Spine at the natural, all units in the home role. Release rules (i)–(iii), plus fallback (iv). | `update_allin_read`, `allin_defense_production`, `allin_static_defense`, `overlord_natural_scout` |
| **C05** | After 4:00, Overlords hold posts within 45% of the lane and leave when anti-air is near. Zergling scouting schedule, Overlord speed research, urgent supply. | `overlord_post_actions`, `schedule_ling_scouting`, `manage_supply` |
| **C06** | 5th/6th bases (after 13:00 or when maxed), two bases in flight at a 2000-mineral bank, early replacement of depleting bases, fewer gas workers when gas is banked, bank-funded statics and macro hatcheries. | `growth_expansion_due`, `evaluate_replacement`, `bank_spending` |
| **C07** | Ultralisk Cavern after Hive; Ultralisk / Hydra / Roach / Ravager shares; Chitinous Plating, Anabolic Synthesis, melee upgrades; relaxed missile/armor upgrade gates. | `next_technology`, `late_army_type`, `research_eligible` |
| **C08** | Launch when maxed and trade, anti-stall launch, remax priority. | `max_trade_launch`, `remax_active` |
| **C09** | State pruning and an observation index. This round also stores only the fields that are later read in `engagement_history`, which lowered the peak state on game 00 from 621 KB to 465 KB. | `prune_*` |
| **C10** | Deferred as the plan says: no Lurker, Infestor, Viper, Brood Lord or burrow. | — |

## Checks actually run
- **Load and static validation:**
  - The bundle loads with `code_policy`.
  - Every unit, upgrade and ability ID is in `ids.json`.
  - No call to an undefined function (see `static_validation.json`).
- **Synthetic behavior suite: 76/76 assertions pass.** It runs multiple ticks on real AcropolisLE observations from game 03, modified per test. It covers:
  - targeting and hysteresis
  - M04, M05, M06 and M07
  - setting, clearing and releasing the all-in read, and the responses to it
  - S01 and S02 Overlord behavior
  - urgent supply and Overlord speed
  - the Cavern and Ultralisks
  - expansion and the bank
  - max-and-trade launches and remax
  - 3000-tick pruning with unit deaths, scout-task churn and version changes
- **`state_growth.py` on game 00:**
  - 6721 ticks, mean 51.9 ms, worst 190.5 ms.
  - State peaks at 465 KB and no key keeps growing.
- **Replays of recorded parent observations.** These are not causal: our orders were never executed.

| Game | Result |
|---|---|
| 01 | p95 40 ms; 35/798 unit-target attacks were out of range (the parent had 716/961) |
| 04 | all-in read set at 230 s by (e) and released at 331 s by (i) |
| 05 | all-in read set at 200 s by (b) |
| 00/01/02/03/07 | the read never set |

## Interpretations and limitations
- **Weapon ranges** come from a constant table, because the observation does not include them. The plan's "+1 weight per enemy upgrade" is not implemented, because enemy upgrades cannot be observed.
- **Choices I made where the plan left room:**
  - The M04 band replaces the parent's pre-commit ratio < 0.85 rule.
  - I added release fallback (iv) at 480 s so the read can't stay latched forever.
  - At most 2 bank macro hatcheries.
  - Overlord posts start at 240 s.
- **No live SC2 game was run.** Evidence (a), the enemy natural missing, was only exercised in synthetic tests.
