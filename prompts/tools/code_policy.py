"""Python behavior-tree policy bundles; NOT an OS security sandbox.

Only this module interprets the BT. Leaves receive the observation dict and the
policy state, never the BotAI/client. The state is an ordinary in-memory object
carried from tick to tick, like attributes on a python-sc2 bot.
"""
from __future__ import annotations

import ast
import hashlib
import json
import math
import re
from pathlib import Path
from types import FunctionType, MappingProxyType

API_VERSION = 1
STATUSES = frozenset({'SUCCESS', 'FAILURE', 'RUNNING'})


class PolicyError(ValueError):
    """Invalid bundle, trace, state or output: fail the match, never fall back."""


def _require(test, message):
    if not test:
        raise PolicyError(message)


def digest(data):
    return hashlib.sha256(data).hexdigest()


def json_bytes(value):
    return json.dumps(value, sort_keys=True, separators=(',', ':'), ensure_ascii=False,
                      allow_nan=False).encode('utf-8')


def _bundle_bytes(path):
    path = Path(path)
    _require(path.is_dir(), 'policy_path must be a directory containing policy.py and root.json')
    return (path / 'policy.py').read_bytes(), (path / 'root.json').read_bytes()


def identity_from_bytes(code, root):
    # Both hashes bind EXACT source bytes (including whitespace); no hidden canonicalization.
    files = {'policy.py': digest(code), 'root.json': digest(root)}
    return {'code_sha256': files['policy.py'], 'root_sha256': files['root.json'],
            'bundle_sha256': digest(json_bytes({'api_version': API_VERSION, 'files': files})),
            'files': files}


def bundle_identity(path):
    return identity_from_bytes(*_bundle_bytes(path))


_BUILTINS = {name: value for name, value in {
    'abs': abs, 'all': all, 'any': any, 'bool': bool, 'dict': dict,
    'enumerate': enumerate, 'float': float, 'int': int, 'len': len, 'list': list,
    'max': max, 'min': min, 'range': range, 'reversed': reversed, 'round': round,
    'sorted': sorted, 'str': str, 'sum': sum, 'tuple': tuple, 'zip': zip,
}.items()}
_FORBIDDEN_NAMES = frozenset({'open', 'eval', 'exec', 'compile', 'globals', 'locals', 'vars',
                            'getattr', 'setattr', 'delattr', 'hasattr', 'input', 'help',
                            'breakpoint', 'memoryview', 'type', 'object', 'super', 'id',
                            'hash', 'random', 'time', 'sys', 'os', 'socket', 'subprocess'})
_FORBIDDEN_NODES = (ast.Import, ast.ImportFrom, ast.ClassDef, ast.AsyncFunctionDef, ast.Await,
                    ast.Yield, ast.YieldFrom, ast.Global, ast.Nonlocal, ast.With, ast.AsyncWith,
                    ast.Try, ast.Raise, ast.While, ast.Set, ast.SetComp, ast.Delete, ast.Pow)
_JSON_METHODS = frozenset({'get', 'items', 'keys', 'values', 'copy', 'append', 'extend',
                           'pop', 'update', 'setdefault', 'count', 'index', 'insert',
                           'remove', 'reverse', 'sort', 'clear', 'lower', 'upper',
                           'startswith', 'endswith', 'split', 'strip'})


def _immutable(value):
    if type(value) is dict:
        return MappingProxyType({key: _immutable(child) for key, child in value.items()})
    if type(value) in (list, tuple):
        return tuple(_immutable(child) for child in value)
    _require(value is None or type(value) in (str, bool, int, float), 'Invalid global constant')
    if type(value) is float:
        _require(math.isfinite(value), 'Nonfinite global constant')
    return value


_LINES = re.compile(r'[^\r\n]*(?:\r\n|\r|\n)|[^\r\n]+')


def _source_segment(lines, node):
    """ast.get_source_segment on pre-split lines: the same text without re-splitting the whole source.

    The stdlib splits the entire source character by character on every call, so hashing each top-level
    function of a 240 KB policy took ~6 s (quadratic in source size); lines are split once per policy here.
    """
    lineno, end_lineno = node.lineno - 1, node.end_lineno - 1
    if end_lineno == lineno:
        return lines[lineno].encode()[node.col_offset:node.end_col_offset].decode()
    first = lines[lineno].encode()[node.col_offset:].decode()
    last = lines[end_lineno].encode()[:node.end_col_offset].decode()
    return ''.join([first, *lines[lineno + 1:end_lineno], last])


