"""
Strategy Engine Module for Kaggriculture AI System.
Implements Strategy Design Pattern with concrete strategies for Early Game, Mid Game, Late Game,
Crop Focus, Animal Focus, Expansion Focus, Market Focus, and Hybrid Focus.

Strategy Engine automatically evaluates state metrics (Money, Day, Market, Land, Workers, Animals,
Expected Future Income) to switch strategies dynamically.
"""

from abc import ABC, abstractmethod
from typing import Dict, Any, List, Optional
from .world_state import WorldState


class BaseStrategy(ABC):
    """
    Abstract Base Class for all Strategy Pattern implementations.
    """
    name: str = "BASE"

    @abstractmethod
    def evaluate_priority_modifier(self, task_type: str, state: WorldState) -> float:
        """
        Returns numerical priority multiplier for a task type under this strategy.
        """
        pass

    @abstractmethod
    def get_recommendations(self, state: WorldState) -> Dict[str, Any]:
        """
        Provides macro recommendations for planner decision making.
        """
        pass


class EarlyGameStrategy(BaseStrategy):
    """
    Early Game Strategy (Days 0-5): Fast cash flow generation via Wheat/Carrot, early land expansion.
    """
    name: str = "EARLY_GAME"

    def evaluate_priority_modifier(self, task_type: str, state: WorldState) -> float:
        if "BUY_LAND" in task_type:
            return 2.5
        elif "PLANT_CARROT" in task_type or "PLANT_WHEAT" in task_type:
            return 1.8
        elif "SELL" in task_type:
            return 1.5
        elif "BUY_ANIMAL" in task_type:
            return 0.3  # Defer expensive animals until initial capital built
        return 1.0

    def get_recommendations(self, state: WorldState) -> Dict[str, Any]:
        return {
            "focus": "FAST_CASH_FLOW_AND_EXPANSION",
            "target_crops": ["CARROT", "WHEAT"],
            "target_animals": [],
            "allow_land_buy": True,
            "allow_worker_hire": state.me.money >= 300,
        }


class MidGameStrategy(BaseStrategy):
    """
    Mid Game Strategy (Days 6-20): Cow/Milk livestock machine + Melon/Strawberry high-ROI crop cycles.
    """
    name: str = "MID_GAME"

    def evaluate_priority_modifier(self, task_type: str, state: WorldState) -> float:
        if "BUY_ANIMAL" in task_type or "BUILD_PASTURE" in task_type or "FEED" in task_type:
            return 2.0
        elif "PLANT_MELON" in task_type or "PLANT_STRAWBERRY" in task_type:
            return 1.6
        elif "HIRE_WORKER" in task_type:
            return 1.5
        elif "SELL" in task_type:
            return 1.2
        return 1.0

    def get_recommendations(self, state: WorldState) -> Dict[str, Any]:
        return {
            "focus": "LIVESTOCK_ENGINE_AND_HIGH_ROI_CROPS",
            "target_crops": ["MELON", "STRAWBERRY", "CARROT"],
            "target_animals": ["COW", "SHEEP"],
            "allow_land_buy": len(state.me.unlocked_quadrants) < 2,
            "allow_worker_hire": True,
        }


class LateGameStrategy(BaseStrategy):
    """
    Late Game Strategy (Days 21-30): Capital freeze, total harvest liquidation, liquid bank preservation.
    """
    name: str = "LATE_GAME"

    def evaluate_priority_modifier(self, task_type: str, state: WorldState) -> float:
        if "HARVEST" in task_type:
            return 3.0
        elif "SELL" in task_type:
            return 2.5
        elif "BUY_LAND" in task_type or "BUY_ANIMAL" in task_type or "BUILD" in task_type:
            return 0.0  # Freeze long-term capital investments late game
        elif "PLANT_WHEAT" in task_type or "PLANT_CARROT" in task_type:
            return 1.2 if state.day <= 26 else 0.0  # Only fast crops if enough turns remain
        return 1.0

    def get_recommendations(self, state: WorldState) -> Dict[str, Any]:
        return {
            "focus": "HARVEST_LIQUIDATION_AND_CASH_PRESERVATION",
            "target_crops": ["WHEAT"] if state.day <= 26 else [],
            "target_animals": [],
            "allow_land_buy": False,
            "allow_worker_hire": False,
        }


