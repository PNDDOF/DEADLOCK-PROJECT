from __future__ import annotations

from deadlock_model import Process, Resource, Scenario


SCENARIOS = {
    "Classic Deadlock": Scenario(
        name="Classic Deadlock",
        description=(
            "Two processes each hold one resource and request the other. "
            "This creates a circular wait."
        ),
        resources=(Resource("R1"), Resource("R2")),
        processes=(
            Process(name="P1", holds=("R1",), requests=("R2",)),
            Process(name="P2", holds=("R2",), requests=("R1",)),
        ),
    ),
    "Three-Process Deadlock": Scenario(
        name="Three-Process Deadlock",
        description=(
            "A longer cycle where every process is waiting on a resource held by the next one."
        ),
        resources=(Resource("R1"), Resource("R2"), Resource("R3")),
        processes=(
            Process(name="P1", holds=("R1",), requests=("R2",)),
            Process(name="P2", holds=("R2",), requests=("R3",)),
            Process(name="P3", holds=("R3",), requests=("R1",)),
        ),
    ),
    "Safe State": Scenario(
        name="Safe State",
        description=(
            "Requests exist, but they do not form a cycle in the wait-for graph."
        ),
        resources=(Resource("R1"), Resource("R2"), Resource("R3")),
        processes=(
            Process(name="P1", holds=("R1",), requests=("R2",)),
            Process(name="P2", holds=("R2",), requests=()),
            Process(name="P3", holds=(), requests=("R1",)),
        ),
    ),
    "Free Resource": Scenario(
        name="Free Resource",
        description=(
            "A process requests a resource that is currently free, so it does not wait for anyone."
        ),
        resources=(Resource("R1"), Resource("R2"), Resource("R3")),
        processes=(
            Process(name="P1", holds=("R1",), requests=("R3",)),
            Process(name="P2", holds=("R2",), requests=()),
            Process(name="P3", holds=(), requests=()),
        ),
    ),
}
