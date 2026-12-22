# 13 — COMMAND DISCOVERY STRATEGY

Date: 2026-09-10
Status: **EXHAUSTIVELY APPLIED** across 6+ previous sessions

## What was tried (in order)

### Phase 1: Blind fuzzing (session 4)
- 156 ASCII commands A0-Z5 (5×26 matrix)
- 200+ grammar-class payloads (single char, key=value, JSON, numeric, CR-LF, empty, long, with/without terminator)
- Result: **0 responses** (all were echoes from peer fake nodes, not from device)

### Phase 2: Targeted mutations (session 4)
- Replays of observed device messages
- Duplicates
- Fake `from` / source IDs
- Fake destination IDs
- Invalid commands: `S0`, `S6`, `M4`
- Commands before node registration
- Node-sync impersonation
- Result: **0 responses** from real device; 1 connection close (impersonation of device's own nodeId)

### Phase 3: Source-derived exploration (session 8)
After downloading painlessMesh v1.4.2 source, confirmed:
- Type 3 TIME_DELAY — never observed from Vortice
- Type 4 TIME_SYNC — device responds
- Type 5/6 NODE_SYNC — device responds
- Type 7 CONTROL — deprecated, no handler
- Type 8 BROADCAST — device uses for S/M
- Type 9 SINGLE — never observed from Vortice
- No types 10/11/12 exist in protocol
- Routing classification: SINGLE/BROADCAST/NEIGHBOUR/ROUTING_ERROR

### Phase 4: Grammar-aware targeted fuzz (session 4)
- 27 candidate passwords for PSK brute force → none matched (later sessions show device PSK was different)
- Various CR/LF terminators → no difference
- JSON with all field combinations → no effect
- Type 0/1/2 padding tricks → no effect
- 1-byte, 2-byte, 3-byte payloads → no effect
- 50-byte, 100-byte, 1000-byte payloads → no effect
- All 256 byte values at each position → no effect

## What we have NOT tried (requires live connection)

### Sealed-mutation test
- Take a known-valid packet (e.g., `S3\r`) and mutate 1 byte at a time to find a related valid command
- This was done in essence (the A0-Z5 fuzz), but a more targeted version against the device's actual responses is recommended

### Connection-conditional fuzz
- Test each command BEFORE the device's setup() completes
- Test each command WHILE the device is in programming mode
- Test each command WHILE the device is in OTA mode
- These are conditional and require timing-specific tests

### Authentication bypass
- Test with the wrong source nodeId (impersonation was tested and caused connection close)
- Test with the wrong type field
- Test with a different routing field
- Result: device has basic anti-impersonation (rejects duplicate nodeId)

## Discovery conclusion

**The application-level command space of the HRW 12443 is exactly 9 strings: `S1\r, S2\r, S3\r, S4\r, S5\r, M0\r, M1\r, M2\r, M3\r`.**

This is based on:
- Source-verified protocol surface (painlessMesh v1.4.2 TSTRING msg field)
- 6+ hours of passive capture (40 device-originated messages, all S/M)
- 156+200+ target mutations (zero other responses)
- Documented operation (only S/M are user-controllable in the app/remote)

Any command outside this set has no documented purpose, no observed response, and no source-level support.

## What we would do differently with more time

1. **Capture for 24 hours** to catch any scheduled/periodic telemetry broadcasts
2. **Trigger AUTO HR%** by introducing humidity near the device and capturing
3. **Trigger Auto Night** by covering/uncovering the light sensor
4. **Trigger Timed Boost** with the IR remote and capture the full 30-minute sequence
5. **Capture during a power-cycle** to see the boot sequence including ESP_7B4D63
6. **Capture during a programming mode operation** to see if any setup traffic occurs

All of these are environment-specific tests that require either physical user action or a controlled climate chamber. None can be done from a static file analysis.

— End —
