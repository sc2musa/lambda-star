"""Dual-track (league) ablation arms: configurable self-play minimum, arm settings, league ledger import and the
access scan's cd tracking. Offline and synthetic only."""
from pathlib import Path
import shutil
import tempfile
import unittest

from agents.v3 import league, pipeline
from agents.v3.contracts import RUNTIME
from agents.v3.evaluation import evaluate_dual_track, selection_rule
from agents.v3.matches import run_league_round_robin
from agents.v3.storage import read, write
from agents.v3.tests.fixtures import ModelFixture, drive, source_input
from agents.v3.tests.test_league_selfplay import _computer_rows, _h2h_rows, _make_dual_track_batch


def _first_slot_wins(job):
    return {**job['row'], 'classification': 'normal', 'engine_outcome_by_player': {'1': 'Victory', '2': 'Defeat'}}


class SelfplayMinimumTests(unittest.TestCase):
    def test_rule_takes_an_even_minimum_for_dual_track_only(self):
        rule = selection_rule('dual_track', time_limit_tie=True, min_selfplay_games=8)
        self.assertEqual((rule['min_selfplay_games'], rule['time_limit_score']), (8, 0.5))
        for bad in (3, 0, 18):
            with self.subTest(bad=bad), self.assertRaisesRegex(ValueError, 'even number'):
                selection_rule('dual_track', min_selfplay_games=bad)
        with self.assertRaisesRegex(ValueError, 'dual_track selection only'):
            selection_rule('computer_only', min_selfplay_games=8)

    def test_two_selfplay_wins_do_not_promote_when_eight_games_are_required(self):
        comp = _computer_rows(['Victory'] * 4, ['Victory'] * 4)
        sp = _h2h_rows('selfplay', [('normal', 'Victory'), ('normal', 'Victory')])
        rule = selection_rule('dual_track', min_selfplay_games=8)
        result = evaluate_dual_track(comp, sp, [], 'parent', 'candidate', rule=rule)
        self.assertEqual((result['decision'], result['reason']), ('retain_parent', 'insufficient_selfplay_games'))
        self.assertEqual(evaluate_dual_track(comp, sp, [], 'parent', 'candidate')['decision'], 'select_candidate')
        with self.assertRaisesRegex(ValueError, 'Unknown frozen dual-track'):
            evaluate_dual_track(comp, sp, [], 'parent', 'candidate', rule={**rule, 'min_league_score_rate': 0.1})

    def test_minimum_is_frozen_and_inherited_by_the_next_round(self):
        with tempfile.TemporaryDirectory() as temporary:
            base = Path(temporary)
            lg_dir = league.init_league(base / 'league', RUNTIME / 'policies/zergling-rush',
                                        extra_policy_dirs=[RUNTIME / 'policies/larva-production'])
            rd = pipeline.init_round(source_input(base / 'input', candidate_id='two-hatchery-rush'),
                                     base / 'round-1', league_dir=lg_dir, min_selfplay_games=4)
            self.assertEqual(read(rd / 'ROUND.json')['selection_rule']['min_selfplay_games'], 4)
            drive(rd, ModelFixture())
            batch = _make_dual_track_batch(
                rd, base / 'matches', lg_dir, computer_outcomes=[('normal', 'Victory')] * 8,
                selfplay_outcomes=[('normal', {'1': 'Victory', '2': 'Defeat'}),
                                   ('normal', {'1': 'Defeat', '2': 'Victory'})])
            child = pipeline.after_matches(rd, batch, base / 'round-2', 'macro-upgrade')
            self.assertEqual(read(rd / 'SELECTION.json')['reason'], 'insufficient_selfplay_games')
            self.assertEqual(read(child / 'ROUND.json')['selection_rule']['min_selfplay_games'], 4)


class LeagueLedgerImportTests(unittest.TestCase):
    def test_round_robin_games_between_members_are_imported_once(self):
        with tempfile.TemporaryDirectory() as temporary:
            base = Path(temporary)
            policies = [RUNTIME / 'policies' / n for n in ('zergling-rush', 'larva-production', 'two-hatchery-rush')]
            source = league.init_league(base / 'source', policies[0], extra_policy_dirs=policies[1:])
            fake_map = base / 'AcropolisLE.SC2Map'
            fake_map.write_bytes(b'synthetic map')
            run_league_round_robin(source, map_path=fake_map, sc2path=base, output_dir=base / 'rr', seeds=[880001],
                                   workers=1, worker=_first_slot_wins)
            target = league.init_league(base / 'target', policies[0], extra_policy_dirs=policies[1:2])
            self.assertEqual(league.import_round_robins(target, [base / 'rr']), 2)
            self.assertEqual(league.import_round_robins(target, [base / 'rr']), 0)
            pool = league.verify_league(target)
            self.assertEqual({tuple(sorted(m['players'].values())) for m in pool['matches']},
                             {('larva-production', 'zergling-rush')})
            # A different policy under a member's name is refused.
            other = base / 'other-rush'
            shutil.copytree(RUNTIME / 'policies/larva-production', other)
            tree = read(other / 'root.json')
            tree['name'] = 'zergling-rush'
            write(other / 'root.json', tree, replace=True)
            impostor = league.init_league(base / 'impostor', other)
            with self.assertRaisesRegex(ValueError, 'not the league member'):
                league.import_round_robins(impostor, [base / 'rr'])


