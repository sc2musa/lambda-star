"""Package every game result with its policy trace, a summary and bounded event context."""
from collections import Counter
import gzip
import json
import zlib
from pathlib import Path
import shutil

from .storage import inside, name, read, require, sha, write
from .evaluation import METRIC_DEFINITIONS
from .army_activity import ArmyActivity

WINDOWS = (30, 120, 300, 600, 900)


def open_trace(path):
    path = Path(path)
    return gzip.open(path, 'rt', encoding='utf-8') if path.name.endswith('.gz') else path.open(encoding='utf-8')


def trace_file(folder, slot):
    """Policy traces are gzip JSON lines; older games wrote plain .jsonl."""
    compressed = Path(folder) / f'policy-player-{slot}.jsonl.gz'
    return compressed if compressed.exists() else Path(folder) / f'policy-player-{slot}.jsonl'


def trace_lines(stream):
    """Lines of a trace; a game killed mid-write leaves a truncated gzip tail, which ends the trace."""
    try:
        yield from stream
    except EOFError:
        return


def summarize_trace(path, *, max_clips=32, clip_bytes=8 * 1024 * 1024):
    require(type(max_clips) is int and max_clips > 0, 'Positive clip count required')
    require(type(clip_bytes) is int and clip_bytes > 0, 'Positive clip byte budget required')
    with open_trace(path) as stream:
        summary = _summarize_records(trace_lines(stream), max_clips=max_clips)
    with open_trace(path) as stream:
        summary['clips'] = _read_context(trace_lines(stream), summary['clips'], clip_bytes)
    return summary


def _select_anchors(important, samples, last, limit):
    """Keep first occurrences, fixed windows and the final tick before filling gaps."""
    choices = {item['anchor_line']: dict(item) for item in samples}
    choices.update({line: dict(item) for line, item in important.items()})
    if last:
        line = last['line']
        previous = choices.get(line, {}).get('reasons', [])
        terminal = {'anchor_line': line, 'game_seconds': last['game_seconds'],
                    'reasons': [*previous, 'last_observation']}
        choices[line] = terminal
        important = {**important, line: terminal}
    protected = sorted(important.values(), key=lambda item: (
        'last_observation' in item['reasons'],
        any(reason.startswith('time_window_') for reason in item['reasons']),
        item['anchor_line']), reverse=True)
    selected = {item['anchor_line']: item for item in protected[:limit]}
    while len(selected) < min(limit, len(choices)):
        remaining = [item for line, item in choices.items() if line not in selected]
        chosen = max(remaining, key=lambda item: (
            min(abs(item['game_seconds'] - kept['game_seconds']) for kept in selected.values())
            if selected else 0, item['anchor_line']))
        selected[chosen['anchor_line']] = chosen
    return [selected[line] for line in sorted(selected)]


