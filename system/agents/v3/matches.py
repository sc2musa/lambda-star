"""Fresh comparisons against the built-in computer and self-play, using the SC2 supervisor."""
import multiprocessing as mp
import os
from pathlib import Path
import sys
import time
import traceback

from . import result_cache
from .contracts import RUNTIME, bundle_identity
from .races import check_seed_difficulties, check_seed_races, difficulty_for, race_for
from .seeds import require_training_seeds
from .storage import locked, name, now, read, require, sha, write

MAX_COMPUTER_SEEDS = 32
MAX_HEAD_TO_HEAD_SEEDS = 8
HEAD_TO_HEAD = ('selfplay', 'league', 'round_robin')


def _game_targets():
    if str(RUNTIME) not in sys.path:
        sys.path.insert(0, str(RUNTIME))
    from sc2_zvz.common import DEFAULT_GAME_VERSION, GAME_TARGETS
    return DEFAULT_GAME_VERSION, GAME_TARGETS


def validate_config(config):
    optional = {'game_version', 'difficulty', 'workers', 'wall_timeout_seconds', 'audit_timeout_seconds',
                'selfplay_seeds', 'league_dir', 'league_seeds', 'league_opponents', 'max_league_opponents',
                'result_cache_dir', 'game_time_limit_seconds', 'invalid_retries', 'seed_races',
                'seed_difficulties'}
    require(set(config) - optional == {'map_path', 'sc2path', 'seeds'},
            'Match config needs map_path, sc2path, seeds and optionally ' + ', '.join(sorted(optional)))
    workers, wall = config.get('workers', 2), config.get('wall_timeout_seconds', 3600)
    time_limit = config.get('game_time_limit_seconds', 1200)
    require(type(time_limit) is int and 60 <= time_limit <= 7200, 'game_time_limit_seconds must be 60..7200')
    require(type(workers) is int and 1 <= workers <= 8, 'workers must be 1..8')
    require(type(wall) is int and 60 <= wall <= 7200, 'wall_timeout_seconds must be 60..7200')
    retries = config.get('invalid_retries')
    require(retries is None or (type(retries) is int and 0 <= retries <= 2), 'invalid_retries must be 0..2')
    default_version, targets = _game_targets()
    from sc2_zvz.computer_opponent import configuration
    opponent = configuration(config.get('difficulty', 'Easy'))
    game_version = config.get('game_version', default_version)
    require(game_version in targets, 'Unknown pinned game_version; known: ' + ', '.join(sorted(targets)))
    seeds = config['seeds']
    require(isinstance(seeds, list) and 1 <= len(seeds) <= MAX_COMPUTER_SEEDS
            and all(type(s) is int and 0 <= s < 2**31 for s in seeds)
            and len(set(seeds)) == len(seeds), f'Use 1..{MAX_COMPUTER_SEEDS} unique new seeds')
    seed_races = config.get('seed_races')
    if seed_races is not None:
        check_seed_races(seeds, seed_races)
    seed_difficulties = config.get('seed_difficulties')
    if seed_difficulties is not None:
        check_seed_difficulties(seeds, seed_difficulties)
    # Each self-play seed is one candidate-versus-parent game per slot assignment.
    selfplay = config.get('selfplay_seeds', [])
    require(isinstance(selfplay, list) and len(selfplay) <= MAX_HEAD_TO_HEAD_SEEDS
            and all(type(s) is int and 0 <= s < 2**31 for s in selfplay)
            and len(set(selfplay)) == len(selfplay) and not set(selfplay) & set(seeds),
            f'selfplay_seeds must be 0..{MAX_HEAD_TO_HEAD_SEEDS} unique seeds distinct from the computer seeds')
    league_seeds = config.get('league_seeds', [])
    require(isinstance(league_seeds, list) and len(league_seeds) <= MAX_HEAD_TO_HEAD_SEEDS
            and all(type(s) is int and 0 <= s < 2**31 for s in league_seeds)
            and len(set(league_seeds)) == len(league_seeds)
            and not set(league_seeds) & (set(seeds) | set(selfplay)),
            f'league_seeds must be 0..{MAX_HEAD_TO_HEAD_SEEDS} unique seeds distinct from computer and selfplay seeds')
    require_training_seeds([*seeds, *selfplay, *league_seeds], 'Comparison, self-play and league games')
    cache_dir = config.get('result_cache_dir')
    require(cache_dir is None or (isinstance(cache_dir, str) and cache_dir), 'result_cache_dir must be a path string')
    league_dir = config.get('league_dir')
    league_opponents = config.get('league_opponents')
    max_league_opponents = config.get('max_league_opponents', 2)
    require(type(max_league_opponents) is int and 0 <= max_league_opponents <= 6,
            'max_league_opponents must be 0..6')
    if league_opponents is not None:
        require(isinstance(league_opponents, list) and all(isinstance(v, str) and v for v in league_opponents)
                and len(set(league_opponents)) == len(league_opponents),
                'league_opponents must be a list of distinct version IDs')
    if league_dir is not None:
        from .league import verify_league
        league_path = Path(league_dir).resolve()
        pool = verify_league(league_path)
        if league_opponents is not None:
            for vid in league_opponents:
                require(vid in pool['members'], f'Unknown league opponent in pool: {vid}')
    else:
        require(not league_seeds and league_opponents is None,
                'league_seeds and league_opponents require league_dir')
        league_path = None
    map_path, sc2path = Path(config['map_path']).resolve(), Path(config['sc2path']).resolve()
    require(map_path.is_file() and sc2path.is_dir(), 'Installed map and SC2 directory required')
    result = {'map_path': str(map_path), 'map_sha256': sha(map_path), 'sc2path': str(sc2path), 'seeds': seeds,
              'game_version': game_version, 'game_step': 8, 'game_time_limit_seconds': time_limit,
              'wall_timeout_seconds': wall, 'workers': workers, 'job_timeout_seconds': wall + 300,
              'selfplay_seeds': selfplay, 'opponent': opponent}
    if league_path is not None:
        result.update(league_dir=str(league_path), league_seeds=league_seeds,
                      league_opponents=league_opponents, max_league_opponents=max_league_opponents)
    if cache_dir is not None:
        result['result_cache_dir'] = str(Path(cache_dir).resolve())
    if retries is not None:
        result['invalid_retries'] = retries
    if seed_races is not None:
        result['seed_races'] = list(seed_races)
    if seed_difficulties is not None:
        result['seed_difficulties'] = list(seed_difficulties)
    return result


