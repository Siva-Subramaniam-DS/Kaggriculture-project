"""
Task Queue and Worker Scheduler for Kaggriculture.
Prioritizes farm actions (Emergency > Harvest > Water > Feed > Care > Plant > Clear > Sell > Pass)
and assigns tasks across farmer and hired farm hands.
"""

from dataclasses import dataclass, field
from typing import List, Dict, Tuple, Optional, Any, Set
from .state import WorldState, TileState
from .actions import FarmerAction
from .helpers import manhattan_distance
from .movement import MovementEngine

Position = Tuple[int, int]


class TaskPriority:
    EMERGENCY = 100
    HARVEST = 80
    WATER = 60
    FEED = 60
    CARE = 50
    COLLECT_FERTILIZER = 45
    PLANT = 40
    CLEAR_WEED = 20
    SELL = 15
    IDLE = 0


@dataclass
class Task:
    """Represents a specific farm task to be executed by a worker."""
    task_type: str  # 'HARVEST', 'WATER', 'PLANT', 'FEED', 'CARE', 'COLLECT_FERTILIZER', 'CLEAR_WEED', 'SELL', 'IDLE'
    priority: int
    target_pos: Position
    args: List[Any] = field(default_factory=list)

    def __lt__(self, other: "Task") -> bool:
        return self.priority > other.priority  # Higher priority comes first


