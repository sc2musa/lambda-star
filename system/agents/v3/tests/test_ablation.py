"""Ablation arms (no_postmortem, no_critic, single_agent) and the shared SC2 batch slot, offline only."""
import json
import os
from pathlib import Path
import re
import tempfile
import threading
import time
import unittest

from agents.v3 import pipeline
from agents.v3.sc2_slot import holder, sc2_slot
from agents.v3.storage import read, write
from agents.v3.tests.fixtures import ModelFixture, drive, make_batch, source_input

WORKER_CAP = r'< (\d+) and len\(units\(obs, LARVA\)\)'


class SoloFixture(ModelFixture):
    """Reuses the Planner fixture for plan.json, then edits the parent as the Coding fixture does."""

    def __init__(self, broken_first=False):
        super().__init__()
        self.broken_first = broken_first
        self.solo_calls = 0

    def __call__(self, directory, meta, profile):
        if profile['name'] != 'solo_agent':
            return super().__call__(directory, meta, profile)
        result = super().__call__(directory, meta, {'name': 'planner_agent'})
        task = self.calls[-1][1]
        self.calls[-1] = ('solo_agent', task, directory)
        self.solo_calls += 1
        inp, out = directory / 'input', directory / 'output'
        plan = read(out / 'plan.json')
        plan['agent_name'] = 'solo_agent'
        write(out / 'plan.json', plan, replace=True)
        code = re.sub(WORKER_CAP, f'< {plan["synthetic_worker_target"]} and len(units(obs, LARVA))',
                      (inp / 'parent/policy.py').read_text(encoding='utf-8'))
        if self.broken_first and self.solo_calls == 1:
            code += '\ndef broken(:\n'
        (out / 'policy.py').write_text(code, encoding='utf-8')
        tree = read(inp / 'parent/root.json')
        tree['name'] = read(inp / 'request.json')['candidate_id']
        write(out / 'root.json', tree)
        write(out / 'proposal.json', {'agent_name': 'solo_agent', 'decision': 'candidate', 'evidence': [],
              'primary_hypothesis': 'Synthetic implementation', 'predicted_observable_change': [],
              'possible_regressions': [], 'offline_checks': ['Synthetic transport fixture only'],
              'implementation_map': [{'change_id': c['id'], 'functions': ['needs_workers'],
                                      'checks': ['Synthetic worker boundary fixture']} for c in plan['changes']],
              'changed_files': ['policy.py', 'root.json']})
        return result


class AblationTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.addCleanup(self.temporary.cleanup)
        self.base = Path(self.temporary.name)
        self.source = source_input(self.base / 'source')

    def round(self, ablation, name='round'):
        return pipeline.init_round(self.source, self.base / name, ablation=ablation)

    def test_unknown_ablation_and_postmortem_combination_are_rejected(self):
        with self.assertRaises(ValueError):
            self.round('no_planner')
        with self.assertRaises(ValueError):
            pipeline.init_round(self.source, self.base / 'pm', ablation='no_critic', postmortem=True)

    def test_full_is_the_unmarked_workflow(self):
        rd = self.round('full')
        self.assertNotIn('ablation', read(rd / 'ROUND.json'))

    def test_no_critic_admits_mechanically_valid_candidate_without_review(self):
        rd = self.round('no_critic')
        fixture = ModelFixture()
        self.assertEqual(drive(rd, fixture)['status'], 'READY_FOR_MATCHES')
        self.assertEqual([c[0] for c in fixture.calls], ['planner_agent', 'coding_agent'])
        admission = read(rd / 'ADMISSION.json')
        self.assertIsNone(admission['critic_call'])
        self.assertEqual((admission['admitted_by'], admission['coding_call']), ('mechanical_checker', '002-coding_agent'))
        self.assertEqual(pipeline.check_admission(rd, admission), '002-coding_agent')
        context = read(rd / 'calls/001-planner_agent/input/strategy_context.json')
        self.assertEqual(context['workflow']['agents'], ['planner_agent', 'coding_agent'])

    def test_full_round_refuses_an_admission_without_critic(self):
        rd = self.round(None)
        drive(rd, ModelFixture())
        admission = {**read(rd / 'ADMISSION.json'), 'critic_call': None, 'admitted_by': 'mechanical_checker',
                     'coding_call': '002-coding_agent'}
        with self.assertRaises(ValueError):
            pipeline.check_admission(rd, admission)

    def test_single_agent_plans_and_implements_in_one_call(self):
        rd = self.round('single_agent')
        meta = read(rd / 'ROUND.json')
        self.assertEqual((meta['initial_task'], meta['max_role_calls']), ('solo', 3))
        fixture = SoloFixture()
        self.assertEqual(drive(rd, fixture)['status'], 'READY_FOR_MATCHES')
        self.assertEqual([c[:2] for c in fixture.calls], [('solo_agent', 'solo')])
        self.assertEqual(read(rd / 'ADMISSION.json')['coding_call'], '001-solo_agent')
        task = (rd / 'calls/001-solo_agent/TASK.md').read_text(encoding='utf-8')
        self.assertIn('Agent: solo_agent', task)

    def test_single_agent_mechanical_failure_returns_to_the_solo_agent(self):
        rd = self.round('single_agent')
        fixture = SoloFixture(broken_first=True)
        self.assertEqual(drive(rd, fixture)['status'], 'READY_FOR_MATCHES')
        self.assertEqual([c[:2] for c in fixture.calls], [('solo_agent', 'solo'), ('solo_agent', 'repair')])
        repair = rd / 'calls/002-solo_agent/input'
        self.assertTrue((repair / 'planner/plan.json').exists() and (repair / 'candidate/policy.py').exists())
        self.assertEqual(read(repair / 'prior_review/review.json')['agent_name'], 'mechanical_checker')

    def test_solo_profile_carries_both_role_instructions(self):
        rd = self.round('single_agent')
        seen = {}

        def capture(directory, meta, profile):
            seen['text'] = profile['developer_instructions']
            return SoloFixture()(directory, meta, profile)
        drive(rd, capture)
        text = seen['text']
        for marker in ('single-agent configuration', 'You are the StarCraft II strategist',
                       'You implement Planner', 'OUTPUT CONTRACT — Single agent',
                       'OUTPUT CONTRACT — Planner', 'OUTPUT CONTRACT — Coding'):
            self.assertIn(marker, text)

    def test_followups_inherit_the_arm_and_skip_the_postmortem(self):
        for ablation, fixture in (('no_postmortem', ModelFixture()), ('no_critic', ModelFixture()),
                                  ('single_agent', SoloFixture())):
            with self.subTest(ablation=ablation):
                rd = self.round(ablation, 'round-' + ablation)
                self.assertEqual(drive(rd, fixture)['status'], 'READY_FOR_MATCHES')
                run = make_batch(rd, self.base / ('matches-' + ablation))
                child = pipeline.after_matches(rd, run, self.base / ('next-' + ablation), 'hatchery-build-retry')
                meta, state = read(child / 'ROUND.json'), read(child / 'STATE.json')
                self.assertEqual(meta['ablation'], ablation)
                self.assertEqual(meta['initial_task'], 'solo' if ablation == 'single_agent' else 'plan')
                self.assertEqual(state['next_role'], 'solo_agent' if ablation == 'single_agent' else 'planner_agent')
                self.assertEqual(read(child / 'shared_input/request.json')['task'], 'plan')

    def test_no_postmortem_keeps_the_pre_game_review(self):
        rd = self.round('no_postmortem')
        fixture = ModelFixture()
        self.assertEqual(drive(rd, fixture)['status'], 'READY_FOR_MATCHES')
        self.assertEqual([c[0] for c in fixture.calls], ['planner_agent', 'coding_agent', 'critic_agent'])
        self.assertEqual(read(rd / 'ADMISSION.json')['critic_call'], '003-critic_agent')


class InterruptionTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.addCleanup(self.temporary.cleanup)
        self.base = Path(self.temporary.name)

    def test_interrupted_call_reruns_alone_and_keeps_completed_calls(self):
        rd = pipeline.init_round(source_input(self.base / 'source'), self.base / 'round')

        class Interrupting(ModelFixture):
            armed = True

            def __call__(self, directory, meta, profile):
                if profile['name'] == 'coding_agent' and self.armed:
                    self.armed = False
                    self.calls.append(('coding_agent', 'killed', directory))
                    raise KeyboardInterrupt  # the process dies before CALL.json, like a machine restart
                return super().__call__(directory, meta, profile)
        fixture = Interrupting()
        with self.assertRaises(KeyboardInterrupt):
            drive(rd, fixture)
        self.assertEqual(pipeline.run_round(rd, transport=fixture)['status'], 'INTERRUPTED')
        state = pipeline.resume_interrupted(rd)
        self.assertEqual((state['status'], state['calls']), ('READY', ['001-planner_agent']))
        self.assertEqual(drive(rd, fixture)['status'], 'READY_FOR_MATCHES')
        self.assertEqual([c[0] for c in fixture.calls], ['planner_agent', 'coding_agent', 'coding_agent', 'critic_agent'])
        self.assertEqual(read(rd / 'STATE.json')['calls'], ['001-planner_agent', '002-coding_agent', '003-critic_agent'])
        self.assertEqual(len(list((rd / 'calls').glob('002-coding_agent.interrupted-*'))), 1)


class FailedCallRetryTests(unittest.TestCase):
    def test_timed_out_call_reruns_in_place_and_keeps_the_plan(self):
        with tempfile.TemporaryDirectory() as temporary:
            base = Path(temporary)
            rd = pipeline.init_round(source_input(base / 'source'), base / 'round')

            class TimingOut(ModelFixture):
                armed = True

                def __call__(self, directory, meta, profile):
                    result = super().__call__(directory, meta, profile)
                    if profile['name'] == 'coding_agent' and self.armed:
                        self.armed = False
                        return {**result, 'returncode': 15, 'timed_out': True}
                    return result
            fixture = TimingOut()
            self.assertEqual(drive(rd, fixture)['status'], 'CALL_FAILED')
            state = pipeline.retry_failed_call(rd)
            self.assertEqual((state['status'], state['calls'], state['next_role']),
                             ('READY', ['001-planner_agent'], 'coding_agent'))
            self.assertEqual(drive(rd, fixture)['status'], 'READY_FOR_MATCHES')
            self.assertEqual([c[0] for c in fixture.calls],
                             ['planner_agent', 'coding_agent', 'coding_agent', 'critic_agent'])
            self.assertEqual(len(list((rd / 'calls').glob('002-coding_agent.failed-*'))), 1)
            with self.assertRaises(ValueError):
                pipeline.retry_failed_call(rd)


