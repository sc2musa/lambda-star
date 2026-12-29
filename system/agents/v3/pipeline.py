"""Versioned, resumable workflow. Rework creates fresh calls; old evidence stays immutable."""
from pathlib import Path
import hashlib
import json
import os
import re
import shutil
import signal
import subprocess
import sys
import time
import tomllib

from .contracts import ABLATIONS, CALL_ROLES, CRITIC_FREE, EVIDENCE_LEVELS, INTERFACE_FILES, PROTOCOL_KEYS, REVIEW_GATES, ROLES, bundle_identity, historical_resolutions, implementation_review, mechanical, next_issue_id, review_issue_context, review_route, validate_output
from .storage import inside, inventory, locked, name, now, read, require, sha, write
from .evaluation import METRIC_DEFINITIONS, evaluate_comparison, evaluate_dual_track, selection_rule
from .strategy_contracts import STRATEGY_CONTRACT

HERE = Path(__file__).resolve().parent
BASE = {'API.md', 'code_policy.py', 'feedback.json', 'ids.json', 'parent/policy.py',
        'parent/root.json', 'previous_attempts.json', 'request.json'}
PROTOCOL_SCOPE = ('Frozen round protocol. review_gate=high_only: only critical/high Critic issues block admission; '
                  'medium/low issues are recorded as nonblocking feedback for later rounds. lenient_empty_lists: '
                  'null is accepted where an optional list may be empty (prefer []). game_time_limit_seconds: '
                  'comparison and held-out games end at this game time; a game still running then is a time limit. '
                  'retain_parent: the plan keeps parent behavior the evidence shows working and changes what it '
                  'shows failing (see the Planner instructions).')
RETAIN_PARENT = '''PARENT RETENTION FOR THIS ROUND
The plan still covers every area of your instructions. For each area, state whether it retains or
changes the parent's behavior. Retain parent behavior that the games show working (for example an
opening that is not punished, or economy and production that reach the planned supply) and change what
the evidence shows failing, citing the postmortem finding, digest or replay line behind each change. A
change to an area without an observed failure needs evidence that the area limits winning; preference
for another feasible strategy is not a reason. When a failure spans several areas, change them together:
this rule forbids discarding working parts, not a complete-game plan.'''
OUTCOMES_ONLY = '''EVIDENCE FOR THIS ROUND: outcomes only
feedback.json records how each game ended and how long it lasted, not how it was played. There are no traces,
replays, digests or game metrics. Instructions that refer to them (read_trace.py, replay_report.py,
state_growth.py, digest and replay files, live failure states) do not apply. Where a contract asks for evidence,
cite game results, the code or StarCraft II knowledge, and say which of them it is. success_criteria is still
required; its results are not reported back.
sample_observations.jsonl holds single observations, one JSON object per line, from an unrelated game against a
weaker opponent. They show the observation format and let you test that the program runs. They are not a record
of the listed games.'''
HIGH_ONLY_GATE = '''REVIEW GATE FOR THIS ROUND: high_only
Only critical and high severity issues block admission; medium and low issues are recorded as nonblocking
feedback and do not stop the candidate from playing. Rate severity by expected effect on winning games:
high means the candidate is likely to lose or fail games because of it. Do not inflate severities to force
a repair, and keep approve for a candidate without critical/high issues even when medium issues remain.'''
# What each ablated arm's roles are told about the workflow they are part of (strategy_context.workflow).
WORKFLOWS = {
    'no_postmortem': {'ablation': 'no_postmortem', 'agents': ['planner_agent', 'coding_agent', 'critic_agent'],
                      'scope': 'Critic reviews candidates before games but writes no post-game analysis. '
                               'Planner works from feedback.json and the supplied traces directly.'},
    'no_critic': {'ablation': 'no_critic', 'agents': ['planner_agent', 'coding_agent'],
                  'scope': 'There is no Critic. A candidate that loads and passes the mechanical checks enters games '
                           'without review; Planner works from feedback.json and the supplied traces directly.'},
    'single_agent': {'ablation': 'single_agent', 'agents': ['solo_agent'],
                     'scope': 'One agent plans and implements in the same call. There is no Critic; a candidate '
                              'that loads and passes the mechanical checks enters games without review.'},
}


def default_cli():
    executable = shutil.which('codex')
    if executable and os.name == 'nt':
        script = Path(executable).parent / 'node_modules/@openai/codex/bin/codex.js'
        node = shutil.which('node')
        if script.is_file() and node:
            return [node, str(script)]
    return [executable or 'codex']


BACKENDS = ('codex', 'claude')


def default_claude_cli():
    return [shutil.which('claude') or 'claude']


def default_command(backend):
    return default_claude_cli() if backend == 'claude' else default_cli()


MATCH_CONTEXT_KEYS = ('game_version', 'map_name', 'opponent', 'game_step', 'game_time_limit_seconds')


def match_context(config):
    """What the roles may know about the scheduled games: no seeds, paths or cache locations.

    A cross-race config (seed_races) adds opponent_races, the number of computer games per race; a mixed-level
    config (seed_difficulties) adds opponent_difficulties, the number of computer games per difficulty.
    """
    context = {'game_version': config['game_version'], 'map_name': Path(config['map_path']).name,
               'opponent': config['opponent'], 'game_step': config['game_step'],
               'game_time_limit_seconds': config['game_time_limit_seconds']}
    if config.get('seed_races') is not None:
        from .races import race_counts
        context['opponent_races'] = race_counts(config)
    if config.get('seed_difficulties') is not None:
        from .races import difficulty_counts
        context['opponent_difficulties'] = difficulty_counts(config)
        # The config's single difficulty is not what the games use; name the per-game mix instead.
        context['opponent'] = {**config['opponent'], 'id': 'builtin_' + config['opponent']['race'].lower() + '_per_game',
                               'difficulty': 'per game, see opponent_difficulties'}
    return context


def difficulty_text(context):
    """The computer difficulty of the scheduled games for the roles' strategy context."""
    if not context:
        return 'not scheduled in this round'
    levels = context.get('opponent_difficulties')
    if not levels:
        return context['opponent']['difficulty']
    counts = ', '.join(f'{level} {n}' for level, n in levels.items())
    return (f'per game ({counts} computer games, increasing strength); each game result names its '
            'opponent_difficulty. One policy plays all of them and cannot see the difficulty.')


def opponent_race_text(context):
    """The computer race(s) of the scheduled games for the roles' strategy context."""
    races = (context or {}).get('opponent_races')
    if not races:
        return 'Zerg'
    counts = ', '.join(f'{race} {n}' for race, n in races.items())
    return (f'per game ({counts} computer games); each game result names its opponent_race. One policy plays all '
            'of them and cannot see the race before scouting it.')


def inherited_match_context(meta):
    if meta.get('match_config'):
        return match_context(meta['match_config'])
    return meta.get('match_context')


def sources():
    return {p.relative_to(HERE).as_posix(): sha(p) for p in sorted(HERE.rglob('*'))
            if p.is_file() and p.suffix in ('.py', '.toml') and 'tests' not in p.parts}


