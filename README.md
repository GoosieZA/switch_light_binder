# Switch Light Binder

[![hacs_badge](https://img.shields.io/badge/HACS-Custom-41BDF5.svg)](https://github.com/hacs/integration)
[![Validate](https://github.com/GoosieZA/switch_light_binder/actions/workflows/validate.yaml/badge.svg)](https://github.com/GoosieZA/switch_light_binder/actions/workflows/validate.yaml)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

A Home Assistant helper integration that binds one or more switches to a light, recreating true 2-way (and multi-way) switching in software. Toggle any bound switch and the light follows; toggle the light and every switch follows — exactly like traditional multi-way electrical wiring.

Originally built to keep **Sonoff Switch Mates** in sync, but it works with any `switch` and `light` entities.

## Features

- **Fully UI-driven** — create, edit, and delete bindings from Settings → Devices & Services. No YAML, no service calls needed.
- **True multi-way switching** — bind 2, 3, or more switches to a single light; every member stays in sync.
- **Pause without deleting** — each binding gets an **Enabled** toggle entity, handy for automations or maintenance.
- **Robust loop prevention** — uses Home Assistant's context mechanism, so the binder never reacts to its own service calls.
- **Smart syncing** — entities already in the right state are left alone; brightness/attribute changes don't trigger pointless calls.
- **Survives restarts** — bindings are config entries; switches realign with the light when Home Assistant starts.

## Installation

### HACS (recommended)

1. In HACS, open **⋮ → Custom repositories**.
2. Add `https://github.com/GoosieZA/switch_light_binder` with category **Integration**.
3. Search for **Switch Light Binder**, download it, and restart Home Assistant.

### Manual

Copy `custom_components/switch_light_binder` into your Home Assistant `config/custom_components/` directory and restart Home Assistant.

## Usage

### Create a binding

1. Go to **Settings → Devices & Services → Add Integration**.
2. Search for **Switch Light Binder**.
3. Pick the light, select the switches to bind to it, optionally give the binding a name, and submit.

Each binding shows up as its own entry. Repeat for every light you want to bind.

### Edit a binding

Open the binding's entry under **Settings → Devices & Services → Switch Light Binder** and click **Configure** to change the light or switches. Use the entry's ⋮ menu to rename or delete it.

### Pause a binding

Every binding exposes a `switch.<name>_enabled` entity. Turn it off to pause syncing (for example from an automation); turning it back on immediately realigns the switches with the light.

### Force a re-sync

If a device misses a command, call the `switch_light_binder.sync` service targeting the binding's Enabled entity:

```yaml
service: switch_light_binder.sync
target:
  entity_id: switch.kitchen_enabled
```

## How it works

The integration listens for state changes on every entity in a binding:

- The **light** changes → all bound switches are driven to match.
- A **switch** changes → the light and the other switches are driven to match.

Service calls issued by the binder are tagged with their own context, and state changes carrying that context are ignored — so updates never echo back and forth. Entities that are already in the desired state are skipped entirely.

## Upgrading from v1

Bindings created with v1 (via the `add_binding` service and the old options menu) are **migrated automatically**: on first start after upgrading, each stored binding becomes its own config entry and the old storage file is removed. The `add_binding`/`remove_binding` services are gone — manage bindings from the UI instead.

## Troubleshooting

Enable debug logging in `configuration.yaml`:

```yaml
logger:
  logs:
    custom_components.switch_light_binder: debug
```

Common issues:

- **Switches don't sync** — confirm the entities support `turn_on`/`turn_off` and are responsive on their own.
- **Binding seems inactive** — check the binding's **Enabled** entity hasn't been turned off.

## Development

```bash
python3 -m venv .venv && .venv/bin/pip install -r requirements_test.txt
.venv/bin/pytest
```

## License

[MIT](LICENSE)
