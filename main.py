"""
Mini-Courier Planner — Main entry point.

Modes:
  python main.py              -> Launch GUI
  python main.py --cli        -> Run full pipeline in terminal
  python main.py --benchmark  -> Run benchmarks and save results

Capstone project for Design & Analysis of Algorithms (ETCCDA302).
Prepared by Himalaya.
"""

import sys
import os

# Ensure project root is on the path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))


def run_cli():
    """Run the full planning pipeline and print results to the terminal."""
    from core.datasets import small_dataset
    from core.planner import plan_trip
    from core.search import linear_search, binary_search

    print("=" * 70)
    print("  MINI-COURIER PLANNER — CLI Mode")
    print("  Prepared by Himalaya")
    print("=" * 70)

    nodes, parcels, edges = small_dataset()

    print(f"\n--- DATASET: {len(nodes)} nodes, {len(parcels)} parcels ---")
    for p in parcels:
        print(f"  {p.id}: dest={p.dest}, wt={p.weight_kg}kg, "
              f"pri={p.priority}, deadline={p.deadline_hours}h, val={p.value()}")

    print(f"\n--- PLANNING (capacity=40 kg) ---")
    result = plan_trip(nodes, parcels, edges, capacity=40)

    # Sorted parcels
    print(f"\n--- STEP 1: SORTED PARCELS (deadline asc, priority desc) ---")
    for p in result.sorted_parcels:
        print(f"  {p.id}: deadline={p.deadline_hours}h, priority={p.priority}, "
              f"wt={p.weight_kg}kg, val={p.value()}")

    # Knapsack
    print(f"\n--- STEP 2: KNAPSACK PACKING ---")
    print(f"  Capacity: {result.capacity} kg")
    print(f"  Total value: {result.total_value}")
    print(f"  Total weight: {result.total_weight} kg")
    print(f"  Loaded ({len(result.chosen_parcels)}):")
    for p in result.chosen_parcels:
        print(f"    {p.id}: dest={p.dest}, wt={p.weight_kg}kg, val={p.value()}")
    print(f"  Not loaded ({len(result.not_loaded)}):")
    for p in result.not_loaded:
        print(f"    {p.id}: dest={p.dest}, wt={p.weight_kg}kg, val={p.value()}")
    print(f"\n  DP Backtrack Steps:")
    for step in result.dp_steps:
        print(f"    {step}")

    # Shortest paths
    print(f"\n--- STEP 3: SHORTEST PATHS (Dijkstra from depot) ---")
    depot_dist = result.dist_matrix[0]
    depot_prev = result.prev_matrix[0]
    from core.graph import Graph
    graph = Graph(nodes)
    for u, v in edges:
        graph.add_edge(u, v)

    for stop in result.stops:
        path, trace = graph.backtrack_path(depot_prev, stop)
        node_name = nodes[stop].name if stop < len(nodes) else f"Node {stop}"
        print(f"  To {node_name} (node {stop}): {depot_dist[stop]:.2f} km")
        print(f"    Path: {' -> '.join(str(n) for n in path)}")
        print(f"    Trace: {trace}")

    # Route
    print(f"\n--- STEP 4: DELIVERY ROUTE (Nearest Neighbour) ---")
    tour_names = []
    for n in result.nn_tour:
        node_name = nodes[n].name if n < len(nodes) else f"Node {n}"
        tour_names.append(f"{node_name}({n})")
    print(f"  Tour: {' -> '.join(tour_names)}")
    print(f"  Total distance: {result.nn_distance:.2f} km")
    for i, (leg_d) in enumerate(result.leg_distances):
        print(f"    Leg {i+1}: node {result.nn_tour[i]} -> {result.nn_tour[i+1]}: {leg_d:.2f} km")

    if result.optimal_tour is not None:
        print(f"\n  Optimal tour (brute force): {result.optimal_distance:.2f} km")
        opt_names = []
        for n in result.optimal_tour:
            node_name = nodes[n].name if n < len(nodes) else f"Node {n}"
            opt_names.append(f"{node_name}({n})")
        print(f"    {' -> '.join(opt_names)}")
        ratio = result.nn_distance / result.optimal_distance if result.optimal_distance > 0 else 1.0
        print(f"  NN/Optimal ratio: {ratio:.3f}")

    # Expanded route
    print(f"\n  Full walk: {' -> '.join(str(n) for n in result.nn_tour_expanded)}")

    # Search demo
    print(f"\n--- STEP 5: SEARCH DEMO ---")
    target = "P05"
    idx_l, trace_l, ops_l = linear_search(parcels, target)
    idx_b, trace_b, ops_b = binary_search(parcels, target)
    print(f"  Linear search for '{target}': found at index {idx_l}, {ops_l} comparisons")
    for t in trace_l:
        print(f"    {t}")
    print(f"\n  Binary search for '{target}': found at index {idx_b}, {ops_b} comparisons")
    for t in trace_b:
        print(f"    {t}")

    print(f"\n{'=' * 70}")
    print("  Pipeline complete. Prepared by Himalaya.")
    print(f"{'=' * 70}")


def run_benchmark():
    """Run benchmarks and save results."""
    from core.benchmark import run_benchmarks, save_csv, save_charts, scalability_summary

    print("Running benchmarks...")
    results = run_benchmarks(
        progress_callback=lambda cur, tot, msg: print(f"  [{cur}/{tot}] {msg}")
    )

    save_csv(results)
    print("Saved output/benchmark.csv")

    save_charts(results)
    print("Saved chart PNGs to output/")

    print(scalability_summary())
    print("\nBenchmark complete.")


def run_gui():
    """Launch the GUI application."""
    from gui.app import CourierApp
    app = CourierApp()
    app.mainloop()


if __name__ == "__main__":
    if "--cli" in sys.argv:
        run_cli()
    elif "--benchmark" in sys.argv:
        run_benchmark()
    else:
        run_gui()
