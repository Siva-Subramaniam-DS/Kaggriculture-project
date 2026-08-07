"""
Animal Manager Module for Kaggriculture (Phase 4).
Drives the Cow/Milk Engine ($100,000+ strategy used by top Kaggle players).
Manages Pasture construction, Cow acquisition, daily Wheat feeding, Care yield bonuses, and Milk harvesting.
"""

from typing import Dict, Any, Optional, List, Tuple
from .constants import ANIMAL_SPECS, TOTAL_DAYS, SHED_ADJACENT_TILES
from .state import WorldState, TileState, AnimalState
from .helpers import manhattan_distance


class AnimalManager:
    """
    Animal Manager evaluating livestock economics, pasture/coop construction,
    wheat feed overhead, care yield bonuses, and animal placement.
    """

    @classmethod
    def evaluate_animal_roi(cls, animal_type: str, state: WorldState) -> float:
        spec = ANIMAL_SPECS.get(animal_type)
        if not spec:
            return 0.0

        remaining_days = TOTAL_DAYS - state.day
        first_yield_day = spec["first_yield_day"]

        if remaining_days <= first_yield_day + 1:
            return 0.0

        buy_cost = spec["buy_cost"]
        structure_cost = 100
        product_price = state.market.prices.get(spec["product"], spec["base_product_price"])
        wheat_feed_cost = state.market.prices.get("WHEAT", 25)

        production_days = remaining_days - first_yield_day
        expected_yield_count = production_days // spec["yield_interval"]

        gross_revenue = expected_yield_count * product_price
        total_feed_cost = remaining_days * wheat_feed_cost
        total_cost = buy_cost + structure_cost + total_feed_cost

        net_profit = gross_revenue - total_cost
        return max(0.0, net_profit / remaining_days)

    @classmethod
    def select_best_animal_to_buy(cls, state: WorldState) -> Optional[str]:
        """
        Prioritizes COW acquisition for high-yield Milk production ($160-$256/unit).
        """
        if state.day >= 22:
            return None  # Freeze animal purchases late game

        me = state.me
        if me.money < 500:
            return None

        # Count active cows vs pastures
        occupied_cows = len([t for t in state.get_animal_structures() if t.animal and t.animal.animal == "COW"])
        unoccupied_pastures = len([t for t in state.get_animal_structures() if t.animal and t.animal.kind == "PASTURE" and not t.animal.is_occupied])
        cows_in_shed = me.shed.get("COW", 0)

        # Target up to 4-6 Cows in early/mid game
        if occupied_cows + cows_in_shed < 6:
            if me.money >= 500:
                return "COW"

        return None

    @classmethod
    def get_best_pasture_build_tile(cls, state: WorldState) -> Optional[Tuple[int, int]]:
        """
        Finds empty tile closest to shed to build a new Pasture.
        """
        empty_tiles = state.get_empty_unlocked_tiles()
        if not empty_tiles:
            return None

        # Sort empty tiles by distance to shed
        empty_tiles.sort(key=lambda t: min(manhattan_distance(t.pos, s) for s in SHED_ADJACENT_TILES))
        return empty_tiles[0].pos
