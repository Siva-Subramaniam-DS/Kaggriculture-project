"""
Planner Module for Kaggriculture.
Includes BasePlanner, Phase 1 SimplePlanner, and Phase 2 Phase2Planner.
"""

import json
import time
from abc import ABC, abstractmethod
from typing import List
from .state import WorldState
from .actions import AgentOutput, FarmerAction, MarketOrder
from .helpers import direction_to, manhattan_distance
from .scheduler import TaskScheduler
from .movement import MovementEngine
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


class BasePlanner(ABC):
    """Abstract base class for all planning engines."""

    @abstractmethod
    def plan(self, state: WorldState) -> AgentOutput:
        """Calculates and returns agent actions given current world state."""
        pass


class SimplePlanner(BasePlanner):
    """
    Phase 1 Simple Baseline Planner.
    Verifies parser, state object, decision flow, and output formatting.
    """

    def plan(self, state: WorldState) -> AgentOutput:
        market_orders: List[MarketOrder] = []
        farmer_action = FarmerAction.pass_action()

        me = state.me
        fx, fy = me.farmer_pos
        current_tile = state.get_tile(fx, fy)

        # 1. Market Orders: Sell produce sitting in shed
        for product, quantity in me.shed.items():
            if quantity > 0:
                market_orders.append(MarketOrder.sell(product, quantity))

        # 2. Market Orders: Buy wheat seeds if seeds < 2 and money >= 10
        wheat_seeds = me.seeds.get("WHEAT", 0)
        if wheat_seeds < 2 and me.money >= 10:
            market_orders.append(MarketOrder.buy_seed("WHEAT", 1))

        # 3. Farmer Action Resolution
        if current_tile.plant:
            plant = current_tile.plant
            if plant.is_harvestable:
                farmer_action = FarmerAction.harvest()
            elif not plant.watered_today:
                farmer_action = FarmerAction.water()
            else:
                farmer_action = self._find_next_action(state, fx, fy)
        elif current_tile.is_empty and not current_tile.is_locked:
            if me.seeds.get("WHEAT", 0) > 0:
                farmer_action = FarmerAction.plant("WHEAT")
            else:
                farmer_action = self._find_next_action(state, fx, fy)
        else:
            farmer_action = self._find_next_action(state, fx, fy)

        return AgentOutput(
            farmer_action=farmer_action,
            hands_actions=[FarmerAction.pass_action() for _ in me.hands_pos],
            market_orders=market_orders,
        )

    def _find_next_action(self, state: WorldState, fx: int, fy: int) -> FarmerAction:
        unwatered = state.get_unwatered_plants()
        if unwatered:
            target = min(unwatered, key=lambda t: manhattan_distance((fx, fy), t.pos))
            dir_cmd = self._step_towards((fx, fy), target.pos)
            if dir_cmd:
                return FarmerAction.move(dir_cmd)

        harvestable = state.get_harvestable_plants()
        if harvestable:
            target = min(harvestable, key=lambda t: manhattan_distance((fx, fy), t.pos))
            dir_cmd = self._step_towards((fx, fy), target.pos)
            if dir_cmd:
                return FarmerAction.move(dir_cmd)

        empty_tiles = state.get_empty_unlocked_tiles()
        if empty_tiles and state.me.seeds.get("WHEAT", 0) > 0:
            target = min(empty_tiles, key=lambda t: manhattan_distance((fx, fy), t.pos))
            dir_cmd = self._step_towards((fx, fy), target.pos)
            if dir_cmd:
                return FarmerAction.move(dir_cmd)

        return FarmerAction.pass_action()

    def _step_towards(self, current: tuple, target: tuple) -> str:
        cx, cy = current
        tx, ty = target
        if tx > cx:
            return "EAST"
        elif tx < cx:
            return "WEST"
        elif ty > cy:
            return "SOUTH"
        elif ty < cy:
            return "NORTH"
        return "PASS"


class Phase2Planner(BasePlanner):
    """
    Phase 2 Advanced Planner.
    Integrates TaskScheduler, MovementEngine, and A* Pathfinding for multi-worker prioritization.
    """

    def __init__(self):
        self.scheduler = TaskScheduler()
        self.movement_engine = MovementEngine()

    def plan(self, state: WorldState) -> AgentOutput:
        market_orders: List[MarketOrder] = []
        me = state.me

        # 1. Market Orders: Sell produce sitting in shed
        for product, quantity in me.shed.items():
            if quantity > 0:
                market_orders.append(MarketOrder.sell(product, quantity))

        # 2. Seed Purchasing Logic: Maintain seed inventory for planting
        wheat_seeds = me.seeds.get("WHEAT", 0)
        empty_tiles_count = len(state.get_empty_unlocked_tiles())

        if wheat_seeds < min(5, empty_tiles_count) and me.money >= 10:
            buy_qty = min(5 - wheat_seeds, int(me.money // 10))
            if buy_qty > 0:
                market_orders.append(MarketOrder.buy_seed("WHEAT", buy_qty))

        # 3. Task Generation & Priority Scheduling
        tasks = self.scheduler.generate_tasks(state)

        # 4. Worker Task Assignments (farmer + hands, deduplicated targets)
        farmer_action, hands_actions, assigned_tasks = self.scheduler.assign_all_workers(
            state, tasks
        )

        # #region agent log
        if state.step % 24 == 0:
            targets = [t.target_pos for t in assigned_tasks if t]
            _dbg_log("planner.py:plan", "worker_targets", {
                "step": state.step, "worker_count": 1 + len(me.hands_pos),
                "targets": [list(t) for t in targets],
                "duplicate_targets": len(targets) - len(set(targets)),
                "wheat_seeds": me.seeds.get("WHEAT", 0),
                "empty_tiles": len(state.get_empty_unlocked_tiles()),
                "market_orders": len(market_orders),
            }, "A")
        if state.step % 24 == 0 and market_orders:
            buy_qty = sum(o.args[1] for o in market_orders if o.action_type == "BUY_SEED")
            empty_count = len(state.get_empty_unlocked_tiles())
            _dbg_log("planner.py:plan", "seed_purchase_check", {
                "step": state.step, "buy_qty": buy_qty, "empty_tiles": empty_count,
                "wasted_buy": buy_qty > 0 and empty_count == 0,
            }, "D")
        # #endregion

        return AgentOutput(
            farmer_action=farmer_action,
            hands_actions=hands_actions,
            market_orders=market_orders,
        )
