# Deadlock Detection Visualization System

This project implements a simple deadlock detection simulator in Python and visualizes the resource-allocation graph with Tkinter.

## Features

- Models processes and single-instance resources
- Builds a wait-for graph from the current allocations and requests
- Detects deadlock by searching for cycles in the wait-for graph
- Visualizes processes, resources, request edges, and allocation edges
- Includes ready-made demo scenarios for both deadlock and non-deadlock states
- Animates the detected deadlock cycle for presentation/demo purposes

## Files

- `app.py`: Tkinter desktop application and graph visualization
- `deadlock_model.py`: scenario model, wait-for graph builder, and deadlock detector
- `scenarios.py`: built-in demo scenarios

## Run

```bash
python app.py
```

## How It Works

1. Each process may hold one or more resources.
2. Each process may request one or more resources.
3. If a requested resource is already held by another process, a wait-for edge is created.
4. A deadlock is detected if the wait-for graph contains a cycle.

## Notes

- This version focuses on **single-instance resources**, which keeps the deadlock detection logic clear and easy to explain in a project demo.
- The app is self-contained and uses only the Python standard library.