def verify_config(config):
    require(sha(Path(config['map_path'])) == config['map_sha256'], 'Map changed since freeze')


def classify_game(directory):
    """The supervisor's manifest already holds the engine result and replay check."""
    manifest = read(Path(directory) / 'manifest.json')
    status = manifest['status']
    if status == 'normal' and manifest.get('accepted_for_smoke'):
        observed = manifest['observed_engine_results']
        return 'normal', {'1': observed['1'], '2': observed['2']}, manifest
    if status == 'game_time_limit':
        return 'game_time_limit', None, manifest
    return 'invalid', None, manifest


def real_job(job):
    config, directory, row, versions = job['config'], Path(job['directory']), job['row'], job['versions']
    verify_config(config)
    sys.path.insert(0, str(RUNTIME))
    from sc2_zvz.cli import parser, supervise
    head_to_head = row.get('kind') in HEAD_TO_HEAD
    players = row['players'] if head_to_head else {'1': row['version_id']}
    paths = {}
    for slot, version_id in players.items():
        raw_path = Path(versions[version_id]['path'])
        paths[slot] = raw_path if raw_path.is_absolute() else Path(job['round_dir']) / raw_path
        require(bundle_identity(paths[slot]) == versions[version_id]['identity'], 'Policy changed before match')
    if head_to_head:
        opponent_args = ['--opponent', 'selfplay', '--guest-controller', 'policy', '--guest-policy', str(paths['2'])]
    else:
        opponent = config['opponent']
        require(row.get('ai_race') == race_for(config, row['seed']), 'Planned computer race differs from seed_races')
        level = difficulty_for(config, row['seed'])
        require(row.get('difficulty', opponent['difficulty']) == level, 'Planned difficulty differs from seed_difficulties')
        opponent_args = ['--opponent', 'computer', '--difficulty', level,
                         *(['--ai-build', opponent['ai_build']] if opponent['ai_build'] is not None else []),
                         *(['--ai-race', row['ai_race']] if row.get('ai_race') else [])]
    args = parser().parse_args(['match', '--map', config['map_path'], '--sc2path', config['sc2path'],
        '--seed', str(row['seed']), '--host-controller', 'policy', '--host-policy', str(paths['1']), *opponent_args,
        '--game-version', config['game_version'], '--game-step', '8',
        '--game-time-limit', str(config.get('game_time_limit_seconds', 1200)),
        '--wall-timeout', str(config['wall_timeout_seconds']), '--output-dir', str(directory)])
    supervise(args)
    classification, outcome, manifest = classify_game(directory)
    for slot, version_id in players.items():
        controller = manifest['controllers'][slot]
        require(all(controller[k] == versions[version_id]['identity'][k] for k in ('code_sha256', 'root_sha256', 'bundle_sha256')),
                'Game used a different policy')
    result = {**row, 'classification': classification, 'engine_outcome_by_player': outcome,
              'actual_worker_started': True, 'worker_status': manifest['status'],
              'supervisor': read(directory / 'supervisor.json')}
    if classification == 'invalid':
        result['error'] = 'Game status ' + str(manifest['status']) + ': ' + '; '.join(
            error.strip().splitlines()[-1] for error in manifest.get('errors', []) if error.strip())[:2000]
    return result


