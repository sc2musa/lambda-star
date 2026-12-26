"""Failed code must consume repair budget and carry its evidence and draft forward."""
from pathlib import Path
import shutil
import tempfile
import unittest

from agents.v3 import pipeline
from agents.v3.contracts import implementation_review, review_route, validate_output
from agents.v3.storage import inventory, read, sha, write
from agents.v3.tests.fixtures import ModelFixture, drive, issue, review, source_input


def fail_implementation(directory, decision='needs_repair', owner='coding_agent', keep_draft=True):
    output = directory / 'output'
    proposal = read(output / 'proposal.json')
    proposal.update(decision=decision, repair_owner=owner,
                    repair_reason='Synthetic implementation failed a required behavior check.',
                    unresolved_limitations=['Synthetic technology reserve is not persistent.'],
                    offline_checks=[{'id': 'tech-reserve', 'status': 'fail', 'actual': 'reserve lost on next tick'}])
    write(output / 'proposal.json', proposal, replace=True)
    if not keep_draft:
        for filename in ('policy.py', 'root.json'):
            (output / filename).unlink()


class ImplementationRepairTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.base = Path(self.temp.name)
        self.source = source_input(self.base / 'source')

    def test_failed_draft_reaches_repair_and_independent_critic_closes_failure(self):
        rd = pipeline.init_round(self.source, self.base / 'round')
        draft = {}

        def customize(role, task, directory, fixture):
            if role == 'coding_agent' and task == 'implement':
                fail_implementation(directory)
                draft.update(inventory(directory / 'output'))
            elif role == 'coding_agent':
                self.assertEqual(task, 'repair')
                self.assertEqual(inventory(directory / 'input/candidate'), draft)
                prior = read(directory / 'input/prior_review/review.json')
                self.assertEqual(prior['agent_name'], 'implementation_checker')
                self.assertEqual(prior['issues'][0]['id'], 'implementation-r0')

        fixture = ModelFixture([review(resolved=['implementation-r0'])], customize)
        state = drive(rd, fixture)
        self.assertEqual(state['status'], 'READY_FOR_MATCHES')
        self.assertEqual([c[:2] for c in fixture.calls], [('planner_agent', 'plan'),
            ('coding_agent', 'implement'), ('coding_agent', 'repair'), ('critic_agent', 'review')])
        self.assertEqual(state['revision'], 1)
        self.assertEqual(inventory(fixture.calls[1][2] / 'output'), draft)

    def test_legacy_no_change_without_draft_also_retries_instead_of_stopping(self):
        rd = pipeline.init_round(self.source, self.base / 'round')

        def customize(role, task, directory, fixture):
            if role == 'coding_agent' and task == 'implement':
                fail_implementation(directory, decision='no_change', keep_draft=False)

        fixture = ModelFixture([review(resolved=['implementation-r0'])], customize)
        self.assertEqual(drive(rd, fixture)['status'], 'READY_FOR_MATCHES')
        self.assertEqual(fixture.calls[2][:2], ('coding_agent', 'repair'))
        self.assertFalse((fixture.calls[2][2] / 'input/candidate/policy.py').exists())

    def test_repeated_failures_stop_at_repair_limit_without_games_or_critic(self):
        rd = pipeline.init_round(self.source, self.base / 'round', max_repairs=2)

        def customize(role, task, directory, fixture):
            if role == 'coding_agent':
                fail_implementation(directory, decision='no_change')

        fixture = ModelFixture(customize=customize)
        state = drive(rd, fixture)
        self.assertEqual(state['status'], 'REPAIR_LIMIT')
        self.assertEqual(state['revision'], 2)
        self.assertEqual([c[0] for c in fixture.calls], ['planner_agent'] + ['coding_agent'] * 3)
        self.assertFalse((rd / 'ADMISSION.json').exists())
        self.assertFalse((rd / 'comparison').exists())
        self.assertEqual(len(pipeline.run_round(rd, transport=fixture)['calls']), 4)

    def test_zero_repair_budget_is_a_failure_limit_not_successful_no_change(self):
        rd = pipeline.init_round(self.source, self.base / 'round', max_repairs=0)

        def customize(role, task, directory, fixture):
            if role == 'coding_agent':
                fail_implementation(directory)

        self.assertEqual(drive(rd, ModelFixture(customize=customize))['status'], 'REPAIR_LIMIT')

    def test_plan_gap_routes_to_planner_then_coder_with_original_failed_draft(self):
        rd = pipeline.init_round(self.source, self.base / 'round')

        def customize(role, task, directory, fixture):
            if role == 'coding_agent' and task == 'implement':
                fail_implementation(directory, owner='planner_agent')
            if role == 'planner_agent' and task == 'replan':
                self.assertTrue((directory / 'input/candidate/policy.py').exists())
                self.assertTrue((directory / 'input/previous_plan/plan.json').exists())

        fixture = ModelFixture([review(resolved=['implementation-r0'])], customize)
        self.assertEqual(drive(rd, fixture)['status'], 'READY_FOR_MATCHES')
        self.assertEqual([c[:2] for c in fixture.calls][2:4],
                         [('planner_agent', 'replan'), ('coding_agent', 'repair')])

    def test_implementation_failure_does_not_erase_old_open_or_closed_issues(self):
        old = review([issue('still-open')], resolved=['already-fixed'], verdict='revise')
        new = implementation_review({'decision': 'no_change', 'offline_checks': []}, 2, 'a' * 64, old)
        self.assertEqual([i['id'] for i in new['issues']], ['still-open', 'implementation-r2'])
        self.assertEqual(new['resolved_issues'], old['resolved_issues'])

    def test_recovered_round_with_reused_revision_keeps_distinct_failure_ids(self):
        old = review([issue('implementation-r1')], resolved=['implementation-r1-2'], verdict='revise')
        new = implementation_review({'decision': 'no_change', 'offline_checks': []}, 1, 'a' * 64, old)
        self.assertEqual([i['id'] for i in new['issues']], ['implementation-r1', 'implementation-r1-3'])
        self.assertEqual(new['resolved_issues'], old['resolved_issues'])
        self.assertEqual(review_route(new, old), 'coding_agent')

    def test_failed_output_requires_a_reason_owner_and_paired_draft_files(self):
        rd = pipeline.init_round(self.source, self.base / 'round')
        fixture = ModelFixture()
        state = pipeline.run_round(rd, transport=fixture)
        pipeline.record_access(rd, state['active'], 'allow', 'Synthetic fixture access inspected')
        state = pipeline.run_round(rd, transport=fixture)
        directory = rd / 'calls' / state['active']
        fail_implementation(directory)
        proposal = read(directory / 'output/proposal.json')
        for field, value in (('repair_owner', 'unknown'), ('repair_reason', '')):
            write(directory / 'output/proposal.json', {**proposal, field: value}, replace=True)
            with self.assertRaises(ValueError):
                validate_output('coding_agent', 'implement', directory / 'output', directory / 'input')
        write(directory / 'output/proposal.json', proposal, replace=True)
        (directory / 'output/root.json').unlink()
        with self.assertRaisesRegex(ValueError, 'both draft'):
            validate_output('coding_agent', 'implement', directory / 'output', directory / 'input')

    def test_fresh_recovery_accepts_failed_loader_draft_and_preserves_its_hash(self):
        original = pipeline.init_round(self.source, self.base / 'original')

        def customize(role, task, directory, fixture):
            if role == 'coding_agent':
                fail_implementation(directory, decision='no_change', keep_draft=False)

        fixture = ModelFixture(customize=customize)
        state = pipeline.run_round(original, transport=fixture)
        pipeline.record_access(original, state['active'], 'allow', 'Synthetic fixture access inspected')
        state = pipeline.run_round(original, transport=fixture)
        failed = original / 'calls' / state['active'] / 'output'
        original_hash = sha(original / 'ROUND.json')
        source = self.base / 'recovery-input'
        shutil.copytree(original / 'shared_input', source)
        repair = source / 'evidence/repair'
        shutil.copytree(original / 'calls/001-planner_agent/output', repair / 'plan')
        shutil.copytree(failed, repair / 'candidate')
        draft = repair / 'draft'
        draft.mkdir()
        (draft / 'policy.py').write_text('import os\n', encoding='utf-8')
        shutil.copyfile(original / 'shared_input/parent/root.json', draft / 'root.json')
        record = implementation_review(read(failed / 'proposal.json'), 0, sha(failed / 'proposal.json'))
        record['draft_sha256'] = inventory(draft)
        write(repair / 'review.json', record)
        request = read(source / 'request.json')
        request['repair_context'] = {k: 'evidence/repair/' + v for k, v in
            {'plan': 'plan', 'candidate': 'candidate', 'review': 'review.json', 'draft': 'draft'}.items()}
        write(source / 'request.json', request, replace=True)
        recovered = pipeline.init_round(source, self.base / 'recovered')
        next_fixture = ModelFixture([review(resolved=['implementation-r0'])])
        self.assertEqual(drive(recovered, next_fixture)['status'], 'READY_FOR_MATCHES')
        self.assertEqual(next_fixture.calls[0][:2], ('coding_agent', 'repair'))
        self.assertEqual((next_fixture.calls[0][2] / 'input/candidate/policy.py').read_bytes(), (draft / 'policy.py').read_bytes())
        self.assertEqual(sha(original / 'ROUND.json'), original_hash)
        (draft / 'policy.py').write_text('tampered\n', encoding='utf-8')
        with self.assertRaisesRegex(ValueError, 'draft binding changed'):
            pipeline.init_round(source, self.base / 'invalid-recovery')


if __name__ == '__main__':
    unittest.main()