def init_round(source, rd, *, max_repairs=2, cli_command=None, model='gpt-6-astra',
               reasoning='high', timeout=1200, postmortem=False, match_config=None, followup=None,
               league_dir=None, selection_mode=None, time_limit_tie=False, ablation=None, protocol=None,
               backend='codex', match_context=None, min_selfplay_games=None, net_improvement=False):
    source, rd = Path(source).resolve(), Path(rd).resolve()
    # Informational only (the roles' next_match); unlike match_config it never makes run_workflow play games.
    require(match_context is None or (isinstance(match_context, dict)
                                      and set(MATCH_CONTEXT_KEYS) <= set(match_context)
                                      <= set(MATCH_CONTEXT_KEYS) | {'opponent_races', 'opponent_difficulties'}
                                      and isinstance(match_context['opponent'], dict)),
            'match_context needs ' + ', '.join(MATCH_CONTEXT_KEYS))
    require(backend in BACKENDS, 'backend must be one of ' + ', '.join(BACKENDS))
    # The model's own messages are checked against this name, so an alias such as "opus" cannot be used.
    require(backend != 'claude' or (isinstance(model, str) and re.fullmatch(r'claude-[a-z0-9-]+', model)),
            'The claude backend needs a full model id such as claude-opus-5-5')
    require(protocol is None or (isinstance(protocol, dict) and set(protocol) <= PROTOCOL_KEYS
                                 and protocol.get('review_gate', 'strict') in REVIEW_GATES
                                 and type(protocol.get('lenient_empty_lists', False)) is bool
                                 and type(protocol.get('retain_parent', False)) is bool
                                 and type(protocol.get('project_notes', True)) is bool
                                 and protocol.get('evidence', 'full') in EVIDENCE_LEVELS
                                 and isinstance(protocol.get('version_note', ''), str)
                                 and type(protocol.get('game_time_limit_seconds', 1200)) is int
                                 and 60 <= protocol.get('game_time_limit_seconds', 1200) <= 7200),
            'protocol may set review_gate (strict|high_only), lenient_empty_lists (bool), retain_parent (bool), '
            'project_notes (bool), evidence (full|outcomes), version_note (text) and game_time_limit_seconds (60..7200)')
    require(ablation is None or ablation in ABLATIONS, 'Unknown ablation; use one of ' + ', '.join(ABLATIONS))
    ablation = None if ablation == 'full' else ablation
    # Ablated arms never run the Critic post-game analysis.
    require(not (ablation and postmortem), 'Ablated rounds have no Critic postmortem')
    require(not rd.exists() and not rd.is_relative_to(source), 'Use a fresh round outside source input')
    files = inventory(source)
    require(BASE <= set(files), 'Eight base input files are required')
    from .contracts import RUNTIME
    require(sha(source / 'code_policy.py') == sha(RUNTIME / 'sc2_zvz/code_policy.py'),
            'Agent policy API must match the actual runtime checker')
    require(all(f in BASE or f in ('read_trace.py', 'state_growth.py', 'replay_report.py') or f.startswith('evidence/') for f in files),
            'Unexpected input (including held-out data)')
    require(type(max_repairs) is int and 0 <= max_repairs <= 5, 'max_repairs must be 0..5')
    require(type(timeout) is int and 1 <= timeout <= 21600, 'Invalid call timeout')
    if selection_mode is None:
        selection_mode = 'dual_track' if league_dir is not None else 'computer_only'
    require(selection_mode in ('computer_only', 'dual_track'), 'Invalid selection_mode')
    league_path = None
    if league_dir is not None:
        from .league import verify_league
        league_path = str(Path(league_dir).resolve())
        verify_league(league_path)
    if postmortem:
        require('evidence/index.json' in files and 'read_trace.py' in files, 'Postmortem needs actual trace evidence')
    request = read(source / 'request.json')
    name(request['candidate_id'])
    require(request['candidate_id'] != read(source / 'parent/root.json')['name'], 'Candidate needs a new identity')
    context = request.get('repair_context')
    repair_owner = None
    require(context is None or ablation is None, 'Recovery rounds use the full workflow')
    if context is not None:
        require(isinstance(context, dict) and {'plan', 'candidate', 'review'} <= set(context)
                <= {'plan', 'candidate', 'review', 'postmortem', 'draft'}, 'Invalid repair_context')
        require(max_repairs >= 1, 'Recovery needs a repair budget')
        for relative in context.values():
            require(isinstance(relative, str) and relative.startswith('evidence/'), 'Repair context must be frozen evidence')
            inside(source, relative)
        original_plan = inside(source, context['plan'])
        validate_output('planner_agent', 'postmortem' if (original_plan / 'postmortem.json').exists() else 'plan',
                        original_plan, source)
        candidate_dir = inside(source, context['candidate'])
        proposal = validate_output('coding_agent', 'implement', candidate_dir, source)
        repair_review = read(inside(source, context['review']))
        if proposal['decision'] == 'candidate':
            mechanical(candidate_dir, source / 'parent', request['candidate_id'])
            require(repair_review.get('agent_name') == 'critic_agent', 'Recovery review must name critic_agent')
            require('draft' not in context, 'An executable candidate cannot be replaced by an unrelated draft')
        else:
            require(repair_review.get('agent_name') == 'implementation_checker'
                    and repair_review.get('proposal_sha256') == sha(candidate_dir / 'proposal.json'),
                    'Implementation recovery must bind the failed proposal')
            if context.get('draft'):
                draft = inside(source, context['draft'])
                require(inventory(draft) == repair_review.get('draft_sha256')
                        and set(inventory(draft)) == {'policy.py', 'root.json'},
                        'Recovered draft binding changed')
                require(not (candidate_dir / 'policy.py').exists(), 'Do not replace an existing candidate draft')
        repair_owner = review_route(repair_review, historical_resolved=historical_resolutions(source))
        require(repair_owner in ('planner_agent', 'coding_agent'), 'Recovery needs an actionable repair review')
        if context.get('postmortem'):
            from .contracts import validate_postmortem
            from .strategy_contracts import validate_analysis
            report = read(inside(source, context['postmortem']))
            validate_postmortem(report, source, owner='critic_agent')
            validate_analysis(report)
    # A round only runs games when an explicit fresh match configuration was frozen at init.
    if match_config:
        from .matches import validate_config
        match_config = validate_config(match_config)
        require(not match_config.get('league_dir') or match_config['league_dir'] == league_path,
                'Match config league_dir must equal --league-dir')
    if followup:
        require(set(followup) == {'round_dir', 'candidate_id'}, 'followup needs a new round_dir and candidate_id')
        name(followup['candidate_id'])
        require(followup['candidate_id'] not in (request['candidate_id'], read(source / 'parent/root.json')['name']),
                'Followup must differ from both compared policies')
        followup = {**followup, 'round_dir': str(Path(followup['round_dir']).resolve())}
        require(not Path(followup['round_dir']).exists() and Path(followup['round_dir']) != rd,
                'Followup round must be a distinct fresh directory')
    command = cli_command or default_command(backend)
    require(isinstance(command, list) and command and all(isinstance(x, str) and x for x in command),
            'cli_command must be a nonempty argv list')
    rd.mkdir(parents=True)
    shutil.copytree(source, rd / 'shared_input')
    from .python_sc2_reference import build_reference
    write(rd / 'python_sc2_reference.json', build_reference(RUNTIME))
    solo = ablation == 'single_agent'
    first_role = repair_owner or ('solo_agent' if solo else 'critic_agent' if postmortem else 'planner_agent')
    write(rd / 'ROUND.json', {'schema': 'named-agent-round-v3', 'created_utc': now(),
          'candidate_id': request['candidate_id'], 'source_sha256': sources(), 'input_sha256': files,
          'python_sc2_reference_sha256': sha(rd / 'python_sc2_reference.json'),
          'parent_identity': bundle_identity(rd / 'shared_input/parent'),
          'max_repairs': max_repairs,
          'max_role_calls': (1 + max_repairs if solo else 3 * max_repairs if context
                             else (4 if postmortem else 3) + 3 * max_repairs),
          'cli_command': command, 'model': model, 'reasoning': reasoning, 'timeout_seconds': timeout,
          **({'backend': backend} if backend != 'codex' else {}),
          **({'match_context': match_context} if match_context and not match_config else {}),
          'initial_task': ('replan' if repair_owner == 'planner_agent' else 'repair') if context else
                          ('solo' if solo else 'postmortem' if postmortem else 'plan'),
          'repair_context': context, 'match_config': match_config,
          'followup': followup,
          'selection_mode': selection_mode,
          'league_dir': league_path,
          'selection_rule': selection_rule(selection_mode, time_limit_tie=bool(time_limit_tie),
                                           min_selfplay_games=min_selfplay_games,
                                           net_improvement=bool(net_improvement)),
          **({'ablation': ablation} if ablation else {}),
          **({'protocol': protocol} if protocol else {}),
          'automatic_promotion': False, 'realtime': False})
    write(rd / 'STATE.json', {'status': 'READY', 'next_role': first_role,
          'next_task': read(rd / 'ROUND.json')['initial_task'], 'revision': 1 if context else 0, 'calls': [],
          'active': None, 'planner': None, 'postmortem': None, 'coding': None, 'critic': None,
          'prior_review': ('shared_input/' + context['review']) if context else None})
    return rd


def verify_round(rd):
    meta = read(rd / 'ROUND.json')
    require(meta['schema'] == 'named-agent-round-v3', 'Not a v3 round')
    # source_sha256 is recorded for provenance only; editing workflow code must not block existing rounds.
    require(meta['input_sha256'] == inventory(rd / 'shared_input'), 'Shared input changed after freeze')
    if 'python_sc2_reference_sha256' in meta:
        require(meta['python_sc2_reference_sha256'] == sha(rd / 'python_sc2_reference.json'),
                'Frozen python-sc2 reference changed')
    return meta


def _call_artifacts(rd, call_id):
    directory = inside(rd, 'calls/' + name(call_id))
    call = read(directory / 'CALL.json')
    require(read(directory / 'INPUT.json')['round_sha256'] == sha(rd / 'ROUND.json'), 'Round settings changed')
    require(call['input_sha256'] == inventory(directory / 'input'), 'Call input changed')
    require(call['output_sha256'] == inventory(directory / 'output'), 'Call output changed')
    require(call['events_sha256'] == sha(directory / 'EVENTS.jsonl'), 'Call events changed')
    require(call['task_sha256'] == sha(directory / 'TASK.md')
            and call['input_ref_sha256'] == sha(directory / 'INPUT.json'), 'Call bindings changed')
    return directory, call