class TaskScheduler:
    """
    Task Scheduler scans WorldState, builds prioritized task queue, and coordinates worker task assignments.
    """

    def __init__(self):
        self.movement_engine = MovementEngine()

    def generate_tasks(self, state: WorldState) -> List[Task]:
        """
        Scans state and returns list of tasks sorted by priority score (descending).
        """
        tasks: List[Task] = []
        me = state.me

        # 1. Harvest Ready Plants
        for tile in state.get_harvestable_plants():
            tasks.append(
                Task(
                    task_type="HARVEST",
                    priority=TaskPriority.HARVEST,
                    target_pos=tile.pos,
                )
            )

        # 2. Unwatered Plants
        for tile in state.get_unwatered_plants():
            plant = tile.plant
            # Higher emergency if consecutive unwatered >= 1 (facing weed conversion next)
            priority = (
                TaskPriority.EMERGENCY
                if plant and plant.consecutive_unwatered >= 1
                else TaskPriority.WATER
            )
            tasks.append(
                Task(
                    task_type="WATER",
                    priority=priority,
                    target_pos=tile.pos,
                )
            )

        # 3. Unfed Animals
        for tile in state.get_unfed_animals():
            animal = tile.animal
            priority = (
                TaskPriority.EMERGENCY
                if animal and animal.consecutive_unfed >= 1
                else TaskPriority.FEED
            )
            tasks.append(
                Task(
                    task_type="FEED",
                    priority=priority,
                    target_pos=tile.pos,
                )
            )

        # 4. Animal Care (if fed)
        for tile in state.get_animal_structures():
            if tile.animal and tile.animal.is_occupied and not tile.animal.cared_today:
                tasks.append(
                    Task(
                        task_type="CARE",
                        priority=TaskPriority.CARE,
                        target_pos=tile.pos,
                    )
                )

        # 5. Collect Fertilizer
        for tile in state.get_animal_structures():
            if tile.animal and tile.animal.fertilizer_available:
                tasks.append(
                    Task(
                        task_type="COLLECT_FERTILIZER",
                        priority=TaskPriority.COLLECT_FERTILIZER,
                        target_pos=tile.pos,
                    )
                )

        # 6. Plant Seeds (if we have empty tiles and seed inventory)
        seed_queue = [crop for crop, qty in me.seeds.items() for _ in range(qty)]
        if seed_queue:
            empty_tiles = state.get_empty_unlocked_tiles()
            for idx, crop in enumerate(seed_queue):
                if idx < len(empty_tiles):
                    tasks.append(
                        Task(
                            task_type="PLANT",
                            priority=TaskPriority.PLANT,
                            target_pos=empty_tiles[idx].pos,
                            args=[crop],
                        )
                    )

        # 7. Clear Weeds
        for tile in state.get_weeds():
            tasks.append(
                Task(
                    task_type="CLEAR_WEED",
                    priority=TaskPriority.CLEAR_WEED,
                    target_pos=tile.pos,
                )
            )

        # Sort tasks by priority descending
        tasks.sort(key=lambda t: t.priority, reverse=True)
        return tasks

    def assign_all_workers(
        self, state: WorldState, tasks: List[Task]
    ) -> Tuple[FarmerAction, List[FarmerAction], List[Optional[Task]]]:
        """
        Assigns distinct tasks to farmer and each farm hand.
        Removes claimed target positions so workers do not pile onto the same tile.
        """
        me = state.me
        remaining_tasks = list(tasks)
        blocked_positions = state.get_locked_positions()
        assigned_tasks: List[Optional[Task]] = []

        farmer_action, farmer_task = self.assign_worker_action(
            me.farmer_pos, remaining_tasks, state, blocked_positions
        )
        assigned_tasks.append(farmer_task)
        if farmer_task:
            remaining_tasks = self._remove_claimed_tasks(remaining_tasks, farmer_task)

        hands_actions: List[FarmerAction] = []
        for hand_pos in me.hands_pos:
            hand_action, hand_task = self.assign_worker_action(
                hand_pos, remaining_tasks, state, blocked_positions
            )
            hands_actions.append(hand_action)
            assigned_tasks.append(hand_task)
            if hand_task:
                remaining_tasks = self._remove_claimed_tasks(remaining_tasks, hand_task)

        return farmer_action, hands_actions, assigned_tasks

    def _remove_claimed_tasks(self, tasks: List[Task], claimed: Task) -> List[Task]:
        """Remove tasks targeting the same tile once a worker has claimed it."""
        return [t for t in tasks if t.target_pos != claimed.target_pos]

    def _current_tile_action(
        self, worker_pos: Position, state: WorldState
    ) -> Optional[Tuple[FarmerAction, Task]]:
        """Handle urgent harvest/water on the tile the worker is already standing on."""
        current_tile = state.get_tile(worker_pos[0], worker_pos[1])

        if current_tile.plant:
            plant = current_tile.plant
            if plant.is_harvestable:
                return FarmerAction.harvest(), Task(
                    task_type="HARVEST",
                    priority=TaskPriority.HARVEST,
                    target_pos=worker_pos,
                )
            if not plant.watered_today:
                return FarmerAction.water(), Task(
                    task_type="WATER",
                    priority=TaskPriority.WATER,
                    target_pos=worker_pos,
                )

        return None

    def assign_worker_action(
        self,
        worker_pos: Position,
        tasks: List[Task],
        state: WorldState,
        blocked_positions: Optional[Set[Position]] = None,
    ) -> Tuple[FarmerAction, Optional[Task]]:
        """
        Selects best task for a worker based on priority and distance, and returns immediate step action.
        """
        if blocked_positions is None:
            blocked_positions = state.get_locked_positions()

        current_action = self._current_tile_action(worker_pos, state)
        if current_action:
            return current_action

        if not tasks:
            return FarmerAction.pass_action(), None

        # Pick highest priority task, breaking ties by closest Manhattan distance
        best_task = min(
            tasks,
            key=lambda t: (-t.priority, manhattan_distance(worker_pos, t.target_pos)),
        )

        # If already standing on target position, perform tile action
        if worker_pos == best_task.target_pos:
            if best_task.task_type == "HARVEST":
                return FarmerAction.harvest(), best_task
            elif best_task.task_type == "WATER":
                return FarmerAction.water(), best_task
            elif best_task.task_type == "PLANT":
                crop = best_task.args[0] if best_task.args else "WHEAT"
                return FarmerAction.plant(crop), best_task
            elif best_task.task_type == "FEED":
                return FarmerAction("FEED"), best_task
            elif best_task.task_type == "CARE":
                return FarmerAction("CARE"), best_task
            elif best_task.task_type == "COLLECT_FERTILIZER":
                return FarmerAction("COLLECT_FERTILIZER"), best_task
            elif best_task.task_type == "CLEAR_WEED":
                return FarmerAction("DIG"), best_task

        # Otherwise step towards target tile using movement engine
        move_action = self.movement_engine.move_toward(
            worker_pos, best_task.target_pos, blocked_positions
        )
        return move_action, best_task
