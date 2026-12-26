"""Turn match.SC2Replay into compact replay evidence (replay.jsonl + digest.md) for the agents.

Runs in the harness environment (sc2reader). Per-unit tracker events are read here only as raw
material: replay.jsonl keeps the derived facts (30-second economy/army samples with army
composition, engagements, destroyed structures, build/tech timings, production by phase), so the
agent-side reader replay_report.py needs only the standard library and agents never see unit-level
event streams. Player commands (game events) are not read; sc2reader cannot attribute some of them
in local games.
"""
from collections import Counter
import hashlib
import json
import math
from pathlib import Path
import types

from .replay_report import Game

FPS = 22.4
SAMPLE_SECONDS = 30.0
COSTS = {  # minerals, vespene; morphs carry their whole tree's cost
    'Drone': (50, 0), 'Zergling': (25, 0), 'Baneling': (50, 25), 'Queen': (150, 0), 'Overlord': (100, 0),
    'Overseer': (150, 50), 'Roach': (75, 25), 'Ravager': (100, 100), 'Hydralisk': (100, 50),
    'Lurker': (150, 150), 'Mutalisk': (100, 100), 'Corruptor': (150, 100), 'BroodLord': (300, 250),
    'Infestor': (100, 150), 'SwarmHost': (100, 75), 'Ultralisk': (275, 200), 'Viper': (100, 200),
    'BanelingCocoon': (50, 25), 'RavagerCocoon': (100, 100), 'BroodLordCocoon': (300, 250),
    'OverlordCocoon': (150, 50), 'LurkerEgg': (150, 150),
    'Hatchery': (300, 0), 'Lair': (450, 100), 'Hive': (650, 250), 'Extractor': (25, 0),
    'SpawningPool': (200, 0), 'EvolutionChamber': (75, 0), 'RoachWarren': (150, 0), 'BanelingNest': (100, 50),
    'HydraliskDen': (100, 100), 'LurkerDen': (100, 150), 'Spire': (200, 200), 'GreaterSpire': (300, 350),
    'InfestationPit': (100, 100), 'UltraliskCavern': (150, 200), 'SpineCrawler': (100, 0),
    'SporeCrawler': (75, 0), 'NydusNetwork': (150, 150), 'NydusCanal': (75, 75),
}
# Terran and Protoss computers (the cross-race stage, cross-race evolution); morphs again carry their whole tree's cost.
TERRAN_COSTS = {
    'SCV': (50, 0), 'Marine': (50, 0), 'Marauder': (100, 25), 'Reaper': (50, 50), 'Ghost': (150, 125),
    'Hellion': (100, 0), 'HellionTank': (100, 0), 'WidowMine': (75, 25), 'SiegeTank': (150, 125),
    'Cyclone': (125, 50), 'Thor': (300, 200), 'VikingFighter': (150, 75), 'Medivac': (100, 100),
    'Liberator': (150, 125), 'Raven': (100, 150), 'Banshee': (150, 100), 'Battlecruiser': (400, 300),
    'CommandCenter': (400, 0), 'OrbitalCommand': (550, 0), 'PlanetaryFortress': (550, 150),
    'SupplyDepot': (100, 0), 'Refinery': (75, 0), 'Barracks': (150, 0), 'EngineeringBay': (125, 0),
    'Bunker': (100, 0), 'MissileTurret': (100, 0), 'SensorTower': (125, 100), 'Factory': (150, 100),
    'GhostAcademy': (150, 50), 'Armory': (150, 50), 'Starport': (150, 100), 'FusionCore': (150, 150),
    'TechLab': (50, 25), 'Reactor': (50, 50), 'BarracksTechLab': (50, 25), 'BarracksReactor': (50, 50),
    'FactoryTechLab': (50, 25), 'FactoryReactor': (50, 50), 'StarportTechLab': (50, 25), 'StarportReactor': (50, 50),
}
PROTOSS_COSTS = {
    'Probe': (50, 0), 'Zealot': (100, 0), 'Stalker': (125, 50), 'Sentry': (50, 100), 'Adept': (100, 25),
    'HighTemplar': (50, 150), 'DarkTemplar': (125, 125), 'Archon': (100, 300), 'Immortal': (275, 100),
    'Colossus': (300, 200), 'Disruptor': (150, 150), 'Observer': (25, 75), 'WarpPrism': (250, 0),
    'Phoenix': (150, 100), 'VoidRay': (250, 150), 'Oracle': (150, 150), 'Tempest': (250, 175),
    'Carrier': (350, 250), 'Mothership': (400, 400),
    'Nexus': (400, 0), 'Pylon': (100, 0), 'Assimilator': (75, 0), 'Gateway': (150, 0), 'Forge': (150, 0),
    'CyberneticsCore': (150, 0), 'PhotonCannon': (150, 0), 'ShieldBattery': (100, 0),
    'TwilightCouncil': (150, 100), 'RoboticsFacility': (150, 100), 'RoboticsBay': (150, 150),
    'Stargate': (150, 150), 'FleetBeacon': (300, 200), 'TemplarArchive': (150, 200), 'DarkShrine': (150, 150),
}
WARPED_UNITS = set(PROTOSS_COSTS) - {'Nexus', 'Pylon', 'Assimilator', 'Gateway', 'Forge', 'CyberneticsCore',
                                     'PhotonCannon', 'ShieldBattery', 'TwilightCouncil', 'RoboticsFacility',
                                     'RoboticsBay', 'Stargate', 'FleetBeacon', 'TemplarArchive', 'DarkShrine'}
