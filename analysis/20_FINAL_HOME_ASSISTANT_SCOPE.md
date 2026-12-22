# 20 — FINAL HOME ASSISTANT SCOPE

**Date:** 2026-09-10
**Status:** Final honest assessment. HA integration should be read-only.

## The truth about Vortice HRW HA integration

### What the current HA integration does
`home_assistant/custom_components/vortice_hrw/`:

- `fan.py`: 5-speed fan with 4 preset modes
- `set_speed(N)` / `set_mode(N)` calls → WebSocket → device → IGNORED
- Local state updates (UI shows the change happened)
- **FAKE CONTROL**: UI updates, fan does nothing physically

### What the integration SHOULD do (honest)

```yaml
# READ-ONLY sensors only
sensor.vortice_hrw_current_speed:    # from latest S broadcast
sensor.vortice_hrw_current_mode:     # from latest M broadcast
sensor.vortice_hrw_mesh_node_count:  # from subs[] length
sensor.vortice_hrw_mesh_time_offset:  # from TIME_SYNC
sensor.vortice_hrw_last_seen:        # time since last S/M
sensor.vortice_hrw_device_ssid:     # "VORTICE_HRW "
sensor.vortice_hrw_device_bssid:     # 42:91:51:7b:4d:63
sensor.vortice_hrw_device_ip:       # 10.77.99.1

# Binary sensors
binary_sensor.vortice_hrw_online:   # TCP 5555 reachable
binary_sensor.vortice_hrw_active:   # S/M received in last N minutes
```

### What the integration MUST NOT expose

- `fan.vortice_hrw` - implies control, not available
- `select.vortice_hrw_mode` - implies selection, not available
- `set_speed`, `set_mode`, `turn_on`, `turn_off` services
- Any `command_topic` or `action_topic`

## Why the current implementation is misleading

The current `fan.py`:
- Receives `set_speed(N)` call
- Sends N to dashboard via WebSocket
- Dashboard calls `mesh.sendBroadcast("S<N>\\r")`
- Device ignores
- Dashboard updates local `self.speed = N`
- HA sees the local state change
- HA displays "fan speed = N"
- **Fan motor still at previous speed**

This creates a false impression of control. The user sees the dashboard/HA showing the right speed but the physical fan does not change.

## Required refactor: read-only mode

### Step 1: Replace fan entity with sensor
```python
# OLD: fan.py
class VorticeFan(FanEntity):
    def set_speed(self, speed: int) -> None:
        # WRONG: this pretends to control
        ...

# NEW: sensor.py
class VorticeCurrentSpeed(SensorEntity):
    _attr_native_value: int | None = None  # from latest S broadcast
    
    def update(self):
        # Read from dashboard's state
        ...
```

### Step 2: Remove set_speed/set_mode from API
```python
# OLD: service call
service: fan.set_speed
data: {entity_id: fan.vortice_hrw, speed: 3}

# NEW: not available
# Use physical buttons or IR remote
```

### Step 3: Update documentation
```yaml
# OLD README
This integration allows you to control the Vortice HRW fan.

# NEW README
This integration OBSERVES the Vortice HRW fan state.
It cannot control the device. For actual control, use:
- The physical FUNZIONE / VELOCITÀ / MODALITÀ buttons
- The Vortice IR remote
- The dry contact input (Remote I/O 1)
```

## Why the honest integration is still useful

Even without control, the HA integration provides:
- **State visibility**: Know current speed/mode from HA dashboard
- **Automation triggers**: "When fan speed becomes 5, do X"
- **Presence detection**: "Is the device online?"
- **Diagnostics**: "What's the mesh topology?"
- **History tracking**: "How long has the fan been at speed 3?"

These are valuable for HA users who want to:
- Monitor their ventilation
- Trigger automations based on fan activity
- See mesh diagnostics
- Detect when device goes offline

## Architecture for the honest integration

```
Home Assistant
    ↓ (WebSocket)
Dashboard (scripts/vortice_dashboard/server.py)
    ↓ (TCP 5555)
Vortice HRW (10.77.99.1:5555)
```

The dashboard acts as a bridge between HA and the device. It:
- Maintains the TCP connection
- Receives S/M broadcasts from device
- Receives mesh management messages
- Exposes state to HA via WebSocket API

## What HA users should expect

### Working features
- Display current speed (1-5)
- Display current mode (0-3)
- Display mesh topology
- Display connection status
- Trigger automations on state change
- See device online/offline status

### Non-working features
- Set speed (use buttons/IR)
- Set mode (use buttons/IR)
- Read sensor values (not exposed)
- Read filter state (not exposed)
- Set configuration (use programming mode)
- Update firmware (no OTA)

## Recommendation

**Refactor the existing HA integration to read-only mode.**

The changes needed:
1. Remove `fan.py` (or replace with sensor)
2. Remove `select.py` (or replace with sensor)
3. Update `__init__.py` to define only sensors/binary_sensors
4. Update `config_flow.py` to remove speed/mode options
5. Update README with honest description
6. Update `manifest.json` to reflect the new scope

## Alternative: don't use the HA integration at all

If the user is OK with not having HA integration:
- Use the trilingual 3D dashboard directly (http://127.0.0.1:8080)
- It has the same read-only state display
- More visually appealing
- No fake control

The HA integration's main value is the automation triggers, which are real even with read-only state.

## Conclusion

**The honest Vortice HRW HA integration is READ-ONLY.**

The current integration's fake control should be removed to avoid misleading users.

The honest integration provides:
- State observability (L2)
- Automation triggers
- Mesh diagnostics
- Connection monitoring

It does NOT provide:
- Software control
- Sensor data
- Configuration
- Firmware version

Users who need actual control should:
- Use the physical buttons
- Use the IR remote
- Or buy a different Vortice product (BRA.VO M 12164) with IoT
