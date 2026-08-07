"""
Worker Manager Module for Kaggriculture AI System.
Manages worker discovery, position indexing, and per-worker inventory tracking across main farmer and hired hands.
"""

from typing import List, Tuple, Dict
from .world_state import WorldState

Position = Tuple[int, int]


class WorkerManager:
    """
    Worker Manager tracking active worker units (Main Farmer + Hired Farm Hands).
    """

    @classmethod
    def get_active_workers(cls, state: WorldState) -> List[Tuple[int, Position]]:
        """
        Returns list of (worker_id, position) tuples for all active workers.
        Worker ID 0 = Main Farmer.
        Worker ID 1..N = Hired Farm Hands in hands_pos order.
        """
        workers: List[Tuple[int, Position]] = [(0, state.me.farmer_pos)]

        for idx, hand_pos in enumerate(state.me.hands_pos, start=1):
            workers.append((idx, hand_pos))

        return workers

    @classmethod
    def get_worker_inventory(cls, state: WorldState, worker_id: int) -> Dict[str, int]:
        """
        Retrieves inventory dictionary carried by worker in the field.
        """
        inventories = state.me.inventories
        if worker_id < len(inventories):
            return dict(inventories[worker_id])
        return {}
