# PROTOCOL SPECIFICATION — VORTICE VORT HRW 30 MONO EVO HCS WiFi (12443)

Status: REVERSE ENGINEERED (partial) — 2026-09-05
Confidence levels: PROVEN (capture-verified) / INFERRED / UNKNOWN

## 1. Network layer

| Item | Value | Confidence |
|------|-------|------------|
| Wi-Fi module | Espressif ESP32 (OUI 40:91:51) | INFERRED (OUI + lwIP DHCP fingerprint) |
| Role | MASTER / ESP-MESH root node (softAP + DHCP + TCP server) | INFERRED |
| SSID (broadcast) | `VORTICE_HRW ` — 12 bytes, trailing space (hex 564F52544943455F48525720) | PROVEN |
| BSSID | 42:91:51:7b:4d:63 (locally-administered bit set) | PROVEN |
| Security | WPA2-PSK CCMP | PROVEN |
| PSK derivation | PBKDF2-SHA1(passphrase=`12345678    ` (12 bytes, space-padded), ssid=`VORTICE_HRW ` (12 bytes), 4096 iterations) | PROVEN (connects) |
| Channel | 1 (2.4 GHz, 802.11g) | PROVEN |
| IPv4 subnet | 10.77.99.0/24 | PROVEN |
| Gateway/DHCP/DNS | 10.77.99.1 (the device itself) | PROVEN |
| DHCP server | lwIP-style: lease 12h, MTU 576, router discovery | PROVEN |
| DNS service | none (ICMP port unreachable) | PROVEN |
| Open TCP ports | 5555 only (full 1-65535 scan) | PROVEN |
| Open UDP ports | none found | PROVEN |
| HTTP/mDNS/SSDP | none | PROVEN |

## 2. Application protocol (TCP 5555)

- Framing: null-terminated JSON messages (`\x00` terminator)
- Server closes connection after ~10s idle if client does not ack heartbeats

### 2.1 Message envelope

```json
{"nodeId": <uint32>, "type": <int>, "dest": <uint32>, "from": <uint32>, "msg": {...}}
```

- `nodeId` = last 4 bytes of Wi-Fi MAC (device: 1367035235 = 0x517B4D63)
- `dest` = 0 means broadcast
- `from` = sender nodeId

### 2.2 Top-level types

| type | Direction | Meaning | Confidence |
|------|-----------|---------|------------|
| 5 | Device -> Client | Heartbeat (every ~61.5s) | PROVEN |
| 6 | Client -> Device | Heartbeat ack | PROVEN |
| 4 | both | Data message (msg sub-object) | PROVEN |
| 3 | both | Broadcast relay (dest=0 echoed to all clients) | PROVEN |
| 9 | both | Broadcast relay (dest=0) | PROVEN |
| 0,1,2,7,8,10-100 | — | No response observed | PROVEN (no response) |

### 2.3 msg sub-types (inside type 4)

| msg.type | Direction | Meaning | Confidence |
|----------|-----------|---------|------------|
| 0 | Device -> Client | Time request (client replies with its time) | PROVEN |
| 1 | both | Time response `{t0: <µs>}` | PROVEN |
| 2 | Device -> Client | Round-trip echo `{t0, t1, t2}` (t1=rx µs, t2=tx µs) | PROVEN |
| 3+ | Client -> Device | No response to any field combination tested | PROVEN (no response) |

### 2.4 Time sync semantics

- Device asks unknown nodeIds for time (msg.type 0); client replies msg.type 1 with t0 = µs since epoch (mod 2^32)
- Device pushes its time (msg.type 1) to plausible mesh nodeIds (SLAVE sync)
- Device validates t0 plausibility (rejects 0 and implausible values)
- Device echoes client t0 in msg.type 2 with its own rx/tx timestamps
- t1/t2 are 32-bit µs uptime counters (wrap at 71.6 min)
- Purpose: cycle coordination (alternating intake/extraction every 1-2 min)

### 2.5 Control API

- NONE FOUND. 100+ probes with all plausible field names (speed/mode/power/boost/night/hum/velocita/modalita/...) and structures produced no control responses.
- UNKNOWN: whether SLAVE units accept commands from MASTER (no SLAVE present to test)

## 3. Conclusions

1. The mesh network IS an IP network (contradicts "mesh-only" assumption)
2. The protocol is for unit-to-unit synchronization only
3. No external control interface exists
4. Control is via IR remote, physical buttons, or dry contact input (per manual)
