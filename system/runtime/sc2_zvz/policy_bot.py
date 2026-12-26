"""Runs a per-slot Python behavior-tree policy inside an ordinary python-sc2 bot.

This class never calls MinimalZerg.on_step/_macro/_queen_actions. All harvesting,
production and fighting choices originate in the policy BT. The adapter only
resolves selected actors/targets and performs explicitly requested SC2 commands.
"""
from __future__ import annotations

from collections import Counter
import gzip
import json
import math
from pathlib import Path
import time
import traceback

from sc2.ids.ability_id import AbilityId
from sc2.ids.unit_typeid import UnitTypeId as U
from sc2.ids.upgrade_id import UpgradeId
from sc2.game_data import Cost
from sc2.position import Point2

from .bot import MinimalZerg
from .common import now, write_json
from .code_policy import PolicyError, PolicyInstance

GAS_STRUCTURES = {U.EXTRACTOR.value, U.EXTRACTORRICH.value}


class CodePolicyProfile:
    def __init__(self, name):
        self.name = name

    def receipt(self):
        return {'name': self.name, 'kind': 'code_policy', 'scope': 'no fixed parameter profile'}


def policy_unit_cost(bot, unit_type):
    # Tumors are created by energy/cooldown abilities, not by consuming a Drone.
    # Burny 7.3.0 subtracts a Drone's 50 minerals from every Zerg structure,
    # including these zero-resource structures, yielding an impossible -50.
    if unit_type in (U.CREEPTUMOR, U.CREEPTUMORBURROWED, U.CREEPTUMORQUEEN):
        return Cost(0, 0)
    return bot.calculate_cost(unit_type)


def _unit_dto(proto, type_proto):
    orders = []
    for order in proto.orders:
        target = None
        if order.HasField('target_unit_tag'):
            target = {'kind': 'unit', 'tag': int(order.target_unit_tag)}
        elif order.HasField('target_world_space_pos'):
            target = {'kind': 'point', 'x': float(order.target_world_space_pos.x),
                      'y': float(order.target_world_space_pos.y)}
        orders.append({'ability_id': int(order.ability_id), 'target': target, 'progress': float(order.progress)})
    # Attribute 8 is Structure in the pinned SC2 data protocol; no hidden Unit properties.
    return {'tag': int(proto.tag), 'unit_type': int(proto.unit_type),
            'x': float(proto.pos.x), 'y': float(proto.pos.y), 'health': float(proto.health),
            'health_max': float(proto.health_max), 'shield': float(proto.shield),
            'energy': float(proto.energy), 'build_progress': float(proto.build_progress),
            'is_flying': bool(proto.is_flying), 'is_structure': 8 in type_proto.attributes,
            'is_idle': not bool(proto.orders), 'orders': orders,
            'mineral_contents': int(proto.mineral_contents), 'vespene_contents': int(proto.vespene_contents),
            'buff_ids': [int(value) for value in proto.buff_ids],
            'assigned_harvesters': int(proto.assigned_harvesters), 'ideal_harvesters': int(proto.ideal_harvesters)}


def project_units(raw_units, visibility, type_data):
    """Pure projection of a player's own observation, including an exclusion ledger.

    Enemy/neutral rows must be raw Visible, not blips, and in current grid value 2.
    Snapshot/Hidden/Placeholder are excluded even when their tile is visible.
    """
    groups = {'own_units': [], 'enemy_units': [], 'neutral_units': []}
    excluded = []
    for proto in raw_units:
        alliance = int(proto.alliance)
        if alliance not in (1, 3, 4):
            excluded.append({'tag': int(proto.tag), 'reason': 'unsupported_alliance'})
            continue
        x, y = float(proto.pos.x), float(proto.pos.y)
        if not (math.isfinite(x) and math.isfinite(y) and 0 <= x < visibility.width and 0 <= y < visibility.height):
            raise PolicyError('Raw unit outside visibility grid')
        if alliance != 1:
            if int(proto.display_type) != 1 or bool(proto.is_blip):
                excluded.append({'tag': int(proto.tag), 'reason': 'not_visible_unit'})
                continue
            if int(visibility[(math.floor(x), math.floor(y))]) != 2:
                excluded.append({'tag': int(proto.tag), 'reason': 'tile_not_visible'})
                continue
        key = 'own_units' if alliance == 1 else 'enemy_units' if alliance == 4 else 'neutral_units'
        groups[key].append(_unit_dto(proto, type_data[int(proto.unit_type)]))
    # Ordering is explicitly tag-sorted in API v1, independent of library collection order.
    for rows in groups.values():
        rows.sort(key=lambda row: row['tag'])
    return groups, excluded


