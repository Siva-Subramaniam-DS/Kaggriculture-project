"""
Task Queue and Worker Scheduler for Kaggriculture.
Prioritizes farm actions (Emergency > Peak Harvest > Water > Feed > Care > Plant > Clear > Sell > Pass)
and assigns tasks across farmer and hired farm hands.
"""

from dataclasses import dataclass, field
from typing import List, Dict, Tuple, Optional, Any, Set
from .state import WorldState, TileState
from .actions import FarmerAction
from .helpers import manhattan_distance
from .movement import MovementEngine
from .crops import CropManager
from .constants import CROP_SPECS

Position = Tuple[int, int]


class TaskPriority:
    EMERGENCY = 100
    PEAK_HARVEST = 85
    HARVEST = 80
    FERTILIZE = 65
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
    task_type: str  # 'HARVEST', 'FERTILIZE', 'WATER', 'PLANT', 'FEED', 'CARE', 'COLLECT_FERTILIZER', 'CLEAR_WEED', 'SELL', 'IDLE'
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

        # 1. Harvest Plants (Peak yield timing vs ongoing crops)
        for tile in state.get_harvestable_plants():
            plant = tile.plant
            if not plant:
                continue

            crop_spec = CROP_SPECS.get(plant.crop, {})
            crop_age = state.day - plant.planted_day
            max_yield_day = crop_spec.get("max_yield_day", 4)
            is_ongoing = crop_spec.get("ongoing", False)

            # High priority if plant is at peak yield age or ongoing or facing decay
            if is_ongoing or crop_age >= max_yield_day or plant.consecutive_unwatered >= 1:
                tasks.append(
                    Task(
                        task_type="HARVEST",
                        priority=TaskPriority.PEAK_HARVEST,
                        target_pos=tile.pos,
                    )
                )

        # 2. Fertilize High-ROI Plants
        for tile in state.get_plants():
            if CropManager.should_fertilize(tile, state):
                tasks.append(
                    Task(
                        task_type="FERTILIZE",
                        priority=TaskPriority.FERTILIZE,
                        target_pos=tile.pos,
                    )
                )

        # 3. Unwatered Plants (Water to build daily bonus yield up to peak age)
        for tile in state.get_unwatered_plants():
            plant = tile.plant
            if not plant:
                continue

            priority = (
                TaskPriority.EMERGENCY
                if plant.consecutive_unwatered >= 1
                else TaskPriority.WATER
            )
            tasks.append(
                Task(
                    task_type="WATER",
                    priority=priority,
                    target_pos=tile.pos,
                )
            )

        # 4. Unfed Animals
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

        # 5. Animal Care (if fed)
        for tile in state.get_animal_structures():
            if tile.animal and tile.animal.is_occupied and not tile.animal.cared_today:
                tasks.append(
                    Task(
                        task_type="CARE",
                        priority=TaskPriority.CARE,
                        target_pos=tile.pos,
                    )
                )

        # 6. Collect Fertilizer
        for tile in state.get_animal_structures():
            if tile.animal and tile.animal.fertilizer_available:
                tasks.append(
                    Task(
                        task_type="COLLECT_FERTILIZER",
                        priority=TaskPriority.COLLECT_FERTILIZER,
                        target_pos=tile.pos,
                    )
                )

        # 7. Plant Seeds (if we have empty tiles and seed inventory)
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

        # 8. Clear Weeds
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

        best_task = min(
            tasks,
            key=lambda t: (-t.priority, manhattan_distance(worker_pos, t.target_pos)),
        )

        if worker_pos == best_task.target_pos:
            if best_task.task_type == "HARVEST":
                return FarmerAction.harvest(), best_task
            elif best_task.task_type == "FERTILIZE":
                return FarmerAction.fertilize(), best_task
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

        move_action = self.movement_engine.move_toward(
            worker_pos, best_task.target_pos, blocked_positions
        )
        return move_action, best_task

    def _current_tile_action(
        self, worker_pos: Position, state: WorldState
    ) -> Optional[Tuple[FarmerAction, Task]]:
        """Handle urgent harvest/water on the tile the worker is already standing on."""
        current_tile = state.get_tile(worker_pos[0], worker_pos[1])

        if current_tile.plant:
            plant = current_tile.plant
            crop_spec = CROP_SPECS.get(plant.crop, {})
            crop_age = state.day - plant.planted_day
            max_yield_day = crop_spec.get("max_yield_day", 4)
            is_ongoing = crop_spec.get("ongoing", False)

            # Water first if not watered today and not at peak age yet
            if not plant.watered_today and crop_age < max_yield_day and not is_ongoing:
                return FarmerAction.water(), Task(
                    task_type="WATER",
                    priority=TaskPriority.WATER,
                    target_pos=worker_pos,
                )

            # Harvest if at peak age or ongoing or facing decay
            if plant.is_harvestable and (is_ongoing or crop_age >= max_yield_day or plant.consecutive_unwatered >= 1):
                return FarmerAction.harvest(), Task(
                    task_type="HARVEST",
                    priority=TaskPriority.PEAK_HARVEST,
                    target_pos=worker_pos,
                )

            if not plant.watered_today:
                return FarmerAction.water(), Task(
                    task_type="WATER",
                    priority=TaskPriority.WATER,
                    target_pos=worker_pos,
                )

        return None
