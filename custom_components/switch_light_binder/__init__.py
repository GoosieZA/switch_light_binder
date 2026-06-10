"""The Switch Light Binder integration."""

from __future__ import annotations

import logging

from homeassistant.config_entries import SOURCE_IMPORT, ConfigEntry
from homeassistant.const import Platform
from homeassistant.core import HomeAssistant
from homeassistant.helpers.storage import Store

from .binder import SwitchLightBinder
from .const import (
    CONF_LIGHT,
    CONF_SWITCHES,
    DOMAIN,
    LEGACY_CONF_BINDINGS,
    LEGACY_STORAGE_KEY,
    LEGACY_STORAGE_VERSION,
)

_LOGGER = logging.getLogger(__name__)

PLATFORMS: list[Platform] = [Platform.SWITCH]

type SwitchLightBinderConfigEntry = ConfigEntry[SwitchLightBinder]


async def async_setup_entry(
    hass: HomeAssistant, entry: SwitchLightBinderConfigEntry
) -> bool:
    """Set up a binding from a config entry."""
    if CONF_LIGHT not in entry.options:
        # v1 stored all bindings in a single entry plus a storage file.
        await _async_migrate_legacy_entry(hass, entry)
        return True

    binder = SwitchLightBinder(
        hass, entry.options[CONF_LIGHT], entry.options[CONF_SWITCHES]
    )
    entry.runtime_data = binder
    await binder.async_start()
    entry.async_on_unload(binder.async_stop)
    entry.async_on_unload(entry.add_update_listener(_async_update_listener))

    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    return True


async def async_unload_entry(
    hass: HomeAssistant, entry: SwitchLightBinderConfigEntry
) -> bool:
    """Unload a binding."""
    if CONF_LIGHT not in entry.options:
        return True
    return await hass.config_entries.async_unload_platforms(entry, PLATFORMS)


async def async_migrate_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Migrate a config entry to the current version."""
    if entry.version == 1:
        # The real migration happens in async_setup_entry, which replaces
        # the v1 entry with one entry per stored binding.
        hass.config_entries.async_update_entry(entry, version=2)
    return True


async def _async_update_listener(
    hass: HomeAssistant, entry: SwitchLightBinderConfigEntry
) -> None:
    """Reload the binding when its options change."""
    await hass.config_entries.async_reload(entry.entry_id)


async def _async_migrate_legacy_entry(hass: HomeAssistant, entry: ConfigEntry) -> None:
    """Convert v1 storage-file bindings into per-binding config entries."""
    store: Store = Store(hass, LEGACY_STORAGE_VERSION, LEGACY_STORAGE_KEY)
    stored = await store.async_load() or {}
    bindings: dict[str, list[str]] = stored.get(LEGACY_CONF_BINDINGS, {})

    for light_entity_id, switch_entity_ids in bindings.items():
        _LOGGER.info(
            "Migrating v1 binding %s -> %s to a config entry",
            light_entity_id,
            switch_entity_ids,
        )
        hass.async_create_task(
            hass.config_entries.flow.async_init(
                DOMAIN,
                context={"source": SOURCE_IMPORT},
                data={
                    CONF_LIGHT: light_entity_id,
                    CONF_SWITCHES: switch_entity_ids,
                },
            )
        )

    await store.async_remove()
    hass.async_create_task(hass.config_entries.async_remove(entry.entry_id))
