"""
Task Manager Module for Kaggriculture AI System.
Scans WorldState and generates ALL candidate tasks across crops, livestock, market, terrain, and workers.
Does NOT execute tasks - only populates candidate task list.
"""

from typing import List, Dict, Tuple, Set, Optional
from .world_state import WorldState, TileState
from .task import Task
from .constants import (
    CROP_SPECS,
    ANIMAL_SPECS,
    LAND_UNLOCK_COSTS,
    SHED_ADJACENT_TILES,
    TOTAL_DAYS,
    TURNS_PER_DAY,
)
from .helpers import manhattan_distance, is_shed_adjacent

Position = Tuple[int, int]


class TaskManager:
    """
    Task Manager responsible for comprehensive task generation by scanning WorldState.
    """

    @classmethod
    def generate_all_tasks(cls, state: WorldState) -> List[Task]:
        """
        Scans complete WorldState and generates all valid candidate tasks for the current turn.
        """
        tasks: List[Task] = []
        me = state.me
        task_counter = 0

        # Helper to generate unique task IDs
        def next_id(prefix: str) -> str:
            nonlocal task_counter
            task_counter += 1
            return f"{prefix}_{state.step}_{task_counter}"

        # ----------------------------------------------------------------------
        # 1. CROP TASKS (HARVEST, WATER, PLANT)
        # ----------------------------------------------------------------------
        # 1a. Harvest Crops
        for tile in state.get_harvestable_plants():
            plant = tile.plant
            if plant:
                crop_spec = CROP_SPECS.get(plant.crop)
                crop_age = state.day - plant.planted_day
                first_yield_day = crop_spec.first_yield_day if crop_spec else 2
                max_yield_day = crop_spec.max_yield_day if crop_spec else 4
                base_price = crop_spec.base_price if crop_spec else 25
                price = state.market.prices.get(plant.crop, base_price)

                estimated_profit = plant.yield_units * price

                # Only harvest if reached first_yield_day, or facing unrecoverable weed decay (consecutive_unwatered >= 2)
                if crop_age >= first_yield_day or plant.consecutive_unwatered >= 2:
                    urgency = 0.95 if (crop_age >= max_yield_day or plant.consecutive_unwatered >= 2) else 0.7

                    tasks.append(
                        Task(
                            task_id=next_id("HARVEST_CROP"),
                            task_type="HARVEST_CROP",
                            position=tile.pos,
                            urgency=urgency,
                            estimated_profit=estimated_profit,
                            deadline=state.step + 24,
                        )
                    )

        # 1b. Water Crops
        for tile in state.get_unwatered_plants():
            plant = tile.plant
            if plant:
                urgency = 1.0 if plant.consecutive_unwatered >= 1 else 0.6
                deadline = (state.day + 1) * TURNS_PER_DAY - 1

                tasks.append(
                    Task(
                        task_id=next_id("WATER_CROP"),
                        task_type="WATER_CROP",
                        position=tile.pos,
                        urgency=urgency,
                        estimated_profit=15.0,
                        deadline=deadline,
                    )
                )

        # 1c. Plant Seeds
        empty_tiles = state.get_empty_unlocked_tiles()
        empty_tiles.sort(key=lambda t: min(manhattan_distance(t.pos, s) for s in SHED_ADJACENT_TILES))

        seed_queue = [crop for crop, qty in me.seeds.items() for _ in range(qty)]
        for idx, crop in enumerate(seed_queue):
            if idx < len(empty_tiles):
                target_tile = empty_tiles[idx]
                spec = CROP_SPECS.get(crop)
                future_profit = (spec.base_price * spec.max_yield_unfertilized - spec.seed_cost) if spec else 50.0

                tasks.append(
                    Task(
                        task_id=next_id("PLANT_SEED"),
                        task_type=f"PLANT_{crop}",
                        position=target_tile.pos,
                        urgency=0.7,
                        expected_future_profit=max(0.0, future_profit),
                        required_items={crop: 1},
                        args=[crop],
                    )
                )

        # ----------------------------------------------------------------------
        # 2. LIVESTOCK TASKS (HARVEST, FEED, CARE, COLLECT FERTILIZER, BUILD, PLACE)
        # ----------------------------------------------------------------------
        # 2a. Harvest Animal Produce
        for tile in state.get_animal_structures():
            if tile.animal and tile.animal.is_occupied and tile.animal.yield_units > 0:
                spec = ANIMAL_SPECS.get(tile.animal.animal)
                prod_id = spec.product_id if spec else "MILK"
                base_price = spec.base_product_price if spec else 160
                price = state.market.prices.get(prod_id, base_price)
                profit = tile.animal.yield_units * price

                tasks.append(
                    Task(
                        task_id=next_id("HARVEST_ANIMAL"),
                        task_type="HARVEST_ANIMAL",
                        position=tile.pos,
                        urgency=0.85,
                        estimated_profit=profit,
                    )
                )

        # 2b. Feed Animals
        for tile in state.get_unfed_animals():
            animal = tile.animal
            if animal:
                urgency = 1.0 if animal.consecutive_unfed >= 1 else 0.8
                deadline = (state.day + 1) * TURNS_PER_DAY - 1

                tasks.append(
                    Task(
                        task_id=next_id("FEED_ANIMAL"),
                        task_type="FEED_ANIMAL",
                        position=tile.pos,
                        urgency=urgency,
                        required_items={"WHEAT": 1},
                        deadline=deadline,
                    )
                )

        # 2c. Care Animals
        for tile in state.get_animal_structures():
            if tile.animal and tile.animal.is_occupied and not tile.animal.cared_today:
                tasks.append(
                    Task(
                        task_id=next_id("CARE_ANIMAL"),
                        task_type="CARE_ANIMAL",
                        position=tile.pos,
                        urgency=0.7,
                        expected_future_profit=50.0,
                    )
                )

        # 2d. Collect Fertilizer
        for tile in state.get_animal_structures():
            if tile.animal and tile.animal.fertilizer_available:
                tasks.append(
                    Task(
                        task_id=next_id("COLLECT_FERTILIZER"),
                        task_type="COLLECT_FERTILIZER",
                        position=tile.pos,
                        urgency=0.5,
                        estimated_profit=state.market.prices.get("FERTILIZER", 100),
                    )
                )

        # 1d. Fertilize Crops
        fertilizer_in_shed = me.shed.get("FERTILIZER", 0)
        fertilizer_in_inv = sum(inv.get("FERTILIZER", 0) for inv in me.inventories)
        if fertilizer_in_shed > 0 or fertilizer_in_inv > 0:
            for tile in state.get_plants():
                plant = tile.plant
                if plant and plant.fertilized_until_day <= state.day:
                    tasks.append(
                        Task(
                            task_id=next_id("FERTILIZE_CROP"),
                            task_type="FERTILIZE_CROP",
                            position=tile.pos,
                            urgency=0.65,
                            expected_future_profit=150.0,
                        )
                    )

        # ----------------------------------------------------------------------
        # 2. LIVESTOCK TASKS (HARVEST, FEED, CARE, COLLECT FERTILIZER, BUILD, PLACE)
        # ----------------------------------------------------------------------
        # 2a. Harvest Animal Produce (Eggs, Milk, Wool)
        for tile in state.get_animal_structures():
            if tile.animal and tile.animal.is_occupied and tile.animal.yield_units > 0:
                spec = ANIMAL_SPECS.get(tile.animal.animal)
                prod_id = spec.product_id if spec else "MILK"
                base_price = spec.base_product_price if spec else 160
                price = state.market.prices.get(prod_id, base_price)
                profit = tile.animal.yield_units * price

                tasks.append(
                    Task(
                        task_id=next_id("HARVEST_ANIMAL"),
                        task_type="HARVEST_ANIMAL",
                        position=tile.pos,
                        urgency=0.85,
                        estimated_profit=profit,
                    )
                )

        # 2b. Feed Animals
        for tile in state.get_unfed_animals():
            animal = tile.animal
            if animal:
                urgency = 1.0 if animal.consecutive_unfed >= 1 else 0.8
                deadline = (state.day + 1) * TURNS_PER_DAY - 1

                tasks.append(
                    Task(
                        task_id=next_id("FEED_ANIMAL"),
                        task_type="FEED_ANIMAL",
                        position=tile.pos,
                        urgency=urgency,
                        required_items={"WHEAT": 1},
                        deadline=deadline,
                    )
                )

        # 2c. Care Animals
        for tile in state.get_animal_structures():
            if tile.animal and tile.animal.is_occupied and not tile.animal.cared_today:
                tasks.append(
                    Task(
                        task_id=next_id("CARE_ANIMAL"),
                        task_type="CARE_ANIMAL",
                        position=tile.pos,
                        urgency=0.7,
                        expected_future_profit=50.0,
                    )
                )

        # 2d. Collect Fertilizer
        for tile in state.get_animal_structures():
            if tile.animal and tile.animal.fertilizer_available:
                tasks.append(
                    Task(
                        task_id=next_id("COLLECT_FERTILIZER"),
                        task_type="COLLECT_FERTILIZER",
                        position=tile.pos,
                        urgency=0.5,
                        estimated_profit=state.market.prices.get("FERTILIZER", 100),
                    )
                )

        # 2e. Build Pasture / Coop
        geese_held = me.shed.get("GOOSE", 0) + sum(inv.get("GOOSE", 0) for inv in me.inventories)
        cows_held = me.shed.get("COW", 0) + sum(inv.get("COW", 0) for inv in me.inventories)
        sheep_held = me.shed.get("SHEEP", 0) + sum(inv.get("SHEEP", 0) for inv in me.inventories)

        unoccupied_coops = [t for t in state.get_animal_structures() if t.animal and t.animal.kind == "COOP" and not t.animal.is_occupied]
        unoccupied_pastures = [t for t in state.get_animal_structures() if t.animal and t.animal.kind == "PASTURE" and not t.animal.is_occupied]

        if geese_held > len(unoccupied_coops) and empty_tiles:
            tasks.append(
                Task(
                    task_id=next_id("BUILD_COOP"),
                    task_type="BUILD_COOP",
                    position=empty_tiles[0].pos,
                    urgency=0.8,
                    expected_future_profit=400.0,
                )
            )

        if (cows_held + sheep_held) > len(unoccupied_pastures) and empty_tiles:
            target_tile = empty_tiles[1] if len(empty_tiles) > 1 else empty_tiles[0]
            tasks.append(
                Task(
                    task_id=next_id("BUILD_PASTURE"),
                    task_type="BUILD_PASTURE",
                    position=target_tile.pos,
                    urgency=0.8,
                    expected_future_profit=600.0,
                )
            )

        # 2f. Pickup Animals from Shed
        if is_shed_adjacent(me.farmer_pos):
            if me.shed.get("GOOSE", 0) > 0 and unoccupied_coops:
                tasks.append(
                    Task(
                        task_id=next_id("PICKUP_GOOSE"),
                        task_type="PICKUP_GOOSE",
                        position=me.farmer_pos,
                        urgency=0.85,
                        args=["GOOSE", 1],
                    )
                )
            if me.shed.get("COW", 0) > 0 and unoccupied_pastures:
                tasks.append(
                    Task(
                        task_id=next_id("PICKUP_COW"),
                        task_type="PICKUP_COW",
                        position=me.farmer_pos,
                        urgency=0.85,
                        args=["COW", 1],
                    )
                )
            if me.shed.get("SHEEP", 0) > 0 and unoccupied_pastures:
                tasks.append(
                    Task(
                        task_id=next_id("PICKUP_SHEEP"),
                        task_type="PICKUP_SHEEP",
                        position=me.farmer_pos,
                        urgency=0.85,
                        args=["SHEEP", 1],
                    )
                )

        # 2g. Place Animals on Empty Structures
        for worker_id, inv in enumerate(me.inventories):
            if inv.get("GOOSE", 0) > 0 and unoccupied_coops:
                tasks.append(
                    Task(
                        task_id=next_id("PLACE_GOOSE"),
                        task_type="PLACE_GOOSE",
                        position=unoccupied_coops[0].pos,
                        urgency=0.9,
                        args=["GOOSE"],
                    )
                )
            if inv.get("COW", 0) > 0 and unoccupied_pastures:
                tasks.append(
                    Task(
                        task_id=next_id("PLACE_COW"),
                        task_type="PLACE_COW",
                        position=unoccupied_pastures[0].pos,
                        urgency=0.9,
                        args=["COW"],
                    )
                )
            if inv.get("SHEEP", 0) > 0 and unoccupied_pastures:
                tasks.append(
                    Task(
                        task_id=next_id("PLACE_SHEEP"),
                        task_type="PLACE_SHEEP",
                        position=unoccupied_pastures[0].pos,
                        urgency=0.9,
                        args=["SHEEP"],
                    )
                )

        # ----------------------------------------------------------------------
        # 3. TERRAIN TASKS (REMOVE WEED)
        # ----------------------------------------------------------------------
        for tile in state.get_weeds():
            tasks.append(
                Task(
                    task_id=next_id("REMOVE_WEED"),
                    task_type="REMOVE_WEED",
                    position=tile.pos,
                    urgency=0.4,
                    estimated_profit=0.0,
                )
            )

        return tasks
