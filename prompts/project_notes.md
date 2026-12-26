# Project notes read by every session (English translation)

Our launcher puts the notes file `AGENTS.md` of our project in front of the task of each session, in addition to the instructions in this folder. These are the two sections that concern the game. The other two sections are rules for naming policies and for the number of games that run at the same time. Some plans cite this file as "AGENTS.md" or as the wish of "the user".

## Opponent and strategic planning

- Tests use the map Acropolis LE.
- Games fix only the difficulty of the built-in Zerg AI, not a rush or another build. The game chooses the build by its default.
- The first policy, a rush with Zerglings, is a replaceable start. Sixteen workers, Zerglings only and attacking with eight of them are not constraints. The Planner first assesses economy, expansion, technology, units, scouting and the change between attack and defense over the whole game, and then proposes a strategy that can be tested.
- Gas, technology and production that one strategy needs are implemented together. There are no artificial limits on lines of code, file size, syntax tree, behavior tree, state size, computation per step or number of commands. Code is not compressed and tactics are not cut for old limits. Keeping the unit metadata of the parent does not mean keeping its army composition.

## Duties of the agents

- The Planner designs the strategy: build order, mining and expansion, buildings, technology, army composition, the phases from opening to late game, scouting, micro, abilities and adaptation. A plan is not a single local patch.
- The Coder uses the python-sc2 interface of the project correctly, implements the plan, checks syntax and runtime errors, and splits the program into functions with one purpose each.
- The Critic analyzes macro, micro, the opponent's strategy and robustness after the games. In a new round the Critic writes the postmortem first, then the Planner plans and the Coder implements. A review before the games is not a postmortem.
- Each recommendation of the Critic is kept in the Planner's answer. Accepted ones are linked to a change, and the Coder links the change to functions and checks.
- **The main problem at present is that the main army stays at home for a long time and does not attack.** The Planner must give attack and scouting plans that work when information is incomplete, distinguish the memory of enemy buildings from an immediate threat, and avoid that gathering, scouting and route checks wait for each other. The Coder must implement these transitions. The Critic must verify them with records of leaving the own base, moving toward enemy targets, fighting and attacking enemy buildings. Full supply, longer survival, move commands or passed offline checks do not count as an effective attack.

Between the Stage III sessions and the repeated first sessions, the first of these sections gained a few lines that describe our later experiments (other maps, other races). They contain no results and no advice on strategy.
