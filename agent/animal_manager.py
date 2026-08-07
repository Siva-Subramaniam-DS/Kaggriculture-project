"""
Animal Manager Module for Kaggriculture AI System.
Tracks livestock lifecycles, feeding schedules, care bonus banking, production cycles,
fertilizer generation, product harvest value, and lifetime animal ROI modeling.

Livestock Profiles:
  - Goose: Cost $300, produces Eggs (base $50) every 1 day starting day 4. Coop required. Max held 4.
  - Cow: Cost $400, produces Milk (base $160) every 2 days starting day 8. Pasture required. Max held 6.
  - Sheep: Cost $500, produces Wool (base $200) every 3 days starting day 6. Pasture required. Max held 6.

Calculations:
  - CARE Bonus Banking: Increment +1 for every day fed AND cared for. Applied on next scheduled production.
  - Immediate Profit = yield_units * product_market_price
  - Lifetime Animal ROI ($/tile/day) = (total_yield_units * product_price - buy_cost - structure_cost - (days * wheat_price)) / remaining_days
"""

from typing import Dict, Any, Optional
from .world_state import WorldState, TileState, AnimalState
from .constants import ANIMAL_SPECS, TOTAL_DAYS


class AnimalManager:
    """
    Animal Manager evaluating livestock economics, feed schedules, care bonuses, and production cycles.
    """

    @classmethod
    def should_feed(cls, tile: TileState, state: WorldState) -> bool:
        """
        Determines whether an animal structure should be fed Wheat today.
        Returns True if structure has an occupied animal that has not been fed today.
        """
        if not tile.animal or not tile.animal.is_occupied:
            return False
        return not tile.animal.fed_today

    @classmethod
    def should_care(cls, tile: TileState, state: WorldState) -> bool:
        """
        Determines whether an animal should be cared for today.
        CARE banks a +1 yield bonus applied on the next scheduled production day.
        Returns True if animal is occupied, fed (or scheduled to be fed), and not yet cared for today.
        """
        if not tile.animal or not tile.animal.is_occupied:
            return False

        animal = tile.animal
        if animal.cared_today:
            return False

        return True

    @classmethod
    def get_pending_care_bonus(cls, tile: TileState) -> int:
        """
        Returns banked yield bonus points accumulated via CARE actions.
        """
        if not tile.animal or not tile.animal.is_occupied:
            return 0
        return tile.animal.pending_care_bonus

    @classmethod
    def should_harvest(cls, tile: TileState, state: WorldState) -> bool:
        """
        Determines whether animal products (Milk, Wool, Eggs) should be collected from tile.
        Returns True if tile has an occupied structure with yield_units > 0.
        """
        if not tile.animal or not tile.animal.is_occupied:
            return False
        return tile.animal.yield_units > 0

    @classmethod
    def should_collect_fertilizer(cls, tile: TileState, state: WorldState) -> bool:
        """
        Determines whether 1 unit of free fertilizer should be collected from animal tile.
        Every surviving animal makes 1 fertilizer available at the end of each day.
        """
        if not tile.animal:
            return False
        return tile.animal.fertilizer_available

    @classmethod
    def expected_profit(cls, tile: TileState, state: WorldState) -> float:
        """
        Calculates immediate dollar profit from harvesting current uncollected produce on tile.
        Formula: expected_profit = yield_units * product_market_price
        """
        if not tile.animal or not tile.animal.is_occupied or tile.animal.yield_units <= 0:
            return 0.0

        animal = tile.animal
        spec = ANIMAL_SPECS.get(animal.animal)
        if not spec:
            return 0.0

        product_id = spec.product_id
        base_price = spec.base_product_price
        price = state.market.prices.get(product_id, base_price)

        return float(animal.yield_units * price)

    @classmethod
    def expected_future_profit(cls, tile: TileState, state: WorldState) -> float:
        """
        Calculates expected dollar profit over the remaining season for an active animal.
        Formula: expected_future_profit = (production_cycles * (1 + care_bonus) * product_price) - (remaining_days * wheat_price)
        """
        if not tile.animal or not tile.animal.is_occupied:
            return 0.0

        animal = tile.animal
        spec = ANIMAL_SPECS.get(animal.animal)
        if not spec:
            return 0.0

        remaining_days = max(0, TOTAL_DAYS - state.day)
        first_yield_day = spec.first_yield_day
        yield_interval = spec.yield_interval

        effective_days = max(0, remaining_days - max(0, first_yield_day - (state.day - animal.placed_day)))
        production_count = effective_days // yield_interval

        product_price = state.market.prices.get(spec.product_id, spec.base_product_price)
        wheat_price = state.market.prices.get("WHEAT", 25)

        gross_revenue = production_count * (1 + animal.pending_care_bonus) * product_price
        feed_cost = remaining_days * wheat_price

        return float(max(0.0, gross_revenue - feed_cost))

    @classmethod
    def calculate_animal_roi(cls, animal_type: str, state: WorldState) -> float:
        """
        Calculates expected net ROI ($/tile/day) for purchasing a livestock unit over the remaining season.
        Formula: ROI = (production_count * product_price - buy_cost - structure_cost - feed_cost) / remaining_days
        """
        spec = ANIMAL_SPECS.get(animal_type.upper())
        if not spec:
            return 0.0

        remaining_days = TOTAL_DAYS - state.day
        first_yield_day = spec.first_yield_day

        # Season cutoff: rule out animal if remaining season < setup time
        if remaining_days <= first_yield_day + 1:
            return 0.0

        buy_cost = spec.buy_cost
        structure_cost = 100  # Cost to build coop or pasture
        product_price = state.market.prices.get(spec.product_id, spec.base_product_price)
        wheat_price = state.market.prices.get("WHEAT", 25)

        production_days = remaining_days - first_yield_day
        production_count = production_days // spec.yield_interval

        gross_revenue = production_count * product_price
        total_feed_cost = remaining_days * wheat_price
        total_cost = buy_cost + structure_cost + total_feed_cost

        net_profit = gross_revenue - total_cost
        if net_profit <= 0:
            return 0.0

        return float(net_profit / remaining_days)
