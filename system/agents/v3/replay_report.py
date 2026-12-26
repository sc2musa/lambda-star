"""Copied into an agent INPUT; query replay facts without reading raw policy traces.

Each game's evidence folder holds replay.jsonl, derived once from the engine replay
(match.SC2Replay). It is engine ground truth for BOTH players, including the opponent's side
the policy did not see. Line 1 is meta; every other line is one record:
  stats           every 30 game seconds per player: workers, supply, bank, collection rate, army
                  value, cumulative killed/lost value, bases, living army units by type
  fight           one engagement: time span, place, units and resource value each side lost
  structure_lost  one destroyed structure
  build           per player: structure starts, tech and upgrade completions, first unit of each
                  type, units made per five minutes
Times are game seconds (game loop / 22.4), as in policy traces.

Start with evidence/DIGEST.md (one line per game) and evidence/<match>/digest.md.
Commands (all output is capped; narrow with --from/--to instead of raising --max-chars):
  index                                     one line per game
  summary  --match M                        key moments and totals
  timeline --match M [--step --from --to]   economy and army value, both players (default every 60 s)
  army     --match M [--step --from --to]   army composition, both players (default every 120 s)
  fights   --match M                        every engagement with the policy mode at its start
  builds   --match M                        structures, tech, upgrades and production by phase
  compare  --match A --match B              two games side by side (e.g. parent and candidate, one seed)
read_trace.py remains for policy internals (state, intents) at a specific time.
"""
import argparse
import json
from pathlib import Path

TOWNHALLS = {'Hatchery', 'Lair', 'Hive', 'CommandCenter', 'OrbitalCommand', 'PlanetaryFortress', 'Nexus'}
TECH_MORPHS = ('Lair', 'Hive', 'GreaterSpire', 'OrbitalCommand', 'PlanetaryFortress')


def clock(seconds):
    seconds = int(round(seconds))
    return f'{seconds // 60}:{seconds % 60:02d}'


def units_text(units, top=None):
    items = sorted(units.items(), key=lambda kv: -kv[1])
    shown = items if top is None else items[:top]
    text = ', '.join(f'{n} {k}' for k, n in shown)
    rest = sum(n for _, n in items[len(shown):])
    return (text + (f', +{rest} other' if rest else '')) or '-'


def load_records(path):
    with open(path, encoding='utf-8') as stream:
        records = [json.loads(line) for line in stream if line.strip()]
    if not records or records[0].get('kind') != 'meta':
        raise ValueError(f'{path} is not a replay.jsonl file')
    return records[0], records[1:]


