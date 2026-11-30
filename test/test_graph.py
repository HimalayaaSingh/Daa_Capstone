"""Tests for graph and Dijkstra algorithms."""

import sys
import os
import math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from core.models import Node
from core.graph import Graph, haversine


def _make_test_graph():
    """Create a small test graph with known structure."""
    nodes = [
        Node(0, "A", 30.6680, 76.8078),
        Node(1, "B", 30.7415, 76.7791),
        Node(2, "C", 30.7059, 76.8018),
        Node(3, "D", 30.7640, 76.7764),
        Node(4, "E", 30.7046, 76.7179),
    ]
    graph = Graph(nodes)
    graph.add_edge(0, 1)
    graph.add_edge(0, 2)
    graph.add_edge(1, 2)
    graph.add_edge(1, 3)
    graph.add_edge(2, 4)
    graph.add_edge(3, 4)
    return graph, nodes


def _bellman_ford(graph, source):
    """Reference Bellman-Ford for testing Dijkstra correctness.

    Time complexity: O(V * E)
    """
    dist = {v: math.inf for v in graph.adj}
    dist[source] = 0.0
    prev = {v: None for v in graph.adj}
    V = len(graph.adj)

    # Relax all edges V-1 times
    for _ in range(V - 1):
        for u in graph.adj:
            for v, w in graph.adj[u]:
                if dist[u] + w < dist[v]:
                    dist[v] = dist[u] + w
                    prev[v] = u

    return dist, prev


def test_dijkstra_vs_bellman_ford():
    """Dijkstra distances should match Bellman-Ford on a graph with positive weights."""
    graph, _ = _make_test_graph()

    for source in range(5):
        d_dijk, _ = graph.dijkstra(source)
        d_bf, _ = _bellman_ford(graph, source)

        for v in graph.adj:
            assert abs(d_dijk[v] - d_bf[v]) < 1e-6, (
                f"Mismatch at source={source}, target={v}: "
                f"Dijkstra={d_dijk[v]:.6f}, BF={d_bf[v]:.6f}"
            )


def test_backtrack_path_weights():
    """Sum of edge weights along the backtracked path should equal dist[target]."""
    graph, _ = _make_test_graph()
    dist, prev = graph.dijkstra(0)

    for target in range(1, 5):
        path, trace = graph.backtrack_path(prev, target)

        # Sum edge weights along the path
        path_weight = 0.0
        for i in range(len(path) - 1):
            u, v = path[i], path[i + 1]
            # Find edge weight
            for neighbor, w in graph.adj[u]:
                if neighbor == v:
                    path_weight += w
                    break

        assert abs(path_weight - dist[target]) < 1e-6, (
            f"Path weight {path_weight:.6f} != dist[{target}] = {dist[target]:.6f}"
        )


def test_backtrack_trace_format():
    """Trace string should be in 'target <- ... <- source' format."""
    graph, _ = _make_test_graph()
    _, prev = graph.dijkstra(0)
    path, trace = graph.backtrack_path(prev, 3)

    # Trace should contain '<-' separators
    assert "<-" in trace
    # First number in trace should be the target
    parts = [int(x.strip()) for x in trace.split("<-")]
    assert parts[0] == 3
    # Last number should be the source
    assert parts[-1] == 0


def test_dijkstra_source_distance_zero():
    """Distance from source to itself should be 0."""
    graph, _ = _make_test_graph()
    dist, _ = graph.dijkstra(0)
    assert dist[0] == 0.0


def test_haversine_same_point():
    """Haversine of a point to itself should be 0."""
    assert haversine(30.0, 76.0, 30.0, 76.0) == 0.0


def test_haversine_known_distance():
    """Test haversine against a known approximate distance."""
    # Chandigarh to Delhi is roughly 240-260 km
    d = haversine(30.7333, 76.7794, 28.6139, 77.2090)
    assert 230 < d < 270, f"Chandigarh-Delhi distance {d:.1f} km seems wrong"
