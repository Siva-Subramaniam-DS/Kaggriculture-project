"""
Simulation Package for forward state rollouts and candidate action evaluations.
"""


class FastSimulator:
    """
    Simulator placeholder for local rollout simulation (MCTS / Beam Search / RL).
    """
    def __init__(self):
        pass


class Evaluator:
    """
    Evaluator placeholder for multi-metric scoring function.
    Score = Money + Expected Harvest + Expected Animals + Land Value + Stored Inventory - Maintenance - Opportunity Cost
    """
    def evaluate_state(self, state) -> float:
        return state.me.money
