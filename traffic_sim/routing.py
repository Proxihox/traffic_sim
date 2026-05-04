from __future__ import annotations

import heapq
from typing import Callable, Dict, List, Tuple

Adjacency = Dict[str, List[Tuple[str, float]]]
Distances = Dict[str, Dict[str, float]]


def dijkstra(adjacency: Adjacency, start: str) -> Tuple[Dict[str, float], Dict[str, str | None]]:
    nodes = set(adjacency.keys())
    for neighbors in adjacency.values():
        nodes.update(node for node, _ in neighbors)

    distances = {node: float("inf") for node in nodes}
    previous: Dict[str, str | None] = {node: None for node in nodes}
    distances[start] = 0.0

    heap: List[Tuple[float, str]] = [(0.0, start)]
    while heap:
        current_distance, node = heapq.heappop(heap)
        if current_distance > distances[node]:
            continue
        for neighbor, weight in adjacency.get(node, []):
            new_distance = current_distance + weight
            if new_distance < distances[neighbor]:
                distances[neighbor] = new_distance
                previous[neighbor] = node
                heapq.heappush(heap, (new_distance, neighbor))

    return distances, previous


def compute_all_pairs_distances(adjacency: Adjacency) -> Distances:
    nodes = set(adjacency.keys())
    for neighbors in adjacency.values():
        nodes.update(node for node, _ in neighbors)
    return {node: dijkstra(adjacency, node)[0] for node in nodes}


def build_path(
    adjacency: Adjacency,
    distances: Distances,
    start: str,
    goal: str,
    queue_length: Callable[[str, str], int] | None = None,
) -> List[str]:
    if start == goal:
        return [start]

    if start not in distances or goal not in distances[start]:
        return []
    if distances[start][goal] == float("inf"):
        return []

    path = [start]
    current = start
    visited = {start}

    while current != goal:
        candidates = []
        current_distance = distances[current].get(goal, float("inf"))
        for neighbor, weight in adjacency.get(current, []):
            if neighbor in visited:
                continue
            if distances[neighbor].get(goal, float("inf")) + weight == current_distance:
                candidates.append(neighbor)

        if not candidates:
            return []

        if queue_length is None:
            next_node = sorted(candidates)[0]
        else:
            next_node = min(candidates, key=lambda node: (queue_length(current, node), node))

        path.append(next_node)
        current = next_node
        visited.add(current)

    return path
