"""
Grandmaster Unit Tests for Phase 4 (Spatial & Movement Engine).
Verifies A* pathfinding, distance heuristics, nearest tile selection, reachable tile sets, and MovementPlanner.
"""

import sys
import os

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from agent.parser import ObservationParser
from agent.pathfinding import (
    distance,
    nearest_tile,
    future_distance,
    reachable_tiles,
    find_path,
    AStarPathfinder,
)
from agent.task import Task
from agent.assignment import WorkerAssignment
from agent.movement import MovementPlanner
from tests.test_phase1_grandmaster import mock_grandmaster_obs


def test_pathfinding_functions():
    print("Testing Spatial Pathfinding Functions...")
    obs = mock_grandmaster_obs()
    state = ObservationParser.parse(obs)

    # 1. Test distance function
    assert distance((0, 0), (4, 4)) == 8
    assert distance((2, 3), (2, 3)) == 0

    # 2. Test nearest_tile function
    candidates = [(0, 0), (9, 9), (4, 3)]
    assert nearest_tile((4, 4), candidates) == (4, 3)

    # 3. Test future_distance function
    assert future_distance((0, 0), (4, 4), turns=3) == 5
    assert future_distance((0, 0), (4, 4), turns=10) == 0

    # 4. Test reachable_tiles function
    reachable = reachable_tiles((4, 4), max_distance=2, state=state)
    assert len(reachable) > 0
    assert (4, 4) in reachable

    # 5. Test find_path A* algorithm
    path = find_path((4, 4), (0, 0), state)
    assert len(path) == 9  # 8 steps + start position = 9 nodes
    assert path[0] == (4, 4)
    assert path[-1] == (0, 0)

    print("PASS: Spatial Pathfinding Functions verified.")


def test_movement_planner():
    print("Testing MovementPlanner step translation...")
    obs = mock_grandmaster_obs()
    state = ObservationParser.parse(obs)

    # Test movement step toward (0, 0) from (4, 4)
    task = Task(
        task_id="TASK_NAV",
        task_type="HARVEST_CROP",
        position=(0, 0),
    )
    assignment = WorkerAssignment(worker_id=0, worker_pos=(4, 4), task=task)

    action = MovementPlanner.get_next_action(assignment, state)
    assert action.type in ["WEST", "NORTH"]

    # Test tile action execution when standing on target position
    task_tile = Task(
        task_id="TASK_ACT",
        task_type="HARVEST_CROP",
        position=(4, 4),
    )
    assignment_tile = WorkerAssignment(worker_id=0, worker_pos=(4, 4), task=task_tile)
    action_tile = MovementPlanner.get_next_action(assignment_tile, state)
    assert action_tile.type == "HARVEST"

    print("PASS: MovementPlanner step translation verified.")


if __name__ == "__main__":
    test_pathfinding_functions()
    test_movement_planner()
    print("\nALL PHASE 4 GRANDMASTER UNIT TESTS PASSED SUCCESSFULLY!")
