# Traffic Simulator Design (Current Agreed Decisions)

_Last updated: 2026-04-24_

This document captures the **finalized design decisions so far** for a modular multi-junction traffic simulator.
Implementation is intentionally deferred.

---

## 1) Scope for this phase

- Focus only on **simulation design**.
- **Visualization is out of scope for now** and will be handled later.
- Final solution should support a small planar network (eventual test case):
  - fewer than 10 junctions
  - fewer than 20 directional roads

---

## 2) Project structure direction

- Create a reusable library package: `traffic_sim/`
- Keep scenario-specific setup in `main.py`
- `main.py` should only need network definition + run call for final demo topology.

---

## 3) Core objects and responsibilities

### 3.1 Junction

- Every `Junction` has a **unique ID**.
- Each `Junction` stores the list of roads attached to it.
- Junctions must support at least 2-way, 3-way, and 4-way connectivity.
- Junction has internal queueing concept:
  - **a queue per attached road** (as agreed currently).

### 3.2 Road

- Every `Road` is **directional**.
- A road is defined by:
  - `from_junction`
  - `to_junction`
  - `capacity`
- Each road maintains a queue of `Vehicle` objects.

### 3.3 Vehicle

- Each `Vehicle` has:
  - `source`
  - `destination`
- No additional mandatory fields are fixed yet in this phase.

### 3.4 TrafficSource

- A `TrafficSource` can be attached to either:
  1. a `Road`, or
  2. a `Junction`.

- Behavior when attached to a **Road**:
  - insert new vehicle at the end of that road queue.

- Behavior when attached to a **Junction**:
  - insert new vehicle into the junction queue with the **least pile-up**.

### 3.5 Sink

- A `Sink` represents an exit point where vehicles leave the network.
- Exact API shape is deferred, but sink semantics are confirmed.

### 3.6 Simulation Engine

- A central simulation engine will coordinate time evolution.
- Engine style (discrete-event vs time-step) is not frozen in this document yet.

---

## 4) Queueing model (agreed so far)

Current agreed queue ownership:

- Road-level queue exists (`Road.queue` of vehicles).
- Junction-level queueing also exists (queue per attached road at junction).

This means both roads and junctions may contain queue structures in the design.
Exact handoff semantics between these queues will be refined in a follow-up design pass.

---

## 5) Routing and movement (high-level agreement)

- Vehicles must travel from source to destination across multiple junctions/roads.
- A route-discovery/path-selection mechanism is required.
- Exact algorithm choice is not finalized in this document.

---

## 6) Centralized logging recommendation

Suggested approach: use Python’s standard `logging` module with a centralized logger setup in the library.

### Recommendation

- Create a shared logger factory/config function (single place) inside `traffic_sim`.
- Use hierarchical logger names, e.g.:
  - `traffic_sim.engine`
  - `traffic_sim.junction`
  - `traffic_sim.road`
  - `traffic_sim.source`
- Log to:
  1. console (human-readable), and
  2. file (structured enough for post-run stats/debug).

### Why this is preferred

- Consistent formatting and log levels across modules.
- Easy to switch verbosity (`DEBUG`, `INFO`, `WARNING`).
- No tight coupling between simulation logic and print statements.
- Supports later conversion to JSON logs if needed.

### Suggested minimum logged events

- vehicle generated
- vehicle enqueued/dequeued (road/junction)
- route chosen/next hop decision
- vehicle exit at sink
- per-step or periodic queue snapshot
- simulation start/end summary

---

## 7) Agreed constraints for `main.py`

- `main.py` defines the network topology by connecting roads and junctions.
- `main.py` attaches sources and sinks.
- `main.py` starts simulation execution.
- For final demo day, only `main.py` should need topology edits.

---

## 8) Open items for next design iteration

The following are intentionally not finalized yet and should be settled before implementation:

1. Exact queue handoff policy between road and junction queues.
2. Junction scheduling policy when competing incoming flows exist.
3. Pathfinding algorithm and when routes are computed (precomputed vs dynamic).
4. Time model choice (fixed time-step vs discrete-event).
5. Statistics schema (exact metrics + output format/file).

---

## 9) Non-implementation note

This document is design-only and intentionally contains no implementation details or code.
