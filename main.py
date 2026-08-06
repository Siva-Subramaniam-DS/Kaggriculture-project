"""
Main Entry Point for Kaggle Kaggriculture Competition Agent.
"""

import json
import time
from typing import Dict, Any
from agent.parser import ObservationParser
from agent.planner import Phase2Planner
from utils.logger import AgentLogger

# #region agent log
_DEBUG_LOG_PATH = "debug-576fff.log"
def _dbg_log(location, message, data=None, hypothesis_id=""):
    try:
        with open(_DEBUG_LOG_PATH, "a", encoding="utf-8") as f:
            f.write(json.dumps({"sessionId": "576fff", "location": location, "message": message, "data": data or {}, "hypothesisId": hypothesis_id, "timestamp": int(time.time() * 1000)}) + "\n")
    except Exception:
        pass
# #endregion

# Global persistent instances across turns
_parser = ObservationParser()
_planner = Phase2Planner()


def agent(obs: Dict[str, Any], config: Any = None) -> Dict[str, Any]:
    """
    Kaggle Kaggriculture Agent Entry Point.
    Pipeline: Raw Observation -> ObservationParser -> WorldState -> Planner -> Formatted Action Dict
    """
    try:
        # 1. Parse Observation into typed WorldState
        world_state = _parser.parse(obs)

        # 2. Generate Action Plan via Decision Planner
        output = _planner.plan(world_state)

        # 3. Format into Kaggle action dictionary
        action_dict = output.to_dict()

        # #region agent log
        if world_state.step % 24 == 0:
            _dbg_log("main.py:agent", "turn_summary", {
                "step": world_state.step, "day": world_state.day, "money": world_state.me.money,
                "farmer_pos": list(world_state.me.farmer_pos), "hands_count": len(world_state.me.hands_pos),
                "farmer_action": action_dict["farmer"], "market": action_dict["market"],
                "harvestable": len(world_state.get_harvestable_plants()),
                "unwatered": len(world_state.get_unwatered_plants()),
                "empty_tiles": len(world_state.get_empty_unlocked_tiles()),
            }, "C")
        # #endregion

        if world_state.hour == 0:
            AgentLogger.info(
                f"Day {world_state.day} Turn {world_state.hour} | Money: ${world_state.me.money:.2f} | Action: {action_dict['farmer']}"
            )

        return action_dict

    except Exception as e:
        # #region agent log
        _dbg_log("main.py:agent", "exception_fallback", {"error": str(e), "step": obs.get("step")}, "C")
        # #endregion
        AgentLogger.error(f"Error executing agent loop: {e}")
        # Safe fallback action
        return {"farmer": ["PASS"], "hands": [], "market": []}


if __name__ == "__main__":
    # Standard test execution wrapper
    print("Agent module main.py loaded successfully.")
