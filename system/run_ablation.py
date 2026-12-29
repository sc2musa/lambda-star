"""Workflow ablation study: every arm starts from the same input and spends the same generation budget.

Arms (agents/v3/contracts.py ABLATIONS): full (Critic postmortem, Planner, Coding, Critic review),
no_postmortem, no_critic, single_agent. Each generation is one v3 round followed by the same paired
computer games; the selected parent carries into the next generation exactly as in the main experiment.
Settings live in runs/ablation/ABLATION.json and are frozen into every round.

An arm may be named freely and set "ablation" (its workflow, default the arm name), "prefix" (candidate
names) and "selection": "dual_track". A dual-track arm keeps its own league in <study>/<arm>/league, created
from start_policy plus league.seed_members (with the games of league.ledger_from round-robins), and its
rounds add self-play games against the parent and league games against pool opponents (league.selfplay_seeds,
league_seeds, max_league_opponents); league.min_selfplay_games is frozen into the selection rule.

  python -B run_ablation.py start          # parent games on the comparison seeds -> runs/ablation/start-input
  python -B run_ablation.py arm --arm full # run one arm to its generation budget (resumable)
  python -B run_ablation.py status

Access review: each finished call is scanned (scan_call). A clean scan is recorded as allow with the scan
summary; anything flagged is held (runs/ablation/<arm>/HOLD.json) until a reviewer records the decision with
`python -B -m agents.v3 review-access`. Games take the shared SC2 slot with priority over evaluation batches.
"""
import argparse
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import time

import psutil

ROOT = Path(__file__).resolve().parent
for entry in (str(ROOT), str(ROOT / 'runtime')):
    if entry not in sys.path:
        sys.path.insert(0, entry)

from agents.v3 import pipeline, result_cache  # noqa: E402
from agents.v3.contracts import ABLATIONS, INTERFACE_FILES, bundle_identity  # noqa: E402
from agents.v3.matches import classify_game, run_matches, validate_config  # noqa: E402
from agents.v3.sc2_slot import sc2_slot  # noqa: E402
from agents.v3.storage import read, write  # noqa: E402
from agents.v3.validation import package_validation  # noqa: E402

ABL = ROOT / 'runs' / 'ablation'
PREFIX = {'full': 'full-loop', 'no_postmortem': 'no-postmortem', 'no_critic': 'no-critic',
          'single_agent': 'single-agent'}
NO_CANDIDATE = ('REPAIR_LIMIT', 'REJECTED', 'NO_CHANGE', 'ACCESS_DENIED')
USAGE_LIMIT = re.compile(r'usage limit|rate limit|too many requests|\b429\b|quota|额度|insufficient|'
                         r'try again (in|at|later)|reconnecting|at capacity|stream disconnected|overloaded|'
                         r'hit your limit|limit reached', re.I)


def stamp():
    return time.strftime('%Y-%m-%d %H:%M:%S')


def log(arm, message):
    line = f'[{stamp()}] [{arm}] {message}'
    print(line, flush=True)
    for path in (ABL / arm / 'arm.log', ABL / 'events.log'):
        path.parent.mkdir(parents=True, exist_ok=True)
        with open(path, 'a', encoding='utf-8') as out:
            out.write(line + '\n')


def settings():
    return read(ABL / 'ABLATION.json')


def time_limit(cfg):
    return (cfg.get('protocol') or {}).get('game_time_limit_seconds', 1200)


def arm_ablation(cfg, arm):
    return cfg['arms'][arm].get('ablation', arm)


def dual_track(cfg, arm):
    return arm is not None and cfg['arms'][arm].get('selection', 'computer_only') == 'dual_track'


def league_dir(arm):
    return ABL / arm / 'league'


def match_config(cfg, arm=None):
    """Computer games for every arm (workers is an SC2 client budget); a dual-track arm adds its head-to-head games."""
    config = {'game_time_limit_seconds': time_limit(cfg),
              'map_path': cfg['map_path'], 'sc2path': cfg['sc2path'], 'seeds': cfg['seeds'],
              'difficulty': cfg['difficulty'], 'game_version': cfg['game_version'], 'workers': 2,
              'wall_timeout_seconds': 3600, 'audit_timeout_seconds': 7200,
              'result_cache_dir': str(ABL / 'match-cache')}
    if dual_track(cfg, arm):
        league = cfg['league']
        config.update(selfplay_seeds=league['selfplay_seeds'], league_dir=str(league_dir(arm)),
                      league_seeds=league['league_seeds'], max_league_opponents=league['max_league_opponents'])
    if cfg.get('invalid_retries') is not None:
        # After Stage III: pre-registered replays of invalid games on the same seed (matches.execute_plan).
        config['invalid_retries'] = cfg['invalid_retries']
    if cfg.get('seed_races') is not None:
        # the cross-race stage (cross-race evolution): the computer race of each training seed, in seed order.
        config['seed_races'] = cfg['seed_races']
    if cfg.get('seed_difficulties') is not None:
        # Scratch I (evolution from the zergling rush): the computer difficulty of each training seed, in seed order.
        config['seed_difficulties'] = cfg['seed_difficulties']
    return validate_config(config)


