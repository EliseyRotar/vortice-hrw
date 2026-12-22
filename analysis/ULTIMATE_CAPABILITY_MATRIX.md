# ULTIMATE CAPABILITY MATRIX — Vortice 12443

> **[CORRECTED 2026-09-30]** Claims in this document labeled "EXPERIMENTALLY VERIFIED" for mesh **control** (S/M → physical reaction) are superseded by `analysis/26_SM_CONTROL_CONTRADICTION.md`: the 05/09 evidence is anecdotal/confounded (no device echo anywhere in any capture; the dashboard "end-to-end" corroboration was a self-capture from=0x12345750). Mesh TX read-only stands as **STRONGLY SUPPORTED**, not verified; the 5-minute blinded S1→S5 pattern test remains open (HUMAN ACTION REQUIRED). Sessions 9–12 "correct wire format" premise is inverted: device sends `S<n>`+CR = wire `5c 72` (one backslash + r = JSON escape for CR), not `5c 5c 72`; both variants still drew 0 responses.

Date: 2026-09-09 (session 5)
Legend: DOCUMENTED / OBSERVED / EXPERIMENTALLY VERIFIED / SOURCE VERIFIED /
INFERRED / HYPOTHESIS / UNKNOWN / UNSUPPORTED

## CONTROL

| Capability | Documented | Physical | IR | Mesh command | Mesh verified | Confidence |
|-----------|-----------|----------|-----|--------------|---------------|------------|
| Speed 1-5 | YES | YES | YES | `S<1-5>\r` type 8/9 | EXPERIMENTALLY VERIFIED (fan reacts) | VERY HIGH |
| Mode 0-3 | YES | YES | YES | `M<0-3>\r` type 8/9 | EXPERIMENTALLY VERIFIED (LEDs react) | VERY HIGH |
| Power on/off | YES | YES | YES | NONE | UNSUPPORTED (no mesh message) | VERY HIGH |
| Auto Night | YES | YES | YES | NONE | UNSUPPORTED | VERY HIGH |
| Auto HR% | YES | YES | YES | NONE | UNSUPPORTED | VERY HIGH |
| Auto Comfort | YES | YES | YES | NONE | UNSUPPORTED | VERY HIGH |
| Timed Boost | YES | YES | YES | NONE | UNSUPPORTED (activation silent) | HIGH |
| Humidity threshold | YES | YES | YES | NONE | UNSUPPORTED | VERY HIGH |
| Filter reset | YES | YES | programming | NONE | UNSUPPORTED | HIGH |
| MASTER/SLAVE | YES | YES | no | NONE | UNSUPPORTED | HIGH |
| EVEN/ODD | YES | YES | no | NONE | UNSUPPORTED | HIGH |
| SSID change | YES | YES | no | NONE | UNSUPPORTED (network-level observable) | HIGH |

## STATE / TELEMETRY

| Capability | Mesh readable? | How | Confidence |
|-----------|----------------|-----|------------|
| Speed | PARTIAL | device broadcasts on physical/IR change; locally tracked after mesh commands | VERY HIGH |
| Mode | PARTIAL | same | VERY HIGH |
| Power | PARTIAL | power-ON broadcasts S+M restore; power-OFF silent | HIGH |
| Temperature | NO | no telemetry path exists | VERY HIGH |
| Humidity | NO | no telemetry path exists | VERY HIGH |
| Ambient light | NO | light test: no broadcast | VERY HIGH |
| Filter state | NO | no broadcast | HIGH |
| Auto-function state | NO | no broadcast | VERY HIGH |
| Mesh topology | YES | type 5/6 subs tree | VERY HIGH |
| Mesh time | YES | type 4 time sync | VERY HIGH |
| Device uptime | PARTIAL | t1/t2 µs timestamps (wrap 71.6 min) | INFERRED |
| Firmware version | NO | no query mechanism | VERY HIGH |
| Errors/diagnostics | NO | no error messages | VERY HIGH |

## TRANSPORT

| Capability | Status | Confidence |
|-----------|--------|------------|
| TCP 5555 | OPEN | VERY HIGH |
| Node registration | WORKS | VERY HIGH |
| Node sync | WORKS | VERY HIGH |
| Time sync | WORKS | VERY HIGH |
| Broadcast relay | WORKS | VERY HIGH |
| Single routing | WORKS | VERY HIGH |
| OTA | NOT IMPLEMENTED (initOTA never called) | SOURCE VERIFIED |
| HTTP/mDNS/SSDP/UDP | NOT PRESENT | VERY HIGH |
| MAX_CONN | 4 (painlessMesh default) | SOURCE VERIFIED |

## SECURITY

| Weakness | Status | Confidence |
|----------|--------|------------|
| No application authentication | CONFIRMED (any registered node can command) | VERY HIGH |
| Replay attacks | CONFIRMED (no timestamps in app messages) | VERY HIGH |
| Source spoofing | CONFIRMED (from field not validated for app messages) | VERY HIGH |
| Node-sync impersonation | connection closed (safe) | VERY HIGH |
| Malformed payloads | ignored, no crash | VERY HIGH |
| Connection exhaustion | MAX_CONN=4 limits impact | SOURCE VERIFIED |

## HOME ASSISTANT ENTITY PLAN

| Entity | Supported? | Type | Source |
|--------|-----------|------|--------|
| Fan (5 speeds, 4 presets) | YES | fan | mesh |
| Mode select | YES | select | mesh |
| Speed sensor | YES | sensor | mesh + local tracking |
| Mode sensor | YES | sensor | mesh + local tracking |
| Power sensor | PARTIAL | binary_sensor | power-ON broadcast only |
| Mesh diagnostics | YES | diagnostics | mesh |
| Temperature/humidity/light | NO | — | not exposed |
| Filter | NO | — | not exposed |
| Boost/auto switches | NO | — | not exposed |
