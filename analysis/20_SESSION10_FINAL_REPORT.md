# 20 — SESSION 10 FINAL REPORT

**Date:** 2026-09-10
**Author:** Session 10 autonomous research agent
**Status:** Final report for the maximum-software-capability research.

## Executive summary

Session 10 was triggered by the user's directive to push beyond the
session 9 result ("S/M not a control API") and investigate ALL
remaining avenues for software access to the Vortice 12443 HRW.

**Final verdict:** The Vortice 12443's mesh interface is a
**read-only state broadcast channel** with standard painlessMesh
transport. The device accepts handshake, syncs time, and relays
broadcasts, but it does NOT:
- Apply received S/M commands
- Expose any sensor data
- Expose any configuration
- Implement any "hidden" or undocumented protocol

There is no second application layer. There is no Vortice-specific
mesh protocol. The firmware is a stock painlessMesh v1.4.2 with a
minimal "state broadcaster" app.

## What we re-verified

1. **S/M outbound control: REJECTED** (session 9 result, re-confirmed)
   - 4 different tests, 4 different nodeIds, full handshake each time
   - 0 responses to S3, S5, M0, M3 broadcasts
   - 0 responses to S3, M0 singles to device nodeId
   - 0 app messages received after any S/M send

2. **painlessMesh v1.4.2 SOURCE VERIFIED** (already done in session 8)
   - All 11 source files analyzed
   - No Vortice-specific extensions
   - Type 7 CONTROL is dead code
   - API is exactly as documented

3. **Type 7 CONTROL: dead code** (NEW in session 10)
   - Tested with 18 different payloads
   - 0 responses
   - Confirms painlessMesh source: type 7 has no handler

4. **Mesh routing works** (re-confirmed)
   - S/M broadcasts from our test node were RELAYED by the device
     to other nodes (the persistent 0x751A5669 received them)
   - This proves the mesh routing layer is functional
   - But the device does NOT apply them to itself

5. **Device subs persistence** (NEW observation)
   - The device's subs[] array persistently tracks the first
     registered nodeId (0x12345678 from session 1)
   - Duplicate nodeId connections are immediately closed
   - New nodes may not be added to subs even after handshake

## What we investigated and found to be local-only

- **MASTER/SLAVE/EVEN/ODD:** Manual + observation. Live test requires
  physical button operation. No mesh traffic documented or observed.
- **SSID management:** Manual describes VOR_XXXXXXXX format. Device
  is in default state. No VOR_ SSID observed. Live test requires
  physical button + power cycle.
- **AUTO NIGHT, AUTO HR%, AUTO COMFORT, TIMED BOOST:** All local-only
  decisions. May produce S/M broadcasts as a side effect (for AUTO HR%
  switching to S5+M2), but no dedicated mesh traffic.
- **Filter state:** Local-only. No mesh traffic.
- **Sensor data (RH, temp, light):** Local-only. No mesh traffic.
- **Boot/ESP_7B4D63:** Source-verified as default ESP32 fallback.
  No observation of this SSID during normal operation.
- **Power state:** Power-ON broadcasts S+M (state restore). Power-OFF
  does NOT broadcast. Standby cannot be detected from mesh alone.

## What we did NOT find

- No second application layer
- No Vortice-specific mesh protocol extension
- No "hidden" command that bypasses the S/M filter
- No undocumented type or routing
- No remote control of any kind
- No firmware version exposure
- No OTA path
- No service tool, installer tool, or PC software from Vortice
- No third-party Vortice HRW firmware on GitHub, GitLab, grep.app,
  web search, or any other source

## Final capability matrix

The complete L0-L5 classification is in `18_FINAL_CAPABILITY_MATRIX.md`.

**Maximum software-only capability: L2 (read-only).**

The device exposes:
- Current speed and mode (via S/M broadcasts)
- Mesh topology (via NODE_SYNC)
- Mesh time (via TIME_SYNC)
- Connection state (via TCP 5555)
- WiFi network info (via WiFi scan)

The device does NOT expose:
- Any control surface
- Any sensor data
- Any configuration
- Any firmware information

## Home Assistant reality

The current HA integration (built in session 5) provides FAKE
control: it sends S/M, the device ignores it, the dashboard
updates its local state, the HA UI updates, but the fan does
not change.

**Recommendation: refactor to read-only mode.**

The honest HA integration should expose:
- `sensor.current_speed`
- `sensor.current_mode`
- `sensor.mesh_node_count`
- `sensor.device_node_id`
- `sensor.last_seen`
- `binary_sensor.device_online`

Without any `fan.set_speed` or `select.select_option` actions.

## High-value next steps (HUMAN ACTION REQUIRED)

These are experiments that CANNOT be done by software alone.
They require physical interaction with the device.

1. **Power cycle test:** Pull mains, restore, observe ESP_7B4D63
   flash during boot.
2. **Programming mode test:** Enter programming mode, try each
   sequence, capture mesh traffic for changes.
3. **Set unique SSID test:** Configure as MASTER + Set unique
   SSID, observe new SSID, test connection to it.
4. **Timed Boost test:** Activate boost, wait 30 min, observe
   S5-then-S(previous) sequence.
5. **Light sensor differential test:** With AUTO NIGHT enabled,
   change ambient light rapidly, observe S transitions.
6. **Humidity test:** Increase humidity above 75%, observe
   device switch to S5+M2.
7. **Power OFF/ON test:** Use FUNZIONE button or IR, observe
   whether standby produces any traffic.

**Without these human tests, the following remain UNKNOWN:**
- Whether `ESP_7B4D63` actually appears during boot
- Whether programming mode operations produce any mesh traffic
- Whether TIMED BOOST expiry produces S(previous) broadcast
- Whether AUTO NIGHT/HR% produce sensor-triggered broadcasts
- Whether the device has any post-power-on state we haven't seen

## Conclusion

**The Vortice VORT HRW 30 MONO EVO HCS WiFi (12443) is a
fundamentally read-only device over the mesh interface.**

Any Home Assistant integration, dashboard, or other software can
OBSERVE the device's current state (speed, mode, mesh topology)
but CANNOT control it or read its sensors via the existing
mesh/WiFi interface.

For actual control, the user requires:
- The physical FUNZIONE/VELOCITÀ/MODALITÀ buttons
- The IR remote
- A dry contact closure to Remote I/O 1
- Or a different product (e.g., BRA.VO M 12164) with IoT support

The mesh is for unit-to-unit synchronization, as the manual says.
It is not a software control channel.

— End —