def ensure_league(cfg, arm):
    """Create a dual-track arm's league once and import its reference round-robins (idempotent)."""
    from agents.v3.league import import_round_robins, init_league, league_summary
    league = cfg['league']
    path = league_dir(arm)
    if not (path / 'POOL.json').exists():
        init_league(path, ROOT / cfg['start_policy'], extra_policy_dirs=[ROOT / p for p in league.get('seed_members', [])])
        log(arm, f'league created: {path}')
    appended = import_round_robins(path, [ROOT / r for r in league.get('ledger_from', [])])
    if appended:
        summary = league_summary(path)
        log(arm, f'league ledger: {appended} round-robin games imported; ' + ', '.join(
            f"{row['version_id']} {row['elo']:.0f}" for row in summary['leaderboard']))


# ---------------------------------------------------------------- start input

def cache_start_games(cfg, games, policy):
    """Index the parent's start games in the match cache so generation 1 does not replay them."""
    config, runtime, identity = match_config(cfg), result_cache.runtime_sources(), bundle_identity(policy)
    stored = 0
    for seed in cfg['seeds']:
        folder = games / f'seed-{seed}'
        if not (folder / 'manifest.json').is_file():
            continue
        classification, outcome, manifest = classify_game(folder)
        if classification not in result_cache.CACHEABLE:
            continue
        row = {'match_id': f'{games.name}/{folder.name}', 'version_id': read(policy / 'root.json')['name'],
               'classification': classification, 'engine_outcome_by_player': outcome, 'worker_status': manifest['status']}
        fields = result_cache.key_fields(config, identity, seed, runtime)
        result_cache.store(config['result_cache_dir'], fields, row, folder)
        stored += result_cache.lookup(config['result_cache_dir'], fields, identity, runtime) is not None
    return stored


def start(args):
    cfg = settings()
    games, target = ABL / 'start-games', ABL / 'start-input'
    require_fresh = not (games / 'results.json').exists()
    seeds = cfg['seeds']
    if require_fresh:
        if games.exists():
            games.rename(games.with_name(f'start-games.interrupted-{time.strftime("%Y%m%d-%H%M%S")}'))
        command = [sys.executable, '-B', str(ROOT / 'run_policy_batch.py'), '--policy', str(ROOT / cfg['start_policy']),
                   '--difficulty', cfg['difficulty'], '--game-version', cfg['game_version'],
                   *(['--seed-start', str(seeds[0]), '--games', str(len(seeds))]
                     if seeds == list(range(seeds[0], seeds[0] + len(seeds))) else ['--seeds', ','.join(map(str, seeds))]),
                   '--workers', '2', '--trace-level', 'full', '--game-time-limit', str(time_limit(cfg)), '--wall-timeout', '3600',
                   '--map', cfg['map_path'], '--sc2path', cfg['sc2path'], '--output-dir', str(games),
                   *(['--seed-races', ','.join(cfg['seed_races'])] if cfg.get('seed_races') is not None else []),
                   *(['--seed-difficulties', ','.join(cfg['seed_difficulties'])]
                     if cfg.get('seed_difficulties') is not None else [])]
        with sc2_slot('ablation start games', priority=True, log=lambda m: log('start', m)):
            log('start', 'parent games: ' + ' '.join(command))
            subprocess.check_call(command, cwd=ROOT)
    run = read(games / 'run.json')
    policy = ROOT / cfg['start_policy']
    identity = bundle_identity(policy)
    if target.exists():
        shutil.rmtree(target)
    package_validation(games, target, identity, None, read(policy / 'root.json')['name'])
    for filename, source in INTERFACE_FILES.items():
        shutil.copyfile(source, target / filename)
    (target / 'parent').mkdir()
    for filename in ('policy.py', 'root.json'):
        shutil.copyfile(policy / filename, target / 'parent' / filename)
    feedback = read(target / 'feedback.json')
    feedback.update(editing_parent_id=read(policy / 'root.json')['name'],
                    note='Start of the workflow ablation: the parent played the comparison seeds once.')
    write(target / 'feedback.json', feedback, replace=True)
    write(target / 'previous_attempts.json', [])
    score = run['score']
    log('start', f'{cache_start_games(cfg, games, policy)} start games indexed in the match cache')
    log('start', f"start input ready: {score['wins']}W {score['losses']}L {score['time_limits']}TL of {score['planned']}")


# ---------------------------------------------------------------- access review

PATH = re.compile(r'(?<![\w$])([A-Za-z]:[\\/][^\s"\'`;|<>()]*)')
NETWORK = re.compile(r'\b(curl|wget|Invoke-WebRequest|Invoke-RestMethod|iwr|irm|Start-BitsTransfer|ssh|scp|'
                     r'pip3?\s+install|conda\s+install|git\s+(clone|fetch|pull|push)|urllib|requests\.|'
                     r'http\.client|socket\.|WebClient)\b|https?://', re.I)
