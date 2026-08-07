"""
Debug turn 0-30 planner step actions script.
"""

from kaggle_environments import make
from agent.planner import GrandmasterPlanner

def debug():
    planner = GrandmasterPlanner()
    env = make("kaggriculture", configuration={"episodeSteps": 720}, debug=True)

    for turn in range(30):
        step = env.steps[turn]
        obs = step[0]["observation"]
        action_dict = planner.plan_turn(obs)
        env.step([action_dict, {"farmer": ["PASS"], "hands": [], "market": []}])
        me = env.steps[-1][0]["observation"]["farms"][0]
        farmer_pos = me["farmer"]
        farmer_act = action_dict["farmer"]
        market_act = action_dict["market"]
        print(f"Turn {turn:>2}: Farmer Action={farmer_act} | Market={market_act} -> Farmer Pos={farmer_pos}")

if __name__ == "__main__":
    debug()
