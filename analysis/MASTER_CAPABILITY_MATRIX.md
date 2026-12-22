# MASTER CAPABILITY MATRIX — Vortice 12443

> **[CORRECTED 2026-09-30]** Claims in this document labeled "EXPERIMENTALLY VERIFIED" for mesh **control** (S/M → physical reaction) are superseded by `analysis/26_SM_CONTROL_CONTRADICTION.md`: the 05/09 evidence is anecdotal/confounded (no device echo anywhere in any capture; the dashboard "end-to-end" corroboration was a self-capture from=0x12345750). Mesh TX read-only stands as **STRONGLY SUPPORTED**, not verified; the 5-minute blinded S1→S5 pattern test remains open (HUMAN ACTION REQUIRED). Sessions 9–12 "correct wire format" premise is inverted: device sends `S<n>`+CR = wire `5c 72` (one backslash + r = JSON escape for CR), not `5c 5c 72`; both variants still drew 0 responses.

Date: 2026-09-05 (session 3)
Legend: DOCUMENTED / OBSERVED / EXPERIMENTALLY VERIFIED / SOURCE VERIFIED /
INFERRED / HYPOTHESIS / UNKNOWN / UNSUPPORTED

## Capabilities from official manual (DOCUMENTED)

| Capability | Evidence source | Firmware layer? | Observed? | Command? | Response? | Telemetry? | Physical confirmation? | Confidence | Notes |
|-----------|----------------|-----------------|-----------|----------|-----------|------------|------------------------|------------|-------|
| ON/OFF / standby | manual | app | NO | UNKNOWN | UNKNOWN | UNKNOWN | NO | UNKNOWN | no mesh msg seen on button press |
| Speed 1-5 | manual | app | YES | S1-S5\r | none | state broadcast | YES | EXPERIMENTALLY VERIFIED | type 8 broadcast |
| Mode 0-3 | manual | app | YES | M0-M3\r | none | state broadcast | YES | EXPERIMENTALLY VERIFIED | type 8 broadcast |
| Heat recovery | manual | app | UNKNOWN | UNKNOWN | UNKNOWN | UNKNOWN | NO | UNKNOWN | likely M-mode |
| Intake | manual | app | UNKNOWN | UNKNOWN | UNKNOWN | UNKNOWN | NO | UNKNOWN | likely M-mode |
| Extraction | manual | app | UNKNOWN | UNKNOWN | UNKNOWN | UNKNOWN | NO | UNKNOWN | likely M-mode |
| Natural ventilation | manual | app | UNKNOWN | UNKNOWN | UNKNOWN | UNKNOWN | NO | UNKNOWN | likely M-mode |
| Auto HR% | manual | app | UNKNOWN | UNKNOWN | UNKNOWN | UNKNOWN | NO | UNKNOWN | FUNCTION button |
| Auto Comfort | manual | app | UNKNOWN | UNKNOWN | UNKNOWN | UNKNOWN | NO | UNKNOWN | FUNCTION button |
| Auto Night | manual | app | UNKNOWN | UNKNOWN | UNKNOWN | UNKNOWN | NO | UNKNOWN | FUNCTION button |
| Timed boost | manual | app | UNKNOWN | UNKNOWN | UNKNOWN | UNKNOWN | NO | UNKNOWN | remote only? |
| Humidity threshold | manual | app | UNKNOWN | UNKNOWN | UNKNOWN | UNKNOWN | NO | UNKNOWN | remote only? |
| Filter timer/status | manual | app | UNKNOWN | UNKNOWN | UNKNOWN | UNKNOWN | NO | UNKNOWN | |
| Cycle time 1-2 min | manual | app | UNKNOWN | UNKNOWN | UNKNOWN | UNKNOWN | NO | UNKNOWN | |
| MASTER/SLAVE | manual | app | UNKNOWN | UNKNOWN | UNKNOWN | UNKNOWN | NO | UNKNOWN | programming sequence |
| EVEN/ODD | manual | app | UNKNOWN | UNKNOWN | UNKNOWN | UNKNOWN | NO | UNKNOWN | programming sequence |
| Remote input (dry contact) | manual | app | UNKNOWN | UNKNOWN | UNKNOWN | UNKNOWN | NO | UNKNOWN | |
| RH sensor | manual | HCS hw | UNKNOWN | UNKNOWN | UNKNOWN | UNKNOWN | NO | UNKNOWN | |
| Temperature sensor | manual | HCS hw | UNKNOWN | UNKNOWN | UNKNOWN | UNKNOWN | NO | UNKNOWN | |
| Ambient light sensor | manual | HCS hw | UNKNOWN | UNKNOWN | UNKNOWN | UNKNOWN | NO | UNKNOWN | |

## Mesh transport (SOURCE VERIFIED painlessMesh)

| Capability | Evidence | Notes |
|-----------|----------|-------|
| TCP 5555 | OBSERVED | painlessMesh default |
| null-terminated JSON | OBSERVED | |
| nodeId = last 4 bytes softAP MAC | SOURCE VERIFIED | encodeNodeId |
| AP IP 10.77.99.1 from nodeId | SOURCE VERIFIED | apInit formula |
| type 3 TIME_DELAY | OBSERVED | responds msg.type 2 |
| type 4 TIME_SYNC | OBSERVED | msg 0/1/2 |
| type 5/6 NODE_SYNC | OBSERVED | topology tree in subs |
| type 7 CONTROL | UNSUPPORTED | deprecated in painlessMesh |
| type 8 BROADCAST | OBSERVED | app payload = string |
| type 9 SINGLE | OBSERVED | relayed |
| type 10/11/12 OTA | UNKNOWN | no response to probes |
| time sync adopt() logic | SOURCE VERIFIED | matches observed |

## Application layer (Vortice-specific)

| Capability | Command | Observed | Verified | Notes |
|-----------|---------|----------|----------|-------|
| Speed | S1-S5\r | YES (device-emitted) | YES (fan reacts) | type 8 |
| Mode | M0-M3\r | YES (device-emitted) | YES (LEDs react) | type 8 |
| Power | P0/P1? | NO | NO | sent, reaction unconfirmed |
| Function | F0/F1? | NO | NO | sent, reaction unconfirmed |
| Boost | B0/B1? | NO | NO | sent, reaction unconfirmed |
| Night | N0/N1? | NO | NO | sent, reaction unconfirmed |
| Humidity | H0/H1? | NO | NO | sent, reaction unconfirmed |
| Auto | A0/A1? | NO | NO | sent, reaction unconfirmed |
| Telemetry | ? | NO | NO | no spontaneous sensor data |
| Query | ? | NO | NO | not yet tested |

## Key open questions

1. Does ON/OFF (power) generate a mesh message? (user pressed it, no msg seen)
2. Does FUNZIONE generate a mesh message? (user pressed it, no msg seen)
3. Does the IR remote generate different messages than buttons?
4. Is there a query/response mechanism?
5. Is there any telemetry (sensors, filter, state)?
6. What do M0-M3 map to exactly (intake/extraction/recovery/natural)?
7. Are there multi-digit or parameterized commands?
8. Does the device respond to SINGLE (type 9) differently than BROADCAST (type 8)?
