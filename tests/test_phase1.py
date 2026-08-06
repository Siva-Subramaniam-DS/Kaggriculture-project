"""
Unit and Integration Tests for Phase 1 Kaggriculture Agent Architecture.
"""

import sys
import os

# Add workspace root to sys.path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from agent.parser import ObservationParser
from agent.state import WorldState, TileState, PlantState
from agent.planner import SimplePlanner
from agent.actions import AgentOutput, FarmerAction, MarketOrder
from main import agent


def mock_observation():
    """Generates a realistic mock observation dictionary from Kaggle Kaggriculture."""
    tiles = [[None for _ in range(10)] for _ in range(10)]
    
    # Add locked tiles for NE, SW, SE
    for y in range(10):
        for x in range(10):
            if x >= 5 or y >= 5:
                tiles[y][x] = "LOCKED"

    # Add a plant at (0, 0)
    tiles[0][0] = {
        "kind": "PLANT",
        "crop": "WHEAT",
        "planted_day": 0,
        "watered_today": False,
        "consecutive_unwatered": 0,
        "yield_units": 0,
        "max_lifespan_step": -1,
        "fertilized_until_day": -1,
    }

    return {
        "player": 0,
        "day": 0,
        "hour": 0,
        "step": 0,
        "farms": [
            {
                "money": 3000.0,
                "tiles": tiles,
                "farmer": [4, 4],
                "hands": [],
                "unlocked_quadrants": ["NW"],
                "hires_today": 0,
            },
            {
                "money": 3000.0,
                "tiles": tiles,
                "farmer": [4, 4],
                "hands": [],
                "unlocked_quadrants": ["NW"],
                "hires_today": 0,
            },
        ],
        "market": {
            "inventory": {"WHEAT": 10000, "CARROT": 10000},
            "prices": {"WHEAT": 25, "CARROT": 35},
        },
        "town": {
            "unlocked_shops": [],
        },
        "private": {
            "shed": {"WHEAT": 2},
            "seeds": {"WHEAT": 1},
            "inventories": [{}],
        },
    }


def test_parser():
    print("Testing ObservationParser...")
    obs = mock_observation()
    world_state = ObservationParser.parse(obs)

    assert isinstance(world_state, WorldState)
    assert world_state.player_id == 0
    assert world_state.day == 0
    assert world_state.me.money == 3000.0
    assert world_state.me.shed["WHEAT"] == 2
    assert world_state.me.seeds["WHEAT"] == 1

    # Check tile parsing
    tile_0_0 = world_state.get_tile(0, 0)
    assert tile_0_0.plant is not None
    assert tile_0_0.plant.crop == "WHEAT"
    assert tile_0_0.plant.watered_today is False

    # Check locked tile
    tile_5_5 = world_state.get_tile(5, 5)
    assert tile_5_5.is_locked is True

    print("PASS: ObservationParser test passed.")


def test_planner():
    print("Testing SimplePlanner...")
    obs = mock_observation()
    world_state = ObservationParser.parse(obs)
    planner = SimplePlanner()

    output = planner.plan(world_state)
    assert isinstance(output, AgentOutput)
    
    # Check market orders (should sell 2 wheat sitting in shed)
    raw_orders = [m.to_raw() for m in output.market_orders]
    assert ["SELL", "WHEAT", 2] in raw_orders

    print("PASS: SimplePlanner test passed.")


def test_main_agent_entrypoint():
    print("Testing main.py agent entrypoint...")
    obs = mock_observation()
    action_dict = agent(obs)

    assert "farmer" in action_dict
    assert "hands" in action_dict
    assert "market" in action_dict
    assert isinstance(action_dict["farmer"], list)
    assert isinstance(action_dict["market"], list)

    print("PASS: Main agent entrypoint test passed.")


if __name__ == "__main__":
    test_parser()
    test_planner()
    test_main_agent_entrypoint()
    print("\nALL PHASE 1 UNIT TESTS PASSED SUCCESSFULLY!")
