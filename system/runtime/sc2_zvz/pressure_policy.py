"""Bounded, explicit pressure guards; these never command game units."""
from __future__ import annotations

from .pressure_context import project_pressure

PRESSURE_ACTION_NODE = 'pressure.action'
DEFAULT_PRESSURE_PARAMETERS = {'radius': 15, 'minimum_count': 2, 'army_cap': 12, 'queue_budget': 6}


def budget_after_tick(nodes, records, used, limit):
    """Consume one opportunity only for the catalogued special queued command."""
    if type(used) is not int or type(limit) is not int or not 0 <= used <= limit:
        raise ValueError('Invalid pressure budget state')
    action_nodes = [node for node in nodes if node['type'] == 'action']
    if len(action_nodes) != len(records):
        raise ValueError('Action trace and records disagree')
    special = [(node, record) for node, record in zip(action_nodes, records)
               if node['node_id'] == PRESSURE_ACTION_NODE]
    if len(special) > 1:
        raise ValueError('Repeated special action node')
    consumed = 0
    if special:
        node, record = special[0]
        if node['leaf_name'] != 'train_zerglings' or record['action'] != 'train_zerglings':
            raise ValueError('Special node must train zerglings')
        consumed = int(record.get('queued') is True)
        if consumed and (record.get('selected') is not True or node['status'] != 'SUCCESS'):
            raise ValueError('Special queue evidence is inconsistent')
    if used + consumed > limit:
        raise ValueError('Special queued command exceeded its whole-match budget')
    return used + consumed


def evaluate_pressure_guards(snapshot):
    """Recompute context from its complete projection instead of trusting a count.

    A queue budget limits special branch macro commands over the WHOLE match.
    It is not a promise that an expansion can eventually complete under attack.
    """
    context = snapshot['pressure_context']
    parameters = snapshot['pressure_parameters']
    config = {'schema': 'sc2-local-ground-pressure-config', 'version': 1,
              'radius': parameters['radius'], 'minimum_count': parameters['minimum_count']}
    actual = project_pressure(context['projection'], current_game_loop=snapshot['game_loop'],
                              config=config).to_dict()
    if context != actual:
        raise ValueError('Pressure receipt differs from its projection/configuration')
    used = snapshot['pressure_queue_budget_used']
    if type(used) is not int or not 0 <= used <= parameters['queue_budget']:
        raise ValueError('Pressure command budget is outside the frozen bounds')
    return {
        'pressure_fresh': actual['pressure_fresh'],
        'local_ground_pressure': actual['local_observed_ground_pressure'],
        'pressure_budget_available': used < parameters['queue_budget'],
        'below_defence_cap': snapshot['zerglings'] + snapshot['pending_zergling'] < parameters['army_cap'],
    }
