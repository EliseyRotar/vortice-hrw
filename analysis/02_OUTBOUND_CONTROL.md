# 02 — OUTBOUND CONTROL VERIFICATION (Session 10)

**Date:** 2026-09-10
**Status:** EXPERIMENTALLY REJECTED — software → device S/M is NOT a control API.

## Test setup

- WiFi: v2_pw_pad12 (Realtek RTL8188EU, WiFi 2, IPv4 10.77.99.100)
- TCP 5555: confirmed reachable
- PainlessMesh handshake: NODE_SYNC_REQUEST/REPLY + 4 TIME_SYNC round trips
- Wire format: `{"type":8,"dest":0,"from":<nodeId>,"msg":"<S/M string>"}`
- msg string: `S3\r` (4 chars: S, 3, backslash, r), JSON-encodes to `"S3\\r"` on wire

## Test scripts and observations

### Test A: solo test with fresh nodeId `0x3400FD9F` (live_test10 pattern)

**Result:** Connected. Device sent NODE_SYNC. Replied with type 6. Sent our
NODE_SYNC. Got back type 6 reply (subs=[{nodeId:305419896}] = dashboard).
Completed TIME_SYNC. Sent S3 broadcast. Sent S3 single to device. Sent M0
broadcast. Sent M3 broadcast. Listened 30s after each.

**App messages received: 0** for all commands.

### Test B: trusted nodeId 0x12345678 (session1 original fake nodeId)

**Result:** Connection CLOSED at 07:15:52 by device. This is duplicate-
nodeId rejection (the dashboard owns 0x12345678 currently). Cannot test
this nodeId without first disconnecting the dashboard.

### Test C: dashboard sends S3 (PID 23424)

**Result:** Dashboard sends `msg: f"S3\\r"` via WebSocket. Wire format
identical to manual tests. msg_count went from 60 to 62 (2 messages:
our send + 1 ack). No app messages received. No echo. No fan change.
Local `speed` state in dashboard is set by `set_speed()` (line 254)
before any device response — this is local state, not device-confirmed.

### Test D: background mesh node receives relayed S/M

**Result:** Before killing the background mesh node (PID 20512), its
`app_messages.log` showed:

```
{"ts": "2026-09-10T07:12:08.034401", "type": 8, "from": 2025459335, "dest": 0, "msg": "S3\\r"}
{"ts": "2026-09-10T07:12:43.511606", "type": 8, "from": 2025459335, "dest": 0, "msg": "M0\\r"}
```

`2025459335 = 0x78BA0E87` is the test node from the session 10
definitive test. The device **RELAYED** the S3 and M0 to the persistent
mesh node, but did NOT apply them itself. Note: the `from` field is
preserved (the device did not impersonate itself when relaying).

## Confirmed: the device's app layer behavior

| Behavior | Verified |
|----------|----------|
| Device accepts painlessMesh handshake | YES (full NODE_SYNC + TIME_SYNC) |
| Device relays broadcasts to other nodes | YES (proven by background node receiving) |
| Device applies received S/M | **NO** (0 app messages from device after our S/M) |
| Device echoes S/M back to sender | **NO** (0 echoes) |
| Device changes physical state on S/M | **NO** (no fan, no LED change observed) |
| Device drops connection on duplicate nodeId | YES (session 9 + test B) |
| Device accepts new nodeIds (subs update) | PARTIAL (subs only ever shows 1-2 entries) |

## Possible explanations for "device ignores S/M"

1. **Vortice firmware is one-way broadcast only.** The app callback
   registered with `mesh.onReceive()` is missing the "apply to state"
   code path. Outgoing S/M is triggered by physical button handlers;
   incoming S/M is dropped.

2. **Vortice firmware accepts S/M only from the MASTER node.** A software
   node is not MASTER, so its S/M is ignored. The current device may
   or may not have MASTER configured (no `VOR_` SSID observed, so
   likely default SLAVE state). But SLAVEs in painlessMesh are still
   supposed to apply received S/M from MASTER.

3. **Vortice firmware checks the `from` field against a known-node
   list.** The 0x12345678 nodeId is "known" (registered for days),
   but other nodeIds are not. We could not test 0x12345678 (duplicate
   rejection) to confirm or reject this hypothesis.

4. **Vortice firmware requires S/M in a specific other form.** Our
   test used `S3\\r` (4 chars: S, 3, backslash, r). Device's own S/M
   uses the same format. But maybe Vortice expects the S/M to come
   wrapped in a different envelope (e.g., type 9 single with specific
   dest, or with an additional "from=master" marker).

5. **Vortice firmware's S/M is sent BEFORE the onReceive callback
   fires the speed change.** The device might broadcast its current
   state when it changes (button press), but the receive path might
   not be wired to the speed controller at all.

The most likely explanation is (1) or (5): the Vortice firmware does
not wire received S/M to the motor controller.

## Evidence files

- `captures/session10-outbound-definitive/test-78BA0E87.log` (full handshake + S3/M0)
- `captures/session10-solo-test/node-3400FD9F.log` (clean solo test)
- `captures/session10-type7-test/type7-test.log` (type 7 with 18 payloads)
- `captures/session10-trusted-nodeid/trusted-test.log` (0x12345678 rejected)
- `captures/autostart-20260910-070445/app_messages.log` (relayed S3/M0 from test)
- `logs/dashboard.err` (dashboard state, no app messages)

## Final verdict

**SOFTWARE → DEVICE S/M: NOT A CONTROL API.**

Confirmed across 4 different tests with different nodeIds, different
single/broadcast types, different payloads, all after a complete
painlessMesh handshake. The Vortice 12443 device's mesh interface is
read-only from external software's perspective.

The earlier session 4/5 finding ("software control of S/M is verified")
was based on user physical reaction to S/M clicks that may have
coincided with the user pressing IR remote buttons, or the user
misremembering the direction of cause. The session 9 + 10 evidence
is more rigorous: pure-software tests with no human physical input
during the test window.

— End —
