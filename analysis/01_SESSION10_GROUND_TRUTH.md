# 01 — SESSION 10 GROUND TRUTH

**Date:** 2026-09-10
**Session:** 10
**Authoritative ground truth for all session 10 work**

## Target Device

**Product:** Vortice VORT HRW 30 MONO EVO HCS WiFi
**Product code:** 12443
**Official documentation source:** cod. 5.671.084.784, published 27/05/2026 (264 pages)

### Confirmed physical capabilities (from official manual)

- Integrated Wi-Fi mesh module (painlessMesh v1.4.2 SOURCE VERIFIED)
- 5 fan speeds (S1-S5)
- 4 operating modes (M0=Recupero, M1=Immissione, M2=Estrazione, M3=Naturale)
- 3 AUTO functions: Auto Night, Auto HR%, Auto Comfort
- Timed Boost (30 min auto-off)
- Humidity threshold (60/75/90%, default 75%)
- Filter timer (90/180/365 days, LED D indicator)
- Programming mode (MASTER/SLAVE/EVEN/ODD/SSID)
- Remote I/O 1 (clean contact, forces extraction at max speed)
- HCS version only: RH, temperature, ambient light sensors

## Network Identity (CONFIRMED, SOURCE VERIFIED)

| Property | Value | Source |
|----------|-------|--------|
| Wi-Fi SSID | `VORTICE_HRW ` (12 bytes, trailing space) | Wi-Fi scan, firmware padding |
| BSSID | 42:91:51:7b:4d:63 | Wi-Fi scan |
| Wi-Fi password | `12345678    ` (12 bytes, 4 trailing spaces) | PSK brute force, 111 candidates |
| PSK (PBKDF2-SHA1, 4096 iters) | 0167e3dda09bb56e525bfb83fbf44808462a0a22eba653d371d017794a42fa84 | computed |
| Wi-Fi channel | 1 | scan |
| Wi-Fi auth | WPA2-Personal/CCMP | scan |
| Max connections (ESP32) | 10 | painlessMesh configuration.hpp |
| Device nodeId | 0x517B4D63 | painlessMesh `tcp::encodeNodeId(mac)` formula |
| Device IP | 10.77.99.1 | painlessMesh `apInit` formula |
| Device TCP port | 5555 | painlessMesh `init()` default |
| Subnet mask | 255.255.255.0 | DHCP lease |
| DHCP server | 10.77.99.1 (device) | DHCP lease |
| HTTP port (80) | closed | Test-NetConnection failed |
| mDNS | not detected | nmap/mdns_probe |
| UART console | not exposed (no TX/RX pins) | n/a |

## Mesh Protocol (painlessMesh v1.4.2 SOURCE VERIFIED)

Downloaded from: https://github.com/gmag11/painlessMesh, tag v1.4.2, commit be52fd0
Saved to: `research/painlessmesh_v1.4.2/`

### Message types (source verified)

| Type | Name | Routing | Vortice uses? | Notes |
|------|------|---------|---------------|-------|
| 3 | TIME_DELAY | NEIGHBOUR | Not observed | Round-trip delay measurement |
| 4 | TIME_SYNC | NEIGHBOUR | YES | Subtype 0/1/2 = request/req/reply |
| 5 | NODE_SYNC_REQUEST | NEIGHBOUR | YES | Topology broadcast |
| 6 | NODE_SYNC_REPLY | NEIGHBOUR | YES | Topology reply |
| 7 | CONTROL | ROUTING_ERROR | **NOT USED** | Deprecated in v1.4.2, dead code |
| 8 | BROADCAST | BROADCAST | YES | Application data (S/M) |
| 9 | SINGLE | SINGLE | Not observed | Application data, single dest |
| 10/11/12 | OTA | n/a | **NOT USED** | Vortice doesn't call `initOTA()` |

### Subtype 4 (TimeSync) (source verified)

| Subtype | Name |
|---------|------|
| 0 | TIME_SYNC_REQUEST |
| 1 | TIME_REQUEST |
| 2 | TIME_REPLY |

### Wire format (verified byte-level)

