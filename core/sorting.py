"""
Sorting algorithms for parcel prioritization.

Provides merge_sort (primary), bubble_sort and insertion_sort (benchmarks).
All sorts are comparison-based and accept an optional counter callback.
Default key: deadline ascending, then priority descending (higher = more urgent).
"""

from typing import List, Callable, Optional, Tuple
from core.models import Parcel


def _default_key(p: Parcel) -> Tuple[int, int]:
    """Sort key: deadline ascending, priority descending (negate for desc)."""
    return (p.deadline_hours, -p.priority)


def merge_sort(
    parcels: List[Parcel],
    key: Optional[Callable] = None,
    counter: Optional[List[int]] = None
) -> List[Parcel]:
    """Stable merge sort on a list of parcels.

    Time complexity:  O(n log n) — always.
    Space complexity: O(n) — temporary arrays during merge.

    Args:
        parcels: List to sort (not modified in place).
        key: Comparison key function. Defaults to (deadline asc, priority desc).
        counter: If provided, counter[0] is incremented on each comparison.

    Returns:
        A new sorted list.
    """
    if key is None:
        key = _default_key

    # Base case: a list of 0 or 1 elements is already sorted
    if len(parcels) <= 1:
        return list(parcels)

    # Split the list into two halves
    mid = len(parcels) // 2
    left = merge_sort(parcels[:mid], key, counter)
    right = merge_sort(parcels[mid:], key, counter)

    # Merge the two sorted halves
    merged = []
    i = j = 0
    while i < len(left) and j < len(right):
        if counter is not None:
            counter[0] += 1
        # Use <= for stability: equal elements keep their original order
        if key(left[i]) <= key(right[j]):
            merged.append(left[i])
            i += 1
        else:
            merged.append(right[j])
            j += 1

    # Append any remaining elements
    merged.extend(left[i:])
    merged.extend(right[j:])
    return merged


def bubble_sort(
    parcels: List[Parcel],
    key: Optional[Callable] = None,
    counter: Optional[List[int]] = None
) -> List[Parcel]:
    """Bubble sort (for benchmark comparison only).

    Time complexity:  O(n^2) — always performs n(n-1)/2 comparisons.
    Space complexity: O(n) — works on a copy.

    Args:
        parcels: List to sort (not modified in place).
        key: Comparison key function.
        counter: If provided, counter[0] is incremented on each comparison.

    Returns:
        A new sorted list.
    """
    if key is None:
        key = _default_key

    arr = list(parcels)
    n = len(arr)

    # Repeatedly pass through the list, swapping adjacent out-of-order elements
    for i in range(n):
        for j in range(0, n - 1 - i):
            if counter is not None:
                counter[0] += 1
            if key(arr[j]) > key(arr[j + 1]):
                arr[j], arr[j + 1] = arr[j + 1], arr[j]

    return arr


def insertion_sort(
    parcels: List[Parcel],
    key: Optional[Callable] = None,
    counter: Optional[List[int]] = None
) -> List[Parcel]:
    """Insertion sort (for benchmark comparison only).

    Time complexity:  O(n^2) worst/average, O(n) best (already sorted).
                      Worst-case comparisons: n(n-1)/2.
    Space complexity: O(n) — works on a copy.

    Args:
        parcels: List to sort (not modified in place).
        key: Comparison key function.
        counter: If provided, counter[0] is incremented on each comparison.

    Returns:
        A new sorted list.
    """
    if key is None:
        key = _default_key

    arr = list(parcels)
    n = len(arr)

    # Insert each element into its correct position in the sorted prefix
    for i in range(1, n):
        current = arr[i]
        current_key = key(current)
        j = i - 1
        while j >= 0:
            if counter is not None:
                counter[0] += 1
            if key(arr[j]) > current_key:
                arr[j + 1] = arr[j]
                j -= 1
            else:
                break
        arr[j + 1] = current

    return arr
