# scratch2-run2-gen8 (solo: plan + implementation)

Decision: **candidate**. Edited from the parent scratch2-run2-gen4 (15/24 wins).

## What the evidence showed
- The first enemy push (8:30-9:10) and the max push (11:00-12:30) at our forward third decide the games.
- The parent's opening read sets `early_roaches` in all 24 games, because the Roach Warren is seen complete at about 199 s. As a result, macro-build games also run the emergency "prepare" plan, and the bot has only 19-26 drones at 5:00 against the enemy's 32-38.
- The first attack wave is forced at 6:00+ even in defensive posture. In 20 of 24 games about 20 supply left at 7:10-8:10. Fights away from home lost more than they killed, and in games 12 and 20 the army was away or dead when the push arrived.

## Plan (plan.json) and implementation (policy.py)
- **C1, opening read:** the bot now prepares only on rush signals it actually sees:
  - lings: 6 or more before 190 s, 8 or more before 240 s, or 2 or more in our half before 240 s;
  - roaches: 1 or more before 212 s, 3 or more before 226 s, any in our half before 300 s, or a Warren inferred to have started before 140 s;
  - banelings.
  If nothing was scouted by 235 s, the "unscouted" fallback keeps the parent's behaviour. Emergency answers keep the parent's 2 spines and 6 roaches (`read_opening`, `update_pressure`).
- **C2, attack doctrine:** the forced first wave only goes out in normal posture. In defensive posture the army holds the fortress until one of these happens:
  - a push of 20+ supply is beaten off and the army is at least as strong as the remembered enemy (counter-attack within 30 s);
  - posture returns to normal;
  - the parent's stall-break or maxed-army rules fire.
  No wave starts into 10+ supply of enemy army in our half unless the army is maxed (`wave_ready`, `counter_attack_ready`, `track_push_episode`).
- **C3:** an unfinished Hatchery adds projected supply only from 75% progress (`pending_hall_supply`).
- **C4:** identity.
- Everything else is the parent, unchanged: hatch-first opening, fortress spines, defense queens, composition, micro, abilities, research, expansion and end-game hunt.

## Verification (offline only, no SC2 games)
- The policy loads with `code_policy`.
- **Replays of recorded games:** I ran all 48 recorded traces to game end (about 184k ticks). There were no exceptions; the worst tick was 25 ms and state stayed at or under 27 KB.
  - The read matched every enemy build family: macro read in 11 of the 12 parent macro games, with the "unscouted" fallback in game 05.
  - On the same recorded observations at 200-330 s, macro games propose 27-42 drones against the parent's 6-11, with no emergency units. Rush games keep the parent's intents.
- **state_growth.py:** no state key grows with game time.
- **Targeted synthetic checks:** 33 of 33 pass (read, wave doctrine, multi-tick push episode, hatchery supply).

## Limits
Replaying recorded observations does not test the real economy or fight outcomes, so the predicted +5 drones at 5:00, +3 at 10:00 and any better outcomes still need live games. Game outcomes on the same seed vary a lot from run to run.
