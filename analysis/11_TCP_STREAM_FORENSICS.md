# 11 — TCP STREAM FORENSICS

**Date:** 2026-09-10
**Status:** Complete TCP stream reconstruction. No hidden application data.

## TCP stream characteristics

### Connection lifecycle
1. Client opens TCP to 10.77.99.1:5555
2. Device accepts (ESP32 AsyncServer, painlessMesh v1.4.2)
3. After 10 seconds: device sends first NODE_SYNC_REQUEST
4. Client replies with NODE_SYNC_REPLY
5. Device sends TIME_SYNC_REQUEST (msg.type=0)
6. Client replies with TIME_REQUEST (msg.type=1)
7. Device replies with TIME_REPLY (msg.type=2)
8. Repeating: NODE_SYNC every ~60s, TIME_SYNC every ~60s

### Framing
- JSON objects null-terminated (`\x00`)
- No length prefix
- No escape sequences
- No multi-frame encoding
- TCP_NODELAY set (no Nagle buffering, immediate send)

### Frame analysis (`telemetry/raw_frames.log`)

- **2,042 RECV frames** (from device)
- **1,355 SEND frames** (from our test node)
- **Frame length**: min 22 bytes, max 535 bytes, avg 85.7 bytes
- **Most common**: short JSON like `{"type":4,"dest":X,"from":Y,"msg":{"type":Z}}` (~95 bytes)

## RECV types observed (from real device)

| Type | Count | Description |
|------|-------|-------------|
| 4 (TIME_SYNC) | 769 | Time sync with msg sub-type |
| 5 (NODE_SYNC_REQUEST) | 270 | With/without subs[] |
| 6 (NODE_SYNC_REPLY) | 453 | Same structure as 5 |
| 8 (BROADCAST) | 548 | S/M only |

**No type 3, 7, 9, 10, 11, 12 from device. Ever.**

## Largest RECV frames (top 10)

| Size | Source | Type | Notes |
|------|--------|------|-------|
| 535 bytes | node 305446913 | 8 | "AAAA..." fuzz test by fake node |
| 535 bytes | node 305446913 | 8 | Same fuzz |
| 534 bytes | node 305446913 | 8 | Same fuzz |
| 301 bytes | node 305446913 | 8 | Same fuzz |
| 173 bytes | node 305446913 | 8 | Same fuzz |
| **137 bytes** | **device 0x517B4D63** | 5/6 | NODE_SYNC with 3 sub nodes |
| 116 bytes | device 0x517B4D63 | 5/6 | NODE_SYNC with 2 subs |
| 116 bytes | device 0x517B4D63 | 5/6 | Same |

**The largest device-originated frame is 137 bytes (NODE_SYNC with 3 subs).** This is well within the painlessMesh normal range.

## Concatenated frames

`captures/telemetry/raw_frames.log` has 769 lines that appear to have "multiple JSON objects" — these are actually single JSON objects with nested `msg.type` fields (TIME_SYNC has `msg: {type: 0, t0: ..., t1: ..., t2: ...}`).

No actual frame concatenation in the raw stream. Each frame is properly null-terminated.

## Unusual payload analysis

**0 unusual msg strings from device 0x517B4D63.** All 195 device-originated type 8 messages have msg as one of: `S1\\r`, `S2\\r`, `S3\\r`, `S4\\r`, `S5\\r`, `M0\\r`, `M1\\r`, `M2\\r`, `M3\\r`, or the CR variants.

The 535-byte "AAAA..." frames are from test node 305446913 (not the device), which is one of the earlier-session fake nodes doing fuzz testing.

## What was NOT in the TCP stream

- No HTTP requests/responses (no port 80 traffic)
- No binary payloads (all frames are ASCII JSON)
- No multi-frame coalesced messages
- No escaped/encoded content
- No fragmented frames
- No mDNS/multicast
- No other TCP connections
- No keepalive bytes
- No text outside JSON

## Direction of communication

- Device → Node: NODE_SYNC, TIME_SYNC, BROADCAST (S/M)
- Node → Device: NODE_SYNC_REPLY, TIME_SYNC_REPLY, optional BROADCAST
- Device → Node: NO type 9 SINGLE
- Device → Node: NO custom types >= 13

## Time correlation

- NODE_SYNC: ~60s intervals
- TIME_SYNC: ~60s intervals
- S/M: irregular (only on state change)
- 2 unexplained S1 events at 15:05:02 and 15:06:15 (session 4/5) — 73s apart
  - Likely related to remote control or power state
  - Not 30 minutes apart (not TIMED BOOST)

## Concatenation analysis

The painlesMesh source (`painlessMeshConnection.cpp:208-241`) shows:
- `addMessage` adds to a queue
- `writeNext` sends the next message
- No message coalescing at app layer
- Multiple JSON objects are sent as separate `b'...\\x00'` writes

This means if the device sends S+M in quick succession, they appear as 2 separate `RECV` lines in the log.

## Connection state machine

```
[client]  [device]
   |  ----SYN---->  |
   |  <---SYN-ACK--  |
   |  ----ACK---->  |
   |  <---ACK-----  |  (connection established)
   |        |       |  (10 sec wait)
   |  <---NS_REQ---  |  (device initiates mesh)
   |  ----NS_REPLY->  |
   |  <---TS_REQ---  |
   |  ----TS_REQ-->  |
   |  <---TS_REPLY--  |
   |  <---NS_REQ---  |  (60 sec later)
   |  <---TS_REQ---  |  (60 sec later)
   |  <---BROADCAST  |  (on state change)
   |  ----BROADCAST>  |  (our attempt, ignored)
   |  ...           |
   |  ----FIN---->  |  (or device closes)
```

The device is the "initiator" of mesh management. The client is "responder".

## Connection limits

- ESP32: MAX_CONN=10
- ESP8266: MAX_CONN=4
- We observed at most 2 concurrent connections (background mesh node + dashboard + occasional test)

## Forward secrecy

None. All frames are plaintext. The mesh provides no encryption at the application layer (only WPA2-PSK at WiFi layer).

## Defensive observations

1. **No frame padding** — frames are variable-length, no fixed-size padding
2. **No length prefix** — relies on null-byte termination
3. **No checksum** — relies on TCP's built-in checksum
4. **No encryption at app layer** — anyone on WiFi can sniff

These are all consistent with standard painlessMesh (which is designed for trusted local networks, not secure networks).

## Conclusion

**The TCP stream on port 5555 is 100% standard painlessMesh v1.4.2 with no hidden application protocol.**

- 2,042 RECV frames from device
- 0 non-standard types
- 0 unusual payloads
- 0 multi-frame encodings
- 0 binary data
- 0 text outside JSON

The stream is fully characterized and contains only:
- NODE_SYNC (mesh management)
- TIME_SYNC (mesh management)
- BROADCAST with S/M (application data)

**No hidden application data exists in the TCP stream.**
