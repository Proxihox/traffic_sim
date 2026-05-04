from __future__ import annotations

from collections import deque
from dataclasses import dataclass, field
from typing import Deque, Dict, List, Optional, Tuple

from .entities import Vehicle


@dataclass
class Road:
    road_id: str
    start: str
    end: str
    capacity: int
    travel_time: int
    vehicles: Deque[Vehicle] = field(default_factory=deque)

    def has_capacity(self) -> bool:
        return len(self.vehicles) < self.capacity

    def add_vehicle(self, vehicle: Vehicle) -> None:
        vehicle.mark_on_road(self.road_id, self.travel_time)
        self.vehicles.append(vehicle)

    def step(self) -> None:
        for vehicle in self.vehicles:
            if vehicle.road_remaining_time > 0:
                vehicle.road_remaining_time -= 1

    def peek_ready_vehicle(self) -> Optional[Vehicle]:
        if not self.vehicles:
            return None
        vehicle = self.vehicles[0]
        if vehicle.road_remaining_time <= 0:
            return vehicle
        return None

    def pop_ready_vehicle(self) -> Optional[Vehicle]:
        if not self.vehicles:
            return None
        vehicle = self.vehicles[0]
        if vehicle.road_remaining_time <= 0:
            return self.vehicles.popleft()
        return None

    def ready_count(self) -> int:
        return sum(1 for vehicle in self.vehicles if vehicle.road_remaining_time <= 0)


@dataclass
class Junction:
    name: str
    throughput: int = 1
    incoming_roads: List[Tuple[str, str]] = field(default_factory=list)
    _rr_index: int = 0

    def register_incoming_road(self, start: str, end: str) -> None:
        road_key = (start, end)
        if road_key not in self.incoming_roads:
            self.incoming_roads.append(road_key)

    def _next_incoming_road(self) -> Optional[Tuple[str, str]]:
        if not self.incoming_roads:
            return None
        road_key = self.incoming_roads[self._rr_index]
        self._rr_index = (self._rr_index + 1) % len(self.incoming_roads)
        return road_key

    def step(self, sim_time: int, road_lookup: Dict[tuple, Road], sink_lookup: Dict[str, "Sink"]) -> None:
        moved = 0
        checked = 0
        total_roads = len(self.incoming_roads)
        if total_roads == 0:
            return

        while moved < self.throughput and checked < total_roads:
            road_key = self._next_incoming_road()
            if road_key is None:
                break
            road = road_lookup.get(road_key)
            if road is None:
                checked += 1
                continue
            vehicle = road.peek_ready_vehicle()
            if vehicle is None:
                checked += 1
                continue

            if vehicle.destination == self.name:
                road.pop_ready_vehicle()
                vehicle.mark_done(sim_time)
                if self.name in sink_lookup:
                    sink_lookup[self.name].record(vehicle)
                moved += 1
                continue

            next_hop = vehicle.next_hop()
            if next_hop is None:
                road.pop_ready_vehicle()
                vehicle.mark_done(sim_time)
                if self.name in sink_lookup:
                    sink_lookup[self.name].record(vehicle)
                moved += 1
                continue

            next_road = road_lookup.get((self.name, next_hop))
            if next_road is None:
                road.pop_ready_vehicle()
                vehicle.mark_done(sim_time)
                if self.name in sink_lookup:
                    sink_lookup[self.name].record(vehicle)
                moved += 1
                continue

            if next_road.has_capacity():
                road.pop_ready_vehicle()
                vehicle.path_index += 1
                next_road.add_vehicle(vehicle)
                moved += 1
            else:
                checked += 1


class Sink:
    def __init__(self, name: str) -> None:
        self.name = name
        self.completed: List[Vehicle] = []

    def record(self, vehicle: Vehicle) -> None:
        self.completed.append(vehicle)
