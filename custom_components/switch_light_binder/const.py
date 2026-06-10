"""Constants for the Switch Light Binder integration."""

from __future__ import annotations

DOMAIN = "switch_light_binder"

CONF_LIGHT = "light_entity_id"
CONF_SWITCHES = "switch_entity_ids"

DEFAULT_NAME = "Switch Light Binder"

SERVICE_SYNC = "sync"

# Storage used by v1 of this integration; only read for migration.
LEGACY_STORAGE_KEY = f"{DOMAIN}_bindings"
LEGACY_STORAGE_VERSION = 1
LEGACY_CONF_BINDINGS = "bindings"
