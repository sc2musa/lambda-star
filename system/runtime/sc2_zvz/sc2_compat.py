"""python-sc2 (BurnySc2 7.3.0) guard for abilities newer than its id table; installed on import by bot.py.

BurnySc2 7.3.0 builds GameData.abilities only from its own AbilityId enum, which stops at game 5.0.14. The 5.0.16
retail client can give an own unit an order whose ability is not in that table (seen: 4135). python-sc2's
Unit.orders then raised KeyError, and since BotAI.already_pending() reads the orders of every own unit, the
game aborted as invalid (1 of Stage III's training games, 3 of the 2026-12-13 map test).

The guard leaves such orders out of python-sc2's typed Unit.orders only. Raw protos are untouched, so the
policy observation (policy_bot._unit_dto reads proto.orders, ability ids as integers) and Unit.is_idle are
unchanged, and a game in which no unit carries an unknown ability behaves exactly as before.
"""
from __future__ import annotations

from functools import cached_property

from sc2.unit import Unit, UnitOrder


def _known_orders(self) -> list[UnitOrder]:
    abilities = self._bot_object.game_data.abilities
    return [UnitOrder.from_proto(order, self._bot_object) for order in self._proto.orders
            if order.ability_id in abilities]


def install() -> None:
    if getattr(Unit, '_unknown_ability_guard', False):
        return
    orders = cached_property(_known_orders)
    orders.__set_name__(Unit, 'orders')
    Unit.orders = orders
    Unit._unknown_ability_guard = True


install()
