"""
Smart Task Scheduler - Core Algorithms
Implements Greedy, EDF, Dynamic Programming, and Topological Sort scheduling.
"""

from dataclasses import dataclass, field
from typing import List, Optional, Dict, Tuple
import heapq


@dataclass
class Task:
    id: str
    name: str
    duration: int          # in minutes
    deadline: int          # minutes from time 0
    priority: int          # 1 (low) to 10 (high)
    dependencies: List[str] = field(default_factory=list)
    value: int = 1         # reward/value for completing the task

    def to_dict(self):
        return {
            "id": self.id,
            "name": self.name,
            "duration": self.duration,
            "deadline": self.deadline,
            "priority": self.priority,
            "dependencies": self.dependencies,
            "value": self.value,
        }


@dataclass
class ScheduledTask:
    task: Task
    start_time: int
    end_time: int
    status: str = "scheduled"   # scheduled | late | missed

    def to_dict(self):
        return {
            **self.task.to_dict(),
            "start_time": self.start_time,
            "end_time": self.end_time,
            "status": self.status,
        }


# ---------------------------------------------------------------------------
# Topological Sort (dependency ordering)
# ---------------------------------------------------------------------------

def topological_sort(tasks: List[Task]) -> List[Task]:
    """Return tasks ordered so every dependency comes before its dependent."""
    task_map = {t.id: t for t in tasks}
    visited: set = set()
    order: List[Task] = []

    def dfs(task_id: str, stack: set):
        if task_id in stack:
            raise ValueError(f"Circular dependency detected at task '{task_id}'")
        if task_id in visited:
            return
        stack.add(task_id)
        for dep_id in task_map[task_id].dependencies:
            if dep_id not in task_map:
                raise ValueError(f"Unknown dependency '{dep_id}'")
            dfs(dep_id, stack)
        stack.discard(task_id)
        visited.add(task_id)
        order.append(task_map[task_id])

    for task in tasks:
        dfs(task.id, set())

    return order


# ---------------------------------------------------------------------------
# Greedy Scheduler (highest priority first)
# ---------------------------------------------------------------------------

def greedy_schedule(tasks: List[Task]) -> List[ScheduledTask]:
    """Schedule tasks greedily by descending priority, respecting dependencies."""
    ordered = topological_sort(tasks)
    ordered.sort(key=lambda t: -t.priority)

    scheduled: List[ScheduledTask] = []
    current_time = 0

    for task in ordered:
        # Ensure all dependencies are finished
        dep_end = 0
        for s in scheduled:
            if s.task.id in task.dependencies:
                dep_end = max(dep_end, s.end_time)
        start = max(current_time, dep_end)
        end = start + task.duration
        status = "late" if end > task.deadline else "scheduled"
        scheduled.append(ScheduledTask(task, start, end, status))
        current_time = end

    return scheduled


# ---------------------------------------------------------------------------
# Earliest Deadline First (EDF)
# ---------------------------------------------------------------------------

def edf_schedule(tasks: List[Task]) -> List[ScheduledTask]:
    """Schedule tasks using Earliest Deadline First, respecting dependencies."""
    task_map = {t.id: t for t in tasks}
    finish_time: Dict[str, int] = {}
    scheduled: List[ScheduledTask] = []
    remaining = list(tasks)
    current_time = 0

    while remaining:
        # Find tasks whose dependencies are all satisfied
        ready = [
            t for t in remaining
            if all(dep in finish_time for dep in t.dependencies)
        ]
        if not ready:
            # Advance time to the earliest finishing dependency
            min_finish = min(
                finish_time[dep]
                for t in remaining
                for dep in t.dependencies
                if dep not in finish_time
            )
            current_time = min_finish
            continue

        # Pick the task with the earliest deadline
        ready.sort(key=lambda t: t.deadline)
        task = ready[0]
        remaining.remove(task)

        start = max(current_time, max((finish_time.get(d, 0) for d in task.dependencies), default=0))
        end = start + task.duration
        finish_time[task.id] = end
        status = "late" if end > task.deadline else "scheduled"
        scheduled.append(ScheduledTask(task, start, end, status))
        current_time = end

    return scheduled


# ---------------------------------------------------------------------------
# Dynamic Programming (0/1 Knapsack — maximise value within time budget)
# ---------------------------------------------------------------------------

def dp_schedule(tasks: List[Task], time_budget: int) -> Tuple[List[ScheduledTask], int]:
    """
    Select and schedule the subset of tasks that maximises total value
    while fitting within `time_budget` minutes (ignores dependency order
    for selection; applies topo-sort for scheduling order).
    """
    n = len(tasks)
    # DP table: dp[i][w] = max value using first i tasks with w minutes available
    dp = [[0] * (time_budget + 1) for _ in range(n + 1)]

    for i, task in enumerate(tasks, 1):
        for w in range(time_budget + 1):
            dp[i][w] = dp[i - 1][w]
            if task.duration <= w:
                dp[i][w] = max(dp[i][w], dp[i - 1][w - task.duration] + task.value)

    # Backtrack to find selected tasks
    selected_ids = set()
    w = time_budget
    for i in range(n, 0, -1):
        if dp[i][w] != dp[i - 1][w]:
            selected_ids.add(tasks[i - 1].id)
            w -= tasks[i - 1].duration

    selected = [t for t in tasks if t.id in selected_ids]

    # Sort selected tasks via topological order then schedule sequentially
    try:
        ordered = topological_sort(selected)
    except ValueError:
        ordered = selected  # fallback: ignore dep errors

    scheduled: List[ScheduledTask] = []
    current_time = 0
    finish_time: Dict[str, int] = {}

    for task in ordered:
        dep_end = max((finish_time.get(d, 0) for d in task.dependencies), default=0)
        start = max(current_time, dep_end)
        end = start + task.duration
        finish_time[task.id] = end
        status = "late" if end > task.deadline else "scheduled"
        scheduled.append(ScheduledTask(task, start, end, status))
        current_time = end

    total_value = sum(t.task.value for t in scheduled)
    return scheduled, total_value
