# stage1-league2-gen5 (solo: plan + implementation)

Parent: stage1-league2-gen4. It went 8/8 against the Harder Zerg AI, 7-0-1 in self-play and 1-3 against gen2 in league. Decision: **candidate**.

## What the evidence showed
- **Too few drones against a parity bot.** The ling-flood flag fired in all 16 traced games, mostly from lings an Overlord saw at the enemy's own base. It bought +2 Queens and 3 Spines. In lg01-p2, drones stayed at 23-24 from 5:20 to 7:40. Mid-game, the army floor took all minerals while 13-34 larvae sat idle at 57-62 drones; gen2 mined with 65-68.
- **Attacks at false advantage.** The upgrade bonus scales only our side. Trigger attacks into equal armies repeated and lost (lg00-p1 at 633/797/930/1003 s; lg00-p2 at 853 s).
- **Games not closed.** sp03-p2 hit the 40:00 limit: the opponent had 0 bases, and its last Extractor was remembered but ignored by the hunting split. In 04-zerg-4 the army spent 6 minutes stuck at a cliff edge, attack-moving to straight-line waypoints.

## Changes (plan Z01-Z07, all in policy.py)
- **Z01:** the flood flag counts only lings on our half (10 visible or 12 remembered in 30 s).
- **Z02:** after 7:00, the time-based army floor drops to 0.75x when three things hold: home defense already covers the enemy estimate, nothing threatens a base, and no enemy ground was seen on our half in the last 30 s.
- **Z03:** attack, counter and retreat comparisons assume the enemy has our upgrade levels.
- **Z04:** an attack that lost at least 8 weight and more than twice its inferred kills raises the trigger margin by 0.15 for 180 s (at most 2 count).
- **Z05:** the army hunts remembered non-townhall structures before sweeping expansion sites.
- **Z06:** when an attack stalls (no distance gain for 6 s, no enemy near), the army attack-moves to the target itself so the engine paths around cliffs.
- **Z07:** new state stays bounded. `army_seen` is replaced every tick; failed attacks are pruned after 180 s.

Everything else is unchanged: opening, build order, tech path, composition, Queens, scouting, home defense and supply fallbacks.

## Verification (offline only)
- The policy loads with the supplied `code_policy.py`. UNIT_TYPES and the behaviour-tree leaves match the parent.
- 19/19 behaviour assertions pass on fixtures built from real observations, on two fixture sets. The parent fails the Z01 check and lacks the Z02 field, so the fixtures tell the two apart.
- Open-loop whole-tree replays over 36 trace slots raised no exceptions. Worst tick was 11.6 ms and final state at most 24 KB. `state_growth.py` on a 40:00 game showed flat state of 15-28 KB.
- Open-loop comparison with the parent:
  - In the three lost gen2 games, the candidate makes 3 trigger attacks where the parent made 8.
  - In computer games the first attack comes 0-15 s later in 6 of 8 traces, and 100-160 s later (at the maxed fallback) in games 01 and 06.
- No SC2 games were run. Economy and fight outcomes are predictions, not measurements.

## Risks to watch
- A thinner mid-game army against an AI push at 10-13 minutes.
- Later attacks give the AI more time to tech.
- Failure detection is noisy because inferred kills undercount.
- Deferred: the home defense switching between engage and hold (lg00-p2, 883-952 s).
