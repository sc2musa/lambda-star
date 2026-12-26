"""Seed sets. Evolution games (paired comparison, self-play, league, diagnostic validation) never use the
held-out evaluation range, so final win rates come from games no Planner/Coding/Critic call has seen.

Every computer game is a deterministic function of its seed (runs/ shows identical tick and command counts
for the same policy and seed across six batches), so a reused seed replays the same game rather than adding
a sample. Report final results on fresh held-out seeds, one game per seed.
"""
from .storage import require

# [low, high): seeds 900,000,000-999,999,999 are reserved for final evaluation batches.
HELDOUT_SEED_RANGE = (900_000_000, 1_000_000_000)


def is_heldout(seed):
    return HELDOUT_SEED_RANGE[0] <= seed < HELDOUT_SEED_RANGE[1]


def require_training_seeds(seeds, what='Evolution games'):
    leaked = sorted(seed for seed in seeds if is_heldout(seed))
    require(not leaked, f'{what} may not use held-out evaluation seeds '
                        f'[{HELDOUT_SEED_RANGE[0]}, {HELDOUT_SEED_RANGE[1]}): {leaked[:5]}')


def seed_set(seeds):
    """'heldout' when every seed is in the reserved range, 'training' when none is, else 'mixed'."""
    flags = {is_heldout(seed) for seed in seeds}
    return 'heldout' if flags == {True} else 'training' if flags == {False} else 'mixed'
