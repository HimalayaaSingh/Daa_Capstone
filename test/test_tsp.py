"""Tests for TSP algorithms."""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from core.tsp import nearest_neighbour_tour, brute_force_tour


def _simple_dist_matrix():
    """Create a simple distance matrix for 4 nodes (0=depot, 1,2,3=stops)."""
    return {
        0: {0: 0, 1: 10, 2: 20, 3: 15},
        1: {0: 10, 1: 0, 2: 25, 3: 30},
        2: {0: 20, 1: 25, 2: 0, 3: 12},
        3: {0: 15, 1: 30, 2: 12, 3: 0},
    }


def test_nn_starts_and_ends_at_depot():
    """NN tour must start and end at the depot."""
    dm = _simple_dist_matrix()
    tour, _ = nearest_neighbour_tour(dm, depot=0, stops=[1, 2, 3])
    assert tour[0] == 0, "Tour does not start at depot"
    assert tour[-1] == 0, "Tour does not end at depot"


def test_nn_visits_each_stop_once():
    """NN tour must visit each stop exactly once."""
    dm = _simple_dist_matrix()
    stops = [1, 2, 3]
    tour, _ = nearest_neighbour_tour(dm, depot=0, stops=stops)
    # Remove depot from start and end
    visited = tour[1:-1]
    assert set(visited) == set(stops), "Not all stops visited"
    assert len(visited) == len(stops), "Some stop visited more than once"


def test_nn_distance_calculated_correctly():
    """NN tour distance should match sum of leg distances."""
    dm = _simple_dist_matrix()
    tour, total = nearest_neighbour_tour(dm, depot=0, stops=[1, 2, 3])
    manual_total = sum(dm[tour[i]][tour[i+1]] for i in range(len(tour)-1))
    assert abs(total - manual_total) < 1e-9


def test_nn_at_least_optimal():
    """NN distance should be >= brute-force optimal distance."""
    dm = _simple_dist_matrix()
    stops = [1, 2, 3]
    _, nn_dist = nearest_neighbour_tour(dm, depot=0, stops=stops)
    _, opt_dist = brute_force_tour(dm, depot=0, stops=stops)
    assert nn_dist >= opt_dist - 1e-9, (
        f"NN distance {nn_dist} < optimal {opt_dist}"
    )


def test_brute_force_optimal():
    """Brute force should find the true minimum tour."""
    dm = _simple_dist_matrix()
    stops = [1, 2, 3]
    opt_tour, opt_dist = brute_force_tour(dm, depot=0, stops=stops)

    # Check all permutations manually
    import itertools
    best = float('inf')
    for perm in itertools.permutations(stops):
        d = dm[0][perm[0]]
        for i in range(len(perm)-1):
            d += dm[perm[i]][perm[i+1]]
        d += dm[perm[-1]][0]
        best = min(best, d)

    assert abs(opt_dist - best) < 1e-9


def test_empty_stops():
    """No stops -> tour is just [depot, depot] with distance 0."""
    dm = {0: {0: 0}}
    tour, dist = nearest_neighbour_tour(dm, depot=0, stops=[])
    assert tour == [0, 0]
    assert dist == 0.0


def test_single_stop():
    """Single stop -> depot -> stop -> depot."""
    dm = {0: {0: 0, 1: 5}, 1: {0: 5, 1: 0}}
    tour, dist = nearest_neighbour_tour(dm, depot=0, stops=[1])
    assert tour == [0, 1, 0]
    assert abs(dist - 10.0) < 1e-9
