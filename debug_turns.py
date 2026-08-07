"""
Turn-by-turn diagnostic analysis script.
"""

from kaggle_environments import make
import main

def debug_turns():
    env = make("kaggriculture", configuration={"episodeSteps": 720}, debug=True)
    env.run([main.agent, "pass"])

    for turn_idx in [0, 24, 48, 72, 120, 240, 360, 480, 600, 719]:
        step = env.steps[turn_idx]
        obs = step[0]["observation"]
        me = obs["farms"][0]
        day = obs["day"]
        money = me["money"]
        farmer = me["farmer"]
        unlocked = me["unlocked_quadrants"]
        seeds = obs["private"]["seeds"]
        action = step[0]["action"] if "action" in step[0] else "N/A"

        print(f"Turn {turn_idx:>3} (Day {day:>2}): Money=${money:>6.1f} | Farmer={farmer} | Unlocked={unlocked} | Seeds={seeds}")

if __name__ == "__main__":
    debug_turns()
