"""
Grandmaster Unit Tests for AnimalManager Component.
Verifies feeding urgency, care bonus tracking, product harvesting, fertilizer collection, and livestock ROI calculations.
"""

import sys
import os

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from agent.parser import ObservationParser
from agent.animal_manager import AnimalManager
from agent.world_state import TileState, AnimalState
from tests.test_phase1_grandmaster import mock_grandmaster_obs


def test_animal_feeding_and_care_decisions():
    print("Testing AnimalManager feed & care decision functions...")
    obs = mock_grandmaster_obs()
    state = ObservationParser.parse(obs)

    # Pasture with Cow on (1,0)
    tile_cow = state.get_tile(0, 1)  # y=0, x=1 in grid -> pos (0,1) in mock data

    # should_feed test
    assert AnimalManager.should_feed(tile_cow, state) is True

    # should_care test
    assert AnimalManager.should_care(tile_cow, state) is True

    # get_pending_care_bonus test
    bonus = AnimalManager.get_pending_care_bonus(tile_cow)
    assert bonus == 0

    print("PASS: Feed and care decision functions verified.")


def test_animal_harvest_and_fertilizer_collection():
    print("Testing AnimalManager harvest & fertilizer collection functions...")
    obs = mock_grandmaster_obs()
    state = ObservationParser.parse(obs)

    tile_cow = state.get_tile(0, 1)

    # should_harvest test (yield_units == 6 Milk on Cow -> should harvest)
    assert AnimalManager.should_harvest(tile_cow, state) is True

    # expected_profit test (yield_units 6 * Milk price $160 = $960)
    profit = AnimalManager.expected_profit(tile_cow, state)
    assert profit == 960.0

    # should_collect_fertilizer test
    assert AnimalManager.should_collect_fertilizer(tile_cow, state) is False

    print("PASS: Harvest and fertilizer collection functions verified.")


def test_animal_roi_calculations():
    print("Testing AnimalManager ROI calculations...")
    obs = mock_grandmaster_obs()
    state = ObservationParser.parse(obs)

    # Test ROI calculation for Cow
    cow_roi = AnimalManager.calculate_animal_roi("COW", state)
    assert cow_roi > 0.0

    print(f"PASS: Animal ROI calculation verified (Cow ROI: ${cow_roi:.2f}/tile/day).")


if __name__ == "__main__":
    test_animal_feeding_and_care_decisions()
    test_animal_harvest_and_fertilizer_collection()
    test_animal_roi_calculations()
    print("\nALL ANIMAL MANAGER UNIT TESTS PASSED SUCCESSFULLY!")
