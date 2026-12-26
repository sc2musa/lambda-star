import argparse
import json
from pathlib import Path

from .pipeline import after_matches, init_round, record_access, revalidate_review, run_workflow, verify_round
from .storage import read


def main():
    parser = argparse.ArgumentParser(description='Three-agent repair and post-match workflow v3')
    commands = parser.add_subparsers(dest='command', required=True)
    init = commands.add_parser('init')
    init.add_argument('--source-input', type=Path, required=True)
    init.add_argument('--round-dir', type=Path, required=True)
    init.add_argument('--max-repairs', type=int, default=2)
    init.add_argument('--cli-command', type=json.loads, help='JSON argv, e.g. ["codex"] or ["node", ".../codex.js"]')
    init.add_argument('--model', default='gpt-6-astra')
    init.add_argument('--reasoning', default='high')
    init.add_argument('--backend', choices=('codex', 'claude'), default='codex',
                      help='Agent CLI: Codex exec or Claude Code (claude -p); frozen in ROUND.json')
    init.add_argument('--timeout', type=int, default=1200)
    init.add_argument('--match-config', type=Path)
    init.add_argument('--next-round-dir', type=Path)
    init.add_argument('--next-candidate-id')
    init.add_argument('--league-dir', type=Path, help='Versioned dynamic historical league directory (POOL.json)')
    init.add_argument('--selection-mode', choices=('computer_only', 'dual_track'), default=None,
                      help='Parent selection rule (defaults to dual_track when --league-dir is set, else computer_only)')
    init.add_argument('--time-limit-tie', action='store_true',
                      help='Pre-register scoring games that reach the game-time limit as ties (0.5) instead of '
                           'leaving their seed unscored; frozen in ROUND.json and inherited by follow-up rounds')
    init.add_argument('--min-selfplay-games', type=int, default=None,
                      help='dual_track only: self-play games the candidate must play against its parent before '
                           'self-play can promote it (even, 2..16; default 2); frozen in ROUND.json')
    init.add_argument('--ablation', choices=('full', 'no_postmortem', 'no_critic', 'single_agent'), default=None,
                      help='Workflow ablation arm, frozen in ROUND.json and inherited by follow-up rounds')
    for command in ('run', 'status'):
        sub = commands.add_parser(command)
        sub.add_argument('--round-dir', type=Path, required=True)
    league_init = commands.add_parser('league-init', help='Initialize a fresh dynamic historical league pool')
    league_init.add_argument('--league-dir', type=Path, required=True)
    league_init.add_argument('--seed-policy', type=Path, required=True)
    league_init.add_argument('--extra-policy', type=Path, action='append', default=[])
    league_status = commands.add_parser('league-status', help='Verify and show league leaderboard and Elo matrix')
    league_status.add_argument('--league-dir', type=Path, required=True)
    league_rr = commands.add_parser('league-round-robin', help='Run swapped-slot Round-Robin matches across the league pool')
    league_rr.add_argument('--league-dir', type=Path, required=True)
    league_rr.add_argument('--map', type=Path, required=True)
    league_rr.add_argument('--sc2path', type=Path, required=True)
    league_rr.add_argument('--output-dir', type=Path, required=True)
    league_rr.add_argument('--seeds', type=int, nargs='+', required=True)
    league_rr.add_argument('--game-version', default=None)
    league_rr.add_argument('--workers', type=int, default=2)
    league_rr.add_argument('--wall-timeout', type=int, default=3600)
    league_rr.add_argument('--game-time-limit', type=int, default=1200)
    audit = commands.add_parser('review-access')
    audit.add_argument('--round-dir', type=Path, required=True)
    audit.add_argument('--call-id', required=True)
    audit.add_argument('--decision', choices=('allow', 'deny'), required=True)
    audit.add_argument('--notes', required=True)
    revalidate = commands.add_parser('revalidate-review')
    revalidate.add_argument('--round-dir', type=Path, required=True)
    revalidate.add_argument('--notes', required=True)
    for command in ('after-matches', 'after-validation'):
        after = commands.add_parser(command)
        after.add_argument('--round-dir', type=Path, required=True)
        after.add_argument('--run-dir', type=Path, required=True)
        after.add_argument('--next-round-dir', type=Path, required=True)
        after.add_argument('--candidate-id', required=True)
        if command == 'after-validation':
            after.add_argument('--focus', help='Additional observations or hypotheses for all subsequent roles to verify')
    for command in ('matches', 'validation'):
        matches = commands.add_parser(command)
        matches.add_argument('--round-dir', type=Path, required=True)
        matches.add_argument('--config', type=Path, required=True)
    args = parser.parse_args()
    if args.command == 'init':
        if bool(args.next_round_dir) != bool(args.next_candidate_id):
            parser.error('--next-round-dir and --next-candidate-id must be supplied together')
        followup = ({'round_dir': str(args.next_round_dir), 'candidate_id': args.next_candidate_id}
                    if args.next_round_dir else None)
        result = str(init_round(args.source_input, args.round_dir, max_repairs=args.max_repairs,
            cli_command=args.cli_command, model=args.model, reasoning=args.reasoning, timeout=args.timeout,
            match_config=read(args.match_config) if args.match_config else None, followup=followup,
            league_dir=args.league_dir, selection_mode=args.selection_mode, time_limit_tie=args.time_limit_tie,
            ablation=args.ablation, backend=args.backend, min_selfplay_games=args.min_selfplay_games))
    elif args.command == 'league-init':
        from .league import init_league, league_summary
        league_path = init_league(args.league_dir, args.seed_policy, extra_policy_dirs=args.extra_policy)
        result = league_summary(league_path)
    elif args.command == 'league-status':
        from .league import league_summary, verify_league
        verify_league(args.league_dir)
        result = {**league_summary(args.league_dir), 'elo_matrix': read(Path(args.league_dir) / 'ELO_MATRIX.json')}
    elif args.command == 'league-round-robin':
        from .matches import run_league_round_robin
        result = run_league_round_robin(
            args.league_dir, map_path=args.map, sc2path=args.sc2path, output_dir=args.output_dir,
            seeds=args.seeds, game_version=args.game_version, workers=args.workers,
            wall_timeout_seconds=args.wall_timeout, game_time_limit_seconds=args.game_time_limit,
        )
    elif args.command == 'run':
        result = run_workflow(args.round_dir)
    elif args.command == 'status':
        verify_round(args.round_dir.resolve())
        result = read(args.round_dir / 'STATE.json')
    elif args.command == 'review-access':
        record_access(args.round_dir, args.call_id, args.decision, args.notes)
        result = {'recorded': args.call_id, 'decision': args.decision, 'next': 'run --round-dir ...'}
    elif args.command == 'revalidate-review':
        result = revalidate_review(args.round_dir, args.notes)
    elif args.command == 'matches':
        from .matches import run_matches, validate_config
        result = str(run_matches(args.round_dir, validate_config(read(args.config))))
    elif args.command == 'validation':
        from .validation import run_validation
        result = str(run_validation(args.round_dir, read(args.config)))
    elif args.command == 'after-validation':
        from .validation import after_validation
        result = run_workflow(after_validation(args.round_dir, args.run_dir, args.next_round_dir, args.candidate_id,
                                               focus=args.focus))
    else:
        rd = after_matches(args.round_dir, args.run_dir, args.next_round_dir, args.candidate_id)
        result = run_workflow(rd)
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
