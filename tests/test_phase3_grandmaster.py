"""
Grandmaster Unit Tests for Phase 3 (Worker Scheduling System).
Verifies WorkerAssignment, WorkerManager, GreedyScheduler task allocation, and target collision avoidance.
"""

import sys
import os

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from agent.parser import ObservationParser
from agent.task_manager import TaskManager
from agent.worker_manager import WorkerManager
from agent.assignment import WorkerAssignment
from agent.scheduler import GreedyScheduler
from tests.test_phase1_grandmaster import mock_grandmaster_obs


def test_worker_manager():
    print("Testing WorkerManager worker discovery...")
    obs = mock_grandmaster_obs()
    state = ObservationParser.parse(obs)

    workers = WorkerManager.get_active_workers(state)
    assert len(workers) == 2  # Main Farmer (4,4) + 1 Farm Hand (5,4)
    assert workers[0] == (0, (4, 4))
    assert workers[1] == (1, (5, 4))

    inventory = WorkerManager.get_worker_inventory(state, worker_id=0)
    assert inventory.get("CARROT") == 2
    print("PASS: WorkerManager worker discovery verified.")


def test_greedy_scheduler_assignment():
    print("Testing GreedyScheduler task assignment & collision avoidance...")
    obs = mock_grandmaster_obs()
    state = ObservationParser.parse(obs)

    tasks = TaskManager.generate_all_tasks(state)
    scheduler = GreedyScheduler()

    assignments = scheduler.assign_tasks(state, tasks)
    assert len(assignments) == 2  # 2 active workers -> 2 assignments

    # Verify no two workers are assigned the same task or target position
    assigned_tasks = [a.task.task_id for a in assignments]
    assert len(assigned_tasks) == len(set(assigned_tasks))

    assigned_positions = [a.task.position for a in assignments if a.task.position != a.worker_pos]
    assert len(assigned_positions) == len(set(assigned_positions))

    print(f"PASS: GreedyScheduler assigned {len(assignments)} workers without target collision.")


if __name__ == "__main__":
    test_worker_manager()
    test_greedy_scheduler_assignment()
    print("\nALL PHASE 3 GRANDMASTER UNIT TESTS PASSED SUCCESSFULLY!")
