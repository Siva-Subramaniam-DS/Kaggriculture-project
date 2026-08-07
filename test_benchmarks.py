"""
Real Benchmark Suite for Grandmaster Kaggriculture AI.
Runs full 720-turn matches against 'starter', 'random', and 'pass' built-in agents.
"""

from kaggle_environments import make
import main

def run_benchmarks():
    opponents = ["starter", "random", "pass"]
    print("=" * 65)
    print("REAL GAME BENCHMARK SUITE (720 TURNS PER MATCH)")
    print("=" * 65)

    for opp in opponents:
        env = make("kaggriculture", configuration={"episodeSteps": 720}, debug=True)
        env.run([main.agent, opp])
        final = env.steps[-1]
        p0_score = final[0].reward if final[0].reward is not None else 0.0
        p1_score = final[1].reward if final[1].reward is not None else 0.0

        result = "WIN" if p0_score > p1_score else ("TIE" if p0_score == p1_score else "LOSS")
        print(f"Match vs {opp:>8}: Grandmaster AI = {p0_score:>7.1f} coins | Opponent = {p1_score:>7.1f} coins | Result: {result}")

    print("=" * 65)

if __name__ == "__main__":
    run_benchmarks()
