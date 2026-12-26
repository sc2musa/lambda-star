from copy import deepcopy
import gzip
import json
import os
from pathlib import Path
import re
import shutil
import time

from agents.v3 import pipeline
from agents.v3.contracts import RUNTIME, bundle_identity
from agents.v3.storage import read, sha, write
from agents.v3.strategy_contracts import ANALYSIS_AREAS, PHASES, STRATEGY_AREAS


def source_input(root, candidate_id='two-hatchery-rush'):
    root.mkdir()
    shutil.copytree(RUNTIME / 'policies/zergling-rush', root / 'parent', ignore=shutil.ignore_patterns('bundle.json'))
    for filename in ('API.md', 'ids.json'):
        shutil.copyfile(RUNTIME / 'generator_interface' / filename, root / filename)
    shutil.copyfile(RUNTIME / 'sc2_zvz/code_policy.py', root / 'code_policy.py')
    write(root / 'feedback.json', {'synthetic_only': True})
    write(root / 'previous_attempts.json', [])
    write(root / 'request.json', {'candidate_id': candidate_id})
    return root


def issue(identifier='bug-1', owner='coding_agent', category='correctness', severity='medium'):
    return {'id': identifier, 'owner': owner, 'category': category, 'severity': severity,
            'blocking': False, 'location': 'policy.py:99', 'explanation': 'Synthetic defect',
            'evidence': 'Synthetic state transition fixture reproduces the defect'}


def review(issues=(), resolved=(), verdict='approve'):
    return {'agent_name': 'critic_agent', 'verdict': verdict, 'plan_alignment': True,
            'checks': [{'synthetic_fixture': True}], 'issues': deepcopy(list(issues)),
            'resolved_issues': [{'id': identifier, 'evidence': 'Synthetic regression case now passes'}
                                for identifier in resolved]}


def synthetic_strategy():
    return {'win_condition': 'Synthetic schema fixture, not a playable strategy claim',
            'build_order': [{'id': 'workers', 'trigger': 'Synthetic worker count below target',
                             'action': 'Request a Drone', 'prerequisites': [],
                             'completion': 'Observe target count', 'recovery': 'Retry on next synthetic observation'}],
            **{area: ['Synthetic ' + area + ' assessment'] for area in STRATEGY_AREAS},
            'phases': [{'phase': phase, 'entry': 'Synthetic entry', 'objective': 'Synthetic objective',
                        'priorities': ['Synthetic worker target'], 'transition': 'Synthetic transition',
                        'fallback': 'Synthetic fallback'} for phase in PHASES], 'capability_gaps': []}


