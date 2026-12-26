"""Evaluation infrastructure: order-independent ratings, stopped round-robins, held-out seeds,
pre-registered time-limit ties, the deterministic computer-game cache, and adapter robustness."""
import asyncio
from collections import Counter
import gzip
import json
from pathlib import Path
from types import SimpleNamespace
import tempfile
import unittest

from agents.v3 import league, result_cache
from agents.v3.contracts import RUNTIME, bundle_identity
from agents.v3.evaluation import (SELECTION_RULE, evaluate_comparison, evaluate_dual_track, selection_rule,
                                  summarize_head_to_head)
from agents.v3.feedback import _summarize_records
from agents.v3.matches import execute_plan, run_league_round_robin, validate_config
from agents.v3.seeds import HELDOUT_SEED_RANGE, is_heldout, seed_set
from agents.v3.storage import read, write

HELDOUT = HELDOUT_SEED_RANGE[0] + 17


def _game(p1, p2, result, match_id):
    outcome = {'1': result, '2': {'Victory': 'Defeat', 'Defeat': 'Victory', 'Tie': 'Tie'}[result]}
    return {'match_id': match_id, 'players': {'1': p1, '2': p2}, 'classification': 'normal',
            'engine_outcome_by_player': outcome}


def _failing_worker(job):
    raise RuntimeError('synthetic infrastructure failure')


def _never_called_worker(job):
    raise AssertionError('cached rows must not be dispatched')


def _timed_worker(job):
    import time
    started = time.time()
    time.sleep(1.5)
    write(Path(job['receipt_dir']) / 'span.json', [started, time.time()])
    return _normal_worker(job)


def _normal_worker(job):
    return {**job['row'], 'classification': 'normal', 'engine_outcome_by_player': {'1': 'Victory', '2': 'Defeat'}}


def _flaky_worker(job):
    """Seed 1 fails on its first attempt, seed 2 on every attempt; each attempt leaves a game folder."""
    root = Path(job['receipt_dir']).parents[1]
    marker = root / f"attempts-{job['row']['match_id']}"
    attempt = int(marker.read_text()) + 1 if marker.exists() else 1
    marker.write_text(str(attempt))
    Path(job['directory']).mkdir(parents=True)
    (Path(job['directory']) / 'attempt.txt').write_text(str(attempt))
    if (job['row']['seed'] == 1 and attempt == 1) or job['row']['seed'] == 2:
        return {**job['row'], 'classification': 'invalid', 'engine_outcome_by_player': None,
                'error': f'synthetic websocket timeout {attempt}'}
    return _normal_worker(job)


class RatingTests(unittest.TestCase):
    def test_ratings_do_not_depend_on_game_order(self):
        cycle = [_game('a', 'b', 'Victory', 'm1'), _game('b', 'c', 'Victory', 'm2'), _game('c', 'a', 'Victory', 'm3'),
                 _game('a', 'b', 'Victory', 'm4'), _game('b', 'c', 'Defeat', 'm5'), _game('c', 'a', 'Tie', 'm6')]
        forward = league.compute_elo_and_matrix(['a', 'b', 'c'], cycle)['ratings']
        backward = league.compute_elo_and_matrix(['a', 'b', 'c'], list(reversed(cycle)))['ratings']
        self.assertEqual(forward, backward)

    def test_stronger_policy_rates_higher_and_unbeaten_stays_finite(self):
        games = [_game('strong', 'weak', 'Victory', f'g{i}') for i in range(6)]
        result = league.compute_elo_and_matrix(['strong', 'weak'], games, bootstrap=50)
        ratings = result['ratings']
        self.assertGreater(ratings['strong'], 1000)
        self.assertLess(ratings['weak'], 1000)
        self.assertLess(ratings['strong'], 1600)
        low, high = result['rating_ci95']['strong']
        self.assertLessEqual(low, ratings['strong'])
        self.assertGreaterEqual(high, ratings['strong'])
        again = league.compute_elo_and_matrix(['strong', 'weak'], games, bootstrap=50)
        self.assertEqual(result['rating_ci95'], again['rating_ci95'])  # fixed bootstrap seed

    def test_not_started_rows_are_not_games(self):
        rows = [_game('a', 'b', 'Victory', 'm1'),
                {'match_id': 'm2', 'players': {'1': 'a', '2': 'b'}, 'classification': 'not_started',
                 'engine_outcome_by_player': None},
                {'match_id': 'm3', 'players': {'1': 'a', '2': 'b'}, 'classification': 'invalid',
                 'engine_outcome_by_player': None}]
        result = league.compute_elo_and_matrix(['a', 'b'], rows)
        self.assertEqual(result['scored_games'], 1)
        self.assertEqual(result['stats']['a']['unscored'], 1)


class StoppedRoundRobinTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.base = Path(temp.name).resolve()

    def test_stopped_round_robin_is_incomplete_and_skips_undispatched_rows(self):
        lg_dir = league.init_league(self.base / 'league', RUNTIME / 'policies/zergling-rush',
                                    extra_policy_dirs=[RUNTIME / 'policies/larva-production',
                                                       RUNTIME / 'policies/two-hatchery-rush'])
        fake_map = self.base / 'AcropolisLE.SC2Map'
        fake_map.write_bytes(b'synthetic map')
        result = run_league_round_robin(lg_dir, map_path=fake_map, sc2path=self.base,
                                        output_dir=self.base / 'rr', seeds=[880001], workers=1,
                                        worker=_failing_worker)
        self.assertFalse(result['completed'])
        self.assertTrue(result['stopped_on_failure'])
        self.assertEqual(result['not_started_games'], 4)
        pool = league.verify_league(lg_dir)
        self.assertEqual(len(pool['matches']), 2)
        self.assertEqual({m['classification'] for m in pool['matches']}, {'invalid'})

    def test_resume_plays_only_unstarted_games_and_records_the_whole_chain(self):
        lg_dir = league.init_league(self.base / 'league', RUNTIME / 'policies/zergling-rush',
                                    extra_policy_dirs=[RUNTIME / 'policies/larva-production',
                                                       RUNTIME / 'policies/two-hatchery-rush'])
        fake_map = self.base / 'AcropolisLE.SC2Map'
        fake_map.write_bytes(b'synthetic map')
        common = dict(map_path=fake_map, sc2path=self.base, seeds=[880001], workers=1)
        run_league_round_robin(lg_dir, output_dir=self.base / 'rr1', worker=_failing_worker, **common)
        with self.assertRaisesRegex(ValueError, 'other game settings'):
            run_league_round_robin(lg_dir, output_dir=self.base / 'rr-other', resume_from=self.base / 'rr1',
                                   worker=_never_called_worker, **{**common, 'seeds': [880002]})
        # Stops again after two failures, then a resume of the resume finishes the last two games.
        run_league_round_robin(lg_dir, output_dir=self.base / 'rr2', resume_from=self.base / 'rr1',
                               worker=_failing_worker, **common)
        result = run_league_round_robin(lg_dir, output_dir=self.base / 'rr3', resume_from=self.base / 'rr2',
                                        worker=_normal_worker, **common)
        self.assertTrue(result['completed'])
        ids = [r['match_id'] for r in read(self.base / 'rr1/summary.json')['runs']]
        self.assertEqual([r['match_id'] for r in read(self.base / 'rr2/PLAN.json')['rows']], ids[2:])
        plan = read(self.base / 'rr3/PLAN.json')
        self.assertEqual([r['match_id'] for r in plan['rows']], ids[4:])
        self.assertEqual(plan['resumed_from']['played_there'], 2)
        pool = league.verify_league(lg_dir)
        self.assertEqual(sorted(m['match_id'] for m in pool['matches']), sorted(ids))
        tags = Counter((Path(m['round_dir']).name, m['classification']) for m in pool['matches'])
        self.assertEqual(tags, {('rr1', 'invalid'): 2, ('rr2', 'invalid'): 2, ('rr3', 'normal'): 2})
        with self.assertRaisesRegex(ValueError, 'no unplayed games'):
            run_league_round_robin(lg_dir, output_dir=self.base / 'rr4', resume_from=self.base / 'rr3',
                                   worker=_never_called_worker, **common)

class SeedTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.base = Path(temp.name).resolve()
        self.map = self.base / 'AcropolisLE.SC2Map'
        self.map.write_bytes(b'synthetic map')

    def config(self, **values):
        return validate_config({'map_path': str(self.map), 'sc2path': str(self.base), **values})

    def test_evolution_games_reject_heldout_seeds(self):
        self.assertTrue(is_heldout(HELDOUT))
        for field in ('seeds', 'selfplay_seeds'):
            values = {'seeds': [1, 2]} if field != 'seeds' else {}
            with self.subTest(field=field), self.assertRaisesRegex(ValueError, 'held-out'):
                self.config(**{**values, field: [HELDOUT]})
        self.assertEqual(seed_set([HELDOUT, HELDOUT + 1]), 'heldout')
        self.assertEqual(seed_set([1, 2]), 'training')
        self.assertEqual(seed_set([1, HELDOUT]), 'mixed')

    def test_invalid_retries_is_optional_and_bounded(self):
        self.assertNotIn('invalid_retries', self.config(seeds=[1]))
        self.assertEqual(self.config(seeds=[1], invalid_retries=1)['invalid_retries'], 1)
        for bad in (3, -1, True, 1.0):
            with self.subTest(bad=bad), self.assertRaisesRegex(ValueError, 'invalid_retries'):
                self.config(seeds=[1], invalid_retries=bad)

    def test_larger_seed_sets_and_cache_dir(self):
        config = self.config(seeds=list(range(1, 33)), result_cache_dir=str(self.base / 'cache'))
        self.assertEqual(len(config['seeds']), 32)
        self.assertEqual(config['result_cache_dir'], str((self.base / 'cache').resolve()))
        with self.assertRaisesRegex(ValueError, 'unique new seeds'):
            self.config(seeds=list(range(1, 34)))


