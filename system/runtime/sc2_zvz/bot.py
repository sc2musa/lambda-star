"""Small ordinary-game Zerg bot; no debug commands or nonstandard start state."""
from __future__ import annotations

import traceback

from sc2.bot_ai import BotAI
from sc2.ids.ability_id import AbilityId
from sc2.ids.buff_id import BuffId
from sc2.ids.unit_typeid import UnitTypeId as U

from . import sc2_compat  # noqa: F401  (python-sc2 guard for ability ids newer than its table)
from .common import Events, expected_zerg_start, validate_ping
from .profiles import PROFILES


def ping_dict(response) -> dict:
    ping = response.ping
    return {field: getattr(ping, field) for field in ("game_version", "data_version", "data_build", "base_build")}


class MinimalZerg(BotAI):
    def __init__(self, slot: int, events: Events, game_step: int, stats_seconds: int, profile: str = "rush"):
        super().__init__()
        self.slot = slot
        self.events = events
        self.step_size = game_step
        self.stats_seconds = stats_seconds
        self.next_stats_at = 0.0
        self.attack_started = False
        self.profile = PROFILES[profile]
        self.receipt: dict = {"slot": slot, "termination": "not_started", "engineering_profile": self.profile.receipt()}

    async def on_start(self):
        try:
            self.client.game_step = self.step_size
            ping = ping_dict(await self.client.ping())
            self.receipt.update(player_id=self.player_id, ping=ping)
            self.events.emit("bot_start", slot=self.slot, player_id=self.player_id, ping=ping,
                             engineering_profile=self.profile.receipt())
            validate_ping(ping)
            start = {
                "game_loop": int(self.state.game_loop), "drones": self.workers.amount,
                "hatcheries": self.townhalls.amount, "overlords": self.units(U.OVERLORD).amount,
                "minerals": self.minerals, "vespene": self.vespene,
                "supply_used": self.supply_used, "supply_cap": self.supply_cap,
            }
            self.receipt["normal_start"] = start
            expected = expected_zerg_start()
            if not (0 <= start["game_loop"] <= self.step_size
                    and all(start[key] == expected[key] for key in
                            ("drones", "hatcheries", "overlords", "supply_used", "supply_cap"))):
                raise RuntimeError(f"Not the expected normal Zerg melee start: {start}")
            self.events.emit("normal_start_verified", slot=self.slot, **start)
        except Exception:
            self.receipt["exception"] = traceback.format_exc()
            self.events.emit("bot_exception", slot=self.slot, phase="on_start", detail=self.receipt["exception"])
            raise

    async def on_step(self, iteration: int):
        try:
            if self.time >= self.next_stats_at:
                self.events.emit(
                    "stats", slot=self.slot, player_id=self.player_id, iteration=iteration,
                    game_loop=int(self.state.game_loop), game_seconds=self.time,
                    minerals=self.minerals, vespene=self.vespene, supply_used=self.supply_used,
                    supply_cap=self.supply_cap, workers=self.workers.amount, larva=self.larva.amount,
                    zerglings=self.units(U.ZERGLING).amount, overlords=self.units(U.OVERLORD).amount,
                    hatcheries=self.townhalls.amount, pools=self.structures(U.SPAWNINGPOOL).amount,
                    queens=self.units(U.QUEEN).amount, profile=self.profile.name,
                    visible_enemy_units=self.enemy_units.amount,
                )
                self.next_stats_at = self.time + self.stats_seconds
            if iteration % 16 == 0:
                await self.distribute_workers()
            if iteration % 8 == 0:
                await self._queen_actions()
            await self._macro()
            lings = self.units(U.ZERGLING)
            tempo = getattr(self, 'tempo_observer', None)
            if tempo is not None:
                tempo.begin(self, iteration, lings)
            if lings.amount >= self.profile.attack_at_lings and not self.attack_started:
                self.attack_started = True
                self.events.emit("attack_started", slot=self.slot, game_seconds=self.time,
                                 zerglings=lings.amount, profile=self.profile.name)
            if self.attack_started and iteration % 8 == 0:
                enemies = self.enemy_units.filter(lambda unit: not unit.is_flying)
                structures = self.enemy_structures.filter(lambda unit: not unit.is_flying)
                for ling in lings:
                    if enemies:
                        target = enemies.closest_to(ling)
                    elif structures:
                        target = structures.closest_to(ling)
                    else:
                        target = self.enemy_start_locations[0]
                    if tempo is not None:
                        before = len(self.actions)
                    ling.attack(target)
                    if tempo is not None:
                        tempo.command(self, ling, target, tuple(self.actions[before:]))
            if tempo is not None:
                tempo.finish(self)
        except Exception:
            self.receipt["exception"] = traceback.format_exc()
            self.events.emit("bot_exception", slot=self.slot, phase="on_step", detail=self.receipt["exception"])
            raise

    async def _macro(self):
        profile = self.profile
        pools = self.structures(U.SPAWNINGPOOL)
        # Reserve pool minerals once this profile's worker threshold is reached.
        # In particular, the 12-pool profile does not first spend the pool bank on drones.
        if (self.townhalls and self.workers.amount >= profile.pool_at_workers
                and not pools and not self.already_pending(U.SPAWNINGPOOL)):
            if self.can_afford(U.SPAWNINGPOOL):
                near = self.townhalls.first.position.towards(self.game_info.map_center, 5)
                built = await self.build(U.SPAWNINGPOOL, near=near)
                if built:
                    self.events.emit("pool_ordered", slot=self.slot, profile=profile.name, game_seconds=self.time)
            return
        # At most one larva morph per decision step; never order the same larva twice.
        if self.larva and self.supply_left <= 3 and not self.already_pending(U.OVERLORD):
            if self.can_afford(U.OVERLORD):
                self.larva.sorted(key=lambda unit: unit.tag).first.train(U.OVERLORD)
                return
        desired_queens = min(profile.queen_cap, self.townhalls.amount)
        if (pools.ready and self.townhalls.ready.idle and self.supply_left >= 2
                and self.units(U.QUEEN).amount + self.already_pending(U.QUEEN) < desired_queens
                and (self.attack_started or self.units(U.ZERGLING).amount >= profile.queen_after_lings)):
            if self.can_afford(U.QUEEN):
                self.townhalls.ready.idle.first.train(U.QUEEN)
                self.events.emit("queen_ordered", slot=self.slot, profile=profile.name, game_seconds=self.time)
            return  # Reserve the queen's legal mineral cost before spending on larvae.
        if (pools.ready and self.workers.amount >= profile.expansion_at_workers
                and self.townhalls.amount + self.already_pending(U.HATCHERY) < profile.hatchery_cap
                and self.minerals >= profile.expansion_mineral_bank and self.can_afford(U.HATCHERY)):
            await self.expand_now()
            self.events.emit("expansion_attempt", slot=self.slot, profile=profile.name, game_seconds=self.time)
            return
        if self.larva and self.supply_left >= 1:
            larva = self.larva.sorted(key=lambda unit: unit.tag).first
            if self.workers.amount + self.already_pending(U.DRONE) < profile.worker_cap and self.can_afford(U.DRONE):
                larva.train(U.DRONE)
            elif pools.ready and self.can_afford(U.ZERGLING):
                larva.train(U.ZERGLING)

    async def _queen_actions(self):
        injected_this_step = set()
        for queen in self.units(U.QUEEN):
            candidates = self.townhalls.ready.filter(
                lambda hatch: not hatch.has_buff(BuffId.QUEENSPAWNLARVATIMER)
                and hatch.tag not in injected_this_step)
            if queen.energy >= 25 and candidates:
                abilities = await self.get_available_abilities(queen)
                if AbilityId.EFFECT_INJECTLARVA in abilities:
                    hatch = candidates.closest_to(queen)
                    queen(AbilityId.EFFECT_INJECTLARVA, hatch)
                    injected_this_step.add(hatch.tag)
                    self.events.emit("inject_ordered", slot=self.slot, profile=self.profile.name,
                                     game_seconds=self.time, queen_tag=queen.tag, hatchery_tag=hatch.tag)
                    continue
            nearby = self.enemy_units.filter(lambda unit: unit.distance_to(queen) < 10)
            if nearby:
                queen.attack(nearby.closest_to(queen))

    async def on_end(self, result):
        # Exact 7.3.0 private field is filled only from ResponseObservation.player_result
        # before leave(); never infer the other player's outcome from our own result.
        observed = {str(player): outcome.name for player, outcome in (self.client._game_result or {}).items()}
        termination = "normal" if observed else ("game_time_limit" if result.name == "Tie" else "exception")
        self.receipt.update(termination=termination, raw_callback_result=result.name, engine_results=observed,
                            last_bot_game_loop=int(self.state.game_loop))
        self.events.emit("bot_end", **self.receipt)