class ModelFixture:
    """A test transport that writes explicitly synthetic model events and artifacts."""
    def __init__(self, reviews=None, customize=None):
        self.reviews = reviews or [review()]
        self.customize = customize
        self.calls = []
        self.critic_count = 0

    def __call__(self, directory, meta, profile):
        inp, out = directory / 'input', directory / 'output'
        role = profile['name']
        task = read(directory / 'INPUT.json')['task']
        self.calls.append((role, task, directory))
        write(directory / 'LAUNCH.json', {'synthetic_only': True})
        events = [{'type': 'thread.started', 'thread_id': 'synthetic-' + directory.name},
                  {'type': 'turn.completed', 'usage': {'input_tokens': 10, 'output_tokens': 5}}]
        (directory / 'EVENTS.jsonl').write_text(''.join(json.dumps(e) + '\n' for e in events), encoding='utf-8')
        (directory / 'STDERR.log').write_text('', encoding='utf-8')
        (out / 'response.md').write_text('Synthetic offline fixture only.', encoding='utf-8')
        write(out / 'tool_journal.json', {'synthetic_only': True})
        if role == 'critic_agent' and task == 'postmortem':
            index = read(inp / 'evidence/index.json')
            findings = []
            for position, match in enumerate(index['matches']):
                ref = match['files'][0]
                findings.append({'id': 'finding-' + str(position), 'match_id': match['match_id'],
                    'cause': 'Synthetic hypothesis', 'observed_effect': 'Synthetic event',
                    'uncertainty': 'No actual game occurred',
                    'evidence_refs': [{'path': ref['path'], 'sha256': ref['sha256'],
                                      'line_start': 1, 'line_end': 1}]})
            write(out / 'postmortem.json', {'agent_name': role,
                'covered_match_ids': [m['match_id'] for m in index['matches']], 'findings': findings,
                **{area: ['Synthetic ' + area + ' assessment'] for area in ANALYSIS_AREAS},
                'recommendations': [{'id': 'worker-allocation', 'finding_ids': [findings[0]['id']],
                    'owner': 'planner_agent', 'change': 'Synthetic worker allocation change',
                    'expected_effect': 'Synthetic worker decision changes', 'validation': 'Synthetic observation test'}]})
        elif role == 'planner_agent':
            parent_code = (inp / 'parent/policy.py').read_text(encoding='utf-8')
            cap = re.compile(r'< (\d+) and len\(units\(obs, LARVA\)\)')
            target = int(cap.search(parent_code)[1]) - 1
            # Like a sensible model, never resubmit the worker cap of a policy the previous round already played.
            played = {int(m[1]) for path in (inp / 'evidence/policies').glob('*/policy.py')
                      if (m := cap.search(path.read_text(encoding='utf-8')))}
            while target in played:
                target -= 1
            write(out / 'plan.json', {'agent_name': role, 'decision': 'plan', 'evidence': ['Synthetic fixture only'],
                  'hypothesis': 'Synthetic worker-cap mechanism',
                  'changes': [{'id': 'worker-target', 'description': 'Lower the synthetic worker cap by one'}],
                  'measurable_predictions': ['One fewer drone is requested in the boundary observation'],
                  'strategy': synthetic_strategy(),
                  'feedback_response': [{'recommendation_id': r['id'], 'disposition': 'implement',
                                         'change_ids': ['worker-target'], 'reason': 'Synthetic evidence handoff'}
                                        for r in (read(inp / 'postmortem/postmortem.json').get('recommendations', [])
                                                  if (inp / 'postmortem/postmortem.json').exists() else [])],
                  'synthetic_worker_target': target,
                  'priorities': [{'id': key, 'problem': 'Synthetic ' + key, 'evidence': ['Synthetic fixture'],
                                  'expected_win_impact': 'low', 'confidence': 'low', 'reason': 'Synthetic ranking only'}
                                 for key in ('workers', 'combat')],
                  'selected_priority': 'workers', 'selection_reason': 'Synthetic contract fixture only',
                  'success_criteria': [{'metric': 'ready_zerglings_at_300', 'direction': 'increase', 'min_delta': 1}],
                  'regression_risks': [], 'boundaries': []})
        elif role == 'coding_agent':
            base = inp / ('candidate' if (inp / 'candidate/policy.py').exists() else 'parent')
            plan = read(inp / 'planner/plan.json')
            code = (base / 'policy.py').read_text(encoding='utf-8')
            if not re.search(r'< \d+ and len\(units\(obs, LARVA\)\)', code):
                # Repair the deliberately invalid-source fixture from its parent.
                code = (inp / 'parent/policy.py').read_text(encoding='utf-8')
            code = re.sub(r'< \d+ and len\(units\(obs, LARVA\)\)',
                          f'< {plan["synthetic_worker_target"]} and len(units(obs, LARVA))', code)
            (out / 'policy.py').write_text(code, encoding='utf-8')
            tree = read(inp / 'parent/root.json')
            tree['name'] = read(inp / 'request.json')['candidate_id']
            write(out / 'root.json', tree)
            write(out / 'proposal.json', {'agent_name': role, 'decision': 'candidate', 'evidence': [],
                  'primary_hypothesis': 'Synthetic implementation', 'predicted_observable_change': [],
                  'possible_regressions': [], 'offline_checks': ['Synthetic transport fixture only'],
                  'implementation_map': [{'change_id': c['id'], 'functions': ['needs_workers'],
                                          'checks': ['Synthetic worker boundary fixture']}
                                         for c in plan['changes'] if isinstance(c, dict) and 'id' in c],
                  'changed_files': ['policy.py', 'root.json']})
        else:
            doc = self.reviews[min(self.critic_count, len(self.reviews)-1)]
            self.critic_count += 1
            write(out / 'review.json', deepcopy(doc))
        if self.customize:
            self.customize(role, task, directory, self)
        return {'returncode': 0, 'timed_out': False, 'elapsed_seconds': .001, 'synthetic_only': True}


def drive(rd, fixture, *, workflow=False, match_runner=None):
    """Explicit synthetic access reviews, never an auto-allow production path."""
    for _ in range(30):
        state = (pipeline.run_workflow(rd, transport=fixture, match_runner=match_runner)
                 if workflow else pipeline.run_round(rd, transport=fixture))
        if state['status'] != 'WAITING_ACCESS_REVIEW':
            return state
        active_root = Path(state.get('round_dir', rd))
        pipeline.record_access(active_root, state['active'], 'allow', 'Synthetic fixture paths inspected by the test')
    raise AssertionError('Unexpected unbounded workflow')


