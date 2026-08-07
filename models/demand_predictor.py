"""
Town Demand Predictor Model for Kaggriculture (Phase 5).
Tracks shop unlock schedules, town center demand scaling, and daily product consumption.
"""

from typing import List, Dict, Set

# Shop Demand Mapping
SHOP_DEMAND: Dict[str, Set[str]] = {
    "BAKERY": {"EGG", "WHEAT"},
    "PIZZA_SHOP": {"MILK", "TOMATO", "WHEAT"},
    "BRUNCH_SPOT": {"EGG", "WHEAT", "STRAWBERRY"},
    "YARN_STORE": {"WOOL"},
    "ICE_CREAM_SHOP": {"STRAWBERRY", "MILK", "WHEAT"},
    "PET_CAFE": {"CARROT"},
    "SMOOTHIE_SHOP": {"STRAWBERRY", "MILK"},
    "FARMERS_MARKET": {"WHEAT", "CARROT", "TOMATO", "STRAWBERRY"},
}


class DemandPredictor:
    """
    Demand Predictor forecasting daily product consumption by unlocked town shops and town center.
    """

    @classmethod
    def calculate_daily_consumption(cls, unlocked_shops: List[str], day: int) -> Dict[str, int]:
        """
        Estimates daily market inventory reduction for each product based on active town buildings.
        """
        consumption = {prod: 0 for prod in ["WHEAT", "CARROT", "TOMATO", "STRAWBERRY", "MELON", "EGG", "MILK", "WOOL"]}

        # Town center consumption (ticks every 12 turns = 2 times per day)
        center_mult = 1
        if day >= 20:
            center_mult = 4
        elif day >= 10:
            center_mult = 2

        # 2 ticks per day * center_mult
        for prod in consumption:
            consumption[prod] += 2 * center_mult

        # Unlocked shops consumption (ticks every 4 turns = 6 times per day)
        for shop in unlocked_shops:
            demanded = SHOP_DEMAND.get(shop.upper(), set())
            is_single = (len(demanded) == 1)
            mult = 2 if is_single else 1
            for prod in demanded:
                if prod in consumption:
                    consumption[prod] += 6 * mult

        return consumption