# The policy state is logged this often (game seconds) and at the end, for postmortems.
STATE_LOG_SECONDS = 5.0
# full: every tick (observation, visited nodes, intents) plus periodic state, as postmortems need.
# minimal: final state and exceptions only, for large evaluation batches that keep just outcomes.
TRACE_LEVELS = ('full', 'minimal')


def _dumps(value):
    return json.dumps(value, separators=(',', ':'), default=repr)


def expansion_points(positions, start):
    """Public map expansion centres, nearest to our start first; ties broken by coordinates."""
    ordered = sorted(positions, key=lambda p: (round(math.hypot(p.x - start.x, p.y - start.y), 3),
                                               float(p.x), float(p.y)))
    return [{'x': float(p.x), 'y': float(p.y)} for p in ordered]


def _percentile(values, fraction):
    ordered = sorted(values)
    return ordered[min(len(ordered) - 1, int(fraction * len(ordered)))] if ordered else None


class TraceWriter:
    """Gzip JSON lines kept open for the whole game. Readers tolerate a truncated tail."""

    def __init__(self, path):
        self.path = Path(path)
        self.stream = gzip.open(self.path, 'wt', encoding='utf-8', compresslevel=1)
        self.records = 0

    def emit(self, event, **values):
        self.emit_raw(event, values)

    def emit_raw(self, event, values, **serialized):
        """``serialized`` maps keys to JSON text produced earlier, e.g. the observation before the tick."""
        if self.stream is None:
            return
        line = _dumps({'event': event, **values})
        if serialized:
            line = line[:-1] + ''.join(f',{json.dumps(key)}:{text}' for key, text in serialized.items()) + '}'
        self.stream.write(line + '\n')
        self.records += 1
        if self.records % 200 == 0:
            self.stream.flush()

    def close(self):
        if self.stream is not None:
            self.stream.close()
            self.stream = None


