"""
Economy Module for Kaggriculture AI System.
Implements capital allocation evaluation, payback period calculations, opportunity cost modeling,
and decision functions for land, workers, livestock structures, fertilizer, investments, and savings.

Calculations:
  - Payback Period (days) = current_cost / daily_net_return
  - Opportunity Cost = current_cost * (risk_free_return_rate + (days_remaining / total_days))
  - Future Profit = expected_return - current_cost - opportunity_cost
  - Investment Score = (future_profit / current_cost) * (1.0 / (1.0 + payback_period))
"""

from dataclasses import dataclass
from typing import List, Dict, Any, Optional
from .world_state import WorldState
from .constants import LAND_UNLOCK_COSTS, TOTAL_DAYS


@dataclass
class InvestmentScore:
    """
    Represents an evaluated capital investment opportunity.
    """
    investment_id: str
    investment_type: str  # E.g., 'BUY_LAND', 'HIRE_WORKER', 'BUILD_COOP', 'BUILD_PASTURE', 'BUY_FERTILIZER', 'INVEST_CROP', 'SAVE_CASH'
    current_cost: float
    expected_return: float
    payback_period: float  # Days/turns required to break even
    opportunity_cost: float
    future_profit: float
    score: float

    def __lt__(self, other: "InvestmentScore") -> bool:
        """InvestmentScore objects are sorted descending by score."""
        return self.score > other.score

    def to_dict(self) -> Dict[str, Any]:
        """Serializes InvestmentScore to dictionary format."""
        return {
            "investment_id": self.investment_id,
            "investment_type": self.investment_type,
            "current_cost": self.current_cost,
            "expected_return": self.expected_return,
            "payback_period": self.payback_period,
            "opportunity_cost": self.opportunity_cost,
            "future_profit": self.future_profit,
            "score": self.score,
        }


