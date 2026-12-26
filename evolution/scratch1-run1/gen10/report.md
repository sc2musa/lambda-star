# scratch1-run1-gen10 (solo, plan + candidate)

**Decision:** plan → candidate. Parent: scratch1-run1-gen6, which won 22/24 and lost only CheatInsane 07 and 15.

## Findings
- The games replay deterministically. Replaying the parent offline on its own 24 traces reproduces every recorded intent.
- Before 330 s, the visible enemy army does not separate 07/15 from the wins. The only clean signal is ≥ 40 POWER visible at once by 7:30: 46.0 at 365.0 s in 07 and 46.4 at 341.4 s in 15. Every win stays at or below 31.0 by 450 s.
- The parent's timing attack starts before that signal (336.8 s / 338.2 s). The attacks that lost both games start after it:
  - 07 at 436.8 s: army 55 → 30 supply. The 9:21 wave then won 6675 vs 2225, beside a 4th Hatchery started at 9:08 at (117.5, 60.5).
  - 15 at 450.7 s, then a 180 s fallback attack at 655.4 s that lost 4900 vs 3300 in the middle of the map. Before that, the parent had held the 8:56 wave at home, killing 5225 and losing 2225.
- gen7/8/9 changed the economy as soon as the signal appeared and lost the 9:00 wave each time.

## Plan (minimal-intervention overmatch posture, R1–R6)
Everything outside the posture keeps the parent's behavior. The R-changes act only when the overmatch flag is set:
- **R1:** a sticky flag, plus a record of the largest army ever seen.
- **R2:** no new attack or counter-attack unless supply used ≥ 190, army ≥ 60 supply, and power ≥ 1.4× the largest army ever seen. An attack launched under the flag retreats below 0.6× its peak power, at any supply.
- **R3:** stay on 3 bases until the first wave is held (or 12:00).
- **R4:** a larva blocked on gas becomes a Roach whenever one is affordable.
- **R5:** forward Spines go from 3 to 5 after the wave (or at 10:00).
- **R6:** identity and verification checks.

## Checks (offline only; no SC2 games)
- The bundle loads with `code_policy` under the name scratch1-run1-gen10. UNIT_TYPES and all ids are unchanged.
- **Identity replay:** in the 22 games without the flag, 0 ticks differ from the parent. The first difference is at 436.79 s in 07 and 450.71 s in 15. In those two games the candidate starts no attack at 436.8, 450.7 or 655.4 s.
- **Behavior checks:** 23/23 pass on recorded observations.
- **Full-tree runs** on gen9's 07/15/14 traces: no exceptions.
- **State growth:** on the 30-minute game, 1–9 KB with no growing key; worst tick 3.7 ms.

## Limits
- The 07/15 outcomes are predictions. Later AI waves (Banelings, Mutalisks, Vipers, Lurkers) have never been held in any trace.
- Under the posture the army deliberately stays home. Its only attack is the maxed one with a 1.4× edge; otherwise it plays for the 40:00 time limit.
- I deferred an earlier Lair under the posture to keep 15's pre-wave trajectory identical to the parent's.
