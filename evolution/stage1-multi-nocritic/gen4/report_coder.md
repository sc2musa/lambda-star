# Coding response: stage1-multi-nocritic-gen4 (parent initial)

**Decision: candidate.** The output is `policy.py` and `root.json` (name `stage1-multi-nocritic-gen4`).

## How the port was done (C01)
- `policy.py` started as a byte copy of gen3's policy, as plan C01 allows. gen3's policy is the parent plus its own deltas.
- Every parent function that gen3 left alone is unchanged.
- The BT is unchanged (7 parallel leaves), and UNIT_TYPES keeps all 42 IDs.
- gen4 changes only the functions listed in `proposal.json` → `implementation_map`.

## What changed
- **C02 – launch discipline:**
  - New enemy-army estimate: `update_army_estimate`, with E_floor from the plan's table.
  - `launch_readiness` no longer launches the 24-supply probe or the 44-supply assault. It launches only on rule (a) (60 supply, 1.35× the estimate, home cover) or rule (b) (120 supply, 1.1×).
  - Anti-stall now needs 60 supply. A time guarantee fires at 15:00+ with 80 supply, 180 s after the last launch.
  - Every launch writes a `launch` record.
  - Forward-base spines are added after 8:00 (`forward_base_spines`).
- **C03 – commit check:**
  - The commit ratio counts enemies remembered for 30 s within 18 of the contact.
  - An unseen reserve, `unseen_enemy_reserve`, is added near enemy bases. It is not applied to max-and-trade launches or near home.
  - Committing because enough of the army is engaged now also requires ratio ≥ 0.7, unless near home.
- **C04 – all-in defense:**
  - **Spine root cause (found by replay):** gen3's `allin_static_defense` was unprotected and ran after the Queen and roach spending, so those reservations took every mineral each tick.
  - **Fix:** the spines now run before roach production. They displace roach, spare-Queen and ling reservations and reserve 100 minerals for themselves.
  - Other changes:
    - 24 drones under the latch.
    - Roach cap 16.
    - Lings only from surplus (minerals ≥ 175, gas < 25).
    - A leashed hold (`allin_leash_control`).
    - Reinforcements group at the main ramp until 4 are together.
    - Every Queen except the main injector joins the natural fight.
    - A concede rule falls back to the main ramp.
- **C05 – standard economy:**
  - 38 drones on two bases, 44 with a third base in flight or 3+ operating extractors.
  - early_pressure caps at 28/22.
  - Second gas at 28 workers; gases 3–4 at 38 workers once the Lair has started.
  - Third base at 30 workers, 4 roaches and 2 Queens.
  - Army floor E05: below 0.6× the estimate larvae split 1:1 between army and drones; below 0.4× the army takes every larva.
  - Lair at 32 workers, per ST4.
  - Forward sites come last when choosing expansions.
- **C06:** `state_growth.py` showed `formation_geometry` growing (122 KB on 03). Geometry that no live unit slot refers to is now pruned. Every new state key is a scalar, a 3 s / 8-entry window, or keyed by live tags.
- **C07:** deferred by the plan; no code added.

## Verification (all offline; no SC2 games)
- The policy loads with `code_policy.py`.
- **Behavior checks:** 35/35 synthetic and multi-tick assertions pass. They are listed in `static_validation.json`.
- **All-in spines:** on the unmodified 06-zerg-3 observations, gen3 emits 0 spine intents and the candidate's first comes at 187 s.
- **Trace replays:** the full tree ran on all 16 evidence traces with no exceptions and no intents the adapter would reject. Tick time was p95 9–175 ms and max 14–287 ms; final state was 72–478 KB.
- **Cost vs gen3 on the same traces:**

  | Trace | Candidate p95 / max | gen3 p95 / max | Final state (candidate / gen3) |
  |---|---|---|---|
  | 07-adaptive (slowest) | 164.6 / 268 ms | 161.4 / 269 ms | 478 / 479 KB |
  | 02-adaptive | 122 ms p95 | 119 ms p95 | 462 / 478 KB |

  The plan predicted p95 < 100 ms (MP07). These long 10-base games miss that for both versions. The cost is inherited from gen3, not added here, and I did not optimize it.

## Limitations and assumptions
- Live effects are untested: spines actually going up, drone timings, launch timing and how fights turn out.
- The reserve is converted from value to force weight by dividing by 50. This is my implementation assumption.
- The plan's example "E_est 2400 at 7:00" contradicts its own table, which gives 1680. I implemented the table.
- No prior review issues or postmortem exist for this round.
