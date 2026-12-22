# 03 — PAINLESSMESH v1.4.2 vs VORTICE OBSERVED TRAFFIC

**Date:** 2026-09-10
**Status:** Source vs traffic correlation

## Source files in `research/painlessmesh_v1.4.2/`

| File | Lines | Purpose |
|------|-------|---------|
| `arduino_wifi.hpp` | ~310 | WiFi init, softAP, event handlers |
| `configuration.hpp` | 57 | Constants |
| `layout.hpp` | 183 | NodeTree, subs, syncLayout |
| `mesh.hpp` | 440 | Main Mesh class, onReceive |
| `mesh_defaults.hpp` | ~440 | Duplicate of mesh.hpp |
| `ntp.hpp` | 245 | Time sync, adopt, clockOffset |
| `painlessMesh.h` | ~70 | Public header |
| `painlessMeshConnection.cpp` | 277 | Connection state |
| `painlessMeshSTA.cpp` | ~180 | Station mode |
| `protocol.hpp` | 636 | Message types, JSON |
| `tcp.hpp` | ~70 | TCP server, encodeNodeId |

## Source-verified constants

| Constant | Value | Source | Observed | Match |
|----------|-------|--------|----------|-------|
| MAX_CONN (ESP32) | 10 | configuration.hpp:52 | Tested 2 simultaneous | ✓ |
| MAX_CONN (ESP8266) | 4 | configuration.hpp:54 | N/A | N/A |
| NODE_TIMEOUT | 5 sec | configuration.hpp:23 | N/A | N/A |
| SCAN_INTERVAL | 30 sec | configuration.hpp:24 | N/A | N/A |
| TIME_SYNC_INTERVAL | 60 sec | ntp.hpp:5 | ~60s observed | ✓ |
| Default port | 5555 | arduino_wifi.hpp:39 | 5555 | ✓ |
| Default channel | 1 | arduino_wifi.hpp:40 | 1 | ✓ |
| Default mode | WIFI_AP_STA | arduino_wifi.hpp:40 | AP+STA observed | ✓ |

## Message types (SOURCE VERIFIED vs OBSERVED)

### Type 3 TIME_DELAY
- Source: `protocol.hpp:30` enum value, no handler in routePackage
- Observed: **0 messages**
- Match: N/A (declared but unused)

### Type 4 TIME_SYNC
- Source: `protocol.hpp:31`, subtypes 0/1/2 in `ntp.hpp:99-115`
- Observed: ~1,454 messages, all with msg={type:0|1|2, t0, t1, t2}
- Match: ✓

