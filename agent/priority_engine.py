"""
Priority Engine Module for Kaggriculture AI System.
Calculates multi-metric priority scores for tasks using documented mathematical evaluation formulas:

Formula:
  Score = (w_profit * estimated_profit)
        + (w_future * expected_future_profit)
        + (w_urgency * urgency * 100.0)
        - (w_move * movement_cost)
        - (w_opp * opportunity_cost)

Where:
  - estimated_profit: Immediate dollar value returned upon task completion.
  - expected_future_profit: Discounted multi-turn future dollar return.
  - urgency: Normalized factor [0.0, 1.0] reflecting deadline decay or risk of loss (e.g. unwatered plant decay).
  - movement_cost: Manhattan distance penalty to worker position.
  - opportunity_cost: Value of alternative actions foregone.
"""

from typing import List, Tuple
from .task import Task
from .world_state import WorldState
from .helpers import manhattan_distance

Position = Tuple[int, int]


class PriorityEngine:
    """
    Priority Engine implementing multi-metric scoring for candidate tasks.
    """

    # Scoring weights for multi-metric evaluation equation
    W_PROFIT: float = 1.0
    W_FUTURE: float = 0.5
    W_URGENCY: float = 1.5
    W_MOVE: float = 2.0
    W_OPPORTUNITY: float = 0.5

    @classmethod
    def score_task(cls, task: Task, state: WorldState, worker_pos: Position = (4, 4)) -> float:
        """
        Calculates numerical score for a candidate Task given current WorldState and worker position.
        Mathematical Formula:
          Score = (1.0 * estimated_profit)
                + (0.5 * expected_future_profit)
                + (1.5 * urgency * 100.0)
                - (2.0 * movement_cost)
                - (0.5 * opportunity_cost)
        """
        # Calculate Manhattan distance movement cost to task target position
        dist = manhattan_distance(worker_pos, task.position)
        movement_cost = float(dist)
        task.movement_cost = movement_cost

        # Calculate opportunity cost (higher late game when turns are limited)
        turns_left = (30 - state.day) * 24 - state.hour
        opportunity_cost = 10.0 if turns_left < 48 else 2.0

        # Calculate final multi-metric score
        score = (
            (cls.W_PROFIT * task.estimated_profit)
            + (cls.W_FUTURE * task.expected_future_profit)
            + (cls.W_URGENCY * task.urgency * 100.0)
            - (cls.W_MOVE * movement_cost)
            - (cls.W_OPPORTUNITY * opportunity_cost)
        )

        task.score = score
        return score

    @classmethod
    def score_and_rank_tasks(
        cls, tasks: List[Task], state: WorldState, worker_pos: Position = (4, 4)
    ) -> List[Task]:
        """
        Scores all candidate tasks in list and sorts them in descending order of score.
        """
        for task in tasks:
            cls.score_task(task, state, worker_pos)

        # Sort tasks descending by score
        tasks.sort(key=lambda t: t.score, reverse=True)
        return tasks
