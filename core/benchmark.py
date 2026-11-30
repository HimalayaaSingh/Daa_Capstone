"""
Benchmarking module for comparing algorithm performance.

Measures both operation counts and wall-clock time (median of repeats)
for sorting, searching, and the knapsack algorithm at various input sizes.
Saves results to CSV and generates chart PNGs.
"""

import time
import math
import csv
import os
from typing import List, Dict, Any

from core.models import Parcel
from core.datasets import generate_dataset
from core.sorting import merge_sort, bubble_sort, insertion_sort
from core.search import linear_search, binary_search
from core.knapsack import knapsack_dp


SIZES = [10, 50, 100, 200, 400, 800]
REPEATS = 3


def _median(values: List[float]) -> float:
    """Return the median of a list of numbers."""
    s = list(values)
    s.sort()
    n = len(s)
    if n % 2 == 1:
        return s[n // 2]
    return (s[n // 2 - 1] + s[n // 2]) / 2


def run_benchmarks(
    sizes: List[int] = None,
    repeats: int = REPEATS,
    progress_callback=None
) -> List[Dict[str, Any]]:
    """Run all benchmarks and return results.

    For each size, measures:
    - Sorting: merge_sort, bubble_sort, insertion_sort (time + comparisons)
    - Searching: linear_search, binary_search (time + comparisons)
    - Knapsack: DP packing (time)

    Time complexity: dominated by O(sizes * repeats * n^2) for bubble/insertion.
    Space complexity: O(sizes * n) for generated datasets.

    Args:
        sizes: List of dataset sizes to benchmark. Defaults to SIZES.
        repeats: Number of repetitions for timing. Defaults to 3.
        progress_callback: Optional function(current_step, total_steps, message).

    Returns:
        List of dicts with benchmark measurements.
    """
    if sizes is None:
        sizes = SIZES

    results = []
    total_steps = len(sizes)
    step = 0

    for n in sizes:
        step += 1
        if progress_callback:
            progress_callback(step, total_steps, f"Benchmarking n={n}...")

        _, parcels, _ = generate_dataset(n, seed=42)
        # Pick a target that exists for search benchmarks
        target_id = parcels[n // 2].id

        row = {"n": n}

        # --- Sorting benchmarks ---
        for name, sort_fn in [("merge", merge_sort), ("bubble", bubble_sort), ("insertion", insertion_sort)]:
            times = []
            last_count = 0
            for _ in range(repeats):
                counter = [0]
                t0 = time.perf_counter()
                sort_fn(parcels, counter=counter)
                t1 = time.perf_counter()
                times.append(t1 - t0)
                last_count = counter[0]
            row[f"{name}_sort_time"] = _median(times)
            row[f"{name}_sort_ops"] = last_count

        # --- Search benchmarks ---
        for name, search_fn in [("linear", linear_search), ("binary", binary_search)]:
            times = []
            last_count = 0
            for _ in range(repeats):
                t0 = time.perf_counter()
                _, _, count = search_fn(parcels, target_id)
                t1 = time.perf_counter()
                times.append(t1 - t0)
                last_count = count
            row[f"{name}_search_time"] = _median(times)
            row[f"{name}_search_ops"] = last_count

        # --- Knapsack benchmark ---
        times = []
        for _ in range(repeats):
            t0 = time.perf_counter()
            knapsack_dp(parcels, capacity=40)
            t1 = time.perf_counter()
            times.append(t1 - t0)
        row["knapsack_time"] = _median(times)

        # --- Theoretical operation counts ---
        row["linear_formula"] = n
        row["binary_formula"] = math.floor(math.log2(n)) + 1 if n > 0 else 0
        row["bubble_formula"] = n * (n - 1) // 2
        row["insertion_formula"] = n * (n - 1) // 2

        results.append(row)

    return results


def save_csv(results: List[Dict[str, Any]], filepath: str = "output/benchmark.csv"):
    """Save benchmark results to a CSV file.

    Args:
        results: List of benchmark result dicts.
        filepath: Output file path.
    """
    os.makedirs(os.path.dirname(filepath), exist_ok=True)

    if not results:
        return

    fieldnames = list(results[0].keys())
    with open(filepath, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(results)


def save_charts(results: List[Dict[str, Any]], output_dir: str = "output"):
    """Generate and save benchmark chart PNGs.

    Creates:
    - runtime_linear.png: Sorting runtimes (linear scale)
    - runtime_log.png: Sorting runtimes (log scale)
    - sort_comparison.png: Sorting operation counts
    - search_comparison.png: Search operation counts

    Args:
        results: Benchmark results from run_benchmarks().
        output_dir: Directory for output PNGs.
    """
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    os.makedirs(output_dir, exist_ok=True)
    ns = [r["n"] for r in results]

    # --- Sort runtime (linear scale) ---
    fig, ax = plt.subplots(figsize=(8, 5))
    ax.plot(ns, [r["merge_sort_time"] for r in results], "o-", label="Merge Sort")
    ax.plot(ns, [r["bubble_sort_time"] for r in results], "s-", label="Bubble Sort")
    ax.plot(ns, [r["insertion_sort_time"] for r in results], "^-", label="Insertion Sort")
    ax.set_xlabel("Number of Parcels (n)")
    ax.set_ylabel("Time (seconds)")
    ax.set_title("Sorting Runtime Comparison (Linear Scale)")
    ax.legend()
    ax.grid(True, alpha=0.3)
    fig.tight_layout()
    fig.savefig(os.path.join(output_dir, "runtime_linear.png"), dpi=120)
    plt.close(fig)

    # --- Sort runtime (log scale) ---
    fig, ax = plt.subplots(figsize=(8, 5))
    ax.plot(ns, [r["merge_sort_time"] for r in results], "o-", label="Merge Sort")
    ax.plot(ns, [r["bubble_sort_time"] for r in results], "s-", label="Bubble Sort")
    ax.plot(ns, [r["insertion_sort_time"] for r in results], "^-", label="Insertion Sort")
    ax.set_xlabel("Number of Parcels (n)")
    ax.set_ylabel("Time (seconds, log scale)")
    ax.set_title("Sorting Runtime Comparison (Log Scale)")
    ax.set_yscale("log")
    ax.legend()
    ax.grid(True, alpha=0.3, which="both")
    fig.tight_layout()
    fig.savefig(os.path.join(output_dir, "runtime_log.png"), dpi=120)
    plt.close(fig)

    # --- Sort operation counts ---
    fig, ax = plt.subplots(figsize=(8, 5))
    ax.plot(ns, [r["merge_sort_ops"] for r in results], "o-", label="Merge Sort")
    ax.plot(ns, [r["bubble_sort_ops"] for r in results], "s-", label="Bubble Sort")
    ax.plot(ns, [r["insertion_sort_ops"] for r in results], "^-", label="Insertion Sort")
    ax.set_xlabel("Number of Parcels (n)")
    ax.set_ylabel("Comparisons")
    ax.set_title("Sorting Comparison Counts")
    ax.legend()
    ax.grid(True, alpha=0.3)
    fig.tight_layout()
    fig.savefig(os.path.join(output_dir, "sort_comparison.png"), dpi=120)
    plt.close(fig)

    # --- Search operation counts ---
    fig, ax = plt.subplots(figsize=(8, 5))
    ax.plot(ns, [r["linear_search_ops"] for r in results], "o-", label="Linear Search (actual)")
    ax.plot(ns, [r["binary_search_ops"] for r in results], "s-", label="Binary Search (actual)")
    ax.plot(ns, [r["linear_formula"] for r in results], "o--", alpha=0.5, label="Linear (formula: n)")
    ax.plot(ns, [r["binary_formula"] for r in results], "s--", alpha=0.5, label="Binary (formula: floor(log2 n)+1)")
    ax.set_xlabel("Number of Parcels (n)")
    ax.set_ylabel("Comparisons")
    ax.set_title("Search Comparison Counts")
    ax.legend()
    ax.grid(True, alpha=0.3)
    fig.tight_layout()
    fig.savefig(os.path.join(output_dir, "search_comparison.png"), dpi=120)
    plt.close(fig)


def scalability_summary() -> str:
    """Return a written scalability summary and conclusion.

    Returns:
        Multi-line string with scalability ratings and optimization ideas.
    """
    return """
=== SCALABILITY SUMMARY ===

Algorithm          | Complexity  | Scalability Rating
-------------------|-------------|-------------------
Binary Search      | O(log n)    | Excellent
Merge Sort         | O(n log n)  | Good
Linear Search      | O(n)        | Moderate
Bubble Sort        | O(n^2)      | Poor
Insertion Sort     | O(n^2)      | Poor
Knapsack DP        | O(n * W)    | Good (pseudo-polynomial)

CONCLUSION:
For sorting parcels, merge sort is the clear winner — it handles 800 parcels
in a fraction of the time taken by bubble or insertion sort. The O(n^2) sorts
become impractical beyond ~200 items.

For searching, binary search (after sorting) needs only ~10 comparisons for
800 items vs 400+ for linear, demonstrating the power of O(log n).

The knapsack DP scales well for practical capacities (W <= 100) but its
pseudo-polynomial nature means very large capacities would need optimization.

OPTIMIZATION IDEAS:
1. Use a priority queue (heap) in Dijkstra — already implemented.
2. For large knapsack instances, consider branch-and-bound or approximation.
3. TSP could use 2-opt local search to improve the nearest-neighbour tour.
4. For real deployments, pre-compute and cache the distance matrix.
5. Parallel sorting could speed up merge sort for very large datasets.
""".strip()
