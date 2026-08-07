"""
Grandmaster Unit Tests for Phase 2 (Task System).
Verifies Task dataclass, TaskManager scanning, PriorityEngine scoring formulas, and task sorting.
"""

import sys
import os

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from agent.task import Task
from agent.task_manager import TaskManager
from agent.priority_engine import PriorityEngine
from agent.parser import ObservationParser
from tests.test_phase1_grandmaster import mock_grandmaster_obs


def test_task_dataclass():
    print("Testing Task dataclass instantiation & serialization...")
    task = Task(
        task_id="TASK_001",
        task_type="HARVEST_CROP",
        position=(0, 0),
        urgency=0.9,
        estimated_profit=100.0,
    )

    assert task.task_id == "TASK_001"
    assert task.position == (0, 0)
    assert task.urgency == 0.9
    assert task.estimated_profit == 100.0

    serialized = task.to_dict()
    assert serialized["task_id"] == "TASK_001"
    print("PASS: Task dataclass test passed.")


def test_task_manager_scanning():
    print("Testing TaskManager task generation...")
    obs = mock_grandmaster_obs()
    state = ObservationParser.parse(obs)

    tasks = TaskManager.generate_all_tasks(state)
    assert isinstance(tasks, list)
    assert len(tasks) > 0

    # Verify task types present
    task_types = {t.task_type for t in tasks}
    assert any("HARVEST" in t for t in task_types)
    assert any("WATER" in t for t in task_types)
    assert any("FEED" in t for t in task_types)
    assert any("SELL" in t for t in task_types)

    print(f"PASS: TaskManager generated {len(tasks)} candidate tasks successfully.")


def test_priority_engine_scoring():
    print("Testing PriorityEngine scoring formula...")
    obs = mock_grandmaster_obs()
    state = ObservationParser.parse(obs)

    tasks = TaskManager.generate_all_tasks(state)
    scored_tasks = PriorityEngine.score_and_rank_tasks(tasks, state, worker_pos=(4, 4))

    assert len(scored_tasks) == len(tasks)
    # Check descending score order
    for i in range(len(scored_tasks) - 1):
        assert scored_tasks[i].score >= scored_tasks[i + 1].score

    # Check top task score > 0
    assert scored_tasks[0].score > 0
    print(f"PASS: PriorityEngine scored and ranked tasks successfully. Top task: {scored_tasks[0].task_type} (Score: {scored_tasks[0].score:.2f})")


if __name__ == "__main__":
    test_task_dataclass()
    test_task_manager_scanning()
    test_priority_engine_scoring()
    print("\nALL PHASE 2 GRANDMASTER UNIT TESTS PASSED SUCCESSFULLY!")
