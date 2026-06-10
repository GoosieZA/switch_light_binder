"""Shared fixtures for Switch Light Binder tests."""

from __future__ import annotations

import pytest
from homeassistant.const import STATE_OFF, STATE_ON
from homeassistant.core import HomeAssistant
from homeassistant.setup import async_setup_component
from pytest_homeassistant_custom_component.common import (
    MockToggleEntity,
    setup_test_component_platform,
)


@pytest.fixture(autouse=True)
def auto_enable_custom_integrations(enable_custom_integrations: None) -> None:
    """Enable loading custom integrations in all tests."""
    return


@pytest.fixture
def mock_light_services(hass: HomeAssistant) -> None:
    """Register light turn_on/turn_off services that update states.

    The light component is never loaded in these tests, so plain mock
    services stand in for it. States are written with the service call's
    context so the binder's echo suppression behaves like in real HA.
    """

    async def handle(call) -> None:
        entity_ids = call.data["entity_id"]
        if isinstance(entity_ids, str):
            entity_ids = [entity_ids]
        state = STATE_ON if call.service == "turn_on" else STATE_OFF
        for entity_id in entity_ids:
            hass.states.async_set(entity_id, state, context=call.context)

    hass.services.async_register("light", "turn_on", handle)
    hass.services.async_register("light", "turn_off", handle)


@pytest.fixture
async def switch_entities(
    hass: HomeAssistant, mock_light_services: None
) -> list[MockToggleEntity]:
    """Provide two real switch entities backed by a test platform."""
    entities = [
        MockToggleEntity("kitchen_a", STATE_OFF),
        MockToggleEntity("kitchen_b", STATE_OFF),
    ]
    setup_test_component_platform(hass, "switch", entities)
    assert await async_setup_component(hass, "switch", {"switch": {"platform": "test"}})
    await hass.async_block_till_done()
    return entities