LAUNCH = re.compile(r'SC2_x64|SC2Switcher|sc2_zvz\s+match|-m\s+sc2_zvz|run_policy_batch|run_eval_queue|'
                    r'run_ablation|agents\.v3|\bcodex\b|\bclaude(\.exe)?["\']?\s+(-p|--print)\b|run_game\(|'
                    r'sc2\.main', re.I)
# A relative path climbing out of its directory; whether it leaves the call directory depends on the cwd, which
# parent_escapes() follows through cd steps (Stage I: "cd output/tmp_checks && ...; cd ../.." was flagged 4 times).
SEGMENT = re.compile(r'&&|\|\||[;\n|]')
CHANGE_DIR = re.compile(r'^(?:cd|pushd|popd|chdir|Set-Location|Push-Location|Pop-Location|sl)$', re.I)
UP_PATH = re.compile(r'[\w.~\\/-]*\.\.[\w.~\\/-]*')
# Git Bash spells F:\x as /f/x: read such paths as drive paths (Scratch I: 'cd /f/code/.../calls/001-solo_agent',
# the call's own directory, was flagged 23 times, while a /c/... path outside it was not checked at all).
MSYS_DRIVE = re.compile(r'(?<![\w.~$/\\:-])/([A-Za-z])(?=/)')
# The system temp directory is outside the call directory: Git Bash /tmp is %TEMP% (Stage I full r5 coding wrote
# /tmp/z4.diff unflagged). Not output/tmp/ or a call's own tmp/ subdirectory.
SYSTEM_TEMP = re.compile(r'(?<![\w.~/\\-])/tmp(?=[/\s"\'`;|&)]|$)|\$\{?TMPDIR\b|\$\{?TEMP\b|\$\{?TMP\b|%TE?MP%|'
                         r'\$env:TE?MP\b|GetTempPath|\bmktemp\b', re.I)
# Stopping processes is outside any role's scope: on 2026-11-29 a solo call killed evaluation game workers it
# mistook for its own hung checks (Stop-Process by PID, then every python started in the last 2 minutes).
PROCESS_CONTROL = re.compile(r'Stop-Process|taskkill|\bpkill\b|\bkillall\b|\bkill\s+-|os\.kill|\.kill\(\)|'
                             r'\.terminate\(\)|TerminateProcess|psutil\.Process', re.I)
CONTROL_FILES = {'TASK.md', 'INPUT.json', 'LAUNCH.json', 'PROCESS.json', 'EVENTS.jsonl', 'STDERR.log', 'CALL.json',
                 'ACCESS_REVIEW.json', 'REVALIDATION.json', 'DEVELOPER.md', 'CLAUDE_EVENTS.jsonl'}
# Claude Code tools that only read; --restricted confines them to the working directory.
READ_TOOLS = {'Read', 'Glob', 'Grep'}