COSTS.update(TERRAN_COSTS)
COSTS.update(PROTOSS_COSTS)
STRUCTURES = {'Hatchery', 'Lair', 'Hive', 'Extractor', 'SpawningPool', 'EvolutionChamber', 'RoachWarren',
              'BanelingNest', 'HydraliskDen', 'LurkerDen', 'Spire', 'GreaterSpire', 'InfestationPit',
              'UltraliskCavern', 'SpineCrawler', 'SporeCrawler', 'NydusNetwork', 'NydusCanal',
              'CommandCenter', 'OrbitalCommand', 'PlanetaryFortress', 'SupplyDepot', 'Refinery', 'Barracks',
              'EngineeringBay', 'Bunker', 'MissileTurret', 'SensorTower', 'Factory', 'GhostAcademy', 'Armory',
              'Starport', 'FusionCore', 'TechLab', 'Reactor', 'BarracksTechLab', 'BarracksReactor',
              'FactoryTechLab', 'FactoryReactor', 'StarportTechLab', 'StarportReactor',
              'Nexus', 'Pylon', 'Assimilator', 'Gateway', 'Forge', 'CyberneticsCore', 'PhotonCannon',
              'ShieldBattery', 'TwilightCouncil', 'RoboticsFacility', 'RoboticsBay', 'Stargate', 'FleetBeacon',
              'TemplarArchive', 'DarkShrine'}
TOWNHALLS = {'Hatchery', 'Lair', 'Hive', 'CommandCenter', 'OrbitalCommand', 'PlanetaryFortress', 'Nexus'}
START_TOWNHALLS = {'Hatchery', 'CommandCenter', 'Nexus'}
TECH_MORPHS = ('Lair', 'Hive', 'GreaterSpire', 'OrbitalCommand', 'PlanetaryFortress')
NOT_ARMY = STRUCTURES | {'Drone', 'Overlord', 'Overseer', 'OverlordCocoon', 'SCV', 'Probe', 'Observer'}
PHASES = (*((a, a + 300) for a in range(0, 2400, 300)), (2400, 10**6))  # five-minute production buckets
TRANSIENT = {'Larva', 'Egg', 'BanelingCocoon', 'RavagerCocoon', 'BroodLordCocoon', 'OverlordCocoon',
             'LurkerEgg'}
IGNORED_PREFIXES = ('CreepTumor', 'Changeling', 'Broodling', 'Locust', 'InfestedTerran', 'ParasiticBomb',
                    'MineralField', 'VespeneGeyser', 'Beacon', 'InvisibleTargetDummy',
                    'MULE', 'AutoTurret', 'PointDefenseDrone', 'KD8Charge', 'Interceptor', 'AdeptPhaseShift',
                    'DisruptorPhased', 'OracleStasisTrap', 'ForceField')
ALIASES = {'SwarmHostMP': 'SwarmHost', 'LurkerMP': 'Lurker', 'LurkerDenMP': 'LurkerDen', 'LurkerMPEgg': 'LurkerEgg',
           'ExtractorRich': 'Extractor', 'TransportOverlordCocoon': 'OverlordCocoon', 'OverlordTransport': 'Overlord',
           'SupplyDepotLowered': 'SupplyDepot', 'CommandCenterFlying': 'CommandCenter',
           'OrbitalCommandFlying': 'OrbitalCommand', 'BarracksFlying': 'Barracks', 'FactoryFlying': 'Factory',
           'StarportFlying': 'Starport', 'SiegeTankSieged': 'SiegeTank', 'VikingAssault': 'VikingFighter',
           'LiberatorAG': 'Liberator', 'ThorAP': 'Thor', 'WarpPrismPhasing': 'WarpPrism', 'WarpGate': 'Gateway',
           'RefineryRich': 'Refinery', 'AssimilatorRich': 'Assimilator'}
