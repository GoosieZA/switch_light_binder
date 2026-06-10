"""Switch platform exposing an enable/disable toggle per binding."""

from __future__ import annotations

from typing import Any

from homeassistant.components.switch import SwitchEntity
from homeassistant.const import STATE_OFF, EntityCategory
from homeassistant.core import HomeAssistant
from homeassistant.helpers import entity_platform
from homeassistant.helpers.device_registry import DeviceEntryType, DeviceInfo
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.restore_state import RestoreEntity

from . import SwitchLightBinderConfigEntry
from .binder import SwitchLightBinder
from .const import CONF_LIGHT, CONF_SWITCHES, DOMAIN, SERVICE_SYNC


async def async_setup_entry(
    hass: HomeAssistant,
    entry: SwitchLightBinderConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up the binding control switch for a config entry."""
    platform = entity_platform.async_get_current_platform()
    platform.async_register_entity_service(SERVICE_SYNC, None, "async_sync_binding")

    async_add_entities([BindingEnabledSwitch(entry, entry.runtime_data)])


class BindingEnabledSwitch(SwitchEntity, RestoreEntity):
    """Toggle that pauses or resumes a binding without deleting it."""

    _attr_has_entity_name = True
    _attr_translation_key = "binding_enabled"
    _attr_entity_category = EntityCategory.CONFIG
    _attr_should_poll = False

    def __init__(
        self, entry: SwitchLightBinderConfigEntry, binder: SwitchLightBinder
    ) -> None:
        self._binder = binder
        self._attr_unique_id = f"{entry.entry_id}_enabled"
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, entry.entry_id)},
            name=entry.title,
            manufacturer="Switch Light Binder",
            entry_type=DeviceEntryType.SERVICE,
        )

    async def async_added_to_hass(self) -> None:
        """Restore the previous enabled state, then run the initial sync.

        The binder starts paused; unless it was paused before the restart,
        enabling it here also schedules the initial sync from the light.
        """
        await super().async_added_to_hass()
        last_state = await self.async_get_last_state()
        if last_state is None or last_state.state != STATE_OFF:
            self._binder.set_enabled(True)

    @property
    def is_on(self) -> bool:
        """Return True when the binding is actively syncing."""
        return self._binder.enabled

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        """Expose the bound entities for visibility in the UI."""
        return {
            CONF_LIGHT: self._binder.light_entity_id,
            CONF_SWITCHES: self._binder.switch_entity_ids,
        }

    async def async_turn_on(self, **kwargs: Any) -> None:
        """Resume syncing; switches are realigned with the light."""
        self._binder.set_enabled(True)
        self.async_write_ha_state()

    async def async_turn_off(self, **kwargs: Any) -> None:
        """Pause syncing."""
        self._binder.set_enabled(False)
        self.async_write_ha_state()

    async def async_sync_binding(self) -> None:
        """Handle the switch_light_binder.sync service call."""
        await self._binder.async_sync_from_light()
