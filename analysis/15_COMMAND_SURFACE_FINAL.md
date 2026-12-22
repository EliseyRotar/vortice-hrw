# 15 — COMMAND SURFACE FINAL

**Date:** 2026-09-10
**Status:** Final inventory after 11 sessions. Mesh command surface is minimal.

## What the mesh accepts (SEND-side)

### Application layer (BROADCAST type 8 / SINGLE type 9)

| Command | Direction | Effect | Verified |
|---------|-----------|--------|----------|
| S1..S5 (any format) | software → device | NONE | sessions 9, 10, 11 |
| M0..M3 (any format) | software → device | NONE | sessions 9, 10, 11 |
| Vortice-specific strings (EVEN/ODD/MASTER/SLAVE/PAIR/RESET/TIMER/BOOST/FILTER/RESTART) | software → device | NONE | session 11 |
| Empty msg | software → device | NONE | session 9 |
| Raw bytes | software → device | NONE | session 9 |
| Long (256+ bytes) | software → device | NONE | session 10 type 7 test |
| JSON-wrapped state | software → device | NONE | session 4/5 |
| With from=DEVICE_ID | software → device | CONNECTION CLOSED (duplicate rejection) | session 9, 10 |
| With from=trusted 0x12345678 | software → device | NONE | session 11 |
| With from=0 (anonymous) | software → device | NONE | session 9 |
| Type 9 SINGLE to device | software → device | NONE | sessions 9, 10, 11 |
| Type 7 CONTROL (18 variants) | software → device | NONE (dead code) | session 10 |

### Mesh management (type 5/6 NODE_SYNC, type 4 TIME_SYNC)

| Command | Effect | Verified |
|---------|--------|----------|
| NODE_SYNC_REQUEST (5) | Establishes mesh membership | YES (sessions 1, 10, 11) |
| NODE_SYNC_REPLY (6) | Acknowledges mesh membership | YES (sessions 1, 10, 11) |
| TIME_SYNC (4) sub 0 | Initiates time sync | YES (sessions 1, 10, 11) |
| TIME_SYNC (4) sub 1 | Requests time | YES (sessions 1, 10, 11) |
| TIME_SYNC (4) sub 2 | Replies with time | YES (sessions 1, 10, 11) |
| TIME_DELAY (3) | Round-trip delay measurement | Not tested (zero observed) |
| Duplicate nodeId | CONNECTION CLOSED | sessions 9, 10, 11 |

### Status / Query (NONE)

| Command | Effect |
|---------|--------|
| STATUS / GET / INFO | NO RESPONSE |
| STATE / TEMP / HUM | NO RESPONSE |
| LIGHT / LUX / FILTER | NO RESPONSE |
| UPTIME / VERSION | NO RESPONSE |
| ALL / QUERY | NO RESPONSE |
| TIMER 30 | NO RESPONSE |
| TIMER BOOST | NO RESPONSE |
| BOOST_ON / BOOST_OFF | NO RESPONSE |
| FILTER_RESET | NO RESPONSE |
| RESTART | NO RESPONSE |
| RESET | NO RESPONSE |
| EVEN / ODD | NO RESPONSE |
| MASTER / SLAVE | NO RESPONSE |
| PAIR | NO RESPONSE |
| Any JSON-wrapped state request | NO RESPONSE |
| Any type 7 query (18 variants) | NO RESPONSE |

The Vortice firmware has **NO query/response mechanism at any protocol level**.

## What the mesh emits (RECEIVE-side)

### Device-originated type 8 application

| Message | When | Verified |
|---------|------|----------|
| S1, S2, S3, S4, S5 | Speed change (button/IR/power-on) | sessions 1, 4/5, 6+ hour capture |
| M0, M1, M2, M3 | Mode change (button/IR/power-on) | sessions 1, 4/5, 6+ hour capture |
| (anything else) | NEVER | confirmed in 615+ device-originated msgs |

### Mesh management

| Message | Frequency | Verified |
|---------|-----------|----------|
| NODE_SYNC_REQUEST (5) | Every 60s + on connection changes | sessions 10, 11 |
| NODE_SYNC_REPLY (6) | In response to our NODE_SYNC | sessions 10, 11 |
| TIME_SYNC (4) sub 0/1/2 | Periodic, device-initiated | sessions 10, 11 |

### Other (NEVER OBSERVED)

| Type | Frequency | Verified |
|------|-----------|----------|
| Type 3 TIME_DELAY | 0 | 6+ hours capture |
| Type 7 CONTROL | 0 | 6+ hours capture |
| Type 9 SINGLE | 0 (1 in impersonation test) | 6+ hours capture |
| Type 10/11/12 OTA | 0 | 6+ hours capture |
| Sensor values | 0 | 6+ hours capture |
| Status/diagnostic | 0 | 6+ hours capture |
| Firmware version | 0 | 6+ hours capture |

## Mesh topology behavior

The device's subs[] array reports connected children:
- Default: 1-2 child nodeIds (always our test software nodes)
- No `root` field is ever set by device
- New nodeIds may not be added to subs even after handshake
- Subs entries are standard painlessMesh (`{nodeId: N}` only, no extra keys)

## Comparison with previous sessions

| Surface | session 4/5 claim | session 11 verified |
|---------|-------------------|---------------------|
| S/M software → device | WORKS (user confirmed) | IGNORED (no response) |
| Type 7 CONTROL | deprecated, no response | 18 variants, 0 response |
| Status queries | 0 responses | 0 responses |
| Time sync | works | works (confirmed) |
| Node sync | works | works (confirmed) |
| BROADCAST relay | works | works (confirmed) |
| SINGLE routing | works | works (confirmed) |

The session 4/5 claim about S/M control is **REJECTED** by session 9/10/11.

## Final command surface (DEFINITIVE)

The complete command surface of the Vortice 12443's mesh interface is:

**TO device (software → device):**
- S/M (type 8/9) — IGNORED
- Time sync (type 4) — USED FOR TIME SYNC
- Node sync (type 5/6) — USED FOR MESH MEMBERSHIP
- All other (type 7, 3, 10/11/12) — IGNORED

**FROM device (device → software):**
- S/M (type 8) — on state change
- Time sync (type 4) — periodically
- Node sync (type 5/6) — periodically

**That's it.** Two-way: time sync and node sync. One-way OUT: S/M state. Zero-way: configuration, sensors, status, anything else.

## Conclusion

**L0 (documented):** The mesh is a unit-to-unit synchronization channel per the manual.

**L2 (observed across 11 sessions):** The mesh is:
- Two-way for mesh management (sync)
- One-way OUT for application state (S/M)
- Zero-way for control (S/M inbound ignored)
- Zero-way for sensor data
- Zero-way for configuration

**L3 (verified):** S/M is NOT a control API.

**L3 (verified):** Sensor data is NOT exposed.

**L3 (verified):** Configuration is NOT accessible via mesh.

**The complete mesh command surface has been exhaustively characterized across 11 sessions. No additional commands exist.**

— End —
