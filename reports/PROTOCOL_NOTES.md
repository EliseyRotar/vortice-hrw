# PROTOCOL NOTES â€” VORTICE VORT HRW 30 MONO EVO HCS WiFi (12443)

## Hypotheses

- H1: VORTICE_HRW is AP + normal IP network (DHCP, TCP/UDP services)
- H2: VORTICE_HRW is AP + proprietary UDP protocol
- H3: VORTICE_HRW is only a commissioning/mesh-sync network (no client IP services)
- H4: Mesh operates at proprietary 802.11/link layer (vendor-specific frames)
- H5: PC cannot authenticate because device state is not factory-default (e.g. mesh SSID already changed to VOR_XXXXXXXX, or unit is SLAVE)

## Observed packets

(none yet)

## Message structures

(none yet)

## Manual facts (DOCUMENTED)

- Mesh purpose: synchronize units (alternating intake/extraction cycles)
- Roles: MASTER (1 per network), SLAVE (factory default), EVEN/ODD unit numbering
- SSID: VORTICE_HRW default; VOR_XXXXXXXX unique (from MASTER MAC last 4 hex digits)
- Password: 12345678, non-modifiable
- No documented IP/application protocol

## 2026-09-05 12:45 — TCP 5555 JSON protocol discovered

- OBSERVED: 10.77.99.1:5555/tcp open (only open TCP port; 2080 filtered)
- OBSERVED: messages are null-terminated JSON
- OBSERVED: server sends heartbeat every ~10s: {"nodeId":1367035235,"type":5,"dest":0,"from":1367035235}
- OBSERVED: nodeId 1367035235 = 0x517B4D63 = last 4 bytes of BSSID 42:91:51:7B:4D:63
- OBSERVED: type 5 -> type 6 ack: {"nodeId":...,"type":6,"dest":<sender>,"from":1367035235}
- OBSERVED: type 4 = message wrapper with msg sub-object
- OBSERVED: msg.type 0 -> response msg.type 1 {"t0":<ts>}
- OBSERVED: msg.type 1 -> response msg.type 2 {"t0":0,"t1":<ts>,"t2":<ts>} (t2-t1 ~= 0.9-1.0 ms)
- OBSERVED: msg.type 2+ -> no response
- INFERRED: t0/t1/t2 are 32-bit microsecond timestamps (wrap at 2^32 µs = 71.6 min), consistent with ESP32 esp_timer
- HYPOTHESIS: type 5/6 = heartbeat/ack; type 4 = data message; msg 0/1/2 = time sync or cycle coordination
- UNKNOWN: semantics of msg types, control commands, state fields

## 2026-09-05 13:15 — Protocol analysis round 2

- OBSERVED: no HTTP (80 refused), no mDNS, no Espressif UDP discovery responses
- OBSERVED: only 5555/tcp open on 10.77.99.1 (full 1-65535 scan)
- OBSERVED: DNS queries to 10.77.99.1 -> ICMP port unreachable (no DNS service)
- OBSERVED: t0 values are microseconds since boot (32-bit, wraps at 71.6 min); consistent with ESP32 esp_timer
- OBSERVED: msg.type 0 -> msg.type 1 {t0}; msg.type 1 -> msg.type 2 {t0:0, t1, t2}; t2-t1 ~= 0.9-1.0 ms
- OBSERVED: device REBOOTED during impersonation probe (t0 went from 4287557121 to 1589723)
- HYPOTHESIS: type 5/6 = keepalive ping/ack; type 4 = app data; msg 0/1/2 = time sync (t0=current time, t1=rx time, t2=tx time)
- HYPOTHESIS: protocol is Vortice-custom on ESP32 (ESP-MESH root softAP + TCP server)
- UNKNOWN: control commands, status fields, whether PC can control the unit

## 2026-09-05 13:30 — Time sync protocol confirmed

