"""The Switch Light Binder integration."""

from __future__ import annotations

import logging

from homeassistant.config_entries import SOURCE_IMPORT, ConfigEntry
from homeassistant.const import Platform
from homeassistant.core import Event, HomeAssistant, callback
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers.event import async_track_entity_registry_updated_event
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
    binder.async_start()
    entry.async_on_unload(binder.async_stop)
    entry.async_on_unload(entry.add_update_listener(_async_update_listener))
    entry.async_on_unload(
        async_track_entity_registry_updated_event(
            hass, binder.entity_ids, _renamed_entity_handler(hass, entry)
        )
    )

    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)

    # The Enabled entity normally activates the binder after restoring its
    # state. If the user disabled that entity in the registry, it never gets
    # added, so activate the binder here instead.
    ent_reg = er.async_get(hass)
    enabled_entity_id = ent_reg.async_get_entity_id(
        "switch", DOMAIN, f"{entry.entry_id}_enabled"
    )
    registry_entry = ent_reg.async_get(enabled_entity_id) if enabled_entity_id else None
    if registry_entry is not None and registry_entry.disabled_by is not None:
        binder.set_enabled(True)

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


def _renamed_entity_handler(hass: HomeAssistant, entry: ConfigEntry):
    """Build a handler that follows entity_id renames of bound entities."""

    @callback
    def _handle(event: Event) -> None:
        if event.data["action"] != "update" or "old_entity_id" not in event.data:
            return
        old_id = event.data["old_entity_id"]
        new_id = event.data["entity_id"]
        options = dict(entry.options)
        if options[CONF_LIGHT] == old_id:
            options[CONF_LIGHT] = new_id
        options[CONF_SWITCHES] = [
            new_id if entity_id == old_id else entity_id
            for entity_id in options[CONF_SWITCHES]
        ]
        _LOGGER.info(
            "Updating binding %s: %s renamed to %s", entry.title, old_id, new_id
        )
        # Triggers the update listener, which reloads with the new ids.
        hass.config_entries.async_update_entry(entry, options=options)

    return _handle


async def _async_migrate_legacy_entry(hass: HomeAssistant, entry: ConfigEntry) -> None:
    """Convert v1 storage-file bindings into per-binding config entries."""
    store: Store = Store(hass, LEGACY_STORAGE_VERSION, LEGACY_STORAGE_KEY)
    stored = await store.async_load() or {}
    bindings: dict[str, list[str]] = stored.get(LEGACY_CONF_BINDINGS, {})

    for light_entity_id, switch_entity_ids in bindings.items():
        if not switch_entity_ids:
            _LOGGER.warning(
                "Skipping v1 binding for %s: it has no switches", light_entity_id
            )
            continue
        _LOGGER.info(
            "Migrating v1 binding %s -> %s to a config entry",
            light_entity_id,
            switch_entity_ids,
        )
        await hass.config_entries.flow.async_init(
            DOMAIN,
            context={"source": SOURCE_IMPORT},
            data={
                CONF_LIGHT: light_entity_id,
                CONF_SWITCHES: switch_entity_ids,
            },
        )

    # Only drop the v1 storage once every binding has its own entry.
    await store.async_remove()
    hass.async_create_task(hass.config_entries.async_remove(entry.entry_id))
