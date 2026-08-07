"""
Worker Scheduler Module for Kaggriculture AI System.
Provides BaseScheduler abstract interface and GreedyScheduler implementation.
Assigns highest-value candidate tasks to active workers without target collisions or duplicate assignments.
Designed for plug-and-play replacement by Hungarian Assignment Algorithm.
"""

from abc import ABC, abstractmethod
from typing import List, Dict, Set, Tuple, Optional
from .world_state import WorldState
from .task import Task
from .assignment import WorkerAssignment
from .worker_manager import WorkerManager
from .priority_engine import PriorityEngine
from .helpers import manhattan_distance

Position = Tuple[int, int]


class BaseScheduler(ABC):
    """
    Abstract Base Class defining standard interface for all worker scheduling engines.
    """

    @abstractmethod
    def assign_tasks(
        self, state: WorldState, candidate_tasks: List[Task]
    ) -> List[WorkerAssignment]:
        """
        Assigns candidate tasks to active workers given current WorldState.
        Returns list of WorkerAssignment instances.
        """
        pass


class GreedyScheduler(BaseScheduler):
    """
    Greedy Worker Scheduler assigning top-scoring candidate tasks to workers.
    Enforces collision avoidance so no two workers target the same farm tile.
    """

    def assign_tasks(
        self, state: WorldState, candidate_tasks: List[Task]
    ) -> List[WorkerAssignment]:
        """
        Calculates optimal task assignments for all active workers without target collisions.
        """
        assignments: List[WorkerAssignment] = []
        active_workers = WorkerManager.get_active_workers(state)

        if not candidate_tasks or not active_workers:
            return assignments

        # Track target positions already assigned to prevent worker collisions
        assigned_targets: Set[Position] = set()
        assigned_task_ids: Set[str] = set()

        for worker_id, worker_pos in active_workers:
            # Score and rank remaining candidate tasks relative to this worker's position
            available_tasks = [
                t for t in candidate_tasks
                if t.task_id not in assigned_task_ids and t.position not in assigned_targets
            ]

            if not available_tasks:
                break

            # Score tasks relative to this worker's current position
            ranked_tasks = PriorityEngine.score_and_rank_tasks(
                available_tasks, state, worker_pos=worker_pos
            )

            best_task = ranked_tasks[0]
            travel_dist = manhattan_distance(worker_pos, best_task.position)

            # Record assignment
            assignment = WorkerAssignment(
                worker_id=worker_id,
                worker_pos=worker_pos,
                task=best_task,
                travel_distance=travel_dist,
                expected_yield=best_task.estimated_profit,
            )

            assignments.append(assignment)
            assigned_task_ids.add(best_task.task_id)

            # Lock target position unless task is a global market order at worker_pos
            if best_task.position != worker_pos or "BUY" not in best_task.task_type:
                assigned_targets.add(best_task.position)

        return assignments


# Legacy backward compatibility alias
TaskScheduler = GreedyScheduler
