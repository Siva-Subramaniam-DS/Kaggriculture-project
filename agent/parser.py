"""
Observation Parser Module for Kaggriculture AI System.
Parses raw Kaggle environment observation dictionary into validated, strongly-typed WorldState object graph.
"""

from typing import Dict, Any, List, Set, Tuple, Optional
from .world_state import (
    WorldState,
    PlayerState,
    TileState,
    PlantState,
    AnimalState,
    MarketState,
    TownState,
)
from .constants import BOARD_SIZE, TURNS_PER_DAY


class ObservationParser:
    """
    Observation Parser converting raw Kaggle dictionary to WorldState domain model.
    Handles data validation, type coercion, and missing field fallbacks.
    """

    @classmethod
    def parse(cls, obs: Dict[str, Any]) -> WorldState:
        """
        Parses raw Kaggle observation dictionary into typed WorldState instance.
        """
        step = int(obs.get("step", 0))
        day = int(obs.get("day", step // TURNS_PER_DAY))
        hour = int(obs.get("hour", step % TURNS_PER_DAY))
        player_id = int(obs.get("player", 0))
        opp_id = 1 - player_id

        farms = obs.get("farms", [{}, {}])
        my_farm_raw = farms[player_id] if len(farms) > player_id else {}
        opp_farm_raw = farms[opp_id] if len(farms) > opp_id else {}

        private = obs.get("private", {})
        market_raw = obs.get("market", {})
        town_raw = obs.get("town", {})

        # Parse Player States
        me = cls._parse_player_state(player_id, my_farm_raw, private, is_me=True)
        opponent = cls._parse_player_state(opp_id, opp_farm_raw, {}, is_me=False)

        # Parse Grid Tiles
        grid = cls._parse_grid(my_farm_raw.get("tiles", []))

        # Parse Shared Market State
        market = MarketState(
            inventory=dict(market_raw.get("inventory", {})),
            prices=dict(market_raw.get("prices", {})),
        )

        # Parse Shared Town State
        town = TownState(
            unlocked_shops=list(town_raw.get("unlocked_shops", [])),
        )

        return WorldState(
            step=step,
            day=day,
            hour=hour,
            player_id=player_id,
            me=me,
            opponent=opponent,
            market=market,
            town=town,
            grid=grid,
        )

    @classmethod
    def _parse_player_state(
        cls, player_id: int, farm_raw: Dict[str, Any], private_raw: Dict[str, Any], is_me: bool
    ) -> PlayerState:
        money = float(farm_raw.get("money", 0.0))
        farmer_pos_list = farm_raw.get("farmer", [4, 4])
        farmer_pos = (int(farmer_pos_list[0]), int(farmer_pos_list[1]))

        hands_raw = farm_raw.get("hands", [])
        hands_pos = [(int(h[0]), int(h[1])) for h in hands_raw if len(h) >= 2]

        unlocked_quadrants = set(farm_raw.get("unlocked_quadrants", ["NW"]))
        hires_today = int(farm_raw.get("hires_today", 0))

        shed = dict(private_raw.get("shed", {})) if is_me else {}
        seeds = dict(private_raw.get("seeds", {})) if is_me else {}
        inventories_raw = private_raw.get("inventories", []) if is_me else []
        inventories = [dict(inv) for inv in inventories_raw]

        return PlayerState(
            player_id=player_id,
            money=money,
            farmer_pos=farmer_pos,
            hands_pos=hands_pos,
            unlocked_quadrants=unlocked_quadrants,
            hires_today=hires_today,
            shed=shed,
            seeds=seeds,
            inventories=inventories,
        )

    @classmethod
    def _parse_grid(cls, tiles_raw: List[List[Any]]) -> List[List[TileState]]:
        grid: List[List[TileState]] = []

        for y in range(BOARD_SIZE):
            row_tiles: List[TileState] = []
            for x in range(BOARD_SIZE):
                raw_cell = None
                if y < len(tiles_raw) and x < len(tiles_raw[y]):
                    raw_cell = tiles_raw[y][x]

                tile = cls._parse_single_tile(x, y, raw_cell)
                row_tiles.append(tile)
            grid.append(row_tiles)

        return grid

    @classmethod
    def _parse_single_tile(cls, x: int, y: int, raw_cell: Any) -> TileState:
        if raw_cell is None:
            return TileState(x=x, y=y, is_locked=False)
        if raw_cell == "LOCKED":
            return TileState(x=x, y=y, is_locked=True)

        if isinstance(raw_cell, dict):
            kind = raw_cell.get("kind", "").upper()

            if kind == "PLANT":
                plant = PlantState(
                    crop=str(raw_cell.get("crop", "WHEAT")).upper(),
                    planted_day=int(raw_cell.get("planted_day", 0)),
                    watered_today=bool(raw_cell.get("watered_today", False)),
                    consecutive_unwatered=int(raw_cell.get("consecutive_unwatered", 0)),
                    yield_units=int(raw_cell.get("yield_units", 0)),
                    max_lifespan_step=int(raw_cell.get("max_lifespan_step", -1)),
                    fertilized_until_day=int(raw_cell.get("fertilized_until_day", -1)),
                )
                return TileState(x=x, y=y, is_locked=False, plant=plant)

            elif kind == "WEED":
                return TileState(x=x, y=y, is_locked=False, weed=True)

            elif kind in ["COOP", "PASTURE"]:
                animal = AnimalState(
                    kind=kind,
                    animal=str(raw_cell.get("animal")).upper() if raw_cell.get("animal") else None,
                    placed_day=int(raw_cell.get("placed_day", 0)),
                    yield_units=int(raw_cell.get("yield_units", 0)),
                    fed_today=bool(raw_cell.get("fed_today", False)),
                    consecutive_unfed=int(raw_cell.get("consecutive_unfed", 0)),
                    cared_today=bool(raw_cell.get("cared_today", False)),
                    fertilizer_available=bool(raw_cell.get("fertilizer_available", False)),
                    pending_care_bonus=int(raw_cell.get("pending_care_bonus", 0)),
                )
                return TileState(x=x, y=y, is_locked=False, animal=animal)

        return TileState(x=x, y=y, is_locked=False)
