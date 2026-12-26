"""Copied into an agent INPUT; inspect evidence without leaving that input tree.

Policy traces are gzip JSON lines. Each policy_tick record holds the observation, the
visited [node_id, status] pairs and the intents with their queue status. policy_state
records hold the whole policy state every 5 game seconds and at the end.
--state-keys attaches the latest logged state (those keys, or "*" for all) to each tick.
"""
import argparse
import gzip
import json
from pathlib import Path


def lines(stream):
    try:
        yield from stream
    except EOFError:
        return  # Truncated tail of a game that was killed while writing.


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--match', required=True)
    parser.add_argument('--slot', default='1', choices=('1', '2'))
    parser.add_argument('--from-loop', type=int, default=0)
    parser.add_argument('--to-loop', type=int, default=2**31)
    parser.add_argument('--from-line', type=int, default=1)
    parser.add_argument('--limit', type=int, default=100)
    parser.add_argument('--state-keys', default='',
                        help='comma-separated policy state keys to attach to each tick; "*" for all')
    parser.add_argument('--no-observation', action='store_true', help='omit observations from tick records')
    parser.add_argument('--max-chars', type=int, default=40000,
                        help='total output cap (default 40000, at most 200000); one tick with its observation is ~130 KB')
    parser.add_argument('--record-chars', type=int, default=8000,
                        help='cap per printed record (default 8000); use --no-observation/--state-keys to see more')
    args = parser.parse_args()
    if not 1 <= args.limit <= 500:
        parser.error('--limit must be 1..500')
    args.max_chars = max(2000, min(args.max_chars, 200000))
    args.record_chars = max(500, min(args.record_chars, args.max_chars))
    root = Path(__file__).resolve().parent
    index = json.loads((root / 'evidence/index.json').read_text(encoding='utf-8'))
    match = next(m for m in index['matches'] if m['match_id'] == args.match)
    names = (f'policy-player-{args.slot}.jsonl.gz', f'policy-player-{args.slot}.jsonl')
    ref = next(f for f in match['files'] if f['path'].endswith(names))
    path = (root / ref['path']).resolve()
    if not path.is_relative_to(root):
        raise ValueError('Path escapes input')
    keys = [key for key in args.state_keys.split(',') if key]
    opener = gzip.open if path.name.endswith('.gz') else open
    count, state, printed = 0, None, 0
    with opener(path, 'rt', encoding='utf-8') as stream:
        for line, raw in enumerate(lines(stream), 1):
            event = json.loads(raw)
            if event.get('event') == 'policy_state':
                state = event.get('state')
            loop = event.get('game_loop')
            if line < args.from_line or loop is None or not args.from_loop <= loop <= args.to_loop:
                continue
            if event.get('event') == 'policy_tick':
                if args.no_observation:
                    event = {key: value for key, value in event.items() if key != 'observation'}
                if keys:
                    shown = state if keys == ['*'] or not isinstance(state, dict) else {key: state.get(key) for key in keys}
                    event = {**event, 'latest_state': shown}
            elif event.get('event') == 'policy_state' and keys and keys != ['*'] and isinstance(state, dict):
                event = {**event, 'state': {key: state.get(key) for key in keys}}
            text = json.dumps({'line': line, 'event': event}, ensure_ascii=False)
            if len(text) > args.record_chars:
                text = (text[:args.record_chars] + f' ... [record truncated: {len(text)} chars; '
                        'use --no-observation, --state-keys or replay_report.py]')
            if printed + len(text) > args.max_chars:
                print(f'[output cap {args.max_chars} chars reached after {count} records; '
                      f'continue with --from-line {line}]')
                break
            print(text)
            printed += len(text) + 1
            count += 1
            if count >= args.limit:
                break


if __name__ == '__main__':
    main()
