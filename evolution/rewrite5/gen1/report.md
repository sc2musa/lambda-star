# rewrite5-gen1 (solo, task=plan) — decision: candidate

## Where the parent loses
Parent stage2-run1-gen5 went 8 wins / 7 losses / 1 time limit against CheatInsane Zerg.
- **Greedy games with no early aggression:** 6/6 wins.
- **Early ling/bane or early Roach Warren games:** 1 win in 8. Six of the seven losses end at 10:42–14:24.

I replayed the parent on its own recorded observations to find the cause:
- `manage_larva` tries an army unit first and stops when it can't afford it, so no drones get made. In seed 008 we had 14–16 drones from 3:00 to 11:40, with 10–18 idle larvae.
- The safe-branch gas rules leave 440–760 gas banked while minerals stay under 100.
- Attacks before 12:00 are judged against a decaying estimate of the enemy army. They lost 26–67% of a 48–50-supply army (seeds 002/013/014).

## Changes (plan.json; everything else kept from the parent)
- **E1 — drone floor:** below a drone schedule floor (in effect until 12:00), larvae make drones first. If the enemy army is known to be bigger, it alternates 1:1 with army, drone first. A persistent token stops a cheaper unit from taking minerals saved for the other. At or above the floor, and in a losing home fight, the parent's larva rules are unchanged.
- **E2 — shared rules in the safe branch:** gas schedule and worker staffing, supply margins, research gate and the Zergling mineral sink now match the other branches.
- **E3 — third base under aggression:** waits for 30 drones and 20 s without a home threat.
- **E4 — Queens under aggression:** no longer capped; target is towns + 2.
- **A1 — attack gate before 12:00:** a time-based estimate of CheatInsane's army size gates attacks before 12:00. Threshold attacks need at least 0.8× that estimate. Counterattacks need at least 20 supply and 0.6× the estimate. Maxed, banked and stale-force attacks are unchanged, so the army still leaves home.
- **Deferred (P3):** the late-game answer to Ultralisk/Viper/Infestor (lost seed 006 at 38:21; seed 007 hit the time limit).

## Checks (offline only; no SC2 games run)
- **Loading:** `code_policy` loads the candidate, all 42 `UNIT_TYPES` are kept and no names are undefined.
- **Full replay:** all 16 complete traces run with no exceptions. Policy tick time is 1.4–6.5 ms at p95 and 13.4 ms at worst; state peaks at 48 KB.
- **State growth:** `state_growth.py` on seed 007 (the longest game, 2400 s) shows no key growing with game time.
- **Behaviour tests:** 24/24 pass. They cover:
  - drone-first below the floor, the 1:1 token mix and the emergency override;
  - seed 001 (a greedy win) emitting the same commands as the parent until the first A1 block at 11:06;
  - gas staffing, the third-base rule, Queen target, the attack and counterattack gates, and bounded tag-keyed state.
- **Limits:** replaying recorded observations checks decisions, not outcomes. Win-rate effects and the calibration of the schedule and army estimate are untested until games are played.
