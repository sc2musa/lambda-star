"""Default computer selection and game dispatch; no game launches."""
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from agents.v3.contracts import RUNTIME, bundle_identity
from agents.v3.matches import real_job, selfplay_rows, validate_config
from agents.v3.storage import write
from sc2_zvz.cli import parser
from sc2_zvz.computer_opponent import make_computer


class OpponentTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.base = Path(temporary.name).resolve()
        self.map = self.base / 'map.SC2Map'
        self.map.write_bytes(b'Synthetic map for configuration tests only')

    def config(self, **extra):
        return validate_config({'map_path': str(self.map), 'sc2path': str(self.base),
                                'seeds': [1234567], **extra})

    def test_only_difficulty_is_selected_by_default(self):
        from sc2.data import AIBuild, Difficulty
        for difficulty in ('Easy', 'Hard'):
            opponent = self.config(difficulty=difficulty)['opponent']
            self.assertIsNone(opponent['ai_build'])
            self.assertEqual(opponent['id'], 'builtin_zerg_' + difficulty.lower())
            computer = make_computer(difficulty)
            self.assertEqual(computer.difficulty, Difficulty[difficulty])
            self.assertEqual(computer.ai_build, AIBuild.RandomBuild)
        args = parser().parse_args(['match', '--map', str(self.map), '--sc2path', str(self.base),
                                    '--output-dir', str(self.base / 'game')])
        self.assertIsNone(args.ai_build)
        self.assertEqual(make_computer('Easy', 'Rush').ai_build, AIBuild.Rush)

    def test_current_workflow_rejects_a_pinned_build_and_invalid_difficulty(self):
        with self.assertRaisesRegex(ValueError, 'Match config'):
            self.config(ai_build='Rush')
        with self.assertRaisesRegex(ValueError, 'difficulty'):
            self.config(difficulty='Invented')

    def fake_game(self, directory, controllers, status='normal', results=None, errors=()):
        directory.mkdir()
        write(directory / 'supervisor.json', {'synthetic_only': True})
        write(directory / 'manifest.json', {
            'status': status, 'accepted_for_smoke': status == 'normal', 'errors': list(errors),
            'observed_engine_results': results or {}, 'controllers': controllers})
        return {'status': status}

    def test_dispatch_preserves_difficulty_and_unspecified_build(self):
        config = self.config(difficulty='Hard')
        policy = RUNTIME / 'policies/zergling-rush'
        directory = self.base / 'game'
        row = {'match_id': 'synthetic', 'version_id': 'zergling-rush', 'seed': 1234567}
        identity = bundle_identity(policy)
        job = {'config': config, 'directory': str(directory), 'round_dir': str(RUNTIME), 'row': row,
               'versions': {'zergling-rush': {'path': 'policies/zergling-rush', 'identity': identity}}}
        def supervise(args):
            self.assertEqual(args.difficulty, 'Hard')
            self.assertIsNone(args.ai_build)
            self.assertFalse(args.pressure_audit)
            return self.fake_game(directory, {'1': identity}, results={'1': 'Defeat', '2': 'Victory'})
        with patch('sc2_zvz.cli.supervise', side_effect=supervise):
            result = real_job(job)
        self.assertEqual(result['classification'], 'normal')
        self.assertEqual(result['engine_outcome_by_player'], {'1': 'Defeat', '2': 'Victory'})

    def test_a_crashed_game_is_invalid_with_its_error(self):
        config = self.config(difficulty='Hard')
        policy = RUNTIME / 'policies/zergling-rush'
        directory = self.base / 'game'
        identity = bundle_identity(policy)
        job = {'config': config, 'directory': str(directory), 'round_dir': str(RUNTIME),
               'row': {'match_id': 'synthetic', 'version_id': 'zergling-rush', 'seed': 1234567},
               'versions': {'zergling-rush': {'path': 'policies/zergling-rush', 'identity': identity}}}
        with patch('sc2_zvz.cli.supervise', side_effect=lambda args: self.fake_game(
                directory, {'1': identity}, status='exception', errors=['Traceback ...\nKeyError: 3'])):
            result = real_job(job)
        self.assertEqual((result['classification'], result['engine_outcome_by_player']), ('invalid', None))
        self.assertIn('KeyError: 3', result['error'])

    def test_selfplay_seeds_are_optional_bounded_and_distinct(self):
        self.assertEqual(self.config()['selfplay_seeds'], [])
        self.assertEqual(self.config(selfplay_seeds=[7, 8])['selfplay_seeds'], [7, 8])
        for bad in ([1234567], [7, 7], list(range(1, 10)), ['7'], 7):
            with self.subTest(bad=bad), self.assertRaisesRegex(ValueError, 'selfplay_seeds'):
                self.config(selfplay_seeds=bad)
        rows = selfplay_rows([7], 'candidate-2', 'parent')
        self.assertEqual([r['players'] for r in rows], [{'1': 'candidate-2', '2': 'parent'},
                                                        {'1': 'parent', '2': 'candidate-2'}])
        self.assertEqual([r['candidate_slot'] for r in rows], ['1', '2'])

    def test_selfplay_dispatch_runs_both_policies(self):
        config = self.config(difficulty='Hard', game_version='5.0.16', wall_timeout_seconds=3600)
        identity = bundle_identity(RUNTIME / 'policies/zergling-rush')
        versions = {v: {'version_id': v, 'controller': 'policy', 'path': 'policies/zergling-rush', 'identity': identity}
                    for v in ('candidate-2', 'parent')}
        for status in ('normal', 'game_time_limit'):
            directory = self.base / status
            row = selfplay_rows([7], 'candidate-2', 'parent')[1]
            job = {'config': config, 'directory': str(directory), 'round_dir': str(RUNTIME), 'row': row,
                   'versions': versions}
            def supervise(args):
                self.assertEqual((args.opponent, args.host_controller, args.guest_controller), ('selfplay', 'policy', 'policy'))
                self.assertEqual((args.game_version, args.wall_timeout), ('5.0.16', 3600))
                return self.fake_game(directory, {'1': identity, '2': identity}, status=status,
                                      results={'1': 'Defeat', '2': 'Victory'} if status == 'normal' else {})
            with patch('sc2_zvz.cli.supervise', side_effect=supervise):
                result = real_job(job)
            self.assertEqual(result['classification'], status)
            self.assertEqual(result['engine_outcome_by_player'],
                             {'1': 'Defeat', '2': 'Victory'} if status == 'normal' else None)

if __name__ == '__main__':
    unittest.main()
