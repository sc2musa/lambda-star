# rewrite6-gen1 (solo; parent stage2-run1-gen5)

**Decision:** I'm handing off a candidate (`plan.json`, `policy.py`, `root.json`, `proposal.json`). It passed every offline check I ran, but it has not been played: no live games were allowed in this call.

## What the evidence shows
- The parent's record against CheatInsane Zerg was 8 wins, 7 defeats and 1 time limit.
- In 8 games the parent's own scouting flagged an early Zergling/Baneling or Zergling/Roach wave at 163–209 s. Those games went 1 win, 1 time limit, 6 defeats. The other 8 games went 7 wins.
- In the flagged games the parent made only 0–16 Drones between 5:00 and 10:00, while the AI made 62–79. The parent had 22–28 Drones at 10:00 and started its Lair at 8:01–10:06.
- I replayed the parent on the recorded seed-08 observations to see why:
  - From 8:00 the time-based army floor still demanded 26–41 army supply on a 14–16-Drone economy, even though the observed threat was gone.
  - Larvae then waited on an unaffordable Roach (10–16 sat idle) instead of becoming Drones.
- Separately, counterattacks after a won defense launched at about half the decaying enemy estimate (games 02 and 13) and lost 9–11 Roaches.

## Plan and implementation
The parent stays as it is, except for games flagged by 240 s.
- **Economy guard (S1):** caps the army floor at 0.6–1.0 army supply per Drone until 12:00. Remembered threat can push army priority only up to 1.6× that cap. Larvae fall through to Drones instead of waiting.
- **S2:** the opening hold ends once the first wave is beaten.
- **S3:** before 9:00, a counterattack after a won defense needs at least 30 army supply and at least the decaying enemy estimate.
- **S4:** one extractor until the Lair, workers come off gas when it is banked, Lair at 24 Drones, and research is gated by observed threat only.
- **S5:** two Spine Crawlers at the natural once Banelings are seen.

## Verification (offline only)
- **Loader:** the candidate loads with `code_policy`. The tree and `UNIT_TYPES` are the parent's.
- **Replays:** all 16 traces replay without errors. The 8 unflagged or late-flagged games give intents identical to the parent's on every tick.
- **State and speed:** state on the longest trace stays at 6–36 KB, tracking our unit count. Ticks take 2.8 ms on average, 13.4 ms at worst.
- **Behavior tests:** 21 checks on fixtures built from real observations all pass. They cover each rule, plus a multi-tick run with no unit given two orders in one tick.

## Open risks
The guard ratios and the counterattack gate are calibrated from these 16 games and untested in play. Win-rate effects are unverified until games run.