class IncrementalRoundRobinTests(unittest.TestCase):
    def test_added_members_play_only_the_pairs_that_involve_them(self):
        from collections import Counter
        with tempfile.TemporaryDirectory() as temporary:
            base = Path(temporary)
            policies = RUNTIME / 'policies'
            lg = league.init_league(base / 'league', policies / 'zergling-rush',
                                    extra_policy_dirs=[policies / 'larva-production'])
            fake_map = base / 'AcropolisLE.SC2Map'
            fake_map.write_bytes(b'synthetic map')
            common = dict(map_path=fake_map, sc2path=base, seeds=[880001], workers=1, worker=_first_slot_wins)
            run_league_round_robin(lg, output_dir=base / 'rr1', **common)
            added = league.add_members(lg, [policies / 'two-hatchery-rush', policies / 'hatchery-rebuild'])
            self.assertEqual(added, ['two-hatchery-rush', 'hatchery-rebuild'])
            self.assertEqual(league.add_members(lg, [policies / 'two-hatchery-rush']), [])
            result = run_league_round_robin(lg, output_dir=base / 'rr2', pairs_with=added, **common)
            self.assertTrue(result['completed'])
            plan = read(base / 'rr2/PLAN.json')
            self.assertEqual(len(plan['rows']), 10)
            self.assertEqual(plan['config']['pairs_with'], sorted(added))
            pairs = Counter(tuple(sorted(m['players'].values())) for m in league.verify_league(lg)['matches'])
            self.assertEqual(len(pairs), 6)
            self.assertEqual(set(pairs.values()), {2})
            with self.assertRaisesRegex(ValueError, 'pairs_with must list league members'):
                run_league_round_robin(lg, output_dir=base / 'rr3', pairs_with=['nobody'], **common)
            other = base / 'other'
            shutil.copytree(policies / 'larva-production', other)
            tree = read(other / 'root.json')
            tree['name'] = 'zergling-rush'
            write(other / 'root.json', tree, replace=True)
            with self.assertRaisesRegex(ValueError, 'different code'):
                league.add_members(lg, [other])


class LeagueArmSettingsTests(unittest.TestCase):
    def setUp(self):
        import run_ablation
        self.run_ablation = run_ablation
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.base = Path(temporary.name)
        self.saved = run_ablation.ABL
        self.addCleanup(setattr, run_ablation, 'ABL', self.saved)
        run_ablation.ABL = self.base / 'study'
        run_ablation.ABL.mkdir()
        fake_map = self.base / 'AcropolisLE.SC2Map'
        fake_map.write_bytes(b'synthetic map')
        self.cfg = {
            'start_policy': 'runtime/policies/zergling-rush', 'difficulty': 'Harder',
            'seeds': [700400001, 700400002], 'map_path': str(fake_map), 'sc2path': str(self.base),
            'game_version': '5.0.16', 'generations': 5, 'name_prefix': 'study5-',
            'round': {'model': 'gpt-6-astra', 'reasoning': 'high', 'timeout': 600, 'max_repairs': 2,
                      'max_call_retries': 2},
            'protocol': {'game_time_limit_seconds': 2400},
            'arms': {'single_agent': {},
                     'single_agent_league': {'ablation': 'single_agent', 'prefix': 'single-agent-league',
                                             'selection': 'dual_track'}},
            'league': {'seed_members': ['runtime/policies/larva-production'], 'ledger_from': [],
                       'selfplay_seeds': [700500001, 700500002, 700500003, 700500004],
                       'league_seeds': [700600001, 700600002], 'max_league_opponents': 2,
                       'min_selfplay_games': 8},
        }
        write(run_ablation.ABL / 'ABLATION.json', self.cfg)

    def test_arm_names_settings_and_games(self):
        r = self.run_ablation
        self.assertEqual(r.candidate_name('single_agent_league', 2), 'study5-single-agent-league-zerg-2')
        self.assertEqual(r.candidate_name('single_agent', 2), 'study5-single-agent-zerg-2')
        self.assertEqual(r.default_order(self.cfg), ['single_agent', 'single_agent_league'])
        r.ensure_league(self.cfg, 'single_agent_league')
        plain, dual = r.match_config(self.cfg, 'single_agent'), r.match_config(self.cfg, 'single_agent_league')
        self.assertEqual(plain['selfplay_seeds'], [])
        self.assertNotIn('league_dir', plain)
        self.assertEqual(dual['selfplay_seeds'], self.cfg['league']['selfplay_seeds'])
        self.assertEqual(dual['league_dir'], str((r.ABL / 'single_agent_league/league').resolve()))
        self.assertEqual({k: dual[k] for k in ('seeds', 'game_time_limit_seconds', 'opponent')},
                         {k: plain[k] for k in ('seeds', 'game_time_limit_seconds', 'opponent')})
        source = source_input(self.base / 'input', candidate_id='study5-single-agent-league-zerg-1')
        for arm, mode in (('single_agent_league', 'dual_track'), ('single_agent', 'computer_only')):
            rd = r.new_round(arm, self.cfg, source, self.base / f'round-{arm}')
            meta = read(rd / 'ROUND.json')
            self.assertEqual((meta['ablation'], meta['selection_mode']), ('single_agent', mode))
            if mode == 'dual_track':
                self.assertEqual(meta['league_dir'], dual['league_dir'])
                self.assertEqual(meta['selection_rule']['min_selfplay_games'], 8)
            else:
                self.assertIsNone(meta['league_dir'])
                self.assertNotIn('min_selfplay_games', meta['selection_rule'])

    def test_dual_track_arm_needs_league_settings(self):
        cfg = {**self.cfg, 'league': {}}
        (self.run_ablation.ABL / 'start-input').mkdir()
        write(self.run_ablation.ABL / 'start-input/feedback.json', {})
        with self.assertRaisesRegex(SystemExit, 'needs league'):
            self.run_ablation.require_arm('single_agent_league', cfg)
        self.run_ablation.require_arm('single_agent', cfg)


