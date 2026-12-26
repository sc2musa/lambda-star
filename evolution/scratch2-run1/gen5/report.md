# scratch2-run1-gen5 (solo, parent scratch2-run1-gen4)

**Decision:** candidate. Files: plan.json, policy.py, root.json, proposal.json, static_validation.json.

**Problem.** In the parent, the timing doctrine (gen4) activates on scouted roach or baneling timings. In those games, reservations for queens, tech and research starved larva use. The result was 20-35 drones and idle larvae until 9:00, and the doctrine lost 7 of 8 such games (02,05,07,08,14,19,22).

**Change (D1-D7).** The doctrine now has two stages:
- **Econ stage:** default drone schedule, plus an econ rescue that trains drones before any reservation. Evo/Hydra/Lurker/Pit and research are deferred below 38 drones. A safety army of 8-12 supply covers this stage.
- **Switch to army stage:** at 58 drones, or at 6:30 with 40 drones, or at 7:30 at the latest.
- **Army stage:** an army-first ramp up to 120 supply, with drones replacing losses only (48-66). It keeps the parent's T3, spines and hold stance. Release happens only when maxed (185 supply) or at 15:00 with our bases calm.
- **New signature:** `ling_flood` (enemy lings seen before 150 s) enables the guard.
- **Unchanged:** opening, default economy, micro and attack logic.

**Verified offline:**
- The loader accepts the candidate.
- The 11 signature-free wins and losses 00/01/06/15 replay intent-identical to gen4.
- Doctrine games diverge only at activation (3:13-4:52).
- 36/36 behaviour tests on recorded-observation fixtures pass.
- State stays at 13-17 KB with a bounded key set. The worst tick is 20 ms.

**Not verified:** the replays are counterfactual after divergence, so actual drone counts, army size and outcomes need games. Win 16 is at risk. Thresholds are marked for calibration. Non-signature losses are deferred (P3).