- Frames are JSON objects, null-terminated (`\x00`)
- TimeSync JSON: `{"type":4,"dest":<id>,"from":<id>,"msg":{"type":<0|1|2>,"t0":...,"t1":...,"t2":...}}`
- NodeSync JSON: `{"nodeId":<id>,"type":<5|6>,"dest":<id>,"from":<id>,"subs":[...]}`
- Broadcast JSON: `{"type":8,"dest":0,"from":<id>,"msg":"<string>"}`
- Single JSON: `{"type":9,"dest":<id>,"from":<id>,"msg":"<string>"}`
- The msg field for S/M is the literal string `S3\r` (S, 3, backslash, r = 4 chars)
- On-wire JSON encodes backslash as `\\` (5c 5c), so the on-wire `msg` value is `S3\\r` (5 bytes)
- Device's own broadcasts use this exact format (verified in `captures/telemetry/raw_frames.log`)

## Session 9 S/M Outbound Result (AUTHORITATIVE)

**Source-verified in this session:**

A software mesh node, after completing a full painlessMesh handshake
(NODE_SYNC_REQUEST/REPLY + TIME_SYNC with 4 round-trips), sent broadcast
(type 8) and single (type 9) application messages with `msg` strings
`S3\r`, `M0\r`, `S1\r`, `S5\r`, `M3\r` (correct wire format).

**Result: 0 (zero) responses from the device.**

The device continued to send only TIME_SYNC pings and re-broadcasts of
its own NODE_SYNC. No S/M echo. No fan state change. No broadcast of
the new S/M back into the mesh. No type 3, 7, 9, 10, 11, 12 messages.

**Conclusion:** S/M from software → device is NOT a working control API.
The device's application layer is **read-only**: it broadcasts its own
state changes (triggered by physical buttons or IR), and it RELAYS
broadcasts from other nodes through the mesh, but it does NOT apply
incoming S/M to its own state.

## Session 10 New Discoveries

1. **Type 7 CONTROL is completely unused** by Vortice firmware.
   Tested with 18 different payloads (RESTART, RESET, OTA, UPDATE, CONFIG,
   STATUS, PING, S3, M0, JSON variants, etc.). Zero responses.

2. **The device has persistent nodeId memory.** The original fake node
   `0x12345678` (from session 1, also used by the running dashboard) is
   still in the device's subs list 2+ days later. Duplicate nodeId
   connection attempts are immediately closed.

3. **The device relays our S/M broadcasts to other nodes.** When our
   test node sent S3 broadcast, the persistent mesh node `0x751A5669`
   (running in background) RECEIVED the broadcast via the device's relay.
   The device changed nothing about itself, but forwarded the message
   to all registered nodes. This proves the mesh routing works, but the
   device does not apply received S/M.

4. **No `VOR_XXXXXXXX` SSID visible.** The device is in default state
   (SSID `VORTICE_HRW ` with trailing space). No unique mesh SSID has
   been configured. This means the device has not been put through the
   "Set unique SSID" programming sequence.

5. **No third-party Vortice HRW firmware/tools exist.** GitHub:
   0 repositories for "Vortice HRW". grep.app: 0 results for "VORTICE_HRW",
   "12443 vortice", or "VOR_ vortice". Vortice support sites do not host
   firmware, service tools, or installation software for HRW.

## Current State (2026-09-10 07:23)

- WiFi: connected via v2_pw_pad12 (PSK matches "12345678    " + "VORTICE_HRW ")
- TCP 5555: open
- Mesh node (background): NOT running (killed at 07:08)
- Dashboard (PID 23424): running on http://127.0.0.1:8080 as node 0x12345678
- Device subs: [{nodeId: 305419896} = 0x12345678] (persistent)
- msg_count: 823 (dashboard) — no app messages received in 5+ min
- Session 10 tests: 0 app messages received from device

## Capabilities Already Exhausted (cannot retry)

- 156-command enumeration A0-Z5
- 200+ grammar-class payloads
- Complete mesh handshake + S/M send
- Type 7 CONTROL with 18 payload variants
- Various nodeId patterns (random, trusted, device-impersonation)
- SINGLE (type 9) with various dest/from combinations
- Impersonation of device's own nodeId
- Different byte formats (raw, JSON, with/without \r, with/without \n)

— End —