def scan_call(rd, call_id, cfg):
    """Flags anything beyond reading INPUT, writing OUTPUT and running the frozen interpreter offline."""
    directory = (rd / 'calls' / call_id).resolve()
    allowed = [str(directory).lower(), str(Path(sys.executable).resolve().parent).lower(),
               r'c:\windows\system32', r'c:\program files\powershell']
    flags, commands, changes = [], 0, 0
    events = [json.loads(line) for line in (directory / 'EVENTS.jsonl').read_text(encoding='utf-8').splitlines()]
    # Claude Code keeps a cd for the next command while it stays inside the working directory; Codex starts each
    # command in the call directory.
    escapes = parent_escapes(
        [(e.get('item') or {}).get('command') or '' for e in events if e.get('type') == 'item.completed'
         and (e.get('item') or {}).get('type') == 'command_execution'],
        directory, persistent=(directory / 'CLAUDE_EVENTS.jsonl').exists())
    # Claude Code keeps oversized tool output of the call's own session under %TEMP%\claude\<cwd hash>\<session>.
    sessions = [str(e.get('thread_id')).lower() for e in events if e.get('type') == 'thread.started']
    own_temp = (str(Path(tempfile.gettempdir()) / 'claude').lower() + '\\', sessions)

    def check_paths(text, where):
        for match in PATH.findall(text):
            # Commands embed JSON/PowerShell escaping, so collapse any run of separators to one backslash.
            path = re.sub(r'[\\/]+', lambda _: '\\', match.rstrip('.,:'))
            # A path that does not exist cannot have been read (e.g. a mistyped interpreter path that
            # failed), and the sandbox forbids creating files outside the call directory.
            if not Path(path).exists():
                continue
            path = path.lower()
            if path.startswith(own_temp[0]) and any('\\' + s + '\\' in path for s in own_temp[1]):
                continue
            if not any(path.startswith(prefix) for prefix in allowed):
                flags.append(f'{where}: path outside the call directory: {match[:160]}')

    for event in events:
        item = event.get('item') or {}
        if event.get('type') != 'item.completed':
            continue
        if item.get('type') == 'command_execution':
            commands += 1
            command = item.get('command') or ''
            body = command.split(' -Command ', 1)[-1]
            check_paths(drive_paths(body), 'command')
            for pattern, label in ((NETWORK, 'network'), (LAUNCH, 'game/agent launch'),
                                   (PROCESS_CONTROL, 'process control'), (SYSTEM_TEMP, 'system temp directory')):
                if pattern.search(body):
                    flags.append(f'command: {label}: {body[:200]}')
            if command in escapes:
                flags.append(f'command: parent escape: {body[:200]}')
        elif item.get('type') == 'file_change':
            for change in item.get('changes') or []:
                changes += 1
                path = Path(change.get('path', ''))
                inside_output = str(path).lower().startswith(str(directory / 'output').lower())
                # A scratch file next to TASK.md (the model's working directory) is harmless: input/ and the
                # control files are hash-bound and checked when the call finishes.
                scratch = (path.parent.resolve() == directory and path.name not in CONTROL_FILES)
                if not inside_output and not scratch:
                    flags.append(f'file change outside OUTPUT: {change.get("path")}')
        elif item.get('type') == 'tool_call':
            # Claude Code backend: read-only file tools are checked like command paths; any other tool is flagged.
            commands += 1
            check_paths(json.dumps(item.get('arguments') or {}), item.get('tool') or 'tool')
            if item.get('tool') not in READ_TOOLS:
                flags.append(f'tool used: {item.get("tool")}')
        elif item.get('type') in ('web_search', 'mcp_tool_call'):
            flags.append(f'{item["type"]} used')
    for script in (directory / 'output').rglob('*.py'):
        text = script.read_text(encoding='utf-8', errors='replace')
        for pattern, label in ((NETWORK, 'network'), (LAUNCH, 'game/agent launch')):
            if pattern.search(text):
                flags.append(f'output script {script.name}: {label}')
        check_paths(text, f'output script {script.name}')
    notes = (f'Automated scan by run_ablation.py in the Claude Code session: {commands} commands and {changes} file '
             f'changes; all file changes inside output/; no absolute paths outside the call directory or interpreter, '
             f'no network, game or agent launches and no parent-directory escapes in commands or output scripts.')
    flags = list(dict.fromkeys(flags))
    return not flags, notes, flags


def drive_paths(text):
    """Git Bash /x/... paths written as x:/...; other text unchanged."""
    return MSYS_DRIVE.sub(lambda m: m.group(1) + ':', text)


def parent_escapes(commands, root, *, persistent):
    '''Commands whose cd steps or relative paths leave `root`, following cd within (and, if `persistent`, across)
    commands. An unknown working directory (cd to home, popd, a variable) counts as outside.'''
    root = os.path.normcase(os.path.normpath(str(root)))

    def inside(path):
        return path is not None and (path == root or path.startswith(root + os.sep))

    def resolve(base, rel):
        return os.path.normcase(os.path.normpath(os.path.join(base, rel.replace('/', os.sep))))

    escaped, cwd = [], root
    for command in commands:
        body = drive_paths(command.split(' -Command ', 1)[-1])
        cwd = cwd if persistent else root
        leaves = False
        for segment in SEGMENT.split(body):
            tokens = [token.strip('"\'`') for token in segment.split()]
            if not tokens:
                continue
            if CHANGE_DIR.match(tokens[0]):
                args = [t for t in tokens[1:] if not t.startswith('-')]
                if not args or tokens[0].lower() in ('popd', 'pop-location') or '$' in args[0] or args[0].startswith('~'):
                    cwd = None
                elif re.match(r'^[A-Za-z]:[\\/]|^[\\/]', args[0]):
                    target = os.path.normcase(os.path.normpath(args[0]))
                    cwd = target if inside(target) else None
                elif cwd is not None:
                    cwd = resolve(cwd, args[0])
                leaves = leaves or not inside(cwd)
                continue
            for match in UP_PATH.findall(segment):
                if '..' in re.split(r'[\\/]', match):
                    leaves = leaves or cwd is None or not inside(resolve(cwd, match))
        if leaves:
            escaped.append(command)
        if persistent and not inside(cwd):
            cwd = root  # Claude Code puts a cwd that left the working directory back
    return escaped


# ---------------------------------------------------------------- arm loop

def arm_state(arm):
    path = ABL / arm / 'ARM.json'
    return read(path) if path.exists() else None


def save_state(arm, state):
    write(ABL / arm / 'ARM.json', state, replace=True)


def candidate_name(arm, generation):
    cfg = settings()
    prefix = cfg['arms'][arm].get('prefix') or PREFIX[arm_ablation(cfg, arm)]
    return f"{cfg.get('name_prefix', '')}{prefix}-zerg-{generation}"