def _compile_source(code, filename):
    _require(type(code) is bytes, 'Invalid source bytes')
    source = code.decode('utf-8')
    tree = ast.parse(source, filename=filename)
    # Split like ast._splitlines_no_ff (only \r\n, \r and \n end a line), once for every function below.
    lines = _LINES.findall(source)
    functions = {}
    assigned = set()
    for statement in tree.body:
        if isinstance(statement, ast.Expr) and isinstance(statement.value, ast.Constant) and isinstance(statement.value.value, str):
            continue
        if isinstance(statement, ast.FunctionDef):
            _require(not statement.decorator_list and not statement.returns,
                     'Decorators and annotations are not in policy API v1')
            _require(not statement.args.defaults and not any(statement.args.kw_defaults),
                     'Default arguments could retain implicit state; pass explicit arguments')
            _require(not any(arg.annotation for arg in ast.walk(statement.args) if isinstance(arg, ast.arg)),
                     'Argument annotations are not in policy API v1')
            _require(statement.name not in assigned, 'Duplicate global name')
            assigned.add(statement.name)
            functions[statement.name] = digest(_source_segment(lines, statement).encode('utf-8'))
        else:
            _require(isinstance(statement, ast.Assign) and len(statement.targets) == 1
                     and isinstance(statement.targets[0], ast.Name), 'Top level accepts functions and literal constants only')
            name = statement.targets[0].id
            _require(name not in assigned, 'Duplicate global name')
            assigned.add(name)
            if name in ('ACTIONS', 'CONDITIONS'):
                _require(isinstance(statement.value, ast.Dict), 'Leaf registry must be a literal dict')
                _require(all(isinstance(key, ast.Constant) and type(key.value) is str for key in statement.value.keys)
                         and all(isinstance(value, ast.Name) for value in statement.value.values),
                         'Registry maps string names to module functions')
                names = [key.value for key in statement.value.keys]
                _require(len(names) == len(set(names)), 'Duplicate registry key')
            else:
                try:
                    ast.literal_eval(statement.value)
                except (ValueError, TypeError) as exc:
                    raise PolicyError('Top-level constants must be literals') from exc
    for node in ast.walk(tree):
        _require(not isinstance(node, _FORBIDDEN_NODES), f'Unsupported policy syntax: {type(node).__name__}')
        if isinstance(node, ast.Name):
            _require(not node.id.startswith('_') and node.id not in _FORBIDDEN_NAMES, 'Forbidden policy name')
        if isinstance(node, ast.Attribute):
            _require(node.attr in _JSON_METHODS and isinstance(node.ctx, ast.Load),
                     'Only JSON container methods may be accessed; attribute mutation is forbidden')
    _require(not (assigned & set(_BUILTINS)), 'Cannot replace API builtins')
    env = {'__builtins__': MappingProxyType(_BUILTINS)}
    exec(compile(tree, filename, 'exec'), env, env)
    _require(env.get('POLICY_API_VERSION') == API_VERSION, 'Unsupported POLICY_API_VERSION')
    _require(type(env.get('initial_state')) is FunctionType, 'initial_state() is required')
    for registry in ('CONDITIONS', 'ACTIONS'):
        entries = env.get(registry)
        _require(type(entries) is dict, f'{registry} registry required')
        for name, function in entries.items():
            _require(type(function) is FunctionType and function.__globals__ is env
                     and function.__name__ in functions, 'Only candidate module functions may be leaves')
        env[registry] = MappingProxyType(dict(entries))
    for key in tuple(env):
        if key in ('__builtins__', 'ACTIONS', 'CONDITIONS') or type(env[key]) is FunctionType:
            continue
        env[key] = _immutable(env[key])
    return env, functions


def _validate_root(root, env):
    _require(type(root) is dict and set(root) == {'schema_version', 'name', 'root'}
             and root['schema_version'] == 1 and type(root['name']) is str, 'Invalid root document')
    ids = set()
    def visit(node):
        _require(type(node) is dict, 'BT nodes must be objects')
        node_id = node.get('id')
        _require(type(node_id) is str and node_id and node_id not in ids, 'BT node IDs must be unique strings')
        ids.add(node_id)
        kind = node.get('type')
        if kind in ('selector', 'sequence', 'parallel'):
            _require(set(node) == {'id', 'type', 'children'} and type(node['children']) is list
                     and node['children'], 'Composite requires a nonempty ordered child list')
            for child in node['children']:
                visit(child)
        else:
            _require(kind in ('condition', 'action') and set(node) == {'id', 'type', 'function'}, 'Invalid BT leaf')
            _require(node['function'] in env['CONDITIONS' if kind == 'condition' else 'ACTIONS'], 'Unregistered leaf function')
    visit(root['root'])


