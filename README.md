# λ-Star: RSI Code as Policy for StarCraft II

Weiyu Ma, Xuanzhi Yang, Jian Zhao

[Paper (PDF)](paper/lambda-star.pdf)

λ-Star (read "Lambda-Star") plays full games of StarCraft II with a program: a behavior tree and a few thousand lines of Python. A frozen large language model rewrites this program between games from replays and traces. A gate on paired random seeds decides whether the new program is kept. During play no model is called.

![Results of λ-Star](paper/results.png)

| | Result |
|---|---|
| Strongest built-in AI (level 10, Zerg vs. Zerg) | **59 of 60** held-out games won |
| Training | 256 games, about US$120 of model usage, one desktop computer |
| Published reinforcement learning agents at level 10 | 250 to 27,000 times as many training games, 86% and 75% wins (other maps and game versions) |
| Eight maps never used in training | 136 of 159 games won (86%) |
| From a 128-line script, without human-supervised rounds | 41 of 60 games won at level 10 |
| After the game update to version 5.0.17 (not in the paper) | the same program won 109 of 120 games at level 10, its successor after five more generations 115 of 120 |

This repository contains every candidate program of the 18 evolution runs, of 8 control sessions and of two later runs on game version 5.0.17, promoted or rejected, with its behavior tree, plan and results, and the code that ran the experiments.

## Start here

You need Python 3.10 or later. The first two commands need neither StarCraft II nor extra packages.

```
python check_results.py          # recomputes the numbers of the paper from the per-game results
python run_policy_offline.py     # runs Final on a recorded game and compares every command
```

To watch it play, open a file in `replays/final-5.0.17_level10/` with the current StarCraft II (5.0.17); the other replays are from 5.0.16. To let a program play on your computer, see [`system/README.md`](system/README.md).

## The programs

`policy.py` is the program and `root.json` its behavior tree. The tree has a parallel root whose leaves are Python functions that run in order on every step.

| Folder | Paper | Lines | Wins at level 10 | What it is |
|---|---|---|---|---|
| [`policies/rush-script`](policies/rush-script) | Rush script | 128 | 0 of 20 | attacks early with Zerglings |
| [`policies/initial`](policies/initial) | Initial | 4,120 | 0 of 20 | start of the main lineage |
| [`policies/early`](policies/early) | Early | 3,213 | 1 of 60 | end of Stage I (trained against level 6) |
| [`policies/mid`](policies/mid) | Mid | 3,661 | 27 of 60 | Stage II (level 10) |
| [`policies/final`](policies/final) | **Final** | 4,240 | **59 of 60** | Stage III (level 10) |
| [`policies/cross-race`](policies/cross-race) | Cross-race | 5,138 | 18 of 20 | Final after five more generations against Terran and Protoss: 24 and 43 of 60 wins (Final: 12 and 20) |
| [`policies/scratch-early`](policies/scratch-early) | Scratch-Early | 3,543 | 11 of 60 | from the rush script, 5 generations |
| [`policies/scratch-mid`](policies/scratch-mid) | Scratch-Mid | 3,590 | 19 of 60 | from the rush script, 8 generations |
| [`policies/scratch-final`](policies/scratch-final) | Scratch-Final | 4,057 | 41 of 60 | Scratch-Mid after 8 more generations at level 10 |
| [`policies/final-5.0.17`](policies/final-5.0.17) | not in the paper | 5,027 | 115 of 120 on 5.0.17 | Final after five more generations on the current game version. **Use this one with an up-to-date StarCraft II.** |

Good places to read:

- [`policies/final/policy.py`](policies/final/policy.py): start with `initial_state`, `ACTIONS` and `macro_actions`.
- [`evolution/stage3-run1/gen1/plan.json`](evolution/stage3-run1/gen1/plan.json): the model finds out why Mid loses to early attacks, lists its changes and predicts their effect.
- [`prompts/instructions_single_agent.md`](prompts/instructions_single_agent.md): the complete instructions of the agent.

## Game version 5.0.17

All results of the paper are from StarCraft II 5.0.16. Version 5.0.17 starts a game with 12 workers instead of 8 and takes back many balance changes. We first ran Final unchanged on 5.0.17. Then two separate runs evolved it there for five generations each. The agent received the parts of the official patch notes that concern Zerg vs. Zerg, but no hint about why Final lost.

| Level 10, version 5.0.17 | Final, unchanged | Run 1 | Run 2 (`final-5.0.17`) |
|---|---|---|---|
| Test games won | 109 of 120 | 113 of 120 | **115 of 120** |
| Games with an early attack by the built-in AI | 11 of 22 | 18 of 21 | 19 of 22 |
| Other games | 98 of 98 | 95 of 99 | 96 of 98 |

- Final lost only games in which the AI opened with economy and still attacked before 7:30. The agent found this in the replays in its first generation. The new programs recognize the attack from scouted units, build army earlier, add Spine Crawlers and hold the second base instead of the third.
- With 109 wins at the start there is little room to improve, and the gain over 120 paired seeds is not statistically significant (run 1: 7 seeds gained and 3 lost, p = 0.34; run 2: 8 gained and 2 lost, p = 0.11; exact sign test).
- Both runs together used 220 training games and US$71 of model usage. Another 60 games of Final served to choose the training seeds, by the time of the AI's first attack and not by the result.
- Run 2 was chosen by a rule fixed before the runs: more wins on the 60 test seeds from 910300000 (57 against 56). On the 60 seeds of the paper it wins 58 games, Final 54.

