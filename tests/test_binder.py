"""Tests for binding synchronization behavior."""

from __future__ import annotations

from homeassistant.const import STATE_OFF, STATE_ON
from homeassistant.core import Context, HomeAssistant, State
from pytest_homeassistant_custom_component.common import (
    MockConfigEntry,
    MockToggleEntity,
    mock_restore_cache,
)

from custom_components.switch_light_binder.const import (
    CONF_LIGHT,
    CONF_SWITCHES,
    DOMAIN,
)

LIGHT = "light.kitchen"
SWITCH_A = "switch.kitchen_a"
SWITCH_B = "switch.kitchen_b"
ENABLED_ENTITY = "switch.kitchen_enabled"


def press(entity: MockToggleEntity, state: str) -> None:
    """Simulate an independent physical press on a mock switch.

    A fresh context mimics a device-originated update; without it the
    entity would reuse the binder's own service-call context and the
    event would (correctly) be suppressed as an echo.
    """
    entity._state = state
    entity.async_set_context(Context())
    entity.async_write_ha_state()


async def setup_binding(hass: HomeAssistant) -> MockConfigEntry:
    """Create and set up a kitchen binding with two switches."""
    entry = MockConfigEntry(
        domain=DOMAIN,
        version=2,
        title="Kitchen",
        options={CONF_LIGHT: LIGHT, CONF_SWITCHES: [SWITCH_A, SWITCH_B]},
    )
    entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()
    return entry


async def test_initial_sync_follows_light(
    hass: HomeAssistant, switch_entities: list[MockToggleEntity]
) -> None:
    """On setup, switches are driven to the light's current state."""
    hass.states.async_set(LIGHT, STATE_ON)

    await setup_binding(hass)

    assert hass.states.get(SWITCH_A).state == STATE_ON
    assert hass.states.get(SWITCH_B).state == STATE_ON


async def test_light_change_syncs_switches(
    hass: HomeAssistant, switch_entities: list[MockToggleEntity]
) -> None:
    """Turning the light off turns every bound switch off."""
    hass.states.async_set(LIGHT, STATE_ON)
    await setup_binding(hass)
    assert hass.states.get(SWITCH_A).state == STATE_ON

    hass.states.async_set(LIGHT, STATE_OFF)
    await hass.async_block_till_done()

    assert hass.states.get(SWITCH_A).state == STATE_OFF
    assert hass.states.get(SWITCH_B).state == STATE_OFF


async def test_switch_change_syncs_light_and_other_switches(
    hass: HomeAssistant, switch_entities: list[MockToggleEntity]
) -> None:
    """Toggling one switch drives the light and the other switches."""
    hass.states.async_set(LIGHT, STATE_OFF)
    await setup_binding(hass)

    press(switch_entities[0], STATE_ON)
    await hass.async_block_till_done()

    assert hass.states.get(LIGHT).state == STATE_ON
    assert hass.states.get(SWITCH_B).state == STATE_ON


async def test_attribute_only_change_is_ignored(
    hass: HomeAssistant, switch_entities: list[MockToggleEntity]
) -> None:
    """Brightness-style attribute updates do not trigger service calls."""
    hass.states.async_set(LIGHT, STATE_ON)
    await setup_binding(hass)
    for entity in switch_entities:
        entity.calls.clear()

    hass.states.async_set(LIGHT, STATE_ON, {"brightness": 128})
    await hass.async_block_till_done()

    assert not [call for call in switch_entities[0].calls if call[0] == "turn_off"]
    assert not [call for call in switch_entities[1].calls if call[0] == "turn_off"]


async def test_enabled_switch_pauses_and_resumes(
    hass: HomeAssistant, switch_entities: list[MockToggleEntity]
) -> None:
    """Turning the Enabled entity off stops syncing; on re-syncs."""
    hass.states.async_set(LIGHT, STATE_OFF)
    await setup_binding(hass)
    assert hass.states.get(ENABLED_ENTITY).state == STATE_ON

    await hass.services.async_call(
        "switch", "turn_off", {"entity_id": ENABLED_ENTITY}, blocking=True
    )
    hass.states.async_set(LIGHT, STATE_ON)
    await hass.async_block_till_done()
    assert hass.states.get(SWITCH_A).state == STATE_OFF

    await hass.services.async_call(
        "switch", "turn_on", {"entity_id": ENABLED_ENTITY}, blocking=True
    )
    await hass.async_block_till_done()
    assert hass.states.get(SWITCH_A).state == STATE_ON
    assert hass.states.get(SWITCH_B).state == STATE_ON


