"""
A* Pathfinding Engine for Kaggriculture AI System.
Implements A* graph search algorithm, Manhattan distance heuristics, nearest tile selection,
reachable tile set expansion, and multi-turn distance estimation.
"""

import heapq
from typing import List, Tuple, Set, Optional, Dict
from .world_state import WorldState
from .constants import BOARD_SIZE

Position = Tuple[int, int]


def distance(start: Position, goal: Position) -> int:
    """
    Calculates Manhattan distance between start (x1, y1) and goal (x2, y2).
    Formula: |x1 - x2| + |y1 - y2|
    """
    return abs(start[0] - goal[0]) + abs(start[1] - goal[1])


def nearest_tile(start: Position, candidate_tiles: List[Position]) -> Optional[Position]:
    """
    Finds and returns tile from candidate list closest to start using Manhattan distance.
    """
    if not candidate_tiles:
        return None
    return min(candidate_tiles, key=lambda p: distance(start, p))


def future_distance(start: Position, goal: Position, turns: int) -> int:
    """
    Estimates remaining Manhattan distance after walking toward goal for N turns.
    """
    current_dist = distance(start, goal)
    return max(0, current_dist - turns)


class AStarPathfinder:
    """
    A* Pathfinder implementing optimal path discovery on 10x10 farm grid with obstacle avoidance.
    """

    @classmethod
    def find_path(
        cls,
        start: Position,
        goal: Position,
        state: WorldState,
        blocked_positions: Optional[Set[Position]] = None,
    ) -> List[Position]:
        """
        Finds optimal grid path from start to goal avoiding blocked positions.
        Returns list of grid positions from start to goal inclusive.
        """
        if start == goal:
            return [start]

        if blocked_positions is None:
            blocked_positions = set()

        # Priority queue stores tuples of (f_score, current_pos)
        open_set: List[Tuple[int, Position]] = []
        heapq.heappush(open_set, (distance(start, goal), start))

        came_from: Dict[Position, Position] = {}
        g_score: Dict[Position, int] = {start: 0}

        visited: Set[Position] = set()

        while open_set:
            _, current = heapq.heappop(open_set)

            if current == goal:
                # Reconstruct path
                path = [current]
                while current in came_from:
                    current = came_from[current]
                    path.append(current)
                path.reverse()
                return path

            if current in visited:
                continue
            visited.add(current)

            # Check 4 orthogonal neighbors (NORTH, SOUTH, EAST, WEST)
            cx, cy = current
            neighbors = [
                (cx, cy - 1),  # NORTH
                (cx, cy + 1),  # SOUTH
                (cx + 1, cy),  # EAST
                (cx - 1, cy),  # WEST
            ]

            for nx, ny in neighbors:
                if 0 <= nx < BOARD_SIZE and 0 <= ny < BOARD_SIZE:
                    neighbor = (nx, ny)

                    # Check if neighbor is blocked (e.g. locked quadrant)
                    if neighbor in blocked_positions and neighbor != goal:
                        continue

                    tentative_g = g_score[current] + 1
                    if tentative_g < g_score.get(neighbor, float("inf")):
                        came_from[neighbor] = current
                        g_score[neighbor] = tentative_g
                        f_score = tentative_g + distance(neighbor, goal)
                        heapq.heappush(open_set, (f_score, neighbor))

        # Fallback: direct line path if no unblocked path found
        return cls._direct_fallback_path(start, goal)

    @classmethod
    def _direct_fallback_path(cls, start: Position, goal: Position) -> List[Position]:
        """Generates direct step path when A* search finds no unblocked path."""
        path = [start]
        cx, cy = start
        gx, gy = goal

        while (cx, cy) != (gx, gy):
            if cx < gx:
                cx += 1
            elif cx > gx:
                cx -= 1
            elif cy < gy:
                cy += 1
            elif cy > gy:
                cy -= 1
            path.append((cx, cy))
        return path


def find_path(
    start: Position,
    goal: Position,
    state: WorldState,
    blocked_positions: Optional[Set[Position]] = None,
) -> List[Position]:
    """Helper wrapper function calling AStarPathfinder.find_path."""
    return AStarPathfinder.find_path(start, goal, state, blocked_positions)


def reachable_tiles(
    start: Position, max_distance: int, state: WorldState
) -> List[Position]:
    """
    Returns list of all grid positions reachable within max_distance steps from start.
    """
    reachable = []
    blocked = state.get_locked_positions()

    for y in range(BOARD_SIZE):
        for x in range(BOARD_SIZE):
            pos = (x, y)
            if pos not in blocked and distance(start, pos) <= max_distance:
                reachable.append(pos)

    return reachable
