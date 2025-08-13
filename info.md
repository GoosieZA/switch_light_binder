# Switch Light Binder

A Home Assistant custom integration that creates true 2-way (and multi-way) switch behavior by binding multiple switches to a single light entity.

## ✨ Features

- **True 2-Way Switching**: Any switch can control the light, others sync automatically
- **Multi-Way Support**: Bind 3, 4, or more switches to a single light  
- **Perfect for Sonoff Switch Mates**: Keeps multiple switches in perfect sync
- **Complete Web UI**: Manage all bindings through Home Assistant's interface
- **Real-time Synchronization**: Instant state updates across all bound entities
- **Persistent Storage**: Bindings survive Home Assistant restarts

## 🏠 Perfect For

- **Sonoff Switch Mates** that need to stay synchronized
- **Multiple room entrances** with independent switches
- **Stairway lighting** with switches at top and bottom
- **Any scenario** requiring synchronized switch control

## 🚀 Quick Start

1. Install via HACS
2. Add the integration through Settings → Devices & Services
3. Click **Configure** to manage bindings through the web UI
4. Select a light and bind your switches - they'll sync automatically!

## 🔧 How It Works

When any bound entity changes state:
- **Light changes** → All bound switches sync to match
- **Switch changes** → Light and all other switches sync to match

Smart loop prevention ensures reliable operation without conflicts.

## 📖 Documentation

- [Installation Guide](https://github.com/GoosieZA/switch_light_binder/blob/main/INSTALL.md)
- [UI Management Guide](https://github.com/GoosieZA/switch_light_binder/blob/main/UI_GUIDE.md)
- [Configuration Examples](https://github.com/GoosieZA/switch_light_binder/blob/main/examples.yaml)
