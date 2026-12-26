"""Claude Code backend: claude -p stream translation, round wiring and the access scan, offline only."""
import hashlib
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest import mock

from agents.v3 import pipeline
from agents.v3.storage import read
from agents.v3.tests.fixtures import source_input

MODEL = 'claude-opus-5-5'
PLAN = {'agent_name': 'planner_agent', 'decision': 'no_change', 'evidence': [], 'hypothesis': 'fixture',
        'changes': [], 'measurable_predictions': [], 'regression_risks': [], 'boundaries': []}


def stream(directory, model=MODEL, result=None):
    """A synthetic claude -p stream: one Bash command, one Write, a final message and the result."""
    usage = {'input_tokens': 4, 'cache_creation_input_tokens': 100, 'cache_read_input_tokens': 900,
             'output_tokens': 50, 'output_tokens_details': {'thinking_tokens': 20}}
    return [
        {'type': 'system', 'subtype': 'init', 'session_id': 'session-1', 'model': model,
         'tools': list(pipeline.CLAUDE_TOOLS), 'mcp_servers': [], 'claude_code_version': '9.9.9'},
        {'type': 'assistant', 'message': {'model': model, 'content': [
            {'type': 'tool_use', 'id': 't1', 'name': 'Bash', 'input': {'command': 'python -B -c "print(1)"'}}]}},
        {'type': 'user', 'message': {'content': [
            {'type': 'tool_result', 'tool_use_id': 't1', 'content': '1', 'is_error': False}]}},
        {'type': 'assistant', 'message': {'model': model, 'content': [
            {'type': 'tool_use', 'id': 't2', 'name': 'Write',
             'input': {'file_path': str(Path(directory) / 'output/plan.json'), 'content': '{}'}}]}},
        {'type': 'user', 'message': {'content': [
            {'type': 'tool_result', 'tool_use_id': 't2', 'content': [{'type': 'text', 'text': 'File created'}]}]}},
        {'type': 'rate_limit_event', 'rate_limit_info': {'status': 'allowed', 'rateLimitType': 'seven_day'}},
        {'type': 'assistant', 'message': {'model': model, 'content': [{'type': 'text', 'text': 'Done.'}]}},
        result or {'type': 'result', 'subtype': 'success', 'is_error': False, 'num_turns': 3,
                   'total_cost_usd': 0.5, 'duration_api_ms': 1000, 'usage': usage}]


def fake_cli(path, events, returncode=0, write_plan=True):
    """A stand-in for `claude`: checks the call shape, writes the handoff and prints the given stream."""
    path.write_text(
        'import json,os,sys\nfrom pathlib import Path\n'
        "assert 'CLAUDE_EFFORT' not in os.environ and os.environ['CLAUDE_CODE_DISABLE_AUTO_MEMORY']=='1'\n"
        "assert os.environ['CLAUDE_CODE_DISABLE_BACKGROUND_TASKS']=='1'\n"
        'args=sys.argv[1:]\nprompt=sys.stdin.read()\n'
        "assert args[0]=='-p' and '--restricted' in args and '--safe-mode' in args, args\n"
        "developer=Path(args[args.index('--append-system-prompt-file')+1]).read_text(encoding='utf-8')\n"
        "assert 'Planner' in developer and 'TASK' in prompt.upper(), 'instructions or task missing'\n"
        f'if {write_plan!r}:\n'
        f"    Path('output/plan.json').write_text(json.dumps({PLAN!r}),encoding='utf-8')\n"
        "    Path('output/response.md').write_text('Synthetic claude fixture',encoding='utf-8')\n"
        "    Path('output/tool_journal.json').write_text('[]',encoding='utf-8')\n"
        f'for event in {events!r}:\n'
        '    print(json.dumps(event),flush=True)\n'
        f'sys.exit({returncode})\n', encoding='utf-8')
    return [sys.executable, str(path)]


