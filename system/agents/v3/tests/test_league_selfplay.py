"""Tests for hardened self-play lockstep, dual-track evaluation, and dynamic historical league."""
import gzip
import json
from pathlib import Path
from types import SimpleNamespace
import tempfile
import unittest

from agents.v3 import league, pipeline
from agents.v3.contracts import RUNTIME, bundle_identity
from agents.v3.evaluation import DUAL_TRACK_SELECTION_RULE, evaluate_dual_track
from agents.v3.matches import league_rows, run_league_round_robin, selfplay_rows, validate_config
from agents.v3.storage import read, sha, write
from agents.v3.tests.fixtures import ModelFixture, drive, source_input
from sc2_zvz.engine import MidGameDesync, StartDesync, guard_start_sync


def _run_pure_coro(coro):
    """Drive an I/O-free coroutine synchronously without opening an OS event-loop socketpair."""
    try:
        coro.send(None)
    except StopIteration as stop:
        return stop.value
    finally:
        coro.close()
    raise AssertionError('Expected pure coroutine to complete synchronously')


def _computer_rows(parent_outcomes, candidate_outcomes):
    return [
        {'version_id': version, 'seed': seed, 'classification': 'normal',
         'engine_outcome_by_player': {'1': outcome},
         'diagnostics': {'metrics': {'ready_zerglings_at_300': 10}}}
        for seed, pair in enumerate(zip(parent_outcomes, candidate_outcomes))
        for version, outcome in zip(('parent', 'candidate'), pair)
    ]


def _h2h_rows(kind, pairs, candidate='candidate', opponent='parent'):
    """pairs is a list of (classification, candidate_outcome) tuples alternating slots 1 and 2."""
    rows = []
    for idx, (cls, cand_outcome) in enumerate(pairs):
        slot = '1' if idx % 2 == 0 else '2'
        other = '2' if slot == '1' else '1'
        players = {slot: candidate, other: opponent}
        if cls in ('normal', 'late_terminal') and cand_outcome in ('Victory', 'Defeat', 'Tie'):
            opp_outcome = {'Victory': 'Defeat', 'Defeat': 'Victory', 'Tie': 'Tie'}[cand_outcome]
            outcome = {slot: cand_outcome, other: opp_outcome}
        else:
            outcome = None
        row = {
            'match_id': f'{kind}-{idx:02d}-p{slot}',
            'kind': kind,
            'version_id': candidate,
            'seed': 700000 + idx // 2,
            'players': players,
            'candidate_slot': slot,
            'classification': cls,
            'engine_outcome_by_player': outcome,
        }
        if kind == 'league':
            row['opponent_id'] = opponent
        rows.append(row)
    return rows


def _make_dual_track_batch(rd, root, league_dir, *, computer_outcomes, selfplay_outcomes, league_outcomes=()):
    root.mkdir()
    admission = read(rd / 'ADMISSION.json')
    parent = read(rd / 'shared_input/parent/root.json')['name']
    candidate = admission['candidate_id']
    identities = {
        parent: bundle_identity(rd / 'shared_input/parent'),
        candidate: admission['identity'],
    }
    seeds = (101, 102, 103, 104)
    rows = [{'match_id': f'c{i:02d}-{v}', 'version_id': v, 'seed': seed}
            for i, seed in enumerate(seeds) for v in (parent, candidate)]
    sp_rows = selfplay_rows([201], candidate, parent)
    rows += sp_rows
    lg_rows = []
    if league_outcomes:
        pool = league.verify_league(league_dir)
        opps = league.select_opponents(league_dir, exclude=(parent, candidate), max_opponents=1)
        for opp in opps:
            identities[opp] = pool['members'][opp]['identity']
        lg_rows = league_rows([301], candidate, opps)
        rows += lg_rows

    write(root / 'PLAN.json', {'schema': 'named-agent-match-plan-v3', 'rows': rows,
                              'identities': identities, 'synthetic_only': True})
    results = []
    comp_count = len(seeds) * 2
    sp_end = comp_count + len(sp_rows)
    for idx, row in enumerate(rows):
        h2h = idx >= comp_count
        folder = root / 'matches' / row['match_id']
        folder.mkdir(parents=True)
        trace = []
        for tick, loop in enumerate((0, 784, 2688, 6944)):
            obs = {'game_loop': loop, 'game_seconds': loop / 22.4, 'minerals': 200, 'vespene': 50,
                   'supply_used': 12, 'supply_cap': 20, 'supply_left': 8,
                   'own_units': [{'tag': 11, 'unit_type': 86, 'build_progress': 1}], 'enemy_units': []}
            trace.append({'event': 'policy_tick', 'tick': tick, 'game_loop': loop, 'game_seconds': loop / 22.4,
                          'status': 'SUCCESS', 'visited': [['macro', 'SUCCESS']], 'intents': [], 'observation': obs})
            trace.append({'event': 'policy_state', 'tick': tick, 'game_loop': loop, 'game_seconds': loop / 22.4,
                          'final': tick == 3, 'state': {'tick': tick}})
        players = row['players'] if h2h else {'1': row['version_id']}
        for slot in players:
            with gzip.open(folder / f'policy-player-{slot}.jsonl.gz', 'wt', encoding='utf-8') as stream:
                stream.write(''.join(json.dumps(r) + '\n' for r in trace))
        write(folder / 'manifest.json', {'controllers': {slot: identities[v] for slot, v in players.items()},
                                         'config': {'seed': row['seed']}})
        write(folder / 'supervisor.json', {'synthetic_only': True, 'worker_pid': 123})
        if idx < comp_count:
            cls, label = computer_outcomes[idx]
            outcome = ({'1': label, '2': {'Victory': 'Defeat', 'Defeat': 'Victory', 'Tie': 'Tie'}[label]}
                       if cls == 'normal' else None)
        elif idx < sp_end:
            cls, outcome = selfplay_outcomes[idx - comp_count]
        else:
            cls, outcome = league_outcomes[idx - sp_end]
        results.append({**row, 'classification': cls, 'engine_outcome_by_player': outcome, 'synthetic_only': True})
    write(root / 'summary.json', {'schema': 'named-agent-matches-v3', 'phase': 'comparison', 'completed': True,
                                 'plan_sha256': sha(root / 'PLAN.json'), 'runs': results, 'synthetic_only': True})
    return root


