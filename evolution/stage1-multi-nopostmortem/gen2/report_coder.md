# coding_agent — stage1-multi-nopostmortem-gen2 (implement, rev 0)

**Decision: candidate.** Built on parent `stage1-multi-nopostmortem-gen1`. `root.json` is the parent tree with only the name changed. `policy.py` implements plan changes C1–C9. `proposal.json` maps each change to its functions and checks.

## What changed
- **C1/C2 Defence:** the policy now compares the whole defending force (army, queens, spines/spores) with the threat at an anchor on the threatened base. It makes one group decision, `hold_fight` or `fall_back`. It holds when the ratio is ≥0.5, or ≥0.35 with 2 or more spines. The decision only changes after 5 s, or after 3 s if the ratio jumps by 0.4 or more. Units engage only inside a perimeter around the anchor and are pulled back beyond a leash. The army pre-positions at the natural when an enemy army is approaching. Queens defend at the anchor, and drones leave a base the army is falling back from. Spines face the recorded approach direction and are not placed on contested ground.
- **C3 Latch economy:** roach schedule 4@230 s, 8@270 s, 11@300 s, then 12. Before the Roach Warren: 4 lings and 20 drones. Drone cap 24, with one drone per two roaches while on schedule. 3 queens and 2–4 spines.
- **C4:** the latch only exits when home is quiet; otherwise it exits at the 7:30 deadline. Extractors are not built while under pressure.
- **C5 (CR-05):** a recovery mode starts after a town is lost, 8 or more confirmed drone deaths, or a large drone shortfall. In it, 2 of every 3 larvae become drones and recovery spines are added. The `army_only` trigger now requires more evidence.
- **C6:** a counter-attack must be earned: killed ≥200 and ≥1.5× lost, plus army supply ≥16 at ratio 1.3 (≥24 at 1.5 in recovery).
- **C7:** from 285 s, a 300-mineral reservation for the third and fourth base blocks floor spending (supply and queen excepted). The drone is sent at 200 minerals. If there is no progress after 45 s, the reservation is released.
- **C8 (CR-06):** the drone scout no longer repeats its last waypoint; early army radius raised to 30.
- **Bugs found and fixed while replaying:**
  - A gas reservation larger than the gas bank blocked spending that costs no gas (drones, lings).
  - The O(larvae²) producer search was replaced with a per-tick cache. Game 03 now averages 10 ms per tick (worst 58 ms), down from 28.8 ms (worst 220 ms).

## Checks (all PASS; none involved a live game)
K1 loader/identity, K2 full replays of 9 games, K3 opening identical to the parent, K4–K5 wave behaviour in games 04/05/06, K6 latch fixtures, K7 recovery/counter rules, K8 third-base reservation, K9 scouting, K10 kinematic hold/fall-back/hysteresis, K11 bounded state, K13 queens/spines, a drone-evacuation probe, and `state_growth.py` on game 03 (state 25→133 KB while own units went 23→367). Details are in `proposal.json`.

## Risks and limitations
- **Later first counter:** C6 delays it. In open-loop replays it moved 310→469 s in game 03 and 387→486 s in game 00.
- **Reservations slow floors:** the C7 reservation, and the supply/queen reservations that latch floors respect, can hold back army production.
- **Untested in a real game:** every check is an open-loop replay, a synthetic fixture or a kinematic simulation. The closed-loop economy and fight outcomes are unverified.
- **Interpretations:** where the plan was ambiguous I had to choose; these choices are listed in `proposal.json`.

All temporary helpers were removed.
