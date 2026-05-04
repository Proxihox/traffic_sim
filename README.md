# A6 Traffic Simulator

Run the demo:

```bash
python3 main.py
```

This writes `traffic_stats.json` and `traffic_simulation.gif` in the same folder.

To create a custom network, edit `main.py` and update `build_demo`.
Add junctions with `add_junction`, then connect them using `add_road`.
Attach sources with `add_source`, and mark exit points using `add_sink`.
Adjust node positions in the returned dictionary to change the GIF layout.
