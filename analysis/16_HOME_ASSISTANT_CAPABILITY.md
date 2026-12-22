# 16 — HOME ASSISTANT CAPABILITY TABLE

Date: 2026-09-10
Status: **Implementation-ready** for S/M only; other entities are best-effort

## Currently implemented entities (in `home_assistant/custom_components/vortice_hrw/`)

| HA Entity | Type | Backend | Read | Write | Event | Confidence | Limitation |
|-----------|------|---------|------|-------|-------|------------|------------|
| `fan.vortice_hrw` | fan | `fan.py` | YES (last observed S) | **YES (hypothesis)** | YES (broadcast) | STRONG INFERENCE (TX) | TX never live-verified |
| `select.vortice_hrw_mode` | select | `select.py` | YES (last observed M) | **YES (hypothesis)** | YES (broadcast) | STRONG INFERENCE (TX) | TX never live-verified |
| `sensor.vortice_hrw_*` | sensor | `sensor.py` | partial | N/A | YES | partial | no telemetry exists |

## Expanded entity table (recommended for v2 integration)

| HA Entity | Type | Source | Read | Write | Event | Confidence | Source-of-truth |
|-----------|------|--------|------|-------|-------|------------|-----------------|
| `fan.vortice_hrw` | fan | type 8 BROADCAST | YES (last S observed) | **YES** (send S1-S5) | YES | PROVEN (RX) / STRONG INFERENCE (TX) | `captures/telemetry/messages.log` L1-L40 |
| `select.vortice_hrw_mode` | select | type 8 BROADCAST | YES (last M observed) | **YES** (send M0-M3) | YES | PROVEN (RX) / STRONG INFERENCE (TX) | `captures/telemetry/messages.log` L1-L40 |
| `sensor.vortice_hrw_mesh_node_count` | sensor | type 5/6 NODE_SYNC | YES (count of subs) | N/A | YES (on connect/disconnect) | PROVEN | all captures |
| `sensor.vortice_hrw_mesh_time_offset` | sensor | type 4 TIME_SYNC | YES (microseconds) | N/A | YES (on sync) | PROVEN | all captures |
| `sensor.vortice_hrw_device_node_id` | sensor | static | YES (=0x517B4D63) | N/A | N/A | PROVEN | WiFi scan |
| `binary_sensor.vortice_hrw_connected` | binary_sensor | socket state | YES | N/A | YES | PROVEN | vortice_mesh_node.py |
| `binary_sensor.vortice_hrw_filter_saturated` | binary_sensor | NONE | NO | N/A | N/A | NOT AVAILABLE | manual says LED D on device, no mesh |
| `switch.vortice_hrw_timed_boost` | switch | NONE | NO | NO | N/A | NOT AVAILABLE | IR only, no mesh |
| `select.vortice_hrw_humidity_threshold` | select (off/60/75/90) | NONE | NO | NO | N/A | NOT AVAILABLE | IR only, no mesh |
| `switch.vortice_hrw_auto_night` | switch (estimate) | NONE | NO | YES (button only) | N/A | NOT AVAILABLE | button programming only |
| `switch.vortice_hrw_auto_hr` | switch (estimate) | NONE | NO | YES (button only) | N/A | NOT AVAILABLE | button programming only |
| `switch.vortice_hrw_auto_comfort` | switch (estimate) | NONE | NO | YES (button only) | N/A | NOT AVAILABLE | button programming only |
| `button.vortice_hrw_filter_reset` | button | NONE | N/A | NO | N/A | NOT AVAILABLE | IR only, no mesh |
| `select.vortice_hrw_role` | select (master/slave) | NONE | NO | YES (programming only) | N/A | NOT AVAILABLE | button only |
| `select.vortice_hrw_pairing` | select (even/odd) | NONE | NO | YES (programming only) | N/A | NOT AVAILABLE | button only |
| `sensor.vortice_hrw_temperature` | sensor | NONE | NO | N/A | N/A | NOT AVAILABLE | sensor local, no mesh |
| `sensor.vortice_hrw_humidity` | sensor | NONE | NO | N/A | N/A | NOT AVAILABLE | sensor local, no mesh |
| `sensor.vortice_hrw_ambient_light` | sensor | NONE | NO | N/A | N/A | NOT AVAILABLE | sensor local, no mesh |

## Implementation notes

### Already-implemented entities (fan, select, sensor)

File: `scripts/vortice_hrw_client/` and `home_assistant/custom_components/vortice_hrw/`

The existing implementation in `fan.py` and `select.py` uses the `vortice_mesh_node.py` library which can connect, register, send broadcasts, and receive messages. The fan entity:
- Has 5 speed steps (S1-S5) as percentages (20%, 40%, 60%, 80%, 100%)
- Has 4 presets (Night, Quiet, Performance, High Performance, Boost) for the 5 speeds
- Has on/off (mapped to S1 minimum and STANDBY/standby)
- Direction: forward (intake M1) / reverse (extract M2) / oscillation (recovery M0)
- Preset modes: RECUPERO (M0), IMMISSIONE (M1), ESTRAZIONE (M2), NATURALE (M3)

### How to send a command from HA (Python example)

```python
# After establishing mesh connection
mesh.send_broadcast('S3\r')  # Set speed 3
mesh.send_broadcast('M0\r')  # Set mode recovery
mesh.send_single(0x517B4D63, 'S5\r')  # Direct to device only
```

### Limitations to document in HA

1. **No state readback** — the device only broadcasts S/M on **change**. If you send S3 but the device is already at S3, you get no response. HA must cache the last-known state.
2. **No sensor telemetry** — humidity/temperature/light values never appear on the mesh. These are device-local decisions.
3. **No OTA** — there is no firmware update path. The current firmware is whatever was installed.
4. **No remote I/O readback** — the Remote I/O contact closure state is not transmitted.
5. **No MASTER/SLAVE/EVEN/ODD/SSID readback** — these are stored locally in the device's EEPROM but never broadcast.

### What HA CAN do (current evidence)

1. **Turn fan on/off** (via S1 minimum or standby)
2. **Set speed** to any of S1-S5
3. **Set mode** to any of M0-M3
4. **Combine** speed + mode in a single command (e.g., S3 + M2 = Boost extract for cooking)
5. **Receive state updates** when the user changes settings via the physical button or IR remote
6. **Monitor mesh topology** (how many nodes are connected, time sync offset, etc.)
7. **Detect connection loss** to the device (binary sensor)

### What HA CANNOT do (verified no mesh path)

1. Enable/disable AUTO functions (must use physical button programming sequence)
2. Set Timed Boost (must use IR remote)
3. Set humidity threshold (must use IR remote)
4. Reset filter counter (must use IR remote)
5. Configure MASTER/SLAVE/EVEN/ODD/SSID (must use physical button programming)
6. Read temperature/humidity/light sensor values
7. Read filter state
8. Update firmware (no OTA)

## Suggested HA dashboard (per existing implementation)

```
+----------------------------------+
|     VORTICE HRW 30 MONO EVO      |
+----------------------------------+
| Fan Speed:    [S1|S2|S3|S4|S5]    |
| Mode:         [RECOVERY|...]     |
| Power:        [ON] [STANDBY]     |
| Mesh nodes:   4                  |
| Connection:   Connected          |
+----------------------------------+
```

This dashboard is the maximum achievable with software-only control.

— End —
