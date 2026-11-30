"""Tests for knapsack algorithms."""

import sys
import os
import random
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from core.models import Parcel
from core.knapsack import knapsack_dp, knapsack_brute_force


def test_dp_vs_brute_force_small():
    """DP and brute force should return the same optimal value on small inputs."""
    parcels = [
        Parcel("P01", 1, 5, 5, 4),
        Parcel("P02", 2, 3, 4, 6),
        Parcel("P03", 3, 8, 3, 12),
        Parcel("P04", 4, 6, 2, 18),
        Parcel("P05", 5, 4, 5, 3),
    ]
    capacity = 15

    chosen_dp, _, _, _, val_dp, wt_dp = knapsack_dp(parcels, capacity)
    chosen_bf, val_bf, wt_bf = knapsack_brute_force(parcels, capacity)

    assert val_dp == val_bf, f"DP value {val_dp} != BF value {val_bf}"
    assert wt_dp <= capacity
    assert wt_bf <= capacity


def test_dp_vs_brute_force_random():
    """DP matches brute force on several random instances (n<=15 for speed)."""
    rng = random.Random(42)
    for _ in range(10):
        n = rng.randint(3, 15)
        parcels = [
            Parcel(f"P{i}", i % 10, rng.randint(1, 10),
                   rng.randint(1, 5), rng.choice([2, 4, 8, 12, 24]))
            for i in range(n)
        ]
        capacity = rng.randint(5, 30)

        _, _, _, _, val_dp, _ = knapsack_dp(parcels, capacity)
        _, val_bf, _ = knapsack_brute_force(parcels, capacity)

        assert val_dp == val_bf, f"Mismatch for n={n}, cap={capacity}: DP={val_dp}, BF={val_bf}"


def test_empty_parcels():
    """No parcels -> zero value, zero weight."""
    chosen, not_loaded, dp, steps, val, wt = knapsack_dp([], capacity=40)
    assert val == 0
    assert wt == 0
    assert chosen == []


def test_zero_capacity():
    """Zero capacity -> nothing loaded."""
    parcels = [Parcel("P01", 1, 5, 5, 4)]
    chosen, not_loaded, dp, steps, val, wt = knapsack_dp(parcels, capacity=0)
    assert val == 0
    assert len(chosen) == 0
    assert len(not_loaded) == 1


def test_oversized_parcel():
    """A parcel heavier than capacity should not be chosen."""
    parcels = [Parcel("P01", 1, 50, 5, 4)]  # 50 kg > 40 kg
    chosen, not_loaded, dp, steps, val, wt = knapsack_dp(parcels, capacity=40)
    assert len(chosen) == 0
    assert len(not_loaded) == 1


def test_dp_table_dimensions():
    """DP table should be (n+1) x (W+1)."""
    parcels = [Parcel(f"P{i}", i, 3, 3, 10) for i in range(5)]
    _, _, dp, _, _, _ = knapsack_dp(parcels, capacity=20)
    assert len(dp) == 6      # n + 1
    assert len(dp[0]) == 21  # W + 1


def test_backtrack_steps_present():
    """Backtrack should produce at least one step per parcel."""
    parcels = [
        Parcel("P01", 1, 5, 5, 4),
        Parcel("P02", 2, 3, 4, 6),
    ]
    _, _, _, steps, _, _ = knapsack_dp(parcels, capacity=10)
    assert len(steps) == 2  # one decision per parcel
    # Each step should mention TAKE or SKIP
    for step in steps:
        assert "TAKE" in step or "SKIP" in step
