"""Computer difficulty with the game's default build choice unless explicitly pinned.

The computer is Zerg unless a race is given (held-out cross-race evaluation, runs/eval-races/); the Zerg
configuration and its id are exactly those of every earlier game.
"""

# python-sc2 Difficulty names in increasing strength; the three Cheat* levels get extra vision/income.
DIFFICULTIES = ('VeryEasy', 'Easy', 'Medium', 'MediumHard', 'Hard', 'Harder', 'VeryHard',
                'CheatVision', 'CheatMoney', 'CheatInsane')
AI_BUILDS = ('RandomBuild', 'Rush', 'Timing', 'Power', 'Macro', 'Air')
AI_RACES = ('Zerg', 'Terran', 'Protoss')


def configuration(difficulty='Easy', ai_build=None, race=None):
    race = race or 'Zerg'
    if difficulty not in DIFFICULTIES:
        raise ValueError('Unknown computer difficulty: ' + str(difficulty))
    if ai_build is not None and ai_build not in AI_BUILDS:
        raise ValueError('Unknown computer build: ' + str(ai_build))
    if race not in AI_RACES:
        raise ValueError('Unknown computer race: ' + str(race))
    suffix = '' if ai_build in (None, 'RandomBuild') else '_' + ai_build.lower()
    return {'id': 'builtin_' + race.lower() + '_' + difficulty.lower() + suffix,
            'race': race, 'difficulty': difficulty, 'ai_build': ai_build}


def make_computer(difficulty='Easy', ai_build=None, race=None):
    from sc2.data import AIBuild, Difficulty, Race
    from sc2.player import Computer

    race = configuration(difficulty, ai_build, race)['race']
    if ai_build is None:
        return Computer(Race[race], Difficulty[difficulty])
    # Explicit builds are retained only for callers reproducing a pinned setup.
    return Computer(Race[race], Difficulty[difficulty], ai_build=AIBuild[ai_build])
