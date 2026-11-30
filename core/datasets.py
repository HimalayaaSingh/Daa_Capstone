"""
Dataset definitions and generators for Mini-Courier Planner.

Provides a hand-crafted small dataset of real Gurgaon-area locations
and seeded random generators for benchmarking at various sizes.
Also includes a loader for user-supplied JSON/CSV files.
"""

import json
import csv
import os
import random
from typing import List, Tuple
from core.models import Parcel, Node


def small_dataset() -> Tuple[List[Node], List[Parcel], List[Tuple[int, int]]]:
    """Hand-crafted dataset: 11 real places around Gurgaon, 15 parcels.

    Node 0 is the depot (Gurgaon Railway Station).
    Edges form a sparse connected graph (nearest neighbours + a few links).
    Parcels have varying weights, priorities, and deadlines to force
    real knapsack trade-offs (total weight ~70 kg vs 40 kg capacity).

    Returns:
        (nodes, parcels, edges) where edges is a list of (u, v) pairs.
    """
    nodes = [
        Node(0,  "Gurgaon Railway Station (Depot)", 28.4595, 77.0266),
        Node(1,  "Cyber Hub",                       28.4941, 77.0888),
        Node(2,  "Ambience Mall",                   28.5042, 77.0960),
        Node(3,  "Medanta Hospital",                28.4394, 77.0423),
        Node(4,  "Sector 29 Market",                28.4600, 77.0640),
        Node(5,  "DLF Phase 3",                     28.4883, 77.0962),
        Node(6,  "Sohna Road",                      28.4150, 77.0530),
        Node(7,  "HUDA City Centre",                28.4594, 77.0724),
        Node(8,  "Golf Course Road",                28.4660, 77.1040),
        Node(9,  "MG Road",                         28.4802, 77.0790),
        Node(10, "IFFCO Chowk",                     28.4728, 77.0725),
    ]

    parcels = [
        Parcel("P01", 1,  5,  5, 4),    # Cyber Hub, urgent & tight deadline
        Parcel("P02", 2,  3,  4, 6),    # Ambience Mall
        Parcel("P03", 3,  8,  3, 12),   # Medanta Hospital, heavy
        Parcel("P04", 4,  6,  2, 18),   # Sector 29 Market
        Parcel("P05", 5,  4,  5, 3),    # DLF Phase 3, most urgent
        Parcel("P06", 6,  7,  1, 24),   # Sohna Road, low priority
        Parcel("P07", 7,  2,  4, 8),    # HUDA City Centre
        Parcel("P08", 8,  9,  3, 10),   # Golf Course Road, heavy
        Parcel("P09", 9,  5,  4, 5),    # MG Road, urgent
        Parcel("P10", 10, 3,  2, 20),   # IFFCO Chowk
        Parcel("P11", 1,  4,  3, 14),   # Cyber Hub again (same dest)
        Parcel("P12", 3,  6,  5, 2),    # Medanta Hospital, very urgent
        Parcel("P13", 5,  7,  1, 22),   # DLF Phase 3, bulky & low priority
        Parcel("P14", 2,  5,  4, 7),    # Ambience Mall again
        Parcel("P15", 8,  3,  2, 16),   # Golf Course Road
    ]

    # Sparse connected graph — nearest neighbours + a few cross-links
    edges = [
        (0, 4),   # Depot <-> Sector 29 Market
        (0, 7),   # Depot <-> HUDA City Centre
        (0, 3),   # Depot <-> Medanta Hospital
        (1, 5),   # Cyber Hub <-> DLF Phase 3
        (1, 9),   # Cyber Hub <-> MG Road
        (1, 10),  # Cyber Hub <-> IFFCO Chowk
        (2, 5),   # Ambience Mall <-> DLF Phase 3
        (2, 8),   # Ambience Mall <-> Golf Course Road
        (3, 6),   # Medanta <-> Sohna Road
        (3, 7),   # Medanta <-> HUDA City Centre
        (4, 10),  # Sector 29 <-> IFFCO Chowk
        (4, 7),   # Sector 29 <-> HUDA City Centre
        (5, 8),   # DLF Phase 3 <-> Golf Course Road
        (7, 10),  # HUDA City Centre <-> IFFCO Chowk
        (8, 9),   # Golf Course Road <-> MG Road
        (9, 10),  # MG Road <-> IFFCO Chowk
        (6, 0),   # Sohna Road <-> Depot
    ]

    return nodes, parcels, edges


