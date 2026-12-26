"""Replay evidence: digest arithmetic on synthetic records, and the real sc2reader path when a replay is present."""
import gzip
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from agents.v3.replay_digest import derive, value
from agents.v3.replay_report import Game, clock, load_records

ROOT = Path(__file__).resolve().parents[3]


def stats(t, p, supply, army, bank, killed=0, lost=0):
    return {'kind': 'stats', 't': t, 'p': p, 'workers': 20, 'supply': [supply, 200], 'bank': [bank, 0],
            'rate': [0, 0], 'army_value': army, 'killed': {'army': killed, 'economy': 0, 'technology': 0},
            'lost': {'army': lost, 'economy': 0, 'technology': 0}}


def synthetic_events():
    meta = {'kind': 'meta', 'game_seconds': 900.0,
            'players': {'1': {'label': 'parent', 'start': [30, 130]}, '2': {'label': 'computer Harder', 'start': [140, 30]}}}
    events = [
        {'kind': 'created', 't': 0.0, 'p': 1, 'id': 1, 'type': 'Hatchery', 'x': 30, 'y': 130},
        {'kind': 'created', 't': 0.0, 'p': 2, 'id': 2, 'type': 'Hatchery', 'x': 140, 'y': 30},
        stats(0.04, 1, 12, 0, 50), stats(0.04, 2, 12, 0, 50),
        {'kind': 'structure_started', 't': 100.0, 'p': 1, 'id': 3, 'type': 'Hatchery', 'x': 60, 'y': 110},
        *({'kind': 'created', 't': 200.0, 'p': 1, 'id': 10 + i, 'type': 'Roach', 'x': 30, 'y': 130} for i in range(5)),
        *({'kind': 'created', 't': 200.0, 'p': 2, 'id': 20 + i, 'type': 'Roach', 'x': 140, 'y': 30} for i in range(4)),
        {'kind': 'morphed', 't': 300.0, 'p': 1, 'id': 14, 'type': 'Ravager', 'from': 'Roach'},
        {'kind': 'upgrade', 't': 500.0, 'p': 1, 'name': 'GlialReconstitution'},
        stats(305.0, 1, 60, 1000, 400), stats(305.0, 2, 60, 900, 100),
        stats(312.0, 1, 61, 1000, 400), stats(312.0, 2, 61, 900, 100),  # inside the same 30 s sample: dropped
        stats(600.0, 1, 192, 8000, 4000), stats(600.0, 2, 150, 6000, 300),
        # One fight at the enemy main: P1 loses 2 Roach, P2 loses 4 Roach and its Hatchery.
        *({'kind': 'died', 't': 610.0 + i, 'p': 1, 'id': 10 + i, 'type': 'Roach', 'x': 138, 'y': 32,
           'killer_p': 2, 'killer_type': 'Roach'} for i in range(2)),
        *({'kind': 'died', 't': 611.0 + i, 'p': 2, 'id': 20 + i, 'type': 'Roach', 'x': 139, 'y': 31,
           'killer_p': 1, 'killer_type': 'Roach'} for i in range(4)),
        {'kind': 'died', 't': 620.0, 'p': 2, 'id': 2, 'type': 'Hatchery', 'x': 140, 'y': 30, 'killer_p': 1,
         'killer_type': 'Roach'},
        # A death without a killer is not combat.
        {'kind': 'died', 't': 650.0, 'p': 1, 'id': 300, 'type': 'Overlord', 'x': 30, 'y': 130, 'killer_p': None,
         'killer_type': None},
        stats(900.0, 1, 190, 7800, 9000, killed=600, lost=200), stats(900.0, 2, 120, 4000, 100, killed=200, lost=600),
    ]
    return meta, events


def synthetic_game():
    meta, events = synthetic_events()
    activity = [{'game_seconds': 590.0, 'mode': 'advance', 'reason': 'x', 'army_count': 40, 'army_in_enemy_half': 30},
                {'game_seconds': 700.0, 'mode': 'regroup', 'reason': 'y', 'army_count': 40, 'army_in_enemy_half': 0}]
    return Game(meta, derive(meta, events), result={'classification': 'game_time_limit'}, activity=activity,
                match_id='00-parent')


