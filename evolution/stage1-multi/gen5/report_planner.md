# Planner response: stage1-multi-gen5 (parent stage1-multi-gen1)

Decision: **plan**. Opponent: built-in Harder Zerg, default build, on AcropolisLE.

## Strategy
Win the mid-game tempo war:
- Pool-first two-base opening, then a third base with Lair, building a Roach/Ravager/Hydra army.
- First dominance launch at about 7:00-8:00 with at least 40 army supply and at least 1.5x the remembered enemy army.
- Relaunch every 70-160 s, trading armies and denying enemy expansions.
- Against early aggression (the HIGH branch), hold with 18-22 Drones, then counterattack.
- Long games use the gas ladder, Hive/Ultra tech and base strikes after 15:00.

## What is retained and what changes (evidence)
- **Retained:** the parent opening, economy ladder, composition, retreat/regroup and end_game. They won 7 of 8 games, and macro analysis 1 shows the opening is not the problem.
- **K1/K2:** port gen4 C1 (HIGH Drone ledger) and C2 (per-tick counter window). This fixes the seed-7 loss (F13 → F14), and seeds 5/6 stayed wins (F10, F12).
- **K3:** keep the parent dominance rule with no 50-supply floor (F04, F06). The first launch prefers an enemy Hatchery still under construction, found by a third-base scout check at 6:30-7:20 (F05).
- **K4:** a lone scout no longer counts as pressure or makes a base unsafe (F17, R3).
- **K5:** no Infestor-triggered Pit (F18). The Pit/Hive is reserved at a real late economy (from 11:00, at least 80 army supply) without the parent's unreachable gas margin (F15). The Ultralisk Cavern needs at least 80 army supply.
- **K6:** gas ladder 7-8, replacement of depleted geysers, worker target 72. There is no mineral filler (F06, F19).
- **K7:** after 15:00, a launch becomes a base strike when the remembered enemy army is stronger. It hits the enemy base farthest from that army and aborts earlier. A 180 s no-launch watchdog prevents defend/gather loops (F04, F19).
- **K8/K9:** extra logging for the Critic; identity is stage1-multi-gen5; the CR-1/2/4/8/9 fixes are kept; C3, AD11 and the filler are explicitly not ported.

## Critic recommendations
All five are marked implement:
- **R1:** K3 and K2.
- **R2:** K5.
- **R3:** K4.
- **R4:** K7 and K8, covering part 1 only. The filler runby squad and the forward-Hatchery stop are deferred, with reasons in the plan.
- **R5:** K1 and K2.

## Caveats
- K7 and the gas ladder are untested in games.
- Thresholds marked calibrate are starting values.
- The parent is 7/8 on this seed set, so the paired rule may score a correct plan as tied.
- No games, other agents or network were used.
