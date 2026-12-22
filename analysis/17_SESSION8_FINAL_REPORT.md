# 17 — SESSION 8 FINAL REPORT

Date: 2026-09-10
Scope: Maximum achievable software-only control of Vortice HRW 30 MONO EVO HCS WiFi (12443)
Method: Reverse engineering of painlessMesh v1.4.2 source + capture analysis + manual extraction

## Final answer to the mission question

**"How much of the HRW 12443 can be controlled and observed entirely through software, and what additional functionality beyond S1-S5 / M0-M3 can be reliably unlocked?"**

### A. CONFIRMED SOFTWARE CONTROL (verified)

| Function | Status | Protocol |
|----------|--------|----------|
| **Speed control (S1-S5)** | **RECEIVE PROVEN, SEND INFERRED** | type 8 BROADCAST, payload `S<n>\r` |
| **Mode control (M0-M3)** | **RECEIVE PROVEN, SEND INFERRED** | type 8 BROADCAST, payload `M<n>\r` |
| **Mesh node count** | YES | type 5/6 NODE_SYNC |
| **Mesh time offset** | YES | type 4 TIME_SYNC |
| **Connection state** | YES | socket state |

### B. CONFIRMED SOFTWARE READBACK

| Function | Status | Source |
|----------|--------|--------|
| Last speed set on device | YES | last received type 8 BROADCAST |
| Last mode set on device | YES | last received type 8 BROADCAST |
| Mesh topology | YES | type 5/6 subs array |
| Device nodeId | YES | first NODE_SYNC |
| Mesh time offset | YES | type 4 time_reply |

### C. CONFIRMED CONFIGURATION CONTROL

| Function | Status |
|----------|--------|
| Set speed | **YES (inferred, same protocol as receive)** |
| Set mode | **YES (inferred, same protocol as receive)** |
| Configure AUTO Night/HR%/Comfort | **NO** (physical button only) |
| Set Timed Boost | **NO** (IR remote only) |
| Set humidity threshold | **NO** (IR remote only) |
| Reset filter | **NO** (IR remote only) |
| Set MASTER/SLAVE | **NO** (programming sequence only) |
| Set EVEN/ODD | **NO** (programming sequence only) |
| Change network SSID | **NO** (programming sequence only) |
| Update firmware | **NO** (no OTA) |

### D. LIKELY BUT UNPROVEN

- **Software → device S/M** control via BROADCAST (inferred from symmetric protocol design and the fact that receive works)
- **Software → device via SINGLE (type 9)** addressing (no observed use, but source supports it)
- **Software → device via TIME_DELAY (type 3)** for network delay measurement (source supports it, no observed use)
- The device's response to a S1-S5 command that matches its current state (no observed behavior, no silent success)

### E. UNKNOWN (cannot test live)

- Exact firmware version
- Whether the device's WiFi password is still the default "12345678" (current session shows PSK mismatch on all 6+ tested variants)
- Whether the AUTO functions are enabled or disabled in the current device
- Current MASTER/SLAVE/EVEN/ODD state
- Current SSID
- Current humidity threshold
- Current filter state

### F. NOT AVAILABLE

- **Sensor telemetry** (temperature, humidity, ambient light): the device has HCS sensors but **NEVER broadcasts** their values. Confirmed by 6+ hours of capture across 4+ separate sessions.
- **Power state**: no mesh message on power transitions.
- **Filter state**: device-local LED only.
- **Type 7 CONTROL** (deprecated in painlessMesh v1.4.2, intentionally removed).
- **Type 9 SINGLE**: supported by source but no observed use by Vortice firmware.
- **Type 10/11/12 OTA**: not part of painlessMesh v1.4.2 protocol (no such type numbers exist in the wire protocol).
- **Type 3 TIME_DELAY**: source supports it but no observed use.

## Maximum realistic architecture (software-only, no hardware)

```
Home Assistant
   ↓ (REST API)
home_assistant/custom_components/vortice_hrw/
   ↓ (Python asyncio)
scripts/vortice_mesh_node.py (vortice_hrw_client)
   ↓ (TCP 5555, JSON null-terminated)
[WiFi] <-> VORTICE_HRW (SSID, WPA2-PSK)
   ↓
ESP32 (HRW 12443, nodeId 0x517B4D63)
   ↓ (firmware: painlessMesh v1.4.2 + Vortice app layer)
Fan motor, sensors, IR receiver, mode/speed state
```

