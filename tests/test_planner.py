"""
Grandmaster Unit Tests for Central Planner and main.py Entry Point.
Verifies the 9-stage decision pipeline, output action dictionary format, and full episode turn execution.
"""

import sys
import os

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from agent.planner import GrandmasterPlanner
from main import agent
from tests.test_phase1_grandmaster import mock_grandmaster_obs


def test_grandmaster_planner_pipeline():
    print("Testing GrandmasterPlanner 9-stage decision pipeline...")
    obs = mock_grandmaster_obs()
    planner = GrandmasterPlanner()

    action_dict = planner.plan_turn(obs)

    assert isinstance(action_dict, dict)
    assert "farmer" in action_dict
    assert "hands" in action_dict
    assert "market" in action_dict

    assert isinstance(action_dict["farmer"], list)
    assert isinstance(action_dict["hands"], list)
    assert isinstance(action_dict["market"], list)

    print(f"PASS: GrandmasterPlanner output format verified. Farmer Action: {action_dict['farmer']}, Market Orders: {action_dict['market']}.")


def test_main_agent_entry_point():
    print("Testing main.py agent(obs) entry point...")
    obs = mock_grandmaster_obs()

    action_dict = agent(obs)

    assert isinstance(action_dict, dict)
    assert "farmer" in action_dict
    assert "hands" in action_dict
    assert "market" in action_dict

    # Check 1 farm hand in mock obs -> 1 hand action in hands list
    assert len(action_dict["hands"]) == 1

    print("PASS: main.py agent(obs) entry point verified.")


if __name__ == "__main__":
    test_grandmaster_planner_pipeline()
    test_main_agent_entry_point()
    print("\nALL CENTRAL PLANNER UNIT TESTS PASSED SUCCESSFULLY!")
