# crossrace-run2-gen1 — solo round (plan + candidate)

**Decision:** plan.json `plan`, proposal.json `candidate`. The editing base is the parent stage3-run1-gen4, which won 6 of 20 games (Zerg 3/4, Terran 2/8, Protoss 1/8).

## What failed and what changed
- **C1 False rush read:** against Terran and Protoss, the late-natural rule read "no Zerg Hatchery at the enemy natural" as a rush. This put 7 of the 16 T/P games into the rush branch, and the rush branch won 0 of 8 T/P games. The candidate now infers the enemy race. Aggression and empty-natural signals count only for Zerg.
- **C2 Macro opening for T/P:** no Roaches before about 5:30 unless enemies are near our bases. The Warren starts at about 30 Drones or 4:00, the drone targets are higher and Queens are built earlier. The parent built Roaches in minutes 3–5, but the first T/P fight never came before 7:05.
- **C3 Terran/Protoss unit tables:** weights, attack flags, harmless units, target priorities, detectors, static defence and all races' townhalls as attack targets.
- **C4 Force ratio:** removed the `min(own_air/enemy_air)` term. It retreated 40–51-unit armies from 1–3 Liberators (seed 06 retreated 8 of 10 times).
- **C5 Air and cloak defence:** Spores go up when an air unit that attacks ground appears near our bases, or a DT or Banshee is seen. Overseer pairs come out on any cloak, and detection is reserved before emergency larva spending. The parent lost seed 03 to Banshees with no Spores.
- **C6 Micro:** units step away from Disruptor shots and don't target the shot itself. Biles go first at static defence and high-value T/P units.
- **C7 Counterattack window:** after holding a T/P wave, the army counterattacks for 45 s. This addresses the "army stays home" priority.
- **C8 State and identity:** the name is set, and all new state fields are scalars.
- Zerg-vs-Zerg play is unchanged from the parent.

## Checks run (all offline, no SC2 game)
- The loader accepts the policy (`code_policy.PolicyInstance.from_directory`).
- All 20 recorded traces replayed through the candidate with no exceptions. p95 tick time was 1.3–6.1 ms (max 16.6 ms) and state stayed at or below 36 KB.
- In the replays, every T/P game took the macro branch and none took rush. Seed 03 requested Spores 3–21 s after the Banshee appeared. Seed 06 had no retreats.
- 40 synthetic behavior assertions: 0 failed.
- On the Zerg traces, the parent and the candidate issue identical intents before 10:00.
- `state_growth.py` on seed-701000008 (32 min): mean 2.6 ms per tick, worst 12.1 ms, state at most 31 KB and bounded.

## Limitations
- Not tested in a live game. The replays are counterfactual: the observations come from games the parent played.
- The game interface has no cloak field, pathing query or ability-availability query, so the policy relies on type and distance heuristics.
- A real early T/P all-in could punish the lower early army floor.
