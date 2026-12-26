"""Per-seed computer difficulties (Scratch I, evolution from the zergling rush on mixed levels); no game launches."""
import gzip
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from agents.v3 import result_cache
from agents.v3.contracts import RUNTIME, bundle_identity
from agents.v3.matches import real_job, validate_config
from agents.v3.pipeline import difficulty_text, match_context
from agents.v3.races import difficulty_counts, difficulty_for, label, opponent_for, per_seed
from agents.v3.storage import write

LEVELS = ['Medium', 'Harder', 'CheatInsane']


class SeedDifficultyTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.base = Path(temporary.name).resolve()
        self.map = self.base / 'map.SC2Map'
        self.map.write_bytes(b'Synthetic map for configuration tests only')

    def config(self, **extra):
        return validate_config({'map_path': str(self.map), 'sc2path': str(self.base), 'seeds': [11, 12, 13],
                                'difficulty': 'CheatInsane', **extra})

    def test_seed_difficulties_are_optional_and_checked(self):
        self.assertNotIn('seed_difficulties', self.config())
        self.assertEqual(self.config(seed_difficulties=LEVELS)['seed_difficulties'], LEVELS)
        for bad in (LEVELS[:2], ['Medium', 'Harder', 'Impossible'], 'Medium', LEVELS + ['Easy']):
            with self.subTest(bad=bad), self.assertRaisesRegex(ValueError, 'seed_difficulties'):
                self.config(seed_difficulties=bad)

    def test_difficulty_per_seed_and_plain_config_unchanged(self):
        mixed, plain = self.config(seed_difficulties=LEVELS), self.config()
        self.assertEqual([difficulty_for(mixed, s) for s in (11, 12, 13)], LEVELS)
        self.assertEqual([difficulty_for(plain, s) for s in (11, 12, 13)], ['CheatInsane'] * 3)
        self.assertEqual(opponent_for(mixed, 13), plain['opponent'])
        self.assertEqual(opponent_for(mixed, 11)['id'], 'builtin_zerg_medium')
        self.assertEqual(label(mixed, 12), 'computer Harder')
        self.assertEqual(label(plain, 12), 'computer CheatInsane')
        self.assertTrue(per_seed(mixed))
        self.assertFalse(per_seed(plain))
        both = self.config(seed_difficulties=LEVELS, seed_races=['Terran', 'Zerg', 'Protoss'])
        self.assertEqual(opponent_for(both, 11)['id'], 'builtin_terran_medium')
        self.assertEqual(label(both, 13), 'computer Protoss CheatInsane')
        self.assertEqual(difficulty_counts(self.config(seed_difficulties=['Harder', 'Medium', 'Harder'])),
                         {'Medium': 1, 'Harder': 2})

    def job(self, config, row):
        policy = RUNTIME / 'policies/zergling-rush'
        identity = bundle_identity(policy)
        directory = self.base / ('game-' + str(row['seed']))
        return identity, directory, {'config': config, 'directory': str(directory), 'round_dir': str(RUNTIME),
                                     'row': row, 'versions': {'zergling-rush': {'path': 'policies/zergling-rush',
                                                                                'identity': identity}}}

    def test_dispatch_uses_the_seed_difficulty(self):
        config = self.config(seed_difficulties=LEVELS)
        for seed, level in zip((11, 12, 13), LEVELS):
            row = {'match_id': f'm{seed}', 'version_id': 'zergling-rush', 'seed': seed, 'difficulty': level}
            identity, directory, job = self.job(config, row)

            def supervise(args, directory=directory, identity=identity, level=level):
                self.assertEqual(args.difficulty, level)
                self.assertIsNone(args.ai_race)
                directory.mkdir()
                write(directory / 'supervisor.json', {'synthetic_only': True})
                write(directory / 'manifest.json', {'status': 'normal', 'accepted_for_smoke': True, 'errors': [],
                      'observed_engine_results': {'1': 'Victory', '2': 'Defeat'}, 'controllers': {'1': identity}})
            with self.subTest(seed=seed), patch('sc2_zvz.cli.supervise', side_effect=supervise):
                self.assertEqual(real_job(job)['classification'], 'normal')

    def test_dispatch_rejects_a_row_whose_difficulty_differs(self):
        config = self.config(seed_difficulties=LEVELS)
        for row in ({'match_id': 'm', 'version_id': 'zergling-rush', 'seed': 12, 'difficulty': 'Medium'},
                    {'match_id': 'm', 'version_id': 'zergling-rush', 'seed': 12}):
            _, _, job = self.job(config, row)
            with self.subTest(row=row), patch('sc2_zvz.cli.supervise') as supervise, \
                    self.assertRaisesRegex(ValueError, 'difficult'):
                real_job(job)
            supervise.assert_not_called()

    def test_cache_key_names_the_difficulty_and_plain_keys_are_unchanged(self):
        runtime = result_cache.runtime_sources()
        identity = {'code_sha256': 'c' * 64, 'root_sha256': 'r' * 64, 'bundle_sha256': 'b' * 64}
        mixed, plain = self.config(seed_difficulties=LEVELS), self.config()
        self.assertEqual(result_cache.key_fields(mixed, identity, 13, runtime),
                         result_cache.key_fields(plain, identity, 13, runtime))
        medium = result_cache.key_fields(mixed, identity, 11, runtime)
        self.assertEqual(medium['opponent']['difficulty'], 'Medium')
        self.assertEqual(medium, result_cache.key_fields(self.config(difficulty='Medium'), identity, 11, runtime))
        folder = self.base / 'old/matches/00'
        folder.mkdir(parents=True)
        with gzip.open(folder / 'policy-player-1.jsonl.gz', 'wt', encoding='utf-8') as stream:
            stream.write('{"event":"policy_tick"}\n')
        row = {'match_id': '00', 'version_id': 'p', 'seed': 11, 'classification': 'normal',
               'engine_outcome_by_player': {'1': 'Victory', '2': 'Defeat'}, 'worker_status': 'normal'}
        cache = self.base / 'cache'
        for played, found in (('CheatInsane', False), ('Medium', True)):
            write(folder / 'manifest.json', {
                'status': 'normal', 'accepted_for_smoke': True, 'observed_engine_results': row['engine_outcome_by_player'],
                'source_sha256': runtime, 'controllers': {'1': {**identity, 'trace_level': 'full'}},
                'config': {'seed': 11, 'opponent': 'computer', 'difficulty': played, 'ai_build': None}}, replace=True)
            result_cache.store(cache, medium, row, folder)
            with self.subTest(played=played):
                self.assertEqual(result_cache.lookup(cache, medium, identity, runtime) is not None, found)

    def test_roles_see_the_level_mix_but_not_the_seeds(self):
        context = match_context({**self.config(seed_difficulties=LEVELS, game_version='5.0.16'), 'game_step': 8})
        self.assertEqual(context['opponent_difficulties'], {'Medium': 1, 'Harder': 1, 'CheatInsane': 1})
        self.assertNotIn('seeds', context)
        self.assertNotEqual(context['opponent']['difficulty'], 'CheatInsane')
        self.assertIn('Medium 1, Harder 1, CheatInsane 1', difficulty_text(context))
        plain = match_context({**self.config(game_version='5.0.16'), 'game_step': 8})
        self.assertNotIn('opponent_difficulties', plain)
        self.assertEqual(difficulty_text(plain), 'CheatInsane')
        self.assertEqual(difficulty_text(None), 'not scheduled in this round')

    def test_validation_game_uses_the_seed_difficulty(self):
        from agents.v3.validation import _game
        config = {**self.config(seed_difficulties=LEVELS), 'game_step': 8, 'wall_timeout_seconds': 3600,
                  'difficulty': 'CheatInsane'}
        policy = RUNTIME / 'policies/zergling-rush'
        seen = {}

        def supervise(args):
            seen[args.seed] = args.difficulty
            raise RuntimeError('stop before a game')
        with patch('sc2_zvz.cli.supervise', side_effect=supervise):
            for seed in (11, 12, 13):
                _game(None, self.base, config, seed, bundle_identity(policy), policy_dir=policy)
        self.assertEqual(seen, dict(zip((11, 12, 13), LEVELS)))


if __name__ == '__main__':
    unittest.main()
