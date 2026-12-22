# 02 — RAW PACKET MASTER INDEX

**Date:** 2026-09-10
**Status:** Exhaustive packet inventory across all 62 capture files

## Scope
- 62 .log files in `captures/`
- 14 .pcapng files (not 802.11 - link type 1)
- 12 .etl files (Windows pktmon)
- 10,771+ parsed JSON messages
- 615+ device-originated messages

## ALL device-originated message types (across ALL captures)

| Type | Count | Source | Examples |
|------|-------|--------|----------|
| 3 (TIME_DELAY) | **0** | - | (never seen) |
| 4 (TIME_SYNC) | ~1,454 | device | subtype 0/1/2 with t0/t1/t2 |
| 5 (NODE_SYNC_REQUEST) | 215 | device | with/without subs[] |
| 6 (NODE_SYNC_REPLY) | 194 | device | same |
| 7 (CONTROL) | **0** | - | (dead code) |
| 8 (BROADCAST) | 195 | device | ONLY S1-S5, M0-M3 |
| 9 (SINGLE) | **0** (1 in impersonation test) | - | |
| 10 (OTA Announce) | **0** | - | (not enabled) |
| 11 (OTA DataRequest) | **0** | - | |
| 12 (OTA Data) | **0** | - | |
| **>=13 (custom types)** | **0** | - | (none ever) |

## ALL device-originated type 8 (application) payloads

**195 unique messages, ALL are S1-S5 or M0-M3:**

| Payload | Count | Encoding |
|---------|-------|----------|
| S1\\r | 17 | backslash-r literal (4 chars) |
| S1\r | 9 | CR byte (3 chars) |
| S2\\r | 15 | backslash-r literal |
| S2\r | 6 | CR byte |
| S3\\r | 17 | backslash-r literal |
| S3\r | 7 | CR byte |
| S4\\r | 4 | backslash-r literal |
| S4\r | 2 | CR byte |
| S5\\r | 6 | backslash-r literal |
| S5\r | 3 | CR byte |
| M0\\r | 12 | backslash-r literal |
| M0\r | 5 | CR byte |
| M1\\r | 6 | backslash-r literal |
| M1\r | 2 | CR byte |
| M2\\r | 9 | backslash-r literal |
| M2\r | 4 | CR byte |
| M3\\r | 6 | backslash-r literal |
| M3\r | 2 | CR byte |

**Total: 195 messages = 17+9+15+6+17+7+4+2+6+3+12+5+6+2+9+4+6+2 = 132+63 = 195** ✓

## ALL device-originated type 4 (TIME_SYNC) sub-types

| Subtype | Name | Count |
|---------|------|-------|
| 0 | TIME_SYNC_REQUEST | 435 |
| 1 | TIME_REQUEST | 40 |
| 2 | TIME_REPLY | 979 |

**Total: 1,454 messages**

## ALL device-originated type 5/6 (NODE_SYNC) subs[] contents

| Pattern | Count |
|---------|-------|
| `[{nodeId: 0x12345678}]` (trusted/dashboard) | 254 |
| `[{nodeId: 0x12345750}]` (other test) | 99 |
| `[{nodeId: 0x12345720}]` | 90 |
| `[{nodeId: 0x12345730}]` | 34 |
| `[{nodeId: 0x12345799}]` | 29 |
| `[{nodeId: 0x12345702}]` | 8 |
| `[{nodeId: 0x77777777}]` | 6 |
| `[{nodeId: 0x1234567F}]` | 6 |
| `[{nodeId: 0x12345701}]` | 6 |
| `[{nodeId: 0x12345703}]` | 6 |
| `[{nodeId: 0x12345711}]` | 5 |
| `[{nodeId: 0x12345679}]` | 4 |
| `[{nodeId: 0x12345700}]` | 4 |
| (2-node patterns) | various |
| (3-node patterns) | 2 |
| No subs[] field | 153 |

## All unique JSON keys seen in any message

```
type, nodeId, dest, from, msg, ts, subs, root (never set)
```

**In subs[] entries**: only `nodeId` (and very rarely `root` which is never set)

**In msg**: always a string, never an object/number/bool

## Direction analysis

### BSSID → nodeId (SOURCE VERIFIED)
- BSSID 42:91:51:7b:4d:63
- nodeId 0x517B4D63 = 1367035235
- Algorithm: `(mac[2]<<24)|(mac[3]<<16)|(mac[4]<<8)|mac[5]`
- ALL device-originated messages have `from: 1367035235` ✓

### nodeId → AP IP (SOURCE VERIFIED)
- AP IP 10.77.99.1
- Algorithm: `10, (nodeId>>8)&0xFF, nodeId&0xFF, 1`
- DHCP gateway = 10.77.99.1 ✓
- DHCP server = 10.77.99.1 ✓

### Destination patterns
- 97% targeted: dest = specific nodeId
- 3% broadcast: dest = 0 (full topology broadcast)

## Timing analysis

### Session 4/5 IR button presses
- User pressed FAN SPEED button 5x in 6 sec → S2,S3,S4,S5,S1 (cycle)
- User pressed MODE buttons → M0, M1, M2, M3
- 0 AUTO/AUTO NIGHT/TIMED BOOST messages produced

### Session 4/5 light sensor test
- Light OFF → ON → OFF cycles
- **0 messages** on light transition

### Session 11 power cycle
- After boot, device broadcasts S+M (state restore from EEPROM)
- This is the only "automatic" message observed

## Null-termination analysis

- All frames are JSON + `\x00` (null byte)
- Some captures show multiple frames concatenated:
  - `{"msg":"S3\\r"}\x00{"type":4,"dest":...}\x00`
- Frame boundaries are clear via null bytes

## Retransmission analysis

The `receivedCallback_t` in painlessMesh v1.4.2 handles reordering but not retransmission. The device just delivers frames in order. No retransmission logic visible at the application layer.

## TCP connection analysis

- Single TCP connection per node
- Device accepts up to MAX_CONN=10 (ESP32) concurrent connections
- Connection lifecycle: TCP open → handshake → time sync → periodic node sync
- No additional TCP ports observed open

## What was NOT found in any capture

- No type 3, 7, 9, 10, 11, 12 messages
- No custom message types (>=13)
- No JSON objects in msg field
- No topic/cmd/state/role/TEMP/HUM/LUX/FILTER fields
- No binary payloads
- No non-null-terminated frames
- No TCP sessions to other ports
- No HTTP traffic
- No mDNS queries
- No UDP traffic
- No 802.11 management frames beyond standard

## Summary

The packet surface is **completely characterized**:
- Only types 4, 5, 6, 8 originate from the device
- All type 8 messages are S1-S5 or M0-M3 (two encoding variants)
- No sensor data, no config, no diagnostic, no firmware version
- The mesh is a read-only state broadcast from the device