def checked_call(rd, call_id, *, access=True):
    directory, call = _call_artifacts(rd, call_id)
    if call.get('completed') is not True:
        path = directory / 'REVALIDATION.json'
        require(path.exists(), 'Role call failed')
        receipt = read(path)
        require(receipt.get('validated') is True and receipt['original_call_sha256'] == sha(directory / 'CALL.json'),
                'Invalid call revalidation')
    if access:
        audit = read(directory / 'ACCESS_REVIEW.json')
        require(audit['decision'] == 'allow' and audit['call_sha256'] == sha(directory / 'CALL.json'),
                'Missing or invalid access review')
    return call


def _validate_finished_output(directory, call):
    require(call.get('returncode') == 0 and not call.get('timed_out') and not call.get('error'),
            'Only a successfully executed call can be revalidated')
    events = [json.loads(line) for line in (directory / 'EVENTS.jsonl').read_text(encoding='utf-8').splitlines()]
    require(sum(e.get('type') == 'turn.completed' for e in events) == 1
            and not any(e.get('type') == 'turn.failed' for e in events), 'Model execution did not complete cleanly')
    previous = directory / 'input/prior_review/review.json'
    validate_output(call['role'], call['task'], directory / 'output', directory / 'input',
                    previous=read(previous) if previous.exists() else None)


def revalidate_review(rd, notes):
    """Accept a finished call whose output only failed an outdated contract check; no new model call."""
    rd = Path(rd).resolve()
    require(isinstance(notes, str) and notes.strip(), 'Revalidation explanation required')
    with locked(rd):
        state = read(rd / 'STATE.json')
        require(state['status'] == 'CALL_FAILED' and state['active'], 'Expected a failed active call')
        directory, call = _call_artifacts(rd, state['active'])
        require(call.get('completed') is False, 'Original call was not failed')
        _validate_finished_output(directory, call)
        write(directory / 'REVALIDATION.json', {'schema': 'finished-call-revalidation-v2', 'utc': now(),
              'validated': True, 'notes': notes, 'original_call_sha256': sha(directory / 'CALL.json'),
              'original_errors': call.get('errors'), 'new_model_calls': 0})
        state['status'] = 'WAITING_ACCESS_REVIEW'
        write(rd / 'STATE.json', state, replace=True)
        return state


def record_access(rd, call_id, decision, notes):
    rd = Path(rd).resolve()
    require(decision in ('allow', 'deny') and isinstance(notes, str) and notes.strip(), 'Access decision and notes required')
    with locked(rd):
        verify_round(rd)
        checked_call(rd, call_id, access=False)
        directory = rd / 'calls' / name(call_id)
        write(directory / 'ACCESS_REVIEW.json', {'decision': decision, 'notes': notes,
              'utc': now(), 'call_sha256': sha(directory / 'CALL.json')})


def keep_outcomes_only(inputs):
    """Reduce a call input to the outcome and length of every game (protocol.evidence = outcomes).

    Programs, plans and pair scores of earlier attempts stay: they are the attempt history, not a game record.
    """
    feedback = read(inputs / 'feedback.json')
    feedback['matches'] = [
        {**{key: match.get(key) for key in ('match_id', 'version_id', 'seed', 'classification',
                                            'engine_outcome_by_player', 'error')},
         'game_seconds': ((match.get('diagnostics') or {}).get('last_observation') or {}).get('game_seconds')}
        for match in feedback.get('matches', [])]
    for key in ('index', 'digest', 'metric_definitions'):
        feedback.pop(key, None)
    history = read(inputs / 'previous_attempts.json')
    for holder in (feedback, *history):
        if isinstance(holder.get('evaluation'), dict):
            holder['evaluation'].pop('prediction_results', None)
    write(inputs / 'feedback.json', feedback, replace=True)
    write(inputs / 'previous_attempts.json', history, replace=True)
    for path in (inputs / 'evidence').iterdir() if (inputs / 'evidence').exists() else ():
        if path.is_dir() and path.name != 'policies':
            shutil.rmtree(path)
        elif path.is_file() and path.name != 'compared_plan.json':
            path.unlink()
    for filename in ('read_trace.py', 'replay_report.py', 'state_growth.py'):
        (inputs / filename).unlink(missing_ok=True)
    shutil.copyfile(HERE / 'sample_observations.jsonl', inputs / 'sample_observations.jsonl')


def prepare_call(rd, state, meta):
    role, task = state['next_role'], state['next_task']
    for call_id in state['calls']:
        checked_call(rd, call_id)
    require(role in CALL_ROLES and len(state['calls']) < meta['max_role_calls'], 'Model call budget exhausted')
    call_id = f'{len(state["calls"])+1:03d}-{role}'
    directory = rd / 'calls' / call_id
    directory.mkdir(parents=True, exist_ok=False)
    inputs = directory / 'input'
    outcomes_only = (meta.get('protocol') or {}).get('evidence') == 'outcomes'
    shutil.copytree(rd / 'shared_input', inputs,
                    ignore=shutil.ignore_patterns('policy-player-*', 'clips.json') if outcomes_only else None)
    if outcomes_only:
        keep_outcomes_only(inputs)
    (directory / 'output').mkdir()
    shutil.copyfile(rd / 'python_sc2_reference.json', inputs / 'python_sc2_reference.json')
    context = inherited_match_context(meta)
    # Give every role the same current context without exposing seeds, install
    # paths or held-out data. Keep supplied historical feedback byte-for-byte.
    write(inputs / 'strategy_context.json', {
        'schema': 'strategy-context-v1',
        'strategy_contract': STRATEGY_CONTRACT,
        'objective': 'Improve complete-game winning chances; diagnostic metrics do not select the parent.',
        'candidate_id': meta['candidate_id'],
        'editing_parent_id': read(inputs / 'parent/root.json')['name'],
        'next_match': {'scheduled': True, **context} if context else {'scheduled': False, 'opponent': None},
        # The scheduled difficulty, never a placeholder: study rounds once said "Easy" here while playing Harder.
        'match_policy': {'opponent_race': opponent_race_text(context),
                         'difficulty': difficulty_text(context),
                         'build_selection': 'game_default',
                         'scope': 'Current matches specify difficulty only. Historical fixed-build games remain historical evidence.'},
        'selection_rule': meta['selection_rule'],
        'metric_definitions': METRIC_DEFINITIONS,
        'policy_execution': {'resource_limits': 'none',
                             'validation': 'Check the policy API, runtime correctness and planned behavior. '
                             'Do not impose source, AST, tree, JSON/state, instruction or intent-count caps.'},
    })
    bindings = {}
    for field, target in (('planner', 'previous_plan' if role == 'planner_agent' else 'planner'),
                          ('coding', 'candidate')):
        if state[field]:
            checked_call(rd, state[field])
            old = rd / 'calls' / state[field]
            # Bytecode caches from the previous role's checks are not part of the handoff.
            shutil.copytree(old / 'output', inputs / target, ignore=shutil.ignore_patterns('__pycache__', '*.pyc'))
            bindings[state[field]] = sha(old / 'CALL.json')
        elif meta.get('repair_context'):
            key = 'plan' if field == 'planner' else 'candidate'
            shutil.copytree(inside(inputs, meta['repair_context'][key]), inputs / target)
            if field == 'coding' and meta['repair_context'].get('draft'):
                original_draft = inside(inputs, meta['repair_context']['draft'])
                for filename in ('policy.py', 'root.json'):
                    shutil.copyfile(original_draft / filename, inputs / target / filename)
                bindings['recovered_draft'] = inventory(original_draft)
    if state['postmortem']:
        # Critic's match analysis stays independent of successive Planner plans.
        report_call = checked_call(rd, state['postmortem'])
        require(report_call['role'] == 'critic_agent' and report_call['task'] == 'postmortem',
                'Postmortem must originate from the reviewed diagnostic call')
        original = rd / 'calls' / state['postmortem']
        (inputs / 'postmortem').mkdir()
        shutil.copyfile(original / 'output/postmortem.json', inputs / 'postmortem/postmortem.json')
        bindings[state['postmortem']] = sha(original / 'CALL.json')
    elif meta.get('repair_context'):
        relative = meta['repair_context'].get('postmortem')
        original = (inside(inputs, relative) if relative else
                    inside(inputs, meta['repair_context']['plan']) / 'postmortem.json')
        if original.exists():
            (inputs / 'postmortem').mkdir()
            shutil.copyfile(original, inputs / 'postmortem/postmortem.json')
            bindings['recovered_postmortem'] = sha(original)
    if state['prior_review']:
        previous = inside(rd, state['prior_review'])
        (inputs / 'prior_review').mkdir()
        shutil.copyfile(previous, inputs / 'prior_review/review.json')
        bindings['prior_review'] = sha(previous)
    strategy_context = read(inputs / 'strategy_context.json')
    strategy_context['review_issue_context'] = review_issue_context(inputs)
    if meta.get('ablation'):
        strategy_context['workflow'] = WORKFLOWS[meta['ablation']]
    if meta.get('protocol'):
        strategy_context['protocol'] = {**{k: v for k, v in meta['protocol'].items()
                                           if k not in ('project_notes', 'version_note')},
                                        'scope': PROTOCOL_SCOPE + (
                                            ' evidence=outcomes: only the result and length of each game are supplied.'
                                            if meta['protocol'].get('evidence') == 'outcomes' else '')}
    # the runs on 5.0.17: the start policy comes from another game version; the roles get the official changes.
    version_note = (meta.get('protocol') or {}).get('version_note')
    if version_note:
        strategy_context['version_note'] = version_note
    if meta.get('league_dir'):
        from .league import league_summary
        strategy_context['league_context'] = league_summary(meta['league_dir'])
    write(inputs / 'strategy_context.json', strategy_context, replace=True)
    write(directory / 'INPUT.json', {'role': role, 'task': task, 'revision': state['revision'],
          'round_sha256': sha(rd / 'ROUND.json'), 'input_sha256': inventory(inputs), 'upstream': bindings})
    message = (f'Agent: {role}\nTask: {task}\nRevision: {state["revision"]}\n'
               f'INPUT: {inputs}\nOUTPUT: {directory / "output"}\nPython: {sys.executable}\n'
               f'Prepared UTC: {now()}\nCall time limit: {meta["timeout_seconds"]} seconds\n'
               'Read the role instructions and assigned task. Preserve all prior evidence.\n'
               'Read INPUT/strategy_context.json for current match settings and metric definitions; historical feedback is not the next match configuration.\n'
               + ('The game version has changed since the parent was written: see version_note in INPUT/strategy_context.json.\n'
                  if version_note else '') +
               'Run Python with -B; frozen inputs must not receive bytecode caches.\n'
               'No SC2 or other agent calls. A postmortem must inspect the supplied actual traces.\n')
    (directory / 'TASK.md').write_text(message, encoding='utf-8', newline='\n')
    state.update(active=call_id, status='CALL_RUNNING')
    state['calls'].append(call_id)
    write(rd / 'STATE.json', state, replace=True)  # Reserve the call before process launch.
    return directory


