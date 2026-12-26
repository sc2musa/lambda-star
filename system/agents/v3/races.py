"""Computer race and difficulty per seed (the cross-race stage and Scratch I).

A match or validation config may carry ``seed_races``: one race per entry of ``seeds`` (same order). Without it
every game is against the Zerg computer exactly as before (``ai_race`` absent). A Zerg entry in ``seed_races``
also plays without ``--ai-race``, so its game, cache key and manifest equal an ordinary Zerg game.

Likewise ``seed_difficulties`` (Scratch I, evolution from the 128-line zergling rush on a fixed mix of levels)
gives each seed its own computer difficulty; without it every game uses the config's single difficulty.
"""
from collections import Counter
import sys

from .contracts import RUNTIME
from .storage import require


def _computer_opponent():
    if str(RUNTIME) not in sys.path:
        sys.path.insert(0, str(RUNTIME))
    from sc2_zvz import computer_opponent
    return computer_opponent


def ai_races():
    return _computer_opponent().AI_RACES


def difficulties():
    return _computer_opponent().DIFFICULTIES


def check_seed_races(seeds, seed_races):
    require(isinstance(seed_races, list) and len(seed_races) == len(seeds)
            and all(race in ai_races() for race in seed_races),
            'seed_races must list one of ' + ', '.join(ai_races()) + ' per seed, in seed order')


def check_seed_difficulties(seeds, seed_difficulties):
    require(isinstance(seed_difficulties, list) and len(seed_difficulties) == len(seeds)
            and all(level in difficulties() for level in seed_difficulties),
            'seed_difficulties must list one of ' + ', '.join(difficulties()) + ' per seed, in seed order')


def per_seed(config):
    """True when the computer opponent depends on the seed (seed_races or seed_difficulties)."""
    return config.get('seed_races') is not None or config.get('seed_difficulties') is not None


def difficulty_for(config, seed):
    """The computer difficulty of this seed's game."""
    if config.get('seed_difficulties') is not None:
        return config['seed_difficulties'][config['seeds'].index(seed)]
    return (config.get('opponent') or {}).get('difficulty') or config.get('difficulty')


def race_for(config, seed):
    """The non-Zerg computer race of this seed's game, or None for the Zerg computer."""
    if config.get('seed_races') is not None:
        race = config['seed_races'][config['seeds'].index(seed)]
        return None if race == 'Zerg' else race
    return config.get('ai_race')


def opponent_for(config, seed):
    """The computer configuration of this seed's game (race, difficulty, build)."""
    base = config['opponent']
    return _computer_opponent().configuration(difficulty_for(config, seed), base['ai_build'], race_for(config, seed))


def label(config, seed, difficulty=None):
    """Replay/digest label of the computer player, e.g. 'computer CheatInsane' or 'computer Terran CheatInsane'."""
    race = race_for(config, seed)
    if config.get('seed_difficulties') is not None:
        difficulty = difficulty_for(config, seed)
    difficulty = difficulty or (config.get('opponent') or {}).get('difficulty') or config.get('difficulty', '?')
    return 'computer ' + (race + ' ' if race else '') + difficulty


def races_named(config):
    """True when games name their opponent race (seed_races or a fixed non-Zerg race)."""
    return config.get('seed_races') is not None or bool(config.get('ai_race'))


def race_counts(config):
    """Games per computer race over the computer seeds, e.g. {'Terran': 8, 'Protoss': 8, 'Zerg': 4}."""
    return dict(Counter(race_for(config, seed) or 'Zerg' for seed in config['seeds']))


def difficulty_counts(config):
    """Games per computer difficulty over the computer seeds, in increasing strength, e.g. {'Medium': 3, ...}."""
    counts = Counter(difficulty_for(config, seed) for seed in config['seeds'])
    return {level: counts[level] for level in difficulties() if counts[level]}
