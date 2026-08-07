"""
Grandmaster Unit Tests for EconomyEngine Component.
Verifies InvestmentScore dataclass, payback period calculations, opportunity costs, and capital allocation decision functions.
"""

import sys
import os

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from agent.parser import ObservationParser
from agent.economy import EconomyEngine, InvestmentScore
from tests.test_phase1_grandmaster import mock_grandmaster_obs


def test_investment_score_dataclass():
    print("Testing InvestmentScore dataclass & serialization...")
    inv = InvestmentScore(
        investment_id="INV_001",
        investment_type="BUY_LAND",
        current_cost=1000.0,
        expected_return=3500.0,
        payback_period=4.0,
        opportunity_cost=150.0,
        future_profit=2350.0,
        score=1.175,
    )

    assert inv.investment_id == "INV_001"
    assert inv.current_cost == 1000.0
    assert inv.payback_period == 4.0
    assert inv.score == 1.175

    serialized = inv.to_dict()
    assert serialized["investment_type"] == "BUY_LAND"
    print("PASS: InvestmentScore dataclass verified.")


def test_capital_decision_functions():
    print("Testing EconomyEngine capital decision functions...")
    obs = mock_grandmaster_obs()
    state = ObservationParser.parse(obs)

    # should_buy_land test (money == $2500, day == 2, unlocked == 1 -> True)
    assert EconomyEngine.should_buy_land(state) is True

    # should_hire_workers test (hires_today == 1 on 1 quadrant -> False)
    assert EconomyEngine.should_hire_workers(state) is False

    # should_invest test
    assert EconomyEngine.should_invest(state) is True

    # should_save test
    assert EconomyEngine.should_save(state) is False

    print("PASS: Capital decision functions verified.")


def test_investment_evaluation_and_ranking():
    print("Testing EconomyEngine investment evaluation & ranking...")
    obs = mock_grandmaster_obs()
    state = ObservationParser.parse(obs)

    investments = EconomyEngine.evaluate_all_investments(state)
    assert len(investments) > 0

    # Check sorting descending by score
    for i in range(len(investments) - 1):
        assert investments[i].score >= investments[i + 1].score

    print(f"PASS: Investment evaluation and ranking verified. Top Investment: {investments[0].investment_type} (Score: {investments[0].score:.2f}).")


if __name__ == "__main__":
    test_investment_score_dataclass()
    test_capital_decision_functions()
    test_investment_evaluation_and_ranking()
    print("\nALL ECONOMY ENGINE UNIT TESTS PASSED SUCCESSFULLY!")