class TimeLimitTieTests(unittest.TestCase):
    @staticmethod
    def rows(parent, candidate):
        def row(version, seed, value):
            if value == 'limit':
                return {'version_id': version, 'seed': seed, 'classification': 'game_time_limit',
                        'engine_outcome_by_player': None}
            return {'version_id': version, 'seed': seed, 'classification': 'normal',
                    'engine_outcome_by_player': {'1': value}}
        return [row(v, seed, value) for seed, pair in enumerate(zip(parent, candidate))
                for v, value in zip(('parent', 'candidate'), pair)]

    def test_default_rule_leaves_time_limit_seeds_unscored(self):
        result = evaluate_comparison(self.rows(['Victory'] * 4, ['limit', 'Victory', 'Victory', 'Victory']),
                                     'parent', 'candidate')
        self.assertEqual(result['reason'], 'incomplete_or_censored_results')

    def test_preregistered_tie_rule_scores_time_limit_as_half(self):
        tie_rule = selection_rule('computer_only', time_limit_tie=True)
        self.assertNotEqual(tie_rule, SELECTION_RULE)
        regressed = evaluate_comparison(self.rows(['Victory'] * 4, ['limit', 'Victory', 'Victory', 'Victory']),
                                        'parent', 'candidate', rule=tie_rule)
        self.assertEqual((regressed['reason'], regressed['regressed_pairs']), ('paired_regression', 1))
        improved = evaluate_comparison(self.rows(['Defeat', 'Defeat', 'Victory', 'Victory'],
                                                 ['limit', 'limit', 'Victory', 'Victory']),
                                       'parent', 'candidate', rule=tie_rule)
        self.assertEqual(improved['decision'], 'select_candidate')
        with self.assertRaisesRegex(ValueError, 'Unknown frozen selection rule'):
            evaluate_comparison(self.rows(['Victory'] * 4, ['Victory'] * 4), 'parent', 'candidate',
                                rule={**SELECTION_RULE, 'time_limit_score': 0.25})

    def test_preregistered_net_rule_allows_regressions_when_net_gain_is_two(self):
        net_rule = selection_rule('computer_only', time_limit_tie=True, net_improvement=True)
        self.assertEqual((net_rule['max_regressed_pairs'], net_rule['min_net_improved_pairs']), (None, 2))
        # Stage II arm A generation 5: 3 improved, 1 regressed -> rejected by the zero-regression rule, promoted here.
        parent = ['Victory'] + ['Defeat'] * 7
        candidate = ['Defeat', 'Victory', 'Victory', 'Victory'] + ['Defeat'] * 4
        default = evaluate_comparison(self.rows(parent, candidate), 'parent', 'candidate',
                                      rule=selection_rule('computer_only', time_limit_tie=True))
        self.assertEqual(default['reason'], 'paired_regression')
        promoted = evaluate_comparison(self.rows(parent, candidate), 'parent', 'candidate', rule=net_rule)
        self.assertEqual((promoted['decision'], promoted['improved_pairs'], promoted['regressed_pairs']),
                         ('select_candidate', 3, 1))
        # Net gain 1 (2 improved, 1 regressed) is not enough; a time limit still scores 0.5.
        short = evaluate_comparison(self.rows(parent, ['Defeat', 'Victory', 'limit'] + ['Defeat'] * 5),
                                    'parent', 'candidate', rule=net_rule)
        self.assertEqual((short['decision'], short['reason']), ('retain_parent', 'insufficient_net_improvement'))
        with self.assertRaisesRegex(ValueError, 'net_improvement applies'):
            selection_rule('computer_only', net_improvement=True)
        with self.assertRaisesRegex(ValueError, 'net_improvement applies'):
            selection_rule('dual_track', time_limit_tie=True, net_improvement=True)

    def test_dual_track_tie_rule_scores_head_to_head_time_limits(self):
        sp = [{'match_id': 'sp-p1', 'candidate_slot': '1', 'players': {'1': 'candidate', '2': 'parent'},
               'seed': 5, 'classification': 'game_time_limit', 'engine_outcome_by_player': None},
              {'match_id': 'sp-p2', 'candidate_slot': '2', 'players': {'1': 'parent', '2': 'candidate'},
               'seed': 5, 'classification': 'normal', 'engine_outcome_by_player': {'1': 'Defeat', '2': 'Victory'}}]
        summary = summarize_head_to_head(sp, 'candidate', time_limit_score=0.5)
        self.assertEqual((summary['unscored'], summary['time_limit_ties'], summary['points']), (0, 1, 1.5))
        result = evaluate_dual_track(self.rows(['Victory'] * 4, ['Victory'] * 4), sp, [], 'parent', 'candidate',
                                     rule=selection_rule('dual_track', time_limit_tie=True))
        self.assertEqual(result['decision'], 'select_candidate')


class ResultCacheTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.base = Path(temp.name).resolve()
        self.identity = bundle_identity(RUNTIME / 'policies/zergling-rush')
        self.config = {'opponent': {'id': 'builtin_zerg_hard', 'race': 'Zerg', 'difficulty': 'Hard', 'ai_build': None},
                       'map_sha256': 'm' * 64, 'game_version': '5.0.16', 'game_step': 8,
                       'game_time_limit_seconds': 1200}

    def finished_game(self, folder, *, runtime, status='normal'):
        folder.mkdir(parents=True)
        outcome = {'1': 'Victory', '2': 'Defeat'} if status == 'normal' else {}
        write(folder / 'manifest.json', {
            'status': status, 'accepted_for_smoke': status == 'normal', 'observed_engine_results': outcome,
            'source_sha256': runtime, 'controllers': {'1': {**self.identity, 'trace_level': 'full'}},
            'config': {'seed': 7, 'opponent': 'computer', 'difficulty': 'Hard', 'ai_build': None}})
        with gzip.open(folder / 'policy-player-1.jsonl.gz', 'wt', encoding='utf-8') as stream:
            stream.write('{"event":"policy_tick"}\n')
        return {'match_id': '00-zergling-rush', 'version_id': 'zergling-rush', 'seed': 7, 'classification': status,
                'engine_outcome_by_player': outcome or None, 'worker_status': status}

    def test_store_lookup_materialize_round_trip(self):
        runtime = result_cache.runtime_sources()
        source = self.base / 'old-batch/matches/00-zergling-rush'
        row = self.finished_game(source, runtime=runtime)
        fields = result_cache.key_fields(self.config, self.identity, 7, runtime)
        cache = self.base / 'cache'
        self.assertIsNone(result_cache.lookup(cache, fields, self.identity, runtime))
        result_cache.store(cache, fields, row, source)
        entry = result_cache.lookup(cache, fields, self.identity, runtime)
        self.assertIsNotNone(entry)
        target = self.base / 'new-batch/matches/00-zergling-rush'
        result_cache.materialize(entry, target)
        self.assertEqual(read(target / 'manifest.json'), read(source / 'manifest.json'))
        reused = result_cache.cached_row({'match_id': '00-zergling-rush', 'version_id': 'zergling-rush', 'seed': 7},
                                         entry, fields)
        self.assertEqual(reused['classification'], 'normal')
        self.assertFalse(reused['actual_worker_started'])
        self.assertEqual(reused['cached_from']['match_dir'], str(source))

    def test_runtime_or_seed_change_misses(self):
        runtime = result_cache.runtime_sources()
        source = self.base / 'old/matches/00-zergling-rush'
        row = self.finished_game(source, runtime=runtime)
        cache = self.base / 'cache'
        result_cache.store(cache, result_cache.key_fields(self.config, self.identity, 7, runtime), row, source)
        other_seed = result_cache.key_fields(self.config, self.identity, 8, runtime)
        self.assertIsNone(result_cache.lookup(cache, other_seed, self.identity, runtime))
        changed = {**runtime, 'policy_bot.py': '0' * 64}
        changed_fields = result_cache.key_fields(self.config, self.identity, 7, changed)
        self.assertIsNone(result_cache.lookup(cache, changed_fields, self.identity, changed))

    def test_head_to_head_games_count_two_sc2_clients(self):
        run_root = self.base / 'run'
        run_root.mkdir()
        rows = [{'match_id': f'0{i}-p', 'version_id': 'p', 'seed': i} for i in range(2)]
        rows += [{'match_id': f'sp0{i}', 'version_id': 'p', 'seed': 10 + i, 'kind': 'selfplay',
                  'players': {'1': 'p', '2': 'q'}, 'candidate_slot': '1'} for i in range(2)]
        plan = {'rows': rows}
        write(run_root / 'PLAN.json', plan)
        jobs = [{'row': row, 'receipt_dir': str(run_root / 'jobs' / row['match_id'])} for row in rows]
        execute_plan(run_root, plan, jobs, worker=_timed_worker, workers=2)
        spans = {row['match_id']: read(run_root / 'jobs' / row['match_id'] / 'span.json') for row in rows}

        def overlap(a, b):
            return spans[a][0] < spans[b][1] and spans[b][0] < spans[a][1]
        for selfplay in ('sp00', 'sp01'):
            for other in spans:
                if other != selfplay:
                    self.assertFalse(overlap(selfplay, other), f'{selfplay} ran beside {other}: 4 SC2 clients')
        self.assertTrue(read(run_root / 'summary.json')['completed'])

    def flaky_plan(self, name):
        run_root = self.base / name
        run_root.mkdir()
        rows = [{'match_id': f'0{i}-p', 'version_id': 'p', 'seed': i} for i in range(4)]
        plan = {'rows': rows}
        write(run_root / 'PLAN.json', plan)
        jobs = [{'row': row, 'directory': str(run_root / 'matches' / row['match_id']),
                 'receipt_dir': str(run_root / 'jobs' / row['match_id'])} for row in rows]
        return run_root, plan, jobs

    def test_invalid_games_are_replayed_and_failed_attempts_archived(self):
        run_root, plan, jobs = self.flaky_plan('retry')
        execute_plan(run_root, plan, jobs, worker=_flaky_worker, workers=1, invalid_retries=1,
                     max_consecutive_failures=3)
        summary = read(run_root / 'summary.json')
        self.assertTrue(summary['completed'])
        runs = summary['runs']
        self.assertEqual([r['classification'] for r in runs], ['normal', 'normal', 'invalid', 'normal'])
        self.assertNotIn('failed_attempts', runs[0])
        self.assertEqual([a['attempt'] for a in runs[1]['failed_attempts']], [1])
        self.assertIn('synthetic websocket timeout 1', runs[1]['failed_attempts'][0]['error'])
        archive = run_root / 'failed_attempts' / '01-p' / 'attempt-1'
        self.assertEqual((archive / 'match' / 'attempt.txt').read_text(), '1')
        self.assertTrue((archive / 'job' / 'result.json').exists())
        self.assertEqual((run_root / 'matches' / '01-p' / 'attempt.txt').read_text(), '2')
        # A game that keeps failing is replayed only invalid_retries times and stays invalid.
        self.assertEqual(len(runs[2]['failed_attempts']), 1)
        self.assertEqual((run_root / 'matches' / '02-p' / 'attempt.txt').read_text(), '2')
        self.assertEqual([r['match_id'] for r in runs], [r['match_id'] for r in plan['rows']])

    def test_without_retries_an_invalid_game_is_kept_as_before(self):
        run_root, plan, jobs = self.flaky_plan('no-retry')
        execute_plan(run_root, plan, jobs, worker=_flaky_worker, workers=1, max_consecutive_failures=3)
        runs = read(run_root / 'summary.json')['runs']
        self.assertEqual([r['classification'] for r in runs], ['normal', 'invalid', 'invalid', 'normal'])
        self.assertFalse(any('failed_attempts' in r for r in runs))
        self.assertFalse((run_root / 'failed_attempts').exists())

    def test_retries_stop_with_dispatch_after_consecutive_failures(self):
        run_root, plan, jobs = self.flaky_plan('stop')
        execute_plan(run_root, plan, jobs, worker=_flaky_worker, workers=1, invalid_retries=2,
                     max_consecutive_failures=2)
        summary = read(run_root / 'summary.json')
        self.assertTrue(summary['stopped_on_failure'])
        runs = summary['runs']
        # seed 1 failed (1 consecutive), its replay was queued; seed 2 failed (2) and dispatch stopped.
        self.assertEqual([r['classification'] for r in runs], ['normal', 'invalid', 'invalid', 'not_started'])
        self.assertIn('Replay not started', runs[1]['error'])
        self.assertEqual(len(runs[1]['failed_attempts']), 1)
        self.assertNotIn('failed_attempts', runs[2])

    def test_execute_plan_does_not_dispatch_prefilled_rows(self):
        run_root = self.base / 'run'
        run_root.mkdir()
        rows = [{'match_id': f'0{i}-p', 'version_id': 'p', 'seed': i} for i in range(3)]
        plan = {'rows': rows}
        write(run_root / 'PLAN.json', plan)
        prefilled = {0: {**rows[0], 'classification': 'normal', 'engine_outcome_by_player': {'1': 'Victory', '2': 'Defeat'},
                         'cached_from': {'match_dir': 'x'}},
                     2: {**rows[2], 'classification': 'game_time_limit', 'engine_outcome_by_player': None,
                         'cached_from': {'match_dir': 'y'}}}
        jobs = [{'row': row, 'receipt_dir': str(run_root / 'jobs' / row['match_id'])} for row in rows]
        execute_plan(run_root, plan, jobs, worker=_normal_worker, workers=2, prefilled=prefilled)
        summary = read(run_root / 'summary.json')
        self.assertTrue(summary['completed'])
        self.assertEqual(summary['reused_cached_games'], 2)
        self.assertEqual([r['classification'] for r in summary['runs']], ['normal', 'normal', 'game_time_limit'])
        self.assertIn('cached_from', summary['runs'][0])
        self.assertFalse((run_root / 'jobs/00-p').exists())
        self.assertTrue((run_root / 'jobs/01-p/result.json').exists())


