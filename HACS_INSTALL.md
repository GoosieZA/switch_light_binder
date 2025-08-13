# HACS Installation Guide

This guide walks you through installing Switch Light Binder using HACS (Home Assistant Community Store).

## Prerequisites

- [HACS](https://hacs.xyz/) installed and configured in Home Assistant
- Home Assistant 2023.1.0 or newer

## Installation Steps

### Step 1: Add Custom Repository

1. **Open HACS**
   - Go to your Home Assistant dashboard
   - Click on **HACS** in the sidebar

2. **Navigate to Integrations**
   - Click on **Integrations** tab in HACS

3. **Add Custom Repository**
   - Click the **three dots menu (⋮)** in the top right corner
   - Select **Custom repositories**

4. **Enter Repository Details**
   - **Repository URL**: `https://github.com/GoosieZA/switch_light_binder`
   - **Category**: Integration
   - Click **Add**

### Step 2: Install the Integration

1. **Search for the Integration**
   - In HACS Integrations, use the search bar
   - Type: **"Switch Light Binder"**

2. **Install**
   - Click on **Switch Light Binder** from the search results
   - Click the **Download** button
   - Wait for the download to complete

3. **Restart Home Assistant**
   - Go to **Settings** → **System** → **Restart**
   - Wait for Home Assistant to fully restart

### Step 3: Add the Integration

1. **Add Integration**
   - Go to **Settings** → **Devices & Services**
   - Click **Add Integration**
   - Search for **"Switch Light Binder"**
   - Click on it to add

2. **Configure**
   - Follow the setup wizard
   - Give it a name (default: "Switch Light Binder")
   - Click **Submit**

### Step 4: Start Managing Bindings

1. **Access Management UI**
   - In **Settings** → **Devices & Services**
   - Find **Switch Light Binder**
   - Click **Configure**

2. **Create Your First Binding**
   - Choose **Add New Binding**
   - Select your light (e.g., `light.kitchen`)
   - Select your switches (e.g., `switch.kitchen_1`, `switch.kitchen_2`)
   - Click **Submit**

Your switches are now bound and will stay synchronized!

## Troubleshooting

### Repository Not Found
- Double-check the repository URL: `https://github.com/GoosieZA/switch_light_binder`
- Ensure you selected "Integration" as the category
- Try refreshing HACS and searching again

### Integration Not Appearing
- Make sure you restarted Home Assistant after installation
- Check **Settings** → **System** → **Logs** for any errors
- Verify the integration files are in `/config/custom_components/switch_light_binder/`

### Download Fails
- Check your internet connection
- Ensure HACS has the latest version
- Try the manual installation method as a fallback

## Updates

HACS will automatically notify you when updates are available:

1. **Update Notification**
   - HACS will show a badge when updates are available
   - Go to HACS → Integrations

2. **Update Process**
   - Find Switch Light Binder in your installed integrations
   - Click **Update**
   - Restart Home Assistant after the update completes

## Benefits of HACS Installation

✅ **Automatic Updates**: Get notified of new versions  
✅ **Easy Management**: Install/uninstall through the UI  
✅ **Version Control**: See version history and release notes  
✅ **Community**: Part of the HACS ecosystem  
✅ **Validation**: Automatic compatibility checking  

## Next Steps

- [Read the UI Guide](UI_GUIDE.md) for detailed binding management
- [Check out examples](examples.yaml) for advanced configurations
- [Visit the repository](https://github.com/GoosieZA/switch_light_binder) for latest updates

Happy automating! 🏠✨