COSMETIC_UPGRADES = ('Spray', 'Reward', 'GameHeart')


def value(unit_type):
    minerals, vespene = COSTS.get(unit_type, (0, 0))
    return minerals + vespene


def normalize(name):
    if not name:
        return None
    for token in ('Burrowed', 'Uprooted', 'SiegeMode'):
        name = name.replace(token, '')
    return ALIASES.get(name, name)


def ignored(unit_type):
    return unit_type is None or unit_type.startswith(IGNORED_PREFIXES)


def _patch_local_replays(replay_class):
    """Local games carry no battle.net cache handles; sc2reader indexes the first one unconditionally."""
    if getattr(replay_class, '_local_handles_patch', False):
        return
    original = replay_class.load_details

    def load_details(self):
        for key in ('replay.details', 'replay.details.backup'):
            details = self.raw_data.get(key) if hasattr(self.raw_data, 'get') else None
            if details is not None and not details.get('cache_handles'):
                details['cache_handles'] = [types.SimpleNamespace(
                    server='local', hash=hashlib.sha256(b'Standard Data: Void.SC2Mod').hexdigest())]
        original(self)

    replay_class.load_details = load_details
    replay_class._local_handles_patch = True


def _totals(event, prefix):
    return {kind: getattr(event, f'minerals_{prefix}_{kind}') + getattr(event, f'vespene_{prefix}_{kind}')
            for kind in ('army', 'economy', 'technology')}


def extract(replay_path, labels=None):
    """Return (meta, raw unit-level events); derive() condenses them. labels: {'1': 'adaptive-zerg-4', '2': 'computer Harder'}."""
    import sc2reader
    from sc2reader.resources import Replay
    _patch_local_replays(Replay)
    replay = sc2reader.load_replay(str(replay_path), load_level=3, load_map=False)
    current, records, starts = {}, [], {}

    def t_of(event):
        return round(event.frame / FPS, 2)

    for event in replay.tracker_events:
        kind = type(event).__name__
        if kind == 'PlayerStatsEvent':
            if event.pid in (1, 2):
                records.append({
                    'kind': 'stats', 't': t_of(event), 'p': event.pid, 'workers': event.workers_active_count,
                    'supply': [event.food_used, event.food_made],
                    'bank': [event.minerals_current, event.vespene_current],
                    'rate': [event.minerals_collection_rate, event.vespene_collection_rate],
                    'army_value': event.minerals_used_current_army + event.vespene_used_current_army,
                    'killed': _totals(event, 'killed'), 'lost': _totals(event, 'lost')})
        elif kind in ('UnitBornEvent', 'UnitInitEvent'):
            if event.control_pid not in (1, 2):
                continue
            unit_type = normalize(event.unit_type_name)
            current[event.unit_id] = [event.control_pid, unit_type]
            if event.frame == 0 and unit_type in START_TOWNHALLS:
                starts[str(event.control_pid)] = [event.x, event.y]
            if ignored(unit_type) or unit_type in TRANSIENT:
                continue
            # Warped-in Protoss units (and Archons) start with UnitInitEvent like structures; they are units.
            born = kind == 'UnitBornEvent' or unit_type in WARPED_UNITS
            records.append({'kind': 'created' if born else 'structure_started', 't': t_of(event),
                            'p': event.control_pid, 'id': event.unit_id, 'type': unit_type, 'x': event.x, 'y': event.y})
        elif kind == 'UnitDoneEvent':
            info = current.get(event.unit_id)
            if info and not ignored(info[1]) and info[1] not in WARPED_UNITS:
                records.append({'kind': 'structure_done', 't': t_of(event), 'p': info[0], 'id': event.unit_id,
                                'type': info[1]})
        elif kind == 'UnitTypeChangeEvent':
            info = current.get(event.unit_id)
            new = normalize(event.unit_type_name)
            if not info or new == info[1]:
                continue
            old, info[1] = info[1], new
            if ignored(new) or new in TRANSIENT:
                continue
            records.append({'kind': 'created' if old in TRANSIENT else 'morphed', 't': t_of(event), 'p': info[0],
                            'id': event.unit_id, 'type': new, 'from': old})
        elif kind == 'UnitDiedEvent':
            info = current.pop(event.unit_id, None)
            if not info or ignored(info[1]) or info[1] in ('Larva', 'Egg'):
                continue
            if event.killer_pid is None and info[1] not in COSTS:
                continue
            if event.killer_pid is None and info[1] == 'Drone':
                continue  # a Drone consumed by a structure placement
            killer = current.get(event.killing_unit_id) if event.killing_unit_id is not None else None
            records.append({'kind': 'died', 't': t_of(event), 'p': info[0], 'id': event.unit_id, 'type': info[1],
                            'x': event.x, 'y': event.y, 'killer_p': event.killer_pid,
                            'killer_type': killer[1] if killer else None})
        elif kind == 'UpgradeCompleteEvent':
            if event.frame > 0 and event.pid in (1, 2) and not event.upgrade_type_name.startswith(COSMETIC_UPGRADES):
                records.append({'kind': 'upgrade', 't': t_of(event), 'p': event.pid, 'name': event.upgrade_type_name})
    labels = labels or {}
    meta = {'kind': 'meta', 'schema': 'replay-evidence-v2', 'map': replay.map_name, 'build': replay.build,
            'game_loops': replay.frames, 'game_seconds': round(replay.frames / FPS, 2),
            'players': {p: {'label': labels.get(p), 'start': starts.get(p)} for p in ('1', '2')},
            'source': 'match.SC2Replay tracker events via sc2reader',
            'scope': 'Engine ground truth for both players, including information the policy did not observe.'}
    return meta, records


