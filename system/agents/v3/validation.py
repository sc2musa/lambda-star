"""Real-game diagnostic iterations, separate from paired strength selection."""
from concurrent.futures import ThreadPoolExecutor, as_completed
import json
from pathlib import Path
import shutil
import traceback
import zlib

from .contracts import INTERFACE_FILES, bundle_identity, RUNTIME
from .feedback import _file_ref, add_replay_evidence, summarize_trace, trace_file, write_digest_index
from .matches import validate_config, verify_config
from .races import difficulty_for, label, race_for, races_named
from .storage import inside, locked, name, now, read, require, sha, write


def validation_config(raw):
    optional = {'game_version', 'difficulty', 'wall_timeout_seconds', 'workers', 'scope'}
    require(set(raw) - optional == {'map_path', 'sc2path', 'seeds'}, 'Unexpected validation configuration')
    config = validate_config({k: v for k, v in raw.items()
                              if k in ('map_path', 'sc2path', 'seeds', 'game_version', 'difficulty')})
    for key, default in (('wall_timeout_seconds', 3600), ('workers', 2)):
        value = raw.get(key, default)
        require(type(value) is int and value > 0, key + ' must be a positive integer')
        config[key] = value
    config['difficulty'] = config['opponent']['difficulty']
    config.pop('job_timeout_seconds')
    config['scope'] = 'Diagnostic games only; no paired superiority or automatic promotion.'
    return config


def _game(rd, output, config, seed, identity, policy_dir=None):
    """One computer game; ``policy_dir`` defaults to the round's admitted candidate.

    Optional config keys ai_build and trace_level (used by run_policy_batch) default to the game's
    random build and full traces, so diagnostic validation runs exactly as before.
    """
    from sc2_zvz.cli import parser, supervise
    policy_dir = Path(policy_dir) if policy_dir is not None else rd / 'admitted'
    directory = output / ('seed-' + str(seed))
    result = {'seed': seed, 'directory': str(directory), 'started_utc': now()}
    try:
        verify_config(config)
        args = parser().parse_args([
            'match', '--map', config['map_path'], '--sc2path', config['sc2path'],
            '--seed', str(seed), '--opponent', 'computer', '--difficulty', difficulty_for(config, seed),
            *(['--ai-build', config['ai_build']] if config.get('ai_build') else []),
            *(['--ai-race', race_for(config, seed)] if race_for(config, seed) else []),
            '--host-controller', 'policy', '--host-policy', str(policy_dir),
            '--game-version', config['game_version'], '--game-step', str(config['game_step']),
            '--game-time-limit', str(config['game_time_limit_seconds']),
            '--wall-timeout', str(config['wall_timeout_seconds']),
            '--trace-level', config.get('trace_level', 'full'),
            '--output-dir', str(directory)])
        manifest = supervise(args)
        verify_config(config)
        require(bundle_identity(policy_dir) == identity, 'Policy changed during game')
        result.update(status=manifest['status'], manifest_sha256=sha(directory / 'manifest.json'),
                      engine_outcome=manifest.get('observed_engine_results'), completed=True)
    except Exception:
        result.update(status='invalid', completed=False, error=traceback.format_exc())
    result['finished_utc'] = now()
    write(output / ('result-' + str(seed) + '.json'), result)
    return result


def run_validation(rd, raw_config):
    from .pipeline import check_admission, verify_round
    rd = Path(rd).resolve()
    with locked(rd):
        verify_round(rd)
        require(read(rd / 'STATE.json')['status'] == 'READY_FOR_MATCHES', 'Candidate is not admitted')
        admission = read(rd / 'ADMISSION.json')
        check_admission(rd, admission)
        identity = bundle_identity(rd / 'admitted')
        require(identity == admission['identity'], 'Admitted policy changed')
        config = validation_config(raw_config)
        output = rd / 'validation'
        if (output / 'run.json').exists():
            existing = read(output / 'run.json')
            require(existing['completed'] is True, 'Inspect interrupted validation; do not relaunch it')
            require(existing['config'] == config and existing['admission_sha256'] == sha(rd / 'ADMISSION.json'),
                    'Existing validation belongs to another configuration/admission')
            return output
        output.mkdir(exist_ok=False)
        receipt = {'schema': 'named-agent-validation-v3', 'started_utc': now(), 'completed': False,
                   'config': config, 'map_sha256': config['map_sha256'], 'candidate_identity': identity,
                   'admission_sha256': sha(rd / 'ADMISSION.json'), 'games': [], 'scope': config['scope']}
        write(output / 'run.json', receipt)
        with ThreadPoolExecutor(max_workers=config['workers']) as pool:
            futures = [pool.submit(_game, rd, output, config, seed, identity) for seed in config['seeds']]
            for future in as_completed(futures):
                receipt['games'].append(future.result())
                write(output / 'run.json', receipt, replace=True)
        receipt.update(completed=True, finished_utc=now())
        write(output / 'run.json', receipt, replace=True)
        return output


