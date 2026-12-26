# Planner response: stage1-multi-nocritic-gen1 (parent initial)

**Decision:** plan. The full machine-readable plan is in `plan.json`.

**Evidence base.** The parent played 8 games against Harder Zerg on Acropolis: 2 wins, 4 losses, 2 time limits. I used the replay digests, the replay_report timelines, builds and fights, army_activity, and policy-state scans of the gzip traces. There is no Critic postmortem in this ablation, so `feedback_response` is empty. There are no prior_review issues.

## What failed (from the games)
1. **Early all-ins (seeds 6 and 7, both lost at about 8:00).** The enemy went one base into roach and zergling: 9 Roach and 18 Zergling at 5:00. The parent's pressure flag kept switching on and off between 210 and 290 s, so it went back to making drones. It also started a Lair while under attack.
2. **Maxed armies thrown away.** In retreat and regroup modes, `combat_actions` gives plain move orders, so units don't fire while enemies are in contact:
   - seed 5: 59→20 units in 10 s, 5900 lost against 75;
   - seed 2: 59→5 units in 15 s, 12425 lost against 5200.

   The launch gate also kept the army home. After reaching 190 supply, at least half the army was in the enemy half in only 14-29% of samples in non-wins, against 67-78% in wins.
3. **Upgrades behind.** One Evolution Chamber, started at about 7:40, plus heavy research gates: +3/+3 came at 18:06, against the AI's 15:00.
4. **Late expansion and idle money.** The third base came at 7:52-9:30, and the army floated 8-28k minerals while the AI spread to 12 bases.

## Strategy summary
- **Opening:** keep the parent's pool/hatch/gas and Roach Warren timing; it worked.
- **Scouting read by 3:15:**
  - If it shows aggression, a **latched** defense starts: at most 26 drones, 2 Spine Crawlers at the natural, 3-4 Queens, and continuous Roaches. It stays on until 6:00 plus 45 s of quiet. After a successful hold the Roaches counter-attack.
  - Otherwise: third base at about 3:45, about 44 drones at 6:00, and 66 drones on 4 bases by about 9:30. Army floors cover the AI's usual 7:40-8:30 push.
- **Tech:** Lair at about 4:30, then two Evolution Chambers at about 5:00 researching missile and carapace in parallel. Roach and Hydralisk upgrades and Overlord speed follow, then the Infestation Pit, Hive, and +3/+3 by about 15:00. The upgrade table grows to 12 rows.
- **Combat:**
  - Once engaged, the army fights. It retreats only if the force ratio drops below 0.45 *and* average health is below 50%, and never within 30 of its own base.
  - Units are never given plain move orders while enemies are within 7.
  - Before attacking, the army gathers at a staging point, and regrouping is capped at 20 s.
  - It launches on any of: enough army supply, 180+ supply, a won home defense (counter-attack), or a successful early hold.
  - Targets are chosen by threat, avoiding heavily fortified bases and Brood Lords.
- **Late game:**
  - The bank pays for replacement bases and Spine/Spore defense.
  - A 16-speedling base-denial squad hits outlying AI bases.
  - Scouts sweep all expansions.
  - Against Ultralisks, the army shifts to more Roaches and Ravagers.
  - A Brood Lord transition is deferred (change C11) and stays on the list.

## Changes
C01 identity · C02 early-threat latch · C03 opening economy/expansion · C04 upgrade path · C05 combat doctrine · C06 attack launch and targeting · C07 composition, army floors and speedling squad · C08 bank use, bases and static defense · C09 scouting read and expansion sweep · C10 state pruning · C11 Brood Lords (deferred).

## Limits and untested assumptions
- **Not observable in game:** enemy upgrade levels are assumed from the historical replays. There are also no path, creep or cooldown queries.
- **Need calibration:** every numeric threshold above.
- **Untested:** no games were played for this plan.

**Success criteria:** ready_drones_at_600 +5, completed_upgrades_at_600 +1, peak_army_in_enemy_half +5. These support game outcomes; they don't replace them.