def _stop(proc):
    if proc.poll() is not None:
        return
    if os.name == 'nt':
        try:
            import psutil
            root = psutil.Process(proc.pid)
            targets = [*root.children(recursive=True), root]
            for child in targets:
                try:
                    child.kill()
                except psutil.Error:
                    pass
            psutil.wait_procs(targets, timeout=5)
        except Exception:
            try:
                subprocess.run(['taskkill', '/PID', str(proc.pid), '/T', '/F'], capture_output=True, timeout=15)
            except (OSError, subprocess.SubprocessError):
                pass
        if proc.poll() is None:
            proc.kill()
    else:
        os.killpg(proc.pid, signal.SIGTERM)
    try:
        proc.wait(timeout=10)
    except subprocess.TimeoutExpired:
        if os.name == 'nt':
            proc.kill()
        else:
            os.killpg(proc.pid, signal.SIGKILL)
        proc.wait(timeout=10)


def model_provider_overrides():
    """--ignore-user-config drops the user's model provider; pass only that part through.

    Codex otherwise falls back to api.openai.com even when the user routes it elsewhere.
    Credentials stay in CODEX_HOME/auth.json, which Codex reads regardless.
    """
    home = Path(os.environ.get('CODEX_HOME') or Path.home() / '.codex')
    try:
        config = tomllib.loads((home / 'config.toml').read_text(encoding='utf-8'))
    except (OSError, tomllib.TOMLDecodeError):
        return []
    name = config.get('model_provider')
    if not isinstance(name, str) or name == 'openai':
        return []
    overrides = ['-c', 'model_provider=' + json.dumps(name)]
    for key, value in (config.get('model_providers') or {}).get(name, {}).items():
        if isinstance(value, (str, bool, int, float)):
            overrides += ['-c', f'model_providers.{name}.{key}=' + json.dumps(value)]
    return overrides


def cli_transport(directory, meta, profile):
    if meta.get('backend') == 'claude':
        return claude_transport(directory, meta, profile)
    argv = [*meta['cli_command'], 'exec', '--ignore-user-config', '--ephemeral', '--skip-git-repo-check',
            '--sandbox', 'workspace-write', '--model', meta['model'], *model_provider_overrides(),
            '-c', 'model_reasoning_effort=' + json.dumps(meta['reasoning']),
            '-c', 'approval_policy="never"',
            '-c', 'developer_instructions=' + json.dumps(profile['developer_instructions']),
            '--disable', 'multi_agent', '--disable', 'plugins', '--disable', 'remote_plugin',
            '--disable', 'skill_search', '--enable', 'skip_host_skill_discovery', '--json', '--color', 'never',
            '--cd', str(directory), '-']
    if os.name == 'nt':
        # --ignore-user-config also drops [windows].sandbox. Select the native
        # isolated implementation explicitly; retain workspace-write/no network.
        argv[-1:-1] = ['-c', 'windows.sandbox="elevated"']
    started = time.monotonic()
    write(directory / 'LAUNCH.json', {'utc': now(), 'argv': argv, 'reserved': True})
    proc, error, timed_out, rc = None, None, False, None
    with (directory / 'EVENTS.jsonl').open('xb') as out, (directory / 'STDERR.log').open('xb') as err:
        try:
            options = ({'creationflags': subprocess.CREATE_NEW_PROCESS_GROUP | subprocess.CREATE_NO_WINDOW}
                       if os.name == 'nt' else {'start_new_session': True})
            env = {**os.environ, 'PYTHONDONTWRITEBYTECODE': '1', 'PYTHONUTF8': '1'}
            proc = subprocess.Popen(argv, stdin=subprocess.PIPE, stdout=out, stderr=err, env=env, **options)
            write(directory / 'PROCESS.json', {'pid': proc.pid, 'utc': now()})
            proc.communicate((directory / 'TASK.md').read_bytes(), timeout=meta['timeout_seconds'])
        except subprocess.TimeoutExpired:
            timed_out = True
        except Exception as exc:
            error = repr(exc)
        finally:
            if proc is not None:
                _stop(proc)
                rc = proc.returncode
    return {'returncode': rc, 'timed_out': timed_out, 'error': error,
            'elapsed_seconds': time.monotonic() - started}


# ---------------------------------------------------------------- Claude Code backend
# The same role call through `claude -p`. Its stream is kept verbatim in CLAUDE_EVENTS.jsonl and translated into the
# Codex event shapes in EVENTS.jsonl, so call validation, usage accounting and the access scan stay backend-neutral.
CLAUDE_TOOLS = ('Bash', 'PowerShell', 'Read', 'Write', 'Edit', 'Glob', 'Grep')
SHELL_TOOLS = ('Bash', 'PowerShell')
EDIT_TOOLS = ('Write', 'Edit', 'NotebookEdit')


def project_docs(directory):
    """AGENTS.md files from the repository root down to the call directory, as Codex supplies them."""
    directory = Path(directory).resolve()
    chain = [directory, *directory.parents]
    root = next((d for d in chain if (d / '.git').exists()), None)
    if root is None:
        return ''
    texts = [(d / 'AGENTS.md').read_text(encoding='utf-8') for d in reversed(chain[:chain.index(root) + 1])
             if (d / 'AGENTS.md').is_file()]
    if not texts:
        return ''
    return (f'# AGENTS.md instructions for {directory}\n\n<INSTRUCTIONS>\n' + '\n\n'.join(texts)
            + '\n</INSTRUCTIONS>\n\n')


def claude_argv(meta, developer_file):
    tools = ','.join(CLAUDE_TOOLS)
    # --restricted ignores user/project settings and confines the file tools to the working directory; --safe-mode
    # drops CLAUDE.md, memory, skills, plugins and hooks; no MCP servers, subagents, web tools or fallback model.
    return [*meta['cli_command'], '-p', '--model', meta['model'], '--effort', meta['reasoning'],
            '--output-format', 'stream-json', '--verbose', '--restricted', '--safe-mode', '--strict-mcp-config',
            '--disable-slash-commands', '--no-session-persistence',
            '--settings', json.dumps({'includeGitInstructions': False}),
            '--tools', tools, '--allowedTools', tools, '--permission-mode', 'dontAsk', '--permission-prompts', 'none',
            '--append-system-prompt-file', str(developer_file)]