def selfplay_rows(seeds, candidate, parent):
    """Two games per seed so each policy plays from both slots."""
    rows = []
    for i, seed in enumerate(seeds):
        for slot, players in (('1', {'1': candidate, '2': parent}), ('2', {'1': parent, '2': candidate})):
            rows.append({'match_id': name(f'sp{i:02d}-{candidate}-p{slot}'), 'kind': 'selfplay',
                         'version_id': candidate, 'seed': seed, 'players': players, 'candidate_slot': slot})
    return rows


def league_rows(seeds, candidate, opponents):
    """Swapped-slot games between ``candidate`` and each selected historical league opponent."""
    rows = []
    for opp in opponents:
        for i, seed in enumerate(seeds):
            for slot, players in (('1', {'1': candidate, '2': opp}), ('2', {'1': opp, '2': candidate})):
                rows.append({'match_id': name(f'lg{i:02d}-{opp}-p{slot}'), 'kind': 'league',
                             'version_id': candidate, 'opponent_id': opp, 'seed': seed,
                             'players': players, 'candidate_slot': slot})
    return rows


def clients(job):
    """SC2 clients a job runs: two for a policy-versus-policy game, one against the computer."""
    return 2 if job['row'].get('kind') in HEAD_TO_HEAD else 1


def _entry(job, worker):
    started = time.monotonic()
    try:
        result = worker(job)
    except BaseException as exc:
        result = {**job['row'], 'classification': 'invalid', 'engine_outcome_by_player': None,
                  'error': repr(exc), 'traceback': traceback.format_exc(), 'actual_worker_started': None}
    result['job_wall_seconds'] = time.monotonic() - started
    write(Path(job['receipt_dir']) / 'result.json', result)


def _observe(process, observed):
    import psutil
    try:
        if process.is_alive():
            for child in psutil.Process(process.pid).children(recursive=True):
                observed[child.pid] = child.create_time()
    except psutil.Error:
        pass


