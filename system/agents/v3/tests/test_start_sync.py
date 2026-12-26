import asyncio
from types import SimpleNamespace
import unittest

from sc2_zvz.common import PeerStopTimeout, monitor_game_loops
from sc2_zvz.engine import StartDesync, guard_start_sync


class FakeBot:
    def __init__(self, slot):
        self.slot = slot
        self.state = SimpleNamespace(game_loop=0)
        self.steps = []

    async def on_step(self, iteration):
        self.steps.append(iteration)


def step(bot, iteration, loop):
    bot.state.game_loop = loop
    asyncio.run(bot.on_step(iteration))


class StartSyncTests(unittest.TestCase):
    def test_clients_on_the_same_loop_keep_playing(self):
        bots, manifest = [FakeBot(1), FakeBot(2)], {}
        guard_start_sync(bots, manifest)
        for iteration, loop in ((0, 0), (1, 9), (2, 17)):
            for bot in bots:
                step(bot, iteration, loop)
        self.assertNotIn('start_desync', manifest)
        self.assertEqual(bots[0].steps, [0, 1, 2])
        self.assertEqual(bots[1].steps, [0, 1, 2])

    def test_first_observation_offset_that_converges_is_not_a_desync(self):
        # runs/diag-desync: loops 1/0 or 2/0 at iteration 0, equal from iteration 1, normal games.
        bots, manifest = [FakeBot(1), FakeBot(2)], {}
        guard_start_sync(bots, manifest)
        for iteration, loops in ((0, (2, 0)), (1, (10, 10)), (2, (18, 18))):
            for bot, loop in zip(bots, loops):
                step(bot, iteration, loop)
        self.assertEqual(manifest, {})
        self.assertEqual(bots[1].steps, [0, 1, 2])

    def test_clients_on_different_loops_stop_the_game(self):
        bots, manifest = [FakeBot(1), FakeBot(2)], {}
        guard_start_sync(bots, manifest)
        step(bots[0], 0, 0)
        step(bots[1], 0, 0)
        step(bots[0], 1, 11)
        with self.assertRaises(StartDesync):
            step(bots[1], 1, 9)
        self.assertEqual(manifest['start_desync'], {'1': 11, '2': 9})


class LockstepPeer:
    """Like Burny's Protocol: a cancel first waits for the reply to the step already sent.

    In a two-client game that reply never comes once the other client stops; only closing
    the websocket ends the wait (aiohttp then fails the receive)."""

    def __init__(self):
        self.closed = asyncio.Event()

    async def play(self):
        try:
            await self.closed.wait()
        except asyncio.CancelledError:
            await self.closed.wait()
            raise TypeError('websocket closed while waiting for the step reply')

    async def close(self):
        self.closed.set()


async def desynced(message):
    raise StartDesync(message)


class PeerAbortTests(unittest.TestCase):
    """2026-12-06: a StartDesync on iteration 1 left the worker waiting on the peer's step until the wall timeout."""

    def run_monitor(self, peer, release):
        aborts = []
        receipts = [{'termination': 'normal'}, {'termination': 'normal', 'exception': 'StartDesync'}]
        coroutine = monitor_game_loops([peer.play(), desynced('loops {1: 10, 2: 11}')], receipts,
                                       lambda partial, cancelled: aborts.append(cancelled),
                                       release=release, grace=0.05)
        return asyncio.run(asyncio.wait_for(coroutine, timeout=5)), aborts

    def test_peer_blocked_on_its_step_reply_is_released_and_the_worker_goes_on(self):
        peer, released = LockstepPeer(), []

        async def release(indices):
            released.append(indices)
            await peer.close()

        outcomes, aborts = self.run_monitor(peer, release)
        self.assertEqual(aborts, [[0]])
        self.assertEqual(released, [[0]])
        self.assertEqual(outcomes[0], 'CancelledAfterPeerAbort')
        self.assertIsInstance(outcomes[1], StartDesync)

    def test_peer_that_cannot_be_released_raises_instead_of_hanging(self):
        with self.assertRaisesRegex(PeerStopTimeout, r'slots \[1\]'):
            self.run_monitor(LockstepPeer(), None)

    def test_last_game_loop_ending_abnormally_leaves_nothing_to_stop(self):
        # A computer game has one game loop; reaching the time limit is a non-normal termination.
        async def time_limit():
            return 'Tie'

        aborts = []
        coroutine = monitor_game_loops([time_limit()], [{'termination': 'game_time_limit'}],
                                       lambda partial, cancelled: aborts.append(cancelled), grace=0.05)
        self.assertEqual(asyncio.run(asyncio.wait_for(coroutine, timeout=5)), ['Tie'])
        self.assertEqual(aborts, [[]])

    def test_peer_that_honours_the_cancel_needs_no_release(self):
        released = []

        async def idle():
            await asyncio.Event().wait()

        async def release(indices):
            released.append(indices)

        class Idle:
            play = staticmethod(idle)

        outcomes, _ = self.run_monitor(Idle(), release)
        self.assertEqual(released, [])
        self.assertEqual(outcomes[0], 'CancelledAfterPeerAbort')


if __name__ == '__main__':
    unittest.main()
