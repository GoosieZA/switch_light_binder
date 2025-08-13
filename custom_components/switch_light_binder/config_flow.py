from __future__ import annotations

import logging
from typing import Any

import voluptuous as vol

from homeassistant import config_entries
from homeassistant.core import HomeAssistant, callback
from homeassistant.data_entry_flow import FlowResult
from homeassistant.helpers import selector
from homeassistant.helpers.entity_registry import async_get

from .const import DOMAIN

_LOGGER = logging.getLogger(__name__)


class SwitchLightBinderConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):

    VERSION = 1

    async def async_step_user(
        self, user_input: dict[str, Any] | None = None
    ) -> FlowResult:
        errors: dict[str, str] = {}

        if user_input is not None:
            await self.async_set_unique_id(DOMAIN)
            self._abort_if_unique_id_configured()

            return self.async_create_entry(
                title="Switch Light Binder",
                data=user_input,
            )

        schema = vol.Schema({
            vol.Optional("name", default="Switch Light Binder"): str,
        })

        return self.async_show_form(
            step_id="user",
            data_schema=schema,
            errors=errors,
        )

    async def async_step_import(self, user_input: dict[str, Any]) -> FlowResult:
        return await self.async_step_user(user_input)

    @staticmethod
    @callback
    def async_get_options_flow(config_entry):
        return SwitchLightBinderOptionsFlow(config_entry)


class SwitchLightBinderOptionsFlow(config_entries.OptionsFlow):

    def __init__(self, config_entry):
        self.config_entry = config_entry
        self._current_bindings = {}
        self._light_entities = []
        self._switch_entities = []

    async def async_step_init(self, user_input=None):
        coordinator = self.hass.data[DOMAIN][self.config_entry.entry_id]
        self._current_bindings = coordinator.get_bindings()
        
        entity_registry = async_get(self.hass)
        all_entities = entity_registry.entities
        
        self._light_entities = [
            entity_id for entity_id in all_entities
            if entity_id.startswith("light.")
        ]
        self._switch_entities = [
            entity_id for entity_id in all_entities
            if entity_id.startswith("switch.")
        ]

        return self.async_show_menu(
            step_id="init",
            menu_options=["add_binding", "manage_bindings", "remove_binding"]
        )

    async def async_step_add_binding(self, user_input=None):
        errors = {}

        if user_input is not None:
            light_id = user_input["light_entity_id"]
            switch_ids = user_input["switch_entity_ids"]
            
            try:
                coordinator = self.hass.data[DOMAIN][self.config_entry.entry_id]
                await coordinator.add_binding(light_id, switch_ids)
                return self.async_create_entry(title="", data={})
            except Exception as err:
                errors["base"] = "add_failed"
                _LOGGER.error("Failed to add binding: %s", err)

        schema = vol.Schema({
            vol.Required("light_entity_id"): selector.EntitySelector(
                selector.EntitySelectorConfig(domain="light")
            ),
            vol.Required("switch_entity_ids"): selector.EntitySelector(
                selector.EntitySelectorConfig(domain="switch", multiple=True)
            ),
        })

        return self.async_show_form(
            step_id="add_binding",
            data_schema=schema,
            errors=errors,
        )

    async def async_step_manage_bindings(self, user_input=None):
        if not self._current_bindings:
            return self.async_show_form(
                step_id="manage_bindings",
                description_placeholders={"message": "No bindings configured yet."},
            )

        binding_info = []
        for light_id, switch_ids in self._current_bindings.items():
            binding_info.append(f"Light: {light_id}")
            for switch_id in switch_ids:
                binding_info.append(f"  ↳ Switch: {switch_id}")
            binding_info.append("")

        return self.async_show_form(
            step_id="manage_bindings",
            description_placeholders={"bindings": "\n".join(binding_info)},
        )

    async def async_step_remove_binding(self, user_input=None):
        errors = {}

        if not self._current_bindings:
            return self.async_show_form(
                step_id="remove_binding",
                description_placeholders={"message": "No bindings to remove."},
            )

        if user_input is not None:
            light_id = user_input["light_entity_id"]
            switch_ids = user_input.get("switch_entity_ids")
            
            try:
                coordinator = self.hass.data[DOMAIN][self.config_entry.entry_id]
                await coordinator.remove_binding(light_id, switch_ids)
                return self.async_create_entry(title="", data={})
            except Exception as err:
                errors["base"] = "remove_failed"
                _LOGGER.error("Failed to remove binding: %s", err)

        light_options = list(self._current_bindings.keys())
        
        schema = vol.Schema({
            vol.Required("light_entity_id"): selector.SelectSelector(
                selector.SelectSelectorConfig(options=light_options)
            ),
            vol.Optional("switch_entity_ids"): selector.EntitySelector(
                selector.EntitySelectorConfig(domain="switch", multiple=True)
            ),
        })

        return self.async_show_form(
            step_id="remove_binding",
            data_schema=schema,
            errors=errors,
        )