### Type 5 NODE_SYNC_REQUEST
- Source: `protocol.hpp:32`, `NodeSyncRequest` class
- Observed: 215 messages, with/without subs[], never with `root: true`
- Match: ✓ (no root = device doesn't call setRoot(true))

### Type 6 NODE_SYNC_REPLY
- Source: `protocol.hpp:33`, `NodeSyncReply extends NodeSyncRequest`
- Observed: 194 messages
- Match: ✓

### Type 7 CONTROL
- Source: `protocol.hpp:34` enum value, `// deprecated`, no implementation
- Observed: **0 messages**
- Conclusion: dead code in upstream v1.4.2
- Vortice firmware: also 0 messages (confirmed dead)

### Type 8 BROADCAST
- Source: `protocol.hpp:35`, `Broadcast extends Single`
- Observed: 195 messages from device, ALL S1-S5 or M0-M3
- Routing: BROADCAST (to all nodes)
- Match: ✓ (routing matches, msg content is Vortice-specific)

### Type 9 SINGLE
- Source: `protocol.hpp:36`, `Single` class
- Observed from device: **0 messages**
- Routing: SINGLE (to specific node)
- Match: ✓ (device uses broadcast only)

### Types 10/11/12 OTA
- Source: `painlessMesh/src/painlessmesh/ota.hpp` (main repo, NOT in v1.4.2)
- The v1.4.2 main repo has OTA plugin framework
- `initOTA(role)` is opt-in
- Observed: **0 messages**
- Vortice firmware: not enabled (no initOTA call)

### Custom types (>= 13)
- Source: `plugin.hpp` (main repo) supports custom types via `SinglePackage`, `BroadcastPackage`, `NeighbourPackage`
- Recommendation in docs: "use higher type values, e.g. start counting at 20"
- Observed: **0 messages** with type >= 13
- Vortice firmware: does not use custom types

## Routing logic (SOURCE VERIFIED)

From `protocol.hpp:536-547`:

```cpp
router::Type routing() {
  if (type == SINGLE || type == TIME_DELAY) return router::SINGLE;
  if (type == BROADCAST) return router::BROADCAST;
  if (type == NODE_SYNC_REQUEST || type == NODE_SYNC_REPLY || type == TIME_SYNC)
    return router::NEIGHBOUR;
  return router::ROUTING_ERROR;
}
```

**Type 7 returns ROUTING_ERROR** → dropped silently
**Type 4/5/6 return NEIGHBOUR** → direct delivery
**Type 8 returns BROADCAST** → all nodes receive
**Type 9 returns SINGLE** → specific node only

## From main repo (NEW finding)

`painlessMesh/src/painlessmesh/router.hpp` has additional `routePackage` function:

```cpp
template <class T>
void routePackage(layout::Layout<T> layout, std::shared_ptr<T> connection,
                  TSTRING pkg, callback::MeshPackageCallbackList<T> cbl, uint32_t receivedAt) {
  // ...
  if (variant->routing() == SINGLE && variant->dest() != layout.getNodeId()) {
    send<T>((*variant), layout);
    return;
  } else if (variant->routing() == BROADCAST) {
    broadcast<T>((*variant), layout, connection->nodeId);
  }
  auto calls = cbl.execute(variant->type(), (*variant), connection, receivedAt);
  // ...
}
```

**Key insight**: The callback is executed for ALL types (including type 7 with ROUTING_ERROR). The Vortice firmware could register a callback for any type. But:
- `onReceive(callback)` (mesh.hpp:196) only registers callbacks for SINGLE and BROADCAST
- For other types, custom `onPackage(type, fn)` would be needed
- We saw 0 type 7 messages from any source, so this is moot

## AddPackageCallback logic (SOURCE VERIFIED)

`router.hpp:199-225`: `addPackageCallback` only adds handlers for `NODE_SYNC_REQUEST` and `NODE_SYNC_REPLY` automatically. No other types are auto-handled. Application code must explicitly call `onPackage(N, fn)` for any other type.

## What Vortice COULD have implemented

The painlessMesh API allows:
1. `mesh.onReceive(callback)` — auto-called for SINGLE+BROADCAST
2. `mesh.onPackage(type, fn)` — custom handler for any type
3. `mesh.sendSingle(destId, msg)` — send to specific node
4. `mesh.sendBroadcast(msg, includeSelf)` — send to all
5. `mesh.setRoot(true)` — set as root node
6. `mesh.setContainsRoot(true)` — set containsRoot flag
7. `mesh.initOTA(role)` — enable OTA plugin

Vortice firmware uses:
1. ✓ `onReceive(callback)` — registered (does not apply S/M inbound)
2. ✗ `onPackage(N, fn)` for custom types — not used (no custom types observed)
3. ✗ `sendSingle` from device — not used (no type 9 from device)
4. ✓ `sendBroadcast` from device — used for S/M (195 messages)
5. ✗ `setRoot(true)` — not used (no root field in NODE_SYNC)
6. ✗ `setContainsRoot(true)` — not used (no containsRoot field)
7. ✗ `initOTA` — not used (no OTA observed)

## Vortice plugin implementation hypothesis

If Vortice had implemented custom sensor/control plugins (per `plugin.hpp` example), we would see:
- `onPackage(N, sensor_callback)` registered for type N
- Incoming type N messages with custom fields
- Outgoing type N messages with custom fields

**We see NONE of these.** Therefore the Vortice firmware is a minimal "S/M broadcaster" with no custom plugin types.

## What code MUST exist in Vortice firmware (minimum)

```cpp
#include "painlessMesh.h"
painlessMesh mesh;

void setup() {
  mesh.init("VORTICE_HRW ", "12345678    ", 5555);
  mesh.onReceive([](uint32_t from, String &msg) {
    // Vortice-specific callback
    // Hypothesis: does NOT call motor control here
  });
}

void onSpeedButtonPress() {
  String msg = "S" + String(currentSpeed) + "\\r";
  mesh.sendBroadcast(msg);
}

void onModeButtonPress() {
  String msg = "M" + String(currentMode) + "\\r";
  mesh.sendBroadcast(msg);
}
```

The minimum Vortice application code includes:
- `mesh.init()` with VORTICE_HRW
- `mesh.onReceive()` registration (likely does nothing for S/M)
- `mesh.sendBroadcast()` for S/M on button/IR

This is consistent with all observations.

## What code COULD exist but doesn't

- `mesh.sendSingle()` for S/M (would create type 9 from device — none observed)
- `mesh.setRoot(true)` (would add root field — none observed)
- `mesh.initOTA(role)` (would add types 10/11/12 — none observed)
- `mesh.onPackage(N, fn)` for custom types (would show types >= 13 — none observed)
- `mesh.sendBroadcast(non-SM)` (would show different msg — none observed)
- Direct TCP server on a different port (no other ports open)

## Conclusion

**The Vortice firmware is a stock painlessMesh v1.4.2 application with minimal app code (S/M broadcast only).**

The application layer is so simple that it can be described in ~30 lines of pseudo-code. The fact that we never see:
- Custom message types (>= 13)
- type 7 CONTROL
- type 9 SINGLE from device
- type 10/11/12 OTA
- S/M from device in different format
- Any other custom behavior

...confirms that the Vortice firmware implements ONLY the standard painlessMesh surface with a single broadcast application (S/M).