def validate_intent(intent):
    _require(type(intent) is dict, 'Intent must be an object')
    intent = dict(intent)
    kind = intent.get('kind')
    common = {'kind', 'unit_tag', 'queue'}
    extras = {'train': {'unit_type'}, 'build': {'unit_type', 'target', 'placement'},
              'move': {'target'}, 'attack': {'target'}, 'gather': {'target'},
              'cast': {'ability_id', 'target'}, 'research': {'upgrade_id'}}
    _require(kind in extras and set(intent) <= common | extras[kind], 'Unknown intent kind or fields')
    _require(type(intent.get('unit_tag')) is int and intent['unit_tag'] > 0, 'Actor requires a positive unit tag')
    _require(type(intent.get('queue', False)) is bool, 'queue must be bool')
    for field in ({'unit_type'} if kind in ('train', 'build') else
                  {'ability_id'} if kind == 'cast' else {'upgrade_id'} if kind == 'research' else set()):
        _require(type(intent.get(field)) is int and intent[field] > 0, f'Invalid {field}')
    if kind in ('move', 'attack', 'gather'):
        _require(intent.get('target') is not None, f'{kind} requires a target')
    target = intent.get('target')
    if target is not None:
        _require(type(target) is dict, 'Target must be a typed object')
        if target.get('kind') == 'unit':
            _require(set(target) == {'kind', 'tag'} and type(target['tag']) is int and target['tag'] > 0,
                     'Unit target requires a positive tag')
        else:
            _require(set(target) == {'kind', 'x', 'y'} and target['kind'] == 'point'
                     and type(target['x']) in (int, float) and type(target['y']) in (int, float), 'Invalid point target')
    if kind == 'gather':
        _require(target['kind'] == 'unit', 'Gather target must be a unit')
    if kind == 'build':
        _require(intent.get('placement', 'exact') in ('exact', 'near'), 'Unknown build placement mode')
        if intent.get('placement') == 'near':
            _require(target is not None and target['kind'] == 'point', 'Near placement requires a requested point')
    return intent


class PolicyInstance:
    """One module namespace plus the policy state, created per player."""
    def __init__(self, code, root):
        self.identity = identity_from_bytes(code, root)
        self.filename = f'<policy-{self.identity["bundle_sha256"]}>'
        self.env, self.function_sha256 = _compile_source(code, self.filename)
        self.root = json.loads(root)
        _validate_root(self.root, self.env)
        self.name = self.root['name']
        unit_types = self.env.get('UNIT_TYPES', ())
        _require(type(unit_types) is tuple
                 and all(type(item) is int and item > 0 for item in unit_types), 'UNIT_TYPES must be literal positive integer sequence')
        self.unit_types = unit_types
        self.state = self.env['initial_state']()
        _require(type(self.state) is dict, 'initial_state must return an object')
        self.ticks = 0

    @classmethod
    def from_directory(cls, path):
        return cls(*_bundle_bytes(path))

    @classmethod
    def from_bytes(cls, code, root):
        return cls(code, root)

    @classmethod
    def snapshot(cls, path, destination):
        code, root = _bundle_bytes(path)
        destination = Path(destination)
        destination.mkdir(parents=True, exist_ok=False)
        (destination / 'policy.py').write_bytes(code)
        (destination / 'root.json').write_bytes(root)
        return cls(code, root)

    def _call(self, function):
        """Compatibility with stored validation harnesses; no execution budget."""
        return function()

    def tick(self, observation):
        """Run the tree once. Leaves get the observation and state directly; nothing is copied.

        An exception from a leaf propagates and fails the game.
        """
        state = self.state
        visited, emitted = [], []
        def visit(node):
            nonlocal state
            kind = node['type']
            record = {'node_id': node['id'], 'type': kind}
            visited.append(record)
            if kind in ('condition', 'action'):
                function = self.env['CONDITIONS' if kind == 'condition' else 'ACTIONS'][node['function']]
                result = function(observation, state)
                if kind == 'condition':
                    _require(type(result) is bool, 'Conditions must return a bool')
                    status = 'SUCCESS' if result else 'FAILURE'
                else:
                    _require(type(result) is dict and set(result) == {'status', 'state', 'intents'}, 'Action requires status/state/intents')
                    status = result['status']
                    _require(status in STATUSES and type(result['state']) is dict and type(result['intents']) is list,
                             'Invalid action result')
                    state = result['state']
                    for intent in result['intents']:
                        emitted.append({'intent_index': len(emitted), 'node_id': node['id'],
                                        'function': node['function'], 'intent': validate_intent(intent)})
            elif kind == 'parallel':
                # Ordered traversal, not threads. Every child is visited every tick.
                outcomes = [visit(child) for child in node['children']]
                status = ('FAILURE' if 'FAILURE' in outcomes else 'RUNNING' if 'RUNNING' in outcomes else 'SUCCESS')
            elif kind == 'selector':
                status = 'FAILURE'
                for child in node['children']:
                    status = visit(child)
                    if status != 'FAILURE':
                        break
            else:
                status = 'SUCCESS'
                for child in node['children']:
                    status = visit(child)
                    if status != 'SUCCESS':
                        break
            record['status'] = status
            return status
        status = visit(self.root['root'])
        self.state = state
        result = {'tick': self.ticks, 'game_loop': observation.get('game_loop'), 'status': status,
                  'visited': visited, 'emitted_intents': emitted}
        self.ticks += 1
        return result
