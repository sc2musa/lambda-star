# scratch1-single-agent-b-zerg-10: decision no_change

- Parent `scratch1-run2-gen5` won 24/24 (Medium to CheatInsane, 3 each). Its comparison games are cached and deterministic per seed.
- The selection rule needs >= 2 net improved pairs, so no candidate can be promoted. It can at best tie.
- The input is the same gen5 vs gen8 comparison round 9 received (evaluation summary_sha256 6d19c75a..., 24 tied). Round 9 also concluded no_change, and no new games have been played since.
- Recent changes either lost 3 CheatInsane seeds each (gen6, gen7) or lengthened CheatInsane games (gen8).
- Parent health is fine: p95 tick 1.4-3.4 ms, final state <= 17 KB, 0 rejected intents in 23/24 games, and the army reaches the enemy half in every game.
- Parent files were checked by sha256 against the compared gen5 policy.
- Written: `plan.json` (decision no_change, the parent's own strategy kept verbatim, evidence E1-E9). No policy.py, root.json or proposal.json is written, per the solo contract.
- Not run: no game, no policy execution. This decision rests on the recorded traces and evaluations.
- Further progress needs a benchmark where the parent can lose, such as new seeds, the held-out RSL maps or the Terran/Protoss races. That is the user's choice.
