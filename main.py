#!/usr/bin/env python3
"""
Smart Task Scheduler — CLI
Usage:
    python main.py --algo greedy
    python main.py --algo edf
    python main.py --algo dp --budget 120
    python main.py --algo edf --tasks data/sample_tasks.json
"""

import argparse
import json
import os
import sys

from scheduler import Task, greedy_schedule, edf_schedule, dp_schedule

COLORS = {
    "header": "\033[95m",
    "blue": "\033[94m",
    "green": "\033[92m",
    "yellow": "\033[93m",
    "red": "\033[91m",
    "bold": "\033[1m",
    "end": "\033[0m",
}

def color(text, *codes):
    return "".join(COLORS[c] for c in codes) + text + COLORS["end"]


def load_tasks(path: str):
    with open(path) as f:
        data = json.load(f)
    tasks_data = data.get("tasks", data) if isinstance(data, dict) else data
    return [Task(**t) for t in tasks_data]


def print_schedule(result, algo: str, total_value=None):
    print()
    print(color(f"  Smart Task Scheduler — {algo.upper()} Algorithm  ", "bold", "header"))
    print(color("  " + "─" * 60, "blue"))
    header = f"  {'ID':<12} {'Name':<22} {'Start':>6} {'End':>6} {'Deadline':>9} {'Status':<12}"
    print(color(header, "bold"))
    print(color("  " + "─" * 60, "blue"))

    for s in result:
        status_color = "green" if s.status == "scheduled" else "red"
        row = (
            f"  {s.task.id:<12} {s.task.name:<22} "
            f"{s.start_time:>6} {s.end_time:>6} {s.task.deadline:>9}  "
            f"{color(s.status, status_color)}"
        )
        print(row)

    print(color("  " + "─" * 60, "blue"))
    on_time = sum(1 for s in result if s.status == "scheduled")
    late = len(result) - on_time
    print(f"  Scheduled: {color(str(on_time), 'green')}  Late: {color(str(late), 'yellow')}", end="")
    if total_value is not None:
        print(f"  Total Value: {color(str(total_value), 'blue')}", end="")
    print("\n")


def main():
    parser = argparse.ArgumentParser(description="Smart Task Scheduler CLI")
    parser.add_argument("--algo", choices=["greedy", "edf", "dp"], default="edf",
                        help="Scheduling algorithm (default: edf)")
    parser.add_argument("--tasks", default="data/sample_tasks.json",
                        help="Path to tasks JSON file")
    parser.add_argument("--budget", type=int, default=300,
                        help="Time budget in minutes (used by dp algorithm)")
    args = parser.parse_args()

    tasks_path = args.tasks
    if not os.path.isabs(tasks_path):
        tasks_path = os.path.join(os.path.dirname(__file__), tasks_path)

    if not os.path.exists(tasks_path):
        print(color(f"Error: tasks file not found at '{tasks_path}'", "red"))
        sys.exit(1)

    tasks = load_tasks(tasks_path)
    print(color(f"\n  Loaded {len(tasks)} tasks from '{args.tasks}'", "blue"))

    total_value = None
    if args.algo == "greedy":
        result = greedy_schedule(tasks)
    elif args.algo == "edf":
        result = edf_schedule(tasks)
    else:
        result, total_value = dp_schedule(tasks, args.budget)

    print_schedule(result, args.algo, total_value)


if __name__ == "__main__":
    main()
