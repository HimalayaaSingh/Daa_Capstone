"""Tests for sorting algorithms."""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from core.models import Parcel
from core.sorting import merge_sort, bubble_sort, insertion_sort


def _make_parcels():
    """Create a test set of parcels with known ordering."""
    return [
        Parcel("P01", 1, 5, 3, 10),
        Parcel("P02", 2, 3, 5, 4),
        Parcel("P03", 3, 8, 2, 4),    # same deadline as P02 but lower priority
        Parcel("P04", 4, 6, 4, 8),
        Parcel("P05", 5, 4, 1, 12),
        Parcel("P06", 6, 7, 5, 6),
        Parcel("P07", 7, 2, 3, 10),   # same deadline as P01
        Parcel("P08", 8, 9, 4, 2),
    ]


def test_merge_sort_matches_sorted():
    """Merge sort result should match Python's sorted() with the same key."""
    parcels = _make_parcels()
    key = lambda p: (p.deadline_hours, -p.priority)
    result = merge_sort(parcels, key=key)
    expected = sorted(parcels, key=key)
    assert [p.id for p in result] == [p.id for p in expected]


def test_merge_sort_stability():
    """Merge sort must be stable: equal-key elements keep original order."""
    # P01 and P07 both have deadline=10, priority=3 (same key)
    parcels = _make_parcels()
    key = lambda p: (p.deadline_hours, -p.priority)
    result = merge_sort(parcels, key=key)
    # Find positions of P01 and P07 — P01 should come before P07 (stable)
    ids = [p.id for p in result]
    assert ids.index("P01") < ids.index("P07"), "Merge sort not stable for equal keys"


def test_merge_sort_vs_sorted_random():
    """Merge sort on random-ish data matches sorted()."""
    import random
    rng = random.Random(123)
    parcels = [
        Parcel(f"P{i:03d}", rng.randint(1, 10), rng.randint(1, 12),
               rng.randint(1, 5), rng.choice([2, 4, 6, 8, 12, 24]))
        for i in range(50)
    ]
    key = lambda p: (p.deadline_hours, -p.priority)
    result = merge_sort(parcels, key=key)
    expected = sorted(parcels, key=key)
    assert [p.id for p in result] == [p.id for p in expected]


def test_bubble_sort_matches_sorted():
    """Bubble sort produces the same order as sorted()."""
    parcels = _make_parcels()
    key = lambda p: (p.deadline_hours, -p.priority)
    result = bubble_sort(parcels, key=key)
    expected = sorted(parcels, key=key)
    assert [p.id for p in result] == [p.id for p in expected]


def test_insertion_sort_matches_sorted():
    """Insertion sort produces the same order as sorted()."""
    parcels = _make_parcels()
    key = lambda p: (p.deadline_hours, -p.priority)
    result = insertion_sort(parcels, key=key)
    expected = sorted(parcels, key=key)
    assert [p.id for p in result] == [p.id for p in expected]


def test_comparison_counter():
    """All sorts should count comparisons via the counter parameter."""
    parcels = _make_parcels()
    for sort_fn in [merge_sort, bubble_sort, insertion_sort]:
        counter = [0]
        sort_fn(parcels, counter=counter)
        assert counter[0] > 0, f"{sort_fn.__name__} did not count comparisons"


def test_empty_list():
    """Sorting an empty list returns an empty list."""
    for sort_fn in [merge_sort, bubble_sort, insertion_sort]:
        assert sort_fn([]) == []


def test_single_element():
    """Sorting a single-element list returns the same element."""
    p = Parcel("P01", 1, 5, 3, 10)
    for sort_fn in [merge_sort, bubble_sort, insertion_sort]:
        result = sort_fn([p])
        assert len(result) == 1
        assert result[0].id == "P01"
