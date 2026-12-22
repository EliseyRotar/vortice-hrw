# 18 — FINAL CAPABILITY MATRIX (Session 10)

**Date:** 2026-09-10
**Status:** Complete L0-L5 classification for all features.

## Classification levels

- **L0:** Documented physical function only (button/IR/manual)
- **L1:** Physically observed (user-confirmed or sensor-detected)
- **L2:** Device → software observed (broadcast/readable)
- **L3:** Software → device experimentally verified (control)
- **L4:** Software control + software readback (full HA)
- **L5:** Software control + readback + persistence/configuration

## Speed (S1-S5)

| Direction | Level | Evidence |
|-----------|-------|----------|
| Physical button | L0 | manual |
| IR remote | L0 | manual |
| Device → software (broadcast) | L2 | sessions 1, 4/5, 6+ hours capture |
| Software → device (apply) | **L1 (REJECTED to L3)** | session 4/5 claimed; session 9/10 REJECTED |
| Persistent (EEPROM) | L0 | manual + power-cycle observation |

**Final:** L0 + L2. Software control NOT viable.

## Mode (M0-M3)

Same as Speed. Final: L0 + L2. Software control NOT viable.

## Power (ON/STANDBY)

| Direction | Level | Evidence |
|-----------|-------|----------|
| Physical button | L0 | manual |
| IR remote | L0 | manual |
| Device → software (broadcast on ON) | L2 | session 4/5: power-ON broadcasts S+M |
| Device → software (broadcast on OFF) | **NOT EXPOSED** | session 4/5: no broadcast on standby |
| Software → device | **NOT EXPOSED** | no testable surface |
| Persistent | L0 | manual |

**Final:** L0. Software cannot control or reliably read power state.

## AUTO NIGHT (HCS only)

| Direction | Level | Evidence |
|-----------|-------|----------|
| Physical button | L0 | manual |
| IR remote | L0 | manual |
| Local sensor trigger | L0 | manual |
| Device → software | **NOT EXPOSED** | session 4/5: light test, no messages |
| Software → device | **NOT EXPOSED** | no testable surface |
| Persistent | L0 | manual (EEPROM) |

**Final:** L0. No software access.

## AUTO HR% (HCS only)

| Direction | Level | Evidence |
|-----------|-------|----------|
| Physical button | L0 | manual |
| IR remote | L0 | manual |
| Local sensor trigger | L0 | manual |
| Device → software (state change broadcast) | L2 (indirect) | when triggered, device switches to S5+M2, broadcasts |
| Software → device | **NOT EXPOSED** | cannot set threshold |
| Persistent | L0 | manual (EEPROM) |

**Final:** L0 + L2 (indirect via S/M). Cannot control threshold or enable/disable.

## AUTO COMFORT (HCS only)

| Direction | Level | Evidence |
|-----------|-------|----------|
| Physical button | L0 | manual |
| Local sensor trigger | L0 | manual |
| Device → software | **NOT EXPOSED** | cycle time change has no broadcast |
| Software → device | **NOT EXPOSED** | no testable surface |
| Persistent | L0 | manual |

**Final:** L0. No software access.

## TIMED BOOST

| Direction | Level | Evidence |
|-----------|-------|----------|
| Physical button | L0 | manual |
| IR remote | L0 | manual |
| Device → software (activation broadcast) | L2 (inferred, S5) | unverified specifically |
| Device → software (expiry broadcast) | L2 (inferred, S(prev)) | unverified |
| Software → device | **NOT EXPOSED** | no testable surface |
| Persistent | L0 | manual (30 min timer) |

**Final:** L0. No software control.

## Humidity threshold (60/75/90%)

| Direction | Level | Evidence |
|-----------|-------|----------|
| Physical button | n/a (no button) | manual |
| IR remote | L0 | manual |
| Device → software | **NOT EXPOSED** | never broadcast |
| Software → device | **NOT EXPOSED** | no testable surface |
| Persistent | L0 | manual (EEPROM) |

**Final:** L0. No software access.

## Filter timer (90/180/365)

| Direction | Level | Evidence |
|-----------|-------|----------|
| Physical button | n/a | manual |
| IR remote | L0 | manual |
| Device → software | **NOT EXPOSED** | never broadcast |
| Software → device | **NOT EXPOSED** | no testable surface |
| Persistent | L0 | manual |

**Final:** L0. No software access.

## Filter reset

| Direction | Level | Evidence |
|-----------|-------|----------|
| IR remote | L0 | manual |
| Device → software | **NOT EXPOSED** | not broadcast |
| Software → device | **NOT EXPOSED** | no testable surface |

**Final:** L0. No software access.

## MASTER / SLAVE

| Direction | Level | Evidence |
|-----------|-------|----------|
| Physical button sequence | L0 | manual |
| Device → software | **NOT EXPOSED** | no broadcasts |
| Software → device | **NOT EXPOSED** | no testable surface |
| Persistent | L0 | manual (EEPROM) |

**Final:** L0. No software access.

## EVEN / ODD

