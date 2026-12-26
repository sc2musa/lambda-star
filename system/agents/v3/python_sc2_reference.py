"""Freeze the installed SDK syntax and the actual policy adapter for agent inputs."""
from importlib.metadata import version
import inspect

from .storage import sha


def build_reference(runtime):
    from sc2.bot_ai import BotAI
    from sc2.unit import Unit
    symbols = {}
    for cls, names in ((BotAI, ('can_afford', 'already_pending', 'already_pending_upgrade',
                               'get_available_abilities', 'can_cast', 'find_placement',
                               'distribute_workers', 'expand_now')),
                       (Unit, ('train', 'build', 'research', 'move', 'attack', 'gather', '__call__'))):
        for name in names:
            method = getattr(cls, name)
            symbols[cls.__name__ + '.' + name] = {
                'signature': str(inspect.signature(method)),
                'async': inspect.iscoroutinefunction(method),
                'source': inspect.getsource(method),
            }
    adapter = runtime / 'sc2_zvz/policy_bot.py'
    return {
        'package': 'burnysc2', 'version': version('burnysc2'), 'import_namespace': 'sc2',
        'official_documentation': 'https://burnysc2.github.io/python-sc2/',
        'execution_model': 'Pure policy functions emit intents; PolicyZerg calls python-sc2. '
                           'BotAI methods are not directly available inside policy.py.',
        'symbols': symbols,
        'intent_methods': {'train': 'Unit.train', 'build': 'Unit.build', 'research': 'Unit.research',
                           'cast': 'Unit.__call__', 'move': 'Unit.move', 'attack': 'Unit.attack',
                           'gather': 'Unit.gather'},
        'adapter_source_sha256': sha(adapter), 'adapter_source': adapter.read_bytes().decode('utf-8'),
        'capability_limits': [
            'The adapter performs find_placement for build placement=near; the policy cannot query it directly.',
            'Available abilities, weapon cooldown/range, creep/pathing grids and expansion locations '
            'are not exposed by the current observation DTO. API.md defines the available fields.',
            'A cast intent does not automatically check ability availability, energy, range or cooldown.',
            'Adapter results are logged for review; they are not fields in the next policy observation.',
        ],
    }
