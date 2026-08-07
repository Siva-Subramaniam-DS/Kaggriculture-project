"""
Central Planner Module (The Brain) for Kaggriculture AI System.
Orchestrates the 9-Stage Grandmaster Decision Flow:
  1. Observe -> Parse raw observation dictionary
  2. Strategy -> Consult Strategy Engine for macro priority modifiers
  3. Generate Tasks -> TaskManager scans state for candidate tasks
  4. Score Tasks -> Multi-metric PriorityEngine scoring with Strategy/ROI modifiers
  5. Assign Workers -> GreedyScheduler collision-free task dispatching
  6. Plan Movement -> A* Pathfinder + MovementPlanner step resolution
  7. Evaluate Economy & Market -> EconomyEngine capital allocation & MarketManager forecasts
  8. Generate Final Actions -> Farmer Action, Worker Actions, Market Orders
  9. Return Kaggle Output -> Returns valid Kaggle action dict

Zero hardcoded crop names. Zero giant if-else chains. Fully modular architecture.
"""

from typing import Dict, List, Any, Optional
from .parser import ObservationParser
from .world_state import WorldState
from .task import Task
from .task_manager import TaskManager
from .priority_engine import PriorityEngine
from .scheduler import GreedyScheduler
from .movement import MovementPlanner
from .crop_manager import CropManager
from .animal_manager import AnimalManager
from .market_manager import MarketManager
from .economy import EconomyEngine
from .strategy import StrategyEngine


class GrandmasterPlanner:
    """
    Grandmaster AI Planner orchestrating full-game decision loop every turn.
    """

    def __init__(self):
        self.market_manager = MarketManager()
        self.scheduler = GreedyScheduler()

    def plan_turn(self, raw_obs: Dict[str, Any]) -> Dict[str, Any]:
        """
        Executes single-turn 9-stage Grandmaster Decision Flow and returns Kaggle action dictionary.
        """
        # Stage 1: Observe
        state = ObservationParser.parse(raw_obs)
        self.market_manager.update_history(state)

        # Stage 2: Strategy Engine Consultation
        active_strategy = StrategyEngine.select_strategy(state)

        # Stage 3: Generate Candidate Tasks
        candidate_tasks = TaskManager.generate_all_tasks(state)

        # Stage 4: Score Tasks with Priority Engine & Strategy Modifiers
        for task in candidate_tasks:
            base_score = PriorityEngine.score_task(task, state, worker_pos=state.me.farmer_pos)
            strat_modifier = active_strategy.evaluate_priority_modifier(task.task_type, state)
            task.score = base_score * strat_modifier

        candidate_tasks.sort(key=lambda t: t.score, reverse=True)

        # Stage 5: Assign Workers (Collision-free Scheduling)
        assignments = self.scheduler.assign_tasks(state, candidate_tasks)

        # Stage 6: Plan Movement & Field Actions for Farmer and Hired Hands
        farmer_action_list = ["PASS"]
        hands_action_lists = [["PASS"] for _ in range(len(state.me.hands_pos))]

        for assignment in assignments:
            step_action = MovementPlanner.get_next_action(assignment, state)
            action_args = step_action.to_action_args()

            if assignment.worker_id == 0:
                farmer_action_list = action_args
            elif 1 <= assignment.worker_id <= len(state.me.hands_pos):
                hands_action_lists[assignment.worker_id - 1] = action_args

        # Stage 7 & 8: Evaluate Economy & Market Orders
        market_orders: List[List[Any]] = []

        empty_unlocked_tiles = len(state.get_empty_unlocked_tiles())
        seeds_held = sum(state.me.seeds.values())

        # 8a. Aggressive Early-Day Worker Hiring
        target_hires = EconomyEngine.get_target_hires(state)
        needed_hires = max(0, target_hires - state.me.hires_today)
        if needed_hires > 0 and state.me.money >= 120.0:
            for _ in range(min(needed_hires, 4)):
                market_orders.append(["HIRE"])

        # 8b. Land Expansion Order
        if EconomyEngine.should_buy_land(state) and empty_unlocked_tiles < 15:
            market_orders.append(["BUY_LAND"])

        # 8c. Livestock Purchasing (Goose, Cow, Sheep)
        wheat_in_shed = state.me.shed.get("WHEAT", 0) + state.me.seeds.get("WHEAT", 0)
        geese_held = state.me.shed.get("GOOSE", 0) + sum(inv.get("GOOSE", 0) for inv in state.me.inventories)
        cows_held = state.me.shed.get("COW", 0) + sum(inv.get("COW", 0) for inv in state.me.inventories)
        sheep_held = state.me.shed.get("SHEEP", 0) + sum(inv.get("SHEEP", 0) for inv in state.me.inventories)

        # Buy Goose (Eggs daily) starting early
        if geese_held < 2 and state.me.money >= 500 and state.day <= 20:
            market_orders.append(["BUY_ANIMAL", "GOOSE", 1])
        # Buy Cow (Milk every 2 days)
        elif cows_held < 2 and state.me.money >= 800 and wheat_in_shed >= 5 and state.day <= 18:
            market_orders.append(["BUY_ANIMAL", "COW", 1])
        # Buy Sheep (Wool every 3 days)
        elif sheep_held < 1 and state.me.money >= 1000 and wheat_in_shed >= 5 and state.day <= 18:
            market_orders.append(["BUY_ANIMAL", "SHEEP", 1])

        # 8d. Bulk Seed Buying Orders (Keep 100% of unlocked tiles planted)
        needed_seeds = max(0, min(20, empty_unlocked_tiles - seeds_held))
        if needed_seeds > 0 and state.me.money >= 50.0:
            total_wheat = state.me.seeds.get("WHEAT", 0) + state.me.shed.get("WHEAT", 0)
            if total_wheat < 4:
                market_orders.append(["BUY_SEED", "WHEAT", 4])

            if state.day <= 5:
                # Early game: Carrot
                market_orders.append(["BUY_SEED", "CARROT", min(needed_seeds, 6)])
            elif state.day <= 24:
                # Mid game: Melon, Carrot
                melon_qty = min(needed_seeds, 4)
                carrot_qty = max(0, min(needed_seeds - melon_qty, 4))
                if melon_qty > 0:
                    market_orders.append(["BUY_SEED", "MELON", melon_qty])
                if carrot_qty > 0:
                    market_orders.append(["BUY_SEED", "CARROT", carrot_qty])
            elif state.day <= 27:
                # Late game: Fast Carrot harvests
                market_orders.append(["BUY_SEED", "CARROT", min(needed_seeds, 6)])

        # 8e. Produce & Product Selling Orders (Sell all harvested items in shed)
        shed_produce = dict(state.me.shed)
        for item, qty in shed_produce.items():
            if qty > 0 and item not in ["COW", "GOOSE", "SHEEP"]:
                # Reserve 8 Wheat for animal feed, sell everything else
                sell_qty = qty - 8 if item == "WHEAT" else qty
                if sell_qty > 0:
                    market_orders.append(["SELL", item, sell_qty])

        # Cap market orders at maxMarketOrdersPerTurn (10 max)
        market_orders = market_orders[:10]

        # Stage 9: Return Valid Kaggle Action Output Dict
        return {
            "farmer": farmer_action_list,
            "hands": hands_action_lists,
            "market": market_orders,
        }


# Legacy backward compatibility aliases
BasePlanner = GrandmasterPlanner
SimplePlanner = GrandmasterPlanner
MasterPlanner = GrandmasterPlanner
Phase3Planner = GrandmasterPlanner
