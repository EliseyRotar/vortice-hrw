# FINAL CAPABILITY MATRIX — Vortice 12443

> **[CORRECTED 2026-09-30]** Claims in this document labeled "EXPERIMENTALLY VERIFIED" for mesh **control** (S/M → physical reaction) are superseded by `analysis/26_SM_CONTROL_CONTRADICTION.md`: the 05/09 evidence is anecdotal/confounded (no device echo anywhere in any capture; the dashboard "end-to-end" corroboration was a self-capture from=0x12345750). Mesh TX read-only stands as **STRONGLY SUPPORTED**, not verified; the 5-minute blinded S1→S5 pattern test remains open (HUMAN ACTION REQUIRED). Sessions 9–12 "correct wire format" premise is inverted: device sends `S<n>`+CR = wire `5c 72` (one backslash + r = JSON escape for CR), not `5c 5c 72`; both variants still drew 0 responses.

Date: 2026-09-05 (session 3)
Legend: DOCUMENTED / OBSERVED / EXPERIMENTALLY VERIFIED / SOURCE VERIFIED /
INFERRED / HYPOTHESIS / UNKNOWN / UNSUPPORTED

## CONTROL

| Capability | Input | Transport | Direction | Response | Physical validation | Confidence |
|-----------|-------|-----------|-----------|----------|---------------------|------------|
| Speed 1-5 | `S<1-5>\r` | type 8 broadcast | PC→device | none (relay only) | YES (fan reacts) | EXPERIMENTALLY VERIFIED |
| Mode 0-3 | `M<0-3>\r` | type 8 broadcast | PC→device | none (relay only) | YES (LEDs react) | EXPERIMENTALLY VERIFIED |
| Speed via SINGLE | `S<1-5>\r` | type 9 single | PC→device | none | not individually confirmed | HYPOTHESIS (likely works) |
| Power on/off | — | — | — | — | — | UNSUPPORTED (no mesh message on power change) |
| Boost | — | — | — | — | — | UNSUPPORTED (S5 = boost speed) |
| Timed boost | — | — | — | — | — | UNSUPPORTED (no mesh message) |
| Night | — | — | — | — | — | UNSUPPORTED (S1 = night speed) |
| Auto HR% | — | — | — | — | — | UNSUPPORTED (no mesh message) |
| Auto Comfort | — | — | — | — | — | UNSUPPORTED (no mesh message) |
| Auto Night | — | — | — | — | — | UNSUPPORTED (no mesh message) |
| Humidity threshold | — | — | — | — | — | UNSUPPORTED (no mesh message) |
| Filter reset | — | — | — | — | — | UNSUPPORTED |
| MASTER/SLAVE | — | — | — | — | — | UNSUPPORTED (programming sequence only) |
| EVEN/ODD | — | — | — | — | — | UNSUPPORTED (programming sequence only) |
| SSID change | — | — | — | — | — | UNSUPPORTED (programming sequence only) |

## STATE / TELEMETRY

| Capability | Readable? | How | Confidence |
|-----------|-----------|-----|------------|
| Speed | PARTIAL | device broadcasts on physical change; locally tracked after mesh commands | HIGH |
| Mode | PARTIAL | same | HIGH |
| Power | NO | no broadcast on power change | UNSUPPORTED |
| Temperature | NO | no telemetry observed (2h+ passive + queries) | UNSUPPORTED |
| Humidity | NO | no telemetry observed | UNSUPPORTED |
| Ambient light | NO | no telemetry observed | UNSUPPORTED |
| Filter state | NO | no telemetry observed | UNSUPPORTED |
| Auto-function state | NO | no telemetry observed | UNSUPPORTED |
| Mesh topology | YES | type 5/6 subs tree | VERIFIED |
| Mesh time | YES | type 4 time sync | VERIFIED |
| Device uptime | PARTIAL | t1/t2 µs timestamps (wraps 71.6 min) | INFERRED |
| Firmware version | NO | no query response | UNSUPPORTED |
| Errors/diagnostics | NO | no error messages observed | UNSUPPORTED |

## CONFIGURATION

| Capability | Readable? | Writable? | Confidence |
|-----------|-----------|-----------|------------|
| Humidity threshold | NO | NO | UNSUPPORTED |
| Cycle time | NO | NO | UNSUPPORTED |
| Filter interval | NO | NO | UNSUPPORTED |
| Role/parity | NO | NO | UNSUPPORTED |
| Mesh SSID | NO | NO | UNSUPPORTED |

## TRANSPORT

| Capability | Status | Confidence |
|-----------|--------|------------|
| TCP 5555 | OPEN | VERIFIED |
| Node registration | WORKS | VERIFIED |
| Node sync | WORKS | VERIFIED |
| Time sync | WORKS | VERIFIED |
| Broadcast relay | WORKS | VERIFIED |
| Single routing | WORKS | VERIFIED |
| OTA | NOT IMPLEMENTED | VERIFIED (no response to 10/11/12) |
| HTTP/mDNS/SSDP/UDP | NOT PRESENT | VERIFIED (full scan) |

## HOME ASSISTANT ENTITY PLAN

| Entity | Supported? | Type |
|--------|-----------|------|
| Fan (on/off, 5 speeds, 4 presets) | YES | fan |
| Mode select | YES (via fan preset) | select |
| Temperature sensor | NO | — |
| Humidity sensor | NO | — |
| Light sensor | NO | — |
| Filter sensor | NO | — |
| Power switch | NO | — |
| Boost switch | NO (S5 preset) | — |
| Diagnostics (nodeId, topology, mesh time) | YES | diagnostics |

## FINAL ANSWER

The firmware exposes over the mesh:
- CONTROL: speed (5 levels) + mode (4 modes) — VERIFIED
- STATE: speed/mode broadcasts on physical change — VERIFIED
- TELEMETRY: NONE (no sensors, no filter, no power state)
- CONFIGURATION: NONE
- DIAGNOSTICS: mesh topology + mesh time only

Everything else is local-only (buttons, IR remote, dry contact).
