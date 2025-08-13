# Switch Light Binder - Project Summary

## Overview

This Home Assistant custom integration provides 2-way (and multi-way) switch functionality by binding multiple switches to a single light entity. When any bound switch or the light itself changes state, all other bound entities automatically synchronize to match.

## Key Features

✅ **True 2-Way Switching**: Any switch can control the light, others sync automatically  
✅ **Multi-Way Support**: Bind 3, 4, or more switches to a single light  
✅ **Perfect for Sonoff Switch Mates**: Keeps multiple Sonoff switches in sync  
✅ **Complete Web UI**: Easy point-and-click binding management  
✅ **HACS Compatible**: Install via HACS custom repository  
✅ **Persistent Storage**: Bindings survive Home Assistant restarts  
✅ **Easy Configuration**: Simple service calls to add/remove bindings  
✅ **Prevention of Loops**: Smart logic prevents infinite state change loops  
✅ **Comprehensive Logging**: Debug-friendly with detailed logging  

## Project Structure

```
switch_light_binder/
├── custom_components/switch_light_binder/
│   ├── __init__.py           # Main integration setup
│   ├── manifest.json         # Integration metadata
│   ├── const.py             # Constants and configuration
│   ├── coordinator.py       # Core binding logic and state sync
│   ├── config_flow.py       # UI configuration flow
│   ├── services.yaml        # Service definitions
│   └── translations/
│       └── en.json          # English translations
├── .github/workflows/
│   └── validate.yaml        # GitHub Actions validation
├── README.md                # Main documentation
├── INSTALL.md              # Installation guide
├── HACS_INSTALL.md         # HACS-specific installation guide
├── UI_GUIDE.md             # UI management guide
├── examples.yaml           # Configuration examples
├── test_integration.py     # Test script with mock entities
├── dev.sh                 # Development helper script
├── hacs.json              # HACS configuration
├── info.md                # HACS integration description
├── LICENSE                # MIT License
└── .gitignore             # Git ignore file
```

## How It Works

1. **State Monitoring**: Tracks state changes on all bound lights and switches
2. **Smart Synchronization**: When any entity changes:
   - Light changes → All bound switches sync to match
   - Switch changes → Light and all other switches sync to match
3. **Loop Prevention**: Uses processing flags to prevent infinite loops
4. **Persistent Storage**: Saves bindings to Home Assistant storage

## Example Usage

### Kitchen 2-Way Switches
```yaml
service: switch_light_binder.add_binding
data:
  light_entity_id: light.kitchen
  switch_entity_ids:
    - switch.kitchen_entrance
    - switch.kitchen_island
```

### Hallway 3-Way Switches
```yaml
service: switch_light_binder.add_binding
data:
  light_entity_id: light.hallway
  switch_entity_ids:
    - switch.hallway_front
    - switch.hallway_middle
    - switch.hallway_back
```

## Test Results

The test script demonstrates perfect synchronization:

- ✅ Binding creation syncs switches to light state
- ✅ Light state changes sync all switches
- ✅ Switch state changes sync light and other switches
- ✅ 3-way switching works flawlessly
- ✅ No infinite loops or conflicts

## Installation

**HACS (Recommended):**
1. Add custom repository: `https://github.com/GoosieZA/switch_light_binder`
2. Search for "Switch Light Binder" in HACS
3. Install and restart Home Assistant

**Manual:**
1. Copy `custom_components/switch_light_binder/` to your HA config
2. Restart Home Assistant
3. Add integration via Settings → Devices & Services
4. Use services to create bindings

## Services

- `switch_light_binder.add_binding` - Bind switches to a light
- `switch_light_binder.remove_binding` - Remove bindings

## Compatibility

- Works with any `light` domain entities
- Works with any `switch` domain entities
- Compatible with Sonoff Switch Mates
- Compatible with any smart switches that support `turn_on`/`turn_off`

## Development

- `./dev.sh test` - Run integration tests
- `./dev.sh validate` - Check file structure
- `./dev.sh install <ha_path>` - Install to Home Assistant

## Future Enhancements

Potential improvements:
- Support for dimmer synchronization
- Web UI for managing bindings
- Import/export of binding configurations
- Advanced scheduling and conditional bindings
- Support for other entity types (fans, outlets, etc.)

## Technical Architecture

The integration uses a coordinator pattern with:
- **Event-driven synchronization** for real-time updates
- **State change tracking** to prevent loops
- **Persistent storage** for reliability
- **Service-based configuration** for flexibility

This implementation provides a robust foundation for multi-way switch control in Home Assistant, specifically addressing the need for Sonoff Switch Mate synchronization while being flexible enough for any switch-light binding scenario.
