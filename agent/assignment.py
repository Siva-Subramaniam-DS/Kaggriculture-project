"""
Worker Assignment Model for Kaggriculture AI System.
Defines strongly-typed WorkerAssignment dataclass mapping workers to assigned tasks with distance and yield metadata.
"""

from dataclasses import dataclass
from typing import Tuple, Dict, Any
from .task import Task

Position = Tuple[int, int]


@dataclass
class WorkerAssignment:
    """
    Represents an active task assignment for a specific worker.
    """
    worker_id: int  # 0 = Main Farmer, 1..N = Hired Farm Hands
    worker_pos: Position
    task: Task
    travel_distance: int = 0
    expected_yield: float = 0.0

    def to_dict(self) -> Dict[str, Any]:
        """Serializes assignment object for logging and inspection."""
        return {
            "worker_id": self.worker_id,
            "worker_pos": self.worker_pos,
            "task": self.task.to_dict(),
            "travel_distance": self.travel_distance,
            "expected_yield": self.expected_yield,
        }