def _townhalls(events):
    halls = {}
    for e in events:
        if e['kind'] in ('created', 'structure_started') and e.get('type') in TOWNHALLS and e['id'] not in halls:
            halls[e['id']] = {'p': str(e['p']), 'x': e['x'], 'y': e['y'], 'from': e['t'], 'to': None}
        elif e['kind'] == 'died' and e['id'] in halls:
            halls[e['id']]['to'] = e['t']
    return halls


def where(x, y, t, halls, starts):
    """Name a map point by the nearest townhall alive at t, else by position between the two start locations."""
    best = None
    for h in halls.values():
        if h['from'] <= t + 1 and (h['to'] is None or h['to'] >= t - 1):
            d = math.dist((x, y), (h['x'], h['y']))
            if d <= 16 and (best is None or d < best[0]):
                best = (d, h)
    if best:
        hall = best[1]
        start = starts.get(hall['p'])
        kind = 'main' if start and math.dist(start, (hall['x'], hall['y'])) < 6 else 'base'
        return f"P{hall['p']} {kind} ({hall['x']:.0f},{hall['y']:.0f})"
    if '1' in starts and '2' in starts:
        (x1, y1), (x2, y2) = starts['1'], starts['2']
        span = (x2 - x1) ** 2 + (y2 - y1) ** 2
        share = ((x - x1) * (x2 - x1) + (y - y1) * (y2 - y1)) / span if span else 0.5
        zone = 'P1 side' if share < 0.4 else ('P2 side' if share > 0.6 else 'middle')
        return f'{zone} ({x:.0f},{y:.0f})'
    return f'({x:.0f},{y:.0f})'


def _samples(events):
    """Stats every SAMPLE_SECONDS per player (plus the last one), with bases and living army by type."""
    last = {e['p']: i for i, e in enumerate(events) if e['kind'] == 'stats'}
    army, halls = {}, {1: set(), 2: set()}
    next_mark, rows = {1: 0.0, 2: 0.0}, []
    for i, e in enumerate(events):
        kind = e['kind']
        if kind in ('created', 'morphed', 'structure_started'):
            if e['type'] in NOT_ARMY:
                army.pop(e['id'], None)
            else:
                army[e['id']] = (e['p'], e['type'])
            if e['type'] in TOWNHALLS:
                halls[e['p']].add(e['id'])
        elif kind == 'died':
            army.pop(e['id'], None)
            halls[e['p']].discard(e['id'])
        elif kind == 'stats' and (e['t'] >= next_mark[e['p']] or i == last[e['p']]):
            p = e['p']
            composition = Counter(unit for owner, unit in army.values() if owner == p)
            rows.append({'kind': 'stats', 't': e['t'], 'p': p, 'workers': e['workers'], 'supply': e['supply'],
                         'bank': e['bank'], 'rate': e['rate'], 'army_value': e['army_value'],
                         'killed': {'army': e['killed']['army'], 'total': sum(e['killed'].values())},
                         'lost': {'army': e['lost']['army'], 'total': sum(e['lost'].values())},
                         'bases': len(halls[p]), 'army': dict(composition.most_common())})
            next_mark[p] = (math.floor(e['t'] / SAMPLE_SECONDS) + 1) * SAMPLE_SECONDS
    return rows