def _check_game(folder, row, config, identity, map_sha):
    """Execution/replay identity checks; intentionally not the paired trace auditor."""
    require(sha(folder / 'manifest.json') == row['manifest_sha256'], 'Validation manifest changed')
    manifest, supervisor = read(folder / 'manifest.json'), read(folder / 'supervisor.json')
    actual = manifest['config']
    controller = manifest['controllers']['1']
    require(all(controller[k] == identity[k] for k in ('code_sha256', 'root_sha256', 'bundle_sha256')),
            'Validation used different policy bytes')
    require(bundle_identity(folder / controller['snapshot']) == identity, 'Game policy snapshot changed')
    require(manifest['map']['sha256'] == map_sha, 'Validation map differs')
    require(actual['seed'] == row['seed'] and actual['difficulty'] == difficulty_for(config, row['seed'])
            and actual['opponent'] == 'computer' and actual['ai_build'] == config.get('ai_build')
            and actual.get('ai_race') == race_for(config, row['seed']),
            'Validation seed/opponent differs')
    require(actual['game_version'] == config['game_version'] and actual['game_step'] == config['game_step']
            and actual['game_time_limit'] == config['game_time_limit_seconds']
            and actual['wall_timeout'] == config['wall_timeout_seconds'], 'Validation timing/version differs')
    require(not manifest['errors'] and not supervisor['timed_out'] and not supervisor['interrupted'],
            'Failed/aborted validation execution')
    status = manifest['status']
    require(status in ('normal', 'late_terminal', 'game_time_limit'), 'Non-game validation result')
    require(row['status'] == status, 'Validation result status differs')
    replay = manifest['replay_verification']
    require(replay['verified'] is True and sha(folder / 'match.SC2Replay') == replay['sha256'],
            'Missing/changed verified replay')
    outcome = manifest.get('observed_engine_results') or None
    if status == 'game_time_limit':
        require(outcome is None, 'Censored game cannot have an engine outcome')
    else:
        require(outcome in ({'1': 'Victory', '2': 'Defeat'}, {'1': 'Defeat', '2': 'Victory'},
                            {'1': 'Tie', '2': 'Tie'}), 'Invalid terminal outcome')
        require(replay['outcome_compared'] and outcome == {str(p['player_id']): p['result'] for p in replay['players']},
                'Replay and engine disagree')
    require((row.get('engine_outcome') or None) == outcome, 'Receipt and engine disagree')
    return status, outcome