def _rr_synthetic_worker(job):
    row = job['row']
    p1 = row['players']['1']
    p2 = row['players']['2']
    # Deterministic strength order by version_id for Elo sanity check.
    win_p1 = p1 > p2
    outcome = {'1': 'Victory', '2': 'Defeat'} if win_p1 else {'1': 'Defeat', '2': 'Victory'}
    return {**row, 'classification': 'normal', 'engine_outcome_by_player': outcome, 'synthetic_only': True}


class LockstepGuardTests(unittest.TestCase):
    def _bot(self, slot, loop_by_iter):
        bot = SimpleNamespace(slot=slot, state=SimpleNamespace(game_loop=0), calls=[])

        async def on_step(iteration):
            bot.calls.append(iteration)

        bot.on_step = on_step
        bot._loops = loop_by_iter
        return bot

    def test_start_desync_raises_and_records_manifest(self):
        manifest = {}
        b1 = self._bot(1, {0: 0, 1: 11})
        b2 = self._bot(2, {0: 0, 1: 9})
        guard_start_sync([b1, b2], manifest, checkpoint_interval=25)

        async def run():
            for it in (0, 1):
                b1.state.game_loop = b1._loops[it]
                b2.state.game_loop = b2._loops[it]
                await b1.on_step(it)
                await b2.on_step(it)

        with self.assertRaises(StartDesync):
            _run_pure_coro(run())
        self.assertEqual(manifest['start_desync'], {'1': 11, '2': 9})

    def test_midgame_desync_raises_at_checkpoint_and_records_manifest(self):
        manifest = {}
        b1 = self._bot(1, {0: 0, 1: 8, 25: 200})
        b2 = self._bot(2, {0: 0, 1: 8, 25: 208})
        guard_start_sync([b1, b2], manifest, checkpoint_interval=25)

        async def run():
            for it in (0, 1, 25):
                b1.state.game_loop = b1._loops[it]
                b2.state.game_loop = b2._loops[it]
                await b1.on_step(it)
                await b2.on_step(it)

        with self.assertRaises(MidGameDesync):
            _run_pure_coro(run())
        self.assertEqual(manifest['midgame_desync'], {'iteration': 25, 'game_loops': {'1': 200, '2': 208}})
        self.assertNotIn('start_desync', manifest)

    def test_synchronized_selfplay_passes_checkpoints(self):
        manifest = {}
        b1 = self._bot(1, {0: 0, 1: 8, 25: 200, 50: 400})
        b2 = self._bot(2, {0: 0, 1: 8, 25: 200, 50: 400})
        guard_start_sync([b1, b2], manifest, checkpoint_interval=25)

        async def run():
            for it in (0, 1, 25, 50):
                b1.state.game_loop = b1._loops[it]
                b2.state.game_loop = b2._loops[it]
                await b1.on_step(it)
                await b2.on_step(it)

        _run_pure_coro(run())
        self.assertEqual(manifest, {})
        self.assertEqual(b1.calls, [0, 1, 25, 50])
        self.assertEqual(b2.calls, [0, 1, 25, 50])