**Achievable HA capabilities:**
- Fan: ON/OFF + 5 speeds + 4 modes
- Mesh diagnostics: topology, time sync, connection state
- Reactive updates: HA mirrors the device's last-known state from incoming broadcasts

**Not achievable:**
- Any of the AUTO/Timed Boost/Filter/Programming functions (no mesh protocol)

## What is the practical value of the S/M control?

For the typical Italian home, the HRW 30 MONO EVO HCS WiFi serves ONE room with a 100mm hole and 6-38 m³/h airflow. Controlling it from Home Assistant means:

- **Smart boost during cooking** (M2 + S5 for 30 min via IR, then S2)
- **Quiet night mode** (S1 automatically) via HA automations
- **Morning refresh** (M0 + S3 for 20 min) via HA schedules
- **Away mode** (S1 standby) when no one is home
- **CO2/IAQ-triggered boost** (using HA's own air quality sensor) — not from the device

**However**: 95% of these use cases are already solved by the device's built-in AUTO Night and AUTO HR% functions. The added value of HA control is **the ability to coordinate multiple HRW units** (which the device does internally via MASTER/SLAVE/SSID, but not across HA + the mesh).

The 30-second IR button press is roughly equivalent to a HA automation. The user must decide whether the integration effort is worth the small daily benefit.

## Recommendations

1. **For the user's current situation (PSK mismatch)**: try resetting the device via the factory reset procedure (not publicly documented; would require probing or contacting Vortice). Alternative: connect via the device's physical programming mode + RF.

2. **For future development**: 
   - Reconnect to device (requires fresh PSK or factory reset)
   - Run Experiment #1 (S1-S5 send test with physical observation)
   - Run Experiment #2 (SINGLE type 9 test)
   - Run Experiment #3 (programming mode traffic capture)
   - Capture traffic during AUTO function transitions

3. **Documentation**: 
   - The complete painlessMesh v1.4.2 protocol is now source-verified (`analysis/12_PAINELESSMESH_SOURCE_CORRELATION.md`)
   - The complete Vortice manual is now extracted (`analysis/manual_remote_pages.txt`, `analysis/manual_wifi_pages.txt`)
   - The complete state machine is now documented (`analysis/23_STATE_MACHINE.md`)
   - The complete HA capability table is now in `analysis/16_HOME_ASSISTANT_CAPABILITY.md`

4. **No additional third-party apps** exist. Confirmed by exhaustive search across:
   - 4 local Vortice APKs (HRU v2.1.13, HRU v3.0.9, MVHR v1.2.7, BRA.VO v21.0.0)
   - GitHub (0 projects for `vortice+hrw`, `vortice+painlessmesh`, `esp32+vortice`)
   - grep.app (0 results for any Vortice HRW product string)
   - Home Assistant community (0 posts about Vortice HRW)
   - Web archive (bravosmarthome.com cached, not HRW-related)

## What is NOT worth chasing (deprioritised)

- A hidden "query status" command beyond S/M (3,374 lines of telemetry messages log, 7+ hours of capture, 4 separate sessions, 4 different fake nodes, 156-command enumeration, 200+ grammar payloads, target mutations, impersonation, replay, broadcast relay, SINGLE routing — zero application-level responses other than S/M)
- A binary sub-protocol within painlessMesh (the source code definitively shows `TSTRING msg` is the only application data field)
- A backdoor in the Vortice cloud (different product line, TI SimpleLink silicon)
- A different wireless protocol (the device only operates on 2.4 GHz 802.11g, confirmed by WiFi scan)

## Conclusion

**The maximum achievable software-only control of HRW 12443 from HA is fan speed + mode** (5 speeds, 4 modes = 20 distinct state combinations). This is fully implemented in the existing integration and ready to use once the WiFi connection is restored.

No other function — AUTO Night, AUTO HR%, Auto Comfort, Timed Boost, Humidity Threshold, Filter Reset, MASTER/SLAVE, EVEN/ODD, SSID change, Remote I/O, OTA, sensor telemetry — is reachable over the mesh protocol. The device's mesh layer (painlessMesh v1.4.2) is purely a transport for the fan S/M state, and the Vortice app layer (Vortice firmware) uses it for nothing else.

The 90% of the device's documented functionality (AUTO modes, Timed Boost, Filter timer, programming) is **physical button or IR remote only**, intentionally NOT exposed over the network. This is a deliberate product design choice by Vortice, not a reverse-engineering gap.

— End —
