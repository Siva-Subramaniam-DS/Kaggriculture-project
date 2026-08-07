"""
Constants and Game Specifications for Kaggriculture AI System.
Defines crop profiles, animal profiles, price curve parameters, town shop profiles,
quadrant maps, board geometry, and performance constants.
"""

from dataclasses import dataclass
from typing import Dict, Any, Set, Tuple


# ==============================================================================
# 1. BOARD & GAME CONFIGURATION CONSTANTS
# ==============================================================================

BOARD_SIZE: int = 10
DEFAULT_BOARD_SIZE: int = BOARD_SIZE
TURNS_PER_DAY: int = 24
TOTAL_DAYS: int = 30
EPISODE_STEPS: int = TURNS_PER_DAY * TOTAL_DAYS  # 720 turns total
SHED_CAPACITY: int = 100
WEED_SPAWN_CHANCE: float = 0.005
STARTING_MONEY: float = 3000.0
MAX_MARKET_ORDERS_PER_TURN: int = 10

# Quadrant boundaries on a 10x10 board:
# NW: x in [0, 4], y in [0, 4]  (Unlocked at start)
# NE: x in [5, 9], y in [0, 4]  (Cost: $1,000)
# SW: x in [0, 4], y in [5, 9]  (Cost: $2,000)
# SE: x in [5, 9], y in [5, 9]  (Cost: $4,000)
QUADRANT_BOUNDS: Dict[str, Tuple[Tuple[int, int], Tuple[int, int]]] = {
    "NW": ((0, 4), (0, 4)),
    "NE": ((5, 9), (0, 4)),
    "SW": ((0, 4), (5, 9)),
    "SE": ((5, 9), (5, 9)),
}

LAND_UNLOCK_COSTS: Tuple[int, int, int] = (1000, 2000, 4000)

# Central shed adjacent coordinates on a 10x10 grid (center 4 playable tiles)
SHED_ADJACENT_TILES: Set[Tuple[int, int]] = {(4, 4), (5, 4), (4, 5), (5, 5)}


# ==============================================================================
# 2. CROP SPECIFICATION DATACLASS & DICTIONARY
# ==============================================================================

@dataclass(frozen=True)
class CropSpec:
    """Immutable specification data for a crop type."""
    crop_id: str
    seed_cost: int
    base_price: int
    first_yield_day: int
    max_yield_day: int
    max_yield_unfertilized: int
    max_yield_fertilized: int
    ongoing: bool
    yield_per_tile_per_day: float


CROP_SPECS: Dict[str, CropSpec] = {
    "WHEAT": CropSpec(
        crop_id="WHEAT",
        seed_cost=10,
        base_price=25,
        first_yield_day=2,
        max_yield_day=4,
        max_yield_unfertilized=4,
        max_yield_fertilized=6,
        ongoing=False,
        yield_per_tile_per_day=0.80,
    ),
    "CARROT": CropSpec(
        crop_id="CARROT",
        seed_cost=20,
        base_price=35,
        first_yield_day=2,
        max_yield_day=3,
        max_yield_unfertilized=3,
        max_yield_fertilized=4,
        ongoing=False,
        yield_per_tile_per_day=0.75,
    ),
    "TOMATO": CropSpec(
        crop_id="TOMATO",
        seed_cost=50,
        base_price=60,
        first_yield_day=8,
        max_yield_day=11,
        max_yield_unfertilized=4,
        max_yield_fertilized=8,
        ongoing=True,
        yield_per_tile_per_day=0.33,
    ),
    "STRAWBERRY": CropSpec(
        crop_id="STRAWBERRY",
        seed_cost=100,
        base_price=120,
        first_yield_day=10,
        max_yield_day=16,
        max_yield_unfertilized=4,
        max_yield_fertilized=8,
        ongoing=True,
        yield_per_tile_per_day=0.24,
    ),
    "MELON": CropSpec(
        crop_id="MELON",
        seed_cost=80,
        base_price=250,
        first_yield_day=10,
        max_yield_day=10,
        max_yield_unfertilized=6,
        max_yield_fertilized=6,
        ongoing=False,
        yield_per_tile_per_day=0.55,
    ),
}