class DualTrackEvaluationTests(unittest.TestCase):
    def test_breaks_computer_ceiling_deadlock_via_selfplay_and_league(self):
        comp = _computer_rows(['Victory'] * 4, ['Victory'] * 4)
        sp = _h2h_rows('selfplay', [('normal', 'Victory'), ('normal', 'Victory')])
        lg = _h2h_rows('league', [('normal', 'Victory'), ('normal', 'Defeat')], opponent='old-seed')
        result = evaluate_dual_track(comp, sp, lg, 'parent', 'candidate')
        self.assertEqual(result['decision'], 'select_candidate')
        self.assertEqual(result['selected_parent_id'], 'candidate')
        self.assertEqual(result['reason'], 'dual_track_selfplay_and_league_promoted')
        self.assertTrue(result['computer_gate_passed'])
        self.assertTrue(result['pool_admitted'])

    def test_pool_admission_decoupled_from_champion_promotion(self):
        comp = _computer_rows(['Victory'] * 4, ['Victory'] * 4)
        sp = _h2h_rows('selfplay', [('normal', 'Victory'), ('normal', 'Defeat')])  # 1-1 split
        lg = _h2h_rows('league', [('normal', 'Victory'), ('normal', 'Victory')], opponent='old-seed')
        result = evaluate_dual_track(comp, sp, lg, 'parent', 'candidate')
        self.assertEqual(result['decision'], 'retain_parent')
        self.assertEqual(result['reason'], 'selfplay_not_improved')
        self.assertTrue(result['pool_admitted'])
        self.assertEqual(result['pool_admission_reason'], 'qualified_diverse_challenger')

    def test_computer_regression_blocks_both_promotion_and_pool(self):
        comp = _computer_rows(['Victory'] * 4, ['Victory', 'Victory', 'Victory', 'Defeat'])
        sp = _h2h_rows('selfplay', [('normal', 'Victory'), ('normal', 'Victory')])
        result = evaluate_dual_track(comp, sp, [], 'parent', 'candidate')
        self.assertEqual(result['decision'], 'retain_parent')
        self.assertEqual(result['reason'], 'computer_regression')
        self.assertFalse(result['pool_admitted'])

    def test_censored_selfplay_or_league_blocks_promotion_and_pool(self):
        comp = _computer_rows(['Victory'] * 4, ['Victory'] * 4)
        sp = _h2h_rows('selfplay', [('normal', 'Victory'), ('game_time_limit', None)])
        result = evaluate_dual_track(comp, sp, [], 'parent', 'candidate')
        self.assertEqual(result['decision'], 'retain_parent')
        self.assertEqual(result['reason'], 'selfplay_incomplete_or_censored')
        self.assertFalse(result['pool_admitted'])

    def test_league_forgetting_blocks_promotion_even_if_beating_parent(self):
        comp = _computer_rows(['Victory'] * 4, ['Victory'] * 4)
        sp = _h2h_rows('selfplay', [('normal', 'Victory'), ('normal', 'Victory')])
        lg = _h2h_rows('league', [('normal', 'Defeat'), ('normal', 'Defeat')], opponent='old-seed')
        result = evaluate_dual_track(comp, sp, lg, 'parent', 'candidate')
        self.assertEqual(result['decision'], 'retain_parent')
        self.assertEqual(result['reason'], 'league_gate_failed')
        self.assertTrue(result['pool_admitted'])  # still won against parent without computer regression


class LeaguePoolAndPipelineTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.base = Path(temp.name).resolve()

    def test_league_init_verify_tamper_detection_and_opponent_selection(self):
        lg_dir = league.init_league(
            self.base / 'league',
            RUNTIME / 'policies/zergling-rush',
            extra_policy_dirs=[RUNTIME / 'policies/larva-production', RUNTIME / 'policies/two-hatchery-rush'],
        )
        pool = league.verify_league(lg_dir)
        self.assertEqual(pool['champion_id'], 'zergling-rush')
        self.assertEqual(set(pool['members']), {'zergling-rush', 'larva-production', 'two-hatchery-rush'})
        opps = league.select_opponents(lg_dir, exclude=('zergling-rush', 'new-cand'), max_opponents=2)
        self.assertEqual(set(opps), {'larva-production', 'two-hatchery-rush'})

        # Validate match config accepts league_dir + league_seeds + up to 8 workers.
        fake_map = self.base / 'AcropolisLE.SC2Map'
        fake_map.write_bytes(b'synthetic map')
        cfg = validate_config({
            'map_path': str(fake_map), 'sc2path': str(self.base), 'seeds': [1, 2, 3, 4],
            'selfplay_seeds': [11], 'league_dir': str(lg_dir), 'league_seeds': [21], 'workers': 8,
        })
        self.assertEqual(cfg['workers'], 8)
        self.assertEqual(cfg['league_seeds'], [21])

        # Tampering a frozen member policy must be rejected.
        (lg_dir / 'policies/zergling-rush/policy.py').write_text('# tampered\n', encoding='utf-8')
        with self.assertRaisesRegex(ValueError, 'changed after freeze'):
            league.verify_league(lg_dir)

    def test_dual_track_end_to_end_promotes_champion_updates_league_and_elo(self):
        lg_dir = league.init_league(
            self.base / 'league',
            RUNTIME / 'policies/zergling-rush',
            extra_policy_dirs=[RUNTIME / 'policies/larva-production'],
        )
        rd = pipeline.init_round(
            source_input(self.base / 'input', candidate_id='two-hatchery-rush'),
            self.base / 'round-1',
            league_dir=lg_dir,
        )
        meta = read(rd / 'ROUND.json')
        self.assertEqual(meta['selection_mode'], 'dual_track')
        self.assertEqual(meta['selection_rule'], DUAL_TRACK_SELECTION_RULE)
        drive(rd, ModelFixture())

        # Computer 4/4 tie (ceiling), self-play 2-0 candidate win, league 2-0 candidate win.
        batch = _make_dual_track_batch(
            rd, self.base / 'matches', lg_dir,
            computer_outcomes=[('normal', 'Victory')] * 8,
            selfplay_outcomes=[('normal', {'1': 'Victory', '2': 'Defeat'}),
                               ('normal', {'1': 'Defeat', '2': 'Victory'})],
            league_outcomes=[('normal', {'1': 'Victory', '2': 'Defeat'}),
                             ('normal', {'1': 'Defeat', '2': 'Victory'})],
        )
        child = pipeline.after_matches(rd, batch, self.base / 'round-2', 'macro-upgrade')
        selection = read(rd / 'SELECTION.json')
        self.assertEqual(selection['decision'], 'select_candidate')
        self.assertEqual(selection['selected_parent_id'], 'two-hatchery-rush')
        self.assertTrue(selection['pool_admitted'])
        self.assertEqual(bundle_identity(child / 'shared_input/parent'), bundle_identity(rd / 'admitted'))

        # Verify pool updated with new champion, Elo ratings, and league context forwarded to round 2.
        pool = league.verify_league(lg_dir)
        self.assertEqual(pool['champion_id'], 'two-hatchery-rush')
        self.assertIn('two-hatchery-rush', pool['members'])
        elo = read(lg_dir / 'ELO_MATRIX.json')
        self.assertGreater(elo['ratings']['two-hatchery-rush'], elo['ratings']['zergling-rush'])
        self.assertEqual(elo['match_count'], 4)

        child_meta = read(child / 'ROUND.json')
        self.assertEqual(child_meta['selection_mode'], 'dual_track')
        self.assertEqual(child_meta['league_dir'], str(lg_dir))
        feedback = read(child / 'shared_input/feedback.json')
        self.assertEqual(feedback['league']['wins'], 2)
        self.assertEqual(feedback['selfplay']['wins'], 2)

    def test_league_round_robin_updates_elo_and_matrix(self):
        lg_dir = league.init_league(
            self.base / 'league',
            RUNTIME / 'policies/zergling-rush',
            extra_policy_dirs=[RUNTIME / 'policies/larva-production', RUNTIME / 'policies/two-hatchery-rush'],
        )
        fake_map = self.base / 'AcropolisLE.SC2Map'
        fake_map.write_bytes(b'synthetic map')
        res = run_league_round_robin(
            lg_dir, map_path=fake_map, sc2path=self.base, output_dir=self.base / 'rr-out',
            seeds=[880001], workers=2, worker=_rr_synthetic_worker,
        )
        self.assertTrue(res['completed'])
        elo = read(lg_dir / 'ELO_MATRIX.json')
        # 3 policies => 3 pairs * 2 swapped slots = 6 matches
        self.assertEqual(elo['match_count'], 6)
        self.assertEqual(elo['leaderboard'][0]['version_id'], 'zergling-rush')
        self.assertEqual(elo['matrix']['zergling-rush']['larva-production']['score_rate'], 1.0)


if __name__ == '__main__':
    unittest.main()
