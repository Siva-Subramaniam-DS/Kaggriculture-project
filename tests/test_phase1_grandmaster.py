"""
Grandmaster Unit Tests for Phase 1 (Foundation Layer).
Verifies ObservationParser, WorldState spatial indexing, dataclass validation, and constants.
"""

import sys
import os

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from agent.constants import CROP_SPECS, ANIMAL_SPECS, MARKET_PARAMS, BOARD_SIZE
from agent.parser import ObservationParser
from agent.world_state import WorldState, TileState, PlantState, AnimalState


def mock_grandmaster_obs():
    """Generates comprehensive mock Kaggle observation dictionary."""
    tiles = [[None for _ in range(BOARD_SIZE)] for _ in range(BOARD_SIZE)]

    # Lock NE, SW, SE quadrants
    for y in range(BOARD_SIZE):
        for x in range(BOARD_SIZE):
            if x >= 5 or y >= 5:
                tiles[y][x] = "LOCKED"

    # Add plant, weed, coop, and pasture to NW quadrant
    tiles[0][0] = {"kind": "PLANT", "crop": "WHEAT", "planted_day": 0, "watered_today": False, "yield_units": 2}
    tiles[0][1] = {"kind": "WEED"}
    tiles[1][0] = {"kind": "PASTURE", "animal": "COW", "placed_day": 1, "fed_today": False, "yield_units": 6}

    return {
        "step": 48,
        "day": 2,
        "hour": 0,
        "player": 0,
        "farms": [
            {
                "money": 2500.0,
                "farmer": [4, 4],
                "hands": [[5, 4]],
                "unlocked_quadrants": ["NW"],
                "hires_today": 1,
                "tiles": tiles,
            },
            {
                "money": 1800.0,
                "farmer": [4, 4],
                "hands": [],
                "unlocked_quadrants": ["NW"],
                "hires_today": 0,
                "tiles": tiles,
            },
        ],
        "private": {
            "shed": {"WHEAT": 10, "FERTILIZER": 2},
            "seeds": {"CARROT": 5, "MELON": 2},
            "inventories": [{"CARROT": 2}, {}],
        },
        "market": {
            "inventory": {"WHEAT": 10000, "CARROT": 9500},
            "prices": {"WHEAT": 25, "CARROT": 38},
        },
        "town": {
            "unlocked_shops": ["BAKERY", "PET_CAFE"],
        },
    }


def test_constants_validation():
    print("Testing Constants integrity...")
    assert CROP_SPECS["WHEAT"].seed_cost == 10
    assert CROP_SPECS["MELON"].base_price == 250
    assert ANIMAL_SPECS["COW"].buy_cost == 400
    assert MARKET_PARAMS["WHEAT"].T == 400
    print("PASS: Constants integrity verified.")


def test_observation_parser_and_spatial_queries():
    print("Testing ObservationParser & Spatial Queries...")
    obs = mock_grandmaster_obs()
    state = ObservationParser.parse(obs)

    assert isinstance(state, WorldState)
    assert state.step == 48
    assert state.day == 2
    assert state.me.money == 2500.0
    assert state.me.farmer_pos == (4, 4)
    assert state.me.seeds.get("CARROT") == 5

    # Test spatial queries
    empty_tiles = state.get_empty_unlocked_tiles()
    assert len(empty_tiles) > 0

    plants = state.get_plants("WHEAT")
    assert len(plants) == 1
    assert plants[0].plant.crop == "WHEAT"

    unwatered = state.get_unwatered_plants()
    assert len(unwatered) == 1

    weeds = state.get_weeds()
    assert len(weeds) == 1
    assert weeds[0].pos == (1, 0)

    structures = state.get_animal_structures()
    assert len(structures) == 1
    assert structures[0].animal.animal == "COW"

    unfed = state.get_unfed_animals()
    assert len(unfed) == 1

    locked = state.get_locked_positions()
    assert len(locked) == 75  # 3 locked quadrants of 25 tiles each

    print("PASS: ObservationParser and Spatial Queries verified.")


if __name__ == "__main__":
    test_constants_validation()
    test_observation_parser_and_spatial_queries()
    print("\nALL PHASE 1 GRANDMASTER UNIT TESTS PASSED SUCCESSFULLY!")
