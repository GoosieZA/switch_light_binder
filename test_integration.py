import asyncio
import logging
from typing import Dict, List, Set

logging.basicConfig(level=logging.INFO)
_LOGGER = logging.getLogger(__name__)


class MockEntity:
    
    def __init__(self, entity_id: str, initial_state: str = "off"):
        self.entity_id = entity_id
        self.state = initial_state
        self._listeners: List[callable] = []
    
    def add_listener(self, callback):
        self._listeners.append(callback)
    
    async def set_state(self, new_state: str, triggered_by: str = "user"):
        if self.state != new_state:
            old_state = self.state
            self.state = new_state
            _LOGGER.info(f"{self.entity_id}: {old_state} -> {new_state} (triggered by {triggered_by})")
            
            for listener in self._listeners:
                await listener(self.entity_id, new_state, triggered_by)


class MockSwitchLightBinder:
    
    def __init__(self):
        self._bindings: Dict[str, List[str]] = {}
        self._reverse_bindings: Dict[str, str] = {}
        self._entities: Dict[str, MockEntity] = {}
        self._processing_changes: Set[str] = set()
    
    def add_entity(self, entity_id: str, initial_state: str = "off"):
        entity = MockEntity(entity_id, initial_state)
        entity.add_listener(self._handle_state_change)
        self._entities[entity_id] = entity
        return entity
    
    async def add_binding(self, light_entity_id: str, switch_entity_ids: List[str]):
        for switch_id in switch_entity_ids:
            await self._remove_switch_from_bindings(switch_id)
        
        if light_entity_id not in self._bindings:
            self._bindings[light_entity_id] = []
        
        for switch_id in switch_entity_ids:
            if switch_id not in self._bindings[light_entity_id]:
                self._bindings[light_entity_id].append(switch_id)
        
        self._build_reverse_bindings()
        
        light = self._entities.get(light_entity_id)
        if light:
            for switch_id in switch_entity_ids:
                switch = self._entities.get(switch_id)
                if switch and switch.state != light.state:
                    await switch.set_state(light.state, "sync")
        
        _LOGGER.info(f"Added binding: {light_entity_id} -> {switch_entity_ids}")
    
    def _build_reverse_bindings(self):
        self._reverse_bindings.clear()
        for light_id, switch_ids in self._bindings.items():
            for switch_id in switch_ids:
                self._reverse_bindings[switch_id] = light_id
    
    async def _remove_switch_from_bindings(self, switch_id: str):
        for light_id, switch_ids in list(self._bindings.items()):
            if switch_id in switch_ids:
                switch_ids.remove(switch_id)
                if not switch_ids:
                    del self._bindings[light_id]
    
    async def _handle_state_change(self, entity_id: str, new_state: str, triggered_by: str):
        if entity_id in self._processing_changes or triggered_by == "sync":
            return
        
        try:
            self._processing_changes.add(entity_id)
            
            if entity_id in self._bindings:
                await self._sync_switches_to_light(entity_id, new_state)
            elif entity_id in self._reverse_bindings:
                light_id = self._reverse_bindings[entity_id]
                await self._sync_light_and_switches(light_id, new_state, entity_id)
        finally:
            self._processing_changes.discard(entity_id)
    
    async def _sync_switches_to_light(self, light_id: str, light_state: str):
        switch_ids = self._bindings.get(light_id, [])
        for switch_id in switch_ids:
            if switch_id not in self._processing_changes:
                switch = self._entities.get(switch_id)
                if switch and switch.state != light_state:
                    await switch.set_state(light_state, "sync")
    
    async def _sync_light_and_switches(self, light_id: str, desired_state: str, triggering_switch: str):
        switch_ids = self._bindings.get(light_id, [])
        processing_entities = {light_id} | set(switch_ids)
        self._processing_changes.update(processing_entities)
        
        try:
            light = self._entities.get(light_id)
            if light and light.state != desired_state:
                await light.set_state(desired_state, "sync")
            
            for switch_id in switch_ids:
                if switch_id != triggering_switch:
                    switch = self._entities.get(switch_id)
                    if switch and switch.state != desired_state:
                        await switch.set_state(desired_state, "sync")
        finally:
            self._processing_changes.difference_update(processing_entities)
    
    def get_bindings(self):
        return self._bindings.copy()
    
    def print_status(self):
        print("\n=== Current Status ===")
        for entity_id, entity in self._entities.items():
            print(f"{entity_id}: {entity.state}")
        print("\n=== Bindings ===")
        for light_id, switch_ids in self._bindings.items():
            print(f"{light_id} -> {switch_ids}")
        print()


async def main():
    print("Switch Light Binder Test Script")
    print("================================\n")
    
    binder = MockSwitchLightBinder()
    
    kitchen_light = binder.add_entity("light.kitchen", "off")
    kitchen_switch1 = binder.add_entity("switch.kitchen_1", "off")
    kitchen_switch2 = binder.add_entity("switch.kitchen_2", "off")
    
    hallway_light = binder.add_entity("light.hallway", "on")
    hallway_switch1 = binder.add_entity("switch.hallway_1", "off")
    hallway_switch2 = binder.add_entity("switch.hallway_2", "off")
    hallway_switch3 = binder.add_entity("switch.hallway_3", "off")
    
    binder.print_status()
    
    print("TEST 1: Adding kitchen binding...")
    await binder.add_binding("light.kitchen", ["switch.kitchen_1", "switch.kitchen_2"])
    binder.print_status()
    
    print("TEST 2: Turning on kitchen light...")
    await kitchen_light.set_state("on")
    binder.print_status()
    
    print("TEST 3: Turning off kitchen switch 1...")
    await kitchen_switch1.set_state("off")
    binder.print_status()
    
    print("TEST 4: Adding hallway binding (3-way)...")
    await binder.add_binding("light.hallway", ["switch.hallway_1", "switch.hallway_2", "switch.hallway_3"])
    binder.print_status()
    
    print("TEST 5: Turning off hallway switch 2...")
    await hallway_switch2.set_state("off")
    binder.print_status()
    
    print("TEST 6: Turning on hallway switch 3...")
    await hallway_switch3.set_state("on")
    binder.print_status()
    
    print("All tests completed!")


if __name__ == "__main__":
    asyncio.run(main())
