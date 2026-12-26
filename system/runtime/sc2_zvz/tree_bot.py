"""Formal macro BT with fixed SC2 action adapters and full per-tick diagnostics."""
from __future__ import annotations

from collections import Counter
from pathlib import Path

from sc2.ids.unit_typeid import UnitTypeId as U

from .bot import MinimalZerg
from .common import Events, write_json
from .macro_intents import ACTION_BRANCH, BRANCH_CONDITION, evaluate_intents
from .profiles import Profile
from .tree_runtime import MAX_FILE_BYTES, Status, TreeValidationError, load_tree, tick_tree


class TreeZerg(MinimalZerg):
    def __init__(self, slot, events, game_step, stats_seconds, tree_path, output_dir, pressure_audit=False, tempo_audit=False):
        super().__init__(slot, events, game_step, stats_seconds, 'rush')
        self.output_dir = Path(output_dir)
        (self.output_dir / 'policies').mkdir(exist_ok=True)
        snapshot_path = self.output_dir / f'policies/player_{slot}.json'
        with Path(tree_path).open('rb') as source:
            frozen_bytes = source.read(MAX_FILE_BYTES + 1)
        if len(frozen_bytes) > MAX_FILE_BYTES:
            raise TreeValidationError('Tree file exceeds byte limit')
        with snapshot_path.open('xb') as destination:
            destination.write(frozen_bytes)
        self.tree = load_tree(snapshot_path)
        if self.tree.schema_version == 2 and not pressure_audit:
            raise TreeValidationError('Contextual tree requires the explicit pressure audit mode')
        from .pressure_policy import DEFAULT_PRESSURE_PARAMETERS
        self.pressure_audit = bool(pressure_audit)
        if tempo_audit and not self.pressure_audit:
            raise TreeValidationError('Tempo observation requires the full pressure/transport audit')
        self.tempo_audit = bool(tempo_audit)
        self.tempo_observer = None
        self.pressure_parameters = dict(self.tree.pressure_parameters or DEFAULT_PRESSURE_PARAMETERS)
        self.pressure_queue_budget_used = 0
        self.command_audit = None  # Attached per player by the isolated engine.
        self.profile = Profile(self.tree.name, self.tree.revision, **dict(self.tree.parameters))
        self.trace = Events(self.output_dir / f'bt-player-{slot}.jsonl')
        self.counts = Counter()
        self.policy_receipt = {'controller': 'behavior_tree', 'tree_name': self.tree.name,
                               'revision': self.tree.revision, 'tree_sha256': self.tree.sha256,
                               'file_sha256': self.tree.file_sha256,
                               'fixed_during_match': True, 'snapshot': f'policies/player_{slot}.json',
                               'tick_trace': f'bt-player-{slot}.jsonl',
                               'scope': 'Macro selector; harvesting, injects and combat micro are fixed shared code'}
        self.receipt['engineering_profile'] = self.profile.receipt()
        self.receipt['behavior_tree'] = self.policy_receipt
        if self.pressure_audit:
            self.policy_receipt['pressure_instrumentation'] = {
                'enabled': True, 'parameters': self.pressure_parameters,
                'queue_budget_scope': 'Whole match special pressure.action queued commands; no resets',
                'scope': 'Current own observation only; no enemy-policy identity or cross-frame memory',
            }

    async def on_start(self):
        await super().on_start()
        if self.tempo_audit:
            from .tempo_observer import TempoObserver
            self.tempo_observer = TempoObserver(self)
            self.policy_receipt['tempo_instrumentation'] = self.tempo_observer.receipt
        self.events.emit('bt_start', slot=self.slot, **self.policy_receipt)

    def _snapshot(self):
        costs = {}
        affordable = {}
        kinds = {'pool': U.SPAWNINGPOOL, 'supply': U.OVERLORD, 'queen': U.QUEEN,
                 'expansion': U.HATCHERY, 'worker': U.DRONE, 'army': U.ZERGLING}
        for branch, unit in kinds.items():
            cost = self.calculate_cost(unit)
            costs[branch] = {'minerals': cost.minerals, 'vespene': cost.vespene,
                             'supply_left': self.calculate_supply_cost(unit),
                             'larva': int(branch in ('supply', 'worker', 'army')),
                             'idle_hatcheries': int(branch == 'queen'),
                             'workers': int(branch in ('pool', 'expansion'))}
            affordable[branch] = bool(self.can_afford(unit))
        snapshot = {'game_loop': int(self.state.game_loop), 'game_seconds': self.time,
                'minerals': self.minerals, 'vespene': self.vespene, 'supply_left': self.supply_left,
                'larva': self.larva.amount, 'workers': self.workers.amount,
                'hatcheries': self.townhalls.amount, 'idle_hatcheries': self.townhalls.ready.idle.amount,
                'pools': self.structures(U.SPAWNINGPOOL).amount,
                'pools_ready': self.structures(U.SPAWNINGPOOL).ready.amount,
                'queens': self.units(U.QUEEN).amount, 'zerglings': self.units(U.ZERGLING).amount,
                'pending_pool': self.already_pending(U.SPAWNINGPOOL),
                'pending_overlord': self.already_pending(U.OVERLORD),
                'pending_queen': self.already_pending(U.QUEEN),
                'pending_hatchery': self.already_pending(U.HATCHERY),
                'pending_drone': self.already_pending(U.DRONE),
                'attack_started': self.attack_started, 'costs': costs, 'affordable': affordable}
        if self.pressure_audit:
            from .pressure_inputs import capture_pressure_projection
            from .pressure_context import project_pressure
            capture = capture_pressure_projection(self).to_dict()
            config = {'schema': 'sc2-local-ground-pressure-config', 'version': 1,
                      'radius': self.pressure_parameters['radius'],
                      'minimum_count': self.pressure_parameters['minimum_count']}
            context = project_pressure(capture['projection'], current_game_loop=snapshot['game_loop'],
                                       config=config).to_dict()
            snapshot.update(pressure_context=context, pressure_input_capture=capture['capture_receipt'],
                            pressure_parameters=dict(self.pressure_parameters),
                            pressure_queue_budget_used=self.pressure_queue_budget_used,
                            pending_zergling=self.already_pending(U.ZERGLING))
        return snapshot

    async def _do_actions(self, actions, prevent_double=True):
        if self.command_audit is None:
            return await super()._do_actions(actions, prevent_double=prevent_double)
        self.command_audit.flush_seen(int(self.state.game_loop), actions)
        try:
            return await super()._do_actions(actions, prevent_double=prevent_double)
        finally:
            self.command_audit.flush_finished()

    async def _macro(self):
        snapshot = self._snapshot()
        if self.tempo_audit:
            self.tempo_frame_ref = {'game_loop': snapshot['game_loop'], 'player_id': self.player_id,
                'observation_sha256': snapshot['pressure_input_capture']['observation_identity']['sha256']}
        conditions, intents, conflicts = evaluate_intents(snapshot, dict(self.tree.parameters))
        nodes, action_records, queued_objects = [], [], []
        attempted = False

        async def action(name):
            nonlocal attempted
            if name == 'idle':
                action_records.append({'action': name, 'queued': False, 'reason': 'no_selected_macro_action'})
                return Status.SUCCESS
            if attempted:
                action_records.append({'action': name, 'queued': False, 'reason': 'one_macro_action_per_tick'})
                return Status.RUNNING
            branch = ACTION_BRANCH[name]
            # Action guards cannot be bypassed by a changed JSON tree.
            report = intents[branch]
            if not report['wants'] or report['policy_gates_failed']:
                action_records.append({'action': name, 'queued': False, 'reason': 'action_guard'})
                return Status.FAILURE
            attempted = True
            if report['resource_deficits'] or not snapshot['affordable'][branch]:
                action_records.append({'action': name, 'queued': False, 'reason': 'resource_wait',
                                       'selected': True, 'deficits': report['resource_deficits']})
                return Status.RUNNING
            before = len(self.actions)
            if name == 'build_pool':
                near = self.townhalls.first.position.towards(self.game_info.map_center, 5)
                await self.build(U.SPAWNINGPOOL, near=near)
            elif name == 'train_queen':
                self.townhalls.ready.idle.first.train(U.QUEEN)
            elif name == 'expand':
                await self.expand_now()
            else:
                unit = {'train_overlord': U.OVERLORD, 'train_drone': U.DRONE, 'train_zerglings': U.ZERGLING}[name]
                self.larva.sorted(key=lambda item: item.tag).first.train(unit)
            queued = len(self.actions) > before
            commands = []
            for command in self.actions[before:]:
                target = getattr(command, 'target', None)
                commands.append({'unit_tag': getattr(getattr(command, 'unit', None), 'tag', None),
                                 'ability': getattr(getattr(command, 'ability', None), 'name', None),
                                 'target_tag': getattr(target, 'tag', None),
                                 'target_position': list(target) if isinstance(target, tuple) else None})
            action_records.append({'action': name, 'queued': queued, 'selected': True, 'commands': commands,
                                   'reason': 'command_queued' if queued else 'no_command_from_adapter',
                                   'completion_observed': False})
            if queued:
                queued_objects.append((len(action_records) - 1, tuple(self.actions[before:])))
            self.counts[f'queued.{branch}'] += int(queued)
            return Status.SUCCESS if queued else Status.RUNNING

        status = await tick_tree(self.tree, lambda name: conditions[name], action, nodes.append)
        if self.pressure_audit:
            from .pressure_policy import budget_after_tick
            self.pressure_queue_budget_used = budget_after_tick(
                nodes, action_records, self.pressure_queue_budget_used,
                self.pressure_parameters['queue_budget'])
            self.policy_receipt['pressure_queued_opportunities_used'] = self.pressure_queue_budget_used
            if self.command_audit is None:
                raise RuntimeError('Pressure mode requires the per-player transport auditor')
            action_nodes = [node for node in nodes if node['type'] == 'action']
            for index, objects in queued_objects:
                action_records[index]['command_local_ids'] = self.command_audit.register_macro(
                    snapshot['game_loop'], self.tree.sha256, action_nodes[index]['node_id'],
                    action_records[index]['action'], objects)
        selected = next((r['action'] for r in action_records if r.get('selected')), 'idle')
        selected_branch = ACTION_BRANCH.get(selected)
        visited_conditions = {node['leaf_name'] for node in nodes if node['type'] == 'condition'}
        visited_actions = {node['leaf_name'] for node in nodes if node['type'] == 'action'}
        branch_actions = {branch: action for action, branch in ACTION_BRANCH.items()}
        self.counts['ticks'] += 1
        self.counts[f'selected.{selected_branch or "idle"}'] += 1
        for branch, report in intents.items():
            report['selected'] = branch == selected_branch
            report['condition_visited'] = BRANCH_CONDITION[branch] in visited_conditions
            report['action_visited'] = branch_actions[branch] in visited_actions
            report['eligible_unselected'] = report['condition'] and branch != selected_branch
            report['selection_context'] = selected_branch
            self.counts[f'eligible_unselected.{branch}'] += int(report['eligible_unselected'])
            if report['wants'] and not report['policy_gates_failed']:
                for resource in report['resource_deficits']:
                    self.counts[f'shortage.{branch}.{resource}'] += 1
        for pair in conflicts:
            self.counts['joint_budget.' + '+'.join(pair['branches'])] += 1
        self.trace.emit('bt_tick', slot=self.slot, player_id=self.player_id,
                        tree_sha256=self.tree.sha256, snapshot=snapshot, conditions=conditions,
                        intents=intents, candidate_joint_budget_conflicts=conflicts,
                        nodes=nodes, actions=action_records, status=status.value,
                        diagnostic_scope='Pre-decision affordability and eligibility versus actual visits/selection; not causal attribution')
        self.policy_receipt['counters'] = dict(self.counts)
        self.last_completed_bt_game_loop = int(snapshot['game_loop'])

    async def on_end(self, result):
        self.policy_receipt['counters'] = dict(self.counts)
        write_json(self.output_dir / f'bt-summary-player-{self.slot}.json', self.policy_receipt)
        await super().on_end(result)