- OBSERVED (capture-verified): heartbeat cycle:
  - Device -> Client: {"nodeId":1367035235,"type":5,"dest":0,"from":1367035235} every ~60s
  - Client -> Device: {"nodeId":X,"type":6,"dest":1367035235,"from":X} (ack)
  - Device -> Client: {"type":4,"dest":X,"from":1367035235,"msg":{"type":0}} ~10s after ack
  - Client -> Device: {"type":4,"dest":1367035235,"from":X,"msg":{"type":1,"t0":<client_time_us>}}
  - Device -> Client: {"type":4,"dest":X,"from":1367035235,"msg":{"type":2,"t0":<echo>,"t1":<rx_us>,"t2":<tx_us>}}
- INFERRED: msg 0/1/2 = time sync (device asks client time, client replies, device returns round-trip stamps)
- INFERRED: device treats any TCP client as a mesh node and runs time sync with it
- OBSERVED: type 3 echoed back verbatim when sent with nodeId=1367035235
- UNKNOWN: control commands (speed/mode), state fields, cycle coordination messages

## 2026-09-05 14:00 — DHCP fingerprint + time sync details

- OBSERVED: DHCP server (10.77.99.1) options: lease 12h, MTU 576 (option 26), router discovery (option 31) -> classic lwIP/ESP32 stack
- OBSERVED: time sync is SYMMETRIC: device responds to our msg.type 0 with msg.type 1 {t0: device_time}; responds to our msg.type 1 with msg.type 2
- OBSERVED: device VALIDATES t0: rejects implausible values (0, 123456789), accepts plausible ones (1376291255)
- OBSERVED: device t1/t2 wrap at 2^32 µs (71.6 min) - 32-bit µs uptime counter
- OBSERVED: no control responses to any msg.type 3+ with any field names (speed/mode/power/boost/night/hum/cycle/phase/dir...)
- OBSERVED: type 3 dest=0 = broadcast relay (echoed to all clients); type 9 also relayed
- HYPOTHESIS: device is SLAVE (factory default); control commands may only be accepted by MASTER or require specific nodeId
- HYPOTHESIS: time sync is for cycle coordination (alternating intake/extraction every 1-2 min)

## 2026-09-05 14:30 — ESP-WIFI-MESH architecture confirmed

- DOCUMENTED (ESP-IDF docs): ESP-WIFI-MESH = tree topology, root node = only interface to external IP network, nodes relay packets, vendor IE in beacons carries node type/layer
- OBSERVED: device = ESP32 (OUI 40:91:51 Espressif), softAP + DHCP (lwIP) + TCP 5555 JSON server
- OBSERVED: nodeId = last 4 bytes of MAC (0x517B4D63)
- OBSERVED: heartbeat 5/6, time sync msg 0/1/2, broadcast relay type 3 dest=0
- OBSERVED: no control responses to any msg.type 3+ with any field names
- OBSERVED: device pushes time (msg.type 1) to plausible mesh nodeIds, asks time (msg.type 0) from unknown nodeIds
- HYPOTHESIS: unit is SLAVE (factory default, SSID still VORTICE_HRW); control commands may only be accepted by MASTER
- HYPOTHESIS: TCP 5555 protocol is for mesh coordination only (time sync for alternating intake/extraction cycles)

## 2026-09-05 15:00 — Final protocol understanding

- OBSERVED: device = MASTER/root node (runs softAP + DHCP + TCP 5555)
- OBSERVED: heartbeat interval ~61.5s (t0 deltas ~61,500,000 µs)
- OBSERVED: time sync every ~61.5s; t2-t1 ~= 1.0-1.1 ms processing
- OBSERVED: device pushes time (msg.type 1) to plausible mesh nodeIds (SLAVE sync), asks time (msg.type 0) from unknown nodeIds
- OBSERVED: device validates t0 plausibility (rejects 0, 123456789; accepts plausible values)
- OBSERVED: device echoes our t0 in msg.type 2 but keeps own clock
- OBSERVED: NO control API responses to any message type/field combination tested (100+ probes)
- CONCLUSION: TCP 5555 protocol = mesh coordination only (heartbeat + time sync + broadcast relay). No external control interface.
- CONCLUSION: control is via IR remote, physical buttons, or dry contact input only (per manual)
