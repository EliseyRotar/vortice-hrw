# 14 — SESSION 6 FINAL REPORT

Date: 2026-09-09

## SESSION 6 RESULT

### Strongest discovery

The VORTICE HRU app (both v2.1.13 Cordova and v3.0.9 React Native) is a
**cloud-first controller for the BRAVO ecosystem and centralized HRU
line**. Its local device interface is the **Texas Instruments SimpleLink
provisioning API** (HTTP on the device SoftAP at 10.123.45.1:80, with
/hello, /api/1/wlan/profile_add, /api/1/netapp/set_urn, /mqtt_config),
plus mDNS discovery (_vtx-iot._tcp.) and AWS IoT MQTT for cloud
telemetry/control.

### Is 12443 directly supported?

**NO.** Zero occurrences of 12443, HRW, HRW30, MONO EVO, HCS, or
VORTICE_HRW in either APK (JS bundles + DEX + resources).

### Does HRW appear in code?

**NO.** The app's "Mono" model type is the BRAVO MONO (VOC-sensor
ventilator), not the HRW MONO EVO. The app's "HRU" model type is the
centralized VORT HR 300 NETI / FLAT EVO line.

### Does TCP/5555 appear?

**NO.** Zero matches in both APKs.

### Can VORTICE HRU communicate with HRW?

**NO.** Different silicon (TI SimpleLink vs ESP32), different discovery
(SSID prefix "VORTICE" + mDNS vs fixed VORTICE_HRW), different transport
(HTTP/MQTT vs TCP 5555 painlessMesh). No code path exists.

### What does BRAVO-S provisioning reveal?

The complete TI SimpleLink provisioning state machine (discovery →
SoftAP connect → /hello → set name → WiFi credentials → confirm →
reboot → mDNS rediscovery → cloud registration → MQTT cert injection).
This is architecturally unrelated to the HRW ESP32, which has no
provisioning interface at all.

### Does any telemetry exist?

For BRAVO/BRAVO-S/HRU-NETI: YES (cloud MQTT: temp, humidity, VOC, aqi,
co2, pm10, pm25, bypass/nofrost alarms, filter alarm).
For HRW 12443: NO (no cloud, no MQTT, no telemetry path — consistent
with all prior sessions).

### Do any hidden controls exist?

For HRW 12443: NO. The app's hidden capabilities (force-update,
reset-filters-alarm, phone-pairing, scenarios) are cloud APIs for other
product lines.

### Does VorticeNET add anything?

NO. No VorticeNET artifact exists publicly (removed from Play, no
mirrors, no Wayback captures). Nothing to analyze.

### Best software-only architecture

**ARCHITECTURE A** (unchanged):

```
Home Assistant
 ↓
software painlessMesh node (vortice_mesh_node.py)
 ↓
TCP 5555
 ↓
HRW 12443
```

Architecture B (official app protocol) is impossible: the app has no
HRW protocol.

### Remaining unknowns

1. Auto HR% humidity-triggered transition (needs humidity > threshold)
2. Timed Boost 30-min expiry broadcast (needs 35-min capture)
3. Programming-sequence mesh traffic (needs physical button sequences)
4. Boot-time ESP_7B4D63 window (needs power-cycle capture)

### Next experiments (only if genuinely valuable)

- Timed Boost expiry capture (35 min, passive) — confirms the last
  state-transition broadcast hypothesis
- Boot capture — confirms ESP_7B4D63 is the ESP32 default softAP flash
- Both are optional; the capability surface is already fully mapped.

## Final answer to the mission question

**D) NO — the official Vortice software is unrelated to 12443.**

The VORTICE HRU app reveals no additional usable software-only control,
telemetry, configuration, diagnostics, provisioning, or alternative
network path for the HRW 30 MONO EVO HCS WiFi 12443. The painlessMesh
S/M protocol remains the complete software-accessible surface.
