# 15 — COMMAND SURFACE (Complete Inventory)

**Date:** 2026-09-10
**Status:** Complete inventory. Mesh surface is minimal (S/M only).

## What the mesh accepts (SEND-side)

### Application layer (BROADCAST type 8 / SINGLE type 9)

| Command | Direction | Effect | Verified |
|---------|-----------|--------|----------|
| S1 | software → device | NONE (device ignores) | session 9/10 |
| S2 | software → device | NONE | session 9/10 |
| S3 | software → device | NONE | session 9/10 |
| S4 | software → device | NONE | session 9/10 |
| S5 | software → device | NONE | session 9/10 |
| M0 | software → device | NONE | session 9/10 |
| M1 | software → device | NONE | session 9/10 |
| M2 | software → device | NONE | session 9/10 |
| M3 | software → device | NONE | session 9/10 |
| Empty msg | software → device | NONE | session 9 |
| Raw "3" or "S3" | software → device | NONE | session 9 |
| Long (256 bytes) | software → device | NONE | session 10 type 7 test |
| Any other string | software → device | NONE | session 4/5 grammar fuzz |

### Mesh management (type 5/6 NODE_SYNC, type 4 TIME_SYNC)

| Command | Effect | Verified |
|---------|--------|----------|
| NODE_SYNC_REQUEST (5) | Establishes mesh membership | PROVEN |
| NODE_SYNC_REPLY (6) | Acknowledges mesh membership | PROVEN |
| TIME_SYNC (4) sub 0 | Initiates time sync | PROVEN |
| TIME_SYNC (4) sub 1 | Requests time | PROVEN |
| TIME_SYNC (4) sub 2 | Replies with time | PROVEN |
| TIME_DELAY (3) | Round-trip delay measurement | Not tested |
| CONTROL (7) | (deprecated, no handler) | session 10 — 0/18 responses |
| Duplicate nodeId | CONNECTION CLOSED | session 9 |

### Status / Query (NONE)

| Command | Effect |
|---------|--------|
| STATUS / GET / INFO | NO RESPONSE |
| STATE / TEMP / HUM | NO RESPONSE |
| LIGHT / LUX / FILTER | NO RESPONSE |
| UPTIME / VERSION | NO RESPONSE |
| ALL / QUERY | NO RESPONSE |
| TIMER 30 | NO RESPONSE |
| Any JSON-wrapped state request | NO RESPONSE |
| Any type 7 query | NO RESPONSE (18 variants tested) |

The Vortice firmware has NO query/response mechanism at any
protocol level.

## What the mesh emits (RECEIVE-side)

### Device-originated type 8 application

| Message | When | Verified |
|---------|------|----------|
| S1, S2, S3, S4, S5 | Speed change (button/IR/power-on) | session 4/5, 6+ hour capture |
| M0, M1, M2, M3 | Mode change (button/IR/power-on) | session 4/5, 6+ hour capture |
| C0 | Rare, possibly cleaning/cycle indicator | 4 occurrences in 6+ hours |
| (anything else) | NEVER | confirmed |

### Mesh management

| Message | Frequency | Verified |
|---------|-----------|----------|
| NODE_SYNC_REQUEST (5) | Every 60s + on connection changes | session 10 |
| NODE_SYNC_REPLY (6) | In response to our NODE_SYNC | session 10 |
| TIME_SYNC (4) sub 0 | Initiates time sync | session 10 |
| TIME_SYNC (4) sub 1 | In response to our request | session 10 |

### Other

| Type | Frequency | Verified |
|------|-----------|----------|
| Type 3 TIME_DELAY | 0 (never observed) | 6+ hours capture |
| Type 7 CONTROL | 0 (never observed) | 6+ hours capture |
| Type 9 SINGLE | 0 (never observed) | 6+ hours capture |
| Type 10/11/12 OTA | 0 (never observed) | 6+ hours capture |

## Mesh topology behavior

The device's subs[] array reports connected children:
- Default: `subs: [{nodeId: 0x12345678}]` (just the dashboard)
- With another node: `subs: [{nodeId: 0x12345678}, {nodeId: 0x751A5669}]`
- New node's nodeId is NOT added to subs until they complete handshake
- Even after handshake, the new node may not appear in subs

The device does NOT include `root: true` in its NODE_SYNC.

## Comparison with previous session

| Surface | session 4/5 claim | session 9/10 verified |
|---------|---------------------|------------------------|
| S/M software → device | WORKS (user confirmed) | IGNORED (no response) |
| Type 7 CONTROL | deprecated, no response | 18 variants, 0 response |
| Status queries | 0 responses | 0 responses |
| Time sync | works | works (confirmed) |
| Node sync | works | works (confirmed) |
| BROADCAST relay | works | works (confirmed) |
| SINGLE routing | works | works (confirmed) |

The session 4/5 claim about S/M control is REJECTED by session 9/10.

## Final command surface

The complete command surface of the Vortice 12443's mesh interface
is:

**TO device (software → device):**
- S/M (type 8/9) — IGNORED
- Time sync (type 4) — USED FOR TIME SYNC
- Node sync (type 5/6) — USED FOR MESH MEMBERSHIP
- All other — IGNORED

**FROM device (device → software):**
- S/M (type 8) — on state change
- Time sync (type 4) — periodically
- Node sync (type 5/6) — periodically

That's it. **Two-way: time sync and node sync. One-way: S/M state.**

## Conclusion

**L0 (documented):** The mesh is a unit-to-unit synchronization
channel per the manual.

**L2 (observed):** The mesh is:
- Two-way for mesh management (sync)
- One-way OUT for application state (S/M)
- Zero-way for control (S/M inbound ignored)
- Zero-way for sensor data
- Zero-way for configuration

**L3 (verified):** S/M is NOT a control API. Period.

**L3 (verified):** Sensor data is NOT exposed. Period.

**L3 (verified):** Configuration is NOT accessible via mesh. Period.

— End —
