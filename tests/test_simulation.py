"""
Full Episode Simulation Test (720 turns).
Executes main.py against a baseline opponent using kaggle_environments.
"""

import sys
import os

# Add workspace root and user site-packages to sys.path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
sys.path.append(r"C:\Users\Sivap\AppData\Roaming\Python\Python311\site-packages")

from main import agent


def run_simulation():
    try:
        import kaggle_environments
    except ImportError:
        print("kaggle_environments not installed yet. Skipping end-to-end env simulation.")
        return

    print("Starting full 720-turn simulation test using kaggle_environments...")
    env = kaggle_environments.make("kaggriculture", configuration={"episodeSteps": 720}, debug=True)
    
    # Run main.py agent vs 'random' agent
    env.run([agent, "random"])

    final_step = env.steps[-1]
    print(f"Simulation completed across {len(env.steps)} steps.")
    for i, p_state in enumerate(final_step):
        reward = p_state.get("reward")
        status = p_state.get("status")
        print(f"Player {i}: final reward = {reward}, status = {status}")

    assert env.steps[-1][0]["status"] == "DONE" or env.steps[-1][0]["status"] == "ACTIVE"
    print("\nFULL SIMULATION TEST PASSED CLEANLY!")


if __name__ == "__main__":
    run_simulation()
