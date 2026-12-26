# scratch1-run1-gen3 (solo round 3): candidate

**Parent:** scratch1-run1-gen1. It won 18/18 games from Medium to CheatVision and lost 6/6 against CheatMoney and CheatInsane. The compared gen2 was not selected.

## What the evidence showed
- **Keep the parent's attack/retreat cycle.** gen2 replaced it with a home-hold posture and died at 12:52 in CheatInsane game 15; the parent survived that game to 29:01. The parent's opening, 7:00 attack and re-attack cycle are retained.
- **Late-game production stall (games 15 and 22).** After 15:00 the parent banked 1.3k–8.6k minerals with 30–83 idle larvae. Three causes:
  - the gas goal counted depleted extractors (live extractors fell from 8 to 2);
  - Zerglings were forbidden as the gas fallback once Banelings were flagged;
  - `can_spend` let a gas reservation block Drones, Overlords and Queens.
- **Fast cheat losses (06, 07, 14, 23).** The AI's 8:30–9:40 wave hit the forward bases. Those bases had no static defense (the parent's Spine sat at the back natural), and 18–40 drones were lost in each fight. In game 23, drones stayed at 16–20 for three minutes after the bust was held.

## Changes (plan C1–C10)
- **C1:** a resource an item does not cost never blocks it.
- **C2:** only live extractors count toward the gas goal. From 11:00 the goal rises to min(2 × bases, 12).
- **C3:** a mineral sink when gas runs short. Larvae fall back to a Roach, then to Zerglings, which are allowed even with Banelings flagged once the bank reaches 400 minerals. Two extra Queens are allowed. Spare-mineral Spines are built from 12:00.
- **C4:** Spines at the forward base: 2 from 7:30, 3 from 8:30, and 4 (plus 2 at the second forward base) after a sighting of an enemy army with power ≥ 35.
- **C5:** two Queens per base from 7:30. Creep Queens stay within 35 of a base.
- **C6:** drones evacuate from a base the defenders cannot hold.
- **C7:** after a held early bust, drones come first when the economy is far behind.
- **C8:** a larger Overlord buffer between 20 and 69 supply.
- **C9:** the second Evolution Chamber is built at 7:00 or 44 drones.
- **C10:** state hygiene checks for the new collections.

## Verification (offline only; no games were run)
- The policy loads with `code_policy.py`.
- I replayed the policy over all 48 recorded games:
  - no exceptions, no invalid or stale-tag intents, no unit commanded twice in a tick;
  - p95 tick time ≤ 1.82 ms, max 3.77 ms;
  - final state ≤ 10.8 KB.
- `state_growth.py` on games 15 and 22: state stays bounded.
- 40/40 behavior checks pass on observations taken from the traces.
- In the game-15 replay after 15:00, ticks with an idle larva and spendable budget drop from 1998 (parent) to 342.
- **Limitation:** the replay is open-loop, so the candidate's actions do not feed back into later observations. All thresholds are untested in live games.
