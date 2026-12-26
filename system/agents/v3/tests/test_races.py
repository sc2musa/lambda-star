"""Per-seed computer races (the cross-race stage, cross-race evolution); no game launches."""
import gzip
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from agents.v3 import result_cache
from agents.v3.contracts import RUNTIME, bundle_identity
from agents.v3.matches import real_job, validate_config
from agents.v3.pipeline import match_context, opponent_race_text
from agents.v3.races import label, opponent_for, race_counts, race_for, races_named
from agents.v3.replay_digest import NOT_ARMY, STRUCTURES, TOWNHALLS, WARPED_UNITS, normalize, value
from agents.v3.storage import write


class SeedRaceTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.base = Path(temporary.name).resolve()
        self.map = self.base / 'map.SC2Map'
        self.map.write_bytes(b'Synthetic map for configuration tests only')

    def config(self, **extra):
        return validate_config({'map_path': str(self.map), 'sc2path': str(self.base), 'seeds': [11, 12, 13],
                                'difficulty': 'CheatInsane', **extra})

    def test_seed_races_are_optional_and_checked(self):
        self.assertNotIn('seed_races', self.config())
        config = self.config(seed_races=['Terran', 'Protoss', 'Zerg'])
        self.assertEqual(config['seed_races'], ['Terran', 'Protoss', 'Zerg'])
        for bad in (['Terran', 'Protoss'], ['Terran', 'Protoss', 'Random'], 'Terran', ['Terran'] * 4):
            with self.subTest(bad=bad), self.assertRaisesRegex(ValueError, 'seed_races'):
                self.config(seed_races=bad)

    def test_race_per_seed_and_zerg_unchanged(self):
        config = self.config(seed_races=['Terran', 'Protoss', 'Zerg'])
        plain = self.config()
        self.assertEqual([race_for(config, s) for s in (11, 12, 13)], ['Terran', 'Protoss', None])
        self.assertEqual(opponent_for(config, 13), plain['opponent'])
        self.assertEqual(opponent_for(config, 11)['id'], 'builtin_terran_cheatinsane')
        self.assertEqual(label(config, 11), 'computer Terran CheatInsane')
        self.assertEqual(label(plain, 11), 'computer CheatInsane')
        self.assertEqual(race_counts(config), {'Terran': 1, 'Protoss': 1, 'Zerg': 1})
        self.assertTrue(races_named(config))
        self.assertFalse(races_named(plain))
        self.assertIsNone(race_for(plain, 11))
        self.assertEqual(race_for({'ai_race': 'Protoss', 'seeds': [1]}, 1), 'Protoss')

    def job(self, config, row):
        policy = RUNTIME / 'policies/zergling-rush'
        identity = bundle_identity(policy)
        directory = self.base / ('game-' + str(row['seed']))
        return identity, directory, {'config': config, 'directory': str(directory), 'round_dir': str(RUNTIME),
                                     'row': row, 'versions': {'zergling-rush': {'path': 'policies/zergling-rush',
                                                                                'identity': identity}}}

    def test_dispatch_passes_the_seed_race_only_for_terran_and_protoss(self):
        config = self.config(seed_races=['Terran', 'Protoss', 'Zerg'])
        for seed, race in ((11, 'Terran'), (13, None)):
            row = {'match_id': f'm{seed}', 'version_id': 'zergling-rush', 'seed': seed,
                   **({'ai_race': race} if race else {})}
            identity, directory, job = self.job(config, row)

            def supervise(args, directory=directory, identity=identity, race=race):
                self.assertEqual(args.ai_race, race)
                self.assertEqual(args.difficulty, 'CheatInsane')
                directory.mkdir()
                write(directory / 'supervisor.json', {'synthetic_only': True})
                write(directory / 'manifest.json', {'status': 'normal', 'accepted_for_smoke': True, 'errors': [],
                      'observed_engine_results': {'1': 'Victory', '2': 'Defeat'}, 'controllers': {'1': identity}})
            with self.subTest(seed=seed), patch('sc2_zvz.cli.supervise', side_effect=supervise):
                self.assertEqual(real_job(job)['classification'], 'normal')

    def test_dispatch_rejects_a_row_whose_race_differs_from_the_config(self):
        config = self.config(seed_races=['Terran', 'Protoss', 'Zerg'])
        _, _, job = self.job(config, {'match_id': 'm', 'version_id': 'zergling-rush', 'seed': 12, 'ai_race': 'Terran'})
        with patch('sc2_zvz.cli.supervise') as supervise, self.assertRaisesRegex(ValueError, 'race'):
            real_job(job)
        supervise.assert_not_called()

    def test_cache_key_names_the_race_and_zerg_keys_match_earlier_studies(self):
        runtime = result_cache.runtime_sources()
        identity = {'code_sha256': 'c' * 64, 'root_sha256': 'r' * 64, 'bundle_sha256': 'b' * 64}
        mixed = self.config(seed_races=['Terran', 'Protoss', 'Zerg'])
        plain = self.config()
        self.assertEqual(result_cache.key_fields(mixed, identity, 13, runtime),
                         result_cache.key_fields(plain, identity, 13, runtime))
        terran = result_cache.key_fields(mixed, identity, 11, runtime)
        self.assertEqual(terran['opponent']['race'], 'Terran')
        self.assertNotEqual(terran, result_cache.key_fields(plain, identity, 11, runtime))
        # A cached game is reused only if its manifest played that race.
        folder = self.base / 'old/matches/00'
        folder.mkdir(parents=True)
        with gzip.open(folder / 'policy-player-1.jsonl.gz', 'wt', encoding='utf-8') as stream:
            stream.write('{"event":"policy_tick"}\n')
        row = {'match_id': '00', 'version_id': 'p', 'seed': 11, 'classification': 'normal',
               'engine_outcome_by_player': {'1': 'Victory', '2': 'Defeat'}, 'worker_status': 'normal'}
        cache = self.base / 'cache'
        for played, found in (('Protoss', False), ('Terran', True)):
            write(folder / 'manifest.json', {
                'status': 'normal', 'accepted_for_smoke': True, 'observed_engine_results': row['engine_outcome_by_player'],
                'source_sha256': runtime, 'controllers': {'1': {**identity, 'trace_level': 'full'}},
                'config': {'seed': 11, 'opponent': 'computer', 'difficulty': 'CheatInsane', 'ai_build': None,
                           'ai_race': played}}, replace=True)
            result_cache.store(cache, terran, row, folder)
            with self.subTest(played=played):
                self.assertEqual(result_cache.lookup(cache, terran, identity, runtime) is not None, found)

    def test_roles_see_the_races_but_not_the_seeds(self):
        mixed = self.config(seed_races=['Terran', 'Protoss', 'Zerg'], game_version='5.0.16')
        context = match_context({**mixed, 'game_step': 8})
        self.assertEqual(context['opponent_races'], {'Terran': 1, 'Protoss': 1, 'Zerg': 1})
        self.assertNotIn('seeds', context)
        self.assertIn('Terran 1', opponent_race_text(context))
        plain = match_context({**self.config(game_version='5.0.16'), 'game_step': 8})
        self.assertNotIn('opponent_races', plain)
        self.assertEqual(opponent_race_text(plain), 'Zerg')
        self.assertEqual(opponent_race_text(None), 'Zerg')

    def test_validation_game_uses_the_seed_race(self):
        from agents.v3.validation import _game
        config = {**self.config(seed_races=['Terran', 'Protoss', 'Zerg']), 'game_step': 8, 'wall_timeout_seconds': 3600,
                  'difficulty': 'CheatInsane'}
        policy = RUNTIME / 'policies/zergling-rush'
        seen = {}

        def supervise(args):
            seen[args.seed] = args.ai_race
            raise RuntimeError('stop before a game')
        with patch('sc2_zvz.cli.supervise', side_effect=supervise):
            for seed in (11, 12, 13):
                _game(None, self.base, config, seed, bundle_identity(policy), policy_dir=policy)
        self.assertEqual(seen, {11: 'Terran', 12: 'Protoss', 13: None})


class ReplayDigestRaceTests(unittest.TestCase):
    def test_terran_and_protoss_units_have_values_and_roles(self):
        self.assertEqual(value('Marine'), 50)
        self.assertEqual(value('Colossus'), 500)
        self.assertEqual(normalize('SiegeTankSieged'), 'SiegeTank')
        self.assertEqual(normalize('WidowMineBurrowed'), 'WidowMine')
        self.assertEqual(normalize('ObserverSiegeMode'), 'Observer')
        self.assertEqual(normalize('SupplyDepotLowered'), 'SupplyDepot')
        self.assertTrue({'SCV', 'Probe', 'Pylon', 'Bunker'} <= NOT_ARMY)
        self.assertTrue({'CommandCenter', 'OrbitalCommand', 'Nexus'} <= TOWNHALLS <= STRUCTURES)
        self.assertIn('Stalker', WARPED_UNITS)
        self.assertNotIn('Gateway', WARPED_UNITS)
        self.assertFalse(WARPED_UNITS & STRUCTURES)


if __name__ == '__main__':
    unittest.main()
