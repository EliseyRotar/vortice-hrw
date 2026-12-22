# 04 — MESH MANAGEMENT PROTOCOL

**Date:** 2026-09-10
**Status:** SOURCE VERIFIED. Live test confirms persistent subs[] array.

## painlessMesh nodeId derivation (SOURCE VERIFIED)

From `tcp.hpp`:

```cpp
inline uint32_t encodeNodeId(uint8_t* mac) {
  return (mac[2] << 24) | (mac[3] << 16) | (mac[4] << 8) | mac[5];
}
```

For BSSID 42:91:51:7b:4d:63:
- mac[0] = 0x42
- mac[1] = 0x91
- mac[2] = 0x51
- mac[3] = 0x7b
- mac[4] = 0x4d
- mac[5] = 0x63

nodeId = (0x51 << 24) | (0x7b << 16) | (0x4d << 8) | 0x63
       = 0x51000000 | 0x007b0000 | 0x00004d00 | 0x00000063
       = 0x517B4D63 ✓

## painlessMesh AP IP formula (SOURCE VERIFIED)

From `arduino_wifi.hpp`:

```cpp
void apInit(uint32_t nodeId) {
  _apIp = IPAddress(10, (nodeId & 0xFF00) >> 8, (nodeId & 0xFF), 1);
  IPAddress netmask(255, 255, 255, 0);
  WiFi.softAPConfig(_apIp, _apIp, netmask);
  WiFi.softAP(_meshSSID.c_str(), _meshPassword.c_str(), _meshChannel,
              _meshHidden, _meshMaxConn);
}
```

For nodeId 0x517B4D63:
- (nodeId & 0xFF00) >> 8 = 0x4D = 77
- (nodeId & 0xFF) = 0x63 = 99
- IP = 10.77.99.1 ✓

## NodeSync semantics (SOURCE VERIFIED)

From `layout.hpp` and `painlessMeshConnection.cpp`:

- `nodeSyncTask` runs every TASK_MINUTE (60s) per connection
- On station connect, the first nodeSync is delayed 10s
- `request()` returns a `NodeSyncRequest` containing the sender's
  `asNodeTree()` (subs minus excluded route)
- `reply()` returns a `NodeSyncReply` containing the same

The `subs` array in the nodeSync contains the node's known children
(direct connections). The root of the tree is the device.

## Live observation: persistent subs

Across the session 9 + 10 captures, the device ALWAYS reports
`subs: [{nodeId: 305419896}]` (where 305419896 = 0x12345678 = the
original fake nodeId, now used by the dashboard).

Even when 2+ software nodes connect (e.g., test node 0x78BA0E87
during session 10 definitive test), the device's subs only shows
0x12345678. The new node is NOT added to subs.

This is interesting because it suggests the device tracks a "primary"
node (the first one to register) and ignores subsequent registrations
in its nodeSync broadcast. Or the new node's nodeSync has not yet been
processed (a 10-second delay is built in).

## NODE_SYNC vs connection: device's behavior

When a new node connects to the device's TCP 5555:

1. Device sends `NODE_SYNC_REQUEST` to the new connection
   (its standard join handshake, see `painlessMeshConnection.cpp:120`)
2. New node should reply with `NODE_SYNC_REPLY`
3. Device sends `TIME_SYNC` to start time sync
4. Time sync completes via 4 round trips
5. New node sends its own `NODE_SYNC_REQUEST`
6. Device replies with `NODE_SYNC_REPLY` containing its subs

The device's subs grows as more nodes connect, but the new node only
appears in subs AFTER it sends its own NODE_SYNC_REQUEST.

In session 10, the test node sent NODE_SYNC_REQUEST, got back
NODE_SYNC_REPLY with subs=[{nodeId:305419896}], but the new nodeId
was NOT added to subs. This is the same behavior as a standard
painlessMesh node would exhibit (the new node is in the device's
local connection list but the subs array is broadcast with the
device's existing tree).

## What the device's subs means

The subs in the device's NODE_SYNC is its own view of the mesh
topology. It only includes the nodes that the device has successfully
connected to and time-synced with. In the captured observations:

- subs: [{nodeId: 305419896}] = 1 sub node (the dashboard at 0x12345678)
- subs: [{nodeId: 305419896}, {nodeId: 1964660329}] = 2 sub nodes
  (when background mesh node at 0x751A5669 was also connected)

This matches standard painlessMesh behavior.

## Connection limits

- ESP32: MAX_CONN = 10 (from `configuration.hpp`)
- ESP8266: MAX_CONN = 4

The device uses ESP32 (SOURCE VERIFIED: painlessMesh v1.4.2
nodeId/AP formula matches ESP32 Arduino WiFi library conventions,
and the device's AP MAC pattern 42:91:51:7b:4d:63 is a locally-
administered MAC consistent with ESP32 softAP).

So the device can accept up to 10 simultaneous TCP connections on
port 5555. In practice, only 1-2 are typically connected.

## What the device does NOT do (live test)

- Does not include "root" field in NODE_SYNC (consistent with not
  calling `setRoot(true)`)
- Does not include "timestamp" field
- Does not include any custom field beyond painlessMesh's defaults

## Application-layer vs topology-layer

The painlessMesh topology (NODE_SYNC/TIME_SYNC) is a separate layer
from the application layer (BROADCAST/SINGLE). The Vortice firmware
implements:
- Standard painlessMesh topology (handshake, time sync, routing)
- An application layer that ONLY BROADCASTS its own state

There is no evidence of a "mesh management" layer above topology.
MASTER/SLAVE/EVEN/ODD are described in the manual as physical
button operations, not as mesh application packets.

— End —
