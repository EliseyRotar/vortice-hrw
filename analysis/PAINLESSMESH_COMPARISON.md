# PAINLESSMESH COMPARISON — Vortice 12443 vs painlessMesh source

Date: 2026-09-05
Source: painlessMesh master @ github.com/gmag11/painlessMesh (cloned 2026-09-05)
Files: src/painlessmesh/protocol.hpp, router.hpp, ntp.hpp, layout.hpp, tcp.hpp,
       src/arduino/wifi.hpp, src/painlessMeshConnection.cpp

## Feature comparison

| Feature | painlessMesh | Vortice observed | Match? |
|---------|--------------|------------------|--------|
| TCP port | 5555 default | 5555 only open port | YES |
| Framing | null-terminated JSON | null-terminated JSON | YES |
| nodeId | last 4 bytes of softAP MAC (encodeNodeId) | 0x517B4D63 = last 4 of 42:91:51:7B:4D:63 | YES |
| AP IP | 10.(nodeId>>8&0xFF).(nodeId&0xFF).1 | 10.77.99.1 (0x77=119? no: nodeId 0x517B4D63 -> byte2=0x4D=77, byte1=0x63=99) | YES (exact formula match) |
| Channel | default 1 | channel 1 | YES |
| type 3 | TIME_DELAY (routing SINGLE) | observed type 3 relayed | YES |
| type 4 | TIME_SYNC | observed time sync wrapper | YES |
| type 5 | NODE_SYNC_REQUEST (carries subs tree) | observed every ~61.5s | YES |
| type 6 | NODE_SYNC_REPLY | observed ack | YES |
| type 7 | CONTROL (deprecated, no handler) | no response observed | YES (consistent) |
| type 8 | BROADCAST (msg = string) | not yet observed | UNKNOWN |
| type 9 | SINGLE (msg = string) | observed relayed | YES |
| type 10/11/12 | OTA Announce/DataRequest/Data | not yet tested | UNKNOWN |
| msg.type 0 | TIME_SYNC_REQUEST (ask other to request time) | observed | YES |
| msg.type 1 | TIME_REQUEST (t0 = own time) | observed | YES |
| msg.type 2 | TIME_REPLY (t0,t1,t2) | observed | YES |
| t0/t1/t2 | uint32 µs, wraps 71.6 min | observed | YES |
| node sync interval | TASK_MINUTE (60s) | ~61.5s | YES |
| time sync interval | TIME_SYNC_INTERVAL = 1 min | ~61.5s | YES |
| time sync on new connection | 10s after node sync | observed ~10s after ack | YES |
| connection timeout | NODE_TIMEOUT 5s if no node sync | closes ~10s if no ack | YES (close) |
| JSON field order | type,dest,from,msg | nodeId,type,dest,from,msg | PARTIAL (Vortice adds nodeId) |
| nodeId field in envelope | only in NodeTree (subs) | present in every envelope | PARTIAL (Vortice adds it) |
| adopt() time-master logic | fewer subs adopts; equal -> smaller nodeId is master | device asks time from larger nodeIds, pushes to smaller | YES (matches) |
| softAP SSID | user-set | VORTICE_HRW (12-byte padded) | YES (custom) |
| password | user-set | 12345678 (12-byte padded) | YES (custom) |
| DHCP | ESP32 softAP DHCP (lwIP) | observed lwIP fingerprint | YES |
| OTA | plugin types 10/11/12, base64 data | untested | UNKNOWN |

## Key source evidence

### apInit() — IP derivation (src/arduino/wifi.hpp)
```cpp
void apInit(uint32_t nodeId) {
    _apIp = IPAddress(10, (nodeId & 0xFF00) >> 8, (nodeId & 0xFF), 1);
    ...
}
```
nodeId 0x517B4D63 -> (0x4D63 & 0xFF00)>>8 = 0x4D = 77, (0x4D63 & 0xFF) = 0x63 = 99
-> 10.77.99.1. OBSERVED: 10.77.99.1. EXACT MATCH.

### encodeNodeId (src/painlessmesh/tcp.hpp)
```cpp
value |= hwaddr[2] << 24; value |= hwaddr[3] << 16; value |= hwaddr[4] << 8; value |= hwaddr[5];
```
MAC 42:91:51:7B:4D:63 -> 0x517B4D63 = 1367035235. OBSERVED nodeId. EXACT MATCH.

### Node sync (src/painlessMeshConnection.cpp)
- nodeSyncTask every TASK_MINUTE (60s), sends NodeSyncRequest with own tree
- AP side: enableDelayed(10 * TASK_SECOND) — first request 10s after connect
- OBSERVED: first type 5 ~10s after connect, then ~61.5s. MATCH.

### Time sync (src/painlessmesh/ntp.hpp + router.hpp)
- After first node sync: timeSyncTask every 10s until first successful sync,
  then TIME_SYNC_INTERVAL (1 min)
- adopt(): mySubCount > remoteSubCount -> I am time master (send msg.type 0);
  equal -> smaller nodeId is master
- OBSERVED: device sends msg.type 0 to unknown nodeIds (nodeId=0 -> device
  has more subs), sends msg.type 1 (t0) to plausible nodeIds. MATCH.

### handleTimeSync msg.type 2 (TIME_REPLY)
- clockOffset = (t1-t0)/2 + (t2-t3)/2; if |offset| < 5ms -> delay 1 min
- OBSERVED: device echoes t0 and returns t1/t2. MATCH.

### SINGLE/BROADCAST (src/painlessmesh/protocol.hpp)
```cpp
class Single { int type = SINGLE; uint32_t from; uint32_t dest; TSTRING msg = ""; }
```
- msg is a STRING. Prior Vortice probes sent msg as JSON object -> parsed as
  empty/ignored by painlessMesh. This explains "no response" to 100+ probes.

### CONTROL type 7
- "deprecated" in source; no package callback registered for type 7.
- Prior probes of type 7 got no response. CONSISTENT.

## Verdict

H2 (painlessMesh) is CONFIRMED by:
1. Exact IP derivation formula match (10.77.99.1)
2. Exact nodeId derivation match
3. Exact port, channel, framing, message types, timing constants
4. Exact time-sync semantics including adopt() behavior

The Vortice firmware is painlessMesh (or a fork with identical transport).
The "nodeId" field added to every envelope is a minor deviation (or an older
painlessMesh version). Application payloads (type 8/9) are the remaining
unknown — they can only be discovered with a properly registered mesh node
and physical state changes.
