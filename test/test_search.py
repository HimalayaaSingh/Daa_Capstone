"""Tests for search algorithms."""

import sys
import os
import math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from core.models import Parcel
from core.search import linear_search, binary_search


def _make_parcels(n=8):
    """Create n parcels with IDs P01..P{n:02d}."""
    return [Parcel(f"P{i+1:02d}", i % 5, 3, 3, 10) for i in range(n)]


def test_linear_search_found():
    """Linear search finds an existing parcel."""
    parcels = _make_parcels()
    idx, trace, ops = linear_search(parcels, "P05")
    assert idx == 4
    assert ops > 0


def test_linear_search_not_found():
    """Linear search returns None for missing parcel."""
    parcels = _make_parcels()
    idx, trace, ops = linear_search(parcels, "P99")
    assert idx is None
    assert ops == 8  # checked all 8 parcels


def test_binary_search_found():
    """Binary search finds an existing parcel."""
    parcels = _make_parcels()
    idx, trace, ops = binary_search(parcels, "P05")
    assert idx is not None
    assert ops > 0


def test_binary_search_not_found():
    """Binary search returns None for missing parcel."""
    parcels = _make_parcels()
    idx, trace, ops = binary_search(parcels, "P99")
    assert idx is None


def test_op_count_linear_n8():
    """Linear search on n=8 worst case: exactly 8 comparisons."""
    parcels = _make_parcels(8)
    # Search for the last element
    _, _, ops = linear_search(parcels, "P08")
    assert ops == 8


def test_op_count_binary_n8():
    """Binary search on n=8: at most floor(log2(8))+1 = 4 comparisons."""
    parcels = _make_parcels(8)
    _, _, ops = binary_search(parcels, "P05")
    assert ops <= math.floor(math.log2(8)) + 1


def test_op_count_bubble_n8():
    """Bubble sort on n=8: exactly n(n-1)/2 = 28 comparisons."""
    from core.sorting import bubble_sort
    parcels = _make_parcels(8)
    counter = [0]
    bubble_sort(parcels, counter=counter)
    assert counter[0] == 28, f"Expected 28, got {counter[0]}"


def test_op_count_insertion_n8():
    """Insertion sort on n=8: worst case n(n-1)/2 = 28 comparisons."""
    from core.sorting import insertion_sort
    parcels = _make_parcels(8)
    counter = [0]
    insertion_sort(parcels, counter=counter)
    # Insertion sort does exactly n(n-1)/2 comparisons in worst case
    # but may do fewer if partially sorted; just check it's <= 28
    assert counter[0] <= 28, f"Expected <= 28, got {counter[0]}"


def test_linear_search_traces():
    """Linear search trace should show each comparison."""
    parcels = _make_parcels(4)
    _, trace, _ = linear_search(parcels, "P02")
    assert len(trace) >= 2  # at least the found step
    assert "FOUND" in trace[-1]


def test_binary_search_traces():
    """Binary search trace should show low/mid/high."""
    parcels = _make_parcels(8)
    _, trace, _ = binary_search(parcels, "P04")
    # Should mention low, mid, high
    assert any("low=" in t for t in trace)
    assert any("mid=" in t for t in trace)
