"""
Travelling Salesman Problem approximation for delivery route planning.

Nearest-neighbour heuristic (greedy) and brute-force exact solver.
Both operate on a precomputed distance matrix from Dijkstra.

Note: The nearest-neighbour heuristic ignores parcel deadlines.
      It simply visits the closest unvisited stop at each step.
"""

import math
import itertools
from typing import List, Dict, Tuple, Optional
from core.graph import Graph


def nearest_neighbour_tour(
    dist_matrix: Dict[int, Dict[int, float]],
    depot: int,
    stops: List[int]
) -> Tuple[List[int], float]:
    """Nearest-neighbour TSP heuristic starting and ending at the depot.

    Time complexity:  O(s^2) where s = number of stops.
    Space complexity: O(s) for the tour and visited set.

    Greedy approach: at each step, go to the nearest unvisited stop.
    After visiting all stops, return to the depot.

    Args:
        dist_matrix: dist_matrix[i][j] = shortest-path distance from i to j.
        depot: Starting/ending node index (0).
        stops: List of unique destination node indices to visit.

    Returns:
        (tour, total_distance) where tour = [depot, s1, s2, ..., depot].
    """
    if not stops:
        return [depot, depot], 0.0

    unvisited = set(stops)
    tour = [depot]
    total = 0.0
    current = depot

    # Greedily pick the nearest unvisited stop
    while unvisited:
        nearest = None
        nearest_dist = math.inf
        for s in unvisited:
            d = dist_matrix[current][s]
            if d < nearest_dist:
                nearest_dist = d
                nearest = s
        tour.append(nearest)
        total += nearest_dist
        current = nearest
        unvisited.remove(nearest)

    # Return to depot
    total += dist_matrix[current][depot]
    tour.append(depot)
    return tour, total


def brute_force_tour(
    dist_matrix: Dict[int, Dict[int, float]],
    depot: int,
    stops: List[int]
) -> Tuple[List[int], float]:
    """Exact TSP solver by trying all permutations.

    Time complexity:  O(s! * s) — tries every ordering of stops.
    Space complexity: O(s) for the current permutation.

    Only practical for small numbers of stops (<= 9).

    Args:
        dist_matrix: Precomputed shortest-path distances.
        depot: Starting/ending node.
        stops: Nodes to visit.

    Returns:
        (best_tour, best_distance) — the optimal tour.
    """
    if not stops:
        return [depot, depot], 0.0

    best_tour = None
    best_dist = math.inf

    # Try every permutation of the stops
    for perm in itertools.permutations(stops):
        d = dist_matrix[depot][perm[0]]
        for i in range(len(perm) - 1):
            d += dist_matrix[perm[i]][perm[i + 1]]
        d += dist_matrix[perm[-1]][depot]

        if d < best_dist:
            best_dist = d
            best_tour = [depot] + list(perm) + [depot]

    return best_tour, best_dist


def expand_tour(
    tour: List[int],
    prev_matrix: Dict[int, Dict[int, Optional[int]]],
    graph: Graph
) -> Tuple[List[int], List[float]]:
    """Expand a high-level tour into a full node-by-node walk.

    Each leg (tour[i] -> tour[i+1]) is expanded using the shortest path
    found by Dijkstra (via prev_matrix).

    Time complexity:  O(T * V) where T = tour length, V = nodes in graph.
    Space complexity: O(total path length).

    Args:
        tour: High-level tour as [depot, stop1, stop2, ..., depot].
        prev_matrix: prev_matrix[source] = prev dict from Dijkstra at source.
        graph: The road graph (for backtrack_path).

    Returns:
        (expanded, leg_distances) where:
        - expanded: full list of node indices in walk order.
        - leg_distances: distance of each leg.
    """
    expanded = []
    leg_distances = []

    for i in range(len(tour) - 1):
        src = tour[i]
        dst = tour[i + 1]
        path, _ = graph.backtrack_path(prev_matrix[src], dst)
        leg_dist = 0.0
        for j in range(len(path) - 1):
            leg_dist += _edge_weight(graph, path[j], path[j + 1])

        leg_distances.append(leg_dist)

        # Avoid duplicating the junction node between legs
        if i == 0:
            expanded.extend(path)
        else:
            expanded.extend(path[1:])

    return expanded, leg_distances


def _edge_weight(graph: Graph, u: int, v: int) -> float:
    """Look up the weight of edge (u, v) in the graph."""
    for neighbor, w in graph.adj[u]:
        if neighbor == v:
            return w
    return math.inf