class CropFocusStrategy(BaseStrategy):
    """Crop Focus Strategy prioritizing maximum crop ROI cycles."""
    name: str = "CROP_FOCUS"

    def evaluate_priority_modifier(self, task_type: str, state: WorldState) -> float:
        return 1.8 if "PLANT" in task_type or "WATER" in task_type or "HARVEST_CROP" in task_type else 0.8

    def get_recommendations(self, state: WorldState) -> Dict[str, Any]:
        return {"focus": "CROP_ROI_MAXIMIZATION", "target_crops": ["MELON", "CARROT", "WHEAT"]}


class AnimalFocusStrategy(BaseStrategy):
    """Animal Focus Strategy prioritizing Cow/Milk pasture engine."""
    name: str = "ANIMAL_FOCUS"

    def evaluate_priority_modifier(self, task_type: str, state: WorldState) -> float:
        return 2.2 if "ANIMAL" in task_type or "FEED" in task_type or "PASTURE" in task_type else 0.7

    def get_recommendations(self, state: WorldState) -> Dict[str, Any]:
        return {"focus": "PASTURE_LIVESTOCK_ENGINE", "target_animals": ["COW"]}


class ExpansionFocusStrategy(BaseStrategy):
    """Expansion Focus Strategy prioritizing unlocking land quadrants."""
    name: str = "EXPANSION_FOCUS"

    def evaluate_priority_modifier(self, task_type: str, state: WorldState) -> float:
        return 3.0 if "BUY_LAND" in task_type else 1.0

    def get_recommendations(self, state: WorldState) -> Dict[str, Any]:
        return {"focus": "LAND_QUADRANT_UNLOCK", "allow_land_buy": True}


class MarketFocusStrategy(BaseStrategy):
    """Market Focus Strategy prioritizing selling during town demand spikes."""
    name: str = "MARKET_FOCUS"

    def evaluate_priority_modifier(self, task_type: str, state: WorldState) -> float:
        return 2.5 if "SELL" in task_type or "BUY" in task_type else 1.0

    def get_recommendations(self, state: WorldState) -> Dict[str, Any]:
        return {"focus": "TOWN_DEMAND_ARBITRAGE"}


class HybridStrategy(BaseStrategy):
    """Hybrid Strategy balancing crops, animals, and market opportunities."""
    name: str = "HYBRID"

    def evaluate_priority_modifier(self, task_type: str, state: WorldState) -> float:
        return 1.2

    def get_recommendations(self, state: WorldState) -> Dict[str, Any]:
        return {"focus": "BALANCED_HYBRID_GROWTH"}


class StrategyEngine:
    """
    Strategy Engine dynamically selecting the optimal active strategy based on state metrics.
    """

    @classmethod
    def select_strategy(cls, state: WorldState) -> BaseStrategy:
        """
        Evaluates state metrics (Money, Day, Market, Land, Workers, Animals, Expected Future Income)
        and automatically switches to the optimal active strategy.
        """
        day = state.day
        money = state.me.money
        unlocked = len(state.me.unlocked_quadrants)
        animals_count = sum(1 for t in state.get_animal_structures() if t.animal and t.animal.is_occupied)

        # 1. Late Game Rule (Days 21-30)
        if day >= 21:
            return LateGameStrategy()

        # 2. Early Game Rule (Days 0-5)
        if day <= 5:
            if unlocked < 2 and money >= 1500:
                return ExpansionFocusStrategy()
            return EarlyGameStrategy()

        # 3. Mid Game Rules (Days 6-20)
        if animals_count >= 2:
            return AnimalFocusStrategy()
        if money >= 2000 and unlocked < 2:
            return ExpansionFocusStrategy()
        if day >= 10:
            return MidGameStrategy()

        return HybridStrategy()

    @classmethod
    def get_strategy_recommendation(cls, state: WorldState) -> Dict[str, Any]:
        """
        Provides strategic macro guidance for planner decision making.
        """
        active_strategy = cls.select_strategy(state)
        recommendations = active_strategy.get_recommendations(state)
        recommendations["active_strategy_name"] = active_strategy.name
        return recommendations


# Legacy backward compatibility alias
StrategicAI = StrategyEngine
