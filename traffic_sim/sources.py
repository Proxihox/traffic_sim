from __future__ import annotations

from dataclasses import dataclass
import random
from typing import Optional, TYPE_CHECKING, Tuple

from .entities import Vehicle

if TYPE_CHECKING:
    from .simulation import Simulation


@dataclass
class TrafficSource:
    name: str
    destination: str
    rate: float
    mode: str = "poisson"
    seed: Optional[int] = None
    junction: Optional[str] = None
    road: Optional[Tuple[str, str]] = None

    def __post_init__(self) -> None:
        self._rng = random.Random(self.seed)

    def step(self, sim_time: int, sim: Simulation) -> list[Vehicle]:
        if self.junction is None and self.road is None:
            return []
        if self.mode == "constant":
            interval = max(1, int(1 / self.rate)) if self.rate > 0 else None
            if interval is None or sim_time % interval != 0:
                return []
            return self._spawn(sim, sim_time)
        if self.mode == "poisson":
            if self.rate <= 0:
                return []
            if self._rng.random() <= self.rate:
                return self._spawn(sim, sim_time)
        return []

    def _spawn(self, sim: Simulation, sim_time: int) -> list[Vehicle]:
        if self.road is not None:
            source = self.road[0]
            vehicle = sim.spawn_vehicle(source, self.destination, sim_time, self.name, start_road=self.road)
        else:
            source = self.junction
            if source is None:
                return []
            vehicle = sim.spawn_vehicle(source, self.destination, sim_time, self.name)
        if vehicle is None:
            sim.stats.record_blocked_spawn(self.name, sim_time)
            return []
        sim.stats.record_spawn(vehicle)
        return [vehicle]
