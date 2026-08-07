"""
Market AI Module for Kaggriculture (Phase 5).
Optimizes selling timing, batch sizes, price spike exploitation, and price crash avoidance.
"""

from typing import Dict, List, Tuple
from models.market_predictor import MarketPredictor
from models.demand_predictor import DemandPredictor
from .state import WorldState
from .actions import MarketOrder


class MarketAI:
    """
    Market AI analyzing market inventory, dynamic price curves, and town demand.
    """

    @classmethod
    def generate_optimal_sell_orders(cls, state: WorldState) -> List[MarketOrder]:
        """
        Generates optimized sell orders avoiding price crashes and taking advantage of price spikes.
        """
        orders: List[MarketOrder] = []
        me = state.me

        # Aggregate total produce in shed and farmer inventories
        inventory_counts: Dict[str, int] = dict(me.shed)
        for inv in me.inventories:
            for item, qty in inv.items():
                inventory_counts[item] = inventory_counts.get(item, 0) + qty

        for product, quantity in inventory_counts.items():
            if quantity <= 0:
                continue

            current_price = state.market.prices.get(product, 1)

            # Premium goods (Melon, Wool, Milk, Strawberry): batch sales if price > $20
            if product in ["MELON", "WOOL", "MILK", "STRAWBERRY"]:
                if current_price > 20:
                    orders.append(MarketOrder.sell(product, min(quantity, 4)))
                else:
                    # Hold until town demand recovers price if inventory < shed capacity
                    if sum(me.shed.values()) > 80:
                        orders.append(MarketOrder.sell(product, 1))

            # Staple goods (Wheat, Carrot, Egg, Tomato, Fertilizer): sell immediately
            else:
                orders.append(MarketOrder.sell(product, quantity))

        return orders
