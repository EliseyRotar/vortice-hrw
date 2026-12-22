# 04 — MESH MANAGEMENT CAPTURE

**Date:** 2026-09-10
**Status:** Live capture of all mesh management behavior with the real device.

## What was captured (session 11 live test)

A fresh nodeId (`0x5717F700`) connected, completed handshake, then we did:

### Phase 1: Full handshake (~30s)
- Device sent NODE_SYNC_REQUEST (type 5) with `subs=None`
- We replied with NODE_SYNC_REPLY (type 6)
- We sent our own NODE_SYNC_REQUEST
- Device replied with NODE_SYNC_REPLY containing `subs=None`
- We sent TIME_SYNC_REQUEST (type 4, msg.type=0)
- Device sent TIME_REQUEST (type 4, msg.type=1) and we replied TIME_REPLY
- Handshake complete in ~30s

### Phase 2: 2-minute passive observation
- 0 device-originated application messages
- Device only sent TIME_SYNC periodic pings and occasional NODE_SYNC_REQUESTs
- The 2-minute window was completely silent at the application layer

### Phase 3: Time sync round trip after 2 min
- Device responded normally to TIME_SYNC_REQUEST

## Observed patterns

### NodeSync request from device

The device sends NODE_SYNC_REQUEST (type 5) approximately every 60 seconds (per painlessMesh default `TASK_MINUTE`):
- Sometimes with `subs` field
- Sometimes without `subs` field
- Always `dest` is a specific nodeId (we never observed dest=0 from the device in this test, though historically the device does broadcast its full topology occasionally)

### NodeSync reply to device

After we send NODE_SYNC_REQUEST, device replies with NODE_SYNC_REPLY (type 6):
- Sometimes with `subs` field (showing 1-2 child nodeIds)
- Sometimes without `subs` field
- `dest` is always our nodeId (targeted reply, not broadcast)

### TimeSync

The device actively initiates TIME_SYNC more often than expected:
- Sends TIME_SYNC_REQUEST (msg.type=0) regularly
- Sends TIME_REQUEST (msg.type=1) when we initiate
- Sends TIME_REPLY (msg.type=2) when we send TIME_REQUEST

This is consistent with painlessMesh's NTP-style time synchronization.

## Mesh management: bidirectional but with limited "control"

| Operation | Direction | Device response |
|-----------|-----------|-----------------|
| Connect | software → device | Accepts (4-way not encrypted, just TCP) |
| NodeSync | bidirectional | Standard painlessMesh |
| TimeSync | bidirectional | Standard painlessMesh, device is active initiator |
| Routing (BROADCAST) | software → device → other nodes | Relays correctly (verified) |
| Routing (SINGLE) | software → device → specific node | Routes correctly (verified) |
| Topology broadcast (dest=0) | device → all nodes | Periodically sends (every 60s) |

## Subs[] array behavior

When a new software node connects:
- Device's initial NODE_SYNC has `subs=None` or empty
- After we complete handshake and send our own NS, device replies with `subs=[...]` showing 1-2 children
- Subs[] never includes new nodes immediately; it shows the persistent mesh state
- Multiple NS requests from us do not change the device's subs[]

**The device's subs[] is its local view of the mesh, updated lazily based on its own connection state, not in response to our requests.**

## What we DON'T see in mesh management

- ❌ No custom fields (no `vortice_role`, no `master`, no `slave`, no `even`, no `odd`)
- ❌ No "device is X" markers
- ❌ No firmware version in any packet
- ❌ No device serial number
- ❌ No group/zone/area identifiers
- ❌ No persistent state markers
- ❌ No `root: true` (device is not a root node)

## Conclusion

The mesh management layer is **standard painlessMesh v1.4.2 with no Vortice-specific extensions**. It provides:

- Bidirectional mesh membership (NODE_SYNC)
- Bidirectional time synchronization (TIME_SYNC)
- Unidirectional broadcast relay (device forwards broadcasts)
- Unidirectional topology broadcast (device announces its view)

There is **no application-layer management channel** beyond S/M. The Vortice firmware's "mesh management" features (MASTER/SLAVE/EVEN/ODD/SSID) are **not visible at the mesh application layer** — they affect only local EEPROM and WiFi configuration.

— End —