def _terminate_tree(process, observed=None):
    """Only descendants of our live scheduling child; psutil checks PID reuse."""
    import psutil
    receipt = {'pid': process.pid, 'terminated_descendants': [], 'errors': []}
    observed = dict(observed or {})
    _observe(process, observed)
    try:
        children = []
        for pid, created in observed.items():
            try:
                child = psutil.Process(pid)
                if child.create_time() == created and pid != os.getpid():
                    children.append(child)
            except psutil.NoSuchProcess:
                pass
        for child in reversed(children):
            try:
                child.kill()
                receipt['terminated_descendants'].append(child.pid)
            except psutil.NoSuchProcess:
                pass
            except psutil.Error as exc:
                receipt['errors'].append(str(exc))
        _, alive = psutil.wait_procs(children, timeout=5)
        receipt['remaining_descendants'] = [p.pid for p in alive]
    except psutil.Error as exc:
        receipt['errors'].append(str(exc))
    if not process.is_alive():
        return receipt
    process.terminate()
    process.join(timeout=3)
    if process.is_alive():
        process.kill()
        process.join(timeout=3)
    return receipt


def _archive_attempt(run_root, job, attempt):
    """Move a failed attempt's game and receipt folders to failed_attempts/<match_id>/attempt-<n>/.

    The row can then run again under its own match id, so the result packaging reads the final attempt from
    the usual matches/<match_id> folder. Returns the archive folder, or None (nothing moved) if a move fails.
    """
    target = Path(run_root) / 'failed_attempts' / name(job['row']['match_id']) / f'attempt-{attempt}'
    try:
        target.mkdir(parents=True, exist_ok=False)
    except OSError:
        return None
    moved = []
    for key, label in (('directory', 'match'), ('receipt_dir', 'job')):
        source = Path(job[key]) if job.get(key) else None
        if source is None or not source.exists():
            continue
        try:
            source.rename(target / label)
            moved.append((source, target / label))
        except OSError:
            for original, archived in reversed(moved):
                archived.rename(original)
            return None
    return str(target)


