"""
Multi-Metric State Evaluator for Kaggriculture (Phase 7).
Scoring Function:
Score = Money + Expected Harvest + Livestock Assets + Land Assets + Inventory - Opportunity Cost
"""

from agent.state import WorldState
from agent.constants import CROP_SPECS, ANIMAL_SPECS, LAND_UNLOCK_COSTS


class StateEvaluator:
    """
    State Evaluator implementing full economic valuation across money, crops, livestock, and land.
    """

    def evaluate(self, state: WorldState) -> float:
        me = state.me
        score = me.money

        # 1. Stored Inventory Value at current market prices
        for product, count in me.shed.items():
            price = state.market.prices.get(product, 0)
            score += count * price

        # 2. Worker Inventory Value
        for inv in me.inventories:
            for product, count in inv.items():
                price = state.market.prices.get(product, 0)
                score += count * price

        # 3. Plant Crop Value on the grid
        for tile in state.get_plants():
            if tile.plant:
                crop_type = tile.plant.crop
                base_price = CROP_SPECS.get(crop_type, {}).get("base_price", 25)
                yield_units = max(1, tile.plant.yield_units)
                score += yield_units * base_price * 0.8

        # 4. Livestock Asset Value
        for tile in state.get_animal_structures():
            if tile.animal and tile.animal.is_occupied:
                animal_type = tile.animal.animal
                buy_cost = ANIMAL_SPECS.get(animal_type, {}).get("buy_cost", 300)
                score += buy_cost * 0.9

        # 5. Land Asset Value (unlocked quadrants)
        unlocked_count = len(me.unlocked_quadrants)
        if unlocked_count > 1:
            for i in range(unlocked_count - 1):
                if i < len(LAND_UNLOCK_COSTS):
                    score += LAND_UNLOCK_COSTS[i] * 0.5

        return score
