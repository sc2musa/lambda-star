"""Preserve actual peer cancellation evidence; never manufacture an on_end result."""
from pathlib import Path

from .common import write_json


def record_time_limit_cancellations(bots, raw_results, output_dir, events):
    if len(bots) != len(raw_results):
        raise ValueError('Bot/result inventory mismatch')
    triggers = [bot.slot for bot in bots if bot.receipt.get('termination') == 'game_time_limit']
    if not triggers:
        return
    for bot, result in zip(bots, raw_results):
        if result != 'CancelledAfterPeerAbort' or bot.receipt.get('exception'):
            continue
        observed_loop = getattr(getattr(bot, 'state', None), 'game_loop', None)
        if observed_loop is not None:
            observed_loop = int(observed_loop)
        cancellation = {
            'reason': 'peer_game_time_limit', 'trigger_slots': triggers,
            'last_observed_game_loop': observed_loop,
            'last_completed_bt_game_loop': getattr(bot, 'last_completed_bt_game_loop', None),
            'last_completed_policy_game_loop': getattr(bot, 'last_completed_policy_game_loop', None),
            'on_end_invoked': bool(getattr(bot, 'on_end_invoked', False)),
        }
        bot.receipt.update(termination='cancelled_after_peer_game_time_limit',
                           last_bot_game_loop=observed_loop, cancellation=cancellation)
        policy = getattr(bot, 'policy_receipt', None)
        if policy is not None and policy.get('controller') != 'code_policy':
            # This is the completed-tick policy receipt already maintained by TreeZerg.
            # It does not certify actions in a partially executed, cancelled tick.
            write_json(Path(output_dir) / f'bt-summary-player-{bot.slot}.json', policy)
        events.emit('bot_cancelled_after_peer_limit', slot=bot.slot, **cancellation)
