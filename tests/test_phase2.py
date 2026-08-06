"""
Unit and Integration Tests for Phase 2 (A* Pathfinding, Task Queue, Movement Engine, Phase2Planner).
"""

import sys
import os

# Ensure workspace root and site-packages are in sys.path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
sys.path.append(r"C:\Users\Sivap\AppData\Roaming\Python\Python311\site-packages")

from agent.pathfinding import AStarPathfinder
from agent.movement import MovementEngine
from agent.scheduler import TaskScheduler, TaskPriority
from agent.planner import Phase2Planner
from agent.parser import ObservationParser
from tests.test_phase1 import mock_observation


def test_astar_pathfinding():
    print("Testing AStarPathfinder...")
    pathfinder = AStarPathfinder(board_size=10)

    # 1. Direct line path test
    path = pathfinder.find_path((0, 0), (0, 3))
    assert path == [(0, 1), (0, 2), (0, 3)]

    # 2. Next step direction
    direction = pathfinder.get_next_step_direction((0, 0), (0, 3))
    assert direction == "SOUTH"

    # 3. Blocked position avoidance
    path_blocked = pathfinder.find_path((0, 0), (0, 2), blocked_positions={(0, 1)})
    assert (0, 1) not in path_blocked

    print("PASS: AStarPathfinder test passed.")


def test_task_scheduler():
    print("Testing TaskScheduler...")
    obs = mock_observation()
    world_state = ObservationParser.parse(obs)
    scheduler = TaskScheduler()

    tasks = scheduler.generate_tasks(world_state)
    assert isinstance(tasks, list)
    assert len(tasks) > 0

    # Ensure tasks are sorted by priority (descending)
    priorities = [t.priority for t in tasks]
    assert priorities == sorted(priorities, reverse=True)

    print("PASS: TaskScheduler test passed.")


def test_phase2_planner():
    print("Testing Phase2Planner...")
    obs = mock_observation()
    world_state = ObservationParser.parse(obs)
    planner = Phase2Planner()

    output = planner.plan(world_state)
    action_dict = output.to_dict()

    assert "farmer" in action_dict
    assert "hands" in action_dict
    assert "market" in action_dict
    assert isinstance(action_dict["farmer"], list)

    print("PASS: Phase2Planner test passed.")


if __name__ == "__main__":
    test_astar_pathfinding()
    test_task_scheduler()
    test_phase2_planner()
    print("\nALL PHASE 2 UNIT TESTS PASSED SUCCESSFULLY!")