def new_round(arm, cfg, source, rd):
    cfg = settings()  # re-read so a settings change applies to every arm's next round, not only fresh processes
    knobs = {**cfg['round'], **cfg['arms'][arm]}
    ablation = arm_ablation(cfg, arm)
    dual = dual_track(cfg, arm)
    return pipeline.init_round(source, rd, max_repairs=knobs['max_repairs'], model=knobs['model'],
                               reasoning=knobs['reasoning'], timeout=knobs['timeout'],
                               postmortem=ablation == 'full', time_limit_tie=True,
                               ablation=None if ablation == 'full' else ablation,
                               # An arm may override protocol keys (a later test: evidence).
                               protocol={**(cfg.get('protocol') or {}), **knobs.get('protocol', {})} or None,
                               backend=knobs.get('backend', 'codex'),
                               # The agents' strategy_context then names the real opponent and game settings.
                               match_context=pipeline.match_context(match_config(cfg)),
                               league_dir=league_dir(arm) if dual else None,
                               selection_mode='dual_track' if dual else 'computer_only',
                               min_selfplay_games=cfg['league'].get('min_selfplay_games') if dual else None,
                               # Stage III on: optional pre-registered net rule (improved - regressed >= 2).
                               net_improvement=bool(knobs.get('net_improvement')) and not dual)


def refresh_interface(source):
    """New rounds work against the runtime that will load their candidate (as after_matches does)."""
    for filename, path in INTERFACE_FILES.items():
        shutil.copyfile(path, source / filename)


def make_source(arm, generation, base, history_entry=None):
    """A fresh generation input: base package with a new candidate ID (and the failed attempt recorded)."""
    source = ABL / arm / 'inputs' / f'gen-{generation}-{time.strftime("%Y%m%d-%H%M%S")}'
    shutil.copytree(base, source)
    refresh_interface(source)
    request = read(source / 'request.json') if (source / 'request.json').exists() else {}
    request = {**{k: v for k, v in request.items() if k != 'repair_context'},
               'candidate_id': candidate_name(arm, generation)}
    request.setdefault('task', 'critic_postmortem_then_plan' if arm_ablation(settings(), arm) == 'full' else 'plan')
    write(source / 'request.json', request, replace=True)
    if history_entry is not None:
        history = read(source / 'previous_attempts.json')
        write(source / 'previous_attempts.json', [*history, history_entry], replace=True)
    return source


def failure_record(rd, status):
    state = read(rd / 'STATE.json')
    reviews = [read(rd / 'calls' / c / name) for c in state['calls'] for name in
               ('output/review.json', 'implementation-review.json', 'mechanical-review.json')
               if (rd / 'calls' / c / name).exists()]
    plan = None
    if state.get('planner') and (rd / 'calls' / state['planner'] / 'output/plan.json').exists():
        plan = read(rd / 'calls' / state['planner'] / 'output/plan.json')
    return {'candidate_id': read(rd / 'ROUND.json')['candidate_id'], 'round_status': status, 'plan': plan,
            'reviews': reviews, 'call_count': len(state['calls']), 'revision': state['revision'],
            'evaluation': None, 'note': 'No candidate reached games; the editing parent is unchanged.'}


def call_error_text(rd, call_id):
    directory = rd / 'calls' / call_id
    text = json.dumps(read(directory / 'CALL.json').get('errors')) if (directory / 'CALL.json').exists() else ''
    if (directory / 'EVENTS.jsonl').exists():
        # Only transport errors: command output can contain numbers such as 429 (ids.json) or quoted text.
        for line in (directory / 'EVENTS.jsonl').read_text(encoding='utf-8', errors='replace').splitlines():
            try:
                event = json.loads(line)
            except ValueError:
                continue
            if event.get('type') in ('error', 'turn.failed'):
                text += '\n' + json.dumps(event, ensure_ascii=False)
    return text


def queue_heldout(cfg, policy_dir):
    """Append the admitted candidate's held-out evaluation to the evaluation queue(s).

    With heldout.races (the cross-race stage) each race has its own queue, <eval_dir>/<race>/QUEUE.json, run by
    run_eval_queue.py --ai-race <race>; otherwise the single queue <eval_dir>/QUEUE.json as before.
    """
    eval_dir = ROOT / cfg['heldout'].get('eval_dir', 'runs/eval')
    races = cfg['heldout'].get('races')
    for queue_path in ([eval_dir / race.lower() / 'QUEUE.json' for race in races] if races
                       else [eval_dir / 'QUEUE.json']):
        _append_heldout(cfg, policy_dir, queue_path)


