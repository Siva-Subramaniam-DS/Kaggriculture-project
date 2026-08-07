"""
Unit and Integration Tests for Master Engine (Phases 4-7).
Verifies AnimalManager, MarketPredictor, DemandPredictor, ExpansionAI, and MasterPlanner.
"""

import sys
import os

# Ensure workspace root and site-packages are in sys.path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
sys.path.append(r"C:\Users\Sivap\AppData\Roaming\Python\Python311\site-packages")

from agent.animals import AnimalManager
from models.market_predictor import MarketPredictor
from models.demand_predictor import DemandPredictor
from agent.expansion import ExpansionAI
from agent.planner import MasterPlanner
from agent.parser import ObservationParser
from tests.test_phase1 import mock_observation


def test_market_predictor():
    print("Testing MarketPredictor price curves...")
    wheat_price = MarketPredictor.calculate_price("WHEAT", 10000)
    assert wheat_price == 25

    # Scarcity test: lower inventory -> price goes up
    wheat_scarce = MarketPredictor.calculate_price("WHEAT", 9000)
    assert wheat_scarce > 25

    print("PASS: MarketPredictor test passed.")


def test_demand_predictor():
    print("Testing DemandPredictor town consumption...")
    consumption = DemandPredictor.calculate_daily_consumption(["BAKERY"], day=12)
    assert "WHEAT" in consumption
    assert consumption["WHEAT"] > 0

    print("PASS: DemandPredictor test passed.")


def test_animal_manager():
    print("Testing AnimalManager...")
    obs = mock_observation()
    world_state = ObservationParser.parse(obs)

    best_animal = AnimalManager.select_best_animal_to_buy(world_state)
    assert best_animal in [None, "GOOSE", "COW", "SHEEP"]

    print("PASS: AnimalManager test passed.")


def test_master_planner():
    print("Testing MasterPlanner execution...")
    obs = mock_observation()
    world_state = ObservationParser.parse(obs)
    planner = MasterPlanner()

    output = planner.plan(world_state)
    action_dict = output.to_dict()

    assert "farmer" in action_dict
    assert "hands" in action_dict
    assert "market" in action_dict
    assert isinstance(action_dict["market"], list)

    print("PASS: MasterPlanner test passed.")


if __name__ == "__main__":
    test_market_predictor()
    test_demand_predictor()
    test_animal_manager()
    test_master_planner()
    print("\nALL PHASES 4-7 UNIT TESTS PASSED SUCCESSFULLY!")
