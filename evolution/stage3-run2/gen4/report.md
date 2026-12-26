# stage3-run2-gen4

Decision: candidate. It has not played a game.

**Finding.** The parent won 15 of 16 games; match 09 reached the time limit. There our bases ran dry after 22:00 (working
extractors 10 to 0 by 35:40) and no new site was taken. When the enemy army was nearly gone at 29:30, we could not replace losses.

**Changes** (S1, S2, S4 and S5 act only after a stall, 22:10 or later; mined-out sites are skipped in every phase)
- S1: conquered sites open again unless a townhall or Spine Crawler is remembered; mined-out sites are skipped.
- S2: keep five bases with minerals left; up to 11 Queens.
- S3: own Lurkers leave the footprint of a planned Hatchery, also in any game after one failed placement there.
- S4: Zergling strikes on weakly defended townhalls replace the run-bys (407 Zerglings for 47 Drones in match 09).
- S5: grouped launches with time limits, border targets first, no Roach raids.

**Checked.** The loader accepts both files. On the recorded games, 11 of 16 give identical intents to the end; 00, 02, 10 and 15
differ in 1-12 late ticks, and 09 from the stall on. Closed-loop scenarios from the match-09 state pass; with S3 switched off
the blocked Hatchery appears again. State stays at or below 42 KB, mean tick 3.5 ms on match 09.

**Open.** Combat results of S1-S5 are untested. On the same 16 seeds only match 09 can improve, so the rule of two net improved
pairs cannot be met there. KeyError 4135 in the adapter (seen once with gen2) is outside policy.py.
