"""
Strongly-typed World State representations for Kaggriculture.
Encapsulates player data, grid tile state, market data, and query helper functions.
"""

from dataclasses import dataclass, field
from typing import List, Dict, Tuple, Optional, Any
from .helpers import get_quadrant


@dataclass
class PlantState:
    crop: str
    planted_day: int
    watered_today: bool
    consecutive_unwatered: int
    yield_units: int
    max_lifespan_step: int
    fertilized_until_day: int

    @property
    def is_harvestable(self) -> bool:
        return self.yield_units > 0


@dataclass
class WeedState:
    pass


@dataclass
class AnimalState:
    kind: str  # "COOP" or "PASTURE"
    animal: Optional[str]  # "GOOSE", "COW", "SHEEP", or None
    placed_day: int
    yield_units: int
    fed_today: bool
    consecutive_unfed: int
    cared_today: bool
    fertilizer_available: bool
    pending_care_bonus: int

    @property
    def is_occupied(self) -> bool:
        return self.animal is not None

    @property
    def is_harvestable(self) -> bool:
        return self.yield_units > 0


@dataclass
class TileState:
    x: int
    y: int
    quadrant: str
    is_locked: bool
    is_empty: bool
    plant: Optional[PlantState] = None
    weed: Optional[WeedState] = None
    animal: Optional[AnimalState] = None

    @property
    def pos(self) -> Tuple[int, int]:
        return (self.x, self.y)


@dataclass
class PlayerState:
    money: float
    farmer_pos: Tuple[int, int]
    hands_pos: List[Tuple[int, int]]
    unlocked_quadrants: List[str]
    shed: Dict[str, int]
    seeds: Dict[str, int]
    inventories: List[Dict[str, int]]  # [0] is farmer inventory, subsequent are hands
    hires_today: int


@dataclass
class MarketState:
    inventory: Dict[str, int]
    prices: Dict[str, int]


@dataclass
class TownState:
    unlocked_shops: List[str]


@dataclass
class WorldState:
    step: int
    day: int
    hour: int
    player_id: int
    me: PlayerState
    opponent: PlayerState
    grid: List[List[TileState]]
    market: MarketState
    town: TownState

    def get_tile(self, x: int, y: int) -> TileState:
        """Retrieve tile at (x, y)."""
        return self.grid[y][x]

    def get_empty_unlocked_tiles(self) -> List[TileState]:
        """Returns list of unlocked tiles that have no plant, weed, or structure."""
        empty_tiles = []
        for row in self.grid:
            for tile in row:
                if not tile.is_locked and tile.is_empty:
                    empty_tiles.append(tile)
        return empty_tiles

    def get_plants(self, crop: Optional[str] = None) -> List[TileState]:
        """Returns all tiles containing plants, optionally filtered by crop type."""
        plants = []
        for row in self.grid:
            for tile in row:
                if tile.plant:
                    if crop is None or tile.plant.crop == crop:
                        plants.append(tile)
        return plants

    def get_unwatered_plants(self) -> List[TileState]:
        """Returns plant tiles that have not been watered today."""
        return [t for t in self.get_plants() if t.plant and not t.plant.watered_today]

    def get_harvestable_plants(self) -> List[TileState]:
        """Returns plant tiles that have yield ready to harvest."""
        return [t for t in self.get_plants() if t.plant and t.plant.is_harvestable]

    def get_animal_structures(self) -> List[TileState]:
        """Returns all coop and pasture tiles."""
        structures = []
        for row in self.grid:
            for tile in row:
                if tile.animal:
                    structures.append(tile)
        return structures

    def get_unfed_animals(self) -> List[TileState]:
        """Returns animal structure tiles with an animal that is not yet fed today."""
        return [t for t in self.get_animal_structures() if t.animal and t.animal.is_occupied and not t.animal.fed_today]

    def get_weeds(self) -> List[TileState]:
        """Returns tiles containing weeds."""
        weeds = []
        for row in self.grid:
            for tile in row:
                if tile.weed:
                    weeds.append(tile)
        return weeds

    def get_locked_positions(self) -> set:
        """Returns set of (x, y) positions that are locked/unreachable."""
        return {
            tile.pos
            for row in self.grid
            for tile in row
            if tile.is_locked
        }
