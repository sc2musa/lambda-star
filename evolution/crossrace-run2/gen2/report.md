# crossrace-run2-gen2 (solo, task plan)

Decision: **candidate**. Parent: crossrace-run2-gen1 (10/20 vs CheatInsane).

The parent's opening, mid game, compositions, tech, scouting and attack-launch gates are kept, because the games show them working (14/20 games reached 190 supply, 0 rejected intents). The changes target the late-attrition loss class (5 of 8 losses and both time limits) and the game-02 air harass:

- **C1**: From 12:00, the late Drone target counts Drones hidden inside Extractors (70 real workers, or 72 on 5+ bases). The parent reached 82-85 workers against a target of 70/75.
- **C2**: A new `losing_trade` retreat. It fires when 35% or more of our local army weight is lost within 10 s, the visible enemy keeps at least 75% of our weight, and the enemy loses at most 0.3 times what we lose. All other attack rules are unchanged, and the next attack still launches after the parent's 60 s caution.
- **C3**: Queens shoot air-to-ground harassers within 12 of our structures. A gathering army sends up to 6 Hydralisks against harassers that the defend recall misses. After a tech structure is cancelled, its type is blocked for 30 s and rebuilt on a shifted site; no rebuild is attempted while enemies are within 9 of the site.
- **C4**: Identity and state hygiene. The new state is bounded: `attack_trace` has at most 10 entries, and `tech_block`/`tech_shift` hold at most one key per structure type.

## Checks (offline replays of recorded parent observations; no live games)
- The loader accepts the candidate (code sha 1d7b5cf8…). All 20 recorded games replay with every tick returning SUCCESS. Worst tick is 28 ms; state is 11-45 KB. `state_growth.py` on match 00 stays bounded.
- **Game 10**: the candidate retreats at 656.8 s (`losing_trade`); the parent retreated at 664.3 s. The rule does not fire in the fast wins 08, 11, 12 and 18.
- **Long games** 03, 05, 09, 13, 07 and 00: the rule fired 1-8 times per game, each time after a 25-40% loss in about 10 s. These counts are inflated, because the recorded units keep fighting after the retreat order. Listed as a risk.
- **Game 02**: no Lurker Den rebuild while the block is active (the parent re-placed it 11 times), and Queens issue attack orders toward the Banshees.
- **Synthetic Banshee fixtures**: both the defend path and the Hydralisk-hunt path pass.
- **C1**: intents are identical to the parent's before 600 s. After 12:00 the target is 70 minus 4-10 hidden gas workers.

## Unresolved / deferred
- Early Adept pressure and the Templar wave versus Protoss (game 01), upgrade timing, and the late worker-safety collapses are deferred.
- Thresholds are calibration values and have not been tested in live games.
- A replay cannot show how the new orders change later observations.