def _result_text(content):
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        return '\n'.join(b.get('text', '') for b in content if isinstance(b, dict) and b.get('type') == 'text')
    return ''


def claude_usage(usage):
    """Codex usage fields: cached input and reasoning output are subsets of input and output."""
    cached = usage.get('cache_read_input_tokens') or 0
    created = usage.get('cache_creation_input_tokens') or 0
    return {'input_tokens': (usage.get('input_tokens') or 0) + cached + created, 'cached_input_tokens': cached,
            'output_tokens': usage.get('output_tokens') or 0,
            'reasoning_output_tokens': (usage.get('output_tokens_details') or {}).get('thinking_tokens') or 0,
            'cache_creation_input_tokens': created}


class ClaudeEvents:
    """Translates one `claude -p --output-format stream-json` stream into Codex exec --json events."""

    def __init__(self, directory):
        self.directory = Path(directory)
        self.pending, self.models, self.sessions, self.results = {}, set(), [], []

    def _path(self, value):
        path = Path(value or '')
        return str(path if path.is_absolute() else self.directory / path)

    def _item(self, tool_id, tool, arguments, result):
        done = result is not None
        failed = bool(done and result.get('is_error'))
        status = ('failed' if failed else 'completed') if done else 'in_progress'
        if tool in SHELL_TOOLS:
            item = {'type': 'command_execution', 'shell': tool, 'command': arguments.get('command') or '',
                    'status': status}
            if done:
                item.update(aggregated_output=_result_text(result.get('content')), exit_code=1 if failed else 0)
        elif tool in EDIT_TOOLS:
            path = arguments.get('file_path') or arguments.get('notebook_path')
            item = {'type': 'file_change', 'tool': tool, 'status': status,
                    'changes': [{'path': self._path(path), 'kind': 'add' if tool == 'Write' else 'update'}]}
        else:
            item = {'type': 'tool_call', 'tool': tool, 'arguments': arguments, 'status': status}
            if done and failed:
                item['error'] = _result_text(result.get('content'))[:2000]
        return {'id': tool_id, **item}

    def translate(self, event):
        kind = event.get('type')
        if kind == 'system':
            subtype = str(event.get('subtype') or '')
            if subtype == 'init':
                if event.get('session_id') in self.sessions:
                    return []
                self.sessions.append(event.get('session_id'))
                return [{'type': 'thread.started', 'thread_id': event.get('session_id'), 'model': event.get('model'),
                         'tools': event.get('tools'), 'mcp_servers': event.get('mcp_servers'),
                         'claude_code_version': event.get('claude_code_version')}]
            if subtype == 'permission_denied':
                return [{'type': 'item.completed', 'item': {'type': 'permission_denied', 'tool': event.get('tool_name'),
                                                            'message': event.get('message')}}]
            if 'retry' in subtype or 'error' in subtype:
                return [{'type': 'error', 'message': 'Reconnecting... ' + json.dumps(event, ensure_ascii=False)[:2000]}]
            return []
        if kind == 'rate_limit_event':
            info = event.get('rate_limit_info') or {}
            if info.get('status') not in (None, 'allowed', 'allowed_warning'):
                return [{'type': 'error', 'message': 'usage limit: ' + json.dumps(info, ensure_ascii=False)}]
            return []
        if kind == 'assistant':
            message = event.get('message') or {}
            if message.get('model'):
                self.models.add(message['model'])
            out = []
            for block in message.get('content') or []:
                if block.get('type') == 'text' and block.get('text', '').strip():
                    out.append({'type': 'item.completed', 'item': {'type': 'agent_message', 'text': block['text']}})
                elif block.get('type') == 'tool_use':
                    arguments = block.get('input') if isinstance(block.get('input'), dict) else {}
                    self.pending[block.get('id')] = (block.get('name'), arguments)
                    out.append({'type': 'item.started', 'item': self._item(block.get('id'), block.get('name'),
                                                                           arguments, None)})
            return out
        if kind == 'user':
            out = []
            content = (event.get('message') or {}).get('content')
            for block in content if isinstance(content, list) else []:
                if isinstance(block, dict) and block.get('type') == 'tool_result':
                    tool, arguments = self.pending.pop(block.get('tool_use_id'), ('unknown', {}))
                    out.append({'type': 'item.completed', 'item': self._item(block.get('tool_use_id'), tool,
                                                                             arguments, block)})
            return out
        if kind == 'result':
            self.results.append(event)
        return []

    def finish(self):
        """One turn outcome from the last result: its usage is cumulative over the whole call."""
        if not self.results:
            return []
        last = self.results[-1]
        if last.get('subtype') == 'success' and not last.get('is_error'):
            return [{'type': 'turn.completed', 'usage': claude_usage(last.get('usage') or {}),
                     'total_cost_usd': last.get('total_cost_usd'), 'num_turns': last.get('num_turns'),
                     'duration_api_ms': last.get('duration_api_ms')}]
        return [{'type': 'turn.failed', 'error': {'message': str(last.get('result') or last.get('subtype')),
                                                  'api_error_status': last.get('api_error_status'),
                                                  'terminal_reason': last.get('terminal_reason')}}]


def reader_alive(reader):
    return reader is not None and reader.is_alive()


def claude_transport(directory, meta, profile):
    import threading
    developer = directory / 'DEVELOPER.md'
    developer.write_bytes(profile['developer_instructions'].encode('utf-8'))
    argv = claude_argv(meta, developer)
    notes = project_docs(directory) if (meta.get('protocol') or {}).get('project_notes', True) else ''
    prompt = (notes + (directory / 'TASK.md').read_text(encoding='utf-8')).encode('utf-8')
    started = time.monotonic()
    write(directory / 'LAUNCH.json', {'utc': now(), 'argv': argv, 'reserved': True, 'backend': 'claude',
                                      'developer_sha256': sha(developer),
                                      'prompt_sha256': hashlib.sha256(prompt).hexdigest(),
                                      'project_notes': bool(notes)})
    translator, lock = ClaudeEvents(directory), threading.Lock()
    proc, reader, error, timed_out, rc = None, None, None, False, None
    with (directory / 'EVENTS.jsonl').open('xb') as out, (directory / 'CLAUDE_EVENTS.jsonl').open('xb') as raw, \
            (directory / 'STDERR.log').open('xb') as err:
        def emit(events):
            with lock:
                for event in events:
                    out.write(json.dumps(event, ensure_ascii=False).encode('utf-8') + b'\n')
                out.flush()

        def pump(stream):
            for line in stream:
                raw.write(line)
                raw.flush()
                try:
                    event = json.loads(line)
                except ValueError:
                    continue
                if isinstance(event, dict):
                    emit(translator.translate(event))

        try:
            options = ({'creationflags': subprocess.CREATE_NEW_PROCESS_GROUP | subprocess.CREATE_NO_WINDOW}
                       if os.name == 'nt' else {'start_new_session': True})
            # A launching Claude Code session exports its own variables (effort, session, messaging socket);
            # the role call must not inherit them.
            env = {key: value for key, value in os.environ.items()
                   if not key.upper().startswith('CLAUDE') or key.upper() == 'CLAUDE_CONFIG_DIR'}
            # No background commands: they could outlive the call, as Codex's synchronous commands cannot.
            env.update({'PYTHONDONTWRITEBYTECODE': '1', 'PYTHONUTF8': '1', 'DISABLE_AUTOUPDATER': '1',
                        'CLAUDE_CODE_DISABLE_AUTO_MEMORY': '1', 'CLAUDE_CODE_DISABLE_GIT_INSTRUCTIONS': '1',
                        'CLAUDE_CODE_DISABLE_BACKGROUND_TASKS': '1'})
            proc = subprocess.Popen(argv, cwd=directory, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=err,
                                    env=env, **options)
            write(directory / 'PROCESS.json', {'pid': proc.pid, 'utc': now()})
            reader = threading.Thread(target=pump, args=(proc.stdout,), daemon=True)
            reader.start()
            proc.stdin.write(prompt)
            proc.stdin.close()
            proc.wait(timeout=meta['timeout_seconds'])
        except subprocess.TimeoutExpired:
            timed_out = True
        except Exception as exc:
            error = repr(exc)
        finally:
            if proc is not None:
                _stop(proc)
                rc = proc.returncode
            if reader is not None:
                reader.join(timeout=30)
            if proc is not None and not reader_alive(reader):
                proc.stdout.close()
            emit(translator.finish())
    models = sorted(translator.models)
    if not error and not timed_out and models and models != [meta['model']]:
        error = f'Model mismatch: configured {meta["model"]}, served {models}'
    return {'returncode': rc, 'timed_out': timed_out, 'error': error,
            'elapsed_seconds': time.monotonic() - started, 'provider_model_attestation': models,
            'raw_events_sha256': sha(directory / 'CLAUDE_EVENTS.jsonl')}


