from __future__ import annotations

import logging
from typing import Any

import voluptuous as vol

from homeassistant.config_entries import ConfigEntry
from homeassistant.const import Platform
from homeassistant.core import HomeAssistant, ServiceCall
from homeassistant.helpers import config_validation as cv
from homeassistant.helpers.typing import ConfigType

from .const import DOMAIN
from .coordinator import SwitchLightBinderCoordinator

_LOGGER = logging.getLogger(__name__)

PLATFORMS: list[Platform] = []

ADD_BINDING_SCHEMA = vol.Schema({
    vol.Required("light_entity_id"): cv.entity_id,
    vol.Required("switch_entity_ids"): vol.All(cv.ensure_list, [cv.entity_id]),
})

REMOVE_BINDING_SCHEMA = vol.Schema({
    vol.Required("light_entity_id"): cv.entity_id,
    vol.Optional("switch_entity_ids"): vol.All(cv.ensure_list, [cv.entity_id]),
})


async def async_setup(hass: HomeAssistant, config: ConfigType) -> bool:
    hass.data.setdefault(DOMAIN, {})
    return True


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    coordinator = SwitchLightBinderCoordinator(hass, entry)
    await coordinator.async_setup()
    
    hass.data[DOMAIN][entry.entry_id] = coordinator

    async def add_binding(call: ServiceCall) -> None:
        light_entity_id = call.data["light_entity_id"]
        switch_entity_ids = call.data["switch_entity_ids"]
        await coordinator.add_binding(light_entity_id, switch_entity_ids)

    async def remove_binding(call: ServiceCall) -> None:
        light_entity_id = call.data["light_entity_id"]
        switch_entity_ids = call.data.get("switch_entity_ids")
        await coordinator.remove_binding(light_entity_id, switch_entity_ids)

    hass.services.async_register(
        DOMAIN, "add_binding", add_binding, schema=ADD_BINDING_SCHEMA
    )
    hass.services.async_register(
        DOMAIN, "remove_binding", remove_binding, schema=REMOVE_BINDING_SCHEMA
    )

    return True


async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    coordinator = hass.data[DOMAIN].pop(entry.entry_id)
    await coordinator.async_unload()
    
    if not hass.data[DOMAIN]:
        hass.services.async_remove(DOMAIN, "add_binding")
        hass.services.async_remove(DOMAIN, "remove_binding")
    
    return True