class Game:
    def __init__(self, meta, records, *, result=None, activity=None, match_id=None):
        self.meta, self.result, self.match_id = meta, result or {}, match_id
        for number, record in enumerate(records, 2):  # replay.jsonl line; line 1 is the meta record
            record.setdefault('_line', number)
        self.activity = activity or []
        self.players = meta.get('players', {})
        self.stats = {p: [r for r in records if r['kind'] == 'stats' and str(r['p']) == p] for p in ('1', '2')}
        last = max((r['t'] for rows in self.stats.values() for r in rows), default=0.0)
        self.length = float(meta.get('game_seconds') or last)
        self.engagements = [r for r in records if r['kind'] == 'fight']
        self.lost_structures = [r for r in records if r['kind'] == 'structure_lost']
        self.builds = {str(r['p']): r for r in records if r['kind'] == 'build'}

    def name(self, player):
        label = self.players.get(str(player), {}).get('label')
        return f'P{player} ({label})' if label else f'P{player}'

    def stat_at(self, player, t):
        rows = self.stats[str(player)]
        if not rows or t > self.length + 1:
            return None
        return min(rows, key=lambda r: abs(r['t'] - t))

    def mode_at(self, t):
        chosen = None
        for row in self.activity:
            if row.get('game_seconds', 0) > t:
                break
            chosen = row
        return f"{chosen.get('mode')}/{chosen.get('reason')}" if chosen else None

    def outcome(self):
        by_player = self.result.get('engine_outcome_by_player')
        if by_player:
            return f"P1 {by_player.get('1')}"
        status = self.result.get('classification') or self.result.get('status')
        if status == 'game_time_limit':
            return 'time limit (no winner)'
        return status or 'unknown'

    def first_supply(self, player, threshold):
        return next((r['t'] for r in self.stats[str(player)] if r['supply'][0] >= threshold), None)

    def townhall_word(self, player):
        """'hatcheries' for a Zerg player (as in every earlier digest), else 'townhalls' (Terran/Protoss computer)."""
        kinds = {kind for _, kind in self.builds.get(str(player), {}).get('structures', []) if kind in TOWNHALLS}
        return 'hatcheries' if not kinds or kinds <= {'Hatchery', 'Lair', 'Hive'} else 'townhalls'

    def hatcheries_started(self, player):
        build = self.builds.get(str(player), {})
        return [t for t, kind in build.get('structures', []) if kind in TOWNHALLS]

    def _marks(self, step, start, end):
        end = self.length if end is None else min(end, self.length)
        marks, t = [], float(start)
        while t <= end + 0.01:
            marks.append(t)
            t += step
        if marks and end - marks[-1] > step / 3:
            marks.append(end)
        return marks

    # ----- views -----
    def summary(self):
        lines = [f"# {self.match_id or 'game'}: {self.name(1)} vs {self.name(2)}; {self.outcome()} at {clock(self.length)}"]
        for p in ('1', '2'):
            rows = self.stats[p]
            if not rows:
                continue
            last = rows[-1]
            peak_army = max(rows, key=lambda r: r['army_value'])
            peak_bank = max(rows, key=lambda r: r['bank'][0] + r['bank'][1])
            maxed = self.first_supply(p, 190)
            started = self.hatcheries_started(p)
            halls = (f'{len(started)} (' + ', '.join(clock(t) for t in started[:4])
                     + (', ...' if len(started) > 4 else '') + ')') if started else 'none'
            lines.append(
                f"{self.name(p)}: supply>=190 {'at ' + clock(maxed) if maxed is not None else 'never'}; "
                f"{self.townhall_word(p)} started {halls}, bases at end {last['bases']}; "
                f"peak army value {peak_army['army_value']} at {clock(peak_army['t'])}; "
                f"peak bank {peak_bank['bank'][0]}m/{peak_bank['bank'][1]}g at {clock(peak_bank['t'])}; "
                f"army value killed/lost {last['killed']['army']}/{last['lost']['army']}")
        for p, other in (('1', '2'), ('2', '1')):
            items = [s for s in self.lost_structures if str(s['p']) == other]
            text = ', '.join(f"{s['type']} {clock(s['t'])}" for s in items[:5]) + (' ...' if len(items) > 5 else '')
            lines.append(f"Structures destroyed by P{p}: {len(items)} worth {sum(s['value'] for s in items)}"
                         + (f' ({text})' if items else ''))
        won = sum(1 for f in self.engagements if f['value']['2'] > f['value']['1'])
        first = clock(self.engagements[0]['start']) if self.engagements else '-'
        lines.append(f'Engagements: {len(self.engagements)} (P1 lost less value in {won}); first at {first}')
        maxed = self.first_supply('1', 190)
        late = [r for r in self.activity if maxed is not None and r.get('game_seconds', 0) >= maxed]
        if late:
            forward = sum(1 for r in late if r.get('army_count') and r.get('army_in_enemy_half', 0) >= 0.5 * r['army_count'])
            modes = {}
            for r in late:
                modes[r.get('mode')] = modes.get(r.get('mode'), 0) + 1
            top = ', '.join(f'{k} {100 * v // len(late)}%' for k, v in sorted(modes.items(), key=lambda kv: -kv[1])[:4])
            lines.append(f'P1 policy after reaching 190 supply: >=half the army in the enemy half '
                         f'{100 * forward // len(late)}% of samples; modes {top} (army_activity.jsonl)')
        return lines

    def timeline(self, step=60, start=0.0, end=None, trade=True):
        extra = ' army-killed/lost' if trade else ''
        lines = [f'time | P1 workers supply army-value bank(m/g) bases{extra} | P2 same']
        for t in self._marks(step, start, end):
            cells = [clock(t)]
            for p in ('1', '2'):
                r = self.stat_at(p, t)
                if r is None:
                    cells.append('-')
                    continue
                cell = (f"{r['workers']} {r['supply'][0]:.0f}/{r['supply'][1]:.0f} {r['army_value']} "
                        f"{r['bank'][0]}/{r['bank'][1]} {r['bases']}")
                if trade:
                    cell += f" {r['killed']['army']}/{r['lost']['army']}"
                cells.append(cell)
            lines.append(' | '.join(cells))
        return lines

    def army_lines(self, step=120, start=0.0, end=None, top=None):
        lines = ['time | P1 living army units | P2 living army units']
        for t in self._marks(step, start, end):
            cells = [clock(t)]
            for p in ('1', '2'):
                r = self.stat_at(p, t)
                cells.append(units_text(r['army'], top) if r else '-')
            lines.append(' | '.join(cells))
        return lines

    def fight_lines(self, limit=None, top=None):
        lines = ['# start-end | where | P1 lost value: units | P2 lost value: units | P1 policy mode at start '
                 '| replay.jsonl line']
        fights = self.engagements
        shown = fights if limit is None else sorted(fights, key=lambda f: -sum(f['value'].values()))[:limit]
        for i, f in enumerate(sorted(shown, key=lambda f: f['start']), 1):
            sides = [f"{f['value'][p]}: {units_text(f['lost'][p], top)}" for p in ('1', '2')]
            lines.append(f"{i}. {clock(f['start'])}-{clock(f['end'])} | {f['where']} | {sides[0]} | {sides[1]} | "
                         f"{self.mode_at(f['start']) or '-'} | L{f['_line']}")
        if limit is not None and len(fights) > limit:
            lines.append(f'({len(fights) - limit} smaller engagements omitted; replay_report.py fights lists all)')
        return lines

    def build_lines(self, player):
        build = self.builds.get(str(player), {})
        lines = [f'## {self.name(player)} (replay.jsonl L{build.get("_line", "?")})',
                 'Structures started (first of each type, every hatchery): '
                 + (', '.join(f'{kind} {clock(t)}' for t, kind in build.get('structures', [])) or '-'),
                 'Tech and upgrades done: ' + (', '.join(f'{kind} {clock(t)}' for t, kind in build.get('tech', [])) or '-'),
                 'First of each unit: ' + (', '.join(f'{kind} {clock(t)}' for t, kind in build.get('first_units', [])) or '-')]
        for a, b, units in build.get('made', []):
            label = f'{clock(a)}-{clock(b)}' if b < 10**6 else f'{clock(a)}+'
            lines.append(f'Made {label}: {units_text(units)}')
        return lines

    def tech_line(self, player):
        build = self.builds.get(str(player), {})
        items = [(t, kind) for t, kind in build.get('structures', []) if kind not in TOWNHALLS]
        items += [(t, kind) for t, kind in build.get('tech', []) if kind in TECH_MORPHS]
        upgrades = [t for t, kind in build.get('tech', []) if kind not in TECH_MORPHS]
        counts = '/'.join(str(sum(1 for t in upgrades if t <= limit)) for limit in (600, 900, self.length))
        return (f'P{player}: ' + ', '.join(f'{kind} {clock(t)}' for t, kind in sorted(items))
                + f'; upgrades done by 10:00/15:00/end: {counts}')

    def digest(self):
        lines = self.summary()
        step = 120 if self.length <= 1500 else 180
        lines += ['', f'## Every {step // 60} min (army-value = resource value of living army units)']
        lines += self.timeline(step, trade=False)
        lines += ['', '## Army composition'] + self.army_lines(300, start=300, top=5)
        lines += ['', '## Largest engagements'] + self.fight_lines(limit=5, top=3)
        morphs = 'Lair/Hive' if all(self.townhall_word(p) == 'hatcheries' for p in (1, 2)) else 'Lair/Hive/Orbital/Fortress'
        lines += ['', f'## Tech (structure starts; {morphs} done)', self.tech_line(1), self.tech_line(2)]
        lines += ['', 'Source: engine replay, both players, including what the policy did not see. '
                      'More: python replay_report.py --help']
        return lines

    def index_line(self):
        r1 = self.stats['1'][-1] if self.stats['1'] else None
        maxed = self.first_supply('1', 190)
        bank = max((r['bank'][0] for r in self.stats['1']), default=0)
        killed = sum(s['value'] for s in self.lost_structures if str(s['p']) == '2')
        lost = sum(s['value'] for s in self.lost_structures if str(s['p']) == '1')
        trade = f"{r1['killed']['army']}/{r1['lost']['army']}" if r1 else '-'
        bases = f"{r1['bases']}" if r1 else '-'
        r2 = self.stats['2'][-1] if self.stats['2'] else None
        bases += f"/{r2['bases']}" if r2 else ''
        return (f"{self.match_id} | {self.players.get('1', {}).get('label', '?')} | {self.outcome()} {clock(self.length)} | "
                f"supply>=190 {clock(maxed) if maxed is not None else 'never'} | peak bank {bank} | "
                f"bases at end P1/P2 {bases} | army killed/lost {trade} | structures killed/lost {killed}/{lost} | "
                f"engagements {len(self.engagements)}")

    def compare_lines(self, other):
        games = (self, other)
        lines = []
        for g in games:
            lines += g.summary() + ['']
        lines += ['## P1 of each game every 2 min: workers supply army-value bank bases army-killed/lost',
                  'time | ' + ' | '.join(g.match_id or 'game' for g in games)]
        t = 0.0
        while t <= max(g.length for g in games) + 0.01:
            cells = [clock(t)]
            for g in games:
                r = g.stat_at('1', t)
                cells.append(f"{r['workers']} {r['supply'][0]:.0f} {r['army_value']} {r['bank'][0]} {r['bases']} "
                             f"{r['killed']['army']}/{r['lost']['army']}" if r else 'ended')
            lines.append(' | '.join(cells))
            t += 120
        return lines


