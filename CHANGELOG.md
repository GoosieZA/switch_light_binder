# Changelog

## 2.0.0

Complete rework as a modern, UI-first helper integration.

### Added

- Each binding is now its own config entry: create, edit, rename, and delete bindings entirely from the UI (Settings → Devices & Services).
- Options flow to edit a binding's light and switches in place.
- An **Enabled** switch entity per binding to pause/resume syncing without deleting it; its state is restored across restarts.
- `switch_light_binder.sync` service to force the switches back in line with the light.
- Duplicate protection: a light can only have one binding, and a switch can only belong to one binding.
- Automatic migration of v1 bindings to the new per-entry format.
- Test suite (pytest-homeassistant-custom-component) and CI running tests, hassfest, and HACS validation.

### Changed

- Loop prevention now uses Home Assistant's context mechanism instead of an entity-id lock set, which is reliable under concurrent changes.
- Attribute-only updates (e.g. brightness) no longer trigger sync calls; entities already in the desired state are skipped.
- Integration type is now `helper`.

### Removed

- `add_binding` and `remove_binding` services (replaced by the UI; existing bindings migrate automatically).

## 1.0.0

- Initial release.
