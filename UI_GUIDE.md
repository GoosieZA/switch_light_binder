# UI Management Guide - Switch Light Binder

The Switch Light Binder integration now includes a comprehensive web UI for managing your switch-light bindings directly from the Home Assistant interface.

## Accessing the UI

1. Go to **Settings** → **Devices & Services**
2. Find **Switch Light Binder** in your integrations
3. Click **Configure** to access the management UI

## UI Features

### Main Menu

The options menu provides three main functions:

#### 1. Add New Binding
- **Purpose**: Create new switch-light bindings
- **Interface**: 
  - Light selector (dropdown of all available lights)
  - Switch selector (multi-select for choosing multiple switches)
- **Result**: Automatically syncs selected switches to the current light state

#### 2. View Current Bindings  
- **Purpose**: Display all currently configured bindings
- **Interface**: Read-only list showing:
  - Each light entity and its bound switches
  - Clear hierarchical view of relationships
- **Features**: Quick overview of your entire binding configuration

#### 3. Remove Binding
- **Purpose**: Remove existing bindings
- **Interface**:
  - Light selector (shows only lights that have bindings)
  - Optional switch selector for partial removal
- **Options**:
  - Remove specific switches from a binding
  - Remove entire binding (leave switches field empty)

## Using the UI

### Adding Your First Binding

1. Click **Configure** on the Switch Light Binder integration
2. Select **Add New Binding**
3. Choose your light from the dropdown (e.g., `light.kitchen`)
4. Select one or more switches (e.g., `switch.kitchen_1`, `switch.kitchen_2`)
5. Click **Submit**

The integration will immediately:
- Create the binding relationship
- Sync all selected switches to match the current light state
- Begin monitoring for state changes

### Managing Existing Bindings

#### Viewing Bindings
1. Select **View Current Bindings**
2. Review the formatted list showing:
   ```
   Light: light.kitchen
     ↳ Switch: switch.kitchen_1  
     ↳ Switch: switch.kitchen_2
   
   Light: light.hallway
     ↳ Switch: switch.hallway_1
     ↳ Switch: switch.hallway_2
     ↳ Switch: switch.hallway_3
   ```

#### Removing Bindings
1. Select **Remove Binding**
2. Choose the light you want to modify
3. **For partial removal**: Select specific switches to unbind
4. **For complete removal**: Leave switches field empty
5. Click **Submit**

### Real-time Updates

The UI reflects your current binding state:
- Entity selectors show only valid entities
- Remove options show only lights that have bindings
- Changes take effect immediately after submission

## UI Validation

The interface includes built-in validation:

### Add Binding Validation
- **Entity Existence**: Verifies all selected entities exist
- **Domain Check**: Ensures lights are from `light` domain, switches from `switch` domain
- **Conflict Prevention**: Automatically removes switches from previous bindings

### Remove Binding Validation  
- **Binding Existence**: Only shows lights that actually have bindings
- **Safe Removal**: Confirms binding exists before attempting removal

## Error Handling

If something goes wrong, you'll see user-friendly error messages:

- **"Failed to add binding"**: Check that entities exist and are responsive
- **"Failed to remove binding"**: Verify the binding exists and try again

## UI vs Service Calls

The UI provides the same functionality as service calls but with benefits:

| Feature | Service Calls | UI |
|---------|---------------|-----|
| Entity Selection | Manual typing | Dropdown selection |
| Validation | Runtime errors | Pre-submission validation |
| Current State | Must query separately | Built-in display |
| User Experience | Technical | User-friendly |
| Error Feedback | Logs only | Visual feedback |

## Best Practices

### Planning Your Bindings
- Use the **View Current Bindings** option to review existing setup
- Plan your switch-light relationships before creating bindings
- Consider using descriptive entity names for easier management

### Testing Changes
- After creating bindings, test each switch to verify synchronization
- Use the view option to confirm your binding structure
- Remove and recreate if needed - the UI makes this easy

### Maintenance
- Regularly review bindings using the view option
- Remove unused bindings to keep configuration clean
- Update bindings when you add/remove switches or lights

## Troubleshooting UI Issues

### Integration Not Showing Configure Button
- Ensure the integration is properly installed and loaded
- Restart Home Assistant if needed
- Check logs for any integration errors

### Entity Lists Empty
- Verify you have light and switch entities in your system
- Check that entities are properly configured and responsive
- Ensure entity domains are correct (`light.*` and `switch.*`)

### Binding Operations Fail
- Confirm entities exist and are responsive
- Check Home Assistant logs for detailed error information
- Verify entities support `turn_on`/`turn_off` services

## Advanced Usage

### Bulk Management
While the UI handles one binding at a time, you can:
- Quickly create multiple bindings by repeating the add process
- Use the view option to verify your configuration
- Remove and recreate complex setups easily

### Integration with Automations
- UI-created bindings work identically to service-created ones
- Continue using service calls in automations if preferred
- Mix UI and service management as needed

The new UI makes Switch Light Binder much more accessible while maintaining all the powerful functionality of the underlying integration!