def execute_plan(run_root, plan, jobs, *, worker=real_job, timeout=1080, workers=4, max_consecutive_failures=2,
                 prefilled=None, invalid_retries=0):
    """Spawned children using at most `workers` SC2 clients, bounded jobs.

    A computer game runs one SC2 client and a self-play, league or round-robin game two, so `workers` is a
    client budget: with workers=2 two computer games or one head-to-head game run at once (four clients at
    once failed to start on 2026-11-26). A job that alone exceeds the budget runs by itself.
    A failed game is kept as invalid and the batch continues; consecutive failures
    suggest a systemic fault, so dispatch then stops and running games drain.
    ``invalid_retries`` (frozen in the match config; 0 = no retries, the behaviour of every study up to 9)
    replays an invalid game on the same seed up to that many times while dispatch has not stopped; each
    failed attempt is archived (``_archive_attempt``) and listed in the row's ``failed_attempts``. Two study-9
    promotions were blocked by single infrastructure failures (a python-sc2 KeyError and a websocket timeout).
    ``prefilled`` maps row indexes to results reused from the computer-game cache; those jobs are not run.
    """
    if os.name == 'nt':
        # Spawned children inherit this; receipts are UTF-8, not the local ANSI code page.
        os.environ.setdefault('PYTHONUTF8', '1')
    context = mp.get_context('spawn')
    prefilled = dict(prefilled or {})
    rows = [prefilled.get(index) or {**row, 'classification': 'not_started', 'engine_outcome_by_player': None,
                                     'actual_worker_started': False} for index, row in enumerate(plan['rows'])]
    pending = [index for index in range(len(jobs)) if index not in prefilled]
    summary = {'schema': 'named-agent-matches-v3', 'phase': 'comparison', 'completed': False,
               'plan_sha256': sha(run_root / 'PLAN.json'), 'runs': rows, 'started_utc': now(),
               'reused_cached_games': len(prefilled)}
    write(run_root / 'summary.json', summary)
    active, cursor, stopped, consecutive = {}, 0, False, 0
    failed_attempts = {}
    try:
        while active or (cursor < len(pending) and not stopped):
            for index, (process, job, start, observed) in list(active.items()):
                _observe(process, observed)
                expired = process.is_alive() and time.monotonic() - start >= timeout
                cleanup = _terminate_tree(process, observed) if expired else None
                if process.is_alive():
                    continue
                process.join()
                receipt = Path(job['receipt_dir']) / 'result.json'
                if process.exitcode == 0 and receipt.exists() and not expired:
                    try:
                        result = read(receipt)
                        require(all(result[k] == plan['rows'][index][k] for k in ('match_id', 'version_id', 'seed')),
                                'Worker returned another match identity')
                    except Exception as exc:
                        result = {**rows[index], 'classification': 'invalid', 'engine_outcome_by_player': None, 'error': str(exc)}
                else:
                    if cleanup is None:
                        cleanup = _terminate_tree(process, observed)
                    result = {**rows[index], 'classification': 'invalid', 'engine_outcome_by_player': None,
                              'error': 'Job timeout/crash', 'job_timed_out': expired, 'cleanup': cleanup,
                              'actual_worker_started': None, 'exitcode': process.exitcode}
                del active[index]
                if result['classification'] in ('normal', 'game_time_limit', 'late_terminal'):
                    consecutive = 0
                else:
                    consecutive += 1
                    stopped = stopped or consecutive >= max_consecutive_failures
                history = failed_attempts.setdefault(index, [])
                archived = None
                if result['classification'] == 'invalid' and not stopped and len(history) < invalid_retries:
                    archived = _archive_attempt(run_root, job, len(history) + 1)
                if archived is not None:
                    history.append({'attempt': len(history) + 1, 'archived_to': archived,
                                    'error': result.get('error'), 'worker_status': result.get('worker_status')})
                    rows[index] = {**plan['rows'][index], 'classification': 'not_started',
                                   'engine_outcome_by_player': None, 'actual_worker_started': False,
                                   'failed_attempts': history}
                    pending.append(index)
                else:
                    rows[index] = {**result, 'failed_attempts': history} if history else result
                summary['runs'] = rows
                write(run_root / 'summary.json', summary, replace=True)
            while not stopped and cursor < len(pending) and (
                    not active or sum(clients(jobs[i]) for i in active) + clients(jobs[pending[cursor]]) <= workers):
                index = pending[cursor]
                job = jobs[index]
                cursor += 1
                Path(job['receipt_dir']).mkdir(parents=True, exist_ok=False)
                write(Path(job['receipt_dir']) / 'dispatch.json', job)
                rows[index].update(actual_worker_started=None, reserved=True)
                write(run_root / 'summary.json', summary, replace=True)
                process = context.Process(target=_entry, args=(job, worker))
                try:
                    process.start()
                    active[index] = (process, job, time.monotonic(), {})
                except Exception as exc:
                    rows[index].update(classification='invalid', error=str(exc), actual_worker_started=False)
                    stopped = True
            if active:
                time.sleep(.05)
    finally:
        for process, _, _, observed in active.values():
            _terminate_tree(process, observed)
        # A replay queued before dispatch stopped never ran: the row stays the invalid game it was.
        for index in pending[cursor:]:
            history = failed_attempts.get(index)
            if history and rows[index]['classification'] == 'not_started':
                rows[index].update(classification='invalid', error='Replay not started (dispatch stopped); last '
                                   f"attempt: {history[-1]['error']}")
        summary.update(runs=rows, completed=not active, finished_utc=now(), stopped_on_failure=stopped)
        write(run_root / 'summary.json', summary, replace=True)
    return run_root


