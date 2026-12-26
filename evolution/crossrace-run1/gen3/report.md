# crossrace-run1-gen3 (solo, parent crossrace-run1-gen2)

Decision: **candidate**. plan.json has decision=plan with changes R1–R4. feedback_response is empty because no postmortem was supplied.

## Evidence
The parent went 11/20: Zerg 4/4, Protoss 4/8, Terran 3/8.
- **Protoss losses:** a ~4:05 Zealot/Adept raid arrived before the Roach Warren. Zerglings were thrown away and drone production froze.
- **Terran losses:** defend mode attack-moved into sieged Tanks while the Lurkers sat unused.

## Changes (parent behavior kept elsewhere; Zerg play is identical to the parent)
- **R1:** against Protoss, the Roach Warren is due at ≥17 Drones and ≥150 s, or at 165 s at the latest, and it goes first in the structure plan.
- **R2:** against Protoss, before 6:00 the policy makes no fallback Zerglings and builds up to 2 extra Queens while a raid is underway.
- **R3:** home defence holds a line out of sieged-Tank range: 17 from the Tanks, at the burrowed-Lurker line.
  - Includes Tank memory, a 2.0 ratio to start a dive and 2.4 to keep holding, and a 25 s timeout.
  - The hold is skipped if an own structure is under fire.
  - Ravager Bile on Tanks, and radial back-off when the hold point lies across the Tanks.
- **R4:** Protoss/Terran gas bank band is [175,75] before Lair (parent [400,200]).

## Checks (offline only; no live games)
- All 20 parent traces replayed with no exceptions. All 4 Zerg games are identical to the parent on every tick.
- Protoss Warren build intent moves from about 242–246 s to 150–154 s in all 8 Protoss games.
- Terran siege holds trigger in 7 of 8 games.
- Closed-loop siege fixture: 16/16 pass. It first failed 2 checks: a policy bug (units walked through Tank fire to reach the hold point) and a fixture bug. Both were fixed.
- p95 tick time is at parity with the parent. state_growth is bounded at 24–27 KB.

## Limitations
- All threshold values still need calibration in live games.
- The Terran late-game maxed-army loss is not addressed this round.
