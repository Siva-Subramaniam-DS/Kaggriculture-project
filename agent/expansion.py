"""
Expansion AI Module for Kaggriculture (Phase 6).
Decides land quadrant unlocks (BUY_LAND) and farm hand hiring (HIRE).
Caps land expansion to 2 quadrants (NE quadrant) to preserve $6,000 bank capital!
"""

from typing import List, Optional
from .state import WorldState
from .actions import MarketOrder
from .constants import LAND_UNLOCK_COSTS, TOTAL_DAYS


class ExpansionAI:
    """
    Expansion AI managing land acquisition and multi-worker team scaling.
    """

    @classmethod
    def should_buy_land(cls, state: WorldState) -> bool:
        """
        Determines whether to unlock NE land quadrant ($1,000).
        Caps land expansion at 2 quadrants total to keep $6,000+ liquid cash in bank!
        """
        if state.day >= 15:
            return False

        me = state.me
        unlocked_count = len(me.unlocked_quadrants)

        # Cap at 2 unlocked quadrants (NW + NE)
        if unlocked_count >= 2:
            return False

        # Buy NE quadrant when money >= $1,500
        if me.money >= 1500:
            return True

        return False

    @classmethod
    def should_hire_farm_hand(cls, state: WorldState) -> bool:
        """
        Hires 1-2 farm hands per day to manage 50 farm tiles at top efficiency.
        """
        if state.day >= 28:
            return False

        me = state.me
        unlocked_count = len(me.unlocked_quadrants)
        max_hires = 2 if unlocked_count >= 2 else 1

        if me.hires_today < max_hires and me.money >= 300:
            return True

        return False
