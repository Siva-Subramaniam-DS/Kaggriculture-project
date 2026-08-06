"""
Crop Manager Module for Kaggriculture.
Calculates Crop ROI, growth timelines, season-aware seed selection, and fertilizing strategies.
"""

from typing import Dict, Any, Optional, List
from .constants import CROP_SPECS, TOTAL_DAYS
from .state import WorldState, TileState, PlantState


class CropManager:
    """
    Crop Manager evaluating economics, expected harvest yields, ROI, and fertilizing decisions.
    """

    @classmethod
    def calculate_crop_roi(cls, crop_type: str, state: WorldState) -> float:
        """
        Calculates Net Daily ROI ($/tile/day) for a given crop type based on current market prices.
        """
        spec = CROP_SPECS.get(crop_type)
        if not spec:
            return 0.0

        growth_days = spec["max_yield_day"]
        remaining_days = TOTAL_DAYS - state.day

        if growth_days > remaining_days:
            return 0.0

        seed_cost = spec["seed_cost"]
        current_price = state.market.prices.get(crop_type, spec["base_price"])

        if spec["ongoing"]:
            expected_units = spec["yield_count"]
        else:
            expected_units = spec.get("max_yield_unfertilized", 4)

        gross_revenue = expected_units * current_price
        net_profit = gross_revenue - seed_cost

        if net_profit <= 0:
            return 0.0

        return net_profit / growth_days

    @classmethod
    def select_best_crop_to_plant(cls, state: WorldState) -> Optional[str]:
        """
        Selects balanced portfolio crop type:
        - Primary cash generator: Wheat & Carrot for rapid 2-day turnover.
        - High-value investment: Melon (max 2 active) when cash reserve > $300.
        """
        me = state.me
        remaining_days = TOTAL_DAYS - state.day

        active_melons = len(state.get_plants("MELON"))
        active_carrots = len(state.get_plants("CARROT"))

        # Maintain max 2 Melons to avoid locking all farm tiles in 10-day growth cycles
        if remaining_days >= 10 and me.money >= 300 and active_melons < 2:
            return "MELON"

        # Continuous cash turnover crops (Carrot: $35, 2-day yield | Wheat: $25, 2-day yield)
        if remaining_days >= 3 and active_carrots < 6 and me.money >= 20:
            return "CARROT"

        if remaining_days >= 2 and me.money >= 10:
            return "WHEAT"

        return "WHEAT"

    @classmethod
    def should_fertilize(cls, tile: TileState, state: WorldState) -> bool:
        """
        Evaluates whether fertilizing a plant tile yields positive net profit.
        """
        if not tile.plant:
            return False

        plant = tile.plant
        crop_type = plant.crop
        spec = CROP_SPECS.get(crop_type, {})

        if plant.fertilized_until_day >= state.day:
            return False

        fertilizer_in_shed = state.me.shed.get("FERTILIZER", 0)
        if fertilizer_in_shed > 0:
            return True

        if crop_type not in ["MELON", "STRAWBERRY", "TOMATO"]:
            return False

        current_price = state.market.prices.get(crop_type, spec.get("base_price", 25))
        if state.me.money < 200:
            return False

        additional_yield_units = 3 if not spec.get("ongoing", False) else 2
        additional_revenue = additional_yield_units * current_price

        return additional_revenue > 120.0