def invoke(rd, directory, meta, transport):
    inp = read(directory / 'INPUT.json')
    profile = tomllib.loads((HERE / 'roles' / (inp['role'] + '.toml')).read_text(encoding='utf-8'))
    require(profile['name'] == inp['role'], 'Role profile mismatch')
    common = tomllib.loads((HERE / 'roles/common.toml').read_text(encoding='utf-8'))
    contracts = tomllib.loads((HERE / 'roles/output_contracts.toml').read_text(encoding='utf-8'))
    contract_key = 'postmortem' if inp['task'] == 'postmortem' else inp['role']
    parts = [common['developer_instructions'], profile['developer_instructions']]
    if inp['role'] == 'solo_agent':
        # The solo agent receives both roles' unchanged instructions and contracts after its own preamble.
        for role in ('planner_agent', 'coding_agent'):
            parts.append(tomllib.loads((HERE / 'roles' / (role + '.toml')).read_text(encoding='utf-8'))
                         ['developer_instructions'])
        parts += [contracts['solo_agent'], contracts['planner_agent'], contracts['coding_agent']]
    else:
        parts.append(contracts[contract_key])
    if (meta.get('protocol') or {}).get('review_gate') == 'high_only' and inp['role'] == 'critic_agent' \
            and inp['task'] != 'postmortem':
        parts.append(HIGH_ONLY_GATE)
    if (meta.get('protocol') or {}).get('retain_parent') and inp['role'] in ('planner_agent', 'solo_agent'):
        parts.append(RETAIN_PARENT)
    if (meta.get('protocol') or {}).get('evidence') == 'outcomes':
        parts.append(OUTCOMES_ONLY)
    profile['developer_instructions'] = '\n\n'.join(parts)
    bound = {str(p): sha(p) for p in (directory / 'TASK.md', directory / 'INPUT.json', rd / 'STATE.json', rd / 'ROUND.json')}
    result = {'returncode': None, 'timed_out': False}
    errors, usage, threads, removed_bytecode = [], [], [], []
    try:
        result = transport(directory, meta, profile)
        events = []
        with (directory / 'EVENTS.jsonl').open(encoding='utf-8') as stream:
            for line in stream:
                event = json.loads(line)
                require(isinstance(event, dict) and isinstance(event.get('type'), str), 'Malformed model event')
                events.append(event)
                if event['type'] == 'thread.started':
                    threads.append(event['thread_id'])
                if event['type'] == 'turn.completed':
                    usage.append(event['usage'])
        require(not any(e['type'] == 'turn.failed' for e in events), 'Model turn failed')
        require(len(threads) == len(usage) == 1 and all(isinstance(u, dict) for u in usage), 'Missing actual call usage/thread')
        require(all(sha(Path(path)) == value for path, value in bound.items()), 'Control/input bindings changed during role')
        removed_bytecode = drop_new_bytecode(directory / 'input', inp['input_sha256'])
        require(without_bytecode(inventory(directory / 'input')) == without_bytecode(inp['input_sha256']),
                'Input modified during role')
        verify_round(rd)
        previous = read(directory / 'input/prior_review/review.json') if (directory / 'input/prior_review').exists() else None
        validate_output(inp['role'], inp['task'], directory / 'output', directory / 'input', previous=previous)
    except Exception as exc:
        errors.append(str(exc))
    ok = result.get('returncode') == 0 and not result.get('timed_out') and not result.get('error') and not errors
    call = {'schema': 'named-agent-call-v3', 'completed': ok, 'utc': now(), **result,
            'role': inp['role'], 'task': inp['task'], 'errors': errors, 'usage_records': usage,
            'thread_ids': threads, 'model_configured': meta['model'],
            'provider_model_attestation': result.get('provider_model_attestation'),
            'input_sha256': inventory(directory / 'input'), 'output_sha256': inventory(directory / 'output'),
            'events_sha256': sha(directory / 'EVENTS.jsonl') if (directory / 'EVENTS.jsonl').exists() else None,
            'task_sha256': bound[str(directory / 'TASK.md')], 'input_ref_sha256': bound[str(directory / 'INPUT.json')],
            'manual_access_review_required': True,
            'token_accounting': 'cached input and reasoning output are subsets, not additional totals'}
    if removed_bytecode:
        call['removed_input_bytecode'] = removed_bytecode
    write(directory / 'CALL.json', call)
    return call


def without_bytecode(files):
    """An inventory without __pycache__/*.pyc entries: bytecode is derived and never part of a frozen input."""
    return {path: digest for path, digest in files.items()
            if not (path.endswith('.pyc') and '__pycache__/' in path)}


def drop_new_bytecode(inputs, frozen):
    """Remove bytecode caches a call wrote into its frozen input (py_compile writes them even with -B).

    Only __pycache__/*.pyc files absent from the frozen inventory are removed; any other change still fails
    the input check. Returns the removed relative paths, recorded in CALL.json.
    """
    inputs, removed = Path(inputs), []
    for path in sorted(inputs.rglob('*.pyc')):
        relative = path.relative_to(inputs).as_posix()
        if path.parent.name == '__pycache__' and relative not in frozen:
            path.unlink()
            removed.append(relative)
    for folder in sorted(inputs.rglob('__pycache__'), reverse=True):
        if folder.is_dir() and not any(folder.iterdir()):
            folder.rmdir()
    return removed


def _rework(state, meta, owner):
    if state['revision'] >= meta['max_repairs']:
        state.update(status='REPAIR_LIMIT', active=None)
    else:
        state.update(status='READY', active=None, revision=state['revision'] + 1,
                     next_role=owner, next_task='replan' if owner == 'planner_agent' else 'repair')


def evaluated_policies(rd):
    """Policies the previous round played (its parent and candidate), frozen under shared_input/evidence/policies."""
    root = rd / 'shared_input/evidence/policies'
    return {p.name: p for p in sorted(root.iterdir()) if (p / 'policy.py').is_file()} if root.is_dir() else {}


def _admit(rd, state, meta, critic_call):
    """Admit the latest Coding/solo candidate; critic_call is None only in Critic-free ablation arms."""
    coder = rd / 'calls' / state['coding']
    checked_call(rd, state['coding'])
    check = mechanical(coder / 'output', rd / 'shared_input/parent', meta['candidate_id'], evaluated_policies(rd))
    admitted = rd / 'admitted'
    admitted.mkdir(exist_ok=False)
    for filename in ('policy.py', 'root.json'):
        shutil.copyfile(coder / 'output' / filename, admitted / filename)
    admission = {'schema': 'named-agent-admission-v3', 'candidate_id': meta['candidate_id'],
                 'identity': check['identity'], 'revision': state['revision'], 'eligible_for_games': True,
                 'critic_call': critic_call}
    if critic_call is None:
        require(meta.get('ablation') in CRITIC_FREE, 'Only Critic-free ablation arms admit without review')
        admission.update(critic_call_sha256=None, review_sha256=None, automatic_promotion=False,
                         critic_revalidation_sha256=None, admitted_by='mechanical_checker',
                         ablation=meta['ablation'], coding_call=state['coding'],
                         coding_call_sha256=sha(coder / 'CALL.json'))
    else:
        review = rd / 'calls' / critic_call
        admission.update(critic_call_sha256=sha(review / 'CALL.json'), review_sha256=sha(review / 'output/review.json'),
                         automatic_promotion=False,
                         critic_revalidation_sha256=sha(review / 'REVALIDATION.json')
                         if (review / 'REVALIDATION.json').exists() else None)
    write(rd / 'ADMISSION.json', admission)
    state.update(status='READY_FOR_MATCHES', active=None)


def check_admission(rd, admission):
    """The admitting call is intact and access-reviewed: the Critic, or Coding/solo in Critic-free arms."""
    rd = Path(rd)
    if admission.get('critic_call'):
        call_id, expected = admission['critic_call'], admission['critic_call_sha256']
    else:
        require(admission.get('admitted_by') == 'mechanical_checker'
                and read(rd / 'ROUND.json').get('ablation') in CRITIC_FREE,
                'Only Critic-free ablation rounds admit without a Critic review')
        call_id, expected = admission['coding_call'], admission['coding_call_sha256']
    checked_call(rd, call_id)
    require(sha(rd / 'calls' / call_id / 'CALL.json') == expected, 'Admission call binding changed')
    return call_id