async def test_rapid_toggle_with_slow_light_converges(
    hass: HomeAssistant, switch_entities: list[MockToggleEntity]
) -> None:
    """A slow light confirming late must not leave the binding desynced.

    The light's services record calls without updating state, simulating a
    device that has not confirmed yet. The binder must still command the
    light on the second toggle instead of trusting the stale state machine.
    """
    light_calls: list[str] = []

    async def slow_light(call) -> None:
        light_calls.append(call.service)

    hass.services.async_register("light", "turn_on", slow_light)
    hass.services.async_register("light", "turn_off", slow_light)
    hass.states.async_set(LIGHT, STATE_OFF)
    await setup_binding(hass)
    light_calls.clear()

    press(switch_entities[0], STATE_ON)
    await hass.async_block_till_done()
    press(switch_entities[0], STATE_OFF)
    await hass.async_block_till_done()

    assert light_calls == ["turn_on", "turn_off"]


async def test_stale_entity_appearing_does_not_drive_binding(
    hass: HomeAssistant, switch_entities: list[MockToggleEntity]
) -> None:
    """An entity appearing with a stale ON state is realigned, not followed."""
    hass.states.async_set(LIGHT, STATE_OFF)
    await setup_binding(hass)

    # Simulate a switch that reconnects and restores a stale ON state.
    hass.states.async_set(SWITCH_A, "unavailable")
    await hass.async_block_till_done()
    hass.states.async_set(SWITCH_A, STATE_ON)
    await hass.async_block_till_done()

    assert hass.states.get(LIGHT).state == STATE_OFF
    assert hass.states.get(SWITCH_A).state == STATE_OFF


async def test_entity_rename_updates_binding(
    hass: HomeAssistant, switch_entities: list[MockToggleEntity]
) -> None:
    """Renaming a bound entity in the registry updates the config entry."""
    hass.states.async_set(LIGHT, STATE_OFF)
    entry = await setup_binding(hass)

    hass.bus.async_fire(
        "entity_registry_updated",
        {
            "action": "update",
            "entity_id": "switch.kitchen_a_renamed",
            "old_entity_id": SWITCH_A,
            "changes": {"entity_id": SWITCH_A},
        },
    )
    await hass.async_block_till_done()

    assert entry.options[CONF_SWITCHES] == ["switch.kitchen_a_renamed", SWITCH_B]


async def test_paused_binding_does_not_sync_at_startup(
    hass: HomeAssistant, switch_entities: list[MockToggleEntity]
) -> None:
    """A binding paused before a restart stays paused and does not sync."""
    mock_restore_cache(hass, [State(ENABLED_ENTITY, STATE_OFF)])
    hass.states.async_set(LIGHT, STATE_ON)

    await setup_binding(hass)

    assert hass.states.get(ENABLED_ENTITY).state == STATE_OFF
    assert hass.states.get(SWITCH_A).state == STATE_OFF
    assert hass.states.get(SWITCH_B).state == STATE_OFF


async def test_sync_service(
    hass: HomeAssistant, switch_entities: list[MockToggleEntity]
) -> None:
    """The sync service realigns switches with the light."""
    hass.states.async_set(LIGHT, STATE_ON)
    entry = await setup_binding(hass)
    assert hass.states.get(SWITCH_A).state == STATE_ON

    # Knock a switch out of sync while the binder is paused.
    entry.runtime_data.enabled = False
    press(switch_entities[0], STATE_OFF)
    await hass.async_block_till_done()
    entry.runtime_data.enabled = True
    assert hass.states.get(SWITCH_A).state == STATE_OFF

    await hass.services.async_call(
        DOMAIN, "sync", {"entity_id": ENABLED_ENTITY}, blocking=True
    )
    await hass.async_block_till_done()

    assert hass.states.get(SWITCH_A).state == STATE_ON


async def test_legacy_entry_is_migrated(
    hass: HomeAssistant, mock_light_services: None, hass_storage: dict
) -> None:
    """A v1 entry plus storage file becomes per-binding entries."""
    hass_storage["switch_light_binder_bindings"] = {
        "version": 1,
        "data": {
            "bindings": {
                LIGHT: [SWITCH_A, SWITCH_B],
                "light.hallway": ["switch.hall_a"],
            }
        },
    }
    hass.states.async_set(LIGHT, STATE_OFF)
    hass.states.async_set("light.hallway", STATE_OFF)

    legacy = MockConfigEntry(
        domain=DOMAIN,
        version=1,
        title="Switch Light Binder",
        unique_id=DOMAIN,
        data={"name": "Switch Light Binder"},
    )
    legacy.add_to_hass(hass)
    # The return value is not asserted: the legacy entry removes itself
    # during its own setup, so HA reports it as not loaded by design.
    await hass.config_entries.async_setup(legacy.entry_id)
    await hass.async_block_till_done()

    entries = hass.config_entries.async_entries(DOMAIN)
    assert legacy not in entries
    assert len(entries) == 2
    bindings = {
        entry.options[CONF_LIGHT]: entry.options[CONF_SWITCHES] for entry in entries
    }
    assert bindings == {
        LIGHT: [SWITCH_A, SWITCH_B],
        "light.hallway": ["switch.hall_a"],
    }
    assert "switch_light_binder_bindings" not in hass_storage