class AdapterTests(unittest.TestCase):
    def test_stale_intents_are_rejected_not_fatal(self):
        from sc2_zvz.policy_bot import PolicyZerg
        bot = SimpleNamespace(rejection_reasons=Counter())
        bot._reject = lambda result, reason: PolicyZerg._reject(bot, result, reason)
        observation = {'map': {'width': 100, 'height': 100}}
        units = {11: object()}
        cases = [({'kind': 'move', 'unit_tag': 99, 'target': {'kind': 'point', 'x': 1, 'y': 1}},
                  'actor_not_in_current_own_observation'),
                 ({'kind': 'attack', 'unit_tag': 11, 'target': {'kind': 'unit', 'tag': 55}},
                  'target_not_own_or_strictly_visible'),
                 ({'kind': 'move', 'unit_tag': 11, 'target': {'kind': 'point', 'x': 500, 'y': 1}},
                  'target_outside_map'),
                 # EXTRACTOR (88) on a point made python-sc2 assert and voided the game.
                 ({'kind': 'build', 'unit_tag': 11, 'unit_type': 88, 'target': {'kind': 'point', 'x': 5, 'y': 5},
                   'placement': 'near'}, 'gas_structure_needs_geyser_unit_target')]
        for intent, reason in cases:
            source = {'intent_index': 0, 'node_id': 'n', 'function': 'f', 'intent': intent}
            result = asyncio.run(PolicyZerg._execute_intent(bot, source, observation, units, {11}))
            self.assertEqual((result['status'], result['reason']), ('rejected', reason))
        self.assertEqual(sum(bot.rejection_reasons.values()), 4)

    def test_expansions_sorted_from_own_start(self):
        from sc2.position import Point2
        from sc2_zvz.policy_bot import expansion_points
        points = expansion_points([Point2((90, 90)), Point2((12, 10)), Point2((40, 40))], Point2((10, 10)))
        self.assertEqual(points, [{'x': 12.0, 'y': 10.0}, {'x': 40.0, 'y': 40.0}, {'x': 90.0, 'y': 90.0}])

    def test_trace_keeps_observation_serialized_before_the_tick(self):
        from sc2_zvz.policy_bot import TraceWriter, _dumps
        with tempfile.TemporaryDirectory() as temp:
            writer = TraceWriter(Path(temp) / 't.jsonl.gz')
            observation = {'game_loop': 8, 'own_units': [{'tag': 1}]}
            observed = _dumps(observation)
            observation['policy_unit_index'] = {'1': observation['own_units'][0]}  # a leaf mutates the dict
            writer.emit_raw('policy_tick', {'tick': 0, 'policy_ms': 1.5}, observation=observed)
            writer.close()
            with gzip.open(Path(temp) / 't.jsonl.gz', 'rt', encoding='utf-8') as stream:
                record = json.loads(stream.readline())
        self.assertEqual(record, {'event': 'policy_tick', 'tick': 0, 'policy_ms': 1.5,
                                  'observation': {'game_loop': 8, 'own_units': [{'tag': 1}]}})

    def test_postmortem_metrics_include_tick_time_and_rejections(self):
        def tick(loop, ms, statuses):
            obs = {'game_loop': loop, 'game_seconds': loop / 22.4, 'minerals': 50, 'vespene': 0, 'supply_used': 12,
                   'supply_cap': 14, 'supply_left': 2, 'own_units': [{'tag': 1, 'unit_type': 86}], 'enemy_units': []}
            return json.dumps({'event': 'policy_tick', 'tick': loop, 'game_loop': loop, 'game_seconds': loop / 22.4,
                               'status': 'SUCCESS', 'policy_ms': ms, 'visited': [],
                               'intents': [{'status': s} for s in statuses], 'observation': obs})
        lines = [tick(0, 2.0, ['queued']), tick(8, 40.0, ['rejected', 'queued']), tick(16, 10.0, ['rejected'])]
        summary = _summarize_records(iter(lines), max_clips=8)
        self.assertEqual(summary['metrics']['rejected_intents'], 2)
        self.assertEqual(summary['metrics']['policy_tick_ms_max'], 40.0)
        self.assertEqual(summary['event_reason_counts']['intent_rejected'], 2)


if __name__ == '__main__':
    unittest.main()