def generate_dataset(
    n_parcels: int,
    seed: int = 42
) -> Tuple[List[Node], List[Parcel], List[Tuple[int, int]]]:
    """Generate a random dataset with the small-dataset graph but more parcels.

    Uses the same 11 nodes and edges as small_dataset, but generates
    n_parcels random parcels distributed across the destinations.

    Time complexity:  O(n_parcels)
    Space complexity: O(n_parcels)

    Args:
        n_parcels: Number of parcels to generate.
        seed: Random seed for reproducibility.

    Returns:
        (nodes, parcels, edges)
    """
    nodes, _, edges = small_dataset()
    rng = random.Random(seed)

    parcels = []
    destinations = [n.index for n in nodes if n.index != 0]  # exclude depot

    for i in range(n_parcels):
        pid = f"P{i+1:04d}"
        dest = rng.choice(destinations)
        weight = rng.randint(1, 12)
        priority = rng.randint(1, 5)
        deadline = rng.choice([2, 3, 4, 6, 8, 10, 12, 16, 20, 24])
        parcels.append(Parcel(pid, dest, weight, priority, deadline))

    return nodes, parcels, edges


def load_json(filepath: str) -> Tuple[List[Node], List[Parcel], List[Tuple[int, int]]]:
    """Load a dataset from a JSON file.

    Expected format:
    {
      "nodes": [{"index": 0, "name": "Depot", "lat": 30.0, "lon": 76.0}, ...],
      "parcels": [{"id": "P01", "dest": 1, "weight_kg": 5, "priority": 3, "deadline_hours": 8}, ...],
      "edges": [[0, 1], [1, 2], ...]
    }

    Args:
        filepath: Path to the JSON file.

    Returns:
        (nodes, parcels, edges)

    Raises:
        ValueError: If required fields are missing or invalid.
        FileNotFoundError: If the file doesn't exist.
    """
    if not os.path.exists(filepath):
        raise FileNotFoundError(f"File not found: {filepath}")

    with open(filepath, "r") as f:
        data = json.load(f)

    # Validate top-level keys
    for key in ["nodes", "parcels", "edges"]:
        if key not in data:
            raise ValueError(f"Missing required key '{key}' in JSON file.")

    nodes = []
    for nd in data["nodes"]:
        for field in ["index", "name", "lat", "lon"]:
            if field not in nd:
                raise ValueError(f"Node missing required field '{field}': {nd}")
        nodes.append(Node(nd["index"], nd["name"], float(nd["lat"]), float(nd["lon"])))

    parcels = []
    for pd in data["parcels"]:
        for field in ["id", "dest", "weight_kg", "priority", "deadline_hours"]:
            if field not in pd:
                raise ValueError(f"Parcel missing required field '{field}': {pd}")
        parcels.append(Parcel(
            pd["id"], int(pd["dest"]), int(pd["weight_kg"]),
            int(pd["priority"]), int(pd["deadline_hours"])
        ))

    edges = [(int(e[0]), int(e[1])) for e in data["edges"]]

    return nodes, parcels, edges


def load_csv(parcels_path: str, nodes_path: str, edges_path: str) -> Tuple[List[Node], List[Parcel], List[Tuple[int, int]]]:
    """Load a dataset from CSV files.

    nodes.csv columns:  index, name, lat, lon
    parcels.csv columns: id, dest, weight_kg, priority, deadline_hours
    edges.csv columns:  u, v

    Args:
        parcels_path: Path to parcels CSV.
        nodes_path: Path to nodes CSV.
        edges_path: Path to edges CSV.

    Returns:
        (nodes, parcels, edges)

    Raises:
        ValueError: If required columns are missing.
        FileNotFoundError: If any file doesn't exist.
    """
    for path in [parcels_path, nodes_path, edges_path]:
        if not os.path.exists(path):
            raise FileNotFoundError(f"File not found: {path}")

    nodes = []
    with open(nodes_path, "r", newline="") as f:
        reader = csv.DictReader(f)
        for row in reader:
            nodes.append(Node(int(row["index"]), row["name"],
                              float(row["lat"]), float(row["lon"])))

    parcels = []
    with open(parcels_path, "r", newline="") as f:
        reader = csv.DictReader(f)
        for row in reader:
            parcels.append(Parcel(
                row["id"], int(row["dest"]), int(row["weight_kg"]),
                int(row["priority"]), int(row["deadline_hours"])
            ))

    edges = []
    with open(edges_path, "r", newline="") as f:
        reader = csv.DictReader(f)
        for row in reader:
            edges.append((int(row["u"]), int(row["v"])))

    return nodes, parcels, edges
