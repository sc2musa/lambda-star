"""Optional computer race: Terran/Protoss for held-out evaluation; the default stays exactly the Zerg computer."""
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from sc2.data import Difficulty, Race  # noqa: E402

from sc2_zvz import cli  # noqa: E402
from sc2_zvz.computer_opponent import configuration, make_computer  # noqa: E402


class ComputerRace(unittest.TestCase):
    def test_default_is_the_unchanged_zerg_computer(self):
        self.assertEqual(configuration('CheatInsane'), {'id': 'builtin_zerg_cheatinsane', 'race': 'Zerg',
                                                        'difficulty': 'CheatInsane', 'ai_build': None})
        self.assertEqual(configuration('Harder', 'Rush'), configuration('Harder', 'Rush', 'Zerg'))
        computer = make_computer('CheatInsane')
        self.assertEqual((computer.race, computer.difficulty), (Race.Zerg, Difficulty.CheatInsane))

    def test_other_races(self):
        for race in ('Terran', 'Protoss'):
            with self.subTest(race=race):
                self.assertEqual(configuration('CheatInsane', None, race)['id'], f'builtin_{race.lower()}_cheatinsane')
                self.assertEqual(make_computer('CheatInsane', None, race).race, Race[race])
        with self.assertRaises(ValueError):
            configuration('CheatInsane', None, 'Random')

    def test_cli(self):
        base = ['match', '--map', 'x', '--sc2path', '.', '--output-dir', 'x']
        args = cli.parser().parse_args(base + ['--opponent', 'computer', '--ai-race', 'Terran'])
        cli.validate_controllers(args)
        self.assertEqual(args.ai_race, 'Terran')
        self.assertIsNone(cli.parser().parse_args(base + ['--opponent', 'computer']).ai_race)
        with self.assertRaises(ValueError):
            cli.validate_controllers(cli.parser().parse_args(base + ['--opponent', 'selfplay', '--ai-race', 'Terran']))


if __name__ == '__main__':
    unittest.main()
