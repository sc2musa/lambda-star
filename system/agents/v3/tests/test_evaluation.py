import json
from pathlib import Path
import tempfile
import unittest

from agents.v3 import pipeline
from agents.v3.contracts import bundle_identity
from agents.v3.evaluation import evaluate_comparison, validate_criteria
from agents.v3.feedback import summarize_trace
from agents.v3.storage import read, write
from agents.v3.tests.fixtures import ModelFixture, drive, make_batch, source_input


def rows(parent, candidate):
    return [{'version_id': version, 'seed': seed, 'classification': 'normal',
             'engine_outcome_by_player': {'1': outcome},
             'diagnostics': {'metrics': {'ready_zerglings_at_300': 4 if version == 'parent' else 12}}}
            for seed, pair in enumerate(zip(parent, candidate))
            for version, outcome in zip(('parent', 'candidate'), pair)]


class OutcomeSelectionTests(unittest.TestCase):
    def evaluate(self, parent, candidate, **kwargs):
        return evaluate_comparison(rows(parent, candidate), 'parent', 'candidate', **kwargs)

    def test_two_improved_pairs_without_regression_select_candidate(self):
        result = self.evaluate(['Defeat']*4, ['Victory', 'Victory', 'Defeat', 'Defeat'])
        self.assertEqual(result['selected_parent_id'], 'candidate')
        self.assertEqual(result['improved_pairs'], 2)

    def test_tied_losses_keep_parent_even_when_production_metric_improves(self):
        criteria = [{'metric': 'ready_zerglings_at_300', 'direction': 'increase', 'min_delta': 6}]
        result = self.evaluate(['Defeat']*4, ['Defeat']*4, criteria=criteria)
        self.assertEqual(result['selected_parent_id'], 'parent')
        self.assertEqual(result['prediction_results'][0]['status'], 'met')

    def test_any_paired_regression_keeps_parent_despite_higher_mean_score(self):
        result = self.evaluate(['Victory', 'Defeat', 'Defeat', 'Defeat'], ['Defeat', 'Victory', 'Victory', 'Victory'])
        self.assertEqual(result['reason'], 'paired_regression')

    def test_small_sample_and_one_improved_pair_do_not_select(self):
        self.assertEqual(self.evaluate(['Defeat']*2, ['Victory']*2)['reason'], 'insufficient_pairs')
        self.assertEqual(self.evaluate(['Defeat']*4, ['Victory', 'Defeat', 'Defeat', 'Defeat'])['selected_parent_id'], 'parent')

    def test_failed_and_censored_games_cannot_score_or_select(self):
        for status in ('invalid', 'not_started', 'game_time_limit'):
            batch = rows(['Defeat']*4, ['Victory']*4)
            batch[-1].update(classification=status, engine_outcome_by_player=None)
            result = evaluate_comparison(batch, 'parent', 'candidate')
            self.assertEqual(result['selected_parent_id'], 'parent')
            self.assertEqual(result['unscored_seeds'], [3])

    def test_duplicate_or_unpaired_seeds_are_rejected(self):
        batch = rows(['Defeat']*4, ['Victory']*4)
        for invalid in (batch[:-1], batch + [batch[0]]):
            with self.assertRaises(ValueError):
                evaluate_comparison(invalid, 'parent', 'candidate')

    def test_missing_metrics_are_not_zero_and_decrease_has_correct_sign(self):
        batch = rows(['Defeat']*4, ['Victory']*4)
        criteria = [{'metric': 'ready_zerglings_at_300', 'direction': 'decrease', 'min_delta': 1}]
        result = evaluate_comparison(batch, 'parent', 'candidate', criteria=criteria)
        self.assertEqual(result['prediction_results'][0]['status'], 'not_met')
        batch[-1]['diagnostics']['metrics'] = {}
        result = evaluate_comparison(batch, 'parent', 'candidate', criteria=criteria)
        self.assertEqual(result['prediction_results'][0]['status'], 'insufficient_evidence')

    def test_invalid_metrics_and_nonpositive_thresholds_are_rejected(self):
        for metric, delta in (('made_up', 1), ('ready_zerglings_at_300', 0), ('ready_zerglings_at_300', float('nan'))):
            with self.assertRaises(ValueError):
                validate_criteria([{'metric': metric, 'direction': 'increase', 'min_delta': delta}])

    def test_macro_criteria_are_not_restricted_to_zergling_production(self):
        for metric in ('ready_drones', 'ready_townhalls', 'ready_extractors', 'vespene', 'completed_upgrades'):
            validate_criteria([{'metric': metric + '_at_600', 'direction': 'increase', 'min_delta': 1}])


class SelectionIntegrationTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.base = Path(temp.name)

    def test_next_round_uses_selected_bytes_and_keeps_rejected_candidate_evidence(self):
        for improved in (False, True):
            area = self.base / str(improved)
            area.mkdir()
            rd = pipeline.init_round(source_input(area / 'input'), area / 'round')
            drive(rd, ModelFixture())
            outcomes = ['Defeat', 'Victory' if improved else 'Defeat'] * 4
            batch = make_batch(rd, area / 'matches', seeds=(10, 20, 30, 40), outcomes=outcomes)
            child = pipeline.after_matches(rd, batch, area / 'next', 'macro-production')
            selection = read(rd / 'SELECTION.json')
            expected = rd / ('admitted' if improved else 'shared_input/parent')
            self.assertEqual(bundle_identity(child / 'shared_input/parent'), bundle_identity(expected))
            feedback = read(child / 'shared_input/feedback.json')
            self.assertEqual(feedback['evaluation'], selection)
            for version, binding in feedback['compared_policies'].items():
                self.assertEqual(bundle_identity(child / 'shared_input' / binding['path']), binding['identity'])
            history = read(child / 'shared_input/previous_attempts.json')[-1]
            self.assertEqual(history['evaluation'], selection)
            self.assertIn('success_criteria', history['plan'])
            self.assertEqual(read(child / 'shared_input/request.json')['parent_id'], selection['selected_parent_id'])

    def test_planner_cannot_skip_priority_ranking_or_measurable_criteria(self):
        for field in ('priorities', 'success_criteria'):
            def customize(role, task, directory, fixture):
                plan = read(directory / 'output/plan.json')
                plan.pop(field)
                write(directory / 'output/plan.json', plan, replace=True)
            rd = pipeline.init_round(source_input(self.base / ('input-' + field)), self.base / field)
            result = pipeline.run_round(rd, transport=ModelFixture(customize=customize))
            self.assertEqual(result['status'], 'CALL_FAILED')

    def test_trace_metrics_count_completed_tags_and_elapsed_time_without_filling_missing_windows(self):
        records = []
        for t, larvae, supply, lings in ((0, False, 0, [10]), (10, True, 2, [10, 11]), (300, True, 2, [11])):
            units = [{'tag': 1, 'unit_type': 86}, {'tag': 2, 'unit_type': 89}]
            units += [{'tag': tag, 'unit_type': 105} for tag in lings]
            if larvae:
                units.append({'tag': 3, 'unit_type': 151})
            units.append({'tag': 0, 'unit_type': 105, 'build_progress': 0})
            obs = {'game_loop': t*224, 'game_seconds': t, 'minerals': 200, 'vespene': 0,
                   'supply_used': 12, 'supply_cap': 12+supply, 'supply_left': supply, 'own_units': units, 'enemy_units': []}
            records.append({'event': 'policy_tick', 'game_loop': obs['game_loop'], 'observation': obs, 'visited': [], 'intents': []})
        path = self.base / 'trace.jsonl'
        path.write_text(''.join(json.dumps(r)+'\n' for r in records), encoding='utf-8')
        metrics = summarize_trace(path)['metrics']
        self.assertEqual(metrics['zerglings_seen_at_300'], 2)
        self.assertEqual(metrics['ready_zerglings_at_300'], 1)
        self.assertEqual(metrics['larva_starved_seconds_at_300'], 10)
        self.assertEqual(metrics['supply_blocked_seconds_at_300'], 10)
        self.assertNotIn('minerals_at_600', metrics)
        self.assertNotIn('completed_upgrades_at_300', metrics)

    def test_macro_metrics_count_completed_units_and_follow_townhall_morphs(self):
        records = []
        for second, townhall in ((0, 86), (300, 100), (600, 101)):
            units = [{'tag': 1, 'unit_type': townhall}, {'tag': 2, 'unit_type': 89},
                     {'tag': 3, 'unit_type': 104}, {'tag': 4, 'unit_type': 116},
                     {'tag': 5, 'unit_type': 88},
                     {'tag': 6, 'unit_type': 86, 'build_progress': .5},
                     {'tag': 7, 'unit_type': 88, 'build_progress': .5},
                     {'tag': 0, 'unit_type': 86, 'build_progress': 1}]
            obs = {'game_loop': second*224, 'game_seconds': second, 'minerals': 200, 'vespene': 175,
                   'supply_used': 12, 'supply_cap': 20, 'supply_left': 8,
                   'upgrades': [14] if second < 600 else [14, 15], 'own_units': units, 'enemy_units': []}
            records.append({'event': 'policy_tick', 'game_loop': obs['game_loop'], 'observation': obs, 'visited': [], 'intents': []})
        path = self.base / 'macro-trace.jsonl'
        path.write_text(''.join(json.dumps(r)+'\n' for r in records), encoding='utf-8')
        metrics = summarize_trace(path)['metrics']
        self.assertEqual(metrics['ready_drones_at_300'], 2)
        self.assertEqual(metrics['ready_townhalls_at_600'], 1)
        self.assertEqual(metrics['ready_extractors_at_600'], 1)
        self.assertEqual(metrics['vespene_at_300'], 175)
        self.assertEqual(metrics['completed_upgrades_at_300'], 1)
        self.assertEqual(metrics['completed_upgrades_at_600'], 2)
        self.assertEqual(metrics['larva_starved_seconds_at_600'], 600)


if __name__ == '__main__':
    unittest.main()
