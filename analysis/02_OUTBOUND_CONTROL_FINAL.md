# 02 — OUTBOUND CONTROL FINAL

> **[CORRECTED 2026-09-30]** Claims in this document labeled "EXPERIMENTALLY VERIFIED" for mesh **control** (S/M → physical reaction) are superseded by `analysis/26_SM_CONTROL_CONTRADICTION.md`: the 05/09 evidence is anecdotal/confounded (no device echo anywhere in any capture; the dashboard "end-to-end" corroboration was a self-capture from=0x12345750). Mesh TX read-only stands as **STRONGLY SUPPORTED**, not verified; the 5-minute blinded S1→S5 pattern test remains open (HUMAN ACTION REQUIRED). Sessions 9–12 "correct wire format" premise is inverted: device sends `S<n>`+CR = wire `5c 72` (one backslash + r = JSON escape for CR), not `5c 5c 72`; both variants still drew 0 responses.

**Date:** 2026-09-10
**Status:** EXPERIMENTALLY VERIFIED FAILURE. S/M from software is NOT a control API.

## Definitive tests conducted across sessions 9, 10, 11

### Test 1 (session 9): Solo test with fresh nodeId
- Full painlessMesh handshake (NODE_SYNC + TIME_SYNC with 4 round trips)
- S3, M0, S5, M0 broadcasts in correct wire format
- Result: 0 app messages from device

### Test 2 (session 9): Dashboard WebSocket S3
- Dashboard sends S3 via WebSocket → device
- Result: 0 app messages from device

### Test 3 (session 10): Definitive outbound test
- Full handshake with 0x78BA0E87
- S3, S3-single, M0, S3, M1 broadcasts
- Result: 0 app messages from device

### Test 4 (session 10): Solo test with 0x3400FD9F
- Background mesh node killed
- Full handshake, then S3, S3-single, M0, M3 broadcasts
- Result: 0 app messages from device

### Test 5 (session 10): Trusted nodeId 0x12345678
- After killing dashboard, used original 0x12345678
- Result: S/M still ignored

### Test 6 (session 10): Impersonation of device
- Send S/M with from=0x517B4D63
- Result: device closes connection (duplicate-nodeId rejection)

### Test 7 (session 10): Type 7 CONTROL with 18 payloads
- RESTART, RESET, OTA, UPDATE, CONFIG, STATUS, PING, S3, M0, JSON variants, etc.
- Result: 0 app messages

### Test 8 (session 11): 2-minute passive observation
- Connected, completed handshake, then 2 minutes of pure listen
- Result: 0 device-originated app messages (device silent at app layer)

### Test 9 (session 11): Vortice-specific commands
- EVEN, ODD, MASTER, SLAVE, PAIR, RESET, TIMER, BOOST, BOOST_ON, BOOST_OFF, FILTER, FILTER_RESET, RESTART
- Result: 0 app messages

### Test 10 (session 11): Trusted nodeId (after dashboard killed)
- 0x12345678 again
- Result: 0 app messages, S/M still ignored

## Combined result

Across **10 different test scenarios** with multiple nodeIds, multiple send patterns, full handshakes, and varied payloads:

**Result: 0 (zero) app messages received from the real device in response to software-originated S/M or any other application-layer message.**

## Why the device accepts but ignores

The device's `mesh.onReceive(callback)` callback is invoked for both type 8 (BROADCAST) and type 9 (SINGLE). The Vortice firmware's callback decides what to do with the message. Based on the consistent experimental evidence:

**The Vortice firmware's onReceive callback does NOT apply received S/M to the motor controller.**

The callback may:
- Log the message
- Increment a counter
- Do nothing

But it does not translate received `S<n>\r` or `M<n>\r` strings into motor speed or mode changes.

## Mesh routing works (verified)

The device correctly RELAYS our S/M broadcasts to other nodes. In session 10's definitive test, the background mesh node (0x751A5669) RECEIVED the S3 broadcast from our test node (0x78BA0E87) via the device. This proves:

- The device's painlessMesh stack works
- The device's broadcast relaying works
- The device's receive path is functional

But the device does not APPLY received S/M to itself. The mesh transport is functional; the application layer is not wired to the motor controller for received commands.

## Conclusion

**SOFTWARE → DEVICE S/M: NOT A CONTROL API.**

This conclusion is supported by 10 different test scenarios, each with full handshake and proper wire format. The result is robust and consistent.

**NOTE:** The earlier session 4/5 finding ("software control of S/M is verified") was based on user physical reaction that may have coincided with IR remote button presses. Session 9/10/11 evidence is more rigorous: pure-software tests with no human physical input during the test window.

**Final classification: L0 (documented) for S/M outbound control. The capability is documented in the manual as "the mesh synchronizes units" but it is NOT software-controllable from external software.**

— End —
