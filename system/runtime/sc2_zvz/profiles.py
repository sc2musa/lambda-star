"""Fixed legal engineering opponents, solely for full-game integration checks."""
from dataclasses import asdict, dataclass


@dataclass(frozen=True)
class Profile:
    name: str
    revision: int
    worker_cap: int
    pool_at_workers: int
    attack_at_lings: int
    queen_cap: int
    queen_after_lings: int
    hatchery_cap: int
    expansion_at_workers: int
    expansion_mineral_bank: int

    def receipt(self) -> dict:
        return asdict(self)


PROFILES = {
    "rush": Profile("rush", 1, worker_cap=14, pool_at_workers=12, attack_at_lings=6,
                    queen_cap=1, queen_after_lings=6, hatchery_cap=1,
                    expansion_at_workers=14, expansion_mineral_bank=450),
    "economy": Profile("economy", 1, worker_cap=20, pool_at_workers=16, attack_at_lings=12,
                       queen_cap=2, queen_after_lings=0, hatchery_cap=2,
                       expansion_at_workers=18, expansion_mineral_bank=450),
}
