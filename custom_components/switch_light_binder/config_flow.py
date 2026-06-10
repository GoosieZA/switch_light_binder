"""Config flow for the Switch Light Binder integration."""

from __future__ import annotations

from typing import Any

import voluptuous as vol
from homeassistant.config_entries import (
    ConfigEntry,
    ConfigFlow,
    ConfigFlowResult,
    OptionsFlow,
)
from homeassistant.const import CONF_NAME
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers import selector

from .const import CONF_LIGHT, CONF_SWITCHES, DOMAIN

LIGHT_SELECTOR = selector.EntitySelector(selector.EntitySelectorConfig(domain="light"))
SWITCHES_SELECTOR = selector.EntitySelector(
    selector.EntitySelectorConfig(domain="switch", multiple=True)
)


def _validate_binding(
    hass: HomeAssistant,
    light_entity_id: str,
    switch_entity_ids: list[str],
    exclude_entry_id: str | None = None,
) -> dict[str, str]:
    """Check the binding does not overlap with an existing one."""
    errors: dict[str, str] = {}
    if not switch_entity_ids:
        errors[CONF_SWITCHES] = "no_switches"
        return errors

    ent_reg = er.async_get(hass)
    for switch_id in switch_entity_ids:
        registry_entry = ent_reg.async_get(switch_id)
        if registry_entry is not None and registry_entry.platform == DOMAIN:
            # Binding a binding's own Enabled switch would let one binding
            # pause another (or itself) mid-sync.
            errors[CONF_SWITCHES] = "own_switch"
            return errors

    for entry in hass.config_entries.async_entries(DOMAIN):
        if entry.entry_id == exclude_entry_id:
            continue
        if entry.options.get(CONF_LIGHT) == light_entity_id:
            errors[CONF_LIGHT] = "light_already_bound"
        bound_switches = set(entry.options.get(CONF_SWITCHES, []))
        if bound_switches & set(switch_entity_ids):
            errors[CONF_SWITCHES] = "switch_already_bound"
    return errors


def _suggest_title(hass: HomeAssistant, light_entity_id: str) -> str:
    """Derive a binding title from the light's friendly name."""
    state = hass.states.get(light_entity_id)
    if state is not None and state.name:
        return state.name
    return light_entity_id.split(".", 1)[1].replace("_", " ").title()


class SwitchLightBinderConfigFlow(ConfigFlow, domain=DOMAIN):
    """Create a new binding. Each binding is its own config entry."""

    VERSION = 2

    async def async_step_user(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Handle a binding created from the UI."""
        errors: dict[str, str] = {}

        if user_input is not None:
            light = user_input[CONF_LIGHT]
            switches = user_input[CONF_SWITCHES]
            errors = _validate_binding(self.hass, light, switches)
            if not errors:
                title = user_input.get(CONF_NAME) or _suggest_title(self.hass, light)
                return self.async_create_entry(
                    title=title,
                    data={},
                    options={CONF_LIGHT: light, CONF_SWITCHES: switches},
                )

        schema = vol.Schema(
            {
                vol.Optional(CONF_NAME): selector.TextSelector(),
                vol.Required(CONF_LIGHT): LIGHT_SELECTOR,
                vol.Required(CONF_SWITCHES): SWITCHES_SELECTOR,
            }
        )
        return self.async_show_form(
            step_id="user",
            data_schema=self.add_suggested_values_to_schema(schema, user_input),
            errors=errors,
        )

    async def async_step_import(self, import_data: dict[str, Any]) -> ConfigFlowResult:
        """Handle a binding imported from the v1 storage file."""
        light = import_data[CONF_LIGHT]
        switches = import_data[CONF_SWITCHES]
        if _validate_binding(self.hass, light, switches):
            return self.async_abort(reason="already_configured")
        return self.async_create_entry(
            title=_suggest_title(self.hass, light),
            data={},
            options={CONF_LIGHT: light, CONF_SWITCHES: switches},
        )

    @staticmethod
    @callback
    def async_get_options_flow(config_entry: ConfigEntry) -> OptionsFlow:
        """Return the options flow used to edit a binding."""
        return SwitchLightBinderOptionsFlow()


class SwitchLightBinderOptionsFlow(OptionsFlow):
    """Edit the light and switches of an existing binding."""

    async def async_step_init(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Show the edit form pre-filled with the current binding."""
        errors: dict[str, str] = {}

        if user_input is not None:
            errors = _validate_binding(
                self.hass,
                user_input[CONF_LIGHT],
                user_input[CONF_SWITCHES],
                exclude_entry_id=self.config_entry.entry_id,
            )
            if not errors:
                return self.async_create_entry(title="", data=user_input)

        schema = vol.Schema(
            {
                vol.Required(CONF_LIGHT): LIGHT_SELECTOR,
                vol.Required(CONF_SWITCHES): SWITCHES_SELECTOR,
            }
        )
        return self.async_show_form(
            step_id="init",
            data_schema=self.add_suggested_values_to_schema(
                schema, user_input or self.config_entry.options
            ),
            errors=errors,
        )
