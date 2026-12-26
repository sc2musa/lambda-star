# scratch2-run1-gen9 (solo, parent gen6)

**Decision:** plan + candidate.

**Strategy.** The parent's macro plan is retained. It wins 14 of 24 seeds and covers the hatch-first opening, roach/hydra/lurker composition, waves, crisis handling and end-game hunting. Only one failure is changed: the three seeds with an early baneling or ling-flood signature (08/12/22). No recorded win has this signature, and the evidence shows those games are lost economically, with 13-34 drones until 8:00.

**Changes (U1-U6).**
- **Bust hold.** A new "bust" doctrine variant holds the attack with queens first, then 1-2 spines and 4-8 roaches, sized to the threat.
- **Micro.** In bust games, lings step away from banelings and drones are not pulled against banes.
- **Release.** The hold ends once after 5:00 with 20 s of calm, or at 6:30 at the latest.
- **After the hold.** Default macro runs with a 60 s delay that tapers to none by 11:00. This replaces the old army stage.

**Deliberately unchanged.** The 7 first-push collapses (P2) are not touched. No signal before that fight appears only in losses, and earlier attempts to change it cost 5-8 wins.

**Checks (offline only, no SC2 games run).**
- The policy loads with code_policy.
- All 21 other seeds replay with identical intents. Worst tick is 28 ms.
- Seeds 08/12/22 diverge only after the signature and run to the end without errors.
- Behaviour tests pass 31/31.
- State stays flat at 23 KB or less.

**Limitation.** What happens after divergence in 08/12/22 is a prediction, not a measurement. The expected gain is modest: 3 target seeds, and selection needs 2 net-improved pairs.
