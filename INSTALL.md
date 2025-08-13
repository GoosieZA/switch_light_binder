# Installation Guide - Switch Light Binder

This guide will walk you through installing and setting up the Switch Light Binder integration in Home Assistant.

## Prerequisites

- Home Assistant installed and running
- Access to the Home Assistant configuration directory
- Basic knowledge of Home Assistant entities and services

## Installation Methods

### Method 1: HACS Installation (Recommended)

#### Step 1: Add Custom Repository
1. Open **HACS** in Home Assistant
2. Go to **Integrations**
3. Click the **three dots menu** (⋮) in the top right
4. Select **Custom repositories**
5. Add the following details:
   - **Repository**: `https://github.com/GoosieZA/switch_light_binder`
   - **Category**: Integration
6. Click **Add**

#### Step 2: Install Integration
1. In HACS Integrations, search for **"Switch Light Binder"**
2. Click on the integration
3. Click **Download**
4. **Restart Home Assistant**

### Method 2: Manual Installation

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

### 1. Add the Integration

1. Go to **Settings** → **Devices & Services**
2. Click **"Add Integration"** 
3. Search for **"Switch Light Binder"**
4. Click on it and follow the setup wizard
5. Give it a name (default: "Switch Light Binder")
6. Click **"Submit"**

### 2. Configure Your First Binding

After installation, you can set up bindings using services:

#### Example: Kitchen 2-Way Switch

1. Go to **Developer Tools** → **Services**
2. Select service: `switch_light_binder.add_binding`
3. Use this YAML:
   ```yaml
   service: switch_light_binder.add_binding
   data:
     light_entity_id: light.kitchen
     switch_entity_ids:
       - switch.kitchen_switch_1
       - switch.kitchen_switch_2
   ```

#### Example: 3-Way Hallway Switch

```yaml
service: switch_light_binder.add_binding
data:
  light_entity_id: light.hallway
  switch_entity_ids:
    - switch.hallway_front
    - switch.hallway_middle
    - switch.hallway_back
```

### 3. Automate Binding Setup (Optional)

To automatically set up bindings when Home Assistant starts, add this to your `automations.yaml`:

```yaml
- alias: "Setup Switch Bindings"
  trigger:
    - platform: homeassistant
      event: start
  action:
    # Kitchen 2-way
    - service: switch_light_binder.add_binding
      data:
        light_entity_id: light.kitchen
        switch_entity_ids:
          - switch.kitchen_switch_1
          - switch.kitchen_switch_2
    
    # Living room 3-way
    - service: switch_light_binder.add_binding
      data:
        light_entity_id: light.living_room
        switch_entity_ids:
          - switch.living_room_entrance
          - switch.living_room_couch
          - switch.living_room_dining
```

## Verification

### Test Your Setup

1. **Check the Binding**
   - Turn on your light manually or through the Home Assistant UI
   - Verify that all bound switches turn on automatically
   
2. **Test Switch Control**
   - Turn off one of the bound switches
   - Verify that:
     - The light turns off
     - All other bound switches turn off

3. **Test Multiple Switches**
   - Turn on a different switch
   - Verify everything syncs correctly

### Debug Issues

If something isn't working:

1. **Enable Debug Logging**
   Add to `configuration.yaml`:
   ```yaml
   logger:
     logs:
       custom_components.switch_light_binder: debug
   ```

2. **Check the Logs**
   - Go to **Settings** → **System** → **Logs**
   - Look for entries from `switch_light_binder`

3. **Verify Entity IDs**
   - Go to **Developer Tools** → **States**
   - Confirm your light and switch entity IDs are correct

## Common Use Cases

### Sonoff Switch Mates

Perfect for Sonoff Switch Mates that need to stay in sync:

```yaml
service: switch_light_binder.add_binding
data:
  light_entity_id: light.bedroom_ceiling
  switch_entity_ids:
    - switch.bedroom_sonoff_1
    - switch.bedroom_sonoff_2
```

### Multiple Room Entrances

For rooms with multiple entrances:

```yaml
service: switch_light_binder.add_binding
data:
  light_entity_id: light.living_room_main
  switch_entity_ids:
    - switch.living_room_front_door
    - switch.living_room_kitchen_door
    - switch.living_room_hallway_door
```

### Stairway Lighting

For stairways with switches at top and bottom:

```yaml
service: switch_light_binder.add_binding
data:
  light_entity_id: light.stairway
  switch_entity_ids:
    - switch.stairway_top
    - switch.stairway_bottom
```

## Management

### Removing Bindings

Remove specific switches:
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

### Modifying Bindings

To change a binding:
1. Remove the old binding
2. Add the new binding

Or simply add a new binding (it will automatically remove switches from previous bindings).

## Troubleshooting

### Integration Not Showing Up

- Verify files are in the correct location: `config/custom_components/switch_light_binder/`
- Restart Home Assistant completely
- Check logs for any import errors

### Switches Not Syncing

- Confirm entity IDs are correct and entities exist
- Check that entities support `turn_on`/`turn_off` services
- Enable debug logging to see what's happening

### Performance Issues

- If you have many bindings, monitor system performance
- Consider whether all bindings are necessary
- Check for any infinite loops in logs

## Support

If you need help:

1. Check the [README.md](README.md) for detailed documentation
2. Look at the [examples.yaml](examples.yaml) for configuration examples
3. Run the test script: `./dev.sh test`
4. Open an issue on GitHub with logs and configuration details

## Next Steps

Once installed and working:

- Consider creating scripts for common binding operations
- Set up automations for conditional bindings
- Explore integration with other Home Assistant features like scenes and scripts
