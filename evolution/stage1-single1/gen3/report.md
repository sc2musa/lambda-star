# stage1-single1-gen3 (solo round 3)

**Decision:** plan + candidate. The parent, stage1-single1-gen2, won all 8 paired games against Harder Zerg on Acropolis (13:07–18:55) without losing a town hall. The plan keeps gen2 and changes two things, both taken from its two closest games (seeds 6 and 7, where the AI opened 1-base Roach).

## Changes
- **C1 – Recovery droning.** In seeds 6/7, ready_drones_at_600 was 40/42, against 71–77 in the other six games. The trace (06-opus) shows why: once the rush flag cleared (~340 s), the time-table army floor (capped at 1.0 × workers) took the larvae from 8:00 to 10:00. There was no threat and the enemy estimate was only 175–750. Between 330 s and 660 s, with workers < 56, no threat for 20 s and our army not behind the enemy estimate, the floor is now capped at 0.75 × workers. The rush, threat and enemy-estimate floors are unchanged. (`recovery_floor_ratio`, `set_army_targets`)
- **C2 – Relaunch gate.** gen2 compared a relaunch with 1.15 × the remnant that came home, so its "15% larger" rule never held anything. Seeds 6/7 relaunched 30 s after a retreat, and in seed 7 that army was lost (L85). The enemy's next attack into our base then lost 2925 vs 200 (L86). Now a retreat stores the size of the failed attack and the enemy value it met. A relaunch needs 0.9 × that supply plus 1.1 × that value, or 90 s must pass. Defense and `counter_after_defense` are never gated. (`relaunch_allowed`, `attack_ready`/`launch_reason`, `begin_retreat`)
- **C3 – Everything else is retained.** Every other function is byte-identical to gen2. UNIT_TYPES and the behavior tree are the same; only the root name changes. New state is scalars only.

## Verification (offline only; no live games)
- The supplied `code_policy.py` loads the candidate. 46 unit, gate and replay checks pass.
- Open-loop full-tree replays of all 8 gen2 traces and 2 initial base-loss games: 0 invalid intents, worst tick ≤ 6.8 ms, state ≤ 12.5 KB at game end.
- In those replays, floors and attack decisions are identical in the six macro/Baneling seeds. In the seed 7 replay, the 828 s relaunch is held; the next transitions are defend (899 s) and counter (913 s).
- `state_growth.py` on two 40-minute games: state ≤ 26 KB, no key grows with time.
- Drone gains are open-loop estimates; the opponent's reaction can only be verified in live games.

## Limitations
The parent already scored 1.0 on every seed, so a paired comparison can only tie or regress, and on a tie the parent is retained. The main risks are a thinner army from 8:00 to 11:00 after a held rush, and relaunch holds of up to about 60 s.
