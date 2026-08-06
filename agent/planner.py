"""
Planner Module for Kaggriculture.
Includes BasePlanner, Phase 1 SimplePlanner, Phase 2 Phase2Planner, and Phase 3 Phase3Planner.
"""

from abc import ABC, abstractmethod
from typing import List, Dict
from .state import WorldState
from .actions import AgentOutput, FarmerAction, MarketOrder
from .helpers import direction_to, manhattan_distance
from .scheduler import TaskScheduler
from .movement import MovementEngine
from .crops import CropManager
from .constants import CROP_SPECS
from utils.logger import AgentLogger


class BasePlanner(ABC):
    """Abstract base class for all planning engines."""

    @abstractmethod
    def plan(self, state: WorldState) -> AgentOutput:
        """Calculates and returns agent actions given current world state."""
        pass


class SimplePlanner(BasePlanner):
    """Phase 1 Simple Baseline Planner."""

    def plan(self, state: WorldState) -> AgentOutput:
        market_orders: List[MarketOrder] = []
        farmer_action = FarmerAction.pass_action()

        me = state.me
        fx, fy = me.farmer_pos
        current_tile = state.get_tile(fx, fy)

        for product, quantity in me.shed.items():
            if quantity > 0:
                market_orders.append(MarketOrder.sell(product, quantity))

        wheat_seeds = me.seeds.get("WHEAT", 0)
        if wheat_seeds < 2 and me.money >= 10:
            market_orders.append(MarketOrder.buy_seed("WHEAT", 1))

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
    """Phase 2 Advanced Planner with TaskScheduler and A* Pathfinding."""

    def __init__(self):
        self.scheduler = TaskScheduler()
        self.movement_engine = MovementEngine()

    def plan(self, state: WorldState) -> AgentOutput:
        market_orders: List[MarketOrder] = []
        me = state.me

        for product, quantity in me.shed.items():
            if quantity > 0:
                market_orders.append(MarketOrder.sell(product, quantity))

        wheat_seeds = me.seeds.get("WHEAT", 0)
        empty_tiles_count = len(state.get_empty_unlocked_tiles())

        if wheat_seeds < min(5, empty_tiles_count) and me.money >= 10:
            buy_qty = min(5 - wheat_seeds, int(me.money // 10))
            if buy_qty > 0:
                market_orders.append(MarketOrder.buy_seed("WHEAT", buy_qty))

        tasks = self.scheduler.generate_tasks(state)
        farmer_action, _ = self.scheduler.assign_worker_action(me.farmer_pos, tasks, state)

        hands_actions: List[FarmerAction] = []
        for hand_pos in me.hands_pos:
            hand_action, _ = self.scheduler.assign_worker_action(hand_pos, tasks, state)
            hands_actions.append(hand_action)

        return AgentOutput(
            farmer_action=farmer_action,
            hands_actions=hands_actions,
            market_orders=market_orders,
        )


class Phase3Planner(BasePlanner):
    """
    Phase 3 Crop Manager & Economics Planner.
    Incorporates instant produce sales from shed & inventory, season-aware seed purchasing,
    fertilizing, and priority task execution.
    """

    def __init__(self):
        self.scheduler = TaskScheduler()
        self.movement_engine = MovementEngine()

    def plan(self, state: WorldState) -> AgentOutput:
        market_orders: List[MarketOrder] = []
        me = state.me

        # 1. Market Orders: Sell produce immediately from both shed AND farmer inventories
        total_produce: Dict[str, int] = dict(me.shed)
        for inv in me.inventories:
            for item, qty in inv.items():
                total_produce[item] = total_produce.get(item, 0) + qty

        for product, quantity in total_produce.items():
            if quantity > 0:
                market_orders.append(MarketOrder.sell(product, quantity))

        # 2. Dynamic Seed Purchasing (Cash Flow First + High-ROI Melons)
        empty_tiles_count = len(state.get_empty_unlocked_tiles())
        active_melons = len(state.get_plants("MELON"))

        # Buy Melon seeds if under 2 active and money available
        if active_melons < 2 and me.seeds.get("MELON", 0) == 0 and state.day <= 18 and me.money >= 80:
            market_orders.append(MarketOrder.buy_seed("MELON", 1))

        # Buy fast turnover Carrot/Wheat seeds for remaining empty tiles
        carrot_seeds = me.seeds.get("CARROT", 0)
        wheat_seeds = me.seeds.get("WHEAT", 0)
        total_fast_seeds = carrot_seeds + wheat_seeds

        if total_fast_seeds < min(6, empty_tiles_count):
            needed = min(6 - total_fast_seeds, empty_tiles_count)
            if me.money >= 20:
                buy_carrots = min(needed, int(me.money // 20))
                if buy_carrots > 0:
                    market_orders.append(MarketOrder.buy_seed("CARROT", buy_carrots))
            elif me.money >= 10:
                buy_wheat = min(needed, int(me.money // 10))
                if buy_wheat > 0:
                    market_orders.append(MarketOrder.buy_seed("WHEAT", buy_wheat))

        # 3. Market Orders: Buy Fertilizer if positive ROI
        for tile in state.get_plants():
            if CropManager.should_fertilize(tile, state) and me.shed.get("FERTILIZER", 0) == 0:
                if me.money >= 150:
                    market_orders.append(MarketOrder.buy_product("FERTILIZER", 1))
                    break

        # 4. Priority Task Queue & Worker Assignment
        tasks = self.scheduler.generate_tasks(state)
        farmer_action, _ = self.scheduler.assign_worker_action(me.farmer_pos, tasks, state)

        hands_actions: List[FarmerAction] = []
        for hand_pos in me.hands_pos:
            hand_action, _ = self.scheduler.assign_worker_action(hand_pos, tasks, state)
            hands_actions.append(hand_action)

        return AgentOutput(
            farmer_action=farmer_action,
            hands_actions=hands_actions,
            market_orders=market_orders,
        )
