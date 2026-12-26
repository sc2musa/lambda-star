# Coding: stage1-multi-nopostmortem-gen4 (parent stage1-multi-nopostmortem-gen2)

**Decision: candidate.** I implemented plan changes C0–C6. All checks below are offline; nothing was run in SC2.

## What changed
- **C0:** the gen3 policy is the working base, as the plan allows. No parent or gen3 function was removed. `root.json` is the parent tree, renamed to stage1-multi-nopostmortem-gen4.
- **C1 projection floor (CR-12):**
  - `update_projection` no longer resets on 20 remembered units. It resets only when the visible army is at least 0.7x the projection.
  - Kill credits now expire after 180 s.
  - New `projection_floor`: 0.85 × prior(t) × town factor − 0.7 × live credits, active from 7:00 to 13:00. It is suspended in end_game and after 2 enemy townhall kills in 300 s.
  - The `launch` event now also records floor, prior, town_factor, credits_sum and the sighting projection.
- **C2 deadline launch (CR-13):** new `deadline_launch_due`, checked in `launch_check` after timing. Conditions: at least 750 s, no launch in the last 120 s, supply_used ≥ 150, main army supply ≥ 60. It engages at contact ratio 0.75, like timing.
- **C3 supply first:**
  - One lead formula in every mode (`supply_lead`).
  - A needed overlord always gets the first minerals (`overlord_protected`, `fund_production`).
  - If it can't be afforded, `apply_supply_hold` reserves 100 × the overlords needed under 'supply'. It takes priority over any other reservation and remembers the one it displaced. The hold releases when an egg or pending overlord is seen, or when the need is gone.
  - During the hold, latch/rebuild drones lose their protection and army floors wait. Two exceptions may still spend: army units during a home wave (needs supply_left + 8 × pending ≥ 2), and critical townhall replacement.
- **C4 last stand (CR-11):** `last_stand_due` now fires only when:
  - the main is the threatened base, or
  - the fall-back point is the main ramp or the innermost anchor, or
  - there is no further anchor and the threat is within 30 of the main.

  The old "a defender stands behind the main Hatchery" trigger is gone.
- **C5 responders (CR-14):**
  - Lurkers (502/503) are never responders.
  - Threats are split into air and ground power. Each responder counts only toward the domains it can attack, and responders are added until every present domain has 1.5x power.
  - If any present domain can't reach 1.0x, the parent full recall decides instead.
  - A responder gets only responder orders on a tick.
- **C6:** UNIT_TYPES and IDs are unchanged. New state is scalar or bounded.

## Checks
- **Loader:** passes.
- **Open loop on all 16 traces:** no exceptions, 0 intents from units we don't own, every intent validates. Tick p95 is 7–32 ms.
- **Synthetic fixtures:** 32/32 pass (listed in `static_validation.json`).
- **C1:** the floor fixtures match the plan exactly (4080, 2680, 0). In open loop on the gen3 traces:
  - Launches blocked: 01 570, 02 480/555, 07 546/627, 00 521.
  - Launches kept: 00 592, 03 576.
  - Every trace still launches by 780 s.
- **C3:**
  - 05-z3: the hold starts at 310 s; the real supply block was at 340 s.
  - 02-z3: overlord intents now come before the 235/300/375 s blocks.
  - Standard openings: overlord timings are the same as the parent's.
- **C4:** on 06-z2, gen3 had 8 last-stand ticks with the threat 85–89 tiles from the main. gen4 has none, and its threat_at_main last stands still fire.
- **C5:** a Mutalisk raid with no anti-air nearby triggers the full recall. With Hydralisks available, only Hydralisks respond. A Zergling raid gets Roaches and no Lurker.
- **State growth on 05-z2 (30:36):** mean tick 9.4 ms, worst 38 ms, state 39–169 KB. The `milestones` key adds one entry per distinct game event, as it did in gen3; it doesn't grow per tick.

## Limits and interpretations
- **C1 calibration miss in open loop.** On 02-z3 the 616 s and 706 s launches still happen. The kill credits there come from fights caused by gen3 launches that gen4 itself blocks. Overall the credits ran 1.1–1.5x the replay kills. At launch, the projection was within 0.7–1.4x of the replay army value in only 5 of 13 cases, well short of MP3's 75%. This needs checking in real games.
- **C2 regroup:** deadline isn't exempt from the regroup wait, because timing isn't either.
- **C4 continuation:** an ongoing last stand keeps going while the threat is within 45 of the main. This stops it flipping between hold and fall-back every 5 s.
- **C5 support:** nearby Queens and static defence count toward matched air/ground power, but they aren't ordered as responders.
