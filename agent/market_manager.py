"""
Market Manager Module for Kaggriculture AI System.
Implements Strategy Pattern for price forecasting, price history tracking, moving averages,
town demand consumption predictions, and trade opportunity detection.

Strategy Architecture:
  - BaseMarketPredictor (ABC): Strategy interface for plug-and-play predictor models.
  - ParametricMarketPredictor: Evaluates non-linear price curve equations.
"""

from abc import ABC, abstractmethod
import math
from typing import Dict, List, Set, Tuple, Optional, Any
from .world_state import WorldState
from .constants import MARKET_PARAMS, TOWN_SHOP_DEMANDS

# Price Curve Parameters
# Equation: price(inv) = base + sign * amp * f(|inv - I0|)
# sign = +1 if inv < I0 (scarcity -> price up)
# sign = -1 if inv > I0 (glut -> price down)


class BaseMarketPredictor(ABC):
    """
    Abstract Strategy Interface for Market Price Predictors.
    Allows plug-and-play replacement by Machine Learning / Neural Predictors in later phases.
    """

    @abstractmethod
    def predict(self, resource: str, current_inventory: int) -> int:
        """Predicts floored market price at given inventory level."""
        pass


class ParametricMarketPredictor(BaseMarketPredictor):
    """
    Parametric Predictor evaluating non-linear price curve shape functions (linear, sq, sqrt, log).
    """

    @classmethod
    def eval_shape_func(cls, func_name: str, x: float) -> float:
        """Evaluates non-linear shape function f(x)."""
        if x <= 0:
            return 0.0
        if func_name == "linear":
            return x
        elif func_name == "sq":
            return x * x
        elif func_name == "sqrt":
            return math.sqrt(x)
        elif func_name in ["log", "log10"]:
            return math.log(1.0 + x)
        return x

    def predict(self, resource: str, current_inventory: int) -> int:
        """
        Calculates exact rounded market price floored at $1 for a given resource and inventory.
        """
        params = MARKET_PARAMS.get(resource.upper())
        if not params:
            return 1

        base = params.base
        i0 = params.I0
        t = params.T

        diff = current_inventory - i0
        if diff == 0:
            return base

        if diff < 0:
            sign = +1
            func_name = params.below_func
            target = params.below_target
        else:
            sign = -1
            func_name = params.above_func
            target = params.above_target

        abs_diff = abs(diff)
        f_t = self.eval_shape_func(func_name, t)
        if f_t == 0:
            return base

        amp = (target * base) / f_t
        f_x = self.eval_shape_func(func_name, abs_diff)

        raw_price = base + sign * amp * f_x
        return max(1, round(raw_price))


class MarketManager:
    """
    Market Manager maintaining price history, moving averages, town consumption forecasts,
    and trade opportunity detection.
    """

    def __init__(self, predictor: Optional[BaseMarketPredictor] = None):
        self.predictor = predictor or ParametricMarketPredictor()
        # Price history: {resource: [price_turn_0, price_turn_1, ...]}
        self.price_history: Dict[str, List[int]] = {
            res: [] for res in ["WHEAT", "CARROT", "TOMATO", "STRAWBERRY", "MELON", "EGG", "MILK", "WOOL", "FERTILIZER"]
        }

    def update_history(self, state: WorldState) -> None:
        """Updates rolling price history with current turn market prices."""
        for res, price in state.market.prices.items():
            if res in self.price_history:
                self.price_history[res].append(price)

    def get_moving_average(self, resource: str, window: int = 5) -> float:
        """Calculates moving average price over the last N turns."""
        history = self.price_history.get(resource.upper(), [])
        if not history:
            return float(MARKET_PARAMS.get(resource.upper(), {}).base if MARKET_PARAMS.get(resource.upper()) else 25)

        recent = history[-window:]
        return sum(recent) / len(recent)

    def predict_price(self, resource: str, future_inventory: int) -> int:
        """Predicts market price for resource at given inventory level."""
        return self.predictor.predict(resource, future_inventory)

    def predict_town_daily_consumption(self, state: WorldState) -> Dict[str, float]:
        """
        Estimates daily market inventory reduction for each product based on active town buildings.
        Town center consumes product every 12 turns (2x after day 10, 4x after day 20).
        Unlocked shops consume product every 4 turns.
        """
        consumption = {
            res: 0.0 for res in ["WHEAT", "CARROT", "TOMATO", "STRAWBERRY", "MELON", "EGG", "MILK", "WOOL"]
        }

        # Town center consumption (2 ticks/day)
        center_mult = 4.0 if state.day >= 20 else (2.0 if state.day >= 10 else 1.0)
        for res in consumption:
            consumption[res] += 2.0 * center_mult

        # Unlocked shops consumption (6 ticks/day)
        for shop in state.town.unlocked_shops:
            demanded = TOWN_SHOP_DEMANDS.get(shop.upper(), set())
            is_single = (len(demanded) == 1)
            mult = 2.0 if is_single else 1.0
            for res in demanded:
                if res in consumption:
                    consumption[res] += 6.0 * mult

        return consumption

    def expected_price(self, resource: str, state: WorldState, turns_ahead: int = 24) -> float:
        """
        Forecasts expected market price N turns into the future accounting for town demand depletion.
        """
        current_inv = state.market.inventory.get(resource.upper(), 10000)
        daily_consumption = self.predict_town_daily_consumption(state)
        rate_per_turn = daily_consumption.get(resource.upper(), 2.0) / 24.0

        projected_inv = max(0, int(current_inv - (rate_per_turn * turns_ahead)))
        return float(self.predict_price(resource, projected_inv))

    def best_sell_time(self, resource: str, state: WorldState) -> int:
        """
        Determines optimal turn index within next 24 turns to sell produce.
        Returns turn offset (0 = sell now, 1..24 = wait N turns).
        """
        current_price = state.market.prices.get(resource.upper(), 1)
        best_turn = 0
        best_price = float(current_price)

        for turns in range(1, 25):
            proj_price = self.expected_price(resource, state, turns_ahead=turns)
            if proj_price > best_price * 1.10:  # Recommend waiting if price expected to rise > 10%
                best_price = proj_price
                best_turn = turns

        return best_turn

    def best_buy_time(self, resource: str, state: WorldState) -> int:
        """
        Determines optimal turn index within next 24 turns to execute buy order.
        """
        current_price = state.market.prices.get(resource.upper(), 1)
        best_turn = 0
        best_price = float(current_price)

        for turns in range(1, 25):
            proj_price = self.expected_price(resource, state, turns_ahead=turns)
            if proj_price < best_price * 0.90:  # Recommend waiting if price expected to fall > 10%
                best_price = proj_price
                best_turn = turns

        return best_turn

    def opportunity_score(self, resource: str, state: WorldState) -> float:
        """
        Calculates normalized trade opportunity score [0.0, 1.0] for selling resource now.
        Score is higher when current price is elevated relative to base price and moving average.
        """
        spec = MARKET_PARAMS.get(resource.upper())
        if not spec:
            return 0.5

        current_price = state.market.prices.get(resource.upper(), spec.base)
        base_price = spec.base
        ma5 = self.get_moving_average(resource, window=5)

        # Ratio relative to base and MA5
        ratio = current_price / max(1.0, float(base_price))
        ma_ratio = current_price / max(1.0, ma5)

        raw_score = (0.6 * ratio) + (0.4 * ma_ratio)
        return min(1.0, max(0.0, raw_score / 2.0))

    def future_market_value(self, resource: str, state: WorldState) -> float:
        """
        Calculates 24-turn expected market unit value for resource.
        """
        return self.expected_price(resource, state, turns_ahead=24)
