# Running the system

The experiments ran on Windows 11 with Python 3.11. The paper uses StarCraft II 5.0.16. The code also runs on 5.0.17, the version that Battle.net installs now (December 2026).

## Install

1. Install StarCraft II (the free Starter Edition is enough) and start it once.
2. Download the map pack `Ladder2019Season3` from [Blizzard's s2client-proto page](https://github.com/Blizzard/s2client-proto#downloads) and unpack it into `<StarCraft II folder>/Maps/`.
3. In this folder:

```
python -m venv .venv
.venv\Scripts\activate
pip install --require-hashes -r requirements-windows.lock
```

## Let a program play

```
python run_policy_batch.py --policy ../policies/final-5.0.17 --game-version 5.0.17 ^
  --difficulty CheatInsane --games 1 --workers 1 ^
  --seed-start 900100001 --game-time-limit 2400 --output-dir out/final-5.0.17 ^
  --sc2path "C:/Program Files (x86)/StarCraft II" ^
  --map "C:/Program Files (x86)/StarCraft II/Maps/Ladder2019Season3/AcropolisLE.SC2Map"
```

`--difficulty` takes the names of the StarCraft II API: `Easy`, `Medium`, `MediumHard`, `Hard`, `Harder` (level 6), `VeryHard`, `CheatVision`, `CheatMoney`, `CheatInsane` (level 10). `--ai-race` changes the race of the opponent. The result and the replay are written to the output folder. With the same game version, the same seed gives the same game.

`--game-version` must match the installed game. Without it the program expects 5.0.16, the version of the paper. Battle.net installs only the current version, so 5.0.16 needs an older copy of the game folder. On 5.0.17 we tested `final` and `final-5.0.17`; the other programs were not tested there.

## Run the evolution

`configs/` holds the settings of all runs. Stage I is split into four files (`stage1_a`: multi-agent and single agent; `stage1_b` and `stage1_c`: single agent and league gate; `stage1_d`: the two multi-agent ablations). `patch5017` holds the two runs on version 5.0.17; all others need 5.0.16.

1. Install [Claude Code](https://code.claude.com) and log in. A run of five generations used about US$26 to 47 of model usage at API prices with a single agent, and US$79 to 128 with several agents.
2. In `configs/<stage>/ABLATION.json`, replace `<StarCraft II folder>`.
3. Start the parent's games, then the runs. Both commands continue where they stopped.

```
python run_ablation.py --study configs/stage3 start
python run_ablation.py --study configs/stage3 pool --max-parallel 2
python run_ablation.py --study configs/stage3 status
```

In our runs the sessions also read a notes file. To repeat this condition, copy `../prompts/project_notes.md` to `AGENTS.md` in this folder.

The agent gets a shell on your computer. Its instructions restrict it to its own folder, and a scan of the session log holds back every session that seems to have left it, but this is not a sandbox. Use a separate machine or account if that matters to you. A held session waits for a decision with `python -m agents.v3 review-access`.

## Code

| Path | Content |
|---|---|
| `run_ablation.py` | the loop: sessions, checks, paired games, gate |
| `run_policy_batch.py`, `run_eval_queue.py`, `run_league_rr.py` | evaluation of one program, queue of evaluations, round robin |
| `agents/v3/` | instructions of the agents, evidence files, checks of a candidate, gate rules, league |
| `runtime/sc2_zvz/` | interface between a policy and the game (python-sc2) |
| `runtime/policies/` | the rush script (`zergling-rush`), Initial (`adaptive-zerg-4`) and the programs between them |

Tests, without the game: `python -m pytest agents/v3/tests runtime/tests`
