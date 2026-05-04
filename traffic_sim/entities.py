from __future__ import annotations

from dataclasses import dataclass
from typing import List, Optional


@dataclass
class Vehicle:
    vehicle_id: int
    source: str
    destination: str
    path: List[str]
    spawn_time: int
    path_index: int = 0
    waiting_time: int = 0
    end_time: Optional[int] = None
    state: str = "road"  # road, done
    road_remaining_time: int = 0
    current_road_id: Optional[str] = None

    def next_hop(self) -> Optional[str]:
        if self.path_index + 1 < len(self.path):
            return self.path[self.path_index + 1]
        return None

    def mark_on_road(self, road_id: str, travel_time: int) -> None:
        self.state = "road"
        self.current_road_id = road_id
        self.road_remaining_time = travel_time

    def mark_done(self, end_time: int) -> None:
        self.state = "done"
        self.end_time = end_time
        self.current_road_id = None
        self.road_remaining_time = 0