class ProtocolTests(unittest.TestCase):
    PROTOCOL = {'review_gate': 'high_only', 'lenient_empty_lists': True}

    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.addCleanup(self.temporary.cleanup)
        self.base = Path(self.temporary.name)
        self.source = source_input(self.base / 'source')

    def medium_issue_review(self):
        from agents.v3.tests.fixtures import issue, review
        return review([issue('gas-1', 'coding_agent', 'correctness', 'medium')])

    def test_strict_gate_repairs_a_medium_correctness_issue(self):
        rd = pipeline.init_round(self.source, self.base / 'strict')
        fixture = ModelFixture([self.medium_issue_review()])
        state = drive(rd, fixture)
        self.assertEqual(state['status'], 'REPAIR_LIMIT')
        self.assertNotIn('protocol', read(rd / 'ROUND.json'))

    def test_high_only_gate_admits_with_medium_issue_and_tells_the_critic(self):
        rd = pipeline.init_round(self.source, self.base / 'high', protocol=self.PROTOCOL)
        seen = []

        def capture(directory, meta, profile):
            seen.append((profile['name'], profile['developer_instructions']))
            return fixture(directory, meta, profile)
        fixture = ModelFixture([self.medium_issue_review()])
        self.assertEqual(drive(rd, capture)['status'], 'READY_FOR_MATCHES')
        critic = [text for name, text in seen if name == 'critic_agent']
        self.assertTrue(critic and 'REVIEW GATE FOR THIS ROUND: high_only' in critic[0])
        self.assertFalse(any('REVIEW GATE' in text for name, text in seen if name != 'critic_agent'))
        context = read(rd / 'calls/001-planner_agent/input/strategy_context.json')
        self.assertEqual(context['protocol']['review_gate'], 'high_only')

    def test_high_only_gate_still_blocks_high_severity(self):
        from agents.v3.tests.fixtures import issue, review
        rd = pipeline.init_round(self.source, self.base / 'high-block', protocol=self.PROTOCOL)
        state = drive(rd, ModelFixture([review([issue('crash-1', 'coding_agent', 'correctness', 'high')])]))
        self.assertEqual(state['status'], 'REPAIR_LIMIT')

    def test_lenient_lists_accept_null_only_under_the_protocol(self):
        def null_gaps(role, task, directory, fixture):
            if role == 'planner_agent':
                plan = read(directory / 'output/plan.json')
                plan['strategy']['capability_gaps'] = None
                plan['strategy']['build_order'][0]['prerequisites'] = None
                write(directory / 'output/plan.json', plan, replace=True)
        strict = pipeline.init_round(self.source, self.base / 'strict-null')
        self.assertEqual(drive(strict, ModelFixture(customize=null_gaps))['status'], 'CALL_FAILED')
        lenient = pipeline.init_round(self.source, self.base / 'lenient-null', protocol=self.PROTOCOL)
        self.assertEqual(drive(lenient, ModelFixture(customize=null_gaps))['status'], 'READY_FOR_MATCHES')

    def test_version_note_reaches_the_roles(self):
        protocol = {**self.PROTOCOL, 'version_note': 'Starting workers 8 -> 12.'}
        for name, given in (('note', protocol), ('no-note', self.PROTOCOL)):
            rd = pipeline.init_round(self.source, self.base / name, protocol=given, ablation='single_agent')
            directory = pipeline.prepare_call(rd, read(rd / 'STATE.json'), read(rd / 'ROUND.json'))
            context = read(directory / 'input/strategy_context.json')
            self.assertEqual(context.get('version_note'), given.get('version_note'))
            self.assertNotIn('version_note', context['protocol'])
            self.assertEqual('version_note' in (directory / 'TASK.md').read_text(encoding='utf-8'), given is protocol)
        with self.assertRaisesRegex(ValueError, 'version_note'):
            pipeline.init_round(self.source, self.base / 'bad-note', protocol={'version_note': 12})

    def test_protocol_is_inherited_and_validated(self):
        with self.assertRaises(ValueError):
            pipeline.init_round(self.source, self.base / 'bad', protocol={'review_gate': 'lenient'})
        rd = pipeline.init_round(self.source, self.base / 'parent', protocol=self.PROTOCOL, ablation='no_critic')
        self.assertEqual(drive(rd, ModelFixture())['status'], 'READY_FOR_MATCHES')
        run = make_batch(rd, self.base / 'matches')
        child = pipeline.after_matches(rd, run, self.base / 'next', 'hatchery-build-retry')
        self.assertEqual(read(child / 'ROUND.json')['protocol'], self.PROTOCOL)

    def test_retain_parent_and_time_limit_reach_planner_only(self):
        for bad in ({'retain_parent': 'yes'}, {'game_time_limit_seconds': 30}, {'game_time_limit_seconds': 2400.0}):
            with self.assertRaises(ValueError):
                pipeline.init_round(self.source, self.base / 'bad-retain', protocol=bad)
        protocol = {**self.PROTOCOL, 'retain_parent': True, 'game_time_limit_seconds': 2400}
        rd = pipeline.init_round(self.source, self.base / 'retain', protocol=protocol)
        seen = []

        def capture(directory, meta, profile):
            seen.append((profile['name'], profile['developer_instructions']))
            return fixture(directory, meta, profile)
        fixture = ModelFixture()
        self.assertEqual(drive(rd, capture)['status'], 'READY_FOR_MATCHES')
        self.assertTrue(all(('PARENT RETENTION FOR THIS ROUND' in text) == (name == 'planner_agent')
                            for name, text in seen))
        context = read(rd / 'calls/001-planner_agent/input/strategy_context.json')
        self.assertEqual(context['protocol']['game_time_limit_seconds'], 2400)

    def test_match_config_carries_the_time_limit_into_the_cache_key(self):
        from agents.v3 import result_cache
        from agents.v3.matches import validate_config
        fake_map = self.base / 'AcropolisLE.SC2Map'
        fake_map.write_bytes(b'map')
        base = {'map_path': str(fake_map), 'sc2path': str(self.base), 'seeds': [700400001]}
        default, long_ = validate_config(base), validate_config({**base, 'game_time_limit_seconds': 2400})
        self.assertEqual((default['game_time_limit_seconds'], long_['game_time_limit_seconds']), (1200, 2400))
        identity = {'bundle_sha256': 'x'}
        self.assertNotEqual(result_cache.key_fields(default, identity, 1, {}), result_cache.key_fields(long_, identity, 1, {}))
        with self.assertRaises(ValueError):
            validate_config({**base, 'game_time_limit_seconds': 10})


