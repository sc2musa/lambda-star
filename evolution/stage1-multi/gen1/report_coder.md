# Coding repair — stage1-multi-gen1 (parent initial)

**Decision: candidate.** This repair starts from the reviewed draft. `root.json` is unchanged. In `policy.py`, only the code behind review issues CR-1, CR-2 and CR-4 changed.

## Review issues
- **CR-1 (high, blocking): fixed.**
  - `economic_depletion` measures minerals and patches at all owned townhalls and no longer uses the transient "safe" flag. Depletion must persist for 60 s with no replacement base in flight or available.
  - `enter_or_leave_end_game` keeps end_game permanent only when it was entered by dominance or by 25:00 with ≥150 army supply. An end_game entered on depletion returns to late_game after 30 s of recovery, and the end_game-only squads are dissolved.
  - `end_game_sweep_ready` requires ≥60 army supply, an army at least as strong as the remembered enemy army, no home threat and the army not defending.
  - No hunter Zerglings are produced and no squads are formed while the home is threatened.
- **CR-2 (medium): fixed.** `clear_medium_threat` clears medium to `macro`, not to a terminal state. The AD1 backup facts (six units left the enemy base, four units near our natural) can still escalate to high before 6:00.
- **CR-4 (medium): fixed.** When the home is threatened and either the home force ratio is below 1.2 or the army is defending, `manage_squads` dissolves all squads. Their units become home guards under the M2 leash until the defense ends (`squad_recalled`, pruned per tick).
- **CR-3 (low, Planner-owned): not changed.** The plan's 4:30 medium clear stays as written.

## Verification
None of this is live SC2.
- **Loader and static checks:** the policy loads and the AST scan finds 0 undefined names. No new IDs were added and the parent UNIT_TYPES are retained.
- **Synthetic scenarios (21/21 pass):** these use recorded late-game states, perturbations and coarse movement.
  - The CR-1 bug reproduces on the prior draft and not on the fix.
  - Depletion enters end_game at 60.5 s and exits it after recovering.
  - With a replacement site available, depletion never triggers end_game.
  - Sweep and hunter guards hold.
  - With 32 Roaches attacking the main, all 21 squad units are recalled and move home: mean distance to a townhall fell 37.6 → 25.8.
- **Replays of all 8 recorded matches:** these feed the parent's recorded observations, so our commands are not executed.
  - 0 exceptions; worst tick 56.8 ms; state ≤111 KB.
  - end_game no longer starts mid-game: seeds 1, 2, 4 and 5 have none (prior draft: 616–922 s, all from depletion). Seed 3 enters at 1522.5 s by dominance; seed 8 at 1130 s, unchanged.
  - 0 squad-recall violations.
- **Seed 7 with early Roaches hidden:** threat goes medium → macro at 270 s → high at 283.2 s, and worker_target stays ≤25 afterwards.
- **`state_growth.py` on seeds 5 and 1:** state stays flat.

## Limitations
- The prior call deleted its 73-assertion simulator, so I could not rerun it.
- Every replay shows `no_scouting_information_by_2_45`. This comes from replaying parent observations, which have no Overlord of ours at the watch point.
- Thresholds are still uncalibrated against live games.