def advance(rd, state, meta):
    call_id = state['active']
    call = checked_call(rd, call_id)
    directory = rd / 'calls' / call_id
    role, output = call['role'], directory / 'output'
    if role == 'critic_agent' and call['task'] == 'postmortem':
        state['postmortem'] = call_id
        state.update(status='READY', active=None, next_role='planner_agent', next_task='plan')
    elif role == 'planner_agent':
        state['planner'] = call_id
        if read(output / 'plan.json')['decision'] == 'no_change':
            state.update(status='NO_CHANGE', active=None)
        else:
            state.update(status='READY', active=None, next_role='coding_agent',
                         next_task='repair' if state['revision'] else 'implement')
    elif role in ('coding_agent', 'solo_agent'):
        solo = role == 'solo_agent'
        if solo:
            state['planner'] = call_id
            if read(output / 'plan.json')['decision'] == 'no_change':
                state.update(status='NO_CHANGE', active=None)
                return
        state['coding'] = call_id
        proposal = read(output / 'proposal.json')
        if proposal['decision'] in ('needs_repair', 'no_change'):
            previous = read(inside(rd, state['prior_review'])) if state['prior_review'] else None
            review = implementation_review(proposal, state['revision'], sha(output / 'proposal.json'), previous)
            write(directory / 'implementation-review.json', review)
            state['prior_review'] = (directory / 'implementation-review.json').relative_to(rd).as_posix()
            _rework(state, meta, 'solo_agent' if solo else review_route(
                review, previous, gate=(meta.get('protocol') or {}).get('review_gate', 'strict')))
            return
        try:
            result = mechanical(output, rd / 'shared_input/parent', meta['candidate_id'], evaluated_policies(rd))
            write(directory / 'MECHANICAL.json', result)
        except Exception as exc:
            previous = read(inside(rd, state['prior_review'])) if state['prior_review'] else {}
            issue = {'id': next_issue_id(f'mechanical-r{state["revision"]}', previous), 'severity': 'high', 'category': 'correctness',
                     'owner': 'coding_agent', 'blocking': True, 'location': 'policy.py/root.json',
                     'explanation': 'Policy contract loading failed', 'evidence': str(exc)}
            review = {'agent_name': 'mechanical_checker', 'verdict': 'revise', 'plan_alignment': True,
                      'checks': [{'error': str(exc)}], 'issues': [*previous.get('issues', []), issue],
                      'resolved_issues': previous.get('resolved_issues', [])}
            write(directory / 'MECHANICAL.json', {'passed': False, 'error': str(exc)})
            write(directory / 'mechanical-review.json', review)
            state['prior_review'] = (directory / 'mechanical-review.json').relative_to(rd).as_posix()
            _rework(state, meta, 'solo_agent' if solo else 'coding_agent')
            return
        if meta.get('ablation') in CRITIC_FREE:
            _admit(rd, state, meta, None)
        else:
            state.update(status='READY', active=None, next_role='critic_agent', next_task='review')
    else:
        review = read(output / 'review.json')
        previous = read(inside(rd, state['prior_review'])) if state['prior_review'] else None
        route = review_route(review, previous, historical_resolved=historical_resolutions(directory / 'input'),
                             gate=(meta.get('protocol') or {}).get('review_gate', 'strict'))
        state['critic'] = call_id
        state['prior_review'] = (output / 'review.json').relative_to(rd).as_posix()
        if route == 'admit':
            _admit(rd, state, meta, call_id)
        elif route == 'stop':
            state.update(status='REJECTED', active=None)
        else:
            _rework(state, meta, route)


def resume_interrupted(rd):
    """Re-run an interrupted call (its process vanished before CALL.json, e.g. a machine restart).

    The reserved directory has no result and was never reviewed, so it is kept aside as evidence and
    not charged to the call budget; earlier completed calls of the round stay in place.
    """
    rd = Path(rd).resolve()
    with locked(rd):
        verify_round(rd)
        state = read(rd / 'STATE.json')
        require(state['status'] == 'INTERRUPTED' and state['active'], 'Expected an interrupted call')
        call_id = state['active']
        directory = rd / 'calls' / call_id
        require(not (directory / 'CALL.json').exists(), 'A call with a result is not an interruption')
        aside = directory.with_name(f'{call_id}.interrupted-{time.strftime("%Y%m%d-%H%M%S")}')
        directory.rename(aside)
        require(state['calls'][-1] == call_id, 'Interrupted call is not the latest call')
        state['calls'].pop()
        state.setdefault('interrupted_calls', []).append(aside.name)
        state.update(status='READY', active=None, interruption=None)
        write(rd / 'STATE.json', state, replace=True)
        return state


def retry_failed_call(rd):
    """Rerun a failed call (time limit, transport or contract failure) in place; completed calls stay.

    The failed directory is kept aside as evidence and the same role/task is prepared again from the
    round's current state. Callers bound how often this happens (run_ablation: per-generation retries).
    """
    rd = Path(rd).resolve()
    with locked(rd):
        verify_round(rd)
        state = read(rd / 'STATE.json')
        require(state['status'] == 'CALL_FAILED' and state['active'], 'Expected a failed active call')
        call_id = state['active']
        directory = rd / 'calls' / call_id
        require(read(directory / 'CALL.json').get('completed') is False, 'Only a failed call can be rerun')
        require(not (directory / 'REVALIDATION.json').exists(), 'A revalidated call is not failed')
        require(state['calls'][-1] == call_id, 'Failed call is not the latest call')
        aside = directory.with_name(f'{call_id}.failed-{time.strftime("%Y%m%d-%H%M%S")}')
        directory.rename(aside)
        state['calls'].pop()
        state.setdefault('failed_calls', []).append(aside.name)
        state.update(status='READY', active=None)
        write(rd / 'STATE.json', state, replace=True)
        return state


def run_round(rd, *, transport=cli_transport):
    """Resume through repairs until the next existing access-review gate or terminal state."""
    rd = Path(rd).resolve()
    with locked(rd):
        meta = verify_round(rd)
        state = read(rd / 'STATE.json')
        while True:
            if state['status'] == 'READY':
                directory = prepare_call(rd, state, meta)
                call = invoke(rd, directory, meta, transport)
                state['status'] = 'WAITING_ACCESS_REVIEW' if call['completed'] else 'CALL_FAILED'
                write(rd / 'STATE.json', state, replace=True)
            elif state['status'] == 'CALL_RUNNING':
                directory = rd / 'calls' / state['active']
                # An interrupted launch is never silently retried or charged as a clean call.
                if (directory / 'CALL.json').exists():
                    state['status'] = 'WAITING_ACCESS_REVIEW' if read(directory / 'CALL.json')['completed'] else 'CALL_FAILED'
                else:
                    state.update(status='INTERRUPTED', interruption='Inspect reserved call; no automatic duplicate launch')
                write(rd / 'STATE.json', state, replace=True)
            elif state['status'] == 'WAITING_ACCESS_REVIEW':
                audit_path = rd / 'calls' / state['active'] / 'ACCESS_REVIEW.json'
                if not audit_path.exists():
                    return state
                if read(audit_path).get('decision') != 'allow':
                    state['status'] = 'ACCESS_DENIED'
                else:
                    advance(rd, state, meta)
                write(rd / 'STATE.json', state, replace=True)
            else:
                return state


def summarize_selfplay(matches, candidate_id):
    """Candidate-perspective counts; a time-capped or failed game is never a result."""
    games = [m for m in matches if m.get('kind') == 'selfplay']
    counts = {'Victory': 0, 'Defeat': 0, 'Tie': 0, 'unscored': 0}
    rows = []
    for game in games:
        outcome = (game.get('engine_outcome_by_player') or {}).get(game['candidate_slot'])
        scored = game['classification'] in ('normal', 'late_terminal') and outcome in counts
        counts[outcome if scored else 'unscored'] += 1
        rows.append({'match_id': game['match_id'], 'seed': game['seed'], 'players': game['players'],
                     'classification': game['classification'], 'candidate_result': outcome if scored else None})
    return {'schema': 'selfplay-summary-v1', 'candidate_id': candidate_id, 'games': rows,
            'candidate_counts': counts,
            'scope': 'Candidate versus its parent for Critic feedback; never used for parent selection.'}


