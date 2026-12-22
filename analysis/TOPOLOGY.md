# TOPOLOGY — Vortice 12443 mesh topology experiments

Date: 2026-09-05 (session 3)

## Observed topology behavior

### Single fake node
- Device includes fake node in its tree: `subs:[{nodeId:305419896}]`
- Device sends node sync (type 5) directly to registered nodes (dest=nodeId)
- Device sends node sync with dest=0 to new/unregistered connections

### Multiple fake nodes (OBSERVED)
- 2 nodes: `subs:[{nodeId:305420064},{nodeId:305420080}]`
- Device maintains a flat list of all registered nodes
- All nodes receive the same topology tree
- Broadcasts from any node are relayed to all other nodes (excluding sender)

### Duplicate nodeId (OBSERVED)
- Second connection with same nodeId: device closes the new connection
  (painlessMesh handleNodeSync: "already connected, closing new connection")

### Connection lifecycle
- New connection: device sends type 5 (dest=0) after ~10s
- Client acks with type 6 → device registers node
- After registration: device sends type 5 (dest=nodeId) every ~60s
- Time sync (type 4) every ~60s after registration
- No ack → device closes connection after ~10s (NODE_TIMEOUT)

### Time sync adopt() behavior (SOURCE VERIFIED + OBSERVED)
- Device has more subs than client → device is time master → sends msg.type 0
  (asks client to request time)
- Equal subs, client nodeId < device nodeId → client adopts device time
- Equal subs, client nodeId > device nodeId → device adopts client time

## MASTER/SLAVE semantics

The device is the mesh root (softAP + DHCP + TCP server). The manual's
MASTER/SLAVE concept refers to the application-level role (which unit
coordinates the network), not the painlessMesh root role.

Observed: the device treats ALL registered nodes identically regardless of
any role information. No role-specific messages observed.

## EVEN/ODD semantics

Not observable over the mesh. Parity affects natural ventilation behavior
(which direction the fan runs in M3 mode) but is not transmitted.

## Conclusion

The mesh topology is a simple star: device (root) + N registered nodes.
All nodes see the same tree. Broadcasts fan out to all nodes. No
role-specific or parity-specific traffic observed.
