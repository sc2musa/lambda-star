"""protocol.evidence: a role sees either every game record or only results and lengths, offline only."""
import json
from pathlib import Path
import tempfile
import unittest

from agents.v3 import pipeline
from agents.v3.storage import inventory, read, write
from agents.v3.tests.fixtures import ModelFixture, source_input

MATCH = {'match_id': 'seed-1', 'version_id': 'zergling-rush', 'seed': 1, 'classification': 'normal',
         'engine_outcome_by_player': {'1': 'Defeat', '2': 'Victory'}, 'error': None,
         'replay_digest': 'LEAKED-GAME-RECORD digest', 'evidence_files': [{'path': 'evidence/seed-1/replay.jsonl'}],
         'diagnostics': {'metrics': {'peak_army': 'LEAKED-GAME-RECORD'}, 'last_observation': {'game_seconds': 480.5, 'minerals': 'LEAKED-GAME-RECORD'}}}
EVALUATION = {'decision': 'retain_parent', 'scores': [{'seed': 1, 'parent_score': 0.0, 'candidate_score': 0.0}],
              'prediction_results': [{'metric': 'peak_army', 'mean_candidate_minus_parent': 'LEAKED-GAME-RECORD'}]}


class EvidenceLevelTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.base = Path(self.temp.name)
        source = source_input(self.base / 'source')
        write(source / 'feedback.json', {'matches': [MATCH], 'index': 'evidence/index.json', 'digest': 'evidence/DIGEST.md',
                                         'metric_definitions': {'peak_army': 'x'}, 'evaluation': EVALUATION}, replace=True)
        write(source / 'previous_attempts.json', [{'candidate_id': 'zergling-rush-0', 'plan': {'hypothesis': 'kept'},
                                                   'evaluation': EVALUATION}], replace=True)
        for name in ('evidence/seed-1/replay.jsonl', 'evidence/seed-1/policy-player-1.jsonl.gz', 'evidence/DIGEST.md',
                     'evidence/index.json', 'read_trace.py', 'replay_report.py', 'state_growth.py'):
            (source / name).parent.mkdir(parents=True, exist_ok=True)
            (source / name).write_text('"LEAKED-GAME-RECORD"', encoding='utf-8')
        write(source / 'evidence/compared_plan.json', {'hypothesis': 'kept'})
        write(source / 'evidence/policies/zergling-rush-0/policy.py', {'kept': True})
        self.source = source

    def call(self, name, protocol):
        rd = pipeline.init_round(self.source, self.base / name, ablation='single_agent', protocol=protocol)
        seen = {}

        def transport(directory, meta, profile):
            seen.update(directory=directory, instructions=profile['developer_instructions'])
            return ModelFixture()(directory, meta, profile)
        pipeline.run_round(rd, transport=transport)
        return rd, seen['directory'] / 'input', seen['instructions']

    def test_outcomes_hide_every_game_record_but_keep_the_attempt_history(self):
        rd, inputs, instructions = self.call('outcomes', {'evidence': 'outcomes'})
        files = set(inventory(inputs))
        self.assertEqual({f for f in files if f.startswith('evidence/')},
                         {'evidence/compared_plan.json', 'evidence/policies/zergling-rush-0/policy.py'})
        self.assertFalse(files & {'read_trace.py', 'replay_report.py', 'state_growth.py'})
        for path in inputs.rglob('*.json'):
            self.assertNotIn('LEAKED-GAME-RECORD', path.read_text(encoding='utf-8'), path.name)
        match, = read(inputs / 'feedback.json')['matches']
        self.assertEqual((match['classification'], match['engine_outcome_by_player']['1'], match['game_seconds']),
                         ('normal', 'Defeat', 480.5))
        history, = read(inputs / 'previous_attempts.json')
        self.assertEqual(history['plan'], {'hypothesis': 'kept'})
        self.assertEqual(history['evaluation']['scores'], EVALUATION['scores'])
        self.assertIn('EVIDENCE FOR THIS ROUND: outcomes only', instructions)
        samples = [json.loads(line) for line in
                   (inputs / 'sample_observations.jsonl').read_text(encoding='utf-8').splitlines()]
        self.assertTrue(samples and all(s['schema'] == 'sc2-code-policy-observation-v1' for s in samples))
        # The round itself keeps the complete package for the evaluation and the audit.
        self.assertIn('evidence/seed-1/replay.jsonl', inventory(rd / 'shared_input'))

    def test_full_evidence_is_the_unchanged_default(self):
        _, default, text = self.call('default', None)
        _, full, _ = self.call('full', {'evidence': 'full'})
        self.assertNotIn('outcomes only', text)
        self.assertEqual(read(default / 'feedback.json'), read(self.source / 'feedback.json'))
        for inputs in (default, full):
            self.assertIn('evidence/seed-1/policy-player-1.jsonl.gz', inventory(inputs))
            self.assertNotIn('sample_observations.jsonl', inventory(inputs))

    def test_unknown_level_is_rejected(self):
        with self.assertRaisesRegex(ValueError, 'evidence'):
            pipeline.init_round(self.source, self.base / 'bad', protocol={'evidence': 'none'})


if __name__ == '__main__':
    unittest.main()