def run_matches(rd, config):
    from .pipeline import check_admission, verify_round
    rd = Path(rd).resolve()
    with locked(rd):
        meta = verify_round(rd)
        # after_matches verifies league opponents against the round's league; a different (or missing)
        # round league would reject the finished batch only after every game had been played.
        require(not config.get('league_dir') or config['league_dir'] == meta.get('league_dir'),
                'Match config league_dir must equal the round league_dir (init --league-dir)')
        require(read(rd / 'STATE.json')['status'] == 'READY_FOR_MATCHES', 'Candidate not admitted')
        admission = read(rd / 'ADMISSION.json')
        check_admission(rd, admission)
        require(bundle_identity(rd / 'admitted') == admission['identity'], 'Admitted bytes changed')
        run_root = rd / 'comparison'
        if (run_root / 'summary.json').exists():
            summary = read(run_root / 'summary.json')
            require(summary['completed'] is True, 'Interrupted match batch must be inspected; never restart it')
            require(summary['plan_sha256'] == sha(run_root / 'PLAN.json'), 'Match plan binding changed')
            plan = read(run_root / 'PLAN.json')
            require(plan['config'] == config and plan['admission_sha256'] == sha(rd / 'ADMISSION.json'),
                    'Completed batch belongs to another configuration/admission; use a fresh round')
            return run_root
        require(not run_root.exists(), 'Claimed batch cannot be relaunched')
        require((sys.platform.startswith('linux') or sys.platform == 'win32') and sys.version_info[:2] == (3, 11),
                'Actual SC2 requires Linux or Windows with Python 3.11; offline v3 tests do not')
        verify_config(config)
        parent = read(rd / 'shared_input/parent/root.json')['name']
        versions = {parent: {'version_id': parent, 'controller': 'policy', 'path': 'shared_input/parent',
                            'identity': bundle_identity(rd / 'shared_input/parent')},
                    admission['candidate_id']: {'version_id': admission['candidate_id'], 'controller': 'policy',
                                                'path': 'admitted', 'identity': admission['identity']}}
        rows = [{'match_id': name(f'{i:02d}-{version}'), 'version_id': version, 'seed': seed,
                 **({'ai_race': race_for(config, seed)} if race_for(config, seed) else {}),
                 **({'difficulty': difficulty_for(config, seed)} if config.get('seed_difficulties') is not None else {})}
                for i, seed in enumerate(config['seeds']) for version in versions]
        rows += selfplay_rows(config.get('selfplay_seeds', []), admission['candidate_id'], parent)
        if config.get('league_dir') and config.get('league_seeds'):
            from .league import member_descriptor, select_opponents
            opponents = select_opponents(
                config['league_dir'],
                exclude=(parent, admission['candidate_id']),
                max_opponents=config.get('max_league_opponents', 2),
                explicit=config.get('league_opponents'),
            )
            for opp in opponents:
                versions[opp] = member_descriptor(config['league_dir'], opp)
            rows += league_rows(config['league_seeds'], admission['candidate_id'], opponents)
        cache_dir = config.get('result_cache_dir')
        runtime = result_cache.runtime_sources() if cache_dir else None
        cache_keys, hits = {}, {}
        for index, row in enumerate(rows):
            if cache_dir and not row.get('kind'):
                fields = result_cache.key_fields(config, versions[row['version_id']]['identity'], row['seed'], runtime)
                cache_keys[index] = fields
                entry = result_cache.lookup(cache_dir, fields, versions[row['version_id']]['identity'], runtime)
                if entry is not None:
                    hits[index] = entry
        plan = {'schema': 'named-agent-match-plan-v3', 'config': config, 'rows': rows,
                'identities': {k: v['identity'] for k, v in versions.items()},
                'admission_sha256': sha(rd / 'ADMISSION.json'), 'physical_game_limit': len(rows) - len(hits),
                'reused_cached_games': {rows[i]['match_id']: entry['match_dir'] for i, entry in hits.items()}}
        run_root.mkdir()
        write(run_root / 'PLAN.json', plan)
        prefilled = {}
        for index, entry in hits.items():
            result_cache.materialize(entry, run_root / 'matches' / rows[index]['match_id'])
            prefilled[index] = result_cache.cached_row(rows[index], entry, cache_keys[index])
        jobs = [{'row': row, 'config': config, 'versions': versions, 'round_dir': str(rd),
                 'directory': str(run_root / 'matches' / row['match_id']),
                 'receipt_dir': str(run_root / 'jobs' / row['match_id'])} for row in rows]
        execute_plan(run_root, plan, jobs, timeout=config['job_timeout_seconds'],
                     workers=config.get('workers', 4), prefilled=prefilled,
                     invalid_retries=config.get('invalid_retries', 0))
        if cache_dir:
            for index, row in enumerate(read(run_root / 'summary.json')['runs']):
                if index in cache_keys and index not in hits and row['classification'] in result_cache.CACHEABLE:
                    result_cache.store(cache_dir, cache_keys[index], row, run_root / 'matches' / row['match_id'])
        return run_root


