"""Game-specific coverage and learning handoffs, using explicitly synthetic models."""
from copy import deepcopy
from pathlib import Path
import tempfile
import unittest

from agents.v3 import pipeline
from agents.v3.contracts import validate_output
from agents.v3.storage import read, sha, write
from agents.v3.strategy_contracts import ANALYSIS_AREAS, STRATEGY_AREAS
from agents.v3.tests.fixtures import ModelFixture, drive, make_batch, source_input


class StrategyHandoffTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.base = Path(temporary.name)
        self.source = source_input(self.base / 'source')
        self.rd = pipeline.init_round(self.source, self.base / 'round')

    def postmatch(self):
        self.assertEqual(drive(self.rd, ModelFixture())['status'], 'READY_FOR_MATCHES')
        batch = make_batch(self.rd, self.base / 'matches')
        return pipeline.after_matches(self.rd, batch, self.base / 'next', 'hatchery-build-retry')

    def test_plan_must_cover_build_order_all_strategy_areas_and_all_game_phases(self):
        state = pipeline.run_round(self.rd, transport=ModelFixture())
        call = self.rd / 'calls' / state['active']
        path = call / 'output/plan.json'
        original = read(path)
        for area in (*STRATEGY_AREAS, 'build_order', 'phases'):
            with self.subTest(area=area):
                changed = deepcopy(original)
                changed['strategy'][area] = []
                write(path, changed, replace=True)
                with self.assertRaises(ValueError):
                    validate_output('planner_agent', 'plan', call / 'output', call / 'input')
        changed = deepcopy(original)
        changed['strategy']['phases'] = changed['strategy']['phases'][:-1]
        write(path, changed, replace=True)
        with self.assertRaisesRegex(ValueError, 'end game'):
            validate_output('planner_agent', 'plan', call / 'output', call / 'input')

    def test_priority_levels_lead_with_the_level_word_and_the_contract_says_so(self):
        # Stage I (2026-12-05): the solo call wrote descriptions without a level under the old wording
        # "expected_win_impact and confidence high|medium|low" and lost whole generations.
        import tomllib
        text = tomllib.loads((pipeline.HERE / 'roles/output_contracts.toml').read_text(encoding='utf-8'))
        self.assertIn('expected_win_impact\nand confidence each begin with the level word high, medium or low',
                      text['planner_agent'])
        state = pipeline.run_round(self.rd, transport=ModelFixture())
        call = self.rd / 'calls' / state['active']
        path = call / 'output/plan.json'
        original = read(path)
        for value, valid in (('high: decides 3 of 8 games', True), ('Medium (late games)', True),
                             ('Converts 2 of 8 early losses into wins.', False)):
            with self.subTest(value=value):
                changed = deepcopy(original)
                changed['priorities'][0]['expected_win_impact'] = value
                write(path, changed, replace=True)
                if valid:
                    validate_output('planner_agent', 'plan', call / 'output', call / 'input')
                else:
                    with self.assertRaisesRegex(ValueError, 'Invalid win impact'):
                        validate_output('planner_agent', 'plan', call / 'output', call / 'input')

    def test_critic_must_analyze_macro_micro_opponent_and_robustness(self):
        rd = self.postmatch()
        state = pipeline.run_round(rd, transport=ModelFixture())
        call = rd / 'calls' / state['active']
        original = read(call / 'output/postmortem.json')
        self.assertEqual(original['agent_name'], 'critic_agent')
        for area in ANALYSIS_AREAS:
            with self.subTest(area=area):
                changed = deepcopy(original)
                changed[area] = []
                write(call / 'output/postmortem.json', changed, replace=True)
                with self.assertRaisesRegex(ValueError, area):
                    validate_output('critic_agent', 'postmortem', call / 'output', call / 'input')

    def test_planner_cannot_drop_a_critic_recommendation(self):
        rd = self.postmatch()
        def omit(role, task, directory, fixture):
            if role == 'planner_agent':
                plan = read(directory / 'output/plan.json')
                plan['feedback_response'] = []
                write(directory / 'output/plan.json', plan, replace=True)
        fixture = ModelFixture(customize=omit)
        state = drive(rd, fixture)
        self.assertEqual(state['status'], 'CALL_FAILED')
        self.assertEqual([r[:2] for r in fixture.calls], [('critic_agent', 'postmortem'), ('planner_agent', 'plan')])
        self.assertIn('every Critic recommendation', ' '.join(read(rd / 'calls' / state['active'] / 'CALL.json')['errors']))

    def test_comparative_finding_may_cite_other_games_but_needs_its_own_trace(self):
        rd = self.postmatch()
        state = pipeline.run_round(rd, transport=ModelFixture())
        call = rd / 'calls' / state['active']
        report = read(call / 'output/postmortem.json')
        finding = report['findings'][0]
        foreign_ref = deepcopy(report['findings'][1]['evidence_refs'][0])
        finding['evidence_refs'].append(foreign_ref)
        write(call / 'output/postmortem.json', report, replace=True)
        validate_output('critic_agent', 'postmortem', call / 'output', call / 'input')
        finding['evidence_refs'] = [foreign_ref]
        write(call / 'output/postmortem.json', report, replace=True)
        with self.assertRaisesRegex(ValueError, 'own match'):
            validate_output('critic_agent', 'postmortem', call / 'output', call / 'input')

    def test_feedback_must_reference_real_changes_but_can_be_deferred_with_reason(self):
        rd = self.postmatch()
        fixture = ModelFixture()
        state = pipeline.run_round(rd, transport=fixture)
        pipeline.record_access(rd, state['active'], 'allow', 'Synthetic analysis reviewed')
        state = pipeline.run_round(rd, transport=fixture)
        call = rd / 'calls' / state['active']
        plan = read(call / 'output/plan.json')
        response = plan['feedback_response'][0]
        response['change_ids'] = ['nonexistent-change']
        write(call / 'output/plan.json', plan, replace=True)
        with self.assertRaisesRegex(ValueError, 'actual plan changes'):
            validate_output('planner_agent', 'plan', call / 'output', call / 'input')
        response.update(disposition='defer', change_ids=[], reason='Synthetic prerequisite requires a later experiment')
        write(call / 'output/plan.json', plan, replace=True)
        validate_output('planner_agent', 'plan', call / 'output', call / 'input')

    def test_coder_cannot_omit_the_mapping_for_a_planned_function(self):
        def omit(role, task, directory, fixture):
            if role == 'coding_agent':
                proposal = read(directory / 'output/proposal.json')
                proposal['implementation_map'] = []
                write(directory / 'output/proposal.json', proposal, replace=True)
        state = drive(self.rd, ModelFixture(customize=omit))
        self.assertEqual(state['status'], 'CALL_FAILED')
        self.assertIn('Every plan change', ' '.join(read(self.rd / 'calls' / state['active'] / 'CALL.json')['errors']))

    def test_installed_sdk_reference_is_frozen_and_delivered_to_coder(self):
        from importlib.metadata import version
        from agents.v3.contracts import RUNTIME
        fixture = ModelFixture()
        self.assertEqual(drive(self.rd, fixture)['status'], 'READY_FOR_MATCHES')
        path = fixture.calls[1][2] / 'input/python_sc2_reference.json'
        reference = read(path)
        self.assertEqual(reference['version'], version('burnysc2'))
        self.assertTrue(reference['symbols']['BotAI.find_placement']['async'])
        self.assertFalse(reference['symbols']['Unit.train']['async'])
        self.assertEqual(reference['intent_methods']['research'], 'Unit.research')
        self.assertEqual(reference['adapter_source_sha256'], sha(RUNTIME / 'sc2_zvz/policy_bot.py'))
        self.assertEqual(path.read_bytes(), (self.rd / 'python_sc2_reference.json').read_bytes())
        write(self.rd / 'python_sc2_reference.json', {}, replace=True)
        with self.assertRaisesRegex(ValueError, 'python-sc2 reference changed'):
            pipeline.verify_round(self.rd)

    def test_postmortem_has_its_own_call_budget_and_compared_plan(self):
        rd = self.postmatch()
        meta = read(rd / 'ROUND.json')
        self.assertEqual(meta['max_role_calls'], 10)
        state = read(rd / 'STATE.json')
        self.assertEqual((state['next_role'], state['next_task']), ('critic_agent', 'postmortem'))
        old = read(self.rd / 'STATE.json')
        self.assertEqual((rd / 'shared_input/evidence/compared_plan.json').read_bytes(),
                         (self.rd / 'calls' / old['planner'] / 'output/plan.json').read_bytes())
        compared = read(rd / 'shared_input/feedback.json')['compared_plan']
        self.assertEqual(compared['version_id'], 'two-hatchery-rush')
        self.assertEqual(compared['policy_identity'], read(self.rd / 'ADMISSION.json')['identity'])
