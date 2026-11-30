"""
Search algorithms for parcel lookup.

Linear search and binary search by parcel ID.
Both return the index, a step-by-step trace, and a comparison count.
"""

from typing import List, Tuple, Optional
from core.models import Parcel
from core.sorting import merge_sort


def linear_search(
    parcels: List[Parcel],
    target_id: str
) -> Tuple[Optional[int], List[str], int]:
    """Linear search for a parcel by ID.

    Time complexity:  O(n) — scans every element in the worst case.
    Space complexity: O(1) extra (trace list excluded).

    Args:
        parcels: List of parcels to search.
        target_id: The parcel ID to find.

    Returns:
        (index, trace, comparisons) where:
        - index: position in the list, or None if not found.
        - trace: list of step descriptions.
        - comparisons: number of comparisons made.
    """
    trace = []
    comparisons = 0

    for i, p in enumerate(parcels):
        comparisons += 1
        trace.append(f"Step {comparisons}: Compare parcels[{i}].id='{p.id}' with '{target_id}'")
        if p.id == target_id:
            trace.append(f"  -> FOUND at index {i}")
            return i, trace, comparisons

    trace.append(f"  -> NOT FOUND after {comparisons} comparisons")
    return None, trace, comparisons


def binary_search(
    parcels: List[Parcel],
    target_id: str
) -> Tuple[Optional[int], List[str], int]:
    """Binary search for a parcel by ID on a sorted copy.

    First sorts the parcels by ID using merge_sort, then performs
    binary search on the sorted array.

    Time complexity:  O(n log n) for sorting + O(log n) for search.
    Space complexity: O(n) for the sorted copy.

    Args:
        parcels: List of parcels (need not be sorted).
        target_id: The parcel ID to find.

    Returns:
        (index_in_sorted, trace, comparisons) where:
        - index_in_sorted: position in the sorted list, or None.
        - trace: list of step descriptions showing low/mid/high.
        - comparisons: number of comparisons in the search phase.
    """
    # Sort a copy by parcel ID using merge_sort
    sorted_parcels = merge_sort(parcels, key=lambda p: p.id)

    trace = []
    comparisons = 0
    low = 0
    high = len(sorted_parcels) - 1

    while low <= high:
        mid = (low + high) // 2
        comparisons += 1
        mid_id = sorted_parcels[mid].id

        trace.append(
            f"Step {comparisons}: low={low}, mid={mid}, high={high} | "
            f"parcels[{mid}].id='{mid_id}' vs '{target_id}'"
        )

        if mid_id == target_id:
            trace.append(f"  -> FOUND at index {mid} (in sorted order)")
            return mid, trace, comparisons
        elif mid_id < target_id:
            trace.append(f"  -> '{mid_id}' < '{target_id}', search right half")
            low = mid + 1
        else:
            trace.append(f"  -> '{mid_id}' > '{target_id}', search left half")
            high = mid - 1

    trace.append(f"  -> NOT FOUND after {comparisons} comparisons")
    return None, trace, comparisons
