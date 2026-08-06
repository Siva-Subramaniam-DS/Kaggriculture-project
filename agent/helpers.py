"""
Helper functions for coordinate geometry, grid calculations, and distance metrics.
"""

from typing import Tuple, List, Optional
from .constants import SHED_ADJACENT_TILES, DEFAULT_BOARD_SIZE

Position = Tuple[int, int]


def manhattan_distance(pos1: Position, pos2: Position) -> int:
    """Calculates Manhattan distance between two grid positions."""
    return abs(pos1[0] - pos2[0]) + abs(pos1[1] - pos2[1])


def is_shed_adjacent(pos: Position, board_size: int = DEFAULT_BOARD_SIZE) -> bool:
    """Checks if a position is orthogonally adjacent to the central shed."""
    if board_size == 10:
        return pos in SHED_ADJACENT_TILES
    half = board_size // 2
    return pos in {(half - 1, half - 1), (half, half - 1), (half - 1, half), (half, half)}


def get_quadrant(x: int, y: int, board_size: int = DEFAULT_BOARD_SIZE) -> str:
    """Determines which quadrant (NW, NE, SW, SE) a cell belongs to."""
    half = board_size // 2
    if x < half and y < half:
        return "NW"
    elif x >= half and y < half:
        return "NE"
    elif x < half and y >= half:
        return "SW"
    else:
        return "SE"


def get_adjacent_positions(pos: Position, board_size: int = DEFAULT_BOARD_SIZE) -> List[Position]:
    """Returns valid orthogonal adjacent cells within board boundaries."""
    x, y = pos
    neighbors = []
    for dx, dy in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
        nx, ny = x + dx, y + dy
        if 0 <= nx < board_size and 0 <= ny < board_size:
            neighbors.append((nx, ny))
    return neighbors


def direction_to(from_pos: Position, to_pos: Position) -> Optional[str]:
    """
    Returns step direction ('NORTH', 'SOUTH', 'EAST', 'WEST') if target is 1 step away.
    Returns None if target is not adjacent or identical.
    """
    fx, fy = from_pos
    tx, ty = to_pos
    if tx == fx and ty == fy - 1:
        return "NORTH"
    if tx == fx and ty == fy + 1:
        return "SOUTH"
    if tx == fx + 1 and ty == fy:
        return "EAST"
    if tx == fx - 1 and ty == fy:
        return "WEST"
    return None
