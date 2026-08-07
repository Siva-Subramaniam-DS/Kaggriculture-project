"""
Grandmaster Unit Tests for StrategyEngine Component.
Verifies Strategy Design Pattern, dynamic strategy switching across Day/Money/Animal metrics, and recommendation generation.
"""

import sys
import os

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from agent.parser import ObservationParser
from agent.strategy import (
    StrategyEngine,
    EarlyGameStrategy,
    MidGameStrategy,
    LateGameStrategy,
    ExpansionFocusStrategy,
    AnimalFocusStrategy,
)
from tests.test_phase1_grandmaster import mock_grandmaster_obs


def test_strategy_selection_early_game():
    print("Testing StrategyEngine early game strategy selection...")
    obs = mock_grandmaster_obs()
    obs["day"] = 2  # Day 2
    state = ObservationParser.parse(obs)

    strategy = StrategyEngine.select_strategy(state)
    assert isinstance(strategy, (EarlyGameStrategy, ExpansionFocusStrategy))

    modifier = strategy.evaluate_priority_modifier("BUY_LAND", state)
    assert modifier > 1.0
    print(f"PASS: Early game strategy verified ({strategy.name}).")


def test_strategy_selection_mid_game():
    print("Testing StrategyEngine mid game strategy selection...")
    obs = mock_grandmaster_obs()
    obs["day"] = 12  # Day 12
    state = ObservationParser.parse(obs)

    strategy = StrategyEngine.select_strategy(state)
    assert isinstance(strategy, (MidGameStrategy, ExpansionFocusStrategy, AnimalFocusStrategy))
    print(f"PASS: Mid game strategy verified ({strategy.name}).")


def test_strategy_selection_late_game():
    print("Testing StrategyEngine late game strategy selection & capital freeze...")
    obs = mock_grandmaster_obs()
    obs["day"] = 25  # Day 25
    state = ObservationParser.parse(obs)

    strategy = StrategyEngine.select_strategy(state)
    assert isinstance(strategy, LateGameStrategy)

    # Check investment freeze modifier
    land_mod = strategy.evaluate_priority_modifier("BUY_LAND", state)
    assert land_mod == 0.0

    harvest_mod = strategy.evaluate_priority_modifier("HARVEST_CROP", state)
    assert harvest_mod >= 3.0

    print(f"PASS: Late game strategy verified ({strategy.name}). Capital freeze active.")


def test_strategy_recommendation_query():
    print("Testing Planner strategy recommendation query...")
    obs = mock_grandmaster_obs()
    state = ObservationParser.parse(obs)

    rec = StrategyEngine.get_strategy_recommendation(state)
    assert "active_strategy_name" in rec
    assert "focus" in rec
    print(f"PASS: Planner strategy recommendation query verified. Focus: {rec['focus']}.")


if __name__ == "__main__":
    test_strategy_selection_early_game()
    test_strategy_selection_mid_game()
    test_strategy_selection_late_game()
    test_strategy_recommendation_query()
    print("\nALL STRATEGY ENGINE UNIT TESTS PASSED SUCCESSFULLY!")
