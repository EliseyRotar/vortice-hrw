# 03 — SINGLE PACKET VERIFICATION

Date: 2026-09-10
Status: **NOT TESTABLE IN CURRENT SESSION** (PSK mismatch blocks WiFi connection)

## Test plan (requires connection)

```python
# Send a type 9 SINGLE directly to 0x517B4D63
# payload format same as type 8 BROADCAST but with specific dest

import asyncio
from vortice_hrw_client import VorticeMeshNode

async def test_single():
    node = VorticeMeshNode(node_id=0x12345799, host='10.77.99.1', port=5555)
    await node.connect()
    await node.wait_for_node_sync()
    
    # Test 1: SINGLE S3
    print("Sending SINGLE S3 to 0x517B4D63...")
    await node.send_single(0x517B4D63, 'S3\r')
    await asyncio.sleep(5)
    print(f"Last received: {node.last_app_message}")
    # Physical observation: fan should change to S3
    
    # Test 2: SINGLE M1
    print("Sending SINGLE M1 to 0x517B4D63...")
    await node.send_single(0x517B4D63, 'M1\r')
    await asyncio.sleep(5)
    print(f"Last received: {node.last_app_message}")
    # Physical observation: fan should change to intake
    
    # Test 3: BROADCAST S5 (for comparison)
    print("Sending BROADCAST S5...")
    await node.send_broadcast('S5\r')
    await asyncio.sleep(5)
    # Should also work
    
    await node.close()

asyncio.run(test_single())
```

## What we know from painlessMesh v1.4.2 source

### routing() classification

```cpp
router::Type routing() {
  if (jsonObj.containsKey("routing"))
    return (router::Type)jsonObj["routing"].as<int>();
  auto type = this->type();
  if (type == SINGLE || type == TIME_DELAY) return router::SINGLE;
  if (type == BROADCAST) return router::BROADCAST;
  if (type == NODE_SYNC_REQUEST || type == NODE_SYNC_REPLY || type == TIME_SYNC)
    return router::NEIGHBOUR;
  return router::ROUTING_ERROR;
}
```

**SINGLE is a different routing class than BROADCAST.** It means:
- The message is addressed to ONE specific node (`dest` field)
- Other nodes receive it but only forward if they have a route to `dest`
- Only `dest` parses/handles the message

### Vortice's `onReceive` callback

From `mesh.hpp`:
```cpp
void onReceive(receivedCallback_t onReceive) {
  this->callbackList.onPackage(
    protocol::SINGLE,    // <-- SINGLE callback
    [onReceive](...) { onReceive(pkg.from, pkg.msg); return false; });
  this->callbackList.onPackage(
    protocol::BROADCAST, // <-- BROADCAST callback
    [onReceive](...) { onReceive(pkg.from, pkg.msg); return false; });
}
```

**Vortice's user code (whatever it is) registers the SAME callback for BOTH SINGLE and BROADCAST.** This means the Vortice firmware treats SINGLE and BROADCAST equivalently for application purposes — both deliver the `msg` string to the user callback.

**Therefore: if BROADCAST S3 works, SINGLE S3 to device should also work** (and might be preferred for non-mesh-flooded commands).

## What we DON'T know about SINGLE

- Whether Vortice's firmware actually receives SINGLE type 9 packets (we have no capture evidence)
- Whether the device sends SINGLE to other nodes (no observed evidence)
- Whether SINGLE is silently rejected by some compatibility flag in the firmware

## Recommendation for future session

After Experiment #1 (BROADCAST S/M) succeeds, immediately test SINGLE S/M. If both work, prefer SINGLE in production because:
- SINGLE doesn't flood the mesh (lower bandwidth)
- SINGLE is more robust to multiple unit scenarios
- SINGLE is the documented "addressed" form of the protocol

— End —
