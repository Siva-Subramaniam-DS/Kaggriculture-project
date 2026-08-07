"""
Task Model for Kaggriculture AI System.
Defines strongly-typed Task dataclass containing metadata, economics, constraints, and scoring attributes.
"""

from dataclasses import dataclass, field
from typing import Tuple, Optional, Dict, List, Any

Position = Tuple[int, int]


@dataclass
class Task:
    """
    Represents a discrete candidate action/task generated during state evaluation.
    """
    task_id: str
    task_type: str  # E.g., 'HARVEST_CROP', 'WATER_CROP', 'PLANT_SEED', 'FEED_ANIMAL', 'CARE_ANIMAL', 'COLLECT_FERTILIZER', 'REMOVE_WEED', 'BUY_SEED', 'BUY_ANIMAL', 'SELL_PRODUCE', 'BUY_LAND', 'HIRE_WORKER', 'BUILD_COOP', 'BUILD_PASTURE', 'PICKUP_INVENTORY', 'DROP_INVENTORY', 'MOVE_TO_TILE'
    position: Position
    worker_id: Optional[int] = None
    priority: float = 0.0
    urgency: float = 0.0  # Normalized urgency in [0.0, 1.0]
    estimated_profit: float = 0.0
    movement_cost: float = 0.0
    deadline: int = 720  # Turn/step deadline before task expires or penalty occurs
    expected_future_profit: float = 0.0
    required_items: Dict[str, int] = field(default_factory=dict)
    score: float = 0.0  # Calculated by PriorityEngine
    args: List[Any] = field(default_factory=list)

    def __lt__(self, other: "Task") -> bool:
        """Tasks are sorted in descending order of score."""
        return self.score > other.score

    def to_dict(self) -> Dict[str, Any]:
        """Serializes Task attributes to dictionary format for logging and inspection."""
        return {
            "task_id": self.task_id,
            "task_type": self.task_type,
            "position": self.position,
            "worker_id": self.worker_id,
            "priority": self.priority,
            "urgency": self.urgency,
            "estimated_profit": self.estimated_profit,
            "movement_cost": self.movement_cost,
            "deadline": self.deadline,
            "expected_future_profit": self.expected_future_profit,
            "required_items": self.required_items,
            "score": self.score,
            "args": self.args,
        }
