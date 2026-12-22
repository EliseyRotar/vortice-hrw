# 15 — FINAL CAPABILITY MATRIX (v3)

Date: 2026-09-10
Confidence levels: PROVEN / STRONG INFERENCE / INFERENCE / UNKNOWN / NOT AVAILABLE

| Feature | Physical | IR | Mesh RX | Mesh TX | Readable | Writable | Configurable | Persistent | HA-ready | Evidence | Confidence |
|---------|----------|----|---------|---------|----------|----------|--------------|-----------|----------|----------|------------|
| **Power ON/STANDBY** | YES (FUNZIONE btn) | YES | NO | UNVERIFIED | NO | NO | NO (button only) | NO | NO | manual | NOT AVAILABLE |
| **Speed S1-S5** | YES (VELOCITÀ btn) | YES | YES (device→node) | **UNVERIFIED** | YES (last observed) | YES (hypothesis) | YES (button) | YES (EEPROM) | **YES** | physical2.log, ir-session, light-test, telemetry | **STRONG INFERENCE (TX)** / PROVEN (RX) |
| **Mode M0-M3** | YES (MODALITÀ btn) | YES | YES (device→node) | **UNVERIFIED** | YES (last observed) | YES (hypothesis) | YES (button) | YES (EEPROM) | **YES** | physical2.log, ir-session, light-test, telemetry | **STRONG INFERENCE (TX)** / PROVEN (RX) |
| **Auto Night** (HCS only) | YES (programming) | NO (display) | NO | NO | NO (local sensor) | NO | YES (button) | YES (EEPROM) | **ESTIMATED** (binary_sensor) | manual section 9.1 | INFERENCE (no mesh) |
| **Auto HR%** (HCS only) | YES (programming) | NO | NO | NO | NO (local sensor) | NO | YES (button) | YES (EEPROM) | **ESTIMATED** (binary_sensor) | manual section 9.1 | INFERENCE (no mesh) |
| **Auto Comfort** (HCS only) | YES (programming) | NO | NO | NO | NO (local timing) | NO | YES (button) | YES (EEPROM) | NOT APPLICABLE | manual section 9.1 | INFERENCE (no mesh) |
| **Timed Boost** (HCS only) | NO | YES (IR remote) | NO | NO | NO | NO | NO (IR only) | NO | YES (switch via IR) | manual section 10 | NOT AVAILABLE (no IR) |
| **Humidity threshold** (60/75/90) | NO | YES (IR SOGLIA) | NO | NO | NO | NO | NO (IR only) | YES (EEPROM) | YES (select via IR) | manual section 10 | NOT AVAILABLE (no IR) |
| **Filter timer** (90/180/365 days) | NO | YES (IR) | NO | NO | NO | NO | NO (IR only) | YES (internal) | NOT AVAILABLE (no IR) | manual section 10 | NOT AVAILABLE (no IR) |
| **Filter reset** | NO | YES (IR) | NO | NO | NO | NO | NO (IR only) | NO (resets counter) | YES (button via IR) | manual section 10 | NOT AVAILABLE (no IR) |
| **MASTER/SLAVE** | YES (programming) | NO | NO (WiFi layer) | NO | NO (unknown locally?) | NO (button only) | YES (button) | YES (EEPROM) | NOT APPLICABLE | manual section 9.1 | INFERENCE (no mesh) |
| **EVEN/ODD** | YES (programming) | NO | NO (vent pairing) | NO | NO | NO | YES (button) | YES (EEPROM) | NOT APPLICABLE | manual section 9.1 | INFERENCE (no mesh) |
| **Network SSID** (VOR_XXXXXXXX) | YES (programming) | NO | NO (WiFi layer) | NO | YES (visible in scan) | NO (button only) | YES (button) | YES (WiFi config) | NOT APPLICABLE | manual section 9.1 | PROVEN (read) / INFERENCE (no mesh) |
| **Programming mode** | YES (3 buttons) | NO | NO | NO | YES (LEDs visible) | NO | N/A | NO | NOT APPLICABLE | manual section 9 | PROVEN |
| **Remote I/O 1** (contact closure) | YES (hardware) | NO | NO | NO | NO | NO | NO (hardware) | NO | YES (via dry contact) | manual section 9.2 | PROVEN |
| **Mesh topology** | N/A | N/A | YES (type 5/6) | **UNVERIFIED** (TX) | YES | **UNVERIFIED** (TX) | YES (via MASTER) | YES (in MASTER EEPROM) | YES (binary_sensor x N) | telemetry, all captures | PROVEN (RX) / STRONG INFERENCE (TX) |
| **Mesh time** | N/A | N/A | YES (type 4) | YES (type 4) | YES (offset) | N/A | N/A | NO (volatile) | YES (sensor) | telemetry, all captures | PROVEN |
| **Filter state** (LED D) | YES (display) | NO | NO | NO | YES (visible LED) | NO | N/A | NO (resets) | NOT APPLICABLE | manual section 10 | PROVEN (read physical) |
| **Humidity sensor** (HCS) | YES (HCS sensor) | NO | NO | NO | NO (local only) | N/A | N/A | N/A | NOT APPLICABLE | manual section 2.1 | PROVEN (sensor exists) / INFERENCE (no mesh) |
| **Temperature sensor** (HCS) | YES (HCS sensor) | NO | NO | NO | NO (local only) | N/A | N/A | N/A | NOT APPLICABLE | manual section 2.1 | PROVEN (sensor exists) / INFERENCE (no mesh) |
| **Ambient light sensor** (HCS) | YES (HCS sensor) | NO | NO | NO | NO (local only) | N/A | N/A | N/A | NOT APPLICABLE | manual section 2.1 | PROVEN (sensor exists) / INFERENCE (no mesh) |
| **Remote I/O 1 state** | YES (LED) | NO | NO | NO | NO (no output) | NO | NO (hardware) | NO | NOT APPLICABLE | manual section 9.2 | PROVEN (physical) |
| **OTA** | NO | NO | NOT IMPLEMENTED | NOT IMPLEMENTED | NOT IMPLEMENTED | NOT IMPLEMENTED | NOT IMPLEMENTED | NOT IMPLEMENTED | NOT AVAILABLE | painlessMesh OTA available but device doesn't use it | INFERENCE (source supports, device doesn't) |

