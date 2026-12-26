from copy import deepcopy
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from agents.v3 import pipeline
from agents.v3.contracts import mechanical, review_route, validate_postmortem
from agents.v3.feedback import package_results
from agents.v3.matches import execute_plan, run_matches
from agents.v3.storage import inside, inventory, read, sha, write
from agents.v3.tests.fixtures import (ModelFixture, drive, failing_match, failing_twice, hanging_match,
                                     issue, make_batch, review, source_input, synthetic_match)


class WorkflowTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.addCleanup(self.temporary.cleanup)
        self.base = Path(self.temporary.name)
        self.source = source_input(self.base / 'source')
        self.rd = pipeline.init_round(self.source, self.base / 'round with spaces')

    def admitted(self):
        self.assertEqual(drive(self.rd, ModelFixture())['status'], 'READY_FOR_MATCHES')

    def batch(self, classes=('normal', 'normal')):
        self.admitted()
        return make_batch(self.rd, self.base / 'matches', classes)

    def identities(self):
        meta = read(self.rd / 'ROUND.json')
        return {'zergling-rush': meta['parent_identity'], 'two-hatchery-rush': read(self.rd / 'ADMISSION.json')['identity']}

    def test_clean_candidate_requires_three_reviewed_calls_and_is_not_promoted(self):
        fixture = ModelFixture()
        state = drive(self.rd, fixture)
        self.assertEqual(state['status'], 'READY_FOR_MATCHES')
        self.assertEqual([x[0] for x in fixture.calls], list(pipeline.ROLES))
        self.assertFalse(read(self.rd / 'ADMISSION.json')['automatic_promotion'])
        self.assertEqual(inventory(self.source), inventory(self.rd / 'shared_input'))

    def test_approve_with_nonblocking_correctness_bug_still_repairs_then_rechecks(self):
        fixture = ModelFixture([review([issue()]), review(resolved=['bug-1'])])
        state = drive(self.rd, fixture)
        self.assertEqual(state['status'], 'READY_FOR_MATCHES')
        self.assertEqual(state['revision'], 1)
        self.assertEqual([r[0] for r in fixture.calls], ['planner_agent','coding_agent','critic_agent','coding_agent','critic_agent'])
        repaired = fixture.calls[3][2]
        self.assertEqual(read(repaired / 'input/prior_review/review.json')['issues'][0]['id'], 'bug-1')
        self.assertTrue((fixture.calls[2][2] / 'output/review.json').exists())

    def test_design_flaw_routes_to_planner_then_coder_then_critic(self):
        defect = issue('design-1', 'planner_agent', 'plan')
        fixture = ModelFixture([review([defect]), review(resolved=['design-1'])])
        state = drive(self.rd, fixture)
        self.assertEqual(state['status'], 'READY_FOR_MATCHES')
        self.assertEqual([(r[0],r[1]) for r in fixture.calls[3:]],
                         [('planner_agent','replan'),('coding_agent','repair'),('critic_agent','review')])
        self.assertTrue((fixture.calls[3][2] / 'input/previous_plan/plan.json').exists())

    def test_repeated_defect_exhausts_repair_budget_without_admission(self):
        fixture = ModelFixture([review([issue()])])
        state = drive(self.rd, fixture)
        self.assertEqual(state['status'], 'REPAIR_LIMIT')
        self.assertEqual(len(fixture.calls), 7)
        self.assertFalse((self.rd / 'ADMISSION.json').exists())

    def test_blocking_issue_cannot_disappear_between_reviews(self):
        fixture = ModelFixture([review([issue()]), review()])
        state = drive(self.rd, fixture)
        self.assertEqual(state['status'], 'CALL_FAILED')
        call = read(self.rd / 'calls' / state['active'] / 'CALL.json')
        self.assertIn('disappeared', ' '.join(call['errors']))
        self.assertFalse((self.rd / 'ADMISSION.json').exists())

    def test_medium_risk_cannot_be_bypassed_by_blocking_false(self):
        self.assertEqual(review_route(review([issue(category='risk')])), 'coding_agent')
        self.assertEqual(review_route(review([issue(category='style', severity='low')])), 'admit')

    def test_downgrading_an_old_issue_is_rejected(self):
        with self.assertRaisesRegex(ValueError, 'downgraded'):
            review_route(review([issue(category='style', severity='low')]), review([issue()]))

    def test_unknown_and_duplicate_issue_resolutions_are_rejected(self):
        with self.assertRaisesRegex(ValueError, 'Unknown resolved'):
            review_route(review(resolved=['missing']))
        with self.assertRaisesRegex(ValueError, 'both open and resolved'):
            review_route(review([issue()], resolved=['bug-1']), review([issue()]))

    def test_static_contract_failure_goes_back_to_coder_before_critic(self):
        def customize(role, task, directory, fixture):
            if role == 'coding_agent':
                if task == 'implement':
                    (directory / 'output/policy.py').write_text('import os\n', encoding='utf-8')
        fixture = ModelFixture([review(resolved=['mechanical-r0'])], customize)
        state = drive(self.rd, fixture)
        self.assertEqual(state['status'], 'READY_FOR_MATCHES')
        self.assertEqual([c[0] for c in fixture.calls], ['planner_agent','coding_agent','coding_agent','critic_agent'])

    def test_access_gate_is_preserved_and_deny_stops(self):
        fixture = ModelFixture()
        state = pipeline.run_round(self.rd, transport=fixture)
        self.assertEqual(state['status'], 'WAITING_ACCESS_REVIEW')
        pipeline.run_round(self.rd, transport=fixture)
        self.assertEqual(len(fixture.calls), 1)
        pipeline.record_access(self.rd, state['active'], 'deny', 'Synthetic access violation')
        self.assertEqual(pipeline.run_round(self.rd, transport=fixture)['status'], 'ACCESS_DENIED')

    def test_model_failure_retains_usage_and_never_retries(self):
        def customize(role, task, directory, fixture):
            (directory / 'output/response.md').unlink()
        fixture = ModelFixture(customize=customize)
        state = drive(self.rd, fixture)
        self.assertEqual(state['status'], 'CALL_FAILED')
        call = read(self.rd / 'calls' / state['active'] / 'CALL.json')
        self.assertEqual(call['usage_records'][0]['input_tokens'], 10)
        pipeline.run_round(self.rd, transport=fixture)
        self.assertEqual(len(fixture.calls), 1)

    def test_interrupted_reserved_call_is_not_relaunched(self):
        state = read(self.rd / 'STATE.json')
        pipeline.prepare_call(self.rd, state, read(self.rd / 'ROUND.json'))
        fixture = ModelFixture()
        self.assertEqual(pipeline.run_round(self.rd, transport=fixture)['status'], 'INTERRUPTED')
        self.assertEqual(fixture.calls, [])

    def test_changed_shared_input_and_round_settings_are_rejected(self):
        fixture = ModelFixture()
        state = pipeline.run_round(self.rd, transport=fixture)
        meta = read(self.rd / 'ROUND.json')
        meta['max_repairs'] = 5
        write(self.rd / 'ROUND.json', meta, replace=True)
        with self.assertRaisesRegex(ValueError, 'settings changed'):
            pipeline.record_access(self.rd, state['active'], 'allow', 'fixture')
        (self.rd / 'shared_input/feedback.json').write_text('{}', encoding='utf-8')
        with self.assertRaisesRegex(ValueError, 'Shared input changed'):
            pipeline.run_round(self.rd, transport=fixture)

    def test_agent_modifying_input_fails_call(self):
        def change(role, task, directory, fixture):
            (directory / 'input/feedback.json').write_text('tampered', encoding='utf-8')
        fixture = ModelFixture(customize=change)
        self.assertEqual(pipeline.run_round(self.rd, transport=fixture)['status'], 'CALL_FAILED')

    def test_output_tamper_after_call_is_rejected(self):
        state = pipeline.run_round(self.rd, transport=ModelFixture())
        output = self.rd / 'calls' / state['active'] / 'output/response.md'
        output.write_text('changed', encoding='utf-8')
        with self.assertRaisesRegex(ValueError, 'output changed'):
            pipeline.record_access(self.rd, state['active'], 'allow', 'fixture')

    def test_postmatch_keeps_full_traces_and_actual_context_clips(self):
        run = self.batch()
        dest = self.base / 'evidence-package'
        index = package_results(run, dest, self.identities())
        for match in index:
            self.assertEqual(sha(dest / match['files'][0]['path']), sha(run / 'matches' / match['match_id'] / 'policy-player-1.jsonl.gz'))
            clips = read(dest / 'evidence' / match['match_id'] / 'clips.json')
            self.assertTrue(any('own_placeholder' in c['reasons'] for c in clips))
            self.assertTrue(any(len(c['records']) > 1 for c in clips))
        self.assertFalse(read(dest / 'feedback.json')['selected_by_outcome'])

    def test_failed_matches_remain_unscored_and_available_for_postmortem(self):
        run = self.batch(('game_time_limit', 'invalid'))
        (run / 'matches/fixture-two-hatchery-rush/policy-player-1.jsonl.gz').write_bytes(b'broken trace\n')
        dest = self.base / 'package'
        package_results(run, dest, self.identities())
        feedback = read(dest / 'feedback.json')
        self.assertEqual(len(feedback['matches']), 2)
        self.assertTrue(all(m['engine_outcome_by_player'] is None for m in feedback['matches']))
        self.assertIn('trace_parse_error', feedback['matches'][1]['diagnostics'])

    def test_import_rejects_final_evaluation_and_missing_rows(self):
        run = self.batch()
        summary = read(run / 'summary.json')
        write(run / 'summary.json', {**summary, 'phase': 'evaluation'}, replace=True)
        with self.assertRaisesRegex(ValueError, 'held-out'):
            package_results(run, self.base / 'bad1', self.identities())
        write(run / 'summary.json', {**summary, 'runs': summary['runs'][:1]}, replace=True)
        with self.assertRaisesRegex(ValueError, 'Missing, extra'):
            package_results(run, self.base / 'bad2', self.identities())

    def test_import_rejects_scores_for_failed_games(self):
        run = self.batch(('invalid','normal'))
        summary = read(run / 'summary.json')
        summary['runs'][0]['engine_outcome_by_player'] = {'1':'Defeat','2':'Victory'}
        write(run / 'summary.json', summary, replace=True)
        with self.assertRaisesRegex(ValueError, 'cannot acquire'):
            package_results(run, self.base / 'bad', self.identities())

    def test_after_matches_starts_with_critic_postmortem_then_planner_and_coding(self):
        run = self.batch()
        followup = pipeline.after_matches(self.rd, run, self.base / 'next-round', 'hatchery-build-retry')
        fixture = ModelFixture()
        state = drive(followup, fixture)
        self.assertEqual(state['status'], 'READY_FOR_MATCHES')
        self.assertEqual([call[:2] for call in fixture.calls], [('critic_agent', 'postmortem'),
                         ('planner_agent', 'plan'), ('coding_agent', 'implement'), ('critic_agent', 'review')])
        self.assertTrue((fixture.calls[1][2] / 'input/postmortem/postmortem.json').exists())
        self.assertEqual(read(followup / 'shared_input/parent/root.json')['name'], 'zergling-rush')
        self.assertFalse(read(followup / 'ADMISSION.json')['automatic_promotion'])

    def test_selfplay_reaches_critic_with_both_traces_but_not_selection(self):
        self.admitted()
        run = make_batch(self.rd, self.base / 'matches', selfplay=(
            ('normal', {'1': 'Victory', '2': 'Defeat'}), ('game_time_limit', None)))
        followup = pipeline.after_matches(self.rd, run, self.base / 'next', 'hatchery-build-retry')
        package = followup / 'shared_input'
        selfplay = [m for m in read(package / 'evidence/index.json')['matches'] if m.get('kind') == 'selfplay']
        self.assertEqual(len(selfplay), 2)
        for match in selfplay:
            names = {Path(f['path']).name for f in match['files']}
            self.assertTrue({'policy-player-1.jsonl.gz', 'policy-player-2.jsonl.gz',
                             'clips-player-1.json', 'clips-player-2.json'} <= names)
        feedback = read(package / 'feedback.json')
        self.assertEqual(feedback['selfplay']['candidate_counts'],
                         {'Victory': 1, 'Defeat': 0, 'Tie': 0, 'unscored': 1})
        self.assertEqual(feedback['evaluation']['valid_pairs'], 1)
        fixture = ModelFixture()
        state = drive(followup, fixture)
        self.assertEqual(state['status'], 'READY_FOR_MATCHES')
        self.assertEqual(fixture.calls[0][:2], ('critic_agent', 'postmortem'))

    def test_postmortem_missing_games_or_fabricated_references_is_rejected(self):
        run = self.batch()
        followup = pipeline.after_matches(self.rd, run, self.base / 'next', 'hatchery-build-retry')
        fixture = ModelFixture()
        state = pipeline.run_round(followup, transport=fixture)
        call = followup / 'calls' / state['active']
        report = read(call / 'output/postmortem.json')
        report['covered_match_ids'] = report['covered_match_ids'][:1]
        with self.assertRaisesRegex(ValueError, 'every game'):
            validate_postmortem(report, call / 'input')
        report = read(call / 'output/postmortem.json')
        report['findings'][0]['evidence_refs'][0]['line_end'] = 100000
        with self.assertRaisesRegex(ValueError, 'line range'):
            validate_postmortem(report, call / 'input')

    def test_postmortem_cannot_claim_coverage_without_per_game_trace_findings(self):
        run = self.batch()
        followup = pipeline.after_matches(self.rd, run, self.base / 'next', 'hatchery-build-retry')
        state = pipeline.run_round(followup, transport=ModelFixture())
        call = followup / 'calls' / state['active']
        report = read(call / 'output/postmortem.json')
        report['findings'] = report['findings'][:1]
        with self.assertRaisesRegex(ValueError, 'own finding'):
            validate_postmortem(report, call / 'input')
        report = read(call / 'output/postmortem.json')
        match = read(call / 'input/evidence/index.json')['matches'][0]
        ref = next(f for f in match['files'] if f['path'].endswith('/result.json'))
        report['findings'][0]['evidence_refs'] = [{**ref, 'line_start': 1, 'line_end': 1}]
        with self.assertRaisesRegex(ValueError, 'cite policy trace or replay evidence'):
            validate_postmortem(report, call / 'input')

    def test_partial_or_failed_event_stream_preserves_already_observed_usage(self):
        for suffix in ('{broken json', '{"type":"turn.failed"}'):
            rd = pipeline.init_round(self.source, self.base / ('failed-' + str(len(suffix))))
            fixture = ModelFixture()
            def transport(directory, meta, profile):
                result = fixture(directory, meta, profile)
                with (directory / 'EVENTS.jsonl').open('a', encoding='utf-8') as stream:
                    stream.write(suffix + '\n')
                return result
            state = pipeline.run_round(rd, transport=transport)
            self.assertEqual(state['status'], 'CALL_FAILED')
            receipt = read(rd / 'calls' / state['active'] / 'CALL.json')
            self.assertEqual(receipt['usage_records'][0]['input_tokens'], 10)
            self.assertEqual(len(receipt['thread_ids']), 1)

    def test_full_workflow_automatically_calls_postmortem_and_never_repeats_games(self):
        fake_map = self.base / 'map.SC2Map'
        fake_map.write_text('Synthetic test asset', encoding='utf-8')
        next_round = self.base / 'automatic-next'
        rd = pipeline.init_round(self.source, self.base / 'automatic',
             match_config={'map_path': str(fake_map), 'sc2path': str(self.base), 'seeds': [12345]},
             followup={'round_dir': str(next_round), 'candidate_id': 'hatchery-build-retry'})
        launches = []
        def matches(round_dir, config):
            launches.append(round_dir)
            return make_batch(round_dir, round_dir / 'comparison')
        fixture = ModelFixture()
        state = drive(rd, fixture, workflow=True, match_runner=matches)
        self.assertEqual(state['status'], 'READY_FOR_MATCHES')
        self.assertEqual(Path(state['round_dir']), next_round)
        self.assertEqual(len(launches), 1)
        self.assertEqual(len(fixture.calls), 7)
        self.assertEqual(fixture.calls[3][1], 'postmortem')
        pipeline.run_workflow(rd, transport=fixture, match_runner=matches)
        self.assertEqual(len(launches), 1)

    def test_completed_match_batch_cannot_be_reused_with_another_config(self):
        self.admitted()
        run = make_batch(self.rd, self.rd / 'comparison')
        config = {'synthetic_only': True, 'seeds': [12345]}
        plan = read(run / 'PLAN.json')
        plan.update(config=config, admission_sha256=sha(self.rd / 'ADMISSION.json'))
        write(run / 'PLAN.json', plan, replace=True)
        summary = read(run / 'summary.json')
        summary['plan_sha256'] = sha(run / 'PLAN.json')
        write(run / 'summary.json', summary, replace=True)
        self.assertEqual(run_matches(self.rd, config), run)
        with self.assertRaisesRegex(ValueError, 'another configuration'):
            run_matches(self.rd, {**config, 'seeds': [54321]})

    def test_paths_cannot_escape_or_use_windows_drive_prefix(self):
        for value in ('../outside', 'C:/outside', '/outside', 'a\\..\\outside'):
            with self.assertRaises(ValueError):
                inside(self.base, value)

    def test_cli_help_does_not_require_sc2_or_a_model(self):
        completed = subprocess.run([sys.executable, '-B', '-m', 'agents.v3', '--help'],
                                   capture_output=True, text=True, timeout=20)
        self.assertEqual(completed.returncode, 0, completed.stderr)
        self.assertIn('after-matches', completed.stdout)

    def test_real_subprocess_transport_binds_actual_events_and_usage(self):
        script = self.base / 'fake cli.py'
        plan = {'agent_name':'planner_agent','decision':'no_change','evidence':[], 'hypothesis':'fixture',
                'changes':[], 'measurable_predictions':[], 'regression_risks':[], 'boundaries':[]}
        script.write_text("import json,sys\nfrom pathlib import Path\n"
            "directory=Path(sys.argv[sys.argv.index('--cd')+1])\nsys.stdin.read()\n"
            f"(directory/'output/plan.json').write_text(json.dumps({plan!r}),encoding='utf-8')\n"
            "(directory/'output/response.md').write_text('Synthetic CLI fixture',encoding='utf-8')\n"
            "(directory/'output/tool_journal.json').write_text('[]',encoding='utf-8')\n"
            "print(json.dumps({'type':'thread.started','thread_id':'synthetic-cli'}),flush=True)\n"
            "print(json.dumps({'type':'turn.completed','usage':{'input_tokens':7,'output_tokens':3}}),flush=True)\n",
            encoding='utf-8')
        rd = pipeline.init_round(self.source, self.base / 'subprocess round', cli_command=[sys.executable,str(script)])
        state = pipeline.run_round(rd)
        self.assertEqual(state['status'], 'WAITING_ACCESS_REVIEW')
        if sys.platform == 'win32':
            self.assertIn('windows.sandbox="elevated"', read(rd / 'calls' / state['active'] / 'LAUNCH.json')['argv'])
        call = read(rd / 'calls' / state['active'] / 'CALL.json')
        self.assertEqual(call['thread_ids'], ['synthetic-cli'])
        self.assertEqual(call['usage_records'], [{'input_tokens':7,'output_tokens':3}])
        pipeline.record_access(rd, state['active'], 'allow', 'Synthetic CLI inspected')
        self.assertEqual(pipeline.run_round(rd)['status'], 'NO_CHANGE')

    def test_real_model_process_timeout_keeps_failed_call_and_does_not_retry(self):
        script = self.base / 'hanging cli.py'
        script.write_text("import time\nprint('{\"type\":\"thread.started\",\"thread_id\":\"synthetic-hang\"}',flush=True)\ntime.sleep(30)\n",encoding='utf-8')
        rd = pipeline.init_round(self.source,self.base/'timeout round',cli_command=[sys.executable,str(script)],timeout=1)
        state = pipeline.run_round(rd)
        self.assertEqual(state['status'], 'CALL_FAILED')
        call = read(rd / 'calls' / state['active'] / 'CALL.json')
        self.assertTrue(call['timed_out'])
        self.assertFalse(call['completed'])
        self.assertEqual(len(pipeline.run_round(rd)['calls']), 1)