def package_validation(run_root, destination, identity, admission_sha, version_id):
    run_root, destination = Path(run_root).resolve(), Path(destination).resolve()
    run = read(run_root / 'run.json')
    require(run['completed'] is True and run['candidate_identity'] == identity
            and run.get('admission_sha256') == admission_sha, 'Incomplete or unrelated validation batch')
    config = run['config']
    seeds = config['seeds']
    require(len(seeds) == len(set(seeds)) == len(run['games'])
            and {g['seed'] for g in run['games']} == set(seeds), 'Missing or duplicate validation games')
    destination.mkdir(parents=True, exist_ok=False)
    index, feedback, digest_lines = [], [], []
    for seed in seeds:
        row = next(g for g in run['games'] if g['seed'] == seed)
        folder = inside(run_root, 'seed-' + str(seed))
        require(Path(row['directory']).resolve() == folder, 'Game directory escapes validation batch')
        match_id = name(folder.name)
        output = destination / 'evidence' / match_id
        output.mkdir(parents=True)
        error = row.get('error')
        try:
            status, outcome = _check_game(folder, row, config, identity, run['map_sha256'])
        except (ValueError, KeyError, OSError) as exc:
            status, outcome, error = 'invalid', None, str(exc)
        files, stats = [], None
        trace = trace_file(folder, 1)
        if trace.exists():
            copied = output / trace.name
            shutil.copyfile(trace, copied)
            require(sha(copied) == sha(trace), 'Validation trace changed while copying')
            try:
                stats = summarize_trace(copied)
            except (ValueError, KeyError, TypeError, AttributeError, IndexError, OSError, EOFError, zlib.error) as exc:
                status, outcome, error = 'invalid', None, 'Trace parse failure: ' + str(exc)
            files.append(_file_ref(copied, destination))
            if stats:
                write(output / 'clips.json', stats.pop('clips'))
                activity = output / 'army_activity.jsonl'
                activity.write_text(''.join(json.dumps(item, ensure_ascii=False) + '\n'
                                           for item in stats.pop('army_activity_samples')), encoding='utf-8')
                files.extend(_file_ref(output / f, destination) for f in ('clips.json', 'army_activity.jsonl'))
        receipt = {**row, 'classification': status, 'engine_outcome_by_player': outcome,
                   'error': error, 'eligible_for_selection': False,
                   'verification': 'Supervisor, configuration, frozen policy and replay identity; diagnostic only, not paired audit'}
        write(output / 'result.json', receipt)
        files.append(_file_ref(output / 'result.json', destination))
        replay_line = add_replay_evidence(folder, output, destination, files, result=receipt, status=status,
                                          labels={'1': version_id, '2': label(config, seed)})
        if replay_line:
            digest_lines.append(replay_line)
        item = {'match_id': match_id, 'version_id': version_id, 'seed': seed, 'classification': status,
                'engine_outcome_by_player': outcome, 'files': files, 'eligible_for_selection': False,
                **({'opponent_race': race_for(config, seed) or 'Zerg'} if races_named(config) else {}),
                **({'opponent_difficulty': difficulty_for(config, seed)}
                   if config.get('seed_difficulties') is not None else {})}
        index.append(item)
        feedback.append({**item, 'diagnostics': stats, 'replay_digest': replay_line, 'error': error,
                         'evidence_files': files})
    write_digest_index(destination / 'evidence', digest_lines)
    write(destination / 'evidence/index.json', {'schema': 'named-agent-evidence-v3',
          'validation_sha256': sha(run_root / 'run.json'), 'matches': index,
          'scope': 'All diagnostic validation games, including failures; policy traces plus engine replay evidence '
                   '(also shows opponent information the policy did not observe); no paired promotion'})
    write(destination / 'feedback.json', {'schema': 'named-agent-feedback-v3', 'batch_kind': 'diagnostic_validation',
          'matches': feedback, 'selected_by_outcome': False, 'eligible_for_selection': False,
          'index': 'evidence/index.json'})
    for tool in ('read_trace.py', 'state_growth.py', 'replay_report.py'):
        shutil.copyfile(Path(__file__).with_name(tool), destination / tool)
    return feedback


