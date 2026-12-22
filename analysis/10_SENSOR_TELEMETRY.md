# 10 — SENSOR TELEMETRY (RH, Temperature, Light, Filter, Uptime, Version)

**Date:** 2026-09-10
**Status:** All sensor data is LOCAL-ONLY. NO mesh exposure.

## What the device has internally (DOCUMENTED)

From the official manual `analysis/manual_remote_pages.txt` (cod. 5.671.084.784):

- **HCS version only:** RH sensor, temperature sensor, ambient light sensor
- **All versions:** Filter timer (90/180/365 days), LED D indicator
- **All versions:** Internal uptime counter, firmware version

## What the mesh sees (SOURCE VERIFIED, EXPERIMENTALLY VERIFIED)

Across 6+ hours of capture, 3,374+ messages, the device-originated
type 8 application messages contained ONLY:

- S1, S2, S3, S4, S5 (speed)
- M0, M1, M2, M3 (mode)
- C0 (rare, 4 occurrences — possibly a cleaning/cycle indicator)

The mesh sees:
- 0 (zero) temperature values
- 0 (zero) humidity values
- 0 (zero) light values
- 0 (zero) filter state
- 0 (zero) filter timer countdown
- 0 (zero) uptime
- 0 (zero) firmware version
- 0 (zero) device serial number
- 0 (zero) manufacturing date
- 0 (zero) anything that looks like a sensor reading

## Why this is the case (HYPOTHESIS)

The Vortice firmware's application layer is minimal:
- A `mesh.onReceive()` callback that does... nothing useful
  (we proved this in session 9/10 — incoming S/M is ignored)
- A `mesh.sendBroadcast()` call from the button/IR handler that
  emits the current S/M

The HCS sensor values are read by separate local handlers that
affect internal state but do NOT call `sendBroadcast()`.

The filter timer is handled by an internal counter that triggers
the LED D indicator when expired, but does NOT call `sendBroadcast()`.

## painlessMesh source: any way to read sensor data?

Looking at the painlessMesh v1.4.2 source:
- The library has no concept of "device-originated status"
- Every type 8 message has the same format: `{type:8, dest:0, from, msg}`
- The msg is a free-form string that the application defines
- The library itself does not require any specific format

So the Vortice firmware COULD have implemented a sensor broadcast
like `{"type":8, "dest":0, "from":device, "msg":"H:65"}` for
humidity. They chose not to.

## What we can read (READABLE)

| Item | Source | Confidence |
|------|--------|------------|
| Current speed (S1-S5) | Latest received S broadcast | PROVEN |
| Current mode (M0-M3) | Latest received M broadcast | PROVEN |
| Mesh topology (subs[]) | NODE_SYNC from device | PROVEN |
| Device uptime (approx) | Mesh node's connection start time | INFERRED |
| Mesh time offset | TIME_SYNC replies | PROVEN |
| Number of connected nodes | subs array length | PROVEN |
| BSSID | WiFi scan | PROVEN |
| SSID | WiFi scan | PROVEN |
| IP address | DHCP lease | PROVEN |

## What we cannot read (NOT READABLE)

| Item | Reason |
|------|--------|
| Current RH | Not broadcast |
| Current temperature | Not broadcast |
| Current ambient light | Not broadcast |
| Filter time remaining | Not broadcast |
| Filter state (OK/saturated) | Not broadcast |
| Firmware version | Not broadcast |
| Device serial | Not broadcast |
| Auto Night state | Not broadcast |
| Auto HR% state | Not broadcast |
| Auto Comfort state | Not broadcast |
| Auto HR% threshold (60/75/90) | Not broadcast |
| TIMED BOOST state | Not broadcast |
| Humidity threshold setting | Not broadcast |
| Filter timer setting (90/180/365) | Not broadcast |
| Programming mode state | Not broadcast |
| Power state (ON/standby) | Not broadcast (silence on standby) |
| Last S/M change reason (button vs auto) | Not in protocol |
| Cumulative fan hours | Not broadcast |

## The "S after power cycle" observation

In session 4/5, the observation was:

> "OBSERVED: power-ON -> broadcasts current speed then mode (state restore)"

This means when the device is power-cycled (mains power off then on),
it boots up, sees the last saved speed and mode in EEPROM, applies
them, and broadcasts the S+M. This is a state-restore broadcast, not
a power-state broadcast.

The mesh can therefore observe:
- The moment the device comes back online (S+M burst)
- The last saved speed and mode

But cannot observe:
- Whether the device is currently in standby (no broadcasts while
  in standby, but no "I am now in standby" message either)
- The cause of the broadcast (button vs power-on vs auto)

## HA implementation guidance

For HA, the only sensor-like entities that can be exposed are:
- `sensor.mesh_node_count` (from subs array length)
- `sensor.mesh_time_offset_us` (from TIME_SYNC)
- `sensor.last_seen_seconds_ago` (from connection state)
- `sensor.speed` and `sensor.mode` (from latest received S/M)
- `binary_sensor.device_online` (from connection state)

For actual device sensors (RH, temp, light, filter), there is NO
software access. The HA system would need to use a separate
physical sensor (e.g., external Zigbee sensor) to get this data.

This is a fundamental limitation of the Vortice 12443's mesh
interface. The device has the sensors but does not expose them.

## Conclusion

**L0 (documented):** HCS model has RH, temp, light sensors.
All models have filter timer, firmware version, etc.

**L2 (observed):** NONE of these are exposed via the mesh interface.
The mesh only carries S/M state broadcasts.

**L3 (rejected):** No way to read sensor values via the mesh.

**L3 (rejected):** No way to read filter state via the mesh.

**L3 (rejected):** No way to read firmware version via the mesh.

— End —
