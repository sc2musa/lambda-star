# Planner response: stage1-multi-nocritic-gen3 (parent initial)

Decision: **plan**. There is no Critic postmortem in this no_critic round, so `feedback_response` is empty. There are also no prior review issues.

## What the evidence shows
- **Parent results:** 2 wins (seeds 3 and 8), 4 losses, 2 time limits. **stage1-multi-nocritic-gen2:** 0 of 8, with 4 paired regressions.
- **Fights are lost mechanically.** Between 74% and 90% of unit-targeted attacks name an enemy outside the attacker's weapon range. The cause is that `choose_weapon_target` sorts by unit type before distance. The army also retreats mid-fight after a 20% HP drop or 2 s below a 0.85 ratio, and it moves instead of shooting while regrouping. Maxed armies lost home fights by 2:1 to 3:1 (01: 12425 lost vs 5200). gen2's Infestor-first targeting made this worse.
- **One-base roach all-ins kill the parent by 8:00** (seeds 6 and 7). gen2's "natural absent at about 145 s" read did separate the 3 aggressive seeds from the 5 standard ones. However, its weak tier expired at 285 s, before the attack arrived, and a spine built first delayed its Roach Warren to 3:43.
- **Long games leak resources:**
  - 45–90 Overlords die per long game on scouting duty.
  - Expansion stops at 4 bases while the AI takes 12.
  - Bases mine out by 30–33 min while banks of 8–28k sit unspent.
  - The army never adds a Hive-tier unit against the AI's Ultralisks, Infestors and Brood Lords.

## Plan (keeps the parent's working opening, macro, roach/hydra core and defend-then-counter play)
- **C02:** target only enemies within weapon range; otherwise attack-move to a point; keep the current target while it stays in range.
- **C03:** decide whether to commit or disengage based on the force ratio, with hysteresis. Never retreat near our own bases. Regrouping units defend themselves, a retreat turns into a fight if the enemy follows, and a won home defense triggers an immediate counter-attack.
- **C04:** read the all-in from Overlord #1 at the enemy natural, Roach Warren timing, early Roaches or Zergling counts. Respond with the Roach Warren first, continuous roaches, then spines and 3–4 Queens. Release only on evidence, then punish.
- **C05:** after 4:00, Overlords stay in our half and Zerglings scout the enemy side; research Overlord speed; supply production gets priority when the cap drops.
- **C06:** take 5–6 bases, replace a depleting base earlier, use the bank for static defense and a macro Hatchery.
- **C07:** at Hive, add an Ultralisk Cavern, Ultralisks, Chitinous Plating, Anabolic Synthesis and melee upgrades; relax the upgrade gates.
- **C08:** at max supply, launch an attack to trade armies, with a launch forced after 150 s of inactivity.
- **C09:** port gen2's state pruning, which measurably cut state size and tick time.
- **C10:** Lurker, Infestor, Viper and Brood Lord play is deferred.

## Checks for the next games
- Out-of-range targeting below 15%.
- Big-fight loss ratio of 1.3 or better.
- The all-in read fires in the all-in seeds and in at most 1 standard seed, and the natural survives past 6:00.
- 25 or fewer Overlords lost per long game.
- At least 5 bases at 20:00.
- An Ultralisk Cavern by about 17:00.
- After maxing, at least 40% of samples with half the army in the enemy half.
- At least 3 wins and no regression in seeds 3 and 8.

Falsification conditions and regression risks are listed in plan.json.

## Interface gaps (with fallbacks)
- Weapon ranges and cooldowns: not observed, so the plan uses a constant table.
- Ability availability: not observed, so the plan uses energy checks and cooldown locks.
- Creep and pathing: not observed, so structures are placed within 8 cells of a Hatchery.
- Enemy upgrades: not observed, so none are assumed.
- Intent acceptance: not reported, so it is confirmed on later ticks.

The Overlord speed research ability (1223) and the Ultralisk, Chitinous and melee IDs were verified in ids.json.
