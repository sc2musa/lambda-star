"""Synthetic workflow checks, not gameplay or model-quality evaluations."""
from copy import deepcopy
import json
from pathlib import Path
import shutil
import tempfile
import unittest
from unittest.mock import patch

from agents.v3 import pipeline
from agents.v3.army_activity import ArmyActivity
from agents.v3.contracts import review_issue_context, review_route
from agents.v3.evaluation import evaluate_comparison
from agents.v3.storage import read, sha, write
from agents.v3.tests.fixtures import ModelFixture, drive, issue, make_batch, review, source_input
from agents.v3.validation import after_validation, package_validation, validation_config


class ValidationTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.base = Path(self.temp.name)

    def batch(self, rd=None, suffix=''):
        if rd is None:
            rd = pipeline.init_round(source_input(self.base / 'source'), self.base / 'round')
            drive(rd, ModelFixture())
        admission = read(rd / 'ADMISSION.json')
        old = make_batch(rd, self.base / ('comparison' + suffix))
        output = self.base / ('validation' + suffix)
        output.mkdir()
        config = {'seeds': [11, 12], 'difficulty': 'Easy', 'game_version': '5.0.16', 'game_step': 8,
                  'wall_timeout_seconds': 3600, 'game_time_limit_seconds': 1200}
        games = []
        for seed in config['seeds']:
            folder = output / ('seed-' + str(seed))
            folder.mkdir()
            shutil.copyfile(old / ('matches/fixture-' + admission['candidate_id']) / 'policy-player-1.jsonl.gz',
                            folder / 'policy-player-1.jsonl.gz')
            shutil.copytree(rd / 'admitted', folder / 'policies/player_1')
            (folder / 'match.SC2Replay').write_bytes(b'Synthetic replay placeholder; never executed')
            terminal = seed == 11
            outcome = {'1': 'Victory', '2': 'Defeat'} if terminal else {}
            replay = {'verified': True, 'sha256': sha(folder / 'match.SC2Replay'), 'outcome_compared': terminal,
                      'players': [{'player_id': 1, 'result': 'Victory' if terminal else 'Tie'},
                                  {'player_id': 2, 'result': 'Defeat' if terminal else 'Tie'}]}
            manifest = {'status': 'normal' if terminal else 'game_time_limit', 'errors': [],
                        'config': {'seed': seed, 'difficulty': 'Easy', 'opponent': 'computer', 'ai_build': None,
                                   'game_version': '5.0.16', 'game_step': 8, 'game_time_limit': 1200, 'wall_timeout': 3600},
                        'map': {'sha256': 'synthetic-map'}, 'observed_engine_results': outcome,
                        'replay_verification': replay,
                        'controllers': {'1': {**admission['identity'], 'snapshot': 'policies/player_1'}}}
            write(folder / 'manifest.json', manifest)
            write(folder / 'supervisor.json', {'timed_out': False, 'interrupted': False})
            games.append({'seed': seed, 'directory': str(folder), 'status': manifest['status'],
                          'manifest_sha256': sha(folder / 'manifest.json'), 'engine_outcome': outcome})
        receipt = {'completed': True, 'config': config, 'map_sha256': 'synthetic-map',
                   'candidate_identity': admission['identity'], 'admission_sha256': sha(rd / 'ADMISSION.json'),
                   'games': games}
        write(output / 'run.json', receipt)
        return rd, output

    def test_validation_reaches_postmortem_plan_code_and_review_without_selection(self):
        rd, output = self.batch()
        focus = 'Verify the observed quiet-route retreats and the separately labeled synthetic morph-damage hypothesis.'
        child = after_validation(rd, output, self.base / 'next', 'two-hatchery-rush-2', focus=focus)
        request = read(child / 'shared_input/request.json')
        self.assertEqual(request['additional_focus'], focus)
        self.assertIn('Evaluate the full SC2 strategy', request['focus'])
        self.assertIn(focus, request['focus'])
        feedback = read(child / 'shared_input/feedback.json')
        self.assertEqual([r['classification'] for r in feedback['matches']], ['normal', 'game_time_limit'])
        self.assertIsNone(feedback['matches'][1]['engine_outcome_by_player'])
        self.assertEqual(read(child / 'STATE.json')['next_role'], 'critic_agent')
        fixture = ModelFixture()
        self.assertEqual(drive(child, fixture)['status'], 'READY_FOR_MATCHES')
        self.assertEqual(fixture.calls[0][0:2], ('critic_agent', 'postmortem'))
        self.assertEqual([c[0] for c in fixture.calls], ['critic_agent', 'planner_agent', 'coding_agent', 'critic_agent'])
        for _, _, directory in fixture.calls:
            self.assertEqual(read(directory / 'input/request.json'), request)
        self.assertFalse((rd / 'SELECTION.json').exists())
        with self.assertRaisesRegex(ValueError, 'Diagnostic validation'):
            evaluate_comparison(feedback['matches'], 'zergling-rush', 'two-hatchery-rush')

    def test_all_seeds_required_and_changed_game_retained_as_invalid(self):
        rd, output = self.batch()
        run = read(output / 'run.json')
        missing = deepcopy(run)
        missing['games'].pop()
        write(output / 'run.json', missing, replace=True)
        with self.assertRaisesRegex(ValueError, 'Missing or duplicate'):
            package_validation(output, self.base / 'bad', run['candidate_identity'], run['admission_sha256'], 'two-hatchery-rush')
        write(output / 'run.json', run, replace=True)
        (output / 'seed-11/match.SC2Replay').write_bytes(b'changed')
        rows = package_validation(output, self.base / 'package', run['candidate_identity'], run['admission_sha256'], 'two-hatchery-rush')
        self.assertEqual([r['classification'] for r in rows], ['invalid', 'game_time_limit'])
        self.assertIn('replay', rows[0]['error'])
        self.assertIsNone(rows[0]['engine_outcome_by_player'])

    def test_preceding_postmortem_survives_next_validation_iteration(self):
        rd, output = self.batch()
        child = after_validation(rd, output, self.base / 'next', 'two-hatchery-rush-2')
        self.assertEqual(drive(child, ModelFixture())['status'], 'READY_FOR_MATCHES')
        state = read(child / 'STATE.json')
        report = read(child / 'calls' / state['postmortem'] / 'output/postmortem.json')
        _, second_output = self.batch(child, '-second')
        grandchild = after_validation(child, second_output, self.base / 'third', 'two-hatchery-rush-3')
        history = read(grandchild / 'shared_input/previous_attempts.json')
        self.assertEqual(history[-1]['preceding_postmortem'], report)
        self.assertEqual(history[-1]['call_count'], len(state['calls']))
        fixture = ModelFixture()
        self.assertEqual(drive(grandchild, fixture)['status'], 'READY_FOR_MATCHES')
        for _, _, directory in fixture.calls:
            self.assertEqual(read(directory / 'input/previous_attempts.json')[-1]['preceding_postmortem'], report)

    def test_history_labels_do_not_become_registered_issue_closures(self):
        inputs = self.base / 'issue-input'
        inputs.mkdir()
        write(inputs / 'previous_attempts.json', [{'review': review(resolved=['closed-bug'])}])
        previous = review(issues=[issue('active-bug')], verdict='revise')
        write(inputs / 'prior_review/review.json', previous)
        write(inputs / 'postmortem/postmortem.json', {
            'prior_issue_resolution': [{'id': 'closed-bug'}, {'id': 'historical-note'}]})
        context = review_issue_context(inputs)
        self.assertEqual(context['allowed_resolution_ids'], ['active-bug', 'closed-bug'])
        self.assertEqual([x['id'] for x in context['unregistered_history_labels']], ['historical-note'])
        with self.assertRaisesRegex(ValueError, 'Unknown resolved issue'):
            review_route(review(resolved=['active-bug', 'historical-note']), previous,
                         historical_resolved=['closed-bug'])

    def test_config_keeps_default_opponent_and_explicit_host_time(self):
        fake = {'opponent': {'difficulty': 'Easy', 'ai_build': None}, 'workers': 4, 'wall_timeout_seconds': 900,
                'job_timeout_seconds': 1080}
        raw = {'map_path': 'map', 'sc2path': 'sc2', 'seeds': [7], 'wall_timeout_seconds': 5400, 'workers': 1}
        with patch('agents.v3.validation.validate_config', return_value=fake):
            actual = validation_config(raw)
        self.assertEqual(actual['wall_timeout_seconds'], 5400)
        self.assertEqual(actual['workers'], 1)
        self.assertIsNone(actual['opponent']['ai_build'])


