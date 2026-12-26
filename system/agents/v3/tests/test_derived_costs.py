"""Creep tumor cost metadata."""
from types import SimpleNamespace
import unittest
from unittest.mock import Mock

import agents.v3.contracts  # noqa: F401  (puts runtime/ on sys.path)
from sc2.game_data import Cost
from sc2.ids.unit_typeid import UnitTypeId as U
from sc2_zvz.policy_bot import policy_unit_cost


class DerivedCostTests(unittest.TestCase):
    def test_energy_created_tumors_do_not_receive_a_drone_refund(self):
        bot = SimpleNamespace(calculate_cost=Mock(return_value=Cost(300, 0)))
        for unit in (U.CREEPTUMOR, U.CREEPTUMORBURROWED, U.CREEPTUMORQUEEN):
            result = policy_unit_cost(bot, unit)
            self.assertEqual((result.minerals, result.vespene), (0, 0))
        bot.calculate_cost.assert_not_called()
        self.assertEqual(policy_unit_cost(bot, U.HATCHERY).minerals, 300)
        bot.calculate_cost.assert_called_once_with(U.HATCHERY)


if __name__ == '__main__':
    unittest.main()
