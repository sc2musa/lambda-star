"""Reuse finished computer games instead of replaying them.

A game against the built-in computer is a deterministic function of the policy bytes, seed, opponent,
map, game build, step, time limit and runtime source: runs/ shows adaptive-zerg-4 producing identical
tick and command counts on each seed across six batches, i.e. every round re-ran the same parent games.
With ``result_cache_dir`` in the match config, each finished computer game is indexed by that key; a later
batch that needs the same game hardlinks (or copies) the original folder and records where it came from.
Only games that ended normally or at the time limit, with a full trace, are cached. Self-play and league
games are always played (two-client start timing is not deterministic).
"""
import hashlib
import os
from pathlib import Path
import shutil

from .contracts import RUNTIME
from .races import opponent_for, per_seed
from .storage import now, read, require, sha, write

SCHEMA = 'computer-game-cache-v1'
CACHEABLE = ('normal', 'game_time_limit')


def runtime_sources():
    """Same mapping as the worker manifest's source_sha256 (sc2_zvz/*.py by file name)."""
    return {path.name: sha(path) for path in sorted((RUNTIME / 'sc2_zvz').glob('*.py'))}


def key_fields(config, identity, seed, runtime=None):
    runtime = runtime_sources() if runtime is None else runtime
    # The seed's own computer (seed_races, seed_difficulties); a plain config keeps the exact key of every earlier study.
    opponent = opponent_for(config, seed) if per_seed(config) else config['opponent']
    return {'schema': SCHEMA, 'bundle_sha256': identity['bundle_sha256'], 'seed': seed,
            'opponent': opponent, 'map_sha256': config['map_sha256'],
            'game_version': config['game_version'], 'game_step': config['game_step'],
            'game_time_limit_seconds': config['game_time_limit_seconds'],
            'runtime_sha256': hashlib.sha256(repr(sorted(runtime.items())).encode()).hexdigest()}


def _key(fields):
    return hashlib.sha256(repr(sorted(fields.items())).encode()).hexdigest()


def _entry_path(cache_dir, key):
    return Path(cache_dir) / key[:2] / f'{key}.json'


def _usable(entry, fields, identity, runtime):
    folder = Path(entry['match_dir'])
    if entry.get('key_fields') != fields or not (folder / 'manifest.json').is_file():
        return False
    manifest = read(folder / 'manifest.json')
    controller = (manifest.get('controllers') or {}).get('1') or {}
    result = entry['result']
    config = manifest.get('config') or {}
    checks = [
        manifest.get('source_sha256') == runtime,
        all(controller.get(k) == identity[k] for k in ('code_sha256', 'root_sha256', 'bundle_sha256')),
        controller.get('trace_level', 'full') == 'full',
        config.get('seed') == fields['seed'] and config.get('opponent') == 'computer',
        config.get('difficulty') == fields['opponent']['difficulty'] and config.get('ai_build') == fields['opponent']['ai_build'],
        config.get('ai_race') == (None if fields['opponent'].get('race', 'Zerg') == 'Zerg' else fields['opponent']['race']),
        manifest.get('status') == result['classification'],
        (folder / 'policy-player-1.jsonl.gz').is_file() or (folder / 'policy-player-1.jsonl').is_file(),
    ]
    if result['classification'] == 'normal':
        checks.append(manifest.get('accepted_for_smoke') is True
                      and manifest.get('observed_engine_results') == result['engine_outcome_by_player'])
    return all(checks)


def lookup(cache_dir, fields, identity, runtime):
    path = _entry_path(cache_dir, _key(fields))
    if not path.is_file():
        return None
    entry = read(path)
    return entry if _usable(entry, fields, identity, runtime) else None


def _link_or_copy(source, destination):
    try:
        os.link(source, destination)
    except OSError:
        shutil.copy2(source, destination)


def materialize(entry, destination):
    """Place the cached game folder at ``destination``; finished game folders are never modified."""
    destination = Path(destination)
    require(not destination.exists(), 'Cached game destination already exists')
    shutil.copytree(entry['match_dir'], destination, copy_function=_link_or_copy)


def store(cache_dir, fields, row, match_dir):
    """First writer wins: an existing entry for the same key already points at an identical game."""
    path = _entry_path(cache_dir, _key(fields))
    if path.exists():
        return path
    result = {k: row.get(k) for k in ('classification', 'engine_outcome_by_player', 'worker_status')}
    write(path, {'schema': SCHEMA, 'key_fields': fields, 'match_dir': str(Path(match_dir).resolve()),
                 'match_id': row['match_id'], 'version_id': row['version_id'], 'result': result,
                 'created_utc': now()})
    return path


def cached_row(row, entry, fields):
    return {**row, 'classification': entry['result']['classification'],
            'engine_outcome_by_player': entry['result']['engine_outcome_by_player'],
            'worker_status': entry['result']['worker_status'], 'actual_worker_started': False,
            'cached_from': {'match_dir': entry['match_dir'], 'match_id': entry['match_id'],
                            'cache_key': _key(fields), 'cached_utc': entry['created_utc']}}
