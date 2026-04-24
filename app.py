from __future__ import annotations

import math
import tkinter as tk
from tkinter import ttk

from deadlock_model import DetectionResult, Scenario, detect_deadlock
from scenarios import SCENARIOS


class DeadlockVisualizerApp:
    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.root.title("Deadlock Detection Visualization System")
        self.root.geometry("1180x780")
        self.root.minsize(1000, 700)

        self.colors = {
            "page": "#f4f1ea",
            "panel": "#fbf8f2",
            "sidebar": "#efe7d8",
            "header": "#12344d",
            "header_text": "#f7f4ee",
            "subtle_text": "#6b7280",
            "process": "#2f6c9f",
            "process_outline": "#14344d",
            "resource": "#e7b84b",
            "resource_outline": "#7d5a12",
            "request": "#d35548",
            "allocation": "#2c8c69",
            "cycle": "#cf4238",
            "active": "#ff7a2f",
            "active_ring": "#ffd166",
            "shadow": "#ded5c7",
            "canvas_grid": "#ece5d8",
        }

        self.current_scenario: Scenario = SCENARIOS["Classic Deadlock"]
        self.current_result: DetectionResult | None = None
        self.animation_step = 0
        self.animation_job: str | None = None
        self.process_positions: dict[str, tuple[float, float]] = {}
        self.resource_positions: dict[str, tuple[float, float]] = {}

        self._configure_styles()
        self._build_ui()
        self.load_selected_scenario()

    def _configure_styles(self) -> None:
        style = ttk.Style()
        if "vista" in style.theme_names():
            style.theme_use("vista")
        style.configure("TButton", font=("Segoe UI", 10, "bold"), padding=(10, 8))
        style.configure("TCombobox", padding=6)

    def _build_ui(self) -> None:
        self.root.configure(bg=self.colors["page"])

        header = tk.Frame(self.root, bg=self.colors["header"], padx=22, pady=18)
        header.pack(fill="x")

        tk.Label(
            header,
            text="Deadlock Detection Visualization System",
            font=("Georgia", 23, "bold"),
            fg=self.colors["header_text"],
            bg=self.colors["header"],
        ).pack(anchor="w")

        tk.Label(
            header,
            text="Resource-allocation graph, wait analysis, and animated deadlock path in one view.",
            font=("Segoe UI", 11),
            fg="#d7e2ef",
            bg=self.colors["header"],
        ).pack(anchor="w", pady=(4, 0))

        controls = tk.Frame(self.root, bg=self.colors["page"], padx=18, pady=14)
        controls.pack(fill="x")

        tk.Label(
            controls,
            text="Scenario",
            font=("Segoe UI", 11, "bold"),
            bg=self.colors["page"],
            fg=self.colors["header"],
        ).grid(row=0, column=0, sticky="w")

        self.scenario_var = tk.StringVar(value=self.current_scenario.name)
        scenario_box = ttk.Combobox(
            controls,
            textvariable=self.scenario_var,
            values=list(SCENARIOS.keys()),
            state="readonly",
            width=28,
        )
        scenario_box.grid(row=0, column=1, padx=(10, 18), sticky="w")
        scenario_box.bind("<<ComboboxSelected>>", lambda _event: self.load_selected_scenario())

        ttk.Button(controls, text="Load Scenario", command=self.load_selected_scenario).grid(
            row=0, column=2, padx=6
        )
        ttk.Button(controls, text="Run Detection", command=self.run_detection).grid(
            row=0, column=3, padx=6
        )
        ttk.Button(controls, text="Animate Cycle", command=self.animate_cycle).grid(
            row=0, column=4, padx=6
        )
        ttk.Button(controls, text="Reset Highlight", command=self.reset_highlight).grid(
            row=0, column=5, padx=6
        )

        body = tk.Frame(self.root, bg=self.colors["page"], padx=18, pady=6)
        body.pack(fill="both", expand=True)
        body.grid_columnconfigure(0, weight=3)
        body.grid_columnconfigure(1, weight=2)
        body.grid_rowconfigure(0, weight=1)

        self.canvas = tk.Canvas(
            body,
            bg=self.colors["panel"],
            highlightthickness=0,
        )
        self.canvas.grid(row=0, column=0, sticky="nsew", padx=(0, 14))
        self.canvas.bind("<Configure>", lambda _event: self.draw_graph())

        sidebar = tk.Frame(body, bg=self.colors["sidebar"], padx=16, pady=16)
        sidebar.grid(row=0, column=1, sticky="nsew")
        sidebar.grid_rowconfigure(6, weight=1)
        sidebar.grid_columnconfigure(0, weight=1)

        tk.Label(
            sidebar,
            text="Scenario Description",
            font=("Georgia", 15, "bold"),
            fg=self.colors["header"],
            bg=self.colors["sidebar"],
        ).grid(row=0, column=0, sticky="w")

        self.description_label = tk.Label(
            sidebar,
            text="",
            font=("Segoe UI", 10),
            wraplength=320,
            justify="left",
            bg=self.colors["sidebar"],
            fg="#222222",
        )
        self.description_label.grid(row=1, column=0, sticky="ew", pady=(8, 14))

        self.status_label = tk.Label(
            sidebar,
            text="Status: Not analyzed yet",
            font=("Segoe UI", 11, "bold"),
            justify="left",
            anchor="w",
            bg=self.colors["sidebar"],
            fg="#7a3d13",
        )
        self.status_label.grid(row=2, column=0, sticky="ew", pady=(0, 10))

        self.stats_label = tk.Label(
            sidebar,
            text="",
            font=("Segoe UI", 10),
            justify="left",
            anchor="w",
            bg=self.colors["sidebar"],
            fg=self.colors["subtle_text"],
        )
        self.stats_label.grid(row=3, column=0, sticky="ew", pady=(0, 14))

        tk.Label(
            sidebar,
            text="Detection Log",
            font=("Georgia", 15, "bold"),
            fg=self.colors["header"],
            bg=self.colors["sidebar"],
        ).grid(row=4, column=0, sticky="w")

        self.log_text = tk.Text(
            sidebar,
            height=18,
            wrap="word",
            font=("Consolas", 10),
            bg="#fffdf7",
            fg="#202020",
            relief="flat",
            padx=10,
            pady=10,
        )
        self.log_text.grid(row=5, column=0, sticky="nsew")
        self.log_text.configure(state="disabled")

        legend = tk.Frame(self.root, bg=self.colors["page"], padx=18, pady=10)
        legend.pack(fill="x")

        tk.Label(
            legend,
            text=(
                "Legend: blue circles = processes | gold squares = resources | "
                "green flow = allocation | coral dashed flow = request | "
                "orange glow = animated deadlock path"
            ),
            font=("Segoe UI", 10),
            bg=self.colors["page"],
            fg="#444444",
        ).pack(anchor="w")

    def load_selected_scenario(self) -> None:
        self.stop_animation()
        self.current_scenario = SCENARIOS[self.scenario_var.get()]
        self.current_result = None
        self.description_label.configure(text=self.current_scenario.description)
        self.stats_label.configure(
            text=(
                f"Processes: {len(self.current_scenario.processes)}\n"
                f"Resources: {len(self.current_scenario.resources)}"
            )
        )
        self.status_label.configure(text="Status: Not analyzed yet", fg="#7a3d13")
        self.write_log(
            "Scenario loaded.\n"
            "Press 'Run Detection' to build the wait-for graph and check for deadlock."
        )
        self.draw_graph()

    def run_detection(self) -> None:
        self.stop_animation()
        self.current_result = detect_deadlock(self.current_scenario)
        if self.current_result.deadlock:
            cycle_text = " -> ".join(self.current_result.cycle)
            self.status_label.configure(
                text=f"Status: Deadlock detected\nCycle: {cycle_text}",
                fg="#9d1c1c",
            )
        else:
            self.status_label.configure(
                text="Status: No deadlock detected",
                fg="#1e6b34",
            )
        self.write_log("\n".join(self.current_result.explanations))
        self.draw_graph()

    def animate_cycle(self) -> None:
        if not self.current_result:
            self.run_detection()
        if not self.current_result or not self.current_result.deadlock:
            return
        self.stop_animation()
        self.animation_step = -1
        self._animate_next_step()

    def _animate_next_step(self) -> None:
        cycle_path = self._cycle_path()
        if not cycle_path:
            return
        self.animation_step = (self.animation_step + 1) % len(cycle_path)
        active_waiter, active_resource = cycle_path[self.animation_step]
        self.draw_graph(
            highlight_node=active_waiter,
            highlight_resource=active_resource,
            active_edge=(active_waiter, active_resource),
        )
        self.animation_job = self.root.after(420, self._animate_next_step)

    def reset_highlight(self) -> None:
        self.stop_animation()
        self.draw_graph()

    def stop_animation(self) -> None:
        if self.animation_job is not None:
            self.root.after_cancel(self.animation_job)
            self.animation_job = None

    def write_log(self, text: str) -> None:
        self.log_text.configure(state="normal")
        self.log_text.delete("1.0", tk.END)
        self.log_text.insert(tk.END, text)
        self.log_text.configure(state="disabled")

    def draw_graph(
        self,
        highlight_node: str | None = None,
        highlight_resource: str | None = None,
        active_edge: tuple[str, str] | None = None,
    ) -> None:
        self.canvas.delete("all")
        width = max(self.canvas.winfo_width(), 700)
        height = max(self.canvas.winfo_height(), 520)
        self._draw_canvas_backdrop(width, height)

        process_names = [process.name for process in self.current_scenario.processes]
        resource_names = [resource.name for resource in self.current_scenario.resources]

        process_slots = self._layout_positions(
            width=width,
            height=height,
            count=len(process_names),
            y_ratio=0.33,
            start_margin=140,
        )
        resource_slots = self._layout_positions(
            width=width,
            height=height,
            count=len(resource_names),
            y_ratio=0.73,
            start_margin=140,
        )

        self.process_positions = dict(zip(process_names, process_slots.values()))
        self.resource_positions = dict(zip(resource_names, resource_slots.values()))

        cycle_nodes = set()
        if self.current_result and self.current_result.deadlock:
            cycle_nodes = set(self.current_result.cycle[:-1])
        allocation_cycle_edges = self._allocation_cycle_edges()

        for process in self.current_scenario.processes:
            process_pos = self.process_positions[process.name]

            for resource_name in process.holds:
                resource_pos = self.resource_positions[resource_name]
                allocation_active = active_edge is not None and allocation_cycle_edges.get(
                    active_edge
                ) == (process.name, resource_name)
                self._draw_arrow(
                    process_pos,
                    resource_pos,
                    color=self.colors["allocation"],
                    dash=(),
                    width=4 if allocation_active else 3,
                    highlight=allocation_active,
                    direction="allocation",
                )

            for resource_name in process.requests:
                resource_pos = self.resource_positions[resource_name]
                self._draw_arrow(
                    resource_pos,
                    process_pos,
                    color=self.colors["request"],
                    dash=(8, 5),
                    width=3,
                    highlight=active_edge == (process.name, resource_name),
                    direction="request",
                )

        for process_name, position in self.process_positions.items():
            self._draw_process_node(
                process_name,
                position,
                in_cycle=process_name in cycle_nodes,
                active=process_name == highlight_node,
            )

        for resource_name, position in self.resource_positions.items():
            self._draw_resource_node(
                resource_name,
                position,
                active=resource_name == highlight_resource,
            )

        self.canvas.create_text(
            36,
            34,
            anchor="w",
            text=self.current_scenario.name,
            font=("Georgia", 20, "bold"),
            fill=self.colors["header"],
        )
        self.canvas.create_text(
            36,
            62,
            anchor="w",
            text="Resource-allocation graph",
            font=("Segoe UI", 10),
            fill=self.colors["subtle_text"],
        )

    def _draw_canvas_backdrop(self, width: int, height: int) -> None:
        self.canvas.create_rectangle(0, 0, width, height, fill=self.colors["panel"], outline="")
        self.canvas.create_oval(
            width - 280,
            -80,
            width + 120,
            240,
            fill="#f1e3c9",
            outline="",
        )
        self.canvas.create_oval(
            -180,
            height - 220,
            240,
            height + 120,
            fill="#e3edf2",
            outline="",
        )
        for x in range(40, width, 64):
            self.canvas.create_line(
                x,
                90,
                x,
                height - 30,
                fill=self.colors["canvas_grid"],
                width=1,
            )

    def _layout_positions(
        self,
        *,
        width: int,
        height: int,
        count: int,
        y_ratio: float,
        start_margin: int,
    ) -> dict[str, tuple[float, float]]:
        if count == 0:
            return {}
        y = height * y_ratio
        usable_width = max(width - (2 * start_margin), 1)
        gap = usable_width / max(count - 1, 1)
        return {
            f"slot_{index}": (start_margin + gap * index, y)
            for index in range(count)
        }

    def _draw_process_node(
        self,
        name: str,
        position: tuple[float, float],
        *,
        in_cycle: bool,
        active: bool,
    ) -> None:
        x, y = position
        radius = 34
        shadow_offset = 7

        self.canvas.create_oval(
            x - radius + shadow_offset,
            y - radius + shadow_offset + 6,
            x + radius + shadow_offset,
            y + radius + shadow_offset + 6,
            fill=self.colors["shadow"],
            outline="",
        )

        if active:
            fill = self.colors["active"]
            outline = "#7a1f00"
            border_width = 5
        elif in_cycle:
            fill = self.colors["cycle"]
            outline = "#7a1f1f"
            border_width = 4
        else:
            fill = self.colors["process"]
            outline = self.colors["process_outline"]
            border_width = 3

        self.canvas.create_oval(
            x - radius,
            y - radius,
            x + radius,
            y + radius,
            fill=fill,
            outline=outline,
            width=border_width,
        )
        self.canvas.create_text(
            x,
            y,
            text=name,
            font=("Segoe UI", 12, "bold"),
            fill="#ffffff",
        )
        if active:
            self.canvas.create_oval(
                x - radius - 10,
                y - radius - 10,
                x + radius + 10,
                y + radius + 10,
                outline=self.colors["active_ring"],
                width=4,
            )

    def _draw_resource_node(
        self,
        name: str,
        position: tuple[float, float],
        *,
        active: bool,
    ) -> None:
        x, y = position
        size = 32
        shadow_offset = 7

        self.canvas.create_rectangle(
            x - size + shadow_offset,
            y - size + shadow_offset + 6,
            x + size + shadow_offset,
            y + size + shadow_offset + 6,
            fill=self.colors["shadow"],
            outline="",
        )

        if active:
            fill = "#ffd166"
            outline = "#b86a00"
            border_width = 5
        else:
            fill = self.colors["resource"]
            outline = self.colors["resource_outline"]
            border_width = 3

        self.canvas.create_rectangle(
            x - size,
            y - size,
            x + size,
            y + size,
            fill=fill,
            outline=outline,
            width=border_width,
        )
        self.canvas.create_text(
            x,
            y,
            text=name,
            font=("Segoe UI", 12, "bold"),
            fill="#2b2110",
        )

    def _draw_arrow(
        self,
        start: tuple[float, float],
        end: tuple[float, float],
        *,
        color: str,
        dash: tuple[int, ...],
        width: int,
        highlight: bool,
        direction: str,
    ) -> None:
        x1, y1 = start
        x2, y2 = end
        dx = x2 - x1
        dy = y2 - y1
        distance = max(math.hypot(dx, dy), 1.0)
        offset = 40

        start_x = x1 + (dx / distance) * offset
        start_y = y1 + (dy / distance) * offset
        end_x = x2 - (dx / distance) * offset
        end_y = y2 - (dy / distance) * offset

        control_shift = 34 if direction == "request" else -34
        control_x = (start_x + end_x) / 2 + control_shift
        control_y = (start_y + end_y) / 2

        if highlight:
            self.canvas.create_line(
                start_x,
                start_y,
                control_x,
                control_y,
                end_x,
                end_y,
                fill=self.colors["active_ring"],
                width=width + 6,
                dash=(),
                smooth=True,
            )

        self.canvas.create_line(
            start_x,
            start_y,
            control_x,
            control_y,
            end_x,
            end_y,
            fill=self.colors["active"] if highlight else color,
            width=width,
            dash=dash,
            arrow=tk.LAST,
            arrowshape=(14, 16, 6),
            smooth=True,
        )

    def _cycle_path(self) -> list[tuple[str, str]]:
        if not self.current_result or not self.current_result.deadlock:
            return []

        owner_for_resource = {
            resource_name: process.name
            for process in self.current_scenario.processes
            for resource_name in process.holds
        }

        path: list[tuple[str, str]] = []
        for index in range(len(self.current_result.cycle) - 1):
            waiter = self.current_result.cycle[index]
            owner = self.current_result.cycle[index + 1]
            process = next(proc for proc in self.current_scenario.processes if proc.name == waiter)
            for resource_name in process.requests:
                if owner_for_resource.get(resource_name) == owner:
                    path.append((waiter, resource_name))
                    break
        return path

    def _allocation_cycle_edges(self) -> dict[tuple[str, str], tuple[str, str]]:
        allocations: dict[tuple[str, str], tuple[str, str]] = {}
        owner_for_resource = {
            resource_name: process.name
            for process in self.current_scenario.processes
            for resource_name in process.holds
        }
        for waiter, resource_name in self._cycle_path():
            owner = owner_for_resource.get(resource_name)
            if owner is not None:
                allocations[(waiter, resource_name)] = (owner, resource_name)
        return allocations


def main() -> None:
    root = tk.Tk()
    DeadlockVisualizerApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
