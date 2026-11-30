"""End-to-end test for the planning pipeline."""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from core.datasets import small_dataset
from core.planner import plan_trip


def test_plan_trip_small_dataset():
    """Full pipeline on the small dataset should produce valid results."""
    nodes, parcels, edges = small_dataset()
    result = plan_trip(nodes, parcels, edges, capacity=40)

    # Sorted parcels should have same count as input
    assert len(result.sorted_parcels) == len(parcels)

    # Chosen + not_loaded should equal total parcels
    assert len(result.chosen_parcels) + len(result.not_loaded) == len(parcels)

    # Weight should not exceed capacity
    assert result.total_weight <= 40

    # All chosen parcels should actually be from the input
    chosen_ids = {p.id for p in result.chosen_parcels}
    input_ids = {p.id for p in parcels}
    assert chosen_ids.issubset(input_ids)

    # Stops should be unique destination nodes of chosen parcels
    expected_stops = set(p.dest for p in result.chosen_parcels)
    assert set(result.stops) == expected_stops

    # Tour should start and end at depot
    assert result.nn_tour[0] == 0
    assert result.nn_tour[-1] == 0

    # Tour should visit every stop
    tour_stops = set(result.nn_tour[1:-1])
    assert tour_stops == expected_stops

    # Distance should be positive
    assert result.nn_distance > 0

    # DP table should exist
    assert len(result.dp_table) > 0
    assert len(result.dp_steps) > 0

    # Optimal tour should exist (small dataset has <= 9 stops)
    assert result.optimal_tour is not None
    assert result.optimal_distance is not None
    assert result.nn_distance >= result.optimal_distance - 1e-9

    # Leg distances should match tour legs
    assert len(result.leg_distances) == len(result.nn_tour) - 1


def test_plan_trip_zero_capacity():
    """Zero capacity should load nothing."""
    nodes, parcels, edges = small_dataset()
    result = plan_trip(nodes, parcels, edges, capacity=0)
    assert len(result.chosen_parcels) == 0
    assert result.total_weight == 0
    assert result.total_value == 0


def test_plan_trip_huge_capacity():
    """Very large capacity should load everything that fits."""
    nodes, parcels, edges = small_dataset()
    result = plan_trip(nodes, parcels, edges, capacity=1000)
    # Should load all parcels since capacity is huge
    assert len(result.chosen_parcels) == len(parcels)
