"""Regression coverage for evidence surviving through actual policy edits.

Models and matches here are explicitly synthetic; these tests make no claim
about LLM reasoning quality or SC2 win rate.
"""
import json
from pathlib import Path
import shutil
import tempfile
import unittest

from agents.v3 import pipeline
from agents.v3.contracts import RUNTIME, mechanical
from agents.v3.feedback import summarize_trace
from agents.v3.storage import read, write
from agents.v3.tests.fixtures import ModelFixture, drive, issue, make_batch, review, source_input


class LearningLoopTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.addCleanup(self.temporary.cleanup)
        self.base = Path(self.temporary.name)

    def copied_candidate(self):
        parent = RUNTIME / 'policies/zergling-rush'
        output = self.base / 'candidate'
        output.mkdir()
        shutil.copyfile(parent / 'policy.py', output / 'policy.py')
        tree = read(parent / 'root.json')
        tree['name'] = 'renamed_only'
        tree['root']['id'] = 'renamed_root'
        write(output / 'root.json', tree)
        return parent, output

    def postmatch_round(self):
        source = source_input(self.base / 'source')
        rd = pipeline.init_round(source, self.base / 'round')
        self.assertEqual(drive(rd, ModelFixture())['status'], 'READY_FOR_MATCHES')
        batch = make_batch(rd, self.base / 'matches')
        return pipeline.after_matches(rd, batch, self.base / 'next', 'hatchery-build-retry')

    def test_renaming_and_comments_cannot_admit_unchanged_policy(self):
        parent, output = self.copied_candidate()
        code = (output / 'policy.py').read_text(encoding='utf-8')
        (output / 'policy.py').write_text(code + '\n# No behavioral edit\n', encoding='utf-8')
        with self.assertRaisesRegex(ValueError, 'No executable policy change'):
            mechanical(output, parent, 'renamed_only')

    def test_tree_only_behavior_change_remains_eligible(self):
        parent, output = self.copied_candidate()
        tree = read(output / 'root.json')
        tree['root']['children'].reverse()
        write(output / 'root.json', tree, replace=True)
        self.assertTrue(mechanical(output, parent, 'renamed_only')['passed'])

    def test_renamed_copy_of_an_evaluated_policy_is_not_a_candidate(self):
        parent, output = self.copied_candidate()
        tree = read(output / 'root.json')
        tree['root']['children'].reverse()
        write(output / 'root.json', tree, replace=True)
        rejected = self.base / 'evidence/policies/rejected-zerg-2'
        shutil.copytree(output, rejected)
        tree['name'] = 'rejected-zerg-2'
        write(rejected / 'root.json', tree, replace=True)
        with self.assertRaisesRegex(ValueError, 'equal the already evaluated rejected-zerg-2'):
            mechanical(output, parent, 'renamed_only', {'rejected-zerg-2': rejected})
        self.assertTrue(mechanical(output, parent, 'renamed_only', {'zergling-rush': parent})['passed'])

    def test_empty_plan_cannot_start_coding(self):
        source = source_input(self.base / 'source')
        rd = pipeline.init_round(source, self.base / 'round')
        def empty_plan(role, task, directory, fixture):
            plan = read(directory / 'output/plan.json')
            plan['changes'] = []
            write(directory / 'output/plan.json', plan, replace=True)
        state = pipeline.run_round(rd, transport=ModelFixture(customize=empty_plan))
        self.assertEqual(state['status'], 'CALL_FAILED')
        errors = read(rd / 'calls' / state['active'] / 'CALL.json')['errors']
        self.assertIn('changes', ' '.join(errors))

    def test_postmortem_survives_two_design_replans(self):
        rd = self.postmatch_round()
        defect = issue('design-1', 'planner_agent', 'plan')
        fixture = ModelFixture([review([defect]), review([defect]), review(resolved=['design-1'])])
        state = drive(rd, fixture)
        self.assertEqual(state['status'], 'READY_FOR_MATCHES')
        original = fixture.calls[0][2] / 'output/postmortem.json'
        for role, task, directory in fixture.calls[1:]:
            passed = directory / 'input/postmortem/postmortem.json'
            self.assertTrue(passed.exists(), f'{role}/{task} lost the postmortem')
            self.assertEqual(passed.read_bytes(), original.read_bytes())

    def test_postmortem_plan_controls_candidate_behavior(self):
        from sc2_zvz.code_policy import PolicyInstance
        rd = self.postmatch_round()
        def plan_from_evidence(role, task, directory, fixture):
            if role == 'critic_agent' and task == 'postmortem':
                report = read(directory / 'output/postmortem.json')
                report['recommendations'][0]['synthetic_worker_target'] = 12
                write(directory / 'output/postmortem.json', report, replace=True)
            if role == 'planner_agent' and task == 'plan':
                report = read(directory / 'input/postmortem/postmortem.json')
                self.assertEqual(len(report['findings']), 2)
                plan = read(directory / 'output/plan.json')
                plan['synthetic_worker_target'] = report['recommendations'][0]['synthetic_worker_target']
                plan['changes'] = [{'id': 'worker-target', 'description': 'Synthetic test: stop drones at twelve'}]
                write(directory / 'output/plan.json', plan, replace=True)
        fixture = ModelFixture(customize=plan_from_evidence)
        self.assertEqual(drive(rd, fixture)['status'], 'READY_FOR_MATCHES')
        parent = PolicyInstance.from_directory(rd / 'shared_input/parent')
        candidate = PolicyInstance.from_directory(rd / 'admitted')
        observation = {'own_units': [{'unit_type': 104} for _ in range(12)] + [{'unit_type': 151}],
                       'unit_data': {'104': {'pending': 0}}}
        self.assertTrue(parent.env['needs_workers'](observation, {}))
        self.assertFalse(candidate.env['needs_workers'](observation, {}))

    def test_late_windows_and_last_observation_survive_early_event_flood(self):
        trace = self.base / 'trace.jsonl'
        records = []
        for tick in range(121):
            obs = {'game_loop': tick * 224, 'game_seconds': tick * 10, 'minerals': 1200,
                   'vespene': 0, 'supply_used': 14, 'supply_cap': 14, 'supply_left': 0,
                   'own_units': [{'tag': tick + 1, 'unit_type': 104}], 'enemy_units': []}
            records.append({'event': 'policy_tick', 'game_loop': obs['game_loop'], 'observation': obs, 'visited': [], 'intents': []})
        trace.write_text(''.join(json.dumps(r) + '\n' for r in records), encoding='utf-8')
        result = summarize_trace(trace)
        reasons = {reason for clip in result['clips'] for reason in clip['reasons']}
        self.assertLessEqual(len(result['clips']), 32)
        self.assertTrue({'time_window_300', 'time_window_600', 'time_window_900',
                         'last_observation'} <= reasons)
        for clip in result['clips']:
            self.assertTrue(any(r['line'] == clip['anchor_line'] for r in clip['records']))
            for record in clip['records']:
                self.assertEqual(record['event'], records[record['line'] - 1])
        self.assertEqual(max(c['anchor_line'] for c in result['clips']), len(records))
        # Even a one-anchor request should inspect the final state, not just the opening.
        single = summarize_trace(trace, max_clips=1)
        self.assertEqual(len(single['clips']), 1)
        self.assertEqual(single['clips'][0]['anchor_line'], len(records))

    def test_clip_byte_limit_marks_omissions_without_inventing_records(self):
        trace = self.base / 'large-trace.jsonl'
        obs = {'game_loop': 0, 'game_seconds': 0, 'minerals': 50, 'vespene': 0,
               'supply_used': 8, 'supply_cap': 12, 'supply_left': 4, 'own_units': [], 'enemy_units': []}
        tick = {'event': 'policy_tick', 'game_loop': 0, 'observation': obs, 'visited': [], 'intents': [],
                'synthetic_padding': 'x' * 20000}
        trace.write_text(json.dumps(tick) + '\n', encoding='utf-8')
        result = summarize_trace(trace, clip_bytes=1024)
        self.assertLessEqual(len(json.dumps(result['clips'], ensure_ascii=False).encode('utf-8')), 1024)
        self.assertTrue(result['clips'][0]['context_truncated'])
        self.assertTrue(result['clips'][0]['anchor_omitted'])
        self.assertEqual(result['clips'][0]['records'], [])
        self.assertEqual(result['last_observation']['line'], 1)


if __name__ == '__main__':
    unittest.main()
