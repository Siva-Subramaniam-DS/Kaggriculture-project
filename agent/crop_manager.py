"""
Crop Manager Module for Kaggriculture AI System.
Tracks crop lifecycles, plant age, growth stages, water schedules, fertilizing profitability,
harvest timing, remaining lifespan, and multi-turn ROI economics.

Growth Stages:
  - 'SEEDLING': Plant age in [0, ceil(max_yield_day / 2) - 1]. Growing base plant.
  - 'GROWING': Plant age in [ceil(max_yield_day / 2), max_yield_day - 1]. In bonus yield window under daily watering.
  - 'PEAK_YIELD': Plant age == max_yield_day (or ongoing scheduled yield). Harvestable at maximum yield.
  - 'DECAYING': Plant age > max_yield_day. Yield decreases by 1 every other turn.
  - 'WEED': Plant has decayed to 0 yield or turned into a weed dict.

Calculations:
  - expected_profit = yield_units * current_market_price
  - expected_future_profit = max_yield_units * expected_market_price - seed_cost - (water_days * water_cost)
  - Crop ROI ($/tile/day) = (max_yield * market_price - seed_cost) / (max_yield_day * occupancy_days)
"""

import math
from typing import Dict, Any, Optional
from .world_state import WorldState, TileState, PlantState
from .constants import CROP_SPECS, TOTAL_DAYS, TURNS_PER_DAY


