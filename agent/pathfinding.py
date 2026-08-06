"""
A* Pathfinding Algorithm for Kaggriculture.
Computes optimal grid paths on 10x10 farm board.
"""

import heapq
from typing import List, Tuple, Optional, Set
from .helpers import manhattan_distance, get_adjacent_positions, direction_to
from .constants import DEFAULT_BOARD_SIZE

Position = Tuple[int, int]


class AStarPathfinder:
    """
    A* Grid Pathfinder for navigating the farm board efficiently.
    """

    def __init__(self, board_size: int = DEFAULT_BOARD_SIZE):
        self.board_size = board_size

    def find_path(
        self,
        start: Position,
        target: Position,
        blocked_positions: Optional[Set[Position]] = None,
    ) -> List[Position]:
        """
        Finds optimal path from start to target position using A* search.
        Returns list of positions including target (excluding start).
        Returns empty list if start == target or target unreachable.
        """
        if start == target:
            return []

        if blocked_positions is None:
            blocked_positions = set()

        # Priority queue storing tuples: (f_score, count, current_pos, path)
        open_set = []
        count = 0
        heapq.heappush(open_set, (manhattan_distance(start, target), count, start, [start]))
        
        g_scores = {start: 0}
        visited = set()

        while open_set:
            _, _, current, path = heapq.heappop(open_set)

            if current == target:
                return path[1:]  # Return path excluding start position

            if current in visited:
                continue
            visited.add(current)

            for neighbor in get_adjacent_positions(current, self.board_size):
                if neighbor in blocked_positions and neighbor != target:
                    continue

                tentative_g = g_scores[current] + 1

                if neighbor not in g_scores or tentative_g < g_scores[neighbor]:
                    g_scores[neighbor] = tentative_g
                    f_score = tentative_g + manhattan_distance(neighbor, target)
                    count += 1
                    heapq.heappush(open_set, (f_score, count, neighbor, path + [neighbor]))

        return []  # Path not found

    def get_next_step_direction(
        self,
        start: Position,
        target: Position,
        blocked_positions: Optional[Set[Position]] = None,
    ) -> str:
        """
        Calculates path and returns immediate next move direction ('NORTH', 'SOUTH', 'EAST', 'WEST', 'PASS').
        """
        if start == target:
            return "PASS"

        path = self.find_path(start, target, blocked_positions)
        if not path:
            # Fallback to direct greedy direction if pathfinding is blocked
            dir_cmd = direction_to(start, target)
            if dir_cmd:
                return dir_cmd
            return "PASS"

        next_pos = path[0]
        direction = direction_to(start, next_pos)
        return direction if direction else "PASS"
