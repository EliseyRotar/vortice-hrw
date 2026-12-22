# 03 — SINGLE ROUTING (Type 9) INVESTIGATION

**Date:** 2026-09-10
**Status:** Tested live. Device accepts type 9 but does not respond to S/M.

## painlessMesh v1.4.2 source (verified)

From `protocol.hpp`:

```cpp
class Single : public PackageInterface {
  int type = SINGLE;     // = 9
  uint32_t from;
  uint32_t dest;
  TSTRING msg = "";
};

class Broadcast : public Single {
  int type = BROADCAST;  // = 8
  using Single::Single;
  ...
};
```

`Single` and `Broadcast` are essentially the same class with different
type values. Both have `from`, `dest`, `msg`.

From `mesh.hpp`:

```cpp
void onReceive(receivedCallback_t onReceive) {
  this->callbackList.onPackage(protocol::SINGLE, ...);  // type 9
  this->callbackList.onPackage(protocol::BROADCAST, ...);  // type 8
}
```

The receiver's `onReceive` callback is invoked for BOTH types 8 and 9.
The application code cannot distinguish them by API — only by the
package's `type` field.

## Routing semantics (source verified)

From `Variant::routing()`:

```cpp
if (type == SINGLE || type == TIME_DELAY) return router::SINGLE;
if (type == BROADCAST) return router::BROADCAST;
```

- **Type 8 BROADCAST:** Sent to ALL nodes (every registered node receives it)
- **Type 9 SINGLE:** Sent only to `dest` node (other nodes do NOT see it)
- **Type 3 TIME_DELAY:** Routed as SINGLE (sub-type of Single for time measurement)

## Vortice device behavior (tested live in session 10)

### Observation 1: Device-originated messages

In all captures, the device sends ONLY type 8 BROADCAST. There are
zero type 9 SINGLE messages from the device. The device does not
use SINGLE at all.

Source: `captures/telemetry/app_messages.log` (40 device-originated
messages, all type 8).

### Observation 2: Software → device SINGLE

In session 9 and session 10 tests, we sent type 9 SINGLE with:
- dest = DEVICE_NODE_ID (0x517B4D63)
- msg = "S3\\r", "M0\\r", etc.

**Result: 0 responses.** The device accepted the connection but
did not echo or apply the SINGLE.

### Observation 3: SINGLE routing between two software nodes

In session 4/5 multi-node test (`scripts/multi_node_test.py`):

> "node1 broadcast S3 -> node2 RECEIVED relayed broadcast
>  node2 SINGLE M1 to device -> node1 received NOTHING
>  node2 SINGLE HELLO to node1 -> node1 RECEIVED"

This confirms:
- The device relays BROADCAST to all nodes ✓
- The device does NOT relay SINGLE that is destined for the device
  itself (correct: SINGLE is for the destination only) ✓
- The device correctly routes SINGLE with dest=other_node ✓
- The device does NOT trigger any fan reaction to a SINGLE with
  dest=device ✓

## Single-node test

Sending SINGLE to a node that is alone (no other nodes connected) is
equivalent to sending it to the device. The device accepts but does
not apply.

## Multi-node test (2 fake nodes)

In session 4/5, this was tested. The behavior was:
- Fake node A → device → relay to fake node B (for BROADCAST)
- Fake node A → device → route to fake node B (for SINGLE with dest=B)

This confirmed the painlessMesh routing logic works through the
Vortice device as a router.

## What this means

Type 9 SINGLE has NO special control semantics. The device:
- Does not send SINGLE itself
- Does not apply SINGLE received with dest=device
- Correctly routes SINGLE between other nodes

**SINGLE is just a routing variant, not a control mechanism.**

## Conclusion

**L0 (documented):** painlessMesh v1.4.2 supports SINGLE (type 9) for
targeted delivery.

**L2 (observed):** The Vortice device correctly routes SINGLE
between other nodes. (session 4/5 multi-node test)

**L2 (observed):** The Vortice device does NOT send SINGLE itself.

**L2 (observed):** The Vortice device does NOT apply SINGLE messages
that target it.

**L3 (rejected):** SINGLE is NOT a way to bypass the device's read-only
behavior on S/M.

— End —
