# Mini-Courier Planner

**Capstone Project — Design & Analysis of Algorithms (ETCCDA302)**
**Prepared by Himalaya**

## Overview

Given a set of parcels and a road graph, this application outputs an optimized
packing plan and an ordered delivery route. It integrates sorting, dynamic
programming, graph algorithms, and a TSP approximation, then compares their
runtimes.

**Single trip only**: one van load, one route, back to depot. Leftover parcels
are listed as "not loaded".

## Pipeline Diagram

```
Parcels + Road Graph
        |
   [1] Merge Sort (deadline asc, priority desc)
        |
   [2] 0/1 Knapsack DP (select parcels within capacity)
        |
   [3] Build Graph + Dijkstra (shortest paths from depot + stops)
        |
   [4] Nearest-Neighbour TSP (delivery tour, depot to depot)
        |
   [5] Expand tour into full node-by-node walk
        |
   Output: Packing Plan + Delivery Route + Performance Comparison
```

## Data Formats

### JSON (data/small_dataset.json)
```json
{
  "nodes": [{"index": 0, "name": "Depot", "lat": 30.0, "lon": 76.0}, ...],
  "parcels": [{"id": "P01", "dest": 1, "weight_kg": 5, "priority": 3,
               "deadline_hours": 8}, ...],
  "edges": [[0, 1], [1, 2], ...]
}
```

### CSV
- `nodes.csv`: columns `index, name, lat, lon`
- `parcels.csv`: columns `id, dest, weight_kg, priority, deadline_hours`
- `edges.csv`: columns `u, v`

## Algorithm Table

| Step | Algorithm | Time Complexity | Space Complexity | Module |
|------|-----------|-----------------|------------------|--------|
| Sort | Merge Sort (stable) | O(n log n) | O(n) | core/sorting.py |
| Sort (bench) | Bubble Sort | O(n²) | O(n) | core/sorting.py |
| Sort (bench) | Insertion Sort | O(n²) | O(n) | core/sorting.py |
| Pack | 0/1 Knapsack DP | O(n·W) | O(n·W) | core/knapsack.py |
| Pack (test) | Brute-force Knapsack | O(2ⁿ·n) | O(n) | core/knapsack.py |
| Path | Dijkstra (min-heap) | O((V+E) log V) | O(V) | core/graph.py |
| Route | Nearest Neighbour TSP | O(S²) | O(S) | core/tsp.py |
| Route (test) | Brute-force TSP | O(S!·S) | O(S) | core/tsp.py |
| Search | Linear Search | O(n) | O(1) | core/search.py |
| Search | Binary Search | O(log n) | O(n) | core/search.py |

## Install & Run

```bash
# Install dependencies
pip install -r requirements.txt

# GUI mode (default)
python main.py

# CLI mode (full pipeline output for screenshots)
python main.py --cli

# Benchmark mode (saves CSV + chart PNGs to output/)
python main.py --benchmark

# Run tests
pytest tests/ -v
```

## Project Structure

```
main.py                  Entry point (GUI / --cli / --benchmark)
core/
  models.py              Parcel, Node, PlanResult dataclasses
  sorting.py             Merge sort, bubble sort, insertion sort
  knapsack.py            0/1 knapsack DP + brute force
  graph.py               Adjacency list, haversine, Dijkstra
  tsp.py                 Nearest-neighbour + brute-force TSP
  search.py              Linear and binary search
  datasets.py            Small dataset, generators, JSON/CSV loaders
  planner.py             plan_trip() — full pipeline orchestrator
  benchmark.py           Timing, op counts, CSV + chart generation
gui/
  app.py                 CustomTkinter GUI application
data/
  small_dataset.json     Hand-crafted Gurgaon-area dataset
output/                  Benchmark CSV and chart PNGs (generated)
screenshots/             For your own screenshots
tests/                   Pytest test suite
README.md                This file
VIVA_NOTES.md            Algorithm explanations and viva prep
requirements.txt         Python dependencies
```

## Limitations

1. **Straight-line distances**: Haversine gives as-the-crow-flies distances, not
   actual road distances.
2. **NN ignores deadlines**: The nearest-neighbour heuristic minimizes total
   distance, not delivery time compliance.
3. **Map needs internet**: The OpenStreetMap tile view requires an internet
   connection. Falls back to a matplotlib drawing if unavailable.
4. **Single trip**: Only one van load per run. Leftover parcels are not
   scheduled for a second trip.
5. **No real-time updates**: The plan is computed once; parcels can't be
   added/removed mid-route.

## Phase 1-5 Evidence Map

| Phase | Evidence |
|-------|----------|
| Phase 1: Data & Sorting | Parcels screen, Prioritization screen (before/after sort) |
| Phase 2: Optimization | Packing Plan screen (capacity bar, chosen/not loaded, DP steps) |
| Phase 3: Graph & Paths | Shortest Paths screen (Dijkstra dist/prev, backtrack trace, map) |
| Phase 4: Route Planning | Route screen (tour, leg distances, NN vs optimal, map) |
| Phase 5: Analysis | Performance screen (benchmarks, charts, scalability summary), Lookup screen |
