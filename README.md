# Switch Light Binder - Home Assistant Integration

A custom Home Assistant integration that allows you to bind multiple switches to a single light, creating synchronized 2-way (or multi-way) switch behavior similar to traditional electrical wiring.

## Features

- Bind one or more switches to any light entity
- Automatic synchronization: when the light state changes, all bound switches update to match
- True 2-way behavior: any bound switch can control the light, and all other switches sync automatically
- Perfect for Sonoff Switch Mates and similar smart switches
- **Complete Web UI**: Manage bindings through Home Assistant's interface
- Persistent storage of bindings across Home Assistant restarts
- Easy setup through the UI
- Service calls for automation integration

## Installation

### HACS (Recommended)

1. **Add Custom Repository**
   - Go to HACS → Integrations
   - Click the three dots menu → Custom repositories
   - Add repository URL: `https://github.com/GoosieZA/switch_light_binder`
   - Category: Integration
   - Click Add

2. **Install Integration**
   - Search for "Switch Light Binder" in HACS
   - Click Download
   - Restart Home Assistant

### Manual Installation

1. **Download the Integration**
   ```bash
   git clone https://github.com/GoosieZA/switch_light_binder.git
   cd switch_light_binder
   ```

2. **Copy to Home Assistant**
   ```bash
   # Replace with your actual Home Assistant config path
   ./dev.sh install /path/to/your/homeassistant/config
   ```
   
   Or manually:
   ```bash
   cp -r custom_components/switch_light_binder /path/to/homeassistant/config/custom_components/
   ```

3. **Restart Home Assistant**
   - Go to Settings → System → Restart
   - Or restart from command line if using supervised installation

## Setup

1. Go to Settings → Devices & Services
2. Click "Add Integration"
3. Search for "Switch Light Binder"
4. Follow the setup wizard

## Managing Bindings

### Using the Web UI (Recommended)

1. Go to Settings → Devices & Services
2. Find "Switch Light Binder" and click **Configure**
3. Choose from the menu:
   - **Add New Binding**: Create new switch-light bindings
   - **View Current Bindings**: See all configured bindings
   - **Remove Binding**: Remove or modify existing bindings

See the [UI Guide](UI_GUIDE.md) for detailed instructions.

### Using Services

#### Add Binding

Bind switches to a light:

```yaml
service: switch_light_binder.add_binding
data:
  light_entity_id: light.kitchen
  switch_entity_ids:
    - switch.kitchen_switch_1
    - switch.kitchen_switch_2
```

#### Remove Binding

Remove specific switches from a binding:

```yaml
service: switch_light_binder.remove_binding
data:
  light_entity_id: light.kitchen
  switch_entity_ids:
    - switch.kitchen_switch_1
```

Remove all bindings for a light:

```yaml
service: switch_light_binder.remove_binding
data:
  light_entity_id: light.kitchen
```

### Example Use Cases

#### Kitchen 2-Way Switches
```yaml
# Bind two kitchen switches to the kitchen light
service: switch_light_binder.add_binding
data:
  light_entity_id: light.kitchen_ceiling
  switch_entity_ids:
    - switch.kitchen_entrance
    - switch.kitchen_island
```

#### Hallway 3-Way Switches
```yaml
# Bind three hallway switches to the hallway light
service: switch_light_binder.add_binding
data:
  light_entity_id: light.hallway
  switch_entity_ids:
    - switch.hallway_front
    - switch.hallway_middle  
    - switch.hallway_back
```

### Automation Example

You can also set up bindings through automations:

```yaml
automation:
  - alias: "Setup Kitchen Switch Binding"
    trigger:
      - platform: homeassistant
        event: start
    action:
      - service: switch_light_binder.add_binding
        data:
          light_entity_id: light.kitchen
          switch_entity_ids:
            - switch.kitchen_switch_1
            - switch.kitchen_switch_2
```

## How It Works

1. **State Monitoring**: The integration monitors state changes for all bound lights and switches
2. **Synchronization**: When any entity in a binding changes state:
   - If a light changes, all bound switches update to match
   - If a switch changes, the bound light and all other switches update to match
3. **Conflict Prevention**: The integration prevents infinite loops by tracking which entities are currently being updated
4. **Persistence**: All bindings are saved to storage and restored on restart

## Supported Entities

- **Lights**: Any entity in the `light` domain
- **Switches**: Any entity in the `switch` domain

The integration uses the standard `turn_on` and `turn_off` services, so it should work with any compatible entities.

## Troubleshooting

### Common Issues

1. **Switches not syncing**: 
   - Check that all entities exist and are responsive
   - Verify the entities support `turn_on`/`turn_off` services

2. **Binding not persisting**:
   - Ensure Home Assistant has write permissions to the storage directory
   - Check the logs for any storage-related errors

3. **Performance issues**:
   - The integration processes state changes quickly, but if you have many bindings, consider the load on your system

### Debugging

Enable debug logging by adding this to your `configuration.yaml`:

```yaml
logger:
  logs:
    custom_components.switch_light_binder: debug
```

## Support

If you encounter issues or have feature requests, please open an issue on the GitHub repository.

## License

This project is licensed under the MIT License.
