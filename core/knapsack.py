"""
0/1 Knapsack via dynamic programming for parcel packing.

Builds a full 2D DP table, then backtracks to find chosen items.
Also includes a brute-force solver for correctness testing.
"""

from typing import List, Tuple, Optional
from core.models import Parcel


def knapsack_dp(
    parcels: List[Parcel],
    capacity: int = 40
) -> Tuple[List[Parcel], List[Parcel], List[List[int]], List[str], int, int]:
    """0/1 knapsack using bottom-up dynamic programming.

    Time complexity:  O(n * W) where n = number of parcels, W = capacity.
    Space complexity: O(n * W) for the full 2D table.

    Args:
        parcels: Available parcels to choose from.
        capacity: Maximum weight the van can carry (kg).

    Returns:
        (chosen, not_loaded, dp_table, steps, total_value, total_weight)
        - chosen: parcels selected for loading.
        - not_loaded: parcels that were not selected.
        - dp_table: full (n+1) x (W+1) table of optimal values.
        - steps: human-readable backtrack trace.
        - total_value: sum of values of chosen parcels.
        - total_weight: sum of weights of chosen parcels.
    """
    # Handle edge cases
    if capacity <= 0 or not parcels:
        return [], list(parcels), [[0] * (capacity + 1)], ["No items or zero capacity."], 0, 0

    n = len(parcels)
    w = capacity

    # Build the DP table
    # dp[i][j] = max value using first i parcels with capacity j
    dp = [[0] * (w + 1) for _ in range(n + 1)]

    for i in range(1, n + 1):
        parcel = parcels[i - 1]
        pv = parcel.value()
        pw = parcel.weight_kg
        for j in range(w + 1):
            # Option 1: don't include parcel i
            dp[i][j] = dp[i - 1][j]
            # Option 2: include parcel i if it fits
            if pw <= j and dp[i - 1][j - pw] + pv > dp[i][j]:
                dp[i][j] = dp[i - 1][j - pw] + pv

    # Backtrack through the table to find which parcels were chosen
    chosen_indices = set()
    steps = []
    remaining = w
    for i in range(n, 0, -1):
        if dp[i][remaining] != dp[i - 1][remaining]:
            # Parcel i was included
            parcel = parcels[i - 1]
            steps.append(
                f"Row {i}: dp[{i}][{remaining}]={dp[i][remaining]} != "
                f"dp[{i-1}][{remaining}]={dp[i-1][remaining]} -> "
                f"TAKE {parcel.id} (w={parcel.weight_kg}, v={parcel.value()})"
            )
            chosen_indices.add(i - 1)
            remaining -= parcel.weight_kg
        else:
            parcel = parcels[i - 1]
            steps.append(
                f"Row {i}: dp[{i}][{remaining}]={dp[i][remaining]} == "
                f"dp[{i-1}][{remaining}]={dp[i-1][remaining]} -> "
                f"SKIP {parcel.id}"
            )

    steps.reverse()

    chosen = [parcels[i] for i in range(n) if i in chosen_indices]
    not_loaded = [parcels[i] for i in range(n) if i not in chosen_indices]
    total_value = sum(p.value() for p in chosen)
    total_weight = sum(p.weight_kg for p in chosen)

    return chosen, not_loaded, dp, steps, total_value, total_weight


def knapsack_brute_force(
    parcels: List[Parcel],
    capacity: int = 40
) -> Tuple[List[Parcel], int, int]:
    """Brute-force 0/1 knapsack for correctness testing.

    Time complexity:  O(2^n * n) — tries every subset.
    Space complexity: O(n) for the current-best subset.

    Args:
        parcels: Available parcels.
        capacity: Maximum weight.

    Returns:
        (chosen, total_value, total_weight)
    """
    if capacity <= 0 or not parcels:
        return [], 0, 0

    n = len(parcels)
    best_value = 0
    best_mask = 0

    # Enumerate all 2^n subsets using a bitmask
    for mask in range(1 << n):
        total_w = 0
        total_v = 0
        for i in range(n):
            if mask & (1 << i):
                total_w += parcels[i].weight_kg
                total_v += parcels[i].value()
        if total_w <= capacity and total_v > best_value:
            best_value = total_v
            best_mask = mask

    chosen = [parcels[i] for i in range(n) if best_mask & (1 << i)]
    total_weight = sum(p.weight_kg for p in chosen)
    return chosen, best_value, total_weight