def after_validation(rd, run_root, next_round, candidate_id, *, focus=None):
    from .pipeline import check_admission, checked_call, inherited_match_context, init_round, verify_round
    require(focus is None or isinstance(focus, str) and bool(focus.strip()), 'Focus must be nonempty text')
    rd, next_round = Path(rd).resolve(), Path(next_round).resolve()
    with locked(rd):
        meta = verify_round(rd)
        require(read(rd / 'STATE.json')['status'] == 'READY_FOR_MATCHES', 'Reviewed candidate required')
        require(not next_round.exists() and not (rd / 'NEXT_ROUND.json').exists(), 'Repeated validation transition')
        admission = read(rd / 'ADMISSION.json')
        check_admission(rd, admission)
        identity = bundle_identity(rd / 'admitted')
        require(identity == admission['identity'], 'Admitted policy changed')
        name(candidate_id)
        require(candidate_id != admission['candidate_id'], 'New iteration needs a new candidate ID')
        package = rd / 'validation_input'
        shutil.rmtree(package, ignore_errors=True)
        package_validation(run_root, package, identity, sha(rd / 'ADMISSION.json'), admission['candidate_id'])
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
        plan = read(planner_output / 'plan.json')
        if state['postmortem']:
            checked_call(rd, state['postmortem'])
            postmortem_path = rd / 'calls' / state['postmortem'] / 'output/postmortem.json'
        elif context.get('postmortem'):
            postmortem_path = inside(rd / 'shared_input', context['postmortem'])
        else:
            postmortem_path = planner_output / 'postmortem.json'
        preceding_postmortem = read(postmortem_path) if postmortem_path.exists() else None
        write(package / 'evidence/compared_plan.json', plan)
        shutil.copytree(rd / 'admitted', package / 'parent')
        policy_path = 'evidence/policies/' + admission['candidate_id']
        shutil.copytree(rd / 'admitted', package / policy_path)
        feedback = read(package / 'feedback.json')
        feedback.update(editing_parent_id=admission['candidate_id'],
                        compared_policies={admission['candidate_id']: {'path': policy_path, 'identity': identity}},
                        compared_plan={'path': 'evidence/compared_plan.json', 'version_id': admission['candidate_id'],
                                       'policy_identity': identity})
        write(package / 'feedback.json', feedback, replace=True)
        reviews = [read(rd / 'calls' / c / 'output/review.json') for c in state['calls']
                   if (rd / 'calls' / c / 'output/review.json').exists()]
        history = read(rd / 'shared_input/previous_attempts.json')
        # Recovery input's current prior review can contain closures absent from
        # the older history. Keep it alongside the actual native reviews.
        if context.get('review'):
            reviews.insert(0, read(inside(rd / 'shared_input', context['review'])))
        write(package / 'previous_attempts.json', [*history, {'candidate_id': admission['candidate_id'],
              'round_sha256': sha(rd / 'ROUND.json'), 'reviews': reviews, 'plan': plan, 'admission': admission,
              'preceding_postmortem': preceding_postmortem,
              'call_count': len(state['calls']), 'revision': state['revision'],
              'validation_sha256': sha(Path(run_root) / 'run.json'), 'selection': 'none; diagnostic repair iteration'}])
        request = {'candidate_id': candidate_id, 'parent_id': admission['candidate_id'],
              'task': 'critic_postmortem_then_plan', 'automatic_promotion': False,
              'editing_parent_selection': 'continue_reviewed_policy_after_diagnostic_games',
              'focus': 'Diagnose actual march/cohesion stalls and reinforcement arrival across every supplied validation game, '
              'including time-limited or invalid runs. '
              'Evaluate the full SC2 strategy; preserve proven fixes and prioritize changes supported by these games. '
              'Read army_activity first to locate episodes, then inspect original observations/state/orders. '
              'Use previous attempts and preceding postmortems as history. These games do not establish paired superiority.'}
        if focus is not None:
            request['additional_focus'] = focus
            request['focus'] += '\n\nAdditional observations and hypotheses to verify:\n' + focus
        write(package / 'request.json', request)
        # Follow-up rounds inherit the league and the frozen selection rule, as after_matches does.
        init_round(package, next_round, max_repairs=meta['max_repairs'], cli_command=meta['cli_command'],
                   model=meta['model'], reasoning=meta['reasoning'], timeout=meta['timeout_seconds'],
                   postmortem=not meta.get('ablation'), ablation=meta.get('ablation'), protocol=meta.get('protocol'),
                   league_dir=meta.get('league_dir'), selection_mode=meta.get('selection_mode'),
                   time_limit_tie=(meta.get('selection_rule') or {}).get('time_limit_score') is not None,
                   backend=meta.get('backend', 'codex'), match_context=inherited_match_context(meta))
        write(rd / 'NEXT_ROUND.json', {'round_dir': str(next_round), 'round_sha256': sha(next_round / 'ROUND.json'),
              'validation_sha256': sha(Path(run_root) / 'run.json'), 'candidate_id': candidate_id,
              'kind': 'diagnostic_validation_no_selection'})
    return next_round
