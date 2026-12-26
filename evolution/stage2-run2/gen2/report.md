# stage2-run2-gen2 (solo: plan + implementation)

**Decision:** plan + candidate. Edited from parent `stage2-run2-gen1`. Opponent: builtin Zerg CheatInsane on Acropolis LE.

## Diagnosis (parent: 3 wins / 1 time limit / 4 losses)
- **Wins (seeds 3, 4, 7)** were ling/bane or early-pool AI builds. The first wave crippled the AI: 13–24 drones and its natural killed.
- **Losses (seeds 0, 2, 5, 6)** were roach builds. The first wave killed 0–6 drones and traded about evenly.
  - Next, the pressure stage re-attacked 2–3 times. Each attack was judged "favorable" from stale memory while the AI army was out of vision (3–5k value), and each one was lost.
  - Drones stayed at 21–28 until ~8:30, with 10–26 idle larvae and no minerals. Our income was 1.0–1.3k/min against the AI's 2.1–3.1k.
  - The AI's push at 9:02–9:28 met 2–10 Roaches.
  - In seed 2's home fight the army switched defend → gather → retreat (move orders) while under attack.

## Strategy changes (plan.json C1–C6)
Kept from the parent: opening, first-wave timing and composition, micro, abilities, scouting, tech order and late game.

- **C1 – kill tracking.** An enemy that disappears while one of our units is nearby counts as killed. Workers must be damaged and not next to an enemy Extractor; other units must be at ≤50% HP. Totals are kept for the game and per wave, and killed units are removed from enemy memory.
- **C2 – branch after the first wave.** If the wave killed ≥12 workers or a completed townhall, the parent's pressure behaviour continues unchanged. Otherwise the army switches to a new `consolidate` stage, which replaces the parent's `hold`.
- **C3 – estimated AI army and exits from consolidate.** The AI army size is estimated from a time table built from replays, minus recent kills. This is an estimate, not an observation. The army leaves consolidate only:
  - to counterattack after beating a push at home (the decision stays open for 10 s);
  - when it is 1.2× stronger than the estimate;
  - after a 240 s timeout with at least 70 army supply;
  - when maxed.
- **C4 – economy while consolidating.**
  - Drones come first until 44 (the army keeps ≥20 supply; any enemy near our bases switches larvae to army).
  - Drone caps are 46, then 58, then 70.
  - The third base is taken at once.
  - Queens are townhalls+1, rising to townhalls+2 at 36 drones or 8:00.
  - A separate army-supply floor applies while consolidating.
- **C5 – spines.** One front Spine at once; two at 36 drones or 8:00, plus one at the natural; three at 40 drones.
- **C6 – home defence.** No move-retreat near our own base structures. After the first wave, an outmatched defence fights next to the townhall instead of walking out into the threat.

## Verification (offline only — no SC2 game was run)
- Both files load with `code_policy.py`. The parent's UNIT_TYPES are kept and no new IDs are used.
- **Replays:** I fed the recorded observations of all 8 parent games through the candidate's full tree (open loop: our commands do not change what happens next).
  - 0 exceptions and 0 invalid intents (actor, target, off-map point, duplicate actor).
  - p95 tick time 1.4–4.3 ms, max 11 ms.
  - `state_growth.py` on the 40-minute game: total state stays at 7–30 KB.
- **Branch outcomes on those observations:**
  - Seeds 0, 2, 5 and 6 go to consolidate. Counted worker kills were 0, 6, 2 and 0; the replays show 0, 6, 4 and 0.
  - Seeds 1 and 4 are marked crippled and keep the parent's pressure.
  - In seeds 3 and 7 the first wave never ends.
- **63 tests pass:** unit tests for C1–C6, the drone-first rule on a real 420 s observation, and a multi-tick scenario of a push dying at the front base. A small push that dies gives no counter; a 4,000-value push that dies triggers `counterattack_after_defense`; a push that leaves at full HP is not counted.
- Run side by side on the same observations, parent and candidate issue identical intents for the first 696–967 ticks. The first differences come from killed units leaving memory.

## Risks and limits
- If kill tracking undercounts, a crippling wave would be sent into consolidate.
- While drones come first, only ~20 army supply defends until 36 drones or 8:00.
- Fewer `army_depleted` retreats: in seed 4's observations the parent retreated at 496 s, but the candidate's wave kept attacking.
- The calibration values (estimate table, army floor, thresholds) need live games to confirm.
- Temporary helpers (`tmp_scan.py`, `tmp_replay.py`, `tmp_tests.py`, `tmp_diff.py`) are removed.
