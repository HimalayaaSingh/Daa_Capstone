"""
Data models for Mini-Courier Planner.

Defines Parcel and Node (location) dataclasses used throughout the project.
"""

from dataclasses import dataclass, field
from typing import List, Dict, Tuple, Optional


@dataclass
class Parcel:
    """A delivery parcel.

    Attributes:
        id: Unique parcel identifier (string like "P01").
        dest: Destination node index in the graph.
        weight_kg: Weight in kilograms (positive integer).
        priority: Urgency level 1 (lowest) to 5 (highest).
        deadline_hours: Hours from now by which the parcel should arrive.
    """
    id: str
    dest: int
    weight_kg: int
    priority: int
    deadline_hours: int

    def value(self) -> int:
        """Knapsack value: priority*10 + max(0, 24 - deadline_h)//4.

        Higher priority and tighter deadlines yield higher value.

        Time complexity: O(1)
        Space complexity: O(1)
        """
        return self.priority * 10 + max(0, 24 - self.deadline_hours) // 4


@dataclass
class Node:
    """A location on the delivery graph.

    Attributes:
        index: Integer index (0 = depot).
        name: Human-readable place name.
        lat: Latitude in decimal degrees.
        lon: Longitude in decimal degrees.
    """
    index: int
    name: str
    lat: float
    lon: float


@dataclass
class PlanResult:
    """Output of the full planning pipeline.

    Attributes:
        sorted_parcels: Parcels after merge-sort by deadline/priority.
        chosen_parcels: Parcels selected by knapsack.
        not_loaded: Parcels that did not fit.
        dp_table: The full 2D DP table from knapsack.
        dp_steps: Step-by-step backtrack trace from the DP table.
        total_value: Sum of values of chosen parcels.
        total_weight: Sum of weights of chosen parcels.
        capacity: Van capacity used.
        stops: Unique destination nodes to visit (not including depot).
        dist_matrix: dist_matrix[i][j] = shortest distance from node i to j.
        prev_matrix: prev_matrix[i] = prev dict from Dijkstra rooted at i.
        nn_tour: Nearest-neighbour tour as list of node indices.
        nn_tour_expanded: Full node-by-node walk with intermediate nodes.
        nn_distance: Total tour distance in km.
        optimal_tour: Brute-force optimal tour (if stops <= 9), else None.
        optimal_distance: Optimal tour distance (if computed), else None.
        leg_distances: Distance of each leg in the tour.
    """
    sorted_parcels: List[Parcel]
    chosen_parcels: List[Parcel]
    not_loaded: List[Parcel]
    dp_table: List[List[int]]
    dp_steps: List[str]
    total_value: int
    total_weight: int
    capacity: int
    stops: List[int]
    dist_matrix: Dict[int, Dict[int, float]]
    prev_matrix: Dict[int, Dict[int, Optional[int]]]
    nn_tour: List[int]
    nn_tour_expanded: List[int]
    nn_distance: float
    optimal_tour: Optional[List[int]]
    optimal_distance: Optional[float]
    leg_distances: List[float]
