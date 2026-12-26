"""An own unit's order with an ability id unknown to python-sc2 7.3.0 (game 5.0.16: 4135) no longer aborts a game."""
from pathlib import Path
import sys
from types import SimpleNamespace
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from s2clientprotocol import raw_pb2  # noqa: E402
from sc2.ids.ability_id import AbilityId  # noqa: E402
from sc2.unit import Unit, UnitOrder  # noqa: E402

from sc2_zvz import bot  # noqa: E402,F401  (bot.py installs the guard on import)
from sc2_zvz import sc2_compat  # noqa: E402

UNKNOWN = 4135


def fake_bot():
    known = {AbilityId.SMART.value: 'smart-data', AbilityId.HARVEST_GATHER_DRONE.value: 'gather-data'}
    return SimpleNamespace(state=SimpleNamespace(game_loop=0), game_data=SimpleNamespace(abilities=known))


def unit_with(*ability_ids):
    proto = raw_pb2.Unit(tag=1, unit_type=104)
    for ability_id in ability_ids:
        order = proto.orders.add()
        order.ability_id = ability_id
        order.target_unit_tag = 7
    return proto


class UnknownAbilityGuardTests(unittest.TestCase):
    def test_cause_is_an_id_missing_from_the_python_sc2_table(self):
        self.assertNotIn(UNKNOWN, {a.value for a in AbilityId})
        with self.assertRaises(KeyError):
            UnitOrder.from_proto(unit_with(UNKNOWN).orders[0], fake_bot())

    def test_unknown_orders_are_left_out_and_known_ones_kept_in_order(self):
        unit = Unit(unit_with(AbilityId.HARVEST_GATHER_DRONE.value, UNKNOWN, AbilityId.SMART.value), fake_bot())
        self.assertEqual([o.ability for o in unit.orders], ['gather-data', 'smart-data'])
        self.assertEqual(unit.orders[0].target, 7)
        self.assertFalse(unit.is_idle)

    def test_only_unknown_order_gives_no_typed_orders_but_unit_is_not_idle(self):
        unit = Unit(unit_with(UNKNOWN), fake_bot())
        self.assertEqual(unit.orders, [])
        self.assertFalse(unit.is_idle)
        self.assertIsNone(unit.order_target)

    def test_units_without_unknown_orders_are_unchanged(self):
        unit = Unit(unit_with(AbilityId.SMART.value), fake_bot())
        expected = [UnitOrder.from_proto(o, unit._bot_object) for o in unit._proto.orders]
        self.assertEqual(unit.orders, expected)
        self.assertTrue(Unit(unit_with(), fake_bot()).is_idle)

    def test_install_is_idempotent(self):
        before = Unit.__dict__['orders']
        sc2_compat.install()
        self.assertIs(Unit.__dict__['orders'], before)
        self.assertTrue(Unit._unknown_ability_guard)


if __name__ == '__main__':
    unittest.main()
