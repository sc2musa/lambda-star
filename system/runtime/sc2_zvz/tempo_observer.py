"""Synchronous opt-in evidence at the unchanged fixed-combat call sites.

No RPC, RNG, target selection, command construction/filtering or policy update.
The raw GameInfo is a serialized copy, not an original wire packet.
"""
from .common import Events, sha256, write_json
from .pressure_inputs import _proto_receipt


def observe(method):
    """Instrumentation failure is sticky, while original command flow continues."""
    def wrapper(self, *args):
        try:
            return method(self, *args)
        except BaseException as error:
            self.receipt['fault_count'] += 1
            if self.receipt['first_fault'] is None:
                self.receipt['first_fault'] = {'stage': method.__name__, 'exception_type': type(error).__name__}
    return wrapper


def target_copy(target):
    if isinstance(target, tuple):
        return {'kind': 'point', 'x': float(target[0]), 'y': float(target[1])}
    return {'kind': 'unit', 'tag': int(target.tag)}


class TempoObserver:
    def __init__(self, bot):
        self.slot, self.tree_sha = bot.slot, bot.tree.sha256
        self.sequence, self.pending = 0, None
        info = {'schema': 'sc2-tempo-game-info', 'version': 1, 'slot': bot.slot, 'player_id': bot.player_id,
            'tree_sha256': bot.tree.sha256, 'base_build': bot.base_build,
            'game_info': _proto_receipt(bot.game_info._proto, include_bytes=True),
            'enemy_start_locations': [[float(p[0]), float(p[1])] for p in bot.enemy_start_locations],
            'scope': 'Existing player GameInfo serialization; no new request or hidden opponent state'}
        path = bot.output_dir / f'tempo-game-info-player-{bot.slot}.json'
        if path.exists():
            raise RuntimeError('Tempo GameInfo receipt already exists')
        write_json(path, info)
        self.trace = Events(bot.output_dir / f'tempo-player-{bot.slot}.jsonl')
        self.receipt = {'enabled': True, 'source_scope': 'fixed_combat', 'schema_version': 1,
            'game_info_path': path.name, 'game_info_sha256': sha256(path),
            'tick_trace': f'tempo-player-{bot.slot}.jsonl', 'combat_ticks': 0, 'fault_count': 0, 'first_fault': None,
            'scope': 'Observe unchanged post-macro latch and eight-iteration attack cadence; no new controller'}

    @observe
    def begin(self, bot, iteration, lings):
        if self.pending is not None:
            raise RuntimeError('Incomplete tempo tick')
        self.sequence += 1
        frame = dict(bot.tempo_frame_ref)
        if frame['game_loop'] != int(bot.state.game_loop) or frame['player_id'] != bot.player_id:
            raise RuntimeError('Tempo frame does not match the completed macro snapshot')
        self.pending = {'schema': 'sc2-tempo-combat-tick', 'version': 1, 'sequence': self.sequence,
            'source_scope': 'fixed_combat', 'source_record_id': f'slot{bot.slot}/combat_tick/{self.sequence}',
            'slot': bot.slot, 'player_id': bot.player_id, 'tree_sha256': self.tree_sha,
            **frame, 'iteration': iteration, 'attack_threshold': bot.profile.attack_at_lings,
            'attack_started_before': bot.attack_started, 'ling_tags': [int(u.tag) for u in lings],
            'attack_due': iteration % 8 == 0, 'actions': []}

    @observe
    def command(self, bot, ling, target, commands):
        if self.pending is None:
            raise RuntimeError('Combat command outside tempo tick')
        ids = bot.command_audit.register_combat(int(bot.state.game_loop), self.tree_sha,
            self.pending['source_record_id'], commands) if commands else []
        self.pending['actions'].append({'actor_tag': int(ling.tag), 'target': target_copy(target),
            'command_local_ids': ids, 'queued': bool(commands)})

    @observe
    def finish(self, bot):
        if self.pending is None:
            raise RuntimeError('Tempo finish without tick')
        self.trace.emit('tempo_combat_tick', **self.pending, attack_started_after=bot.attack_started)
        self.receipt['combat_ticks'] = self.sequence
        self.pending = None

    def assert_integrity(self):
        if self.receipt['fault_count'] or self.pending is not None:
            raise RuntimeError('Incomplete/faulted tempo observation: '+repr(self.receipt['first_fault']))
