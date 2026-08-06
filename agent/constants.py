"""
Domain Constants for Kaggriculture Competition Agent.
Defines crop specs, animal specs, terrain parameters, market limits, and game mechanics.
"""

from typing import Dict, Any

# Game Horizon & Board Constants
DEFAULT_BOARD_SIZE = 10
TURNS_PER_DAY = 24
TOTAL_DAYS = 30
EPISODE_STEPS = TURNS_PER_DAY * TOTAL_DAYS  # 720
SHED_CAPACITY = 100
MAX_MARKET_ORDERS_PER_TURN = 10

# Central 4 tiles on 10x10 board adjacent to the shed: (4,4), (5,4), (4,5), (5,5)
SHED_ADJACENT_TILES = {(4, 4), (5, 4), (4, 5), (5, 5)}

# Quadrant Definitions (for 10x10 board, 5x5 sub-grids)
QUADRANT_RANGES = {
    "NW": (range(0, 5), range(0, 5)),    # x in 0..4, y in 0..4
    "NE": (range(5, 10), range(0, 5)),   # x in 5..9, y in 0..4
    "SW": (range(0, 5), range(5, 10)),   # x in 0..4, y in 5..9
    "SE": (range(5, 10), range(5, 10)),  # x in 5..9, y in 5..9
}

# Crop Specifications
CROP_SPECS: Dict[str, Dict[str, Any]] = {
    "WHEAT": {
        "seed_cost": 10,
        "base_price": 25,
        "first_yield_day": 2,
        "max_yield_day": 4,
        "ongoing": False,
        "max_yield": 6,
        "max_yield_unfertilized": 4,
        "daily_yield_rate": 0.80,
    },
    "CARROT": {
        "seed_cost": 20,
        "base_price": 35,
        "first_yield_day": 2,
        "max_yield_day": 3,
        "ongoing": False,
        "max_yield": 4,
        "max_yield_unfertilized": 3,
        "daily_yield_rate": 0.75,
    },
    "TOMATO": {
        "seed_cost": 50,
        "base_price": 60,
        "first_yield_day": 8,
        "max_yield_day": 11,
        "ongoing": True,
        "yield_interval": 1,
        "yield_count": 4,
        "max_yield": 4,
        "daily_yield_rate": 0.33,
    },
    "STRAWBERRY": {
        "seed_cost": 100,
        "base_price": 120,
        "first_yield_day": 10,
        "max_yield_day": 16,
        "ongoing": True,
        "yield_interval": 2,
        "yield_count": 4,
        "max_yield": 4,
        "daily_yield_rate": 0.24,
    },
    "MELON": {
        "seed_cost": 80,
        "base_price": 250,
        "first_yield_day": 10,
        "max_yield_day": 10,
        "ongoing": False,
        "max_yield": 6,
        "daily_yield_rate": 0.55,
    },
}

# Animal Specifications
ANIMAL_SPECS: Dict[str, Dict[str, Any]] = {
    "GOOSE": {
        "buy_cost": 300,
        "product": "EGG",
        "base_product_price": 50,
        "first_yield_day": 4,
        "yield_interval": 1,
        "structure": "COOP",
        "max_held": 4,
        "daily_rate": 1.00,
    },
    "COW": {
        "buy_cost": 400,
        "product": "MILK",
        "base_product_price": 160,
        "first_yield_day": 8,
        "yield_interval": 2,
        "structure": "PASTURE",
        "max_held": 6,
        "daily_rate": 0.50,
    },
    "SHEEP": {
        "buy_cost": 500,
        "product": "WOOL",
        "base_product_price": 200,
        "first_yield_day": 6,
        "yield_interval": 3,
        "structure": "PASTURE",
        "max_held": 6,
        "daily_rate": 0.33,
    },
}

# Land Expansion Costs
LAND_UNLOCK_COSTS = [1000, 2000, 4000]

# All Resource Identifiers
PRODUCTS = ["WHEAT", "CARROT", "TOMATO", "STRAWBERRY", "MELON", "EGG", "MILK", "WOOL", "FERTILIZER"]
SEEDS = ["WHEAT", "CARROT", "TOMATO", "STRAWBERRY", "MELON"]
ANIMALS = ["GOOSE", "COW", "SHEEP"]
