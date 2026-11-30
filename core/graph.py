"""
Graph representation and shortest-path algorithms.

Adjacency-list graph with haversine edge weights.
Dijkstra's algorithm using a min-heap for single-source shortest paths.
"""

import math
import heapq
from typing import List, Dict, Tuple, Optional
from core.models import Node


def haversine(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """Great-circle distance between two points on Earth in kilometres.

    Time complexity:  O(1)
    Space complexity: O(1)

    Uses the haversine formula with Earth radius = 6371 km.
    """
    R = 6371.0
    dlat = math.radians(lat2 - lat1)
    dlon = math.radians(lon2 - lon1)
    a = (math.sin(dlat / 2) ** 2 +
         math.cos(math.radians(lat1)) * math.cos(math.radians(lat2)) *
         math.sin(dlon / 2) ** 2)
    return R * 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))


class Graph:
    """Weighted undirected graph using an adjacency list.

    Nodes are identified by integer indices. Edge weights are haversine
    distances in km computed from the nodes' lat/lon coordinates.

    Space complexity: O(V + E) where V = nodes, E = edges.
    """

    def __init__(self, nodes: List[Node]):
        """Initialize the graph with a list of nodes and no edges.

        Args:
            nodes: List of Node objects. Node indices must match list positions.
        """
        self.nodes = {n.index: n for n in nodes}
        self.adj: Dict[int, List[Tuple[int, float]]] = {n.index: [] for n in nodes}

    def add_edge(self, u: int, v: int) -> float:
        """Add an undirected edge between nodes u and v.

        Weight is the haversine distance between their coordinates.

        Time complexity: O(1)

        Returns:
            The edge weight in km.
        """
        nu, nv = self.nodes[u], self.nodes[v]
        w = haversine(nu.lat, nu.lon, nv.lat, nv.lon)
        self.adj[u].append((v, w))
        self.adj[v].append((u, w))
        return w

    def dijkstra(self, source: int) -> Tuple[Dict[int, float], Dict[int, Optional[int]]]:
        """Single-source shortest paths using Dijkstra with a min-heap.

        Time complexity:  O((V + E) log V) with a binary heap.
        Space complexity: O(V) for dist and prev arrays.

        Args:
            source: Starting node index.

        Returns:
            (dist, prev) where:
            - dist[v] = shortest distance from source to v.
            - prev[v] = predecessor of v on the shortest path (None for source).
        """
        dist: Dict[int, float] = {v: math.inf for v in self.adj}
        prev: Dict[int, Optional[int]] = {v: None for v in self.adj}
        dist[source] = 0.0

        # Min-heap entries: (distance, node_index)
        heap = [(0.0, source)]

        while heap:
            d, u = heapq.heappop(heap)

            # Skip stale entries — we already found a shorter path
            if d > dist[u]:
                continue

            # Relax each neighbour
            for v, w in self.adj[u]:
                new_dist = d + w
                if new_dist < dist[v]:
                    dist[v] = new_dist
                    prev[v] = u
                    heapq.heappush(heap, (new_dist, v))

        return dist, prev

    def backtrack_path(self, prev: Dict[int, Optional[int]], target: int) -> Tuple[List[int], str]:
        """Reconstruct the shortest path from source to target using prev[].

        Time complexity:  O(V) worst case (path length).
        Space complexity: O(V) for the path list.

        Args:
            prev: Predecessor dictionary from dijkstra().
            target: Destination node index.

        Returns:
            (path, trace) where:
            - path: list of node indices from source to target.
            - trace: string like "5 <- 2 <- 3 <- 0" (target first).
        """
        path = []
        current = target

        # Walk backwards from target to source using prev pointers
        while current is not None:
            path.append(current)
            current = prev[current]

        path.reverse()

        # Build the trace string in target-first order
        trace = " <- ".join(str(n) for n in reversed(path))
        return path, trace
