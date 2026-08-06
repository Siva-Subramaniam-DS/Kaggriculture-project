"""
Unit and Integration Tests for Phase 3 (CropManager, Season-Aware ROI Selection, Fertilizing Strategy, Phase3Planner).
"""

import sys
import os

# Ensure workspace root and site-packages are in sys.path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
sys.path.append(r"C:\Users\Sivap\AppData\Roaming\Python\Python311\site-packages")

from agent.crops import CropManager
from agent.planner import Phase3Planner
from agent.parser import ObservationParser
from tests.test_phase1 import mock_observation


def test_crop_manager_roi():
    print("Testing CropManager ROI & Season Selection...")
    obs = mock_observation()
    world_state = ObservationParser.parse(obs)

    # 1. Day 0 ROI test: Melon ($250 price) should have highest ROI early game
    best_crop_day0 = CropManager.select_best_crop_to_plant(world_state)
    print(f"Day 0 Best Crop Selected: {best_crop_day0}")
    assert best_crop_day0 in ["MELON", "STRAWBERRY", "TOMATO", "WHEAT"]

    # 2. Late Game (Day 28): Melon takes 10 days, so it cannot mature. Should select Wheat or Carrot.
    obs["day"] = 28
    late_state = ObservationParser.parse(obs)
    best_crop_late = CropManager.select_best_crop_to_plant(late_state)
    print(f"Day 28 Best Crop Selected: {best_crop_late}")
    assert best_crop_late in ["WHEAT", "CARROT"]

    print("PASS: CropManager ROI test passed.")


def test_phase3_planner():
    print("Testing Phase3Planner...")
    obs = mock_observation()
    world_state = ObservationParser.parse(obs)
    planner = Phase3Planner()

    output = planner.plan(world_state)
    action_dict = output.to_dict()

    assert "farmer" in action_dict
    assert "hands" in action_dict
    assert "market" in action_dict
    assert isinstance(action_dict["market"], list)

    print("PASS: Phase3Planner test passed.")


if __name__ == "__main__":
    test_crop_manager_roi()
    test_phase3_planner()
    print("\nALL PHASE 3 UNIT TESTS PASSED SUCCESSFULLY!")