class MatchOrchestrationTests(unittest.TestCase):
    def run_jobs(self, worker, count=6, timeout=10):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        root = Path(temporary.name)
        rows = [{'match_id': 'm'+str(i), 'version_id': 'two-hatchery-rush', 'seed': i} for i in range(count)]
        plan = {'rows': rows, 'synthetic_only': True}
        write(root / 'PLAN.json', plan)
        jobs = [{'row': row, 'receipt_dir': str(root / 'jobs' / row['match_id'])} for row in rows]
        execute_plan(root, plan, jobs, worker=worker, timeout=timeout)
        return read(root / 'summary.json')

    def test_independent_spawned_jobs_keep_original_result_order(self):
        result = self.run_jobs(synthetic_match)
        self.assertTrue(result['completed'])
        self.assertEqual([r['match_id'] for r in result['runs']], ['m'+str(i) for i in range(6)])
        self.assertEqual(len({r['pid'] for r in result['runs']}), 6)

    def test_single_failure_is_kept_and_the_batch_continues(self):
        result = self.run_jobs(failing_match, count=9)
        self.assertTrue(result['completed'])
        self.assertFalse(result['stopped_on_failure'])
        self.assertEqual(result['runs'][0]['classification'], 'invalid')
        self.assertTrue(all(r['classification'] == 'normal' for r in result['runs'][1:]))

    def test_consecutive_failures_stop_new_dispatch_without_replacing_games(self):
        result = self.run_jobs(failing_twice, count=9)
        self.assertTrue(result['completed'])
        self.assertTrue(result['stopped_on_failure'])
        self.assertEqual([r['classification'] for r in result['runs'][:2]], ['invalid', 'invalid'])
        self.assertTrue(any(r['classification'] == 'not_started' for r in result['runs']))

    def test_watchdog_terminates_own_children_and_keeps_unknown_launch_cost(self):
        result = self.run_jobs(hanging_match, count=4, timeout=.4)
        self.assertTrue(result['completed'])
        self.assertTrue(all(r['job_timed_out'] for r in result['runs']))
        self.assertTrue(all(r['actual_worker_started'] is None for r in result['runs']))


if __name__ == '__main__':
    unittest.main()
