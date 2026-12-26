"""Compact navigation index derived from legal observations, never a strength score."""
from collections import Counter
from math import hypot


# Current project is ZvZ. Track its mobile combat types, excluding Queens,
# workers, scouts/Overlords and detectors. Membership is explicit in the output.
COMBAT_TYPES = {9, 105, 107, 108, 109, 110, 111, 112, 114, 489, 502, 503, 688}


def distance(a, b):
    return hypot(a['x'] - b['x'], a['y'] - b['y'])


class ArmyActivity:
    def __init__(self):
        self.samples = []
        self.last_sample = None
        self.last_signature = None
        self.waiting = {}
        self.longest_wait = None
        self.peak_forward = 0
        self.first_crossing = None

    def observe(self, obs, state, line):
        # state is the latest logged policy state (every few game seconds), or None.
        terrain = obs.get('map', {})
        start, enemies = terrain.get('start'), terrain.get('enemy_starts', [])
        if not start or not enemies:
            return
        now = obs['game_seconds']
        army = [u for u in obs['own_units'] if u['tag'] > 0
                and u['unit_type'] in COMBAT_TYPES and u.get('build_progress', 1) >= 1]
        enemy_start = min(enemies, key=lambda p: distance(p, start))
        forward = [u for u in army if distance(u, enemy_start) < distance(u, start)]
        self.peak_forward = max(self.peak_forward, len(forward))
        if len(forward) >= 12 and self.first_crossing is None:
            self.first_crossing = now
        roles = state.get('roles', {}) if isinstance(state, dict) else {}
        reinforcing = {u['tag'] for u in army if roles.get(str(u['tag'])) == 'reinforcement'}
        self.waiting = {tag: since for tag, since in self.waiting.items() if tag in reinforcing}
        for tag in reinforcing:
            self.waiting.setdefault(tag, now)
            age = now - self.waiting[tag]
            if self.longest_wait is None or age > self.longest_wait['seconds']:
                self.longest_wait = {'tag': tag, 'since': self.waiting[tag],
                                     'until': now, 'seconds': age, 'trace_line': line}
        signature = (state.get('mode'), state.get('reason')) if isinstance(state, dict) else (None, None)
        # Sampling reduces duplicate presentation, not policy execution or stored
        # evidence. Every original tick remains available in the full trace.
        if self.last_sample is not None and now - self.last_sample < 5 and signature == self.last_signature:
            return
        self.last_sample, self.last_signature = now, signature
        members = []
        for u in army:
            members.append({**{key: u.get(key) for key in ('tag', 'unit_type', 'x', 'y', 'health', 'health_max', 'orders')},
                            'role': roles.get(str(u['tag'])),
                            'reinforcement_seconds': round(now - self.waiting[u['tag']], 3)
                            if u['tag'] in self.waiting else None})
        sample = {'game_seconds': now, 'game_loop': obs['game_loop'], 'trace_line': line,
                  'army_count': len(army), 'army_in_enemy_half': len(forward),
                  'type_counts': dict(Counter(str(u['unit_type']) for u in army)),
                  'minerals': obs['minerals'], 'vespene': obs['vespene'],
                  'mode': signature[0], 'reason': signature[1], 'members': members}
        if isinstance(state, dict):
            sample['policy_state'] = {key: state.get(key) for key in (
                'core', 'reinforcement', 'rally', 'objective', 'waypoint', 'waypoint_at',
                'waypoint_reached_at', 'advance_at', 'advance_stalls', 'cohesion_hold_at',
                'cohesion_hold_point', 'offense', 'launch_metrics', 'waves', 'reinforcement_history',
                'march_progress', 'cohesion_episode', 'hold_usage', 'route_cursor',
                'movement_recovery', 'air_rendezvous', 'encounter')}
        self.samples.append(sample)

    def summary(self):
        return {'tracked_unit_types': sorted(COMBAT_TYPES), 'peak_army_in_enemy_half': self.peak_forward,
                'first_twelve_army_in_enemy_half_seconds': self.first_crossing,
                'longest_observed_reinforcement_role': self.longest_wait,
                'interpretation': 'Counts/positions are observed; role/cohort labels are policy state. '
                'Long reinforcement membership is a diagnostic lead, not proof of blocked pathing. '
                'These samples do not establish damage, combat success or engine outcome.'}
