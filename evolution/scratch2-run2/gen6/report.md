# scratch2-run2-gen6 (solo, parent gen4)

**Decision:** plan + candidate.

**Strategy:** Keep the parent's roach/queen/spine fortress and its attacking waves. Get 4 burrowed Lurkers onto the fortress line before CheatInsane's 8:30-9:20 max push. In the replays, parent wins had their first Lurker at 8:21-8:58. Five of the nine losses had no Lurker before the collapse.

**Changes:**
- **C1 – earlier tech:**
  - Lair at Warren + 2 queens + 30 drones (or at 4:00).
  - Hydralisk Den once the Lair is ready and there are 40 drones (or at 5:45, or at once vs air).
  - Lurker Den as soon as the Den is ready.
  - These buildings have resources reserved for them and are never deferred.
- **C2 – Lurker minimum:** at least 4 Lurkers, with a hydra feed to supply the morphs.
- **C3 – Lurkers stay home:** Lurkers hold the fortress until 150 supply. Waves launch from the other units.
- **C4 – early gas discipline:** one extractor and at most 3 gas drones until the Lair starts. Gas mining pauses at ≥200 banked gas and resumes below 100.
- **C5 – supply budget fix:** the budget subtracts the half supply of an odd Zergling count.
- **C6 – identity:** candidate name in root.json.

Every other area is unchanged from the parent; plan.json `parent_retention` records this per area.

**Checks run (offline only, no games):**
- The policy loads with code_policy.
- 47/47 behavior assertions pass.
- Open-loop replays of games 01, 12 and 02 ran without exceptions: up to 1.7 ms per tick on average, 13.4 ms worst.
- state_growth on a 6687-tick game: state stays bounded at 6-20 KB.
- A coarse closed-loop economy simulation shows the first Lurker at 7:37 vs the parent's 8:23.

**Known risk:** in that same simulation the candidate has 7-11 fewer drones than the parent at 6:00-6:30, and 5 fewer at 9:00. If real games repeat gen5's macro losses, move the Den gate later.

All temporary helpers have been removed.