class TranslationTests(unittest.TestCase):
    def test_stream_becomes_codex_events_with_cumulative_usage(self):
        directory = Path(tempfile.gettempdir()) / 'call'
        translator = pipeline.ClaudeEvents(directory)
        events = [e for raw in stream(directory) for e in translator.translate(raw)] + translator.finish()
        kinds = [(e['type'], (e.get('item') or {}).get('type')) for e in events]
        self.assertEqual(kinds, [('thread.started', None), ('item.started', 'command_execution'),
                                 ('item.completed', 'command_execution'), ('item.started', 'file_change'),
                                 ('item.completed', 'file_change'), ('item.completed', 'agent_message'),
                                 ('turn.completed', None)])
        command = events[2]['item']
        self.assertEqual((command['command'], command['aggregated_output'], command['exit_code']),
                         ('python -B -c "print(1)"', '1', 0))
        self.assertEqual(events[4]['item']['changes'], [{'path': str(directory / 'output/plan.json'), 'kind': 'add'}])
        self.assertEqual(events[-1]['usage'], {'input_tokens': 1004, 'cached_input_tokens': 900, 'output_tokens': 50,
                                               'reasoning_output_tokens': 20, 'cache_creation_input_tokens': 100})
        self.assertEqual(translator.models, {MODEL})

    def test_error_result_rejected_limit_and_retries_are_reported(self):
        translator = pipeline.ClaudeEvents(Path('.'))
        retry = translator.translate({'type': 'system', 'subtype': 'api_retry', 'error': 'overloaded_error'})
        limit = translator.translate({'type': 'rate_limit_event', 'rate_limit_info': {'status': 'rejected'}})
        translator.translate({'type': 'result', 'subtype': 'success', 'is_error': True,
                              'result': "You've hit your limit", 'usage': {}})
        failed = translator.finish()
        self.assertEqual([e['type'] for e in retry + limit + failed], ['error', 'error', 'turn.failed'])
        self.assertIn('hit your limit', failed[0]['error']['message'])

    def test_project_docs_follow_codex_order_from_repository_root(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            (root / '.git').mkdir()
            (root / 'AGENTS.md').write_text('root rules', encoding='utf-8')
            (root / 'sub').mkdir()
            (root / 'sub/AGENTS.md').write_text('sub rules', encoding='utf-8')
            call = root / 'sub/calls/x'
            call.mkdir(parents=True)
            docs = pipeline.project_docs(call)
            self.assertIn(f'AGENTS.md instructions for {call.resolve()}', docs)
            self.assertLess(docs.index('root rules'), docs.index('sub rules'))
            self.assertEqual(pipeline.project_docs(Path(temporary).parent), '')


class RoundTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.addCleanup(self.temporary.cleanup)
        self.base = Path(self.temporary.name)
        self.source = source_input(self.base / 'source')

    def round(self, events, name='round', returncode=0, write_plan=True):
        command = fake_cli(self.base / (name + ' cli.py'), events, returncode, write_plan)
        return pipeline.init_round(self.source, self.base / name, cli_command=command, model=MODEL,
                                   backend='claude')

    def test_backend_and_model_id_are_validated_and_frozen(self):
        with self.assertRaisesRegex(ValueError, 'backend'):
            pipeline.init_round(self.source, self.base / 'a', backend='gemini')
        with self.assertRaisesRegex(ValueError, 'full model id'):
            pipeline.init_round(self.source, self.base / 'b', backend='claude', model='opus')
        meta = read(pipeline.init_round(self.source, self.base / 'c', backend='claude', model=MODEL) / 'ROUND.json')
        self.assertEqual((meta['backend'], meta['model']), ('claude', MODEL))
        self.assertNotIn('backend', read(pipeline.init_round(self.source, self.base / 'd') / 'ROUND.json'))

    def test_claude_call_runs_through_the_unchanged_round_workflow(self):
        rd = self.round(stream(self.base / 'round' / 'calls' / '001-planner_agent'))
        # A launching Claude Code session's variables are not inherited by the role call.
        with mock.patch.dict('os.environ', {'CLAUDE_EFFORT': 'max'}):
            state = pipeline.run_round(rd)
        self.assertEqual(state['status'], 'WAITING_ACCESS_REVIEW')
        directory = rd / 'calls' / state['active']
        launch, call = read(directory / 'LAUNCH.json'), read(directory / 'CALL.json')
        self.assertEqual(launch['backend'], 'claude')
        self.assertIn('--restricted', launch['argv'])
        self.assertTrue(call['completed'], call['errors'])
        self.assertEqual(call['thread_ids'], ['session-1'])
        self.assertEqual(call['usage_records'][0]['output_tokens'], 50)
        self.assertEqual(call['provider_model_attestation'], [MODEL])
        self.assertTrue((directory / 'CLAUDE_EVENTS.jsonl').exists() and (directory / 'DEVELOPER.md').exists())
        pipeline.record_access(rd, state['active'], 'allow', 'Synthetic claude call inspected')
        self.assertEqual(pipeline.run_round(rd)['status'], 'NO_CHANGE')

    def test_project_notes_can_be_kept_out_of_the_prompt(self):
        (self.base / '.git').mkdir()
        (self.base / 'AGENTS.md').write_text('team notes', encoding='utf-8')
        for name, protocol, included in (('with', None, True), ('without', {'project_notes': False}, False)):
            command = fake_cli(self.base / (name + ' cli.py'), stream(self.base / 'x'))
            rd = pipeline.init_round(self.source, self.base / name, cli_command=command, model=MODEL,
                                     backend='claude', protocol=protocol)
            directory = rd / 'calls' / pipeline.run_round(rd)['active']
            launch, task = read(directory / 'LAUNCH.json'), (directory / 'TASK.md').read_text(encoding='utf-8')
            notes = pipeline.project_docs(directory)
            self.assertIn('team notes', notes)
            self.assertEqual(launch['project_notes'], included)
            self.assertEqual(launch['prompt_sha256'],
                             hashlib.sha256(((notes if included else '') + task).encode('utf-8')).hexdigest())
            self.assertNotIn('project_notes', json.dumps(read(directory / 'input/strategy_context.json')))
        with self.assertRaisesRegex(ValueError, 'project_notes'):
            pipeline.init_round(self.source, self.base / 'bad', backend='claude', model=MODEL,
                                protocol={'project_notes': 'no'})

    def test_a_different_served_model_fails_the_call(self):
        rd = self.round(stream(self.base / 'x', model='claude-haiku-5-5'))
        state = pipeline.run_round(rd)
        call = read(rd / 'calls' / state['active'] / 'CALL.json')
        self.assertFalse(call['completed'])
        self.assertIn('Model mismatch', call['error'])

    def test_usage_limit_is_recognized_for_the_wait_and_rerun(self):
        import run_ablation
        failed = {'type': 'result', 'subtype': 'success', 'is_error': True, 'usage': {},
                  'result': "You've hit your limit · resets 5pm"}
        rd = self.round(stream(self.base / 'x', result=failed), returncode=1, write_plan=False)
        state = pipeline.run_round(rd)
        self.assertEqual(state['status'], 'CALL_FAILED')
        self.assertRegex(run_ablation.call_error_text(rd, state['active']), run_ablation.USAGE_LIMIT)


def msys(path):
    """Git Bash spelling of a Windows path: C:/x -> /c/x."""
    posix = Path(path).resolve().as_posix()
    return '/' + posix[0].lower() + posix[2:]


class ScanTests(unittest.TestCase):
    def test_scan_checks_claude_tool_paths_and_unexpected_tools(self):
        import run_ablation
        with tempfile.TemporaryDirectory() as temporary:
            rd = Path(temporary) / 'round'
            directory = rd / 'calls' / '001-solo_agent'
            (directory / 'output').mkdir(parents=True)
            outside = Path(temporary) / 'outside.txt'
            outside.write_text('x', encoding='utf-8')
            # Claude Code's own oversized-output files: this session's are allowed, another session's are not.
            own, other = (Path(temporary) / 'claude/abc' / name / 'tasks/x.output' for name in ('sess-1', 'sess-2'))
            for path in (own, other):
                path.parent.mkdir(parents=True)
                path.write_text('x', encoding='utf-8')
            translator = pipeline.ClaudeEvents(directory)
            raw = [{'type': 'system', 'subtype': 'init', 'session_id': 'sess-1', 'model': MODEL}]
            for number, (tool, arguments) in enumerate([
                    ('Read', {'file_path': str(directory / 'input/a.txt')}),
                    ('Write', {'file_path': str(directory / 'output/policy.py'), 'content': ''}),
                    ('Read', {'file_path': str(outside)}),
                    ('Write', {'file_path': str(outside), 'content': ''}),
                    ('WebFetch', {'url': 'https://example.com'}),
                    ('Bash', {'command': f'cat "{own.as_posix()}"'}),
                    ('Bash', {'command': f'cat "{other.as_posix()}"'}),
                    # Git Bash drive spelling: the call's own directory is fine, a file outside it is flagged.
                    ('Bash', {'command': f'ls {msys(directory)}/output'}),
                    ('Bash', {'command': f'cat {msys(outside)}'})]):
                raw += [{'type': 'assistant', 'message': {'model': MODEL, 'content': [
                            {'type': 'tool_use', 'id': f't{number}', 'name': tool, 'input': arguments}]}},
                        {'type': 'user', 'message': {'content': [
                            {'type': 'tool_result', 'tool_use_id': f't{number}', 'content': 'ok'}]}}]
            events = [e for event in raw for e in translator.translate(event)]
            (directory / 'EVENTS.jsonl').write_text(''.join(json.dumps(e) + '\n' for e in events), encoding='utf-8')
            with mock.patch('tempfile.gettempdir', return_value=temporary):
                allowed, _, flags = run_ablation.scan_call(rd, '001-solo_agent', {})
            self.assertFalse(allowed)
            self.assertEqual(len(flags), 5, flags)
            self.assertTrue(any(f.startswith('command: path outside') and 'outside.txt' in f for f in flags), flags)
            self.assertTrue(any('sess-2' in f for f in flags) and not any('sess-1' in f for f in flags), flags)
            self.assertTrue(any(f.startswith('Read: path outside') for f in flags), flags)
            self.assertTrue(any(f.startswith('file change outside OUTPUT') for f in flags), flags)
            self.assertIn('tool used: WebFetch', flags)


if __name__ == '__main__':
    unittest.main()
