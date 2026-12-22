# 19 — HOME ASSISTANT REALITY CHECK

**Date:** 2026-09-10
**Status:** Honest assessment of what HA can and cannot do.

## What HA needs for a useful fan integration

A typical HA `fan` integration requires:
- **Read state:** is the fan on? what speed?
- **Control:** set speed (off, low, medium, high, etc.)
- **Preset modes:** if supported (e.g., "Auto", "Sleep")
- **Sensors:** optional (filter life, runtime, etc.)

The Vortice 12443 provides:
- **Read state:** YES (S/M broadcasts tell us current speed/mode)
- **Control:** **NO** (S/M inbound is ignored)
- **Preset modes:** Cannot set, but can read what mode is active
- **Sensors:** None available (no filter life, no RH, no temp)

## What the existing HA integration does

`home_assistant/custom_components/vortice_hrw/` (from session 5):

- Uses the dashboard's WebSocket API as a bridge
- Exposes a `fan` entity with 5 speeds and 4 preset modes
- Exposes sensors for speed, mode, mesh node count, device node ID
- Sends `set_speed` and `set_mode` commands via WebSocket

**Problem:** The `set_speed` and `set_mode` commands are sent to
the dashboard, which sends S/M to the device, which IGNORES the S/M.

**Result:** The HA `fan.turn_on`, `fan.set_speed`, etc. commands
DO NOT physically control the device. They update the local state
in the dashboard but do not affect the actual fan.

This is a critical issue for the existing HA integration. It
**appears** to work (the UI updates) but does not actually control
the device.

## Required HA integration changes

To make the HA integration honest about its capabilities:

### Option A: Read-only mode (recommended)

Disable the control services. Expose:
- `sensor.current_speed` (L2)
- `sensor.current_mode` (L2)
- `binary_sensor.device_online` (L2)
- `sensor.last_state_change` (L2)

This is honest: HA can display the current state but cannot
control it. Users would still need to use the physical remote or
buttons.

### Option B: Status only (no control)

Same as Option A but no "set" actions at all.

### Option C: Software control via IR (NOT VIABLE in current setup)

To actually control the device, the user would need an IR blaster.
This is OUTSIDE the software-only constraint of session 10.

### Option D: Fake-control (current behavior)

Send S/M to the device, the device ignores it, the dashboard
updates its local state. The user sees a "command successful" but
nothing happens physically.

**This is the WORST option** because it gives false confidence.
The user thinks they have control but they don't.

## Recommendation

**Switch to Option A: Read-only mode.**

The HA integration should be reworked to:
1. Expose only read-only sensors
2. Document clearly that the device's mesh interface is read-only
3. Recommend IR blaster or physical remote for actual control
4. Not expose `fan` entity (which implies control) but rather
   `sensor` entities

## Current HA integration code review

From `home_assistant/custom_components/vortice_hrw/`:

The integration uses the dashboard's WebSocket:
- `set_speed` -> `ws.send_json({"type":"set_speed","value":N})`
- Dashboard's `set_speed()` -> `mesh.sendBroadcast("S<n>\r")`
- Device ignores
- Dashboard updates local `self.speed = N`
- WebSocket response confirms

The HA integration receives the confirmation and updates the
`fan.speed` attribute. From HA's perspective, the command was
"successful." From the user's perspective, the fan did nothing.

**This is misleading.**

## Honest HA implementation

The honest implementation would be:

```python
class VorticeHRWSensor(SensorEntity):
    """Read-only sensor for Vortice HRW current state."""
    
    @property
    def native_value(self):
        return self.coordinator.data.get("current_speed")
    
    # No set_speed, no turn_on, no turn_off methods
    
    @property
    def extra_state_attributes(self):
        return {
            "mode": self.coordinator.data.get("current_mode"),
            "device_online": self.coordinator.data.get("online"),
            "last_seen": self.coordinator.data.get("last_seen"),
            "node_id": self.coordinator.data.get("node_id"),
            "topology": self.coordinator.data.get("topology"),
        }
```

This:
- Exposes the current state readably
- Does not pretend to offer control
- Is honest about the device's capabilities

## HA dashboard state (current)

Live state from the dashboard (PID 23424, http://127.0.0.1:8080):

```
{
  "connected": true,
  "node_id": "0x12345678",
  "device_node_id": "0x517b4d63",
  "topology": [],   (no other nodes currently)
  "speed": 3,        (locally set by S3 send, NOT confirmed by device)
  "mode": null,      (no M broadcast received)
  "last_seen": 1789017599.0288458,
  "connected_since": 1789017286.9778016,
  "msg_count": 64,   (64 messages exchanged, no app messages)
  "events": [...]
}
```

- `speed: 3` was set by the dashboard's `set_speed()` local update,
  not by receiving a broadcast from the device.
- `mode: null` is the initial value (no M broadcast has been received).
- `topology: []` is empty (the persistent mesh node was killed earlier).

**No device-originated app messages have been received during this
session** (msg_count of 64 = all mesh management traffic, zero
type 8/9).

## What HA CAN do today

1. **Display current state:** When the user changes speed/mode via
   physical button or IR, the device broadcasts the new S/M, and HA
   can update its display.

2. **Automation on state change:** "When fan speed becomes 5, do X"
   - works, because the broadcast triggers the update.

3. **Presence detection:** "Is the device reachable on TCP 5555?"
   - works via connection monitoring.

4. **Mesh diagnostics:** "How many nodes are in the mesh?"
   - works via NODE_SYNC inspection.

## What HA CANNOT do today

1. **Set speed/mode from HA:** Sent commands are ignored by device.
2. **Read sensors:** RH, temp, light, filter — not exposed.
3. **Configure device:** MASTER/SLAVE, thresholds, SSID — not exposed.
4. **Update firmware:** No OTA path.
5. **Turn device on/off:** Standby transition not broadcast.

## Conclusion

**L0 (documented):** HA integration exists.

**L1 (observed):** Current integration provides FAKE control
(updates local state but not the device).

**L3 (verified):** No software control of device is possible
via the mesh.

**Recommendation:** Refactor the HA integration to be read-only
or to clearly document that "control" is local-only via the
dashboard's display, not actual device control.

— End —
