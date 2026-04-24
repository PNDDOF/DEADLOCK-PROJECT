from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, List, Optional, Set, Tuple


@dataclass(frozen=True)
class Resource:
    name: str


@dataclass(frozen=True)
class Process:
    name: str
    holds: Tuple[str, ...]
    requests: Tuple[str, ...]


@dataclass(frozen=True)
class Scenario:
    name: str
    description: str
    resources: Tuple[Resource, ...]
    processes: Tuple[Process, ...]


@dataclass(frozen=True)
class DetectionResult:
    deadlock: bool
    wait_for_graph: Dict[str, List[str]]
    cycle: List[str]
    explanations: List[str]


def build_resource_owner_map(scenario: Scenario) -> Dict[str, str]:
    owners: Dict[str, str] = {}
    for process in scenario.processes:
        for resource_name in process.holds:
            if resource_name in owners:
                current_owner = owners[resource_name]
                raise ValueError(
                    f"Resource {resource_name} is assigned to both {current_owner} and {process.name}."
                )
            owners[resource_name] = process.name
    return owners


def build_wait_for_graph(scenario: Scenario) -> Tuple[Dict[str, List[str]], List[str]]:
    owners = build_resource_owner_map(scenario)
    graph: Dict[str, List[str]] = {process.name: [] for process in scenario.processes}
    explanations: List[str] = []

    for process in scenario.processes:
        for resource_name in process.requests:
            owner = owners.get(resource_name)
            if owner is None:
                explanations.append(
                    f"{process.name} requests {resource_name}, but {resource_name} is free."
                )
                continue

            if owner == process.name:
                explanations.append(
                    f"{process.name} already owns {resource_name}, so this request is ignored."
                )
                continue

            graph[process.name].append(owner)
            explanations.append(
                f"{process.name} waits for {resource_name}, which is currently held by {owner}."
            )

    for node, neighbors in graph.items():
        graph[node] = sorted(set(neighbors))

    return graph, explanations


def find_cycle(graph: Dict[str, List[str]]) -> List[str]:
    visited: Set[str] = set()
    visiting: Set[str] = set()
    stack: List[str] = []

    def dfs(node: str) -> Optional[List[str]]:
        visited.add(node)
        visiting.add(node)
        stack.append(node)

        for neighbor in graph.get(node, []):
            if neighbor not in visited:
                found = dfs(neighbor)
                if found:
                    return found
            elif neighbor in visiting:
                start_index = stack.index(neighbor)
                return stack[start_index:] + [neighbor]

        visiting.remove(node)
        stack.pop()
        return None

    for node in graph:
        if node not in visited:
            found = dfs(node)
            if found:
                return found
    return []


def detect_deadlock(scenario: Scenario) -> DetectionResult:
    graph, explanations = build_wait_for_graph(scenario)
    cycle = find_cycle(graph)
    deadlock = len(cycle) > 0

    if deadlock:
        cycle_text = " -> ".join(cycle)
        explanations.append(f"Deadlock detected because a wait cycle exists: {cycle_text}.")
    else:
        explanations.append("No wait cycle was found, so no deadlock is currently detected.")

    return DetectionResult(
        deadlock=deadlock,
        wait_for_graph=graph,
        cycle=cycle,
        explanations=explanations,
    )
