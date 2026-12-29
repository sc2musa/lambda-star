"""Opening validation regression tests; no game or model process is launched."""
from pathlib import Path
from types import SimpleNamespace
import sys
import unittest
from unittest.mock import AsyncMock, Mock, patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from sc2_zvz.bot import MinimalZerg
from sc2_zvz.common import expected_zerg_start, game_target


class GameStartTests(unittest.IsolatedAsyncioTestCase):
    def opening(self, version, workers, supply_cap, *, game_loop=0):
        target = game_target(version)
        ping = SimpleNamespace(game_version=target['game_version_prefix'] + str(target['base_build']),
                               base_build=target['base_build'], data_build=target['base_build'],
                               data_version=target['data_version'])
        return SimpleNamespace(
            client=SimpleNamespace(ping=AsyncMock(return_value=SimpleNamespace(ping=ping))),
            slot=1, player_id=1, step_size=8, receipt={}, events=Mock(),
            profile=SimpleNamespace(receipt=lambda: {'name': 'test'}),
            state=SimpleNamespace(game_loop=game_loop), workers=SimpleNamespace(amount=workers),
            townhalls=SimpleNamespace(amount=1), units=lambda _: SimpleNamespace(amount=1),
            minerals=50, vespene=0, supply_used=workers, supply_cap=supply_cap)

    async def test_each_build_accepts_its_standard_opening(self):
        for version, workers, cap in [('4.10', 12, 14), ('5.0.16', 8, 12), ('5.0.17', 12, 14)]:
            with self.subTest(version=version), patch('sc2_zvz.common._active_game_version', version):
                bot = self.opening(version, workers, cap)
                await MinimalZerg.on_start(bot)
                self.assertNotIn('exception', bot.receipt)
                self.assertEqual(bot.receipt['normal_start'], expected_zerg_start(version))
                bot.events.emit.assert_any_call('normal_start_verified', slot=1, **bot.receipt['normal_start'])

    async def test_another_builds_opening_is_rejected(self):
        for version, workers, cap in [('4.10', 8, 12), ('5.0.16', 12, 14), ('5.0.17', 8, 12)]:
            with self.subTest(version=version), patch('sc2_zvz.common._active_game_version', version):
                bot = self.opening(version, workers, cap)
                with self.assertRaisesRegex(RuntimeError, 'normal Zerg melee start'):
                    await MinimalZerg.on_start(bot)
                self.assertIn('exception', bot.receipt)

    async def test_windows_supply_and_frame_checks_remain_strict(self):
        for cap, loop in [(14, 0), (12, -1), (12, 16)]:
            with self.subTest(cap=cap, loop=loop), patch('sc2_zvz.common._active_game_version', '5.0.16'):
                bot = self.opening('5.0.16', 8, cap, game_loop=loop)
                with self.assertRaisesRegex(RuntimeError, 'normal Zerg melee start'):
                    await MinimalZerg.on_start(bot)

    async def test_correct_opening_does_not_bypass_engine_version_check(self):
        bot = self.opening('4.10', 8, 12)
        with patch('sc2_zvz.common._active_game_version', '5.0.16'):
            with self.assertRaisesRegex(RuntimeError, 'base_build'):
                await MinimalZerg.on_start(bot)

    def test_auditor_can_select_recorded_build_independently_of_active_build(self):
        with patch('sc2_zvz.common._active_game_version', '5.0.16'):
            self.assertEqual(expected_zerg_start('4.10'), {
                'game_loop': 0, 'drones': 12, 'hatcheries': 1, 'overlords': 1,
                'minerals': 50, 'vespene': 0, 'supply_used': 12, 'supply_cap': 14})
            self.assertEqual(expected_zerg_start('5.0.16'), {
                'game_loop': 0, 'drones': 8, 'hatcheries': 1, 'overlords': 1,
                'minerals': 50, 'vespene': 0, 'supply_used': 8, 'supply_cap': 12})


if __name__ == '__main__':
    unittest.main()
