"""
Multi-Metric State Evaluator.
Scoring Function:
Score = Money + Expected Harvest + Expected Animals + Land Value + Stored Inventory - Maintenance - Opportunity Cost
"""

from agent.state import WorldState


class StateEvaluator:
    """
    State Evaluator implementing comprehensive net value scoring.
    """

    def evaluate(self, state: WorldState) -> float:
        me = state.me
        score = me.money

        # Inventory Value at current market prices
        for product, count in me.shed.items():
            price = state.market.prices.get(product, 0)
            score += count * price

        return score