def _fights(deaths, halls, starts, gap=15.0, radius=28.0):
    """Cluster credited combat deaths in time and space; drop skirmishes under 3 deaths and 150 value."""
    clusters = []
    for death in sorted(deaths, key=lambda r: r['t']):
        if value(death['type']) == 0:
            continue
        target = next((c for c in clusters if death['t'] - c['end'] <= gap
                       and math.dist((death['x'], death['y']), c['center']) <= radius), None)
        if target is None:
            target = {'start': death['t'], 'end': death['t'], 'deaths': [], 'center': (death['x'], death['y'])}
            clusters.append(target)
        target['deaths'].append(death)
        target['end'] = death['t']
        n = len(target['deaths'])
        cx, cy = target['center']
        target['center'] = (cx + (death['x'] - cx) / n, cy + (death['y'] - cy) / n)
    out = []
    for c in sorted(clusters, key=lambda c: c['start']):
        lost = {'1': Counter(), '2': Counter()}
        for d in c['deaths']:
            lost[str(d['p'])][d['type']] += 1
        values = {p: sum(value(k) * n for k, n in units.items()) for p, units in lost.items()}
        if sum(values.values()) < 150 and len(c['deaths']) < 3:
            continue
        out.append({'kind': 'fight', 'start': c['start'], 'end': c['end'],
                    'where': where(*c['center'], c['start'], halls, starts), 'value': values,
                    'lost': {p: dict(units.most_common()) for p, units in lost.items()}})
    return out


def _build(events, player):
    structures, tech, first_units = [], [], {}
    made = {phase: Counter() for phase in PHASES}
    seen = set()
    for e in events:
        if e.get('p') != player:
            continue
        if e['kind'] == 'structure_started' and (e['type'] not in seen or e['type'] in TOWNHALLS):
            seen.add(e['type'])
            structures.append([e['t'], e['type']])
        elif e['kind'] == 'morphed' and e['type'] in TECH_MORPHS:
            tech.append([e['t'], e['type']])
        elif e['kind'] == 'upgrade':
            tech.append([e['t'], e['name']])
        if e['kind'] in ('created', 'morphed') and e['type'] not in STRUCTURES:
            first_units.setdefault(e['type'], e['t'])
            made[next(ph for ph in PHASES if ph[0] <= e['t'] < ph[1])][e['type']] += 1
    return {'kind': 'build', 'p': player, 'structures': structures, 'tech': tech,
            'first_units': [[t, unit] for unit, t in sorted(first_units.items(), key=lambda kv: kv[1])],
            'made': [[a, b, dict(units.most_common())] for (a, b), units in made.items() if units]}


def derive(meta, events):
    """Condense raw unit-level events into the replay.jsonl records replay_report.py reads."""
    starts = {p: v.get('start') for p, v in meta.get('players', {}).items() if v.get('start')}
    halls = _townhalls(events)
    deaths = [e for e in events if e['kind'] == 'died' and e.get('killer_p') is not None]
    lost_structures = [{'kind': 'structure_lost', 't': d['t'], 'p': d['p'], 'type': d['type'], 'value': value(d['type']),
                        'where': where(d['x'], d['y'], d['t'], halls, starts)}
                       for d in deaths if d['type'] in STRUCTURES]
    return [*_samples(events), *_fights(deaths, halls, starts), *lost_structures, _build(events, 1), _build(events, 2)]


def write_replay_evidence(replay_path, output_dir, *, labels=None, result=None, activity=None, match_id=None):
    """Write replay.jsonl and digest.md into output_dir; return (paths, index_line)."""
    output_dir = Path(output_dir)
    meta, events = extract(replay_path, labels)
    records = derive(meta, events)
    replay_jsonl = output_dir / 'replay.jsonl'
    replay_jsonl.write_bytes(''.join(json.dumps(r, ensure_ascii=False, separators=(',', ':')) + '\n'
                                     for r in [meta, *records]).encode('utf-8'))
    game = Game(meta, records, result=result, activity=activity, match_id=match_id or output_dir.name)
    digest = output_dir / 'digest.md'
    digest.write_bytes(('\n'.join(game.digest()) + '\n').encode('utf-8'))
    return [replay_jsonl, digest], game.index_line()
