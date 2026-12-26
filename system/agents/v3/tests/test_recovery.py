from pathlib import Path
import shutil
import tempfile
import unittest
from unittest.mock import patch

from agents.v3 import pipeline
from agents.v3.contracts import historical_resolutions, review_route
from agents.v3.storage import read, sha, write
from agents.v3.tests.fixtures import ModelFixture, drive, issue, make_batch, review, source_input


class RecoveryTests(unittest.TestCase):
    def test_historical_closures_survive_review_repair_and_routing(self):
        with tempfile.TemporaryDirectory() as temp:
            base = Path(temp)
            source = source_input(base / 'input')
            write(source / 'previous_attempts.json', [
                {'critic_review': review([issue('old-open')], verdict='revise')},
                {'reviews': [review(resolved=['old-closed'])]},
            ], replace=True)
            self.assertEqual(historical_resolutions(source), {'old-closed'})
            current = review([issue()], resolved=['old-closed'], verdict='revise')
            fixture = ModelFixture([current, review(resolved=['bug-1', 'old-closed'])])
            rd = pipeline.init_round(source, base / 'round')
            state = drive(rd, fixture)
            self.assertEqual(state['status'], 'READY_FOR_MATCHES')
            self.assertEqual(state['revision'], 1)
            for unknown in ('old-open', 'invented-issue'):
                with self.assertRaisesRegex(ValueError, 'Unknown resolved'):
                    review_route(review(resolved=[unknown]), historical_resolved=historical_resolutions(source))
            with self.assertRaisesRegex(ValueError, 'disappeared'):
                review_route(review(resolved=['old-closed']), review([issue()], verdict='revise'),
                             historical_resolved=historical_resolutions(source))

    def test_coding_only_recovery_keeps_plan_and_postmortem_after_matches(self):
        with tempfile.TemporaryDirectory() as temporary:
            base = Path(temporary)
            first = pipeline.init_round(source_input(base / 'input'), base / 'first')
            drive(first, ModelFixture())
            original = pipeline.after_matches(first, make_batch(first, base / 'first-matches'),
                                              base / 'original', 'hatchery-build-retry')
            drive(original, ModelFixture())
            state = read(original / 'STATE.json')
            source = base / 'recovery-input'
            shutil.copytree(original / 'shared_input', source)
            repair = source / 'evidence/repair'
            for field, target in [('planner', 'plan'), ('coding', 'candidate')]:
                shutil.copytree(original / 'calls' / state[field] / 'output', repair / target)
            postmortem = original / 'calls' / state['postmortem'] / 'output/postmortem.json'
            shutil.copyfile(postmortem, repair / 'postmortem.json')
            write(repair / 'review.json', review([issue(owner='coding_agent')], verdict='revise'))
            request = read(source / 'request.json')
            request['repair_context'] = {key: 'evidence/repair/' + value for key, value in {
                'plan': 'plan', 'candidate': 'candidate', 'review': 'review.json',
                'postmortem': 'postmortem.json'}.items()}
            write(source / 'request.json', request, replace=True)
            recovered = pipeline.init_round(source, base / 'recovered')
            result = drive(recovered, ModelFixture([review(resolved=['bug-1'])]))
            self.assertIsNone(result['planner'])
            self.assertIsNone(result['postmortem'])
            followup = pipeline.after_matches(recovered, make_batch(recovered, base / 'recovered-matches'),
                                              base / 'followup', 'hatchery-rebuild')
            package = followup / 'shared_input'
            self.assertEqual(read(package / 'evidence/compared_plan.json'), read(repair / 'plan/plan.json'))
            self.assertEqual(read(recovered / 'SELECTION.json')['plan_sha256'], sha(repair / 'plan/plan.json'))
            self.assertEqual(read(package / 'previous_attempts.json')[-1]['preceding_postmortem'], read(postmortem))

    def test_evidence_lists_route_and_close_without_dropping_issues(self):
        defect = issue(owner='planner_agent', category='plan')
        defect['evidence'] = ['First observed transition', 'Independent reproduction']
        previous = review([defect], verdict='revise')
        self.assertEqual(review_route(previous), 'planner_agent')
        closure = review(resolved=['bug-1'])
        closure['resolved_issues'][0]['evidence'] = ['Full-root regression now passes']
        self.assertEqual(review_route(closure, previous), 'admit')
        reaffirmed = review(resolved=['bug-1'])
        self.assertEqual(review_route(reaffirmed, closure), 'admit')
        with self.assertRaisesRegex(ValueError, 'Unknown resolved'):
            review_route(review(resolved=['invented-issue']), closure)
        with self.assertRaisesRegex(ValueError, 'disappeared'):
            review_route(review(), previous)
        for invalid in ([], [''], [None], {'text': 'unsupported object'}):
            defect['evidence'] = invalid
            with self.assertRaises(ValueError):
                review_route(review([defect], verdict='revise'))

    def test_fresh_repair_round_preserves_original_diagnosis_and_issue_closure(self):
        with tempfile.TemporaryDirectory() as temp:
            base = Path(temp)
            first = pipeline.init_round(source_input(base / 'input'), base / 'first')
            drive(first, ModelFixture())
            batch = make_batch(first, base / 'matches')
            original = pipeline.after_matches(first, batch, base / 'original', 'hatchery-build-retry')
            drive(original, ModelFixture())
            state = read(original / 'STATE.json')
            plan = original / 'calls' / state['planner'] / 'output'
            candidate = original / 'calls' / state['coding'] / 'output'
            postmortem = original / 'calls' / state['postmortem'] / 'output/postmortem.json'
            source = base / 'recovery-input'
            shutil.copytree(original / 'shared_input', source)
            repair = source / 'evidence/repair'
            shutil.copytree(plan, repair / 'plan')
            shutil.copytree(candidate, repair / 'candidate')
            shutil.copyfile(postmortem, repair / 'postmortem.json')
            defect = issue(owner='planner_agent', category='plan')
            defect['evidence'] = ['Synthetic reproduction A', 'Synthetic reproduction B']
            write(repair / 'review.json', review([defect], verdict='revise'))
            request = read(source / 'request.json')
            request['repair_context'] = {'plan': 'evidence/repair/plan', 'candidate': 'evidence/repair/candidate',
                                         'review': 'evidence/repair/review.json', 'postmortem': 'evidence/repair/postmortem.json'}
            write(source / 'request.json', request, replace=True)
            before = sha(original / 'ROUND.json')
            rd = pipeline.init_round(source, base / 'recovered')
            self.assertEqual(read(rd / 'STATE.json')['next_task'], 'replan')
            self.assertEqual(read(rd / 'ROUND.json')['max_role_calls'], 6)
            fixture = ModelFixture(reviews=[review(resolved=['bug-1'])])
            result = drive(rd, fixture)
            self.assertEqual(result['status'], 'READY_FOR_MATCHES')
            self.assertEqual(fixture.calls[0][:2], ('planner_agent', 'replan'))
            for role, task, call in fixture.calls:
                self.assertEqual((call / 'input/postmortem/postmortem.json').read_bytes(), postmortem.read_bytes())
                self.assertEqual(read(call / 'input/prior_review/review.json')['issues'][0]['id'], 'bug-1')
            self.assertEqual(sha(original / 'ROUND.json'), before)
            request['repair_context']['review'] = 'evidence/../../outside.json'
            write(source / 'request.json', request, replace=True)
            with self.assertRaises(ValueError):
                pipeline.init_round(source, base / 'bad-path')

    def failed_critic(self, base, *, transport_failed=False):
        rd = pipeline.init_round(source_input(base / 'input'), base / 'round')
        fixture = ModelFixture()
        for _ in range(2):
            state = pipeline.run_round(rd, transport=fixture)
            pipeline.record_access(rd, state['active'], 'allow', 'Synthetic fixture reviewed')
        validator = pipeline.validate_output
        def legacy_validator(*args, **kwargs):
            validator(*args, **kwargs)
            if args[0] == 'critic_agent':
                raise ValueError('Synthetic obsolete contract restriction')
        def transport(directory, meta, profile):
            result = fixture(directory, meta, profile)
            if transport_failed:
                result['returncode'] = 1
            return result
        with patch.object(pipeline, 'validate_output', side_effect=legacy_validator):
            state = pipeline.run_round(rd, transport=transport)
        self.assertEqual(state['status'], 'CALL_FAILED')
        archive = base / 'source-archive'
        for relative in read(rd / 'ROUND.json')['source_sha256']:
            dest = archive / relative
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(pipeline.HERE / relative, dest)
        return rd, fixture, archive

    def test_finished_review_revalidation_preserves_receipts_and_does_not_recall_model(self):
        with tempfile.TemporaryDirectory() as temp:
            rd, fixture, archive = self.failed_critic(Path(temp))
            call = rd / 'calls/003-critic_agent'
            original_hashes = {str(p): sha(p) for p in (rd / 'ROUND.json', call / 'CALL.json', call / 'output/review.json')}
            result = pipeline.revalidate_review(rd, 'Synthetic corrected validator accepts the completed review')
            self.assertEqual(result['status'], 'WAITING_ACCESS_REVIEW')
            self.assertFalse(read(call / 'CALL.json')['completed'])
            self.assertEqual(read(call / 'REVALIDATION.json')['new_model_calls'], 0)
            pipeline.record_access(rd, '003-critic_agent', 'allow', 'Revalidated synthetic artifacts inspected')
            state = pipeline.run_round(rd, transport=fixture)
            self.assertEqual(state['status'], 'READY_FOR_MATCHES')
            self.assertEqual(len(fixture.calls), 3)
            for path, expected in original_hashes.items():
                self.assertEqual(sha(Path(path)), expected)
            self.assertEqual(read(rd / 'ADMISSION.json')['critic_revalidation_sha256'], sha(call / 'REVALIDATION.json'))

    def test_revalidation_cannot_turn_execution_failure_or_changed_output_into_success(self):
        for damaged_output in (False, True):
            with tempfile.TemporaryDirectory() as temp:
                rd, fixture, archive = self.failed_critic(Path(temp), transport_failed=not damaged_output)
                if damaged_output:
                    (rd / 'calls/003-critic_agent/output/response.md').write_text('tampered', encoding='utf-8')
                with self.assertRaises(ValueError):
                    pipeline.revalidate_review(rd, 'Synthetic invalid recovery must fail')
                self.assertEqual(read(rd / 'STATE.json')['status'], 'CALL_FAILED')
                self.assertFalse((rd / 'calls/003-critic_agent/REVALIDATION.json').exists())


if __name__ == '__main__':
    unittest.main()