class CropManager:
    """
    Crop Manager evaluating plant lifecycles, growth stages, harvest timing, and crop economics.
    """

    @classmethod
    def get_growth_stage(cls, tile: TileState, state: WorldState) -> str:
        """
        Determines growth stage of plant on tile: 'SEEDLING', 'GROWING', 'PEAK_YIELD', 'DECAYING', or 'WEED'.
        """
        if tile.weed:
            return "WEED"
        if not tile.plant:
            return "EMPTY"

        plant = tile.plant
        crop_spec = CROP_SPECS.get(plant.crop)
        if not crop_spec:
            return "UNKNOWN"

        crop_age = state.day - plant.planted_day
        max_yield_day = crop_spec.max_yield_day
        bonus_start_day = math.ceil(max_yield_day / 2.0)

        if plant.consecutive_unwatered >= 2:
            return "WEED"
        if crop_age > max_yield_day:
            return "DECAYING"
        if crop_age >= max_yield_day:
            return "PEAK_YIELD"
        if crop_age >= bonus_start_day:
            return "GROWING"

        return "SEEDLING"

    @classmethod
    def get_remaining_lifespan(cls, tile: TileState, state: WorldState) -> int:
        """
        Calculates remaining days/turns before crop decay or expiration.
        """
        if not tile.plant:
            return 0

        plant = tile.plant
        crop_spec = CROP_SPECS.get(plant.crop)
        max_yield_day = crop_spec.max_yield_day if crop_spec else 4
        crop_age = state.day - plant.planted_day

        # One-time crops decay starting 1 day after max_yield_day
        max_lifespan_days = max_yield_day + 1
        remaining_days = max(0, max_lifespan_days - crop_age)
        return remaining_days

    @classmethod
    def should_water(cls, tile: TileState, state: WorldState) -> bool:
        """
        Determines whether plant should be watered today.
        Returns True if plant has not been watered today and is not yet decaying or a weed.
        """
        if not tile.plant:
            return False

        plant = tile.plant
        stage = cls.get_growth_stage(tile, state)

        if plant.watered_today:
            return False
        if stage in ["WEED", "DECAYING"]:
            return False

        return True

    @classmethod
    def should_harvest(cls, tile: TileState, state: WorldState) -> bool:
        """
        Determines whether plant should be harvested immediately.
        One-time crops are harvested at peak yield age (crop_age >= max_yield_day) or when facing decay.
        Ongoing crops (Tomato, Strawberry) are harvested whenever yield_units > 0.
        """
        if not tile.plant or not tile.plant.is_harvestable:
            return False

        plant = tile.plant
        crop_spec = CROP_SPECS.get(plant.crop)
        if not crop_spec:
            return True

        crop_age = state.day - plant.planted_day
        max_yield_day = crop_spec.max_yield_day
        is_ongoing = crop_spec.ongoing

        # High priority harvest if at peak yield age, ongoing crop, or facing unwatered decay
        if is_ongoing or crop_age >= max_yield_day or plant.consecutive_unwatered >= 1:
            return True

        return False

    @classmethod
    def should_fertilize(cls, tile: TileState, state: WorldState) -> bool:
        """
        Evaluates whether fertilizing a plant is ROI positive.
        Fertilizer costs $100 and doubles per-day yield bonus for 3 days (+3 bonus units).
        Returns True if expected extra product value > $100 fertilizer cost.
        """
        if not tile.plant:
            return False

        plant = tile.plant
        if plant.fertilized_until_day >= state.day:
            return False  # Already fertilized

        crop_spec = CROP_SPECS.get(plant.crop)
        if not crop_spec or crop_spec.ongoing:
            return False

        crop_age = state.day - plant.planted_day
        max_yield_day = crop_spec.max_yield_day
        days_left_in_window = max(0, max_yield_day - crop_age)

        if days_left_in_window < 2:
            return False  # Not enough growth window remaining to absorb 3-day bonus

        fertilizer_cost = state.market.prices.get("FERTILIZER", 100)
        product_price = state.market.prices.get(plant.crop, crop_spec.base_price)

        # Expected extra yield = 1 unit/day for remaining window (up to 3 days)
        extra_units = min(3, days_left_in_window)
        extra_revenue = extra_units * product_price

        return extra_revenue > fertilizer_cost

    @classmethod
    def should_remove(cls, tile: TileState, state: WorldState) -> bool:
        """
        Determines whether tile should be cleared with DIG.
        Returns True if tile is a weed or contains a decayed plant with 0 yield.
        """
        if tile.weed:
            return True
        if tile.plant and tile.plant.yield_units == 0 and tile.plant.consecutive_unwatered >= 2:
            return True
        return False

    @classmethod
    def expected_profit(cls, tile: TileState, state: WorldState) -> float:
        """
        Calculates immediate dollar profit from harvesting current yield on tile.
        Formula: expected_profit = yield_units * current_market_price
        """
        if not tile.plant or tile.plant.yield_units <= 0:
            return 0.0

        plant = tile.plant
        crop_spec = CROP_SPECS.get(plant.crop)
        base_price = crop_spec.base_price if crop_spec else 25
        price = state.market.prices.get(plant.crop, base_price)

        return float(plant.yield_units * price)

    @classmethod
    def expected_future_profit(cls, tile: TileState, state: WorldState) -> float:
        """
        Calculates expected dollar profit upon reaching peak yield age under daily watering.
        Formula: expected_future_profit = max_yield * market_price - remaining_water_costs
        """
        if not tile.plant:
            return 0.0

        plant = tile.plant
        crop_spec = CROP_SPECS.get(plant.crop)
        if not crop_spec:
            return 0.0

        crop_age = state.day - plant.planted_day
        max_yield_day = crop_spec.max_yield_day
        days_to_peak = max(0, max_yield_day - crop_age)

        max_yield = crop_spec.max_yield_fertilized if plant.fertilized_until_day >= state.day else crop_spec.max_yield_unfertilized
        price = state.market.prices.get(plant.crop, crop_spec.base_price)

        gross_revenue = max_yield * price
        water_cost = days_to_peak * 0.0  # Water is free action, opportunity cost handled by planner

        return float(max(0.0, gross_revenue - water_cost))

    @classmethod
    def calculate_crop_roi(cls, crop_id: str, state: WorldState) -> float:
        """
        Calculates net ROI ($/tile/day) for planting a crop over the remaining season.
        Formula: ROI = (max_yield * market_price - seed_cost) / max_yield_day
        """
        crop_spec = CROP_SPECS.get(crop_id.upper())
        if not crop_spec:
            return 0.0

        remaining_days = TOTAL_DAYS - state.day
        max_yield_day = crop_spec.max_yield_day

        # Season cutoff: rule out crop if remaining season < growth time
        if remaining_days < max_yield_day:
            return 0.0

        seed_cost = crop_spec.seed_cost
        price = state.market.prices.get(crop_id.upper(), crop_spec.base_price)
        max_yield = crop_spec.max_yield_unfertilized

        net_profit = (max_yield * price) - seed_cost
        if net_profit <= 0:
            return 0.0

        return net_profit / max_yield_day
