"""
Script to run a custom Kaggriculture game match and save replay.json.
"""

import sys
import os
import json

# Ensure workspace root and site-packages are in sys.path
sys.path.insert(0, os.path.abspath(os.path.dirname(__file__)))
sys.path.append(r"C:\Users\Sivap\AppData\Roaming\Python\Python311\site-packages")

from kaggle_environments import make
from main import agent


def main():
    print("==================================================")
    print("  Starting Custom Kaggriculture Game Match...")
    print("  Agent: main.py  vs  Opponent: random")
    print("==================================================")

    # 1. Initialize 720-turn environment
    env = make("kaggriculture", configuration={"episodeSteps": 720}, debug=True)

    # 2. Run match
    env.run([agent, "random"])

    # 3. Print match summary
    final_step = env.steps[-1]
    print("\n---------------- MATCH RESULTS ----------------")
    for i, player_state in enumerate(final_step):
        reward = player_state.get("reward", 0.0)
        status = player_state.get("status", "UNKNOWN")
        print(f"Player {i} ({'My Agent' if i == 0 else 'Opponent'}): Final Money = ${reward:,.2f} | Status = {status}")
    print("-----------------------------------------------\n")

    # 4. Save replay JSON
    replay_filename = "replay.json"
    with open(replay_filename, "w", encoding="utf-8") as f:
        json.dump(env.toJSON(), f, indent=2)

    print(f" SUCCESS! Replay saved to: {os.path.abspath(replay_filename)}")
    print("You can view or analyze this replay file anytime!")


if __name__ == "__main__":
    main()