def after_matches(rd, run_root, next_round, candidate_id):
    """Create a Critic postmortem, then pass its findings to Planner and Coding."""
    from .feedback import package_results
    rd, run_root, next_round = Path(rd).resolve(), Path(run_root).resolve(), Path(next_round).resolve()
    with locked(rd):
        meta = verify_round(rd)
        require(read(rd / 'STATE.json')['status'] == 'READY_FOR_MATCHES', 'A reviewed candidate is required')
        admission = read(rd / 'ADMISSION.json')
        check_admission(rd, admission)
        require(bundle_identity(rd / 'admitted') == admission['identity'], 'Admitted policy changed')
        name(candidate_id)
        require(candidate_id not in (meta['candidate_id'], read(rd / 'shared_input/parent/root.json')['name']),
                'Next round needs an ID distinct from both compared policies')
        require(not next_round.exists() and not (rd / 'NEXT_ROUND.json').exists(), 'No repeated post-match transition')
        identities = {read(rd / 'shared_input/parent/root.json')['name']: meta['parent_identity'],
                      meta['candidate_id']: admission['identity']}
        if meta.get('league_dir'):
            from .league import verify_league
            pool = verify_league(meta['league_dir'])
            plan_identities = read(run_root / 'PLAN.json').get('identities') or {}
            for version_id, identity in plan_identities.items():
                if version_id not in identities:
                    require(version_id in pool['members'] and pool['members'][version_id]['identity'] == identity,
                            f'Unverified league opponent identity in PLAN.json: {version_id}')
                    identities[version_id] = identity
        package = rd / 'postmatch_input'
        # Leftovers of a transition that failed before NEXT_ROUND.json are derived data; rebuild them.
        shutil.rmtree(package, ignore_errors=True)
        (rd / 'SELECTION.json').unlink(missing_ok=True)
        package_results(run_root, package, identities)
        for filename, source in INTERFACE_FILES.items():
            shutil.copyfile(source, package / filename)
        state = read(rd / 'STATE.json')
        context = meta.get('repair_context') or {}
        if state['planner']:
            checked_call(rd, state['planner'])
            planner_output = rd / 'calls' / state['planner'] / 'output'
        else:
            require(context.get('plan'), 'Recovered round has no frozen plan')
            planner_output = inside(rd / 'shared_input', context['plan'])
        plan_path = planner_output / 'plan.json'
        plan = read(plan_path)
        if state['postmortem']:
            checked_call(rd, state['postmortem'])
            postmortem_path = rd / 'calls' / state['postmortem'] / 'output/postmortem.json'
        elif context.get('postmortem'):
            postmortem_path = inside(rd / 'shared_input', context['postmortem'])
        else:
            postmortem_path = planner_output / 'postmortem.json'
        preceding_postmortem = read(postmortem_path) if postmortem_path.exists() else None
        write(package / 'evidence/compared_plan.json', plan)
        parent_id = read(rd / 'shared_input/parent/root.json')['name']
        feedback = read(package / 'feedback.json')
        computer = [m for m in feedback['matches'] if m.get('kind') not in ('selfplay', 'league')]
        selfplay_games = [m for m in feedback['matches'] if m.get('kind') == 'selfplay']
        league_games = [m for m in feedback['matches'] if m.get('kind') == 'league']
        selection_mode = meta.get('selection_mode', 'computer_only')
        league_update = None
        if selection_mode == 'dual_track':
            selection = evaluate_dual_track(computer, selfplay_games, league_games, parent_id, meta['candidate_id'],
                                            criteria=plan['success_criteria'], rule=meta['selection_rule'])
            selfplay = selection['selfplay_summary']
            league_summary_out = selection['league_summary']
        else:
            # Self-play is Critic feedback only; the next parent is chosen from the paired computer games.
            selection = evaluate_comparison(computer, parent_id, meta['candidate_id'],
                                            criteria=plan['success_criteria'], rule=meta['selection_rule'])
            selfplay = summarize_selfplay(feedback['matches'], meta['candidate_id'])
            league_summary_out = None
        if meta.get('league_dir'):
            from .league import record_round_outcome
            league_update = record_round_outcome(
                meta['league_dir'],
                candidate_dir=rd / 'admitted',
                candidate_id=meta['candidate_id'],
                parent_id=parent_id,
                round_dir=rd,
                evaluation=selection,
                match_rows=[*selfplay_games, *league_games],
            )
            selection['league_update'] = league_update['receipt']
        selected_id = selection['selected_parent_id']
        require(candidate_id != selected_id, 'Next candidate must differ from the selected parent')
        compared = {parent_id: rd / 'shared_input/parent', meta['candidate_id']: rd / 'admitted'}
        snapshots = {}
        for version, source in compared.items():
            target = package / 'evidence/policies' / version
            shutil.copytree(source, target)
            snapshots[version] = {'path': target.relative_to(package).as_posix(), 'identity': identities[version]}
        shutil.copytree(compared[selected_id], package / 'parent')
        selection.update(summary_sha256=sha(run_root / 'summary.json'),
                         plan_sha256=sha(plan_path))
        feedback.update(evaluation=selection, selfplay=selfplay, compared_policies=snapshots, editing_parent_id=selected_id,
                        compared_plan={'path': 'evidence/compared_plan.json', 'version_id': meta['candidate_id'],
                                       'policy_identity': admission['identity']})
        if league_summary_out is not None:
            feedback['league'] = league_summary_out
        if league_update is not None:
            feedback['league_update'] = league_update['receipt']
        write(package / 'feedback.json', feedback, replace=True)
        write(rd / 'SELECTION.json', selection)
        history = read(rd / 'shared_input/previous_attempts.json')
        require(isinstance(history, list), 'Previous attempts must be a list')
        reviews = [read(rd / 'calls' / call_id / 'output/review.json') for call_id in state['calls']
                   if (rd / 'calls' / call_id / 'output/review.json').exists()]
        write(package / 'previous_attempts.json', [*history, {'candidate_id': meta['candidate_id'],
              'round_sha256': sha(rd / 'ROUND.json'), 'reviews': reviews,
              'admission': admission, 'plan': plan, 'evaluation': selection, 'selfplay': selfplay,
              **({'league': league_summary_out} if league_summary_out is not None else {}),
              **({'league_update': league_update['receipt']} if league_update is not None else {}),
              'preceding_postmortem': preceding_postmortem,
              'call_count': len(state['calls']), 'revision': state['revision']}])
        # Ablated arms continue without the Critic post-game analysis; the full workflow starts with it.
        postmortem = not meta.get('ablation')
        write(package / 'request.json', {'candidate_id': candidate_id, 'parent_id': selected_id,
              'task': 'critic_postmortem_then_plan' if postmortem else 'plan',
              'editing_parent_selection': selection['decision'], 'automatic_promotion': False})
        init_round(package, next_round, max_repairs=meta['max_repairs'], cli_command=meta['cli_command'],
                   model=meta['model'], reasoning=meta['reasoning'], timeout=meta['timeout_seconds'],
                   postmortem=postmortem, league_dir=meta.get('league_dir'), selection_mode=meta.get('selection_mode'),
                   time_limit_tie=meta['selection_rule'].get('time_limit_score') is not None,
                   ablation=meta.get('ablation'), protocol=meta.get('protocol'),
                   backend=meta.get('backend', 'codex'), match_context=inherited_match_context(meta),
                   min_selfplay_games=(meta['selection_rule'].get('min_selfplay_games')
                                       if meta.get('selection_mode') == 'dual_track' else None),
                   net_improvement=meta['selection_rule'].get('min_net_improved_pairs') is not None)
        write(rd / 'NEXT_ROUND.json', {'round_dir': str(next_round), 'round_sha256': sha(next_round / 'ROUND.json'),
              'summary_sha256': sha(run_root / 'summary.json'), 'candidate_id': candidate_id})
    return next_round


def run_workflow(rd, *, transport=cli_transport, match_runner=None):
    """One configured match batch automatically feeds a fresh postmortem/planning round."""
    rd = Path(rd).resolve()
    verify_round(rd)
    if (rd / 'NEXT_ROUND.json').exists():
        ref = read(rd / 'NEXT_ROUND.json')
        child = Path(ref['round_dir'])
        require(sha(child / 'ROUND.json') == ref['round_sha256'], 'Followup round binding changed')
        return run_workflow(child, transport=transport, match_runner=match_runner)
    state = run_round(rd, transport=transport)
    meta = verify_round(rd)
    if state['status'] != 'READY_FOR_MATCHES' or not meta['match_config']:
        return {'round_dir': str(rd), **state}
    from .matches import run_matches
    run_root = (match_runner or run_matches)(rd, meta['match_config'])
    if not meta['followup']:
        return {'round_dir': str(rd), **state, 'matches': str(run_root), 'next_action': 'after-matches'}
    child = after_matches(rd, run_root, Path(meta['followup']['round_dir']), meta['followup']['candidate_id'])
    return run_workflow(child, transport=transport, match_runner=match_runner)
