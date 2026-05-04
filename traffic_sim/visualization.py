from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict, List, Tuple, TYPE_CHECKING

import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation, PillowWriter

from .network import Road

if TYPE_CHECKING:
    from .network import Junction


Palette = [
    "#2E86AB",
    "#F6C85F",
    "#6F4E7C",
    "#9FD356",
    "#CA472F",
    "#8DD3C7",
    "#FFB6C1",
    "#B39CD0",
]


@dataclass
class Visualization:
    node_positions: Dict[str, Tuple[float, float]]
    roads: Dict[tuple, Road]
    destination_colors: Dict[str, str] = field(default_factory=dict)
    frames: List[Dict[str, List[Tuple[float, float, str]]]] = field(default_factory=list)

    def _color_for(self, destination: str) -> str:
        if destination not in self.destination_colors:
            idx = len(self.destination_colors) % len(Palette)
            self.destination_colors[destination] = Palette[idx]
        return self.destination_colors[destination]

    def capture(self, sim_time: int, junctions: Dict[str, Junction], roads: Dict[tuple, Road]) -> None:
        vehicles: List[Tuple[float, float, str]] = []
        junction_offsets: Dict[str, int] = {name: 0 for name in junctions}

        for road in roads.values():
            start_x, start_y = self.node_positions[road.start]
            end_x, end_y = self.node_positions[road.end]
            for vehicle in road.vehicles:
                if vehicle.road_remaining_time <= 0:
                    offset_index = junction_offsets[road.end]
                    junction_offsets[road.end] += 1
                    dx = 0.05 * (offset_index % 3) - 0.05
                    dy = 0.05 * (offset_index // 3) - 0.05
                    color = self._color_for(vehicle.destination)
                    vehicles.append((end_x + dx, end_y + dy, color))
                else:
                    fraction = 1 - (vehicle.road_remaining_time / max(road.travel_time, 1))
                    x = start_x + (end_x - start_x) * fraction
                    y = start_y + (end_y - start_y) * fraction
                    color = self._color_for(vehicle.destination)
                    vehicles.append((x, y, color))

        self.frames.append({"time": sim_time, "vehicles": vehicles})

    def render_gif(self, output_path: str, title: str = "Traffic Simulation") -> None:
        fig, ax = plt.subplots(figsize=(6, 4))
        ax.set_title(title)
        ax.set_aspect("equal")
        ax.set_axis_off()
        xs = [pos[0] for pos in self.node_positions.values()]
        ys = [pos[1] for pos in self.node_positions.values()]
        padding = 0.5
        ax.set_xlim(min(xs) - padding, max(xs) + padding)
        ax.set_ylim(min(ys) - padding, max(ys) + padding)

        for road in self.roads.values():
            start_x, start_y = self.node_positions[road.start]
            end_x, end_y = self.node_positions[road.end]
            ax.annotate(
                "",
                xy=(end_x, end_y),
                xytext=(start_x, start_y),
                arrowprops=dict(arrowstyle="->", color="#8A8A8A", lw=1.5),
            )

        for name, (x, y) in self.node_positions.items():
            ax.scatter([x], [y], s=120, color="#1F2A44")
            ax.text(x, y + 0.08, name, ha="center", fontsize=9, color="#1F2A44")

        scatter = ax.scatter([], [], s=40)
        time_text = ax.text(0.02, 0.95, "", transform=ax.transAxes, fontsize=9)

        def update(frame_index: int):
            frame = self.frames[frame_index]
            coords = frame["vehicles"]
            if coords:
                xs = [pt[0] for pt in coords]
                ys = [pt[1] for pt in coords]
                colors = [pt[2] for pt in coords]
                scatter.set_offsets(list(zip(xs, ys)))
                scatter.set_color(colors)
            else:
                scatter.set_offsets([])
            time_text.set_text(f"t={frame['time']}")
            return scatter, time_text

        anim = FuncAnimation(fig, update, frames=len(self.frames), interval=200, blit=True, repeat=False)
        anim.save(output_path, writer=PillowWriter(fps=5))
        plt.close(fig)
