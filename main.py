from __future__ import annotations

import json
from pathlib import Path

from traffic_sim.simulation import Simulation
from traffic_sim.visualization import Visualization


def build_demo(sim: Simulation) -> dict[str, tuple[float, float]]:
    for name in ["A", "B", "C", "D", "E", "F"]:
        sim.add_junction(name, throughput=2)

    sim.add_sink("D")
    sim.add_sink("F")

    sim.add_road("A", "B", capacity=4, travel_time=3)
    sim.add_road("B", "C", capacity=3, travel_time=3)
    sim.add_road("C", "D", capacity=4, travel_time=2)
    sim.add_road("A", "C", capacity=2, travel_time=4)
    sim.add_road("B", "D", capacity=2, travel_time=4)
    sim.add_road("C", "B", capacity=2, travel_time=3)
    sim.add_road("C", "E", capacity=3, travel_time=3)
    sim.add_road("E", "F", capacity=3, travel_time=2)
    sim.add_road("B", "E", capacity=2, travel_time=4)
    sim.add_road("E", "C", capacity=2, travel_time=3)
    sim.add_road("A", "E", capacity=2, travel_time=5)

    sim.add_source("S1", junction="A", destination="D", rate=0.7, mode="poisson", seed=1)
    sim.add_source("S2", junction="B", destination="F", rate=0.5, mode="poisson", seed=2)
    sim.add_source("S3", junction="C", destination="D", rate=0.4, mode="poisson", seed=3)
    sim.add_source("S4", junction="E", destination="F", rate=0.3, mode="poisson", seed=4)

    return {
        "A": (0.0, 0.0),
        "B": (1.0, 1.0),
        "C": (2.2, 0.0),
        "D": (3.4, 1.0),
        "E": (2.2, 1.8),
        "F": (4.4, 1.8),
    }


def main() -> None:
    sim = Simulation(rng_seed=42)
    node_positions = build_demo(sim)
    sim.prepare_routing()

    viz = Visualization(node_positions=node_positions, roads=sim.roads)

    steps = 60
    for _ in range(steps):
        sim.step()
        viz.capture(sim.time, sim.junctions, sim.roads)

    output_dir = Path(__file__).parent
    stats_path = output_dir / "traffic_stats.json"
    gif_path = output_dir / "traffic_simulation.gif"

    viz.render_gif(str(gif_path))

    with stats_path.open("w", encoding="utf-8") as file:
        json.dump(sim.stats.to_json(), file, indent=2)

    summary = sim.stats.summary()
    print("Simulation complete")
    print(f"Completed vehicles: {summary['completed']}")
    print(f"Average travel time: {summary['avg_travel_time']:.2f}")
    print(f"Average waiting time: {summary['avg_waiting_time']:.2f}")
    print(f"Throughput: {summary['throughput']:.2f} vehicles/step")
    print(f"Saved stats to {stats_path}")
    print(f"Saved animation to {gif_path}")


if __name__ == "__main__":
    main()
