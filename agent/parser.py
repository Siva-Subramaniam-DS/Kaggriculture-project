"""
Observation Parser for Kaggriculture.
Parses raw observation dictionaries from Kaggle environment into strongly-typed WorldState objects.
"""

from typing import Dict, Any, List
from .state import (
    WorldState,
    PlayerState,
    TileState,
    PlantState,
    WeedState,
    AnimalState,
    MarketState,
    TownState,
)
from .helpers import get_quadrant
from utils.logger import AgentLogger


class ObservationParser:
    """
    Parses Kaggle Environment raw observation dict into typed WorldState.
    """

    @classmethod
    def parse(cls, obs: Dict[str, Any]) -> WorldState:
        """Main parsing entry point."""
        player_id = obs.get("player", 0)
        day = obs.get("day", 0)
        hour = obs.get("hour", 0)
        step = obs.get("step", day * 24 + hour)

        farms_data = obs.get("farms", [{}, {}])
        my_farm = farms_data[player_id] if len(farms_data) > player_id else {}
        opp_id = 1 - player_id
        opp_farm = farms_data[opp_id] if len(farms_data) > opp_id else {}

        private_data = obs.get("private", {})

        # Parse player states
        me = cls._parse_player(my_farm, private_data, is_me=True)
        opponent = cls._parse_player(opp_farm, private_data={}, is_me=False)

        # Parse grid tiles
        grid = cls._parse_grid(my_farm.get("tiles", []))

        # Parse market state
        market_raw = obs.get("market", {})
        market = MarketState(
            inventory=market_raw.get("inventory", {}),
            prices=market_raw.get("prices", {}),
        )

        # Parse town state
        town_raw = obs.get("town", {})
        town = TownState(
            unlocked_shops=town_raw.get("unlocked_shops", [])
        )

        return WorldState(
            step=step,
            day=day,
            hour=hour,
            player_id=player_id,
            me=me,
            opponent=opponent,
            grid=grid,
            market=market,
            town=town,
        )

    @classmethod
    def _parse_player(cls, farm_data: Dict[str, Any], private_data: Dict[str, Any], is_me: bool) -> PlayerState:
        money = float(farm_data.get("money", 0.0))
        farmer_pos = tuple(farm_data.get("farmer", [4, 4]))
        hands_pos = [tuple(h) for h in farm_data.get("hands", [])]
        unlocked_quadrants = farm_data.get("unlocked_quadrants", ["NW"])
        hires_today = farm_data.get("hires_today", 0)

        if is_me:
            shed = private_data.get("shed", {})
            seeds = private_data.get("seeds", {})
            inventories = private_data.get("inventories", [{}])
        else:
            shed = {}
            seeds = {}
            inventories = [{}]

        return PlayerState(
            money=money,
            farmer_pos=farmer_pos,
            hands_pos=hands_pos,
            unlocked_quadrants=unlocked_quadrants,
            shed=shed,
            seeds=seeds,
            inventories=inventories,
            hires_today=hires_today,
        )

    @classmethod
    def _parse_grid(cls, raw_tiles: List[List[Any]]) -> List[List[TileState]]:
        grid: List[List[TileState]] = []
        for y in range(len(raw_tiles)):
            row: List[TileState] = []
            for x in range(len(raw_tiles[y])):
                tile = cls._parse_tile(x, y, raw_tiles[y][x])
                row.append(tile)
            grid.append(row)
        return grid

    @classmethod
    def _parse_tile(cls, x: int, y: int, raw_tile: Any) -> TileState:
        quadrant = get_quadrant(x, y)
        if raw_tile == "LOCKED":
            return TileState(x=x, y=y, quadrant=quadrant, is_locked=True, is_empty=False)
        elif raw_tile is None:
            return TileState(x=x, y=y, quadrant=quadrant, is_locked=False, is_empty=True)

        if isinstance(raw_tile, dict):
            kind = raw_tile.get("kind")
            if kind == "PLANT":
                plant = PlantState(
                    crop=raw_tile.get("crop", "WHEAT"),
                    planted_day=raw_tile.get("planted_day", 0),
                    watered_today=raw_tile.get("watered_today", False),
                    consecutive_unwatered=raw_tile.get("consecutive_unwatered", 0),
                    yield_units=raw_tile.get("yield_units", 0),
                    max_lifespan_step=raw_tile.get("max_lifespan_step", -1),
                    fertilized_until_day=raw_tile.get("fertilized_until_day", -1),
                )
                return TileState(x=x, y=y, quadrant=quadrant, is_locked=False, is_empty=False, plant=plant)

            elif kind == "WEED":
                return TileState(x=x, y=y, quadrant=quadrant, is_locked=False, is_empty=False, weed=WeedState())

            elif kind in ("COOP", "PASTURE"):
                animal = AnimalState(
                    kind=kind,
                    animal=raw_tile.get("animal"),
                    placed_day=raw_tile.get("placed_day", -1),
                    yield_units=raw_tile.get("yield_units", 0),
                    fed_today=raw_tile.get("fed_today", False),
                    consecutive_unfed=raw_tile.get("consecutive_unfed", 0),
                    cared_today=raw_tile.get("cared_today", False),
                    fertilizer_available=raw_tile.get("fertilizer_available", False),
                    pending_care_bonus=raw_tile.get("pending_care_bonus", 0),
                )
                return TileState(x=x, y=y, quadrant=quadrant, is_locked=False, is_empty=False, animal=animal)

        # Fallback empty
        return TileState(x=x, y=y, quadrant=quadrant, is_locked=False, is_empty=True)
