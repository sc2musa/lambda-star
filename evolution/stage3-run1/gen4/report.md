# stage3-run1-gen4

**Decision:** candidate. It is gen3 plus one new rule (F10), on the parent gen1. It has not been played live.

**Why the last draft was rejected (mechanical-r0):** it ran exactly like gen3. This version behaves differently, for a reason found in the games.

**Finding:** gen3 sends six Roaches on raids while the army is still gathering at home.

| gen3 raids started | Raids | Value lost | Value killed (estimate) |
|---|---|---|---|
| outside an attack | 41 | 17900 | 11975 |
| first 60 s of an attack | 43 | 13200 | 18125 |
| later in an attack | 60 | 9500 | 60625 |

Ten raids left at 9:06-10:21, when the AI's big wave is due, with 17% of the army supply. They lost 4600 value and killed 1275.

**Change F10:** a raid starts only when the main attack has lasted 60 seconds. F1-F9 are as in gen3, which won all 15 games it finished (parent: 14 of 16).

**Checks (offline):**
- In all 15 gen3 games the orders are equal up to that version's first raid.
- 31 replays and 12 perturbed replays (192537 ticks) gave no exception and no invalid order.
- All 164 raids in these replays started 60 s or more into an attack.
- Without any enemy sighting the army still attacks, first at 697-851 s in the three games tested.
- The F1-F9 behavior assertions were not rerun; those functions are unchanged.

**Not adopted:**
- Waiting for a larger army before a launch: 114 launches show no clear effect.
- Walking home after a called-off raid: no clear gain in simulation.

**Open risk:** the benefit of F10 is inferred from recorded games. No finished gen3 game was lost because of raids, so it may not show in the win count.
