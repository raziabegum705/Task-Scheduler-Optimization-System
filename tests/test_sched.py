"""
Unit Tests for Smart Task Scheduler
Run with: python tests/test_sched.py
"""

import sys
import os
import unittest

# Make sure we can import from parent dir
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from scheduler import (
    Task, greedy_schedule, edf_schedule, dp_schedule, topological_sort
)


def make_task(id, name, duration, deadline, priority=5, deps=None, value=1):
    return Task(id=id, name=name, duration=duration, deadline=deadline,
                priority=priority, dependencies=deps or [], value=value)


class TestTopologicalSort(unittest.TestCase):

    def test_no_dependencies(self):
        """Tasks with no deps can be returned in any order."""
        tasks = [make_task("A", "A", 10, 100), make_task("B", "B", 10, 100)]
        ordered = topological_sort(tasks)
        self.assertEqual(len(ordered), 2)

    def test_simple_chain(self):
        """A → B: A must appear before B."""
        a = make_task("A", "A", 10, 100)
        b = make_task("B", "B", 10, 100, deps=["A"])
        ordered = topological_sort([b, a])
        ids = [t.id for t in ordered]
        self.assertLess(ids.index("A"), ids.index("B"))

    def test_circular_dependency_raises(self):
        """A ↔ B circular dependency must raise ValueError."""
        a = make_task("A", "A", 10, 100, deps=["B"])
        b = make_task("B", "B", 10, 100, deps=["A"])
        with self.assertRaises(ValueError):
            topological_sort([a, b])


class TestGreedyScheduler(unittest.TestCase):

    def test_higher_priority_scheduled_first(self):
        """Greedy should start the highest-priority task first."""
        low  = make_task("L", "Low",  10, 200, priority=2)
        high = make_task("H", "High", 10, 200, priority=9)
        result = greedy_schedule([low, high])
        self.assertEqual(result[0].task.id, "H")

    def test_all_tasks_scheduled(self):
        """Every task must appear in the schedule."""
        tasks = [make_task(str(i), f"T{i}", 10, 500) for i in range(5)]
        result = greedy_schedule(tasks)
        self.assertEqual(len(result), 5)

    def test_no_overlap(self):
        """No two tasks should overlap in time."""
        tasks = [make_task(str(i), f"T{i}", 15, 500, priority=i) for i in range(4)]
        result = greedy_schedule(tasks)
        for i in range(len(result) - 1):
            self.assertLessEqual(result[i].end_time, result[i + 1].start_time)


class TestEDFScheduler(unittest.TestCase):

    def test_earliest_deadline_goes_first(self):
        """EDF should pick the task with the soonest deadline first."""
        late_task  = make_task("L", "Late",  10, 200)
        early_task = make_task("E", "Early", 10,  50)
        result = edf_schedule([late_task, early_task])
        self.assertEqual(result[0].task.id, "E")

    def test_dependency_respected(self):
        """Dependent task must start after its dependency finishes."""
        a = make_task("A", "A", 20, 100)
        b = make_task("B", "B", 10,  50, deps=["A"])   # tight deadline but depends on A
        result = edf_schedule([a, b])
        a_sched = next(s for s in result if s.task.id == "A")
        b_sched = next(s for s in result if s.task.id == "B")
        self.assertGreaterEqual(b_sched.start_time, a_sched.end_time)

    def test_late_status_flagged(self):
        """A task that finishes after its deadline must be marked 'late'."""
        task = make_task("X", "X", 50, 30)   # duration 50 > deadline 30
        result = edf_schedule([task])
        self.assertEqual(result[0].status, "late")


class TestDPScheduler(unittest.TestCase):

    def test_value_maximised(self):
        """DP should prefer higher-value tasks when budget is tight."""
        cheap = make_task("C", "Cheap",  10, 200, value=1)
        rich  = make_task("R", "Rich",   10, 200, value=9)
        result, total = dp_schedule([cheap, rich], time_budget=10)
        ids = [s.task.id for s in result]
        self.assertIn("R", ids)
        self.assertEqual(total, 9)

    def test_respects_budget(self):
        """Total duration of selected tasks must not exceed the time budget."""
        tasks = [make_task(str(i), f"T{i}", 30, 500, value=5) for i in range(5)]
        result, _ = dp_schedule(tasks, time_budget=60)
        total_duration = sum(s.task.duration for s in result)
        self.assertLessEqual(total_duration, 60)

    def test_empty_budget_returns_empty(self):
        """Budget of 0 should result in an empty schedule."""
        tasks = [make_task("A", "A", 10, 100, value=5)]
        result, total = dp_schedule(tasks, time_budget=0)
        self.assertEqual(len(result), 0)
        self.assertEqual(total, 0)


if __name__ == "__main__":
    loader = unittest.TestLoader()
    suite = loader.loadTestsFromModule(sys.modules[__name__])
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    sys.exit(0 if result.wasSuccessful() else 1)
