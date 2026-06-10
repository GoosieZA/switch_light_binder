"""Tests for the Switch Light Binder config and options flows."""

from __future__ import annotations

from homeassistant import config_entries
from homeassistant.core import HomeAssistant
from homeassistant.data_entry_flow import FlowResultType
from pytest_homeassistant_custom_component.common import MockConfigEntry

from custom_components.switch_light_binder.const import (
    CONF_LIGHT,
    CONF_SWITCHES,
    DOMAIN,
)


async def test_user_flow_creates_binding(hass: HomeAssistant) -> None:
    """A completed user flow creates one entry per binding."""
    hass.states.async_set("light.kitchen", "off", {"friendly_name": "Kitchen"})

    result = await hass.config_entries.flow.async_init(
        DOMAIN, context={"source": config_entries.SOURCE_USER}
    )
    assert result["type"] is FlowResultType.FORM
    assert result["errors"] == {}

    result = await hass.config_entries.flow.async_configure(
        result["flow_id"],
        {
            CONF_LIGHT: "light.kitchen",
            CONF_SWITCHES: ["switch.kitchen_a", "switch.kitchen_b"],
        },
    )
    assert result["type"] is FlowResultType.CREATE_ENTRY
    assert result["title"] == "Kitchen"
    assert result["options"] == {
        CONF_LIGHT: "light.kitchen",
        CONF_SWITCHES: ["switch.kitchen_a", "switch.kitchen_b"],
    }


async def test_user_flow_custom_name(hass: HomeAssistant) -> None:
    """An explicit name overrides the derived title."""
    result = await hass.config_entries.flow.async_init(
        DOMAIN, context={"source": config_entries.SOURCE_USER}
    )
    result = await hass.config_entries.flow.async_configure(
        result["flow_id"],
        {
            "name": "Hallway 3-way",
            CONF_LIGHT: "light.hallway",
            CONF_SWITCHES: ["switch.hall_a"],
        },
    )
    assert result["type"] is FlowResultType.CREATE_ENTRY
    assert result["title"] == "Hallway 3-way"


async def test_user_flow_rejects_duplicates(hass: HomeAssistant) -> None:
    """A light or switch already in a binding cannot be bound again."""
    MockConfigEntry(
        domain=DOMAIN,
        version=2,
        options={CONF_LIGHT: "light.kitchen", CONF_SWITCHES: ["switch.kitchen_a"]},
    ).add_to_hass(hass)

    result = await hass.config_entries.flow.async_init(
        DOMAIN, context={"source": config_entries.SOURCE_USER}
    )
    result = await hass.config_entries.flow.async_configure(
        result["flow_id"],
        {CONF_LIGHT: "light.kitchen", CONF_SWITCHES: ["switch.other"]},
    )
    assert result["type"] is FlowResultType.FORM
    assert result["errors"] == {CONF_LIGHT: "light_already_bound"}

    result = await hass.config_entries.flow.async_configure(
        result["flow_id"],
        {CONF_LIGHT: "light.other", CONF_SWITCHES: ["switch.kitchen_a"]},
    )
    assert result["type"] is FlowResultType.FORM
    assert result["errors"] == {CONF_SWITCHES: "switch_already_bound"}


async def test_user_flow_rejects_own_enabled_switch(
    hass: HomeAssistant, mock_light_services: None
) -> None:
    """The Enabled switch of an existing binding cannot be bound."""
    entry = MockConfigEntry(
        domain=DOMAIN,
        version=2,
        title="Kitchen",
        options={CONF_LIGHT: "light.kitchen", CONF_SWITCHES: ["switch.kitchen_a"]},
    )
    entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()
    assert hass.states.get("switch.kitchen_enabled") is not None

    result = await hass.config_entries.flow.async_init(
        DOMAIN, context={"source": config_entries.SOURCE_USER}
    )
    result = await hass.config_entries.flow.async_configure(
        result["flow_id"],
        {CONF_LIGHT: "light.other", CONF_SWITCHES: ["switch.kitchen_enabled"]},
    )
    assert result["type"] is FlowResultType.FORM
    assert result["errors"] == {CONF_SWITCHES: "own_switch"}


async def test_options_flow_edits_binding(
    hass: HomeAssistant, mock_light_services: None
) -> None:
    """The options flow replaces the light and switches of a binding."""
    entry = MockConfigEntry(
        domain=DOMAIN,
        version=2,
        title="Kitchen",
        options={CONF_LIGHT: "light.kitchen", CONF_SWITCHES: ["switch.kitchen_a"]},
    )
    entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()

    result = await hass.config_entries.options.async_init(entry.entry_id)
    assert result["type"] is FlowResultType.FORM

    result = await hass.config_entries.options.async_configure(
        result["flow_id"],
        {
            CONF_LIGHT: "light.kitchen",
            CONF_SWITCHES: ["switch.kitchen_a", "switch.kitchen_b"],
        },
    )
    await hass.async_block_till_done()
    assert result["type"] is FlowResultType.CREATE_ENTRY
    assert entry.options[CONF_SWITCHES] == ["switch.kitchen_a", "switch.kitchen_b"]