def run_league_round_robin(league_dir, *, map_path, sc2path, output_dir, seeds, game_version=None,
                           workers=2, wall_timeout_seconds=3600, game_time_limit_seconds=1200,
                           resume_from=None, pairs_with=None, worker=real_job):
    """Run audited swapped-slot Round-Robin games across every pair in a league pool and update Elo.

    ``resume_from`` is an earlier Round-Robin of the same members and game settings that stopped part-way
    (itself possibly a resume). Only its not_started rows are played here, under their original match ids.
    The played games of every run in the chain are recorded in the ledger under each run's own tag first.
    ``pairs_with`` (member IDs) keeps only the pairs involving one of them, e.g. members just added to a league
    whose other pairs an earlier round-robin already played with the same seeds and settings.
    """
    from .league import member_descriptor, record_external_matches, verify_league
    league_dir = Path(league_dir).resolve()
    run_root = Path(output_dir).resolve()
    require(not run_root.exists(), 'Use a fresh Round-Robin output directory')
    require(isinstance(seeds, list) and 1 <= len(seeds) <= 8
            and all(type(s) is int and 0 <= s < 2**31 for s in seeds)
            and len(set(seeds)) == len(seeds), 'Use 1..8 unique positive seeds')
    require(type(workers) is int and 1 <= workers <= 8, 'workers must be 1..8')
    require(type(game_time_limit_seconds) is int and 5 <= game_time_limit_seconds <= 7200,
            'Invalid game_time_limit_seconds')
    default_version, targets = _game_targets()
    version = default_version if game_version is None else game_version
    require(version in targets, 'Unknown pinned game_version')
    map_path, sc2path = Path(map_path).resolve(), Path(sc2path).resolve()
    require(map_path.is_file() and sc2path.is_dir(), 'Installed map and SC2 directory required')
    pool = verify_league(league_dir)
    member_ids = sorted(pool['members'])
    require(len(member_ids) >= 2, 'Round-Robin requires at least 2 pooled strategies')
    versions = {vid: member_descriptor(league_dir, vid) for vid in member_ids}
    require(pairs_with is None or (isinstance(pairs_with, list) and pairs_with
                                   and set(pairs_with) <= set(member_ids)),
            'pairs_with must list league members')
    rows = []
    pair_idx = 0
    for i, left in enumerate(member_ids):
        for right in member_ids[i + 1:]:
            if pairs_with is not None and not {left, right} & set(pairs_with):
                continue
            for s_idx, seed in enumerate(seeds):
                for slot, players in (('1', {'1': left, '2': right}), ('2', {'1': right, '2': left})):
                    rows.append({
                        'match_id': name(f'rr{pair_idx:02d}-s{s_idx:02d}-p{slot}'),
                        'kind': 'round_robin',
                        'version_id': left,
                        'opponent_id': right,
                        'seed': seed,
                        'players': players,
                        'candidate_slot': slot,
                    })
            pair_idx += 1
    config = {
        'map_path': str(map_path), 'map_sha256': sha(map_path), 'sc2path': str(sc2path),
        'seeds': seeds, 'game_version': version, 'game_step': 8,
        'game_time_limit_seconds': game_time_limit_seconds,
        'wall_timeout_seconds': wall_timeout_seconds, 'workers': workers,
        'job_timeout_seconds': wall_timeout_seconds + 300,
        'league_dir': str(league_dir),
        **({'pairs_with': sorted(pairs_with)} if pairs_with is not None else {}),
    }
    identities = {k: v['identity'] for k, v in versions.items()}
    prior_root = prior_runs = chain = None
    if resume_from is not None:
        prior_root = Path(resume_from).resolve()
        prior_plan, prior_runs = read(prior_root / 'PLAN.json'), read(prior_root / 'summary.json')['runs']
        require(prior_plan['league_dir'] == str(league_dir) and prior_plan['identities'] == identities,
                'resume_from must be a Round-Robin of the same league members')
        require(all(prior_plan['config'][k] == config[k] for k in
                    ('map_sha256', 'seeds', 'game_version', 'game_step', 'game_time_limit_seconds')),
                'resume_from used other game settings')
        by_id = {row['match_id']: row for row in rows}
        require(all(by_id.get(row['match_id']) == row for row in prior_plan['rows'])
                and [r['match_id'] for r in prior_runs] == [r['match_id'] for r in prior_plan['rows']],
                'resume_from has another game list')
        unplayed = {r['match_id'] for r in prior_runs if r['classification'] == 'not_started'}
        require(unplayed, 'resume_from has no unplayed games')
        rows = [row for row in rows if row['match_id'] in unplayed]
        chain, link = [(prior_root, prior_runs)], prior_plan.get('resumed_from')
        while link:
            link_root = Path(link['run_dir'])
            chain.append((link_root, read(link_root / 'summary.json')['runs']))
            link = read(link_root / 'PLAN.json').get('resumed_from')
    plan = {
        'schema': 'named-agent-league-round-robin-v1',
        'config': config,
        'league_dir': str(league_dir),
        'members': member_ids,
        'identities': identities,
        'rows': rows,
        'physical_game_limit': len(rows),
    }
    if prior_root is not None:
        plan['resumed_from'] = {'run_dir': str(prior_root), 'plan_sha256': sha(prior_root / 'PLAN.json'),
                                'played_there': len(prior_runs) - len(rows)}
    run_root.mkdir(parents=True)
    write(run_root / 'PLAN.json', plan)
    jobs = [{'row': row, 'config': config, 'versions': versions, 'round_dir': str(league_dir),
             'directory': str(run_root / 'matches' / row['match_id']),
             'receipt_dir': str(run_root / 'jobs' / row['match_id'])} for row in rows]
    execute_plan(run_root, plan, jobs, worker=worker, timeout=config['job_timeout_seconds'], workers=workers)
    summary = read(run_root / 'summary.json')
    # Undispatched rows of a stopped batch are skipped by record_external_matches; played failures stay unscored.
    if prior_root is not None:
        for link_root, link_runs in reversed(chain):
            record_external_matches(league_dir, link_runs, tag=str(link_root))
    elo = record_external_matches(league_dir, summary['runs'], tag=str(run_root))
    stopped = bool(summary.get('stopped_on_failure'))
    not_started = sum(row['classification'] == 'not_started' for row in summary['runs'])
    return {'run_dir': str(run_root), 'completed': summary['completed'] and not stopped and not not_started,
            'stopped_on_failure': stopped, 'not_started_games': not_started, 'elo': elo}
