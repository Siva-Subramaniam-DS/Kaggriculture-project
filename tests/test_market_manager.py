"""
Grandmaster Unit Tests for MarketManager Component.
Verifies Strategy pattern, price curve predictions, moving averages, town demand forecasts, best sell/buy timing, and opportunity scores.
"""

import sys
import os

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from agent.parser import ObservationParser
from agent.market_manager import MarketManager, ParametricMarketPredictor
from tests.test_phase1_grandmaster import mock_grandmaster_obs


def test_parametric_predictor():
    print("Testing ParametricMarketPredictor price curve equations...")
    predictor = ParametricMarketPredictor()

    # Equilibrium inventory (10,000) -> base price
    assert predictor.predict("WHEAT", 10000) == 25
    assert predictor.predict("MELON", 10000) == 250

    # Scarcity (inventory < 10,000) -> price rises
    wheat_scarce = predictor.predict("WHEAT", 8000)
    assert wheat_scarce > 25

    # Glut (inventory > 10,000) -> price drops
    melon_glut = predictor.predict("MELON", 12000)
    assert melon_glut < 250

    print("PASS: ParametricMarketPredictor price curve predictions verified.")


def test_market_manager_moving_averages_and_demand():
    print("Testing MarketManager moving averages & town demand predictions...")
    obs = mock_grandmaster_obs()
    state = ObservationParser.parse(obs)

    market_mgr = MarketManager()
    market_mgr.update_history(state)

    # Moving average test
    ma5 = market_mgr.get_moving_average("WHEAT", window=5)
    assert ma5 == 25.0

    # Town daily consumption test
    consumption = market_mgr.predict_town_daily_consumption(state)
    assert "WHEAT" in consumption
    assert consumption["WHEAT"] > 0.0

    print("PASS: Moving averages and town demand predictions verified.")


def test_market_manager_opportunity_and_timing():
    print("Testing MarketManager opportunity scores & timing functions...")
    obs = mock_grandmaster_obs()
    state = ObservationParser.parse(obs)

    market_mgr = MarketManager()

    # predict_price test
    pred_p = market_mgr.predict_price("CARROT", 9000)
    assert pred_p > 0

    # expected_price test
    exp_p = market_mgr.expected_price("CARROT", state, turns_ahead=24)
    assert exp_p > 0.0

    # best_sell_time & best_buy_time tests
    sell_offset = market_mgr.best_sell_time("CARROT", state)
    assert 0 <= sell_offset <= 24

    buy_offset = market_mgr.best_buy_time("CARROT", state)
    assert 0 <= buy_offset <= 24

    # opportunity_score test
    opp_score = market_mgr.opportunity_score("CARROT", state)
    assert 0.0 <= opp_score <= 1.0

    # future_market_value test
    fmv = market_mgr.future_market_value("CARROT", state)
    assert fmv > 0.0

    print(f"PASS: Opportunity scores and timing functions verified (CARROT Opportunity Score: {opp_score:.2f}).")


if __name__ == "__main__":
    test_parametric_predictor()
    test_market_manager_moving_averages_and_demand()
    test_market_manager_opportunity_and_timing()
    print("\nALL MARKET MANAGER UNIT TESTS PASSED SUCCESSFULLY!")
