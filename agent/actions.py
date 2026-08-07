"""
Action Data Structures and Formatting for Kaggriculture.
Serializes internal action choices into Kaggle competition dict format.
"""

from dataclasses import dataclass, field
from typing import List, Any, Dict, Union, Tuple


@dataclass
class FarmerAction:
    """Represents an action taken by the farmer or a farm hand."""
    type: str  # 'NORTH', 'SOUTH', 'EAST', 'WEST', 'PLANT', 'WATER', 'HARVEST', 'FERTILIZE', 'PICKUP', 'DROP', 'PLACE', 'FEED', 'CARE', 'COLLECT_FERTILIZER', 'BUILD_COOP', 'BUILD_PASTURE', 'DIG', 'PASS'
    args: List[Any] = field(default_factory=list)

    def to_raw(self) -> List[Any]:
        return [self.type] + [str(a) for a in self.args]

    def to_action_args(self) -> List[Any]:
        return self.to_raw()

    @classmethod
    def pass_action(cls) -> "FarmerAction":
        return cls("PASS")

    @classmethod
    def move(cls, direction: str) -> "FarmerAction":
        return cls(direction.upper())

    @classmethod
    def plant(cls, crop: str) -> "FarmerAction":
        return cls("PLANT", [crop.upper()])

    @classmethod
    def water(cls) -> "FarmerAction":
        return cls("WATER")

    @classmethod
    def harvest(cls) -> "FarmerAction":
        return cls("HARVEST")

    @classmethod
    def fertilize(cls) -> "FarmerAction":
        return cls("FERTILIZE")

    @classmethod
    def pickup(cls, item: str, quantity: int = 1) -> "FarmerAction":
        return cls("PICKUP", [item.upper(), quantity])

    @classmethod
    def drop(cls) -> "FarmerAction":
        return cls("DROP")

    @classmethod
    def place(cls, item: str) -> "FarmerAction":
        return cls("PLACE", [item.upper()])

    @classmethod
    def feed(cls) -> "FarmerAction":
        return cls("FEED")

    @classmethod
    def care(cls) -> "FarmerAction":
        return cls("CARE")

    @classmethod
    def collect_fertilizer(cls) -> "FarmerAction":
        return cls("COLLECT_FERTILIZER")

    @classmethod
    def build_coop(cls) -> "FarmerAction":
        return cls("BUILD_COOP")

    @classmethod
    def build_pasture(cls) -> "FarmerAction":
        return cls("BUILD_PASTURE")

    @classmethod
    def dig(cls) -> "FarmerAction":
        return cls("DIG")


@dataclass
class MarketOrder:
    """Represents a market transaction order."""
    action_type: str  # 'BUY_SEED', 'BUY_ANIMAL', 'BUY_PRODUCT', 'SELL', 'HIRE', 'BUY_LAND'
    args: List[Any] = field(default_factory=list)

    def to_raw(self) -> List[Any]:
        return [self.action_type] + list(self.args)

    @classmethod
    def buy_seed(cls, crop: str, quantity: int = 1) -> "MarketOrder":
        return cls("BUY_SEED", [crop.upper(), quantity])

    @classmethod
    def buy_animal(cls, animal: str, quantity: int = 1) -> "MarketOrder":
        return cls("BUY_ANIMAL", [animal.upper(), quantity])

    @classmethod
    def buy_product(cls, product: str, quantity: int = 1) -> "MarketOrder":
        return cls("BUY_PRODUCT", [product.upper(), quantity])

    @classmethod
    def sell(cls, product: str, quantity: int) -> "MarketOrder":
        return cls("SELL", [product.upper(), quantity])

    @classmethod
    def hire(cls) -> "MarketOrder":
        return cls("HIRE")

    @classmethod
    def buy_land(cls) -> "MarketOrder":
        return cls("BUY_LAND")


@dataclass
class AgentOutput:
    """
    Complete response format required by Kaggle Kaggriculture environment.
    """
    farmer_action: FarmerAction = field(default_factory=FarmerAction.pass_action)
    hands_actions: List[FarmerAction] = field(default_factory=list)
    market_orders: List[MarketOrder] = field(default_factory=list)

    def to_dict(self) -> Dict[str, Any]:
        """Serializes output into standard Kaggle dictionary structure."""
        return {
            "farmer": self.farmer_action.to_raw(),
            "hands": [h.to_raw() for h in self.hands_actions],
            "market": [m.to_raw() for m in self.market_orders[:10]],  # Cap at 10 market orders max per turn
        }