def game_from_folder(folder, match_id=None):
    folder = Path(folder)
    meta, records = load_records(folder / 'replay.jsonl')
    result_path = folder / 'result.json'
    result = json.loads(result_path.read_text(encoding='utf-8')) if result_path.exists() else None
    activity = []
    for name in ('army_activity.jsonl', 'army_activity-player-1.jsonl'):
        if (folder / name).exists():
            with open(folder / name, encoding='utf-8') as stream:
                activity = [json.loads(line) for line in stream if line.strip()]
            break
    return Game(meta, records, result=result, activity=activity, match_id=match_id or folder.name)


def _matches(root):
    index = json.loads((root / 'evidence/index.json').read_text(encoding='utf-8'))
    return [m for m in index['matches'] if any(f['path'].endswith('/replay.jsonl') for f in m['files'])]


def _folder(root, match_id):
    folder = (root / 'evidence' / match_id).resolve()
    if not folder.is_relative_to((root / 'evidence').resolve()) or not (folder / 'replay.jsonl').exists():
        raise SystemExit(f'No replay evidence for match {match_id!r}; run "index" for the list')
    return folder


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('command', choices=('index', 'summary', 'timeline', 'army', 'fights', 'builds', 'compare'))
    parser.add_argument('--match', action='append', default=[])
    parser.add_argument('--step', type=int, default=None, help='seconds between rows (timeline 60, army 120)')
    parser.add_argument('--from', dest='start', type=float, default=0.0, help='game seconds')
    parser.add_argument('--to', dest='end', type=float, default=None, help='game seconds')
    parser.add_argument('--max-chars', type=int, default=12000)
    args = parser.parse_args()
    root = Path(__file__).resolve().parent
    if args.command == 'index':
        lines = [game_from_folder(_folder(root, m['match_id']), m['match_id']).index_line() for m in _matches(root)]
    else:
        if not args.match:
            parser.error('--match is required')
        games = [game_from_folder(_folder(root, m), m) for m in args.match]
        game = games[0]
        if args.command == 'summary':
            lines = game.summary()
        elif args.command == 'timeline':
            lines = game.timeline(max(30, args.step or 60), args.start, args.end)
        elif args.command == 'army':
            lines = game.army_lines(max(30, args.step or 120), args.start, args.end)
        elif args.command == 'fights':
            lines = game.fight_lines()
        elif args.command == 'builds':
            lines = game.build_lines(1) + game.build_lines(2)
        else:
            if len(games) != 2:
                parser.error('compare needs exactly two --match values')
            lines = game.compare_lines(games[1])
    text = '\n'.join(lines)
    limit = max(1000, min(args.max_chars, 40000))
    if len(text) > limit:
        text = text[:limit] + f'\n... truncated at {limit} characters; narrow the query (--from/--to, one match).'
    print(text)


if __name__ == '__main__':
    main()
