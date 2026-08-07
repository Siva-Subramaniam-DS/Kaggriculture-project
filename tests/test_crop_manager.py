"""
Grandmaster Unit Tests for CropManager Component.
Verifies plant age tracking, growth stages, peak harvest decisions, fertilizing ROI, and lifespan calculations.
"""

import sys
import os

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from agent.parser import ObservationParser
from agent.crop_manager import CropManager
from agent.world_state import TileState, PlantState
from tests.test_phase1_grandmaster import mock_grandmaster_obs


def test_growth_stages_and_lifespan():
    print("Testing CropManager growth stage analysis & lifespan countdown...")
    obs = mock_grandmaster_obs()
    state = ObservationParser.parse(obs)

    # Wheat planted on day 0, state.day == 2 -> crop_age == 2 (first_yield_day == 2, max_yield_day == 4)
    tile_wheat = state.get_tile(0, 0)
    stage = CropManager.get_growth_stage(tile_wheat, state)
    assert stage == "GROWING"

    lifespan = CropManager.get_remaining_lifespan(tile_wheat, state)
    assert lifespan == 3  # (max_yield_day 4 + 1) - crop_age 2 = 3 days remaining

    # Test weed tile stage
    tile_weed = state.get_tile(1, 0)
    stage_weed = CropManager.get_growth_stage(tile_weed, state)
    assert stage_weed == "WEED"

    print("PASS: Growth stage analysis and lifespan countdown verified.")


def test_crop_action_decisions():
    print("Testing CropManager action decision functions...")
    obs = mock_grandmaster_obs()
    state = ObservationParser.parse(obs)

    tile_wheat = state.get_tile(0, 0)

    # should_water test
    assert CropManager.should_water(tile_wheat, state) is True

    # should_harvest test (yield_units == 2 on day 2 < max_yield_day 4 -> should wait for peak yield)
    assert CropManager.should_harvest(tile_wheat, state) is False

    # should_remove test
    tile_weed = state.get_tile(1, 0)
    assert CropManager.should_remove(tile_weed, state) is True

    print("PASS: Crop action decision functions verified.")


def test_crop_profit_and_roi_calculations():
    print("Testing CropManager profit & ROI calculations...")
    obs = mock_grandmaster_obs()
    state = ObservationParser.parse(obs)

    tile_wheat = state.get_tile(0, 0)

    # expected_profit test (yield_units == 2 * price $25 = $50)
    profit = CropManager.expected_profit(tile_wheat, state)
    assert profit == 50.0

    # expected_future_profit test (max_yield 4 * price $25 = $100)
    future_profit = CropManager.expected_future_profit(tile_wheat, state)
    assert future_profit == 100.0

    # calculate_crop_roi test for Melon
    melon_roi = CropManager.calculate_crop_roi("MELON", state)
    assert melon_roi > 0.0

    print(f"PASS: Profit and ROI calculations verified (Melon ROI: ${melon_roi:.2f}/tile/day).")


if __name__ == "__main__":
    test_growth_stages_and_lifespan()
    test_crop_action_decisions()
    test_crop_profit_and_roi_calculations()
    print("\nALL CROP MANAGER UNIT TESTS PASSED SUCCESSFULLY!")
