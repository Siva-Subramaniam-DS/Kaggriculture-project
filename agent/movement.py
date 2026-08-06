"""
Movement Engine for Kaggriculture.
Translates navigation targets into step-by-step direction commands for farmers and hands.
"""

import json
import time
from typing import Tuple, List, Optional, Set
from .pathfinding import AStarPathfinder
from .helpers import manhattan_distance, is_shed_adjacent
from .actions import FarmerAction
from .constants import DEFAULT_BOARD_SIZE, SHED_ADJACENT_TILES

# #region agent log
_DEBUG_LOG_PATH = "debug-576fff.log"
_move_log_count = 0
def _dbg_log(location, message, data=None, hypothesis_id=""):
    try:
        with open(_DEBUG_LOG_PATH, "a", encoding="utf-8") as f:
            f.write(json.dumps({"sessionId": "576fff", "location": location, "message": message, "data": data or {}, "hypothesisId": hypothesis_id, "timestamp": int(time.time() * 1000)}) + "\n")
    except Exception:
        pass
# #endregion

Position = Tuple[int, int]


class MovementEngine:
    """
    Movement Engine managing unit motion, pathfinding step execution, and boundary constraints.
    """

    def __init__(self, board_size: int = DEFAULT_BOARD_SIZE):
        self.pathfinder = AStarPathfinder(board_size=board_size)

    def move_toward(
        self,
        current_pos: Position,
        target_pos: Position,
        blocked_positions: Optional[Set[Position]] = None,
    ) -> FarmerAction:
        """
        Generates FarmerAction command to move unit 1 step closer to target position.
        Returns FarmerAction.pass_action() if already at target or blocked.
        """
        if current_pos == target_pos:
            return FarmerAction.pass_action()

        direction = self.pathfinder.get_next_step_direction(
            current_pos, target_pos, blocked_positions
        )
        # #region agent log
        global _move_log_count
        if _move_log_count < 50 and direction != "PASS":
            nx, ny = current_pos
            if direction == "NORTH": ny -= 1
            elif direction == "SOUTH": ny += 1
            elif direction == "EAST": nx += 1
            elif direction == "WEST": nx -= 1
            _dbg_log("movement.py:move_toward", "step_direction", {
                "from": list(current_pos), "to": list(target_pos),
                "direction": direction, "next_pos": [nx, ny],
                "next_on_locked_quadrant": nx >= 5 or ny >= 5,
            }, "B")
            _move_log_count += 1
        # #endregion
        if direction == "PASS":
            return FarmerAction.pass_action()
        return FarmerAction.move(direction)

    def move_to_nearest_shed_adjacent(
        self,
        current_pos: Position,
        blocked_positions: Optional[Set[Position]] = None,
    ) -> FarmerAction:
        """
        Navigates unit to nearest tile orthogonally adjacent to the central shed.
        """
        if is_shed_adjacent(current_pos):
            return FarmerAction.pass_action()

        nearest_shed_tile = min(
            SHED_ADJACENT_TILES,
            key=lambda tile: manhattan_distance(current_pos, tile),
        )
        return self.move_toward(current_pos, nearest_shed_tile, blocked_positions)
