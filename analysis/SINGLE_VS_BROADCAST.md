# SINGLE VS BROADCAST — Vortice 12443

Date: 2026-09-09 (session 5)
Method: multi-node test (session 4) + targeted fuzz (session 5)

## Observed behavior

| Test | Result | Evidence |
|------|--------|----------|
| BROADCAST S3 from node1 | node2 RECEIVED relayed copy | multi-node test |
| BROADCAST M0 from node1 | node2 RECEIVED relayed copy | multi-node test |
| SINGLE M1 to device | node1 received NOTHING | multi-node test |
| SINGLE HELLO to node1 | node1 RECEIVED (routed) | multi-node test |
| SINGLE S/M to device | no response, no relay | targeted fuzz |
| BROADCAST S/M to device | no response, relayed to others | targeted fuzz |

## Conclusions (EXPERIMENTALLY VERIFIED)

1. BROADCAST (type 8): device relays to ALL other registered nodes AND
   applies the command locally (S/M only).
2. SINGLE (type 9): device routes to the destination node ONLY. If the
   destination is the device itself, the message is consumed locally
   (S/M applied) with no relay and no response.
3. Both BROADCAST and SINGLE apply S/M commands to the device.
4. Neither produces an acknowledgment or response.
5. Source node does not matter for application (any registered node's
   S/M is applied).
6. Unregistered nodes: device closes connection if node sync is not
   completed (NODE_TIMEOUT).

## Physical verification status

- BROADCAST S/M: physically verified (fan/LED reaction, session 2-3)
- SINGLE S/M: NOT individually physically verified (no user observation
  during SINGLE-only test). The device consumes SINGLE messages addressed
  to itself (painlessMesh routePackage: SINGLE with dest==self executes
  callbacks), so application is SOURCE VERIFIED but not physically
  confirmed.

## Recommendation

Use BROADCAST for control (proven path). SINGLE works at the protocol
level but adds no benefit for a single-unit setup.
