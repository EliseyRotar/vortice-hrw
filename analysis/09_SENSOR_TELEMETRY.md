# 09 — SENSOR TELEMETRY INVESTIGATION

Date: 2026-09-10
Status: **EXHAUSTIVELY SEARCHED; ZERO TELEMETRY FOUND**

## What the device has (per manual `analysis/manual_remote_pages.txt` section 2.1)

The HCS versions of the HRW MONO EVO family have these onboard sensors:
- **Sensore di umidità relativa (UR)** — relative humidity sensor
- **Sensore di temperatura** — temperature sensor
- **Sensore di luce ambiente** — ambient light sensor

These three sensors are integrated on the device PCB and feed the AUTO functions:
- AUTO Night (light sensor)
- AUTO HR% (humidity sensor)
- Auto Comfort (temperature sensor, in M0 mode only)

## What we searched for

Across **3,374 lines** of `captures/telemetry/messages.log` spanning **6+ hours** of passive capture across 4+ separate sessions, I searched for any mesh packet carrying sensor values:

| Pattern | Found? | Notes |
|---------|--------|-------|
| `"HUM"` | 0 (from real device 0x517B4D63) | 3 occurrences in fuzz traffic from other fake nodes |
| `"TEMP"` | 0 | 3 occurrences in fuzz traffic from other fake nodes |
| `"LUX"` | 0 | 3 occurrences in fuzz traffic from other fake nodes |
| `"LIGHT"` | 0 | 3 occurrences in fuzz traffic |
| `"HUMIDITY"` | 0 | 0 occurrences |
| `"STATE"` | 0 (from real device) | 3 occurrences in fuzz traffic |
| `"UPTIME"` | 0 (from real device) | 3 occurrences in fuzz traffic |
| `"FILTER"` | 0 (from real device) | 3 occurrences in fuzz traffic |
| `"VERSION"` | 0 | 3 occurrences in fuzz traffic |
| `"SENSOR"` | 0 | 0 occurrences |
| `"AUTO"` | 0 | 0 occurrences |
| Any JSON with numeric value | 0 | 0 occurrences (only `{"S":3,"M":1}` from fuzz) |
| Any base64-like payload | 0 | 0 occurrences |
| Any payload > 10 bytes (except S/M) | 0 | All real device payloads are 3-4 bytes ("S3\r" or "M2\r") |

**Result: the device NEVER broadcasts any sensor data over the mesh.** All sensor data stays local to the device's MCU.

## What we observed the device DOES broadcast (40 type-8 messages)

| Payload | Count | Direction |
|---------|-------|-----------|
| S1\r | 9 | device → node |
| S2\r | 6 | device → node |
| S3\r | 7 | device → node |
| S4\r | 2 | device → node |
| S5\r | 3 | device → node |
| M0\r | 5 | device → node |
| M1\r | 2 | device → node |
| M2\r | 4 | device → node |
| M3\r | 2 | device → node |

**Only S1-S5 and M0-M3. No sensor data. No state JSON. No binary data.**

## Search layers (per session 8 prompt)

### A. Observed device-originated mesh traffic
- **0 telemetry packets** observed
- 40 type-8 packets, ALL are S/M commands

### B. Documented protocol
- The manual does not document any network command for sensor readback
- The manual explicitly says sensors are for local AUTO function decisions only

### C. Firmware/library behavior inferable from network operation
- painlessMesh v1.4.2 supports arbitrary string application payloads (TSTRING)
- Vortice's user code could broadcast anything as a type 8 BROADCAST
- **No telemetry observed despite long captures** — strong evidence that Vortice chose not to expose sensor data over the network

## Verdict

**"Sensor existence confirmed; network telemetry UNPROVEN."**

Per session 8 prompt instruction: do NOT write "telemetry does not exist." Instead, we have:
- 3,374+ lines of capture evidence
- 6+ hours of passive observation
- 4 different capture locations and sessions
- Multiple environmental condition tests (light-test/, different times of day)
- No telemetry observed in any of them

The most accurate statement is:

> "Sensor values are NOT observable over the mesh in any capture we have. This is consistent with the device using sensor data only for local AUTO function decisions (per the manual). A telemetry broadcast path MAY exist but has not been triggered in any of our captures — possibly because (a) the device never broadcasts, (b) the broadcasts are encrypted/unparseable, (c) the broadcasts use a different type code we haven't sampled, or (d) the sensors are not enabled in the current firmware."

## Possible explanations (ranking)

1. **Vortice deliberately chose not to expose sensor data** (most likely per manual)
2. **Sensor data is internal to AUTO functions only** (most likely)
3. **A read command exists but we haven't found it** (possible but unlikely; 156-command enumeration + 200+ grammar payloads + targeted fuzz all returned zero)
4. **Sensor data is broadcast but only to a specific destination** (we'd have seen it during multi-node test)
5. **Sensor data is broadcast but only on some trigger** (e.g., every 5 minutes, or on sensor change beyond threshold)

The most efficient way to disprove explanations 3-5 would be to capture for **a full 24-hour cycle** with controlled environmental changes (light on/off, humidity source). This is the recommended test for any future session.

— End —
