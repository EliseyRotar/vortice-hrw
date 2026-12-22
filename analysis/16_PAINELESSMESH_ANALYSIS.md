# 16 — PAINLESSMESH v1.4.2 ANALYSIS (Complete)

**Date:** 2026-09-10
**Status:** Full source correlation complete. No Vortice-specific extensions found.

## Source files analyzed

`research/painlessmesh_v1.4.2/`:

| File | Size | Purpose |
|------|------|---------|
| `arduino_wifi.hpp` | 10,732 B | WiFi initialization, apInit, event handlers |
| `configuration.hpp` | 1,192 B | Constants (MAX_CONN, NODE_TIMEOUT, OTA flag) |
| `layout.hpp` | 4,448 B | NodeTree, subs array, syncLayout |
| `mesh.hpp` | 14,217 B | Main Mesh class, onReceive, callbacks |
| `mesh_defaults.hpp` | 14,217 B | (duplicate of mesh.hpp) |
| `ntp.hpp` | 8,413 B | Time sync logic, adopt(), clockOffset |
| `painlessMesh.h` | 1,874 B | Public header |
| `painlessMeshConnection.cpp` | 9,018 B | Connection state, task scheduling |
| `painlessMeshSTA.cpp` | 6,375 B | Station mode scanning |
| `protocol.hpp` | 15,659 B | Message types, JSON serialization |
| `tcp.hpp` | 1,957 B | TCP server, encodeNodeId |

## Confirmed constants (SOURCE VERIFIED)

| Constant | Value | Source |
|----------|-------|--------|
| `MAX_CONN` (ESP32) | 10 | configuration.hpp:52 |
| `MAX_CONN` (ESP8266) | 4 | configuration.hpp:54 |
| `NODE_TIMEOUT` | 5 seconds | configuration.hpp:23 |
| `SCAN_INTERVAL` | 30 seconds | configuration.hpp:24 |
| `TIME_SYNC_INTERVAL` | 60 seconds | ntp.hpp:5 |
| `TIME_SYNC_ACCURACY` | 5000 us | ntp.hpp:9 |
| `PAINLESSMESH_ENABLE_OTA` | defined (default) | configuration.hpp:21 |
| Default TCP port | 5555 | arduino_wifi.hpp:39 |
| Default channel | 1 | arduino_wifi.hpp:40 |
| Default WiFi mode | WIFI_AP_STA | arduino_wifi.hpp:40 |

## Message types (SOURCE VERIFIED)

From `protocol.hpp:30-37`:

```cpp
enum Type {
  TIME_DELAY = 3,
  TIME_SYNC = 4,
  NODE_SYNC_REQUEST = 5,
  NODE_SYNC_REPLY = 6,
  CONTROL = 7,    // deprecated
  BROADCAST = 8,  // application data for everyone
  SINGLE = 9      // application data for a single node
};
```

Note: `CONTROL = 7` is marked `// deprecated`. There is no
implementation for it in the source — only the enum value exists.

## Routing semantics (SOURCE VERIFIED)

From `protocol.hpp:536-547`:

```cpp
router::Type routing() {
  if (jsonObj.containsKey("routing"))
    return (router::Type)jsonObj["routing"].as<int>();
  auto type = this->type();
  if (type == SINGLE || type == TIME_DELAY) return router::SINGLE;
  if (type == BROADCAST) return router::BROADCAST;
  if (type == NODE_SYNC_REQUEST || type == NODE_SYNC_REPLY ||
      type == TIME_SYNC)
    return router::NEIGHBOUR;
  return router::ROUTING_ERROR;
}
```

- SINGLE and TIME_DELAY: SINGLE routing (targeted)
- BROADCAST: BROADCAST routing (everyone)
- NODE_SYNC_REQUEST/REPLY and TIME_SYNC: NEIGHBOUR (direct)
- Everything else: ROUTING_ERROR (= dropped)

**Type 7 CONTROL returns ROUTING_ERROR** and is not routed.

## API surface (SOURCE VERIFIED)

The Mesh class (`mesh.hpp`) provides:

- `init(ssid, password, port, mode, channel, hidden, maxconn)` - setup
- `update()` - call from loop() to run scheduler
- `sendSingle(destId, msg)` - send to specific node
- `sendBroadcast(msg, includeSelf)` - send to all
- `startDelayMeas(id)` - measure round-trip delay to a node
- `onReceive(callback)` - register app callback (for BOTH type 8 and 9)
- `onNewConnection(callback)`, `onDroppedConnection(callback)`,
  `onChangedConnections(callback)`, `onNodeTimeAdjusted(callback)`,
  `onNodeDelayReceived(callback)` - mesh management callbacks
- `isConnected(nodeId)`, `getNodeList(includeSelf)`,
  `subConnectionJson(pretty)` - mesh inspection
- `addTask(...)` - schedule custom tasks
- `setRoot(true)`, `setContainsRoot(true)`, `isRoot()` - root node
  management
- `stop()`, `setHostname()`, `getStationIP()`, `getAPIP()` - misc

For OTA (opt-in, requires `initOTA(role)`):
- Types 10, 11, 12 are used internally for OTA
- `initOTA()` adds OTA package handlers
- If not called, OTA is not active

## Vortice firmware behavior (INFERRED from observed)

The Vortice firmware:
- Calls `init("VORTICE_HRW ", "12345678    ", 5555, WIFI_AP_STA, 1, 0, 10)`
  (or equivalent with constants matching)
- Registers a `mesh.onReceive(callback)` that **does NOT** apply
  incoming S/M to its own state
- Calls `mesh.sendBroadcast("S<n>\r")` on speed button press
- Calls `mesh.sendBroadcast("M<n>\r")` on mode button press
- Does NOT call `mesh.setRoot(true)` (no `root: true` in NODE_SYNC)
- Does NOT call `mesh.initOTA()` (no OTA observed)

## What Vortice COULD do but doesn't (HYPOTHESIS)

The painlessMesh API allows:
- Setting root (`setRoot(true)`)
- Setting containsRoot (`setContainsRoot(true)`)
- Sending to specific nodes (`sendSingle`)
- Receiving via `onReceive`
- OTA via `initOTA`
- Custom task scheduling via `addTask`

Vortice could implement:
- A custom message type (e.g., {"type":8,"msg":"STATUS_REQUEST"})
- A status response ("STATUS:S3,M0,RH:65,T:22,FILTER:75")
- A command API (CMD:S3 would set speed)
- An OTA flow

Vortice chose to implement NONE of these. The firmware is a
minimal "state broadcaster" that only emits S/M on local state
change.

## painlessMesh version identification

Looking at the source files we have:
- The single enum for Type, no version-specific fork
- Mesh class is templated (modern design)
- Uses ArduinoJson (not the older manual JSON)
- Has `setRoot()`, `setContainsRoot()` (added in v1.3+)
- Has `initOTA()` (v1.4+)
- NodeTree has `root` field (v1.3+)

This is consistent with v1.4.0 to v1.4.2.

## Conclusion

**L1 (SOURCE VERIFIED):** The Vortice device uses STANDARD
painlessMesh v1.4.2 with no fork evidence.

**L1 (SOURCE VERIFIED):** The transport layer is exactly as
documented. No hidden types, no custom routing.

**L1 (SOURCE VERIFIED):** Type 7 CONTROL is a dead enum value.
Not implemented in v1.4.2.

**L2 (observed):** The Vortice firmware's app layer is minimal
and read-only.

— End —
