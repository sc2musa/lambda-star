"""Current strategy context reaches every role without rewriting historical evidence."""
from pathlib import Path
import tempfile
import tomllib
import unittest

from agents.v3 import pipeline
from agents.v3.evaluation import METRIC_DEFINITIONS
from agents.v3.storage import inventory, read, write
from agents.v3.tests.fixtures import ModelFixture, drive, issue, review, source_input


class RoleContextTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.base = Path(temporary.name)
        self.source = source_input(self.base / 'source')
        # A previous fixed-build result and incomplete old metric catalog must
        # not silently become the configuration/catalog for this experiment.
        write(self.source / 'feedback.json', {
            'synthetic_only': True, 'opponent': {'difficulty': 'Easy', 'ai_build': 'Rush'},
            'metric_definitions': {'ready_zerglings_at_300': 'Historical catalog'},
        }, replace=True)

    def test_current_context_and_shared_instructions_reach_all_roles_and_replans(self):
        map_path = self.base / 'synthetic.SC2Map'
        map_path.write_bytes(b'Synthetic configuration fixture, not a real map')
        rd = pipeline.init_round(self.source, self.base / 'round', match_config={
            'map_path': str(map_path), 'sc2path': str(self.base), 'seeds': [587654321],
            'difficulty': 'Medium', 'game_version': '5.0.16',
        })
        original = inventory(self.source)
        fixture = ModelFixture([review([issue('design', 'planner_agent', 'plan')]),
                                review(resolved=['design'])])
        contexts = []
        common = tomllib.loads((pipeline.HERE / 'roles/common.toml').read_text(encoding='utf-8'))

        def transport(directory, meta, profile):
            self.assertTrue(profile['developer_instructions'].startswith(common['developer_instructions']))
            self.assertIn(f'Call time limit: {meta["timeout_seconds"]} seconds',
                          (directory / 'TASK.md').read_text(encoding='utf-8'))
            context = read(directory / 'input/strategy_context.json')
            contexts.append(context)
            self.assertEqual(context['next_match']['opponent']['difficulty'], 'Medium')
            self.assertIsNone(context['next_match']['opponent']['ai_build'])
            self.assertEqual(context['next_match']['game_version'], '5.0.16')
            self.assertEqual(context['metric_definitions'], METRIC_DEFINITIONS)
            self.assertNotIn('execution_limits', context)
            self.assertEqual(context['policy_execution']['resource_limits'], 'none')
            self.assertEqual(context['editing_parent_id'], 'zergling-rush')
            self.assertEqual(context['candidate_id'], 'two-hatchery-rush')
            self.assertEqual(read(directory / 'input/feedback.json'), read(self.source / 'feedback.json'))
            self.assertIn('strategy_context.json', read(directory / 'INPUT.json')['input_sha256'])
            self.assertNotIn('587654321', str(context))
            self.assertNotIn(str(self.base), str(context))
            return fixture(directory, meta, profile)

        self.assertEqual(drive(rd, transport)['status'], 'READY_FOR_MATCHES')
        self.assertEqual(len(contexts), 6)
        shared = [{k: v for k, v in context.items() if k != 'review_issue_context'} for context in contexts]
        self.assertTrue(all(context == shared[0] for context in shared))
        self.assertEqual([c['review_issue_context']['allowed_resolution_ids'] for c in contexts],
                         [[], [], [], ['design'], ['design'], ['design']])
        self.assertEqual([c['review_issue_context']['prior_open_issue_ids'] for c in contexts],
                         [[], [], [], ['design'], ['design'], ['design']])
        self.assertEqual(original, inventory(self.source))
        self.assertEqual(original, inventory(rd / 'shared_input'))

    def test_unscheduled_round_does_not_invent_a_next_opponent_from_history(self):
        rd = pipeline.init_round(self.source, self.base / 'round')
        state = pipeline.run_round(rd, transport=ModelFixture())
        context = read(rd / 'calls' / state['active'] / 'input/strategy_context.json')
        self.assertEqual(context['next_match'], {'scheduled': False, 'opponent': None})
        self.assertEqual(context['match_policy']['difficulty'], 'not scheduled in this round')
        self.assertEqual(context['match_policy']['build_selection'], 'game_default')
        self.assertEqual(context['metric_definitions'], METRIC_DEFINITIONS)

    def test_study_rounds_name_the_scheduled_opponent_without_scheduling_games(self):
        from agents.v3.matches import validate_config
        map_path = self.base / 'AcropolisLE.SC2Map'
        map_path.write_bytes(b'Synthetic configuration fixture, not a real map')
        config = validate_config({'map_path': str(map_path), 'sc2path': str(self.base), 'seeds': [700400001],
                                  'difficulty': 'Harder', 'game_time_limit_seconds': 2400,
                                  'result_cache_dir': str(self.base / 'cache')})
        context = pipeline.match_context(config)
        self.assertNotIn('700400001', str(context))
        self.assertNotIn(str(self.base), str(context))
        rd = pipeline.init_round(self.source, self.base / 'round', match_context=context)
        meta = read(rd / 'ROUND.json')
        self.assertIsNone(meta['match_config'])  # run_workflow must not start games for a study round
        self.assertEqual(pipeline.inherited_match_context(meta), context)
        state = pipeline.run_round(rd, transport=ModelFixture())
        strategy = read(rd / 'calls' / state['active'] / 'input/strategy_context.json')
        self.assertEqual(strategy['next_match'], {'scheduled': True, **context})
        self.assertEqual(strategy['match_policy']['difficulty'], 'Harder')
        self.assertEqual(strategy['next_match']['game_time_limit_seconds'], 2400)
        with self.assertRaisesRegex(ValueError, 'match_context'):
            pipeline.init_round(self.source, self.base / 'bad', match_context={'opponent': 'Harder'})

    def test_generated_context_is_immutable_during_model_call(self):
        def tamper(role, task, directory, fixture):
            context = read(directory / 'input/strategy_context.json')
            context['match_policy']['build_selection'] = 'Rush'
            write(directory / 'input/strategy_context.json', context, replace=True)

        rd = pipeline.init_round(self.source, self.base / 'round')
        state = pipeline.run_round(rd, transport=ModelFixture(customize=tamper))
        self.assertEqual(state['status'], 'CALL_FAILED')
        call = read(rd / 'calls' / state['active'] / 'CALL.json')
        self.assertIn('Input modified during role', call['errors'])
        self.assertFalse((rd / 'ADMISSION.json').exists())