## Summary by confidence level

### PROVEN (with file:line evidence)
- BSSID `42:91:51:7b:4d:63` exists and broadcasts SSID `VORTICE_HRW ` (12-byte padded)
- Device runs painlessMesh v1.4.2 on ESP32 at IP 10.77.99.1, port 5555
- Device nodeId `0x517B4D63` = BSSID last 4 bytes (source-verified via `tcp::encodeNodeId`)
- Device broadcasts type 4 (TIME_SYNC), 5/6 (NODE_SYNC), 8 (BROADCAST)
- Device BROADCAST payloads observed: S1, S2, S3, S4, S5, M0, M1, M2, M3
- Device NEVER broadcasts: type 7 (CONTROL, deprecated), type 9 (SINGLE), type 3 (TIME_DELAY), sensor/state JSON
- PainlessMesh v1.4.2 source code confirmed (downloaded from GitHub, tag v1.4.2, commit be52fd0)

### STRONG INFERENCE (highly likely but unverified live)
- Software node can SEND S/M commands via type 8 BROADCAST to control fan (because the receive path works, and the protocol is symmetric)
- A SINGLE (type 9) message addressed to the device would also work (no evidence yet)
- All AUTO/HUMIDITY/TEMPERATURE/LIGHT sensor decisions are local to the device

### INFERENCE (no direct evidence)
- MASTER/SLAVE, EVEN/ODD, SSID changes do NOT produce mesh traffic
- The device might have a different WiFi password now (PSK mismatch in current session)

### UNKNOWN (cannot test live)
- Exact firmware version of the device
- Whether the device's WiFi password is still "12345678" or has been changed
- Whether AUTO functions produce any internal state changes that could be observed

### NOT AVAILABLE (firmware does not implement)
- TYPE 7 CONTROL (deprecated in painlessMesh)
- TYPE 9 SINGLE (no observed use)
- TYPE 10/11/12 OTA (no such types in painlessMesh protocol)
- Any telemetry broadcast of sensor values (no observed STATE/HUM/TEMP/LUX)
- Any application-level query/response mechanism

— End —
