# Coding: stage1-multi-gen4 (parent stage1-multi-gen1)

Decision: **candidate**. I built `policy.py` from the parent and applied the Planner's changes C1-C7. `root.json` is renamed to `stage1-multi-gen4`; it is still a parallel root with the same 7 action leaves.

## What changed
- **C1 HIGH ledger.** Ported from gen3:
  - an 18-Drone floor, a 22-Drone hold and the ordered ledger (Queens -> 6 Roaches -> Drones to 18 -> Spines -> Roach floor);
  - Drones 18-22 on 1 of 3 larvae and a spare Queen;
  - soft clear and re-arm, the gas pull with its toggle lock, the Extractor cancel (314) and the SC8 rescout (once per game).
  
  It runs inside the parent's `execute_opening`. gen3's opening reservation, expansion reservation and HIGH third base are not ported.
- **C2 counter window.** `state.counter_window` is a single record that is overwritten in place:
  - It opens at the soft clear or at the hard clear, pauses on a re-arm or a home threat, and closes at hard clear + 60 s or at 600 s.
  - Every tick it evaluates the symmetric rule (A) and the parent rule (B). It requests the counter when either passes and launching supply is at least 16.
  - The parent's one-shot test in `clear_threat` is removed. A counter launch also sends the home-role combat units.
- **C3 dominance floor.** Dominance needs at least 50 army supply before 900 s, and 40 after. When the floor is the only thing blocking a launch, `army.reason` is `awaiting_supply_floor`.
- **C4 late tech.**
  - Infestation Pit at 600 s with 3 mining bases and 55 workers, or (AD11) once an enemy Hive, Greater Spire, Infestor or Viper has been seen, from 480 s with 44 workers. Hive on an idle Lair.
  - K7: neither Overlord speed nor Queens use the Lair once the Pit is planned.
  - Ultralisk Cavern at 3 bases, level-3 upgrades at Hive, pre-emptive Spire.
- **C5 late economy.** Gas 7 and 8, depleted geysers replaced at the farthest base, worker target 72. From 720 s, a gas-only blocker no longer stops larva spending: the filler makes Zergling pairs, or Spores first against Mutalisk-heavy armies.
- **C6 logging.** `launch_inputs`, contact x/y/ratio on each launch record, and the counter-window and floor-wait milestones.
- **C7.** TECH_SEEN_TYPES now includes 90. UNIT_TYPES is unchanged. The CR-1/2/4 fixes are untouched. None of the gen3 code the plan excludes was ported.
- **Performance.** Added `larva_actor`: larvae are sorted once per tick, so the filler's longer larva loop no longer rescans every larva on every call. It picks the same larva as before.

## Verification
All replays here are **open-loop**: recorded observations go in, our commands are not executed. None of this is live SC2 evidence.
- **Loader and static checks.** The supplied loader accepts the policy. An AST check found no undefined names and no call with the wrong number of arguments. All new IDs match `ids.json`.
- **Counter window (C2).** It requests the counter at:
  - seed 5: **315.4 s** (16 supply, rule A). The gen3 one-shot test never fired here.
  - seed 6: **390.0 s**.
  - seed 7: **327.5 s**.
  - the parent's lost seed-7 trace: **381.8 s**, after pausing on a re-arm. That game never countered.
- **Dominance floor (C3).**
  - Seed 4 still launches dominance at 460 s with 53 supply.
  - Seed 8 waits on the floor from 435 s.
  - No dominance launch with less than 50 supply happens before 900 s.
- **Full replays.** All 16 traces ran to the end with the candidate, and all 8 parent traces with the parent:
  - no exceptions and no invalid intents;
  - final state 78-140 KB, with no growing key (also confirmed with `state_growth.py`);
  - p95 tick time +0% to +14% over the parent on the same traces.
- **Behaviour fixtures.** 51 of 51 pass. Each case edits a real observation. The list is in `static_validation.json`.

## For Planner and Critic
- **AD11 moves the Pit to about 8:00.** The Harder AI showed Infestors at 7:34 and 8:00 in seeds 1 and 4. Under the plan's rule, that brings the Pit forward to about 8:00 in those games. This still meets "no Pit before 8:00", but the 10:00 schedule will rarely be what triggers it. Watch whether the Pit/Hive reservations weaken the 8:00-10:00 army.
- **No reactive Spines under HIGH.** As in gen3, `static_goal` builds no reactive Spines while the threat is HIGH; the ledger funds the natural Spines.
- **Counter supply check.** A counter launches when the counter set (army plus the released home units) has at least 16 supply. That set is a superset of the parent's army-role supply.
- **One small off-plan addition.** The extra Overseer morph never uses the Overlord that is doing the rescout.
