"""
Movement Planner Module for Kaggriculture AI System.
Translates WorkerAssignment objects into raw executable FarmerAction steps (NORTH, SOUTH, EAST, WEST, or tile actions).
Utilizes AStarPathfinder for navigation.
"""

from typing import Optional, Set, Tuple
from .actions import FarmerAction
from .task import Task
from .assignment import WorkerAssignment
from .world_state import WorldState
from .pathfinding import AStarPathfinder
from .helpers import direction_to, is_shed_adjacent

Position = Tuple[int, int]


class MovementPlanner:
    """
    Movement Planner calculating immediate 1-step action given a worker assignment.
    """

    @classmethod
    def get_next_action(
        cls, assignment: WorkerAssignment, state: WorldState
    ) -> FarmerAction:
        """
        Calculates immediate FarmerAction step for worker assignment.
        """
        worker_pos = assignment.worker_pos
        task = assignment.task
        target_pos = task.position

        # 1. If worker is already at target position, execute tile action
        if worker_pos == target_pos:
            return cls._execute_tile_action(task, worker_pos, state)

        # 2. If worker needs to pick up an item from shed, check adjacency
        if "PICKUP" in task.task_type:
            if is_shed_adjacent(worker_pos):
                item = task.args[0] if task.args else "COW"
                qty = task.args[1] if len(task.args) > 1 else 1
                return FarmerAction.pickup(item, qty)

        # 3. Otherwise, use A* pathfinder to step toward target position (locked tiles are passable for movement)
        blocked = set()
        path = AStarPathfinder.find_path(worker_pos, target_pos, state, blocked)

        if len(path) > 1:
            next_step = path[1]
            direction = direction_to(worker_pos, next_step)
            return FarmerAction.move(direction)

        return FarmerAction.pass_action()

    @classmethod
    def _execute_tile_action(
        cls, task: Task, worker_pos: Position, state: WorldState
    ) -> FarmerAction:
        """Helper executing specific action on worker tile."""
        task_type = task.task_type

        if "HARVEST" in task_type:
            return FarmerAction.harvest()
        elif "WATER" in task_type:
            return FarmerAction.water()
        elif "PLANT" in task_type:
            crop = task.args[0] if task.args else "CARROT"
            return FarmerAction.plant(crop)
        elif "FEED" in task_type:
            return FarmerAction("FEED")
        elif "CARE" in task_type:
            return FarmerAction("CARE")
        elif "BUILD_PASTURE" in task_type:
            return FarmerAction("BUILD_PASTURE")
        elif "BUILD_COOP" in task_type:
            return FarmerAction("BUILD_COOP")
        elif "PLACE" in task_type:
            animal = task.args[0] if task.args else "COW"
            return FarmerAction.place(animal)
        elif "COLLECT_FERTILIZER" in task_type:
            return FarmerAction("COLLECT_FERTILIZER")
        elif "FERTILIZE" in task_type:
            return FarmerAction("FERTILIZE")
        elif "REMOVE_WEED" in task_type or "CLEAR" in task_type:
            return FarmerAction("DIG")

        return FarmerAction.pass_action()


# Legacy backward compatibility alias
MovementEngine = MovementPlanner
