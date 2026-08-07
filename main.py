"""
Grandmaster Kaggriculture Agent Entry Point.
Main function loaded by Kaggle competition runner.
"""

from typing import Dict, Any
from agent.planner import GrandmasterPlanner

# Persistent Global Planner Instance across episode turns
_PLANNER_INSTANCE = None


def agent(obs: Dict[str, Any]) -> Dict[str, Any]:
    """
    Main Kaggle entry point function.
    Receives turn observation dictionary and returns Kaggle action dictionary.
    """
    global _PLANNER_INSTANCE
    if _PLANNER_INSTANCE is None:
        _PLANNER_INSTANCE = GrandmasterPlanner()

    try:
        return _PLANNER_INSTANCE.plan_turn(obs)
    except Exception as e:
        # Fallback safe response if unexpected observation error occurs
        return {
            "farmer": ["PASS"],
            "hands": [["PASS"] for _ in range(len(obs.get("farms", [{}])[obs.get("player", 0)].get("hands", [])))],
            "market": [],
        }