class PolicyZerg(MinimalZerg):
    def __init__(self, slot, events, game_step, stats_seconds, policy_path, output_dir,
                 pressure_audit=False, tempo_audit=False, trace_level='full'):
        if pressure_audit or tempo_audit:
            raise PolicyError('Transport/tempo audits do not apply to code policies')
        if trace_level not in TRACE_LEVELS:
            raise PolicyError(f'Unknown trace level {trace_level!r}')
        super().__init__(slot, events, game_step, stats_seconds, 'rush')
        self.output_dir = Path(output_dir)
        relative = f'policies/player_{slot}'
        self.policy = PolicyInstance.snapshot(policy_path, self.output_dir / relative)
        self.profile = CodePolicyProfile(self.policy.name)
        self.trace_level = trace_level
        self.trace = TraceWriter(self.output_dir / f'policy-player-{slot}.jsonl.gz')
        self.adapter_counts = Counter()
        self.rejection_reasons = Counter()
        self.tick_ms = []
        self.static_costs = {}
        self.map_expansions = []
        self.next_state_log_at = 0.0
        self.on_end_invoked = False
        self.last_completed_policy_game_loop = None
        self.policy_receipt = {
            'controller': 'code_policy', 'name': self.policy.name,
            **self.policy.identity, 'snapshot': relative, 'tick_trace': self.trace.path.name,
            'trace_level': trace_level, 'summary': f'policy-summary-player-{slot}.json',
        }
        self.receipt['engineering_profile'] = self.profile.receipt()
        self.receipt['code_policy'] = self.policy_receipt

    async def on_start(self):
        await super().on_start()
        for unit_type in self.policy.unit_types:
            enum = U(unit_type)
            cost = policy_unit_cost(self, enum)
            creation = self.game_data.units[unit_type].creation_ability
            self.static_costs[unit_type] = {
                'minerals': float(cost.minerals), 'vespene': float(cost.vespene),
                'supply': float(self.calculate_supply_cost(enum)),
                'creation_ability_id': int(creation.id.value) if creation else None}
        # Expansion centres come from the mineral/geyser layout every player receives at game start
        # (python-sc2 computes them once in _prepare_first_step); they are map facts, not enemy state.
        try:
            positions = list(self.expansion_locations_list)
        except AssertionError:
            positions = []
        self.map_expansions = expansion_points(positions, self.start_location)
        self.events.emit('policy_start', slot=self.slot, expansions=len(self.map_expansions), **self.policy_receipt)

    def _observation(self, iteration):
        observed = self.state.response_observation.observation
        types = {int(raw.unit_type): self.game_data.units[int(raw.unit_type)]._proto
                 for raw in observed.raw_data.units}
        groups, _ = project_units(observed.raw_data.units, self.state.visibility, types)
        costs = {}
        for unit_type, static in self.static_costs.items():
            # Cocoons and other types without a creation ability are never "pending".
            pending = float(self.already_pending(U(unit_type))) if static['creation_ability_id'] else 0.0
            costs[str(unit_type)] = {**static, 'pending': pending}
        common = observed.player_common
        return {'schema': 'sc2-code-policy-observation-v1', 'iteration': int(iteration),
                'game_loop': int(observed.game_loop), 'game_seconds': float(self.time),
                'player_id': int(self.player_id), 'minerals': int(common.minerals),
                'vespene': int(common.vespene), 'supply_used': float(common.food_used),
                'supply_cap': float(common.food_cap), 'supply_left': float(common.food_cap - common.food_used),
                'map': {'width': int(self.state.visibility.width), 'height': int(self.state.visibility.height),
                        'start': {'x': float(self.start_location.x), 'y': float(self.start_location.y)},
                        'center': {'x': float(self.game_info.map_center.x), 'y': float(self.game_info.map_center.y)},
                        'enemy_starts': [{'x': float(pos.x), 'y': float(pos.y)} for pos in self.enemy_start_locations],
                        'expansions': [dict(point) for point in self.map_expansions]},
                'upgrades': [int(value) for value in observed.raw_data.player.upgrade_ids],
                'unit_data': costs, **groups}

    def _current_units(self, observation):
        # Never resolve a tag through a hidden/snapshot enemy wrapper.
        permitted = {row['tag'] for group in ('own_units', 'enemy_units', 'neutral_units') for row in observation[group]}
        return {int(unit.tag): unit for unit in self.all_units if int(unit.tag) in permitted}

    def _reject(self, result, reason):
        # A stale tag kept in policy state (unit died, target left vision) used to raise and void the
        # whole game. The command is now dropped and recorded; the policy sees it as not queued.
        result.update(status='rejected', reason=reason)
        self.rejection_reasons[reason] += 1
        return result

    async def _execute_intent(self, source, observation, units, own):
        intent = source['intent']
        result = {'intent_index': source['intent_index'], 'node_id': source['node_id'],
                  'function': source['function'], 'intent': intent, 'status': 'not_queued'}
        if intent['unit_tag'] not in own or intent['unit_tag'] not in units:
            return self._reject(result, 'actor_not_in_current_own_observation')
        actor = units[intent['unit_tag']]
        target = intent.get('target')
        resolved = None
        if target is not None:
            if target['kind'] == 'unit':
                if target['tag'] not in units:
                    return self._reject(result, 'target_not_own_or_strictly_visible')
                resolved = units[target['tag']]
            else:
                if not (0 <= target['x'] < observation['map']['width'] and 0 <= target['y'] < observation['map']['height']):
                    return self._reject(result, 'target_outside_map')
                resolved = Point2((float(target['x']), float(target['y'])))
        kind, queue = intent['kind'], intent.get('queue', False)
        if kind == 'build' and intent['unit_type'] in GAS_STRUCTURES and (target is None or target['kind'] != 'unit'):
            # python-sc2 asserts on a gas structure without a geyser unit target, which voided whole games
            # (an early run no-critic-zerg-2 crashed every game at ~158 s); drop the command like a stale tag instead.
            return self._reject(result, 'gas_structure_needs_geyser_unit_target')
        if kind == 'build' and intent.get('placement') == 'near':
            resolved = await self.find_placement(U(intent['unit_type']), near=resolved,
                                                 max_distance=20, random_alternative=False, placement_step=2)
            if resolved is None:
                result['reason'] = 'no_legal_near_placement'
                return result
            result['resolved_target'] = {'kind': 'point', 'x': float(resolved.x), 'y': float(resolved.y)}
        before = len(self.actions)
        if kind == 'train':
            actor.train(U(intent['unit_type']), queue=queue, can_afford_check=True)
        elif kind == 'build':
            actor.build(U(intent['unit_type']), position=resolved, queue=queue, can_afford_check=True)
        elif kind == 'research':
            actor.research(UpgradeId(intent['upgrade_id']), queue=queue, can_afford_check=True)
        elif kind == 'cast':
            actor(AbilityId(intent['ability_id']), target=resolved, queue=queue)
        elif kind == 'move':
            actor.move(resolved, queue=queue)
        elif kind == 'attack':
            actor.attack(resolved, queue=queue)
        else:
            actor.gather(resolved, queue=queue)
        if len(self.actions) > before:
            result['status'] = 'queued'
        return result

    def _log_state(self, tick, observation, final=False):
        self.trace.emit('policy_state', tick=tick, game_loop=observation['game_loop'],
                        game_seconds=observation['game_seconds'], final=final, state=self.policy.state)
        self.next_state_log_at = observation['game_seconds'] + STATE_LOG_SECONDS

    async def on_step(self, iteration):
        try:
            observation = self._observation(iteration)
            self.last_observation = {key: observation[key] for key in ('game_loop', 'game_seconds')}
            full = self.trace_level == 'full'
            # Serialize what the runtime observed BEFORE the policy runs: leaves receive the dict
            # itself and may add keys (e.g. lookup indexes), which must not enter the trace.
            observed_json = _dumps(observation) if full else None
            started = time.perf_counter()
            result = self.policy.tick(observation)
            policy_ms = (time.perf_counter() - started) * 1000.0
            self.tick_ms.append(policy_ms)
            units = self._current_units(observation)
            own = {row['tag'] for row in observation['own_units']}
            adapter_results = []
            try:
                for source in result['emitted_intents']:
                    receipt = await self._execute_intent(source, observation, units, own)
                    adapter_results.append(receipt)
                    self.adapter_counts[receipt['status']] += 1
            finally:
                if full:
                    # One record per tick: what the policy saw, which nodes ran, and what was queued.
                    self.trace.emit_raw('policy_tick', {
                        'tick': result['tick'], 'game_loop': observation['game_loop'],
                        'game_seconds': observation['game_seconds'], 'status': result['status'],
                        'policy_ms': round(policy_ms, 3),
                        'visited': [[row['node_id'], row['status']] for row in result['visited']],
                        'intents': adapter_results}, observation=observed_json)
            if full and observation['game_seconds'] >= self.next_state_log_at:
                self._log_state(result['tick'], observation)
            if self.time >= self.next_stats_at:
                counts = Counter(row['unit_type'] for row in observation['own_units'])
                self.events.emit('stats', slot=self.slot, player_id=self.player_id, iteration=iteration,
                                 game_loop=observation['game_loop'], game_seconds=self.time,
                                 minerals=observation['minerals'], vespene=observation['vespene'],
                                 supply_used=observation['supply_used'], supply_cap=observation['supply_cap'],
                                 workers=counts.get(U.DRONE.value, 0), zerglings=counts.get(U.ZERGLING.value, 0),
                                 own_type_counts={str(key): value for key, value in counts.items()},
                                 visible_enemy_units=len(observation['enemy_units']),
                                 policy_bundle_sha256=self.policy.identity['bundle_sha256'])
                self.next_stats_at = self.time + self.stats_seconds
            self.last_completed_policy_game_loop = observation['game_loop']
        except Exception:
            self.receipt['exception'] = traceback.format_exc()
            self.events.emit('bot_exception', slot=self.slot, phase='policy_on_step', detail=self.receipt['exception'])
            self.trace.emit('policy_exception', game_loop=int(self.state.game_loop), detail=self.receipt['exception'])
            raise

    def finish(self):
        """Log the final state, write the summary and close the trace. Safe to call twice."""
        if self.trace.stream is None:
            return
        try:
            last = getattr(self, 'last_observation', None)
            if last is not None:
                self._log_state(self.policy.ticks - 1, last, final=True)
            timing = self.tick_ms
            write_json(self.output_dir / self.policy_receipt['summary'],
                       {'slot': self.slot, 'identity': self.policy.identity, 'ticks': self.policy.ticks,
                        'adapter_counts': dict(self.adapter_counts),
                        'rejected_intent_reasons': dict(self.rejection_reasons),
                        'policy_tick_ms': {
                            'mean': round(sum(timing) / len(timing), 3) if timing else None,
                            'p95': round(_percentile(timing, .95), 3) if timing else None,
                            'max': round(max(timing), 3) if timing else None,
                            'total_seconds': round(sum(timing) / 1000.0, 3),
                            'scope': 'Wall time inside PolicyInstance.tick only; excludes observation building and SC2.'},
                        'expansions': len(self.map_expansions), 'trace_level': self.trace_level,
                        'receipt': self.receipt, 'utc': now()})
        finally:
            self.trace.close()

    async def on_end(self, result):
        self.on_end_invoked = True
        try:
            await super().on_end(result)
        finally:
            self.finish()