## Folders

| Folder | Content |
|---|---|
| `policies/` | the ten named programs above |
| `evolution/<run>/gen<k>/` | every candidate of the 18 runs, of the eight independent rewrites and of the two runs on 5.0.17: program, behavior tree, plan, report and notes on the implementation; for multi-agent runs also the postmortem and the review. A folder without a program is a session in which the model proposed no change. |
| `prompts/` | instructions of the single agent and of the Critic, Planner and Coder, the task text, the interface of a policy, and the tools the agent gets |
| `example_session/` | what one session received: digests and event files of 16 games. The step-by-step traces are left out because of their size. |
| `example_game/` | observations and commands of one training game of Final, for `run_policy_offline.py` |
| `replays/` | all 60 held-out level-10 games of Final, the same seeds played by `final-5.0.17` on version 5.0.17, and the game of Figure 1a for the five programs shown there |
| `results/` | results of every game, gate decisions, costs |
| `system/` | code of the loop, of the game interface and of the evaluation, with the settings of all runs |
| `paper/` | the paper |

## Runs

| Folder in `evolution/` | Paper | Trained against |
|---|---|---|
| `stage1-multi`, `stage1-multi-nocritic`, `stage1-multi-nopostmortem` | Stage I, multi-agent and its two ablations | level 6 |
| `stage1-single1` to `stage1-single3` | Stage I, single agent | level 6 |
| `stage1-league1`, `stage1-league2` | Stage I, league gate | level 6 and earlier policies |
| `stage2-run1`, `stage2-run2` | Stage II | level 10 |
| `stage3-run1`, `stage3-run2` | Stage III | level 10 |
| `crossrace-run1`, `crossrace-run2` | cross-race stage | level 10, Terran, Protoss and Zerg |
| `scratch1-run1`, `scratch1-run2` | Scratch I, from the rush script | levels 3 to 10 |
| `scratch2-run1`, `scratch2-run2` | Scratch II | level 10 |
| `rewrite1` to `rewrite8` | independent rewrites of Mid | level 10 |
| `patch5017-run1`, `patch5017-run2` | not in the paper; from Final, on version 5.0.17 | level 10 |

A candidate is called `<run>-gen<k>`. Early is `stage1-league1-gen5`, Mid `stage2-run1-gen5`, Final `stage3-run1-gen4`, Cross-race `crossrace-run2-gen5`, Scratch-Early `scratch1-run2-gen5`, Scratch-Mid `scratch1-run2-gen8`, Scratch-Final `scratch2-run2-gen8` and Final-5.0.17 `patch5017-run2-gen5`. Names inside programs and texts were changed to these names. Apart from comments and docstrings, every program is the one that played.

## Results files

| File in `results/` | One row per |
|---|---|
| `heldout_games.csv` | game outside training: policy, level, map, race of the opponent, seed, outcome, length in minutes, and for some level-10 games the opening of the built-in AI |
| `version_5.0.17_games.csv` | game on version 5.0.17 outside training: as above, with the time of the first fight and whether it was an early attack |
| `training_games.csv` | training seed and generation: scores of parent and candidate (win 1, time limit 0.5, loss 0; empty: invalid game) |
| `training_games_against_earlier_policies.csv` | game of the two runs with the league gate against the parent and earlier policies |
| `gate_decisions.csv` | generation: points, improved and regressed seeds, decision |
| `league_games.csv`, `league_ratings.csv` | game of the round robin between 17 policies, and its ratings |
| `sessions.csv`, `runs.csv` | agent session (tool calls, minutes, cost at API prices), and run (total cost) |

Levels 6 to 10 are Harder, VeryHard, CheatVision, CheatMoney and CheatInsane in the StarCraft II API. All games use version 5.0.16, except those of the `patch5017` runs and in `version_5.0.17_games.csv`. They use 8 game loops per step and a limit of 2,400 seconds. The built-in AI chooses its own opening. The map is Acropolis LE unless a file says otherwise.

## Good to know

- **Start program.** Initial is itself a product of self-evolution: GPT-6 Astra in OpenAI Codex wrote it from the rush script within a week, supervised by a Diamond-league Terran player. The authors estimate about 200 games for this step. They are not part of the 256 games. The Scratch runs start from the rush script without this step.
- **Seeds.** Training seeds and held-out seeds never overlap. Seeds 900100000 to 900100019 at level 10 also served to choose Mid. On the other 40 seeds Final wins 39 games.
- **Project notes.** The sessions also read the notes file of our project ([`prompts/project_notes.md`](prompts/project_notes.md)). It contains one hint on strategy: the army should not stay at home. The two runs on 5.0.17 did not read it.
- **What the opponent is.** The built-in AI is a fixed scripted opponent. These results do not measure strength against people.

## Citation

```bibtex
@misc{ma2026lambdastar,
  title        = {{$\lambda$-Star}: {RSI} Code as Policy for {StarCraft~II}},
  author       = {Ma, Weiyu and Yang, Xuanzhi and Zhao, Jian},
  year         = {2026},
  howpublished = {\url{https://github.com/sc2musa/lambda-star}}
}
```

## License

The code, the evolved programs, the prompts and the result files are released under the [MIT License](LICENSE). The paper (`paper/`) is © the authors.

StarCraft II, its game pictures, icons and maps © Blizzard Entertainment. This project is not affiliated with Blizzard Entertainment. The game and its maps are not part of this repository.
