"""Run a policy on the recorded observations of one game; StarCraft II is not needed.

The recording is a training game of Final at level 10 (seed 700900009, the AI rushes, Final wins; Mid lost on this
seed at 10:42).  Each line holds the observation of one step and the commands that Final gave in the real game.
Final must give the same commands again on every step.  Another policy sees the same observations, so its commands
differ, and what it would have done to the game is not simulated.

    python run_policy_offline.py                          whole game, about 20 to 40 seconds
    python run_policy_offline.py --steps 500              first 500 steps
    python run_policy_offline.py --policy policies/mid    other policy on the same observations
"""
import argparse
from collections import Counter
import json
import lzma
from pathlib import Path
import sys
import time

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE / 'prompts/tools'))
from code_policy import PolicyInstance  # noqa: E402

parser = argparse.ArgumentParser()
parser.add_argument('--policy', default='policies/final')
parser.add_argument('--steps', type=int, default=0, help='0: whole game')
args = parser.parse_args()

policy = PolicyInstance.from_directory(HERE / args.policy)
steps = same = 0
kinds, spent = Counter(), 0.0
with lzma.open(HERE / 'example_game/final_seed700900009.jsonl.xz', 'rt', encoding='utf-8') as stream:
    for line in stream:
        record = json.loads(line)
        start = time.perf_counter()
        result = policy.tick(record['observation'])
        spent += time.perf_counter() - start
        commands = [entry['intent'] for entry in result['emitted_intents']]
        kinds.update(command['kind'] for command in commands)
        steps, same = steps + 1, same + (commands == record['commands'])
        seconds = record['observation']['game_seconds']
        if steps == args.steps:
            break
print(f'{args.policy}: {steps} steps up to {int(seconds) // 60}:{int(seconds) % 60:02d} of game time, {1000 * spent / steps:.1f} ms per step')
print('commands:', ', '.join(f'{kind} {count}' for kind, count in kinds.most_common()))
print(f'steps with exactly the commands of the recorded game: {same} of {steps}')
