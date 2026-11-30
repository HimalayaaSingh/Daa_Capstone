"""
Full planning pipeline for Mini-Courier Planner.

Orchestrates sorting -> knapsack -> graph construction -> Dijkstra ->
TSP approximation into a single plan_trip() call.
"""

from typing import List, Tuple, Optional, Dict
from core.models import Parcel, Node, PlanResult
from core.sorting import merge_sort
from core.knapsack import knapsack_dp
from core.graph import Graph
from core.tsp import nearest_neighbour_tour, brute_force_tour, expand_tour


def plan_trip(
    nodes: List[Node],
    parcels: List[Parcel],
    edges: List[Tuple[int, int]],
    capacity: int = 40,
    depot: int = 0
) -> PlanResult:
    """Run the complete delivery planning pipeline.

    Steps:
    1. Sort parcels by deadline (asc) then priority (desc) using merge sort.
    2. Pack parcels into the van using 0/1 knapsack DP.
    3. Build the road graph and compute shortest paths from depot + all stops.
    4. Find a delivery tour using nearest-neighbour TSP heuristic.
    5. If stops <= 9, also compute the optimal tour via brute force.
    6. Expand the tour into a full node-by-node walk.

    Time complexity:  O(n log n + n*W + (V+E) log V * S + S! * S)
                      where n=parcels, W=capacity, V=nodes, E=edges, S=stops.
    Space complexity: O(n*W + V^2 + S!)

    Args:
        nodes: Graph nodes (index 0 = depot).
        parcels: All available parcels.
        edges: Road connections as (u, v) pairs.
        capacity: Van weight capacity in kg.
        depot: Depot node index.

    Returns:
        PlanResult with all pipeline outputs.
    """
    # Step 1: Sort parcels by deadline ascending, priority descending
    sorted_parcels = merge_sort(parcels)

    # Step 2: Knapsack packing
    chosen, not_loaded, dp_table, dp_steps, total_value, total_weight = knapsack_dp(
        sorted_parcels, capacity
    )

    # Step 3: Build graph
    graph = Graph(nodes)
    for u, v in edges:
        graph.add_edge(u, v)

    # Identify unique stops (destinations of chosen parcels)
    stops = list(set(p.dest for p in chosen))
    stops.sort()

    # Step 4: Run Dijkstra from depot and every stop
    sources = [depot] + stops
    dist_matrix: Dict[int, Dict[int, float]] = {}
    prev_matrix: Dict[int, Dict[int, Optional[int]]] = {}

    for src in sources:
        dist, prev = graph.dijkstra(src)
        dist_matrix[src] = dist
        prev_matrix[src] = prev

    # Step 5: Nearest-neighbour tour
    nn_tour, nn_distance = nearest_neighbour_tour(dist_matrix, depot, stops)

    # Step 6: Brute-force optimal tour if stops are few enough
    optimal_tour = None
    optimal_distance = None
    if 0 < len(stops) <= 9:
        optimal_tour, optimal_distance = brute_force_tour(dist_matrix, depot, stops)

    # Step 7: Expand tour into full node-by-node walk
    nn_expanded, leg_distances = expand_tour(nn_tour, prev_matrix, graph)

    return PlanResult(
        sorted_parcels=sorted_parcels,
        chosen_parcels=chosen,
        not_loaded=not_loaded,
        dp_table=dp_table,
        dp_steps=dp_steps,
        total_value=total_value,
        total_weight=total_weight,
        capacity=capacity,
        stops=stops,
        dist_matrix=dist_matrix,
        prev_matrix=prev_matrix,
        nn_tour=nn_tour,
        nn_tour_expanded=nn_expanded,
        nn_distance=nn_distance,
        optimal_tour=optimal_tour,
        optimal_distance=optimal_distance,
        leg_distances=leg_distances,
    )
