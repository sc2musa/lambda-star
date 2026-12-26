# scratch2-run2-gen3 (solo, task=plan)

**Decision:** I submitted `candidate`. It is based on the parent `scratch1-run2-gen8`, which scored 10/24 on the comparison seeds. Its economy, tech timing, composition and attack doctrine are retained, because the two candidates that weakened them scored 2.5 and 4.5/24.

**Strategy:** Out-macro to about 66 drones on 4 bases, hold CheatInsane's first max push (around 8:40–10:30) on the forward spine and lurker line, then counterattack and hunt bases. The army keeps leaving home through the forced 6:00 wave, the maxed attack and the stall-break waves.

**Changes:**
- **C1** – Resume gas mining after at most 120 s off. Fixes the game-20 deadlock.
- **C2** – Early worker defense pulls 3 drones per raider (up to 16) and focuses the weakest raider, with a leash and a low-health release. Fixes game 12.
- **C3** – Enemy army memory no longer deletes units just because our units walked over their last-seen spot. It still prunes confirmed kills and records older than 90 s. Fixes the estimate collapse that triggered the game-05 wave 2.
- **C4** – When a ground threat of 12+ supply outweighs our home force, the army fights 1.5 behind its own spines and burrowed lurkers, within a 7/10 leash. The hopeless threshold drops to 0.35/0.5 when at least 3 statics hold the line.
- **C5** – Lurkers near the anchor stay burrowed, even when the fight is hopeless.
- **C6** – +1 missile starts as soon as the Evolution Chamber is idle, even during build mode.
- **C7** – Opening Overlords are ordered at 2 free supply instead of at 0.
- **C8** – Name and identity.

**Checks run (offline only, no live games):**
- The loader accepts the policy.
- Replaying all 48 traces (157k ticks) gave 0 exceptions, 0 stale targets, a worst tick of 35.7 ms and a maximum state of 22 KB.
- `state_growth` stays bounded.
- Per-change replay checks, synthetic fixtures and a kinematic anchor simulation all pass; details are in `proposal.json`.
- The replay versions of the C6/C7 checks could not test those changes, because replayed minerals are the parent's. Synthetic fixtures replaced them.

**Unverified:** Combat outcomes and engine acceptance need live games.