# ==============================================================================
# 3. ANIMAL SPECIFICATION DATACLASS & DICTIONARY
# ==============================================================================

@dataclass(frozen=True)
class AnimalSpec:
    """Immutable specification data for livestock types."""
    animal_id: str
    product_id: str
    buy_cost: int
    base_product_price: int
    structure_type: str
    first_yield_day: int
    yield_interval: int
    max_held: int
    yield_per_tile_per_day: float


ANIMAL_SPECS: Dict[str, AnimalSpec] = {
    "GOOSE": AnimalSpec(
        animal_id="GOOSE",
        product_id="EGG",
        buy_cost=300,
        base_product_price=50,
        structure_type="COOP",
        first_yield_day=4,
        yield_interval=1,
        max_held=4,
        yield_per_tile_per_day=1.00,
    ),
    "COW": AnimalSpec(
        animal_id="COW",
        product_id="MILK",
        buy_cost=400,
        base_product_price=160,
        structure_type="PASTURE",
        first_yield_day=8,
        yield_interval=2,
        max_held=6,
        yield_per_tile_per_day=0.50,
    ),
    "SHEEP": AnimalSpec(
        animal_id="SHEEP",
        product_id="WOOL",
        buy_cost=500,
        base_product_price=200,
        structure_type="PASTURE",
        first_yield_day=6,
        yield_interval=3,
        max_held=6,
        yield_per_tile_per_day=0.33,
    ),
}


# ==============================================================================
# 4. MARKET PRICE CURVE PARAMETERS
# ==============================================================================

@dataclass(frozen=True)
class MarketParamSpec:
    """Immutable specifications for resource non-linear price curve functions."""
    base: int
    I0: int
    T: int
    below_func: str
    below_target: float
    above_func: str
    above_target: float


MARKET_PARAMS: Dict[str, MarketParamSpec] = {
    "WHEAT": MarketParamSpec(base=25, I0=10000, T=400, below_func="sqrt", below_target=0.80, above_func="log", above_target=0.20),
    "CARROT": MarketParamSpec(base=35, I0=10000, T=450, below_func="log", below_target=0.20, above_func="sqrt", above_target=0.70),
    "TOMATO": MarketParamSpec(base=60, I0=10000, T=200, below_func="linear", below_target=0.40, above_func="sqrt", above_target=0.60),
    "STRAWBERRY": MarketParamSpec(base=120, I0=10000, T=100, below_func="sqrt", below_target=0.70, above_func="linear", above_target=1.60),
    "MELON": MarketParamSpec(base=250, I0=10000, T=300, below_func="log", below_target=0.20, above_func="sq", above_target=3.60),
    "EGG": MarketParamSpec(base=50, I0=10000, T=332, below_func="linear", below_target=0.40, above_func="log", above_target=0.20),
    "MILK": MarketParamSpec(base=160, I0=10000, T=122, below_func="sqrt", below_target=0.60, above_func="linear", above_target=1.60),
    "WOOL": MarketParamSpec(base=200, I0=10000, T=105, below_func="log", below_target=0.20, above_func="sq", above_target=3.20),
    "FERTILIZER": MarketParamSpec(base=100, I0=10000, T=200, below_func="linear", below_target=0.40, above_func="linear", above_target=0.40),
}


# ==============================================================================
# 5. TOWN SHOP DEMAND DICTIONARY
# ==============================================================================

TOWN_SHOP_DEMANDS: Dict[str, Set[str]] = {
    "BAKERY": {"EGG", "WHEAT"},
    "PIZZA_SHOP": {"MILK", "TOMATO", "WHEAT"},
    "BRUNCH_SPOT": {"EGG", "WHEAT", "STRAWBERRY"},
    "YARN_STORE": {"WOOL"},
    "ICE_CREAM_SHOP": {"STRAWBERRY", "MILK", "WHEAT"},
    "PET_CAFE": {"CARROT"},
    "SMOOTHIE_SHOP": {"STRAWBERRY", "MILK"},
    "FARMERS_MARKET": {"WHEAT", "CARROT", "TOMATO", "STRAWBERRY"},
}