class ReplayReportTests(unittest.TestCase):
    def test_derive_keeps_only_aggregates(self):
        meta, events = synthetic_events()
        records = derive(meta, events)
        self.assertEqual({r['kind'] for r in records}, {'stats', 'fight', 'structure_lost', 'build'})
        p1 = [r for r in records if r['kind'] == 'stats' and r['p'] == 1]
        self.assertEqual([r['t'] for r in p1], [0.04, 305.0, 600.0, 900.0])
        self.assertEqual(p1[1]['army'], {'Roach': 4, 'Ravager': 1})
        self.assertEqual(p1[1]['bases'], 2)
        self.assertEqual(p1[-1]['army'], {'Roach': 2, 'Ravager': 1})

    def test_fights_value_losses_and_ignore_uncredited_deaths(self):
        game = synthetic_game()
        self.assertEqual(len(game.engagements), 1)
        fight = game.engagements[0]
        self.assertEqual(fight['value'], {'1': 2 * value('Roach'), '2': 4 * value('Roach') + value('Hatchery')})
        self.assertTrue(fight['where'].startswith('P2 main'))
        self.assertIn('advance/x', '\n'.join(game.fight_lines()))
        self.assertEqual([s['type'] for s in game.lost_structures], ['Hatchery'])

    def test_summary_and_index_report_maxing_bank_and_structures(self):
        game = synthetic_game()
        text = '\n'.join(game.summary())
        self.assertIn('supply>=190 at 10:00', text)
        self.assertIn('peak bank 9000m', text)
        self.assertIn('Structures destroyed by P1: 1 worth 300', text)
        self.assertIn('hatcheries started 1 (1:40)', text)
        self.assertIn('time limit', text)
        line = game.index_line()
        self.assertIn('structures killed/lost 300/0', line)
        self.assertIn('bases at end P1/P2 2/0', line)
        self.assertIn('4 Roach, 1 Ravager', '\n'.join(game.army_lines(300)))
        self.assertEqual(clock(754.6), '12:35')

    def test_digest_is_short(self):
        self.assertLess(len('\n'.join(synthetic_game().digest())), 4000)

    def test_read_trace_caps_output(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            (root / 'evidence/00-x').mkdir(parents=True)
            with gzip.open(root / 'evidence/00-x/policy-player-1.jsonl.gz', 'wt', encoding='utf-8') as stream:
                for tick in range(50):
                    stream.write(json.dumps({'event': 'policy_tick', 'game_loop': tick, 'observation': 'x' * 20000}) + '\n')
            (root / 'evidence/index.json').write_text(json.dumps({'matches': [
                {'match_id': '00-x', 'files': [{'path': 'evidence/00-x/policy-player-1.jsonl.gz'}]}]}), encoding='utf-8')
            tool = root / 'read_trace.py'
            tool.write_bytes((ROOT / 'agents/v3/read_trace.py').read_bytes())
            out = subprocess.run([sys.executable, '-B', str(tool), '--match', '00-x', '--limit', '500'],
                                 capture_output=True, text=True, check=True).stdout
            self.assertLess(len(out), 41000)
            self.assertIn('record truncated', out)
            self.assertIn('output cap', out)


@unittest.skipUnless(any((ROOT / 'runs').glob('eval/adaptive-zerg-4/Harder/s900100000/seed-900100000/match.SC2Replay')),
                     'needs a local replay')
class RealReplayTests(unittest.TestCase):
    def test_sc2reader_extraction(self):
        try:
            import sc2reader  # noqa: F401
        except ImportError:
            self.skipTest('sc2reader not installed')
        from agents.v3.replay_digest import extract, write_replay_evidence
        replay = ROOT / 'runs/eval/adaptive-zerg-4/Harder/s900100000/seed-900100000/match.SC2Replay'
        meta, records = extract(replay, {'1': 'adaptive-zerg-4', '2': 'computer Harder'})
        self.assertAlmostEqual(meta['game_seconds'], 1200.4, places=0)
        self.assertTrue(meta['players']['1']['start'] and meta['players']['2']['start'])
        kinds = {r['kind'] for r in records}
        self.assertTrue({'stats', 'created', 'died', 'structure_started', 'upgrade'} <= kinds)
        # The policy trace for this game records the Spawning Pool start at 73-76 game seconds.
        pool = next(r for r in records if r['kind'] == 'structure_started' and r['type'] == 'SpawningPool' and r['p'] == 1)
        self.assertTrue(70 <= pool['t'] <= 80)
        with tempfile.TemporaryDirectory() as temp:
            paths, line = write_replay_evidence(replay, temp, labels={'1': 'adaptive-zerg-4', '2': 'computer Harder'},
                                                result={'classification': 'game_time_limit'}, match_id='00-x')
            _, derived = load_records(paths[0])
            self.assertFalse({r['kind'] for r in derived} & {'created', 'died'})
            self.assertLess(paths[0].stat().st_size, 80000)
            self.assertLess(paths[1].stat().st_size, 5000)
            self.assertIn('00-x | adaptive-zerg-4', line)


if __name__ == '__main__':
    unittest.main()
