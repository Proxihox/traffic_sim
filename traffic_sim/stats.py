from __future__ import annotations

from dataclasses import dataclass, field
from statistics import mean
from typing import Dict, List

from .entities import Vehicle
from .network import Junction, Road, Sink


@dataclass
class SimulationStats:
    step_data: List[Dict[str, float]] = field(default_factory=list)
    completed: List[Vehicle] = field(default_factory=list)
    _seen_vehicle_ids: set[int] = field(default_factory=set)
    total_spawned: int = 0
    blocked_spawns: int = 0

    def record_spawn(self, vehicle: Vehicle) -> None:
        self.total_spawned += 1

    def record_blocked_spawn(self, source_name: str, sim_time: int) -> None:
        self.blocked_spawns += 1

    def record_step(self, sim_time: int, junctions: Dict[str, Junction], roads: Dict[tuple, Road], sinks: Dict[str, Sink]) -> None:
        queue_len = sum(road.ready_count() for road in roads.values())
        road_load = sum(len(road.vehicles) for road in roads.values())
        completed_now = 0
        for sink in sinks.values():
            for vehicle in sink.completed:
                if vehicle.vehicle_id not in self._seen_vehicle_ids:
                    self._seen_vehicle_ids.add(vehicle.vehicle_id)
                    self.completed.append(vehicle)
                    completed_now += 1
        self.step_data.append(
            {
                "time": sim_time,
                "queue_length": queue_len,
                "road_load": road_load,
                "completed_now": completed_now,
                "spawned_total": self.total_spawned,
                "blocked_spawns": self.blocked_spawns,
            }
        )

    def summary(self) -> Dict[str, float]:
        if not self.completed:
            return {
                "completed": 0,
                "avg_travel_time": 0.0,
                "avg_waiting_time": 0.0,
                "throughput": 0.0,
                "spawned_total": self.total_spawned,
                "blocked_spawns": self.blocked_spawns,
            }
        travel_times = [v.end_time - v.spawn_time for v in self.completed if v.end_time is not None]
        waiting_times = [v.waiting_time for v in self.completed]
        total_time = self.step_data[-1]["time"] + 1 if self.step_data else 1
        return {
            "completed": len(self.completed),
            "avg_travel_time": mean(travel_times) if travel_times else 0.0,
            "avg_waiting_time": mean(waiting_times) if waiting_times else 0.0,
            "throughput": len(self.completed) / total_time,
            "spawned_total": self.total_spawned,
            "blocked_spawns": self.blocked_spawns,
        }

    def to_json(self) -> Dict[str, object]:
        return {
            "summary": self.summary(),
            "steps": self.step_data,
        }
