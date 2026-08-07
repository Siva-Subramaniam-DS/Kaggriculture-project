"""
World State Domain Models for Kaggriculture AI System.
Provides strongly-typed dataclass abstractions for tiles, plants, animals, market, town, player state,
and the top-level WorldState object graph with fast spatial indexing queries.
"""

from dataclasses import dataclass, field
from typing import List, Dict, Tuple, Optional, Set, Any
from .constants import QUADRANT_BOUNDS

Position = Tuple[int, int]


@dataclass
class PlantState:
    """Represents the state of a crop planted on a farm tile."""
    crop: str
    planted_day: int
    watered_today: bool = False
    consecutive_unwatered: int = 0
    yield_units: int = 0
    max_lifespan_step: int = -1
    fertilized_until_day: int = -1

    @property
    def is_harvestable(self) -> bool:
        """Returns True if crop has harvestable yield units available."""
        return self.yield_units > 0


@dataclass
class AnimalState:
    """Represents the state of an animal structure (COOP or PASTURE) and occupant."""
    kind: str  # 'COOP' or 'PASTURE'
    animal: Optional[str] = None  # 'GOOSE', 'COW', 'SHEEP', or None
    placed_day: int = 0
    yield_units: int = 0
    fed_today: bool = False
    consecutive_unfed: int = 0
    cared_today: bool = False
    fertilizer_available: bool = False
    pending_care_bonus: int = 0

    @property
    def is_occupied(self) -> bool:
        """Returns True if structure has an animal placed on it."""
        return self.animal is not None and str(self.animal).strip().upper() not in ["", "NONE"]


@dataclass
class TileState:
    """Represents a single cell on the 10x10 farm grid."""
    x: int
    y: int
    is_locked: bool = False
    plant: Optional[PlantState] = None
    weed: bool = False
    animal: Optional[AnimalState] = None

    @property
    def pos(self) -> Position:
        """Returns (x, y) grid coordinates."""
        return (self.x, self.y)

    @property
    def is_empty(self) -> bool:
        """Returns True if tile is unlocked, has no plant, no weed, and no animal structure."""
        return not self.is_locked and self.plant is None and not self.weed and self.animal is None


@dataclass
class PlayerState:
    """Represents public and private state of a player."""
    player_id: int
    money: float
    farmer_pos: Position
    hands_pos: List[Position] = field(default_factory=list)
    unlocked_quadrants: Set[str] = field(default_factory=set)
    hires_today: int = 0
    shed: Dict[str, int] = field(default_factory=dict)
    seeds: Dict[str, int] = field(default_factory=dict)
    inventories: List[Dict[str, int]] = field(default_factory=list)


@dataclass
class MarketState:
    """Represents shared market inventory levels and current prices."""
    inventory: Dict[str, int] = field(default_factory=dict)
    prices: Dict[str, int] = field(default_factory=dict)


@dataclass
class TownState:
    """Represents shared town state and list of unlocked commercial shops."""
    unlocked_shops: List[str] = field(default_factory=list)


@dataclass
class WorldState:
    """Top-level immutable snapshot of game state at a single step."""
    step: int
    day: int
    hour: int
    player_id: int
    me: PlayerState
    opponent: PlayerState
    market: MarketState
    town: TownState
    grid: List[List[TileState]]

    def get_tile(self, x: int, y: int) -> TileState:
        """Retrieves TileState at grid coordinate (x, y)."""
        return self.grid[y][x]

    def get_empty_unlocked_tiles(self) -> List[TileState]:
        """Returns all unlocked tiles currently empty."""
        return [
            tile
            for row in self.grid
            for tile in row
            if tile.is_empty
        ]

    def get_plants(self, crop_filter: Optional[str] = None) -> List[TileState]:
        """Returns all tiles containing plants, optionally filtered by crop type."""
        plants = []
        for row in self.grid:
            for tile in row:
                if tile.plant:
                    if crop_filter is None or tile.plant.crop.upper() == crop_filter.upper():
                        plants.append(tile)
        return plants

    def get_harvestable_plants(self) -> List[TileState]:
        """Returns all tiles with harvestable plants (yield_units > 0)."""
        return [
            tile
            for row in self.grid
            for tile in row
            if tile.plant and tile.plant.is_harvestable
        ]

    def get_unwatered_plants(self) -> List[TileState]:
        """Returns all tiles with plants needing water today."""
        return [
            tile
            for row in self.grid
            for tile in row
            if tile.plant and not tile.plant.watered_today
        ]

    def get_animal_structures(self) -> List[TileState]:
        """Returns all tiles containing coop or pasture structures."""
        return [
            tile
            for row in self.grid
            for tile in row
            if tile.animal is not None
        ]

    def get_unfed_animals(self) -> List[TileState]:
        """Returns all tiles with occupied animal structures needing feed today."""
        return [
            tile
            for row in self.grid
            for tile in row
            if tile.animal and tile.animal.is_occupied and not tile.animal.fed_today
        ]

    def get_weeds(self) -> List[TileState]:
        """Returns all tiles containing weeds."""
        return [
            tile
            for row in self.grid
            for tile in row
            if tile.weed
        ]

    def get_locked_positions(self) -> Set[Position]:
        """Returns set of all grid positions currently locked."""
        return {
            (tile.x, tile.y)
            for row in self.grid
            for tile in row
            if tile.is_locked
        }