class EconomyEngine:
    """
    Economy Engine evaluating capital allocation decisions and ranking investment opportunities.
    """

    @classmethod
    def evaluate_all_investments(cls, state: WorldState) -> List[InvestmentScore]:
        """
        Evaluates and ranks all candidate capital investments given current WorldState.
        """
        investments: List[InvestmentScore] = []
        me = state.me
        remaining_days = max(1, TOTAL_DAYS - state.day)

        # 1. Evaluate Buy Land Investment
        unlocked_count = len(me.unlocked_quadrants)
        if unlocked_count < 2 and state.day <= 15:
            land_cost = float(LAND_UNLOCK_COSTS[unlocked_count - 1])
            expected_return = 3500.0  # Projected revenue from 25 extra tiles
            payback_days = land_cost / 250.0
            opp_cost = land_cost * 0.15
            future_profit = max(0.0, expected_return - land_cost - opp_cost)
            score = (future_profit / land_cost) * (1.0 / (1.0 + payback_days))

            investments.append(
                InvestmentScore(
                    investment_id=f"INV_LAND_{state.step}",
                    investment_type="BUY_LAND",
                    current_cost=land_cost,
                    expected_return=expected_return,
                    payback_period=payback_days,
                    opportunity_cost=opp_cost,
                    future_profit=future_profit,
                    score=score,
                )
            )

        # 2. Evaluate Hire Worker Investment
        fib_cost = [1, 1, 2, 3, 5, 8]
        hire_cost = float(fib_cost[min(me.hires_today, len(fib_cost) - 1)])
        worker_return = 450.0
        payback_turns = 1.0  # Hired for 1 day
        opp_cost = hire_cost * 0.05
        future_profit = max(0.0, worker_return - hire_cost - opp_cost)
        worker_score = (future_profit / max(1.0, hire_cost)) * 1.5

        if state.day <= 28:
            investments.append(
                InvestmentScore(
                    investment_id=f"INV_HIRE_{state.step}",
                    investment_type="HIRE_WORKER",
                    current_cost=hire_cost,
                    expected_return=worker_return,
                    payback_period=payback_turns,
                    opportunity_cost=opp_cost,
                    future_profit=future_profit,
                    score=worker_score,
                )
            )

        # 3. Evaluate Build Pasture Investment
        cows_in_shed = me.shed.get("COW", 0)
        if cows_in_shed > 0 and state.day <= 20:
            pasture_cost = 100.0
            cow_return = float((remaining_days // 2) * 160)
            payback_days = pasture_cost / 80.0
            opp_cost = pasture_cost * 0.1
            future_profit = max(0.0, cow_return - pasture_cost - opp_cost)
            score = (future_profit / pasture_cost) * (1.0 / (1.0 + payback_days))

            investments.append(
                InvestmentScore(
                    investment_id=f"INV_PASTURE_{state.step}",
                    investment_type="BUILD_PASTURE",
                    current_cost=pasture_cost,
                    expected_return=cow_return,
                    payback_period=payback_days,
                    opportunity_cost=opp_cost,
                    future_profit=future_profit,
                    score=score,
                )
            )

        # 4. Evaluate Save Cash Investment (Late Game Preservation)
        save_score = 2.0 if state.day >= 20 else 0.1
        investments.append(
            InvestmentScore(
                investment_id=f"INV_SAVE_{state.step}",
                investment_type="SAVE_CASH",
                current_cost=0.0,
                expected_return=me.money,
                payback_period=0.0,
                opportunity_cost=0.0,
                future_profit=me.money,
                score=save_score,
            )
        )

        investments.sort(key=lambda x: x.score, reverse=True)
        return investments

    @classmethod
    def get_target_hires(cls, state: WorldState) -> int:
        """Calculates optimal number of hired hands for today based on farm size and workload."""
        if state.day >= 29:
            return 0
        unlocked = len(state.me.unlocked_quadrants)
        if unlocked == 1:
            return 4
        elif unlocked == 2:
            return 6
        else:
            return 8

    @classmethod
    def should_buy_land(cls, state: WorldState) -> bool:
        """Determines whether buying land quadrant is ROI positive."""
        unlocked = len(state.me.unlocked_quadrants)
        if state.day >= 22 or unlocked >= 3:
            return False
        
        planted_tiles = len(state.get_plants())
        min_plants = 15 if unlocked == 1 else 35
        if planted_tiles < min_plants:
            return False

        cost = 1000.0 if unlocked == 1 else 2000.0
        return state.me.money >= (cost + 800.0)

    @classmethod
    def should_hire_workers(cls, state: WorldState) -> bool:
        """Determines whether hiring farm hands today is ROI positive."""
        if state.day >= 29:
            return False
        target = cls.get_target_hires(state)
        return state.me.hires_today < target and state.me.money >= 50.0

    @classmethod
    def should_build_coop(cls, state: WorldState) -> bool:
        """Determines whether building a Coop structure is ROI positive."""
        return state.me.shed.get("GOOSE", 0) > 0 and state.day <= 20

    @classmethod
    def should_build_pasture(cls, state: WorldState) -> bool:
        """Determines whether building a Pasture structure is ROI positive."""
        cows_held = state.me.shed.get("COW", 0) + state.me.shed.get("SHEEP", 0)
        return cows_held > 0 and state.day <= 20

    @classmethod
    def should_buy_fertilizer(cls, state: WorldState) -> bool:
        """Determines whether purchasing fertilizer is ROI positive."""
        return state.me.money >= 300.0 and len(state.get_plants()) >= 3 and state.day <= 22

    @classmethod
    def should_invest(cls, state: WorldState) -> bool:
        """Determines whether the agent should be in active investment focus."""
        return state.day < 20 and state.me.money >= 500.0

    @classmethod
    def should_save(cls, state: WorldState) -> bool:
        """Determines whether the agent should freeze investments and preserve liquid bank cash."""
        return state.day >= 20 or state.me.money < 300.0
