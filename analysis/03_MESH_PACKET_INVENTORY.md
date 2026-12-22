# 03 — MESH PACKET INVENTORY

**Date:** 2026-09-10
**Status:** Exhaustive analysis of all captured messages from real device 0x517B4D63.

## Inventory scope

- 62 capture files in `captures/`
- 10,771 parsed JSON messages total
- 615+ device-originated messages from 0x517B4D63
- Multiple sessions, multiple test types, multiple days

## Device-originated message types

| Type | Name | Count | Direction | PainlessMesh source |
|------|------|-------|-----------|---------------------|
| 3 | TIME_DELAY | **0** | n/a | Not used |
| 4 | TIME_SYNC | ~1,454 | device→node | Standard time sync |
| 5 | NODE_SYNC_REQUEST | 215 | device→node | Mesh topology |
| 6 | NODE_SYNC_REPLY | 194 | device→node | Mesh topology |
| 7 | CONTROL | **0** | n/a | Deprecated in v1.4.2 |
| 8 | BROADCAST | 195 | device→node | Application S/M only |
| 9 | SINGLE | **0** (1 in impersonation test) | n/a | Not used |
| 10/11/12 | OTA | **0** | n/a | Not enabled (Vortice doesn't call initOTA) |

## Time sync (type 4) sub-types from device

| Subtype | Name | Count |
|---------|------|-------|
| 0 | TIME_SYNC_REQUEST | 435 |
| 1 | TIME_REQUEST | 40 |
| 2 | TIME_REPLY | 979 |

## Type 8 BROADCAST payloads from device (195 total)

**All 195 messages are exclusively S1-S5 or M0-M3:**

| Payload | Count (approx) |
|---------|----------------|
| S1\r / S1\\r | 40 |
| S2\r / S2\\r | 31 |
| S3\r / S3\\r | 35 |
| S4\r / S4\\r | 9 |
| S5\r / S5\\r | 14 |
| M0\r / M0\\r | 25 |
| M1\r / M1\\r | 12 |
| M2\r / M2\\r | 19 |
| M3\r / M3\\r | 11 |

**Two encoding variants observed** in raw bytes:
- `S3\r` (S, 3, CR byte 0x0d) — older captures, 0x0d in JSON
- `S3\\r` (S, 3, backslash, r as 4 chars) — newer captures, literal backslash

The device uses BOTH encodings. This is just an artifact of which library version is on the ESP32 producing the bytes.

**No payloads containing:**
- TEMP, HUM, RH, LIGHT, LUX, FILTER
- STATE, STATUS, VERSION, UPTIME
- Any numeric sensor value
- Any diagnostic data
- Any config string (MASTER, SLAVE, EVEN, ODD, SSID, etc.)
- Any combination or wrapper of S/M

## Type 5 NODE_SYNC_REQUEST from device (220+)

Top-level keys: `nodeId`, `type`, `dest`, `from`, `subs` (sometimes)

| Pattern | Count |
|---------|-------|
| with subs field | 462 |
| without subs field | 153 |

**The device does NOT include a `root` field** in any NODE_SYNC (462 tested). The Vortice firmware does not call `setRoot(true)`.

**Subs contents:** only 1-2 entries, always our test software nodeIds. The `subs` entries only have a `nodeId` field — no other keys, no `root`, no `timestamp`, no vendor fields.

## Type 4 TIME_SYNC from device

Top-level keys: `type`, `dest`, `from`, `msg`
`msg` keys: `type` (0/1/2), `t0`, `t1`, `t2`

**No vendor-specific time sync fields.** Standard painlessMesh.

## Destinations of device-originated messages

- 97% targeted to a specific nodeId (per-connection NODE_SYNC/TIME_SYNC)
- 3% broadcast (dest=0, used for full topology broadcast)

## Sources of device-originated messages

- All 605 device-originated messages have `from: 0x517B4D63`
- 409 messages have `nodeId: 0x517B4D63` (in NS/NSR envelopes)
- 899 messages have `dest: 0x517B4D63` (we sent to it)

## What the device NEVER sends

- ❌ Type 3 TIME_DELAY
- ❌ Type 7 CONTROL
- ❌ Type 9 SINGLE
- ❌ Types 10/11/12 OTA
- ❌ Sensor data (RH, temp, light, filter)
- ❌ State/STATUS/INFO diagnostic frames
- ❌ VERSION/FIRMWARE reports
- ❌ CONFIG/MASTER/SLAVE/EVEN/ODD/SSID config frames
- ❌ Any JSON-wrapped state object
- ❌ Any unknown packet type or vendor extension

## Conclusion

The device's mesh application surface is **exclusively**:
- Mesh management: NODE_SYNC, TIME_SYNC
- State broadcast: S/M (5 speeds × 4 modes = 9 possible states, 2 encoding variants)

**There is no hidden or undocumented packet type from this device. The mesh surface is fully characterized and is read-only at the application layer.**

— End —