class InputBytecodeTests(unittest.TestCase):
    def test_bytecode_written_into_input_is_removed_but_other_edits_still_fail(self):
        with tempfile.TemporaryDirectory() as temporary:
            base = Path(temporary)

            def compile_input(role, task, directory, fixture):
                if role == 'critic_agent':  # like `python -B -m py_compile input/candidate/policy.py`
                    cache = directory / 'input/candidate/__pycache__'
                    cache.mkdir(parents=True, exist_ok=True)
                    (cache / 'policy.cpython-311.pyc').write_bytes(b'bytecode')
            rd = pipeline.init_round(source_input(base / 'source'), base / 'pyc')
            self.assertEqual(drive(rd, ModelFixture(customize=compile_input))['status'], 'READY_FOR_MATCHES')
            call = read(rd / 'calls/003-critic_agent/CALL.json')
            self.assertEqual(call['removed_input_bytecode'], ['candidate/__pycache__/policy.cpython-311.pyc'])
            self.assertFalse((rd / 'calls/003-critic_agent/input/candidate/__pycache__').exists())

            # A .pyc already in the frozen input (copied with an earlier handoff) may be rewritten by py_compile.
            source = source_input(base / 'source-pyc')
            (source / 'evidence/candidate/__pycache__').mkdir(parents=True)
            (source / 'evidence/candidate/__pycache__/policy.cpython-311.pyc').write_bytes(b'old bytecode')
            rd = pipeline.init_round(source, base / 'pyc-rewrite')

            def rewrite_pyc(role, task, directory, fixture):
                if role == 'critic_agent':
                    (directory / 'input/evidence/candidate/__pycache__/policy.cpython-311.pyc').write_bytes(b'new bytecode')
            self.assertEqual(drive(rd, ModelFixture(customize=rewrite_pyc))['status'], 'READY_FOR_MATCHES')

            def edit_input(role, task, directory, fixture):
                if role == 'critic_agent':
                    path = directory / 'input/candidate/policy.py'
                    path.write_text(path.read_text(encoding='utf-8') + '\n# edited\n', encoding='utf-8')
            rd = pipeline.init_round(source_input(base / 'source2'), base / 'edit')
            self.assertEqual(drive(rd, ModelFixture(customize=edit_input))['status'], 'CALL_FAILED')


class SlotTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.addCleanup(self.temporary.cleanup)
        self.dir = Path(self.temporary.name)

    def test_second_holder_waits_for_release(self):
        order = []

        def second():
            with sc2_slot('second', directory=self.dir, poll=.02):
                order.append('second')
        with sc2_slot('first', directory=self.dir, poll=.02):
            self.assertEqual(holder(self.dir)['owner'], 'first')
            thread = threading.Thread(target=second)
            thread.start()
            time.sleep(.15)
            order.append('first')
        thread.join(5)
        self.assertEqual(order, ['first', 'second'])
        self.assertIsNone(holder(self.dir))

    def test_ordinary_holder_yields_to_priority_waiter_and_stale_lock_is_cleared(self):
        (self.dir / 'SC2_SLOT.lock').write_text(json.dumps({'pid': 2**22 + 12345, 'owner': 'dead'}), encoding='utf-8')
        want = self.dir / 'SC2_SLOT.want-x'
        want.write_text(json.dumps({'pid': os.getpid(), 'owner': 'ablation'}), encoding='utf-8')
        got = []

        def ordinary():
            with sc2_slot('eval', directory=self.dir, poll=.02):
                got.append('eval')
        thread = threading.Thread(target=ordinary)
        thread.start()
        time.sleep(.15)
        self.assertEqual(got, [])
        want.unlink()
        thread.join(5)
        self.assertEqual(got, ['eval'])


class PoolOrderTests(unittest.TestCase):
    def test_pool_defaults_to_the_configured_arms(self):
        import run_ablation
        self.assertEqual(run_ablation.default_order({'arms': {'single_agent': {}, 'full': {}}}), ['full', 'single_agent'])
        four = {'arms': {'no_postmortem': {}, 'no_critic': {}, 'single_agent': {}, 'full': {}}}
        self.assertEqual(run_ablation.default_order(four), ['full', 'single_agent', 'no_critic', 'no_postmortem'])


if __name__ == '__main__':
    unittest.main()