class ArmyActivityTests(unittest.TestCase):
    def result(self, time, x, role='reinforcement'):
        return ({'map': {'start': {'x': 0, 'y': 0}, 'enemy_starts': [{'x': 100, 'y': 0}]},
                'game_seconds': time, 'game_loop': int(time * 22.4), 'minerals': 0, 'vespene': 0,
                'own_units': [{'tag': tag, 'unit_type': 110, 'x': x, 'y': 0, 'health': 100,
                               'health_max': 100, 'orders': [{'ability': 23, 'target': {'x': 100, 'y': 0}}]}
                              for tag in range(1, 13)]},
                {'mode': 'advance', 'reason': 'test', 'roles': {str(tag): role for tag in range(1, 13)}})

    def test_orders_do_not_count_as_crossing_and_wait_ends_on_role_change(self):
        activity = ArmyActivity()
        activity.observe(*self.result(0, 10), 1)
        activity.observe(*self.result(65, 11), 100)
        self.assertIsNone(activity.summary()['first_twelve_army_in_enemy_half_seconds'])
        self.assertEqual(activity.summary()['longest_observed_reinforcement_role']['seconds'], 65)
        activity.observe(*self.result(75, 60, role='main'), 120)
        self.assertEqual(activity.summary()['first_twelve_army_in_enemy_half_seconds'], 75)
        self.assertEqual(activity.waiting, {})
        self.assertEqual(activity.samples[-1]['trace_line'], 120)
        self.assertEqual(activity.summary()['longest_observed_reinforcement_role']['seconds'], 65)


if __name__ == '__main__':
    unittest.main()