def make_batch(rd, root, classes=('normal', 'normal'), *, seeds=(12345,), outcomes=None, selfplay=()):
    """selfplay holds (classification, outcome_by_player) per extra candidate-versus-parent game."""
    root.mkdir()
    admission = read(rd / 'ADMISSION.json')
    parent = read(rd / 'shared_input/parent/root.json')['name']
    identities = {parent: bundle_identity(rd / 'shared_input/parent'), admission['candidate_id']: admission['identity']}
    rows = [{'match_id': f'fixture-{v}' if len(seeds) == 1 else f'fixture-{i}-{v}', 'version_id': v, 'seed': seed}
            for i, seed in enumerate(seeds) for v in identities]
    computer_rows = len(rows)
    if selfplay:
        from agents.v3.matches import selfplay_rows
        rows += selfplay_rows(range(990001, 990001 + (len(selfplay) + 1) // 2),
                              admission['candidate_id'], parent)[:len(selfplay)]
    write(root / 'PLAN.json', {'schema': 'named-agent-match-plan-v3', 'rows': rows,
                              'identities': identities, 'synthetic_only': True})
    results = []
    for position, row in enumerate(rows):
        selfplay_game = position >= computer_rows
        if selfplay_game:
            classification, outcome = selfplay[position - computer_rows]
        else:
            classification = classes[position % len(classes)]
        folder = root / 'matches' / row['match_id']
        folder.mkdir(parents=True)
        trace = []
        for i, loop in enumerate((0, 784, 2688, 6944)):
            own = [{'tag': 11, 'unit_type': 86, 'build_progress': 1}]
            if i < 2:
                own.append({'tag': 12, 'unit_type': 151, 'build_progress': 1})
            if i == 2:
                own.append({'tag': 0, 'unit_type': 86, 'build_progress': 0})
            obs = {'game_loop': loop, 'game_seconds': loop/22.4, 'minerals': i*600,
                   'vespene': 0, 'supply_used': 14, 'supply_cap': 14, 'supply_left': 0,
                   'own_units': own, 'enemy_units': []}
            trace.append({'event': 'policy_tick', 'tick': i, 'game_loop': loop, 'game_seconds': loop / 22.4,
                          'status': 'SUCCESS', 'visited': [['macro', 'SUCCESS']], 'intents': [], 'observation': obs})
            trace.append({'event': 'policy_state', 'tick': i, 'game_loop': loop, 'game_seconds': loop / 22.4,
                          'final': i == 3, 'state': {'tick': i, 'kept': [1, 2]}})
        players = row['players'] if selfplay_game else {'1': row['version_id']}
        for slot in players:
            with gzip.open(folder / f'policy-player-{slot}.jsonl.gz', 'wt', encoding='utf-8') as stream:
                stream.write(''.join(json.dumps(t) + '\n' for t in trace))
        write(folder / 'manifest.json', {'controllers': {slot: identities[v] for slot, v in players.items()},
                                         'config': {'seed': row['seed']}})
        write(folder / 'supervisor.json', {'synthetic_only': True, 'worker_pid': 123})
        if selfplay_game:
            results.append({**row, 'classification': classification, 'engine_outcome_by_player': outcome,
                            'synthetic_only': True})
            continue
        outcome = {'1': 'Victory', '2': 'Defeat'} if classification in ('normal', 'late_terminal') else None
        if outcomes is not None and outcome is not None:
            label = outcomes[position]
            outcome = {'1': label, '2': {'Victory': 'Defeat', 'Defeat': 'Victory', 'Tie': 'Tie'}[label]}
        results.append({**row, 'classification': classification, 'engine_outcome_by_player': outcome,
                        'synthetic_only': True})
    write(root / 'summary.json', {'schema': 'named-agent-matches-v3', 'phase': 'comparison', 'completed': True,
                                 'plan_sha256': sha(root / 'PLAN.json'), 'runs': results, 'synthetic_only': True})
    return root


def synthetic_match(job):
    time.sleep(.03)
    return {**job['row'], 'classification': 'normal', 'engine_outcome_by_player': {'1': 'Victory', '2': 'Defeat'},
            'synthetic_only': True, 'pid': os.getpid()}


def failing_twice(job):
    if job['row']['match_id'] in ('m0', 'm1'):
        raise ValueError('Synthetic match failure')
    time.sleep(.1)
    return synthetic_match(job)


def failing_match(job):
    if job['row']['match_id'] == 'm0':
        raise ValueError('Synthetic match failure')
    time.sleep(.1)
    return synthetic_match(job)


def hanging_match(job):
    time.sleep(30)
    return synthetic_match(job)
