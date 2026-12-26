# solo_agent — stage2-run1-gen5 (candidate)

**Plan** (`plan.json`, changes L1-L7): keep the parent's opening, economy and
Roach/Hydra macro, which reach the planned supply without being punished. Change what loses games:
the parent loses 6 of 7 games to CheatInsane's 8-10 minute push, when its clumped staging army melts and
reinforcements arrive one at a time.
- L1/L2: Lurker Den after the Hydralisk Den (about 30 drones), a gas floor, Adaptive Talons and Seismic Spines, and Hydra→Lurker morphs (30% of army supply in mid/late game).
- L3: Lurker burrow, hold and unburrow control, used in defence, at staging and at enemy structures.
- L4: formation slots at staging so the army isn't clumped against splash damage.
- L5: defence that batches reinforcements (8 supply or a 12 s wait), braces at the core bases when the army is outnumbered, and treats enemies at staging as a home threat, then counterattacks.
- L6: an attack gate on the estimated enemy army from 420 s, a forced attack after 150 s of stale gathering (from 630 s), and focus fire on enemy Overseers.
- L7: new state for these behaviours, removed when the units die.

**Verification (offline only, no SC2 games):**
- Loader: the policy loads with `code_policy`.
- Synthetic and replay checks: 62 of 62 pass. All 16 recorded traces replay with no exceptions; the slowest tick was 16.4 ms and state stayed at or below 27.7 KB.
- Mini simulation: against 14, 30 and 60-unit waves the bot defends and then counterattacks.
- `state_growth.py`: no growing keys; the slowest tick was 12.2 ms.

**Not yet checked:** whether the engine accepts the Lurker morph and burrow commands, and the tuning of the defence and Lurker parameters, can only be confirmed in live games. The temporary test helpers were removed.
