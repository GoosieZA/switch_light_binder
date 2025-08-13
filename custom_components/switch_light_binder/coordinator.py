from __future__ import annotations

import asyncio
import logging
from typing import Any

from homeassistant.config_entries import ConfigEntry
from homeassistant.const import STATE_OFF, STATE_ON
from homeassistant.core import Event, HomeAssistant, State, callback
from homeassistant.helpers.event import async_track_state_change_event
from homeassistant.helpers.storage import Store

from .const import CONF_BINDINGS, CONF_LIGHT_ENTITY_ID, CONF_SWITCH_ENTITY_IDS, DOMAIN

_LOGGER = logging.getLogger(__name__)

STORAGE_VERSION = 1
STORAGE_KEY = f"{DOMAIN}_bindings"


class SwitchLightBinderCoordinator:

    def __init__(self, hass: HomeAssistant, entry: ConfigEntry) -> None:
        self.hass = hass
        self.entry = entry
        self._bindings: dict[str, list[str]] = {}
        self._reverse_bindings: dict[str, str] = {}
        self._listeners: list[callable] = []
        self._store = Store(hass, STORAGE_VERSION, STORAGE_KEY)
        self._processing_changes: set[str] = set()

    async def async_setup(self) -> None:
        stored_data = await self._store.async_load()
        if stored_data and CONF_BINDINGS in stored_data:
            self._bindings = stored_data[CONF_BINDINGS]
            self._build_reverse_bindings()

        self._setup_listeners()
        await self._sync_all_bindings()

    async def async_unload(self) -> None:
        for remove_listener in self._listeners:
            remove_listener()
        self._listeners.clear()

    def _build_reverse_bindings(self) -> None:
        self._reverse_bindings.clear()
        for light_id, switch_ids in self._bindings.items():
            for switch_id in switch_ids:
                self._reverse_bindings[switch_id] = light_id

    def _setup_listeners(self) -> None:
        all_entity_ids = list(self._bindings.keys()) + list(self._reverse_bindings.keys())
        if all_entity_ids:
            listener = async_track_state_change_event(
                self.hass, all_entity_ids, self._handle_state_change
            )
            self._listeners.append(listener)

    @callback
    def _handle_state_change(self, event: Event) -> None:
        entity_id = event.data["entity_id"]
        new_state = event.data["new_state"]
        
        if not new_state or entity_id in self._processing_changes:
            return

        self.hass.async_create_task(self._sync_entity_change(entity_id, new_state))

    async def _sync_entity_change(self, entity_id: str, new_state: State) -> None:
        try:
            self._processing_changes.add(entity_id)
            
            if entity_id in self._bindings:
                await self._sync_switches_to_light(entity_id, new_state.state)
            elif entity_id in self._reverse_bindings:
                light_id = self._reverse_bindings[entity_id]
                await self._sync_light_and_switches(light_id, new_state.state, entity_id)
        finally:
            self._processing_changes.discard(entity_id)

    async def _sync_switches_to_light(self, light_id: str, light_state: str) -> None:
        switch_ids = self._bindings.get(light_id, [])
        for switch_id in switch_ids:
            if switch_id not in self._processing_changes:
                await self._set_entity_state(switch_id, light_state)

    async def _sync_light_and_switches(
        self, light_id: str, desired_state: str, triggering_switch: str
    ) -> None:
        switch_ids = self._bindings.get(light_id, [])
        processing_entities = {light_id} | set(switch_ids)
        self._processing_changes.update(processing_entities)
        
        try:
            await self._set_entity_state(light_id, desired_state)
            
            for switch_id in switch_ids:
                if switch_id != triggering_switch:
                    await self._set_entity_state(switch_id, desired_state)
        finally:
            self._processing_changes.difference_update(processing_entities)

    async def _set_entity_state(self, entity_id: str, desired_state: str) -> None:
        domain = entity_id.split(".")[0]
        service = "turn_on" if desired_state == STATE_ON else "turn_off"
        
        try:
            await self.hass.services.async_call(
                domain,
                service,
                {"entity_id": entity_id},
                blocking=True,
            )
            _LOGGER.debug("Set %s to %s", entity_id, desired_state)
        except Exception as err:
            _LOGGER.error("Failed to set %s to %s: %s", entity_id, desired_state, err)

    async def _sync_all_bindings(self) -> None:
        for light_id in self._bindings:
            light_state = self.hass.states.get(light_id)
            if light_state:
                await self._sync_switches_to_light(light_id, light_state.state)

    async def add_binding(self, light_entity_id: str, switch_entity_ids: list[str]) -> None:
        if not self.hass.states.get(light_entity_id):
            raise ValueError(f"Light entity {light_entity_id} not found")
        
        for switch_id in switch_entity_ids:
            if not self.hass.states.get(switch_id):
                raise ValueError(f"Switch entity {switch_id} not found")

        for switch_id in switch_entity_ids:
            await self._remove_switch_from_bindings(switch_id)

        if light_entity_id not in self._bindings:
            self._bindings[light_entity_id] = []
        
        for switch_id in switch_entity_ids:
            if switch_id not in self._bindings[light_entity_id]:
                self._bindings[light_entity_id].append(switch_id)

        self._build_reverse_bindings()
        await self._save_bindings()
        
        for remove_listener in self._listeners:
            remove_listener()
        self._listeners.clear()
        self._setup_listeners()

        light_state = self.hass.states.get(light_entity_id)
        if light_state:
            for switch_id in switch_entity_ids:
                await self._set_entity_state(switch_id, light_state.state)

        _LOGGER.info(
            "Added binding: %s -> %s", light_entity_id, switch_entity_ids
        )

    async def remove_binding(
        self, light_entity_id: str, switch_entity_ids: list[str] | None = None
    ) -> None:
        if light_entity_id not in self._bindings:
            return

        if switch_entity_ids is None:
            del self._bindings[light_entity_id]
        else:
            for switch_id in switch_entity_ids:
                if switch_id in self._bindings[light_entity_id]:
                    self._bindings[light_entity_id].remove(switch_id)
            
            if not self._bindings[light_entity_id]:
                del self._bindings[light_entity_id]

        self._build_reverse_bindings()
        await self._save_bindings()
        
        for remove_listener in self._listeners:
            remove_listener()
        self._listeners.clear()
        self._setup_listeners()

        _LOGGER.info("Removed binding for %s", light_entity_id)

    async def _remove_switch_from_bindings(self, switch_id: str) -> None:
        for light_id, switch_ids in list(self._bindings.items()):
            if switch_id in switch_ids:
                switch_ids.remove(switch_id)
                if not switch_ids:
                    del self._bindings[light_id]

    async def _save_bindings(self) -> None:
        await self._store.async_save({CONF_BINDINGS: self._bindings})

    def get_bindings(self) -> dict[str, list[str]]:
        return self._bindings.copy()