def _read_context(stream, anchors, byte_budget):
    # Divide the budget across the whole match. A large opening record cannot
    # consume the space reserved for a late-game anchor. Prefer closer records.
    clips = [{**anchor, 'records': [], 'context_truncated': False, 'anchor_omitted': False}
             for anchor in anchors]
    if not clips:
        return clips
    encode_size = lambda value: len(json.dumps(value, ensure_ascii=False).encode('utf-8'))
    quota = max(0, byte_budget // len(clips) - max(encode_size(clip) for clip in clips) - 2)
    requested = {}
    for index, clip in enumerate(clips):
        for line in range(max(1, clip['anchor_line'] - 4), clip['anchor_line'] + 5):
            requested.setdefault(line, []).append(index)
    sizes = [{} for _ in clips]
    used = [0 for _ in clips]
    for number, raw in enumerate(stream, 1):
        if number not in requested:
            continue
        wrapped = {'line': number, 'event': json.loads(raw)}
        size = encode_size(wrapped) + 2
        for index in requested[number]:
            clip = clips[index]
            if size > quota:
                clip['context_truncated'] = True
                continue
            clip['records'].append(wrapped)
            sizes[index][number] = size
            used[index] += size
            while used[index] > quota:
                farthest = max(clip['records'], key=lambda record: abs(record['line'] - clip['anchor_line']))
                clip['records'].remove(farthest)
                used[index] -= sizes[index].pop(farthest['line'])
                clip['context_truncated'] = True
    for clip in clips:
        clip['anchor_omitted'] = not any(r['line'] == clip['anchor_line'] for r in clip['records'])
    # Even metadata might exceed an unusually tiny caller-provided budget.
    # Remove an entire clip instead of presenting fabricated or partial records.
    while clips and encode_size(clips) > byte_budget:
        clips.pop(0)
    return clips


def _state_bytes(state):
    return len(json.dumps(state, separators=(',', ':'), default=repr))


def _summarize_records(stream, *, max_clips):
    windows, counts, reasons = {}, Counter(), Counter()
    previous_units = None
    important, samples = {}, []
    last, lines, prior_loop = None, 0, -1
    metrics, seen_zerglings = {}, set()
    durations = {second: {'supply_blocked_seconds': 0.0, 'larva_starved_seconds': 0.0} for second in (300, 600)}
    previous_time, previous_flags = None, {}
    state, state_sizes = None, {}
    rejected_intents, tick_ms = 0, []
    activity = ArmyActivity()
    for number, raw in enumerate(stream, 1):
        event = json.loads(raw)
        lines = number
        counts[event.get('event', 'unknown')] += 1
        triggers = []
        if event.get('event') == 'policy_state':
            if isinstance(state, dict) and isinstance(event['state'], dict) and state.get('mode') != event['state'].get('mode'):
                triggers.append('policy_mode_changed')
            state = event['state']
        elif event.get('event') == 'policy_exception':
            triggers.append('policy_exception')
        elif event.get('event') == 'policy_tick':
            obs = event['observation']
            activity.observe(obs, state, number)
            loop = obs['game_loop']
            require(type(loop) is int and loop > prior_loop, 'Policy ticks must be strictly chronological')
            prior_loop = loop
            units = obs['own_units']
            tags = {u['tag'] for u in units if u['tag'] > 0}
            by_type = Counter(str(u['unit_type']) for u in units if u['tag'] > 0)
            ready = Counter(str(u['unit_type']) for u in units if u['tag'] > 0 and u.get('build_progress', 1) >= 1)
            seen_zerglings.update(u['tag'] for u in units if u['tag'] > 0 and u['unit_type'] == 105
                                 and u.get('build_progress', 1) >= 1)
            seconds = obs['game_seconds']
            if previous_time is not None:
                for cutoff, totals in durations.items():
                    elapsed = max(0, min(seconds, cutoff) - min(previous_time, cutoff))
                    for key in totals:
                        totals[key] += elapsed * previous_flags[key]
            for cutoff in durations:
                if seconds >= cutoff and f'minerals_at_{cutoff}' not in metrics:
                    values = {**durations[cutoff], 'ready_zerglings': ready['105'], 'ready_queens': ready['126'],
                              'ready_larvae': ready['151'], 'zerglings_seen': len(seen_zerglings), 'minerals': obs['minerals'],
                              'vespene': obs['vespene'], 'ready_drones': ready['104'] + ready['116'],
                              'ready_townhalls': ready['86'] + ready['100'] + ready['101'],
                              'ready_extractors': ready['88']}
                    if 'upgrades' in obs:
                        values['completed_upgrades'] = len(set(obs['upgrades']))
                    values['policy_state_bytes'] = _state_bytes(state)
                    metrics.update({f'{key}_at_{cutoff}': value for key, value in values.items()})
            previous_time = seconds
            previous_flags = {'supply_blocked_seconds': obs['supply_left'] <= 0,
                              'larva_starved_seconds': bool((ready['86'] + ready['100'] + ready['101'])
                                                            and ready['89'] and obs['minerals'] >= 150 and not ready['151'])}
            last = {'line': number, 'game_loop': loop, 'game_seconds': obs['game_seconds'],
                    'minerals': obs['minerals'], 'vespene': obs['vespene'],
                    'supply_used': obs['supply_used'], 'supply_cap': obs['supply_cap'],
                    'own_type_counts': dict(by_type), 'visible_enemy_count': len(obs['enemy_units'])}
            for window in WINDOWS:
                if str(window) not in windows and obs['game_seconds'] >= window:
                    windows[str(window)] = last
                    triggers.append('time_window_' + str(window))
            if previous_units is not None and previous_units - tags:
                # Unit disappearance can be death, morphing, or another transition.
                triggers.append('own_entity_disappearance')
            if any(u['tag'] == 0 for u in units):
                triggers.append('own_placeholder')
            if obs['minerals'] >= 1000 and not by_type.get('151'):
                triggers.append('mineral_bank_without_larvae')
            if obs['supply_left'] <= 0:
                triggers.append('supply_blocked')
            for node_id, status in event['visited']:
                counts['node:' + node_id + ':' + status] += 1
            if any(intent['status'] != 'queued' for intent in event['intents']):
                triggers.append('intent_not_queued')
            rejected = [intent for intent in event['intents'] if intent['status'] == 'rejected']
            if rejected:
                # Dropped by the adapter (usually a stale tag kept in state); the game continued.
                triggers.append('intent_rejected')
                rejected_intents += len(rejected)
            if type(event.get('policy_ms')) in (int, float):
                tick_ms.append(event['policy_ms'])
            previous_units = tags
        fresh = [trigger for trigger in triggers if reasons[trigger] == 0]
        reasons.update(triggers)
        # First events are protected. Repeated transitions form a bounded,
        # temporally spread sample instead of taking the first 32 opening events.
        wanted = fresh or [t for t in triggers if t in ('own_entity_disappearance', 'policy_mode_changed')]
        if wanted:
            anchor = {'reasons': wanted, 'anchor_line': number,
                      'game_seconds': last['game_seconds'] if last else 0}
            if fresh:
                important[number] = anchor
            samples.append(anchor)
            if len(samples) > max_clips:
                # Keep both temporal endpoints; drop the most crowded interior.
                crowded = min(range(1, len(samples) - 1), key=lambda i:
                              samples[i + 1]['game_seconds'] - samples[i - 1]['game_seconds']) if max_clips > 1 else 0
                samples.pop(crowded)
    clips = _select_anchors(important, samples, last, max_clips)
    if state is not None:
        metrics['final_policy_state_bytes'] = _state_bytes(state)
        if isinstance(state, dict):
            sizes = {key: len(json.dumps(value, default=repr)) for key, value in state.items()}
            largest = sorted(sizes, key=sizes.get, reverse=True)[:8]
            state_sizes = {key: {'bytes': sizes[key], 'items': len(state[key]) if isinstance(state[key], (list, dict)) else None}
                           for key in largest}
    if activity.samples:
        metrics['peak_army_in_enemy_half'] = activity.peak_forward
        if activity.first_crossing is not None:
            metrics['first_twelve_army_in_enemy_half_seconds'] = activity.first_crossing
    if prior_loop >= 0:
        metrics['rejected_intents'] = rejected_intents
    if tick_ms:
        ordered = sorted(tick_ms)
        metrics['policy_tick_ms_p95'] = round(ordered[min(len(ordered) - 1, int(.95 * len(ordered)))], 3)
        metrics['policy_tick_ms_max'] = round(ordered[-1], 3)
    return {'lines': lines, 'metrics': metrics, 'army_activity': activity.summary(),
            'army_activity_samples': activity.samples,
            'fixed_windows': {str(w): windows.get(str(w)) for w in WINDOWS},
            'event_and_node_counts': dict(counts), 'event_reason_counts': dict(reasons),
            'last_observation': last, 'clips': clips, 'final_state_largest_keys': state_sizes,
            'clip_rule': 'First event reasons, fixed windows, final tick and spread transitions; '
                         'bounded anchors and four nearby records before/after; truncated context is marked; full trace retained. '
                         'policy_tick records hold the observation, visited nodes and intents with their queue status; '
                         'policy_state records hold the whole policy state every 5 game seconds and at the end; '
                         'read_trace.py --state-keys prints the latest state at each tick',
            'interpretation': 'Disappearance is not necessarily death; intents/queued commands do not prove completion'}


def _file_ref(path, root):
    try:
        with open_trace(path) as stream:
            lines = sum(1 for _ in trace_lines(stream))
    except (OSError, ValueError):
        lines = None
    return {'path': path.relative_to(root).as_posix(), 'sha256': sha(path), 'lines': lines}


def package_results(run_root, destination, expected_identities):
    """Only training/comparison results from the current frozen match plan are accepted."""
    run_root, destination = Path(run_root).resolve(), Path(destination).resolve()
    summary_path = run_root / 'summary.json'
    summary = read(summary_path)
    require(summary.get('schema') == 'named-agent-matches-v3' and summary.get('phase') == 'comparison',
            'Expected v3 training comparison; held-out/engineering data is excluded')
    require(summary.get('completed') is True, 'Wait for a completed batch, including its failures')
    plan_path = run_root / 'PLAN.json'
    require(sha(plan_path) == summary['plan_sha256'], 'Match plan changed')
    plan = read(plan_path)
    require(plan['identities'] == expected_identities, 'Results are for a different parent/candidate')
    rows = summary['runs']
    require([r['match_id'] for r in rows] == [r['match_id'] for r in plan['rows']],
            'Missing, extra or reordered physical match results')
    require(len({r['match_id'] for r in rows}) == len(rows) > 0, 'Duplicate/empty match set')
    destination.mkdir(parents=True, exist_ok=False)
    evidence = destination / 'evidence'
    evidence.mkdir()
    index, feedback, digest_lines = [], [], []
    for row, planned in zip(rows, plan['rows']):
        require(all(row[k] == planned[k] for k in ('match_id', 'version_id', 'seed')), 'Result identity changed')
        selfplay = planned.get('kind') in ('selfplay', 'league')
        require(row.get('kind') == planned.get('kind') and row.get('players') == planned.get('players'),
                'Result identity changed')
        # Computer games trace only the focal policy; self-play and league games trace both code policies.
        slots = dict(planned['players']) if selfplay else {'1': row['version_id']}
        match_id = name(row['match_id'])
        folder = inside(run_root, 'matches/' + match_id)
        output = evidence / match_id
        output.mkdir()
        status = row['classification']
        require(status in ('normal', 'late_terminal', 'game_time_limit', 'invalid', 'not_started'), 'Unknown result class')
        outcome = row.get('engine_outcome_by_player')
        if status in ('invalid', 'not_started', 'game_time_limit'):
            require(outcome is None, 'Censored/failed game cannot acquire an engine result')
        else:
            require(outcome in ({'1': 'Victory', '2': 'Defeat'}, {'1': 'Defeat', '2': 'Victory'},
                                {'1': 'Tie', '2': 'Tie'}), 'Invalid engine result')
        files, stats = [], None
        if status in ('normal', 'late_terminal', 'game_time_limit'):
            manifest = read(folder / 'manifest.json')
            for slot, version in slots.items():
                controller = manifest['controllers'][slot]
                expected = expected_identities[version]
                require(all(controller[k] == expected[k] for k in ('code_sha256', 'root_sha256', 'bundle_sha256')),
                        'Game used a different policy snapshot')
            require(manifest['config']['seed'] == row['seed'], 'Game seed changed')
            require(selfplay or manifest['config'].get('ai_race') == planned.get('ai_race'), 'Game computer race changed')
            require(selfplay or 'difficulty' not in planned or manifest['config'].get('difficulty') == planned['difficulty'],
                    'Game computer difficulty changed')
        # Retain invalid-game diagnostics as failures, never re-label them as losses.
        per_slot = {}
        for slot in slots:
            trace = trace_file(folder, slot)
            if not trace.exists():
                continue
            copied = output / trace.name
            shutil.copyfile(trace, copied)
            require(sha(copied) == sha(trace), 'Trace changed while copying')
            try:
                slot_stats = summarize_trace(copied)
            except (ValueError, KeyError, TypeError, AttributeError, IndexError, OSError, EOFError, zlib.error) as exc:
                require(status in ('invalid', 'not_started'), 'Malformed trace in a scored game')
                slot_stats = {'trace_parse_error': str(exc), 'clips': [],
                              'interpretation': 'Incomplete/invalid trace retained for failure diagnosis; not scored'}
            files.append(_file_ref(copied, destination))
            suffix = f'-player-{slot}' if selfplay else ''
            clips = output / f'clips{suffix}.json'
            write(clips, slot_stats.pop('clips'))
            files.append(_file_ref(clips, destination))
            activity_path = output / f'army_activity{suffix}.jsonl'
            activity_path.write_text(''.join(json.dumps(item, ensure_ascii=False) + '\n'
                                            for item in slot_stats.pop('army_activity_samples', [])), encoding='utf-8')
            files.append(_file_ref(activity_path, destination))
            per_slot[slot] = slot_stats
        stats = per_slot if selfplay else per_slot.get('1')
        receipt = output / 'result.json'
        write(receipt, {**row, 'trace_available': bool(per_slot)})
        files.append(_file_ref(receipt, destination))
        race = planned.get('ai_race')
        level = planned.get('difficulty') or plan.get('config', {}).get('opponent', {}).get('difficulty', '?')
        labels = (dict(planned['players']) if selfplay else
                  {'1': row['version_id'], '2': 'computer ' + (race + ' ' if race else '') + str(level)})
        # Cross-race studies (seed_races) name each computer game's race and mixed-level studies
        # (seed_difficulties) its difficulty; earlier studies are unchanged.
        kind_extra = {}
        if not selfplay and plan.get('config', {}).get('seed_races') is not None:
            kind_extra['opponent_race'] = race or 'Zerg'
        if not selfplay and plan.get('config', {}).get('seed_difficulties') is not None:
            kind_extra['opponent_difficulty'] = level
        replay_line = add_replay_evidence(folder, output, destination, files, labels=labels, result=row,
                                          status=status, activity_slot='1' if selfplay else None)
        if replay_line:
            digest_lines.append(replay_line)
        kind = ({'kind': planned['kind'], 'players': planned['players'], 'candidate_slot': planned['candidate_slot'],
                 **({'opponent_id': planned['opponent_id']} if 'opponent_id' in planned else {})}
                if selfplay else {})
        index.append({'match_id': match_id, 'version_id': row['version_id'], 'seed': row['seed'], 'classification': status,
                      'engine_outcome_by_player': outcome, 'files': files, **kind, **kind_extra})
        feedback.append({'match_id': match_id, 'version_id': row['version_id'], 'seed': row['seed'], 'classification': status,
                         'engine_outcome_by_player': outcome, 'diagnostics': stats, 'replay_digest': replay_line,
                         'error': row.get('error'), 'evidence_files': files, **kind, **kind_extra})
    write_digest_index(evidence, digest_lines)
    write(evidence / 'index.json', {'schema': 'named-agent-evidence-v3', 'summary_sha256': sha(summary_path),
                                  'plan_sha256': sha(plan_path), 'matches': index,
                                  'scope': 'Policy-visible traces plus engine replay evidence (replay.jsonl, digest.md), '
                                           'which also shows opponent information the policy did not observe; '
                                           'no final-test data'})
    write(destination / 'feedback.json', {'schema': 'named-agent-feedback-v3', 'matches': feedback,
                                        'selected_by_outcome': False, 'metric_definitions': METRIC_DEFINITIONS,
                                        'index': 'evidence/index.json',
                                        'digest': 'evidence/DIGEST.md' if digest_lines else None})
    for tool in ('read_trace.py', 'state_growth.py', 'replay_report.py'):
        shutil.copyfile(Path(__file__).with_name(tool), destination / tool)
    return index


def write_digest_index(evidence, lines):
    if lines:
        (Path(evidence) / 'DIGEST.md').write_text(
            '# Replay digest, one line per game (read this first)\n\n'
            'P1 is the focal policy. Values are resource values from the engine replay. Per-game detail: '
            'evidence/<match>/digest.md; queries: python replay_report.py --help.\n\n'
            + '\n'.join(lines) + '\n', encoding='utf-8')


def add_replay_evidence(folder, output, destination, files, *, labels, result, status, activity_slot=None):
    """Add replay.jsonl and digest.md for a played game; a replay that cannot be read is noted, not fatal."""
    replay = Path(folder) / 'match.SC2Replay'
    if status not in ('normal', 'late_terminal', 'game_time_limit') or not replay.exists():
        return None
    from .replay_digest import write_replay_evidence
    activity_path = output / (f'army_activity-player-{activity_slot}.jsonl' if activity_slot else 'army_activity.jsonl')
    activity = []
    if activity_path.exists():
        with open(activity_path, encoding='utf-8') as stream:
            activity = [json.loads(line) for line in stream if line.strip()]
    try:
        paths, line = write_replay_evidence(replay, output, labels=labels, result=result, activity=activity,
                                            match_id=output.name)
    except Exception as exc:  # sc2reader missing or a replay it cannot parse: keep the traces
        (output / 'replay_error.txt').write_text(f'{type(exc).__name__}: {exc}\n', encoding='utf-8')
        return f'{output.name} | replay evidence unavailable ({type(exc).__name__})'
    files.extend(_file_ref(path, destination) for path in paths)
    return line
