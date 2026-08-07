"""
Market Price Predictor Model for Kaggriculture (Phase 5).
Calculates dynamic price curves, post-sale price impact, and market inventory depletion.
"""

import math
from typing import Dict, Any, Tuple


class MarketPredictor:
    """
    Market Predictor calculating dynamic price curves per resource based on inventory levels.
    Equation: price(inv) = base + sign * amp * f(|inv - I0|)
    """

    # Price function parameters per resource from competition spec
    RESOURCE_PARAMS: Dict[str, Dict[str, Any]] = {
        "WHEAT": {"base": 25, "I0": 10000, "T": 400, "below_func": "sqrt", "below_target": 0.80, "above_func": "log", "above_target": 0.20},
        "CARROT": {"base": 35, "I0": 10000, "T": 450, "below_func": "log", "below_target": 0.20, "above_func": "sqrt", "above_target": 0.70},
        "TOMATO": {"base": 60, "I0": 10000, "T": 200, "below_func": "linear", "below_target": 0.40, "above_func": "sqrt", "above_target": 0.60},
        "STRAWBERRY": {"base": 120, "I0": 10000, "T": 100, "below_func": "sqrt", "below_target": 0.70, "above_func": "linear", "above_target": 1.60},
        "MELON": {"base": 250, "I0": 10000, "T": 300, "below_func": "log", "below_target": 0.20, "above_func": "sq", "above_target": 3.60},
        "EGG": {"base": 50, "I0": 10000, "T": 332, "below_func": "linear", "below_target": 0.40, "above_func": "log", "above_target": 0.20},
        "MILK": {"base": 160, "I0": 10000, "T": 122, "below_func": "sqrt", "below_target": 0.60, "above_func": "linear", "above_target": 1.60},
        "WOOL": {"base": 200, "I0": 10000, "T": 105, "below_func": "log", "below_target": 0.20, "above_func": "sq", "above_target": 3.20},
        "FERTILIZER": {"base": 100, "I0": 10000, "T": 200, "below_func": "linear", "below_target": 0.40, "above_func": "linear", "above_target": 0.40},
    }

    @classmethod
    def eval_shape_func(cls, func_name: str, x: float) -> float:
        """Evaluates mathematical shape function f(x)."""
        if x <= 0:
            return 0.0
        if func_name == "linear":
            return x
        elif func_name == "sq":
            return x * x
        elif func_name == "sqrt":
            return math.sqrt(x)
        elif func_name == "log" or func_name == "log10":
            return math.log(1.0 + x)
        return x

    @classmethod
    def calculate_price(cls, resource: str, current_inv: int) -> int:
        """
        Calculates exact rounded market price floored at $1 for a given resource and inventory.
        """
        params = cls.RESOURCE_PARAMS.get(resource.upper())
        if not params:
            return 1

        base = params["base"]
        i0 = params["I0"]
        t = params["T"]

        diff = current_inv - i0
        if diff == 0:
            return base

        if diff < 0:
            # Scarcity -> price rises
            sign = +1
            func_name = params["below_func"]
            target = params["below_target"]
        else:
            # Glut -> price falls
            sign = -1
            func_name = params["above_func"]
            target = params["above_target"]

        abs_diff = abs(diff)
        f_t = cls.eval_shape_func(func_name, t)
        if f_t == 0:
            return base

        amp = (target * base) / f_t
        f_x = cls.eval_shape_func(func_name, abs_diff)

        raw_price = base + sign * amp * f_x
        return max(1, round(raw_price))
