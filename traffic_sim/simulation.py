from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict, List, Optional, Tuple

from .entities import Vehicle
from .network import Junction, Road, Sink
from .routing import build_path, compute_all_pairs_distances
from .sources import TrafficSource
from .stats import SimulationStats


@dataclass
class Simulation:
    rng_seed: Optional[int] = None
    junctions: Dict[str, Junction] = field(default_factory=dict)
    roads: Dict[tuple, Road] = field(default_factory=dict)
    sinks: Dict[str, Sink] = field(default_factory=dict)
    sources: List[TrafficSource] = field(default_factory=list)
    stats: SimulationStats = field(default_factory=SimulationStats)
    adjacency: Dict[str, List[Tuple[str, float]]] = field(default_factory=dict)
    distances: Dict[str, Dict[str, float]] = field(default_factory=dict)
    time: int = 0
    _vehicle_id: int = 1

    def add_junction(self, name: str, throughput: int = 1) -> None:
        self.junctions[name] = Junction(name=name, throughput=throughput)
        for (start, end) in self.roads.keys():
            if end == name:
                self.junctions[name].register_incoming_road(start, end)

    def add_road(self, start: str, end: str, capacity: int = 5, travel_time: int = 3) -> None:
        road_id = f"{start}->{end}"
        self.roads[(start, end)] = Road(road_id=road_id, start=start, end=end, capacity=capacity, travel_time=travel_time)
        self.adjacency.setdefault(start, []).append((end, float(travel_time)))
        if end in self.junctions:
            self.junctions[end].register_incoming_road(start, end)

    def add_sink(self, name: str) -> None:
        self.sinks[name] = Sink(name)

    def add_source(
        self,
        name: str,
        destination: str,
        rate: float,
        mode: str = "poisson",
        seed: Optional[int] = None,
        junction: Optional[str] = None,
        road: Optional[Tuple[str, str]] = None,
    ) -> None:
        self.sources.append(
            TrafficSource(
                name=name,
                destination=destination,
                rate=rate,
                mode=mode,
                seed=seed,
                junction=junction,
                road=road,
            )
        )

    def prepare_routing(self) -> None:
        self.distances = compute_all_pairs_distances(self.adjacency)

    def _queue_length(self, start: str, end: str) -> int:
        road = self.roads.get((start, end))
        return len(road.vehicles) if road else 0

    def spawn_vehicle(
        self,
        source: str,
        destination: str,
        sim_time: int,
        source_name: str,
        start_road: Optional[Tuple[str, str]] = None,
    ) -> Optional[Vehicle]:
        if not self.distances:
            self.prepare_routing()

        if start_road is not None:
            road_start, road_end = start_road
            if road_start != source:
                raise ValueError("Start road does not match vehicle source")
            tail_path = build_path(self.adjacency, self.distances, road_end, destination, self._queue_length)
            if not tail_path:
                return None
            path = [source] + tail_path
        else:
            path = build_path(self.adjacency, self.distances, source, destination, self._queue_length)
            if not path:
                return None

        vehicle = Vehicle(
            vehicle_id=self._vehicle_id,
            source=source,
            destination=destination,
            path=path,
            spawn_time=sim_time,
            path_index=0,
        )
        self._vehicle_id += 1

        next_hop = vehicle.next_hop()
        if next_hop is None:
            vehicle.mark_done(sim_time)
            if destination in self.sinks:
                self.sinks[destination].record(vehicle)
            return vehicle

        road = self.roads.get((source, next_hop))
        if road is None:
            return None
        if not road.has_capacity():
            return None
        vehicle.path_index += 1
        road.add_vehicle(vehicle)
        return vehicle

    def step(self) -> None:
        for source in self.sources:
            source.step(self.time, self)

        for road in self.roads.values():
            road.step()

        for junction in self.junctions.values():
            junction.step(self.time, self.roads, self.sinks)

        for road in self.roads.values():
            for vehicle in road.vehicles:
                if vehicle.road_remaining_time <= 0:
                    vehicle.waiting_time += 1

        self.stats.record_step(self.time, self.junctions, self.roads, self.sinks)
        self.time += 1

    def run(self, steps: int) -> None:
        for _ in range(steps):
            self.step()