Same as MASTER/SLAVE. Final: L0.

## Network SSID (VOR_XXXXXXXX)

| Direction | Level | Evidence |
|-----------|-------|----------|
| Physical button sequence | L0 | manual |
| Software read (SSID via WiFi scan) | L2 | netsh scan |
| Software change | **NOT EXPOSED** | no testable surface |
| Device → software (SSID change broadcast) | **NOT EXPOSED** | not implemented in painlessMesh |

**Final:** L0 + L2 (read only).

## Programming mode

| Direction | Level | Evidence |
|-----------|-------|----------|
| Physical button sequence | L0 | manual |
| Device → software (entry/exit broadcast) | **NOT EXPOSED** | not observed |
| Software → device | **NOT EXPOSED** | no testable surface |

**Final:** L0. No software access.

## Remote I/O 1 (clean contact)

| Direction | Level | Evidence |
|-----------|-------|----------|
| Hardware (clean contact closure) | L0 | manual |
| Device → software (activation broadcast) | **NOT EXPOSED** | not observed |
| Software → device | **NOT EXPOSED** | not a software feature |

**Final:** L0. Hardware only.

## Mesh topology (subs)

| Direction | Level | Evidence |
|-----------|-------|----------|
| Device → software (NODE_SYNC) | L2 | session 10 |
| Software → device (our NODE_SYNC) | L2 | session 10 |
| Software read | L2 | session 10 |
| Software change | L2 (impossible beyond join) | standard painlessMesh |

**Final:** L2. Readable and joinable.

## Mesh time (TIME_SYNC)

| Direction | Level | Evidence |
|-----------|-------|----------|
| Device → software | L2 | session 10 |
| Software → device | L2 | session 10 |
| Software read | L2 | session 10 (offset calculated) |
| Software change | L2 (offset adjustment) | standard painlessMesh |

**Final:** L2. Full mesh time sync.

## Firmware version

| Direction | Level | Evidence |
|-----------|-------|----------|
| Device → software | **NOT EXPOSED** | not broadcast |
| Software → device | **NOT EXPOSED** | no OTA, no version report |

**Final:** L0. No software access.

## OTA firmware update

| Direction | Level | Evidence |
|-----------|-------|----------|
| Physical | n/a | no documented OTA path |
| Mesh | **NOT EXPOSED** | painlessMesh OTA not enabled |
| Software | **NOT EXPOSED** | no testable surface |

**Final:** L0. No OTA path.

## Sensor: Humidity (HCS)

| Direction | Level | Evidence |
|-----------|-------|----------|
| Local sensor | L0 | manual |
| Device → software | **NOT EXPOSED** | not broadcast |
| Software → device | **NOT EXPOSED** | no testable surface |

**Final:** L0. No software access.

## Sensor: Temperature (HCS)

Same as Humidity. Final: L0.

## Sensor: Ambient Light (HCS)

Same as Humidity. Final: L0.

## Summary by maximum level

| Level | Features |
|-------|----------|
| **L0 (documented physical only)** | Power, AUTO NIGHT, AUTO HR% (control), AUTO COMFORT, TIMED BOOST, Humidity threshold, Filter timer, Filter reset, MASTER/SLAVE, EVEN/ODD, Programming, Remote I/O, Firmware version, OTA, Sensors |
| **L2 (readable from mesh)** | Speed (RX), Mode (RX), Mesh topology, Mesh time, Current SSID (via scan) |
| **L3 (writable to mesh)** | Speed (TX) **REJECTED**, Mode (TX) **REJECTED** — all other L3 features NOT EXPOSED |

## What HA can implement

Based on the matrix, a Home Assistant integration can expose:

**Entities:**
- `fan` (with 5 speed steps) - L2: read state from last S broadcast, no control
- `select` (with 4 modes) - L2: read state from last M broadcast, no control
- `sensor`:
  - current_speed (L2)
  - current_mode (L2)
  - mesh_node_count (L2)
  - mesh_time_offset_us (L2)
  - last_seen_seconds (L2)
  - device_node_id (L2)
  - device_ip (L2)
  - device_bssid (L2)
  - device_ssid (L2)
- `binary_sensor`:
  - device_online (L2, based on connection state)

**NOT possible:**
- Software control of speed/mode (TX fails)
- Reading sensor values (RH, temp, light)
- Reading filter state
- Setting any configuration (thresholds, MASTER/SLAVE, SSID)
- Reading firmware version
- OTA updates

## Final answer to "What is the MAXIMUM software-only capability?"

**Observation-only integration.**

The Vortice 12443 HRW 30 MONO EVO HCS WiFi exposes:
- Current fan speed and mode (last broadcast)
- Mesh topology (subs array)
- Mesh time sync
- Connection state

It does NOT expose:
- Software control of any function
- Sensor data
- Configuration
- Firmware information
- Any "hidden" or undocumented feature

The mesh interface is **a read-only state broadcast channel**
for the device's current S/M, with standard painlessMesh
topology and time sync as the only two-way features.

— End —