class ScanTests(unittest.TestCase):
    def test_cd_steps_decide_whether_a_relative_path_leaves_the_call(self):
        from run_ablation import parent_escapes
        root = r'C:\study\round-1\calls\001-solo_agent'
        commands = ['cd output/tmp_checks && python t.py && cd ../..',  # back to the call directory
                    'cat output/../TASK.md',
                    'cd output',
                    'cat ../input/plan.json',  # Claude Code kept the cd above
                    'cat ../../ROUND.json | head -50',  # from output/: the round directory
                    'ls ..',  # from output/: the call directory
                    'python -c "open(\'../../ROUND.json\')"',
                    'cd ~ && ls',
                    'for i in 1..10; do echo $i...; done']
        persistent = parent_escapes(commands, root, persistent=True)
        self.assertEqual(persistent, ['cat ../../ROUND.json | head -50', 'python -c "open(\'../../ROUND.json\')"',
                                      'cd ~ && ls'])
        # Codex starts every command in the call directory, so '../input' after 'cd output' leaves it.
        self.assertIn('cat ../input/plan.json', parent_escapes(commands, root, persistent=False))

    def test_git_bash_drive_paths_are_read_as_windows_paths(self):
        from run_ablation import drive_paths, parent_escapes
        self.assertEqual(drive_paths('cd "/f/code/x" && cat ../input/a; x=/d/data'),
                         'cd "f:/code/x" && cat ../input/a; x=d:/data')
        for text in ('s/a/b/', 'echo /tmp/x', 'https://a/b', 'output/policy.py', 'cat ../c/d'):
            self.assertEqual(drive_paths(text), text)
        root = r'F:\study\round-1\calls\001-solo_agent'
        inside = ['cd /f/study/round-1/calls/001-solo_agent/output && cat ../input/plan.json',
                  'cd "/f/study/round-1/calls/001-solo_agent/input/evidence" && ls']
        outside = ['cd /f/study/round-1 && ls', 'cd /c/Users && ls']
        self.assertEqual(parent_escapes(inside + outside, root, persistent=False), outside)

    def test_system_temp_is_flagged_but_call_tmp_folders_are_not(self):
        from run_ablation import SYSTEM_TEMP
        flagged = ['diff a b > /tmp/z4.diff', 'ls /tmp', 'echo $TMPDIR', 'cp x "$TEMP/y"', 'dir %TEMP%',
                   'Get-ChildItem $env:TEMP', 'f=$(mktemp)']
        clean = ['mkdir -p output/tmp/x', 'cp a ./tmp/b', 'ls tmp_checks', 'python output/tmp/run.py',
                 'cat C:/Users/u/AppData/Local/Temp/claude/x']
        self.assertEqual([c for c in flagged if not SYSTEM_TEMP.search(c)], [])
        self.assertEqual([c for c in clean if SYSTEM_TEMP.search(c)], [])


if __name__ == '__main__':
    unittest.main()