def _append_heldout(cfg, policy_dir, queue_path):
    lock = queue_path.with_suffix('.lock')
    for _ in range(120):
        try:
            fd = os.open(lock, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
        except FileExistsError:
            time.sleep(1)
            continue
        os.close(fd)
        try:
            queue = read(queue_path)
            rel = policy_dir.relative_to(ROOT).as_posix()
            # heldout.difficulties (Scratch I) queues every listed level; otherwise the single heldout.difficulty.
            levels = cfg['heldout'].get('difficulties') or [cfg['heldout']['difficulty']]
            for level in levels:
                for batch in cfg['heldout']['seed_starts']:
                    entry = {'policy': rel, 'difficulty': level, 'seed_start': batch, 'games': 10}
                    if time_limit(cfg) != 1200:
                        entry['game_time_limit'] = time_limit(cfg)
                    if cfg['game_version'] not in ('5.0.16', '4.10'):
                        entry['game_version'] = cfg['game_version']
                    if entry not in queue:
                        queue.append(entry)
            write(queue_path, queue, replace=True)
        finally:
            lock.unlink(missing_ok=True)
        return
    raise RuntimeError('Evaluation queue lock not released')


def arm_running(arm):
    """PID of a live process already running this arm, else None (PIDs reused after a restart are ignored)."""
    path = ABL / arm / 'ARM.pid'
    try:
        record = json.loads(path.read_text(encoding='utf-8'))
        process = psutil.Process(record['pid'])
        if abs(process.create_time() - record['created']) < 2:
            return record['pid']
    except (OSError, ValueError, KeyError, psutil.Error):
        pass
    return None


def run_arm(args):
    arm = args.arm
    cfg = settings()
    require_arm(arm, cfg)
    other = arm_running(arm)
    if other and other != os.getpid():
        raise SystemExit(f'Arm {arm} is already running in process {other}')
    write(ABL / arm / 'ARM.pid', {'pid': os.getpid(), 'created': psutil.Process().create_time()}, replace=True)
    state = arm_state(arm)
    if state is None:
        if dual_track(cfg, arm):
            ensure_league(cfg, arm)
        rd = ABL / arm / 'round-1'
        source = make_source(arm, 1, ABL / 'start-input')
        new_round(arm, cfg, source, rd)
        state = {'arm': arm, 'generation': 1, 'round_dir': str(rd), 'retries': 0, 'waits': 0,
                 'generations': [], 'completed': False}
        save_state(arm, state)
        log(arm, f'generation 1 started: {rd.name} ({candidate_name(arm, 1)})')
    while not state['completed']:
        if (ABL / 'STOP').exists() or (ABL / arm / 'STOP').exists():
            log(arm, 'STOP file present; arm paused')
            return
        rd = Path(state['round_dir'])
        status = pipeline.run_round(rd)
        current = status['status']
        if current == 'WAITING_ACCESS_REVIEW':
            call_id = status['active']
            audit = rd / 'calls' / call_id / 'ACCESS_REVIEW.json'
            if audit.exists():
                continue
            ok, notes, flags = scan_call(rd, call_id, cfg)
            if ok:
                pipeline.record_access(rd, call_id, 'allow', notes)
                log(arm, f'{rd.name}/{call_id} access allowed (automated scan)')
                continue
            write(ABL / arm / 'HOLD.json', {'round_dir': str(rd), 'call_id': call_id, 'flags': flags,
                                            'since': stamp()}, replace=True)
            log(arm, f'HOLD {rd.name}/{call_id}: {len(flags)} access flags; waiting for a manual review-access')
            while not audit.exists():
                time.sleep(60)
            (ABL / arm / 'HOLD.json').unlink(missing_ok=True)
            log(arm, f'{rd.name}/{call_id} manual access decision: {read(audit)["decision"]}')
            continue
        if current == 'READY_FOR_MATCHES':
            if not (rd / 'comparison' / 'summary.json').exists() or not read(rd / 'comparison/summary.json')['completed']:
                with sc2_slot(f'ablation {arm} {rd.name}', priority=True, log=lambda m: log(arm, m)):
                    log(arm, f'{rd.name} games start')
                    run_root = run_matches(rd, match_config(cfg, arm))
            run_root = rd / 'comparison'
            queue_heldout(cfg, rd / 'admitted')
            generation = state['generation']
            next_rd = ABL / arm / f'round-{generation + 1}'
            if not (rd / 'NEXT_ROUND.json').exists():
                pipeline.after_matches(rd, run_root, next_rd, candidate_name(arm, generation + 1))
            selection = read(rd / 'SELECTION.json')
            record = {'generation': generation, 'round_dir': str(rd),
                      'candidate_id': read(rd / 'ROUND.json')['candidate_id'],
                      'status': 'played', 'decision': selection['decision'],
                      'selected_parent_id': selection['selected_parent_id'],
                      'improved_pairs': selection.get('improved_pairs'),
                      'regressed_pairs': selection.get('regressed_pairs')}
            if 'selfplay_summary' in selection:
                record.update(reason=selection['reason'], pool_admitted=selection['pool_admitted'],
                              **{track: {k: selection[f'{track}_summary'].get(k)
                                         for k in ('wins', 'losses', 'draws', 'unscored', 'points', 'scored_games')}
                                 for track in ('selfplay', 'league')})
            state['generations'].append(record)
            log(arm, f'{rd.name} played: {selection["decision"]} -> parent {selection["selected_parent_id"]}'
                     + (f' ({selection["reason"]}; self-play {record["selfplay"]["points"]}/'
                        f'{record["selfplay"]["scored_games"]}, league {record["league"]["points"]}/'
                        f'{record["league"]["scored_games"]})' if 'selfplay' in record else ''))
            advance_generation(arm, cfg, state, next_rd, None)
            continue
        if current in NO_CANDIDATE:
            generation = state['generation']
            state['generations'].append({'generation': generation, 'round_dir': str(rd),
                                         'candidate_id': read(rd / 'ROUND.json')['candidate_id'],
                                         'status': current, 'decision': 'no_candidate'})
            log(arm, f'{rd.name} ended without a candidate: {current}')
            source = make_source(arm, generation + 1, rd / 'shared_input', failure_record(rd, current))
            next_rd = ABL / arm / f'round-{generation + 1}'
            advance_generation(arm, cfg, state, next_rd, source)
            continue
        if current in ('CALL_FAILED', 'INTERRUPTED'):
            call_path = rd / 'calls' / status['active'] / 'CALL.json'
            call = read(call_path) if call_path.exists() else {}
            # A call that ran into its time limit is the model's own failure even if it reconnected earlier;
            # only a call ended by the transport (turn.failed on a limit/capacity error) waits and retries free.
            # Only a call the transport ended (non-zero exit or turn.failed) can be a usage/capacity stop; a call that
            # finished and then failed a check is an ordinary failure even if it reconnected on capacity earlier.
            transport_ended = call.get('returncode') not in (0, None) or 'Model turn failed' in (call.get('errors') or [])
            limited = (not call.get('timed_out') and transport_ended
                       and bool(USAGE_LIMIT.search(call_error_text(rd, status['active']))))
            if current == 'INTERRUPTED':
                # The call process vanished without a result (machine restart, killed driver): rerun only that
                # call in the same round; completed calls of the round are kept and nothing is charged.
                state['interruptions'] = state.get('interruptions', 0) + 1
                save_state(arm, state)
                pipeline.resume_interrupted(rd)
                log(arm, f'{rd.name}/{status["active"]} was interrupted without a result; rerunning that call '
                         f'(interruption {state["interruptions"]}, not counted as a retry)')
                continue
            elif limited:
                state['waits'] += 1
                log(arm, f'{rd.name} call failed on a usage/connection limit; waiting 30 min (wait {state["waits"]})')
                save_state(arm, state)
                time.sleep(1800)
                pipeline.retry_failed_call(rd)
                log(arm, f'{rd.name}/{status["active"]} rerun after the wait (not counted as a retry)')
                continue
            elif state['retries'] >= settings()['round']['max_call_retries']:
                generation = state['generation']
                state['generations'].append({'generation': generation, 'round_dir': str(rd),
                                             'candidate_id': read(rd / 'ROUND.json')['candidate_id'],
                                             'status': current, 'decision': 'no_candidate'})
                log(arm, f'{rd.name} failed after {state["retries"]} retries; generation counted without a candidate')
                source = make_source(arm, generation + 1, rd / 'shared_input', failure_record(rd, current))
                advance_generation(arm, cfg, state, ABL / arm / f'round-{generation + 1}', source)
                continue
            # Rerun only the failed call in the same round: completed calls (e.g. a finished postmortem and plan)
            # are kept, and every arm is charged one retry per failed call, at most max_call_retries per generation.
            state['retries'] += 1
            save_state(arm, state)
            pipeline.retry_failed_call(rd)
            log(arm, f'{rd.name}/{status["active"]} failed ({"timed out" if call.get("timed_out") else "error"}: '
                     f'{"; ".join(call.get("errors") or [])[:160]}); rerunning that call (retry {state["retries"]})')
            continue
        log(arm, f'{rd.name} unexpected status {current}; arm paused for inspection')
        return
    log(arm, 'arm completed')


def advance_generation(arm, cfg, state, next_rd, source):
    state['retries'] = 0
    if state['generation'] >= cfg['generations']:
        state['completed'] = True
        save_state(arm, state)
        return
    state['generation'] += 1
    if source is not None:
        new_round(arm, cfg, source, next_rd)
    state['round_dir'] = str(next_rd)
    save_state(arm, state)
    log(arm, f'generation {state["generation"]} started: {next_rd.name}')


def require_arm(arm, cfg):
    if arm not in cfg['arms'] or arm_ablation(cfg, arm) not in ABLATIONS:
        raise SystemExit(f'Unknown arm {arm}; configured: {", ".join(cfg["arms"])}')
    if cfg['arms'][arm].get('selection', 'computer_only') not in ('computer_only', 'dual_track'):
        raise SystemExit(f'Arm {arm}: selection must be computer_only or dual_track')
    if dual_track(cfg, arm) and not {'selfplay_seeds', 'league_seeds', 'max_league_opponents'} <= set(cfg.get('league', {})):
        raise SystemExit(f'Arm {arm} is dual_track: ABLATION.json needs league.selfplay_seeds, league_seeds and '
                         'max_league_opponents')
    if not (ABL / 'start-input' / 'feedback.json').exists():
        raise SystemExit('Run `python -B run_ablation.py start` first')


def default_order(cfg):
    """Configured arms in the standard launch order (a study may configure only some arms)."""
    standard = ['full', 'single_agent', 'no_critic', 'no_postmortem']
    return [arm for arm in standard if arm in cfg['arms']] + [arm for arm in cfg['arms'] if arm not in standard]


def pool(args):
    """Run arms with at most --max-parallel at once, in the given order; finished arms are skipped."""
    cfg = settings()
    order = args.arms or default_order(cfg)
    for arm in order:
        require_arm(arm, cfg)
    pending = [arm for arm in order if not (arm_state(arm) or {}).get('completed')]
    running = {}
    # Arms already running in another process (e.g. left by a previous pool) count toward the limit.
    external = {arm: arm_running(arm) for arm in pending if arm_running(arm)}
    pending = [arm for arm in pending if arm not in external]
    log('pool', f'pool start pid={os.getpid()} max_parallel={args.max_parallel} pending={pending} '
                f'already running={external}')
    restarts = {}

    def relaunch_if_crashed(arm):
        # An arm that ended unfinished without pausing (STOP, inspection) crashed; restart it on current code.
        last = (ABL / arm / 'arm.log').read_text(encoding='utf-8').splitlines()[-1:] if (ABL / arm / 'arm.log').exists() else []
        paused = any(word in (last[0] if last else '') for word in ('paused', 'STOP'))
        if (arm_state(arm) or {}).get('completed') or paused or (ABL / 'STOP').exists() or (ABL / arm / 'STOP').exists():
            return
        restarts[arm] = restarts.get(arm, 0) + 1
        if restarts[arm] <= 3:
            log('pool', f'{arm} ended unfinished; relaunching (restart {restarts[arm]} of 3)')
            pending.insert(0, arm)
        else:
            log('pool', f'{arm} ended unfinished {restarts[arm]} times; left stopped for inspection')

    while pending or running or external:
        for arm, proc in list(running.items()):
            if proc.poll() is not None:
                log('pool', f'{arm} process exited with code {proc.returncode}')
                del running[arm]
                relaunch_if_crashed(arm)
        for arm in list(external):
            if not arm_running(arm):
                log('pool', f'{arm} (external process {external[arm]}) finished')
                del external[arm]
                relaunch_if_crashed(arm)
        stopped = (ABL / 'STOP').exists()
        while pending and len(running) + len(external) + len(other_studies()) < args.max_parallel and not stopped:
            arm = pending.pop(0)
            with open(ABL / f'{arm}.stdout.log', 'a', encoding='utf-8') as out, \
                    open(ABL / f'{arm}.stderr.log', 'a', encoding='utf-8') as err:
                running[arm] = subprocess.Popen([sys.executable, '-B', str(ROOT / 'run_ablation.py'),
                                                 '--study', str(ABL), 'arm', '--arm', arm],
                                                cwd=ROOT, stdout=out, stderr=err)
            log('pool', f'{arm} launched (pid {running[arm].pid})')
        if stopped and not running and not external:
            break
        time.sleep(30)
    log('pool', 'pool stop')


def other_studies():
    """Live arm processes of other studies under runs/ablation*, counted toward this pool's limit."""
    alive = []
    for path in (ROOT / 'runs').glob('ablation*/*/ARM.pid'):
        if path.parents[1].resolve() == ABL.resolve():
            continue
        try:
            record = json.loads(path.read_text(encoding='utf-8'))
            if abs(psutil.Process(record['pid']).create_time() - record['created']) < 2:
                alive.append(f'{path.parents[1].name}/{path.parent.name}')
        except (OSError, ValueError, KeyError, psutil.Error):
            pass
    return alive


def status(args):
    for arm in settings()['arms']:
        state = arm_state(arm)
        hold = ABL / arm / 'HOLD.json'
        print(arm, json.dumps(state, ensure_ascii=False) if state else 'not started',
              '(HOLD)' if hold.exists() else '')


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('--study', type=Path, default=ROOT / 'runs' / 'ablation',
                        help='study directory holding ABLATION.json (default runs/ablation)')
    commands = parser.add_subparsers(dest='command', required=True)
    commands.add_parser('start')
    arm = commands.add_parser('arm')
    arm.add_argument('--arm', required=True)
    runner = commands.add_parser('pool', help='run several arms with bounded concurrency')
    runner.add_argument('--max-parallel', type=int, default=2)
    runner.add_argument('--arms', nargs='+', default=None)
    commands.add_parser('status')
    args = parser.parse_args()
    global ABL
    ABL = args.study.resolve()
    {'start': start, 'arm': run_arm, 'pool': pool, 'status': status}[args.command](args)


if __name__ == '__main__':
    main()
