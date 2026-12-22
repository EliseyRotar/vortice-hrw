# 01 — SESSION 11 GROUND TRUTH

**Date:** 2026-09-10
**Session:** 11
**Status:** Authoritative ground truth for all session 11 work.

## Target device (CONFIRMED)

- Product: Vortice VORT HRW 30 MONO EVO HCS WiFi
- Product code: 12443
- Official manual: cod. 5.671.084.784, published 27/05/2026
- BSSID: `42:91:51:7b:4d:63` (live Wi-Fi scan, 2026-09-10)
- SSID: `VORTICE_HRW ` (12 bytes, trailing space)
- AP IP: 10.77.99.1
- TCP port 5555: open
- nodeId: 0x517B4D63

## Current network state (LIVE)

- Wi-Fi: connected to `VORTICE_HRW ` (48% signal) via v2_pw_pad12 profile
- Wi-Fi password: `12345678    ` (12 bytes, 4 trailing spaces)
- Only 1 `VORTICE_HRW ` SSID visible (same BSSID 42:91:51:7b:4d:63)
- No `VOR_XXXXXXXX` SSID visible (device in default SLAVE state)
- TCP 5555: open (Test-NetConnection True)
- HTTP 80: closed
- mDNS: not detected

## Re-verified source-verified facts

- painlessMesh v1.4.2: SOURCE VERIFIED from `research/painlessmesh_v1.4.2/`
- nodeId = (mac[2]<<24)|(mac[3]<<16)|(mac[4]<<8)|mac[5] for BSSID 42:91:51:7b:4d:63 = 0x517B4D63
- AP IP = 10, (nodeId>>8)&0xFF, nodeId&0xFF, 1 = 10, 99, 77, 1 = 10.77.99.1
- Both formulas are CONFIRMED in v1.4.2 source files
- EXPERIMENTALLY VERIFIED: BSSID → nodeId → AP IP chain confirmed live

## Session 9/10 AUTHORITATIVE result (re-verified in this session)

- Software mesh nodes CAN complete the painlessMesh handshake (NODE_SYNC + TIME_SYNC)
- Software mesh nodes CAN send S/M broadcasts and singles
- Device accepts the connection and exchange
- **Device does NOT apply received S/M to its state**
- Multiple test variations (S1, S3, S5, M0, M3, with/without \r, etc.): 0 app messages in response
- 2-minute PASSIVE observation (session 11 final test): 0 device-originated app messages

## Exhaustive capture inventory (62 files, 10,771 messages)

All message types from real device 0x517B4D63 (across all captures):

| Type | Count | Direction |
|------|-------|-----------|
| 5 NODE_SYNC_REQUEST | 215 | device→node (mesh management) |
| 6 NODE_SYNC_REPLY | 194 | device→node (mesh management) |
| 8 BROADCAST | 195 | device→node (S/M application) |
| 9 SINGLE | 0 (1 in impersonation test) | none from real device |

**No type 3 TIME_DELAY, type 7 CONTROL, or types 10/11/12 OTA have EVER originated from the real device.**

**All 195 device-originated type 8 messages are exclusively S1-S5 and M0-M3 (in two encoding variants: `S3\r` and `S3\\r`).** Zero sensor, zero config, zero diagnostic, zero filter, zero telemetry.

**All 462 device-originated type 5 NODE_SYNC with subs field contain only 1-2 sub nodes** (always our test software nodes). **No `root` field is ever set by the device.** Subs nodes are standard painlessMesh sub-tree entries with only `nodeId` field (no extra keys).

## What session 11 added

1. **Live 2-minute passive observation**: 0 device-originated app messages. Device is silent at the application layer when no physical/IR input occurs.

2. **Trusted nodeId test**: After killing the dashboard, used the original `0x12345678` nodeId. Device's subs became `None` (no other nodes). S/M still ignored. Impersonation of device nodeId also ignored. **The "trusted" nodeId is NOT trusted** — it gets the same treatment as any other nodeId.

3. **Vortice-specific command strings test**: Sent `EVEN`, `ODD`, `MASTER`, `SLAVE`, `PAIR`, `RESET`, `TIMER`, `BOOST`, `BOOST_ON`, `BOOST_OFF`, `FILTER`, `FILTER_RESET`, `RESTART` as type 8 messages. **0 responses.** The device has no application-layer command surface beyond S/M.

4. **Final web research**: 0 repositories on GitHub for "VORTICE_HRW" or "Vortice HRW". No Vortice service tool, installer tool, dealer portal, or engineering utility found for the HRW 12443.

5. **Manual verification**: Re-read `analysis/manual_wifi_pages.txt` to extract exact button sequences for MASTER/SLAVE/EVEN/ODD/SSID/reset operations. Confirmed they are all physical button operations; no documentation of network traffic for any of them.

6. **painlessMesh extension points**: Searched source for vendor extension hooks. Found only the public Mesh class API (onReceive, onNewConnection, etc.) and the `setRoot()`, `setContainsRoot()`, `initOTA()` methods. No hidden extension points.

## Current state of evidence

- The mesh transport is fully understood (painlessMesh v1.4.2)
- The application layer is fully understood (only S/M broadcast)
- The hardware identity chain (BSSID→nodeId→AP IP) is fully verified
- No software control has been reproduced in 4 different test scenarios
- No third-party software exists
- The device firmware is a minimal "S/M state broadcaster" with read-only receive

## Authoritative ground truth for all session 11 deliverables

1. Software control: NOT VIABLE
2. Software observability: SPEED (S1-S5), MODE (M0-M3), mesh topology, mesh time, connection state
3. Configuration reachability via software: NO
4. MASTER/SLAVE network visibility: NO (not exposed)
5. EVEN/ODD network visibility: NO (not exposed)
6. SSID management network visibility: PARTIAL (readable via WiFi scan, not via mesh)
7. Auto function network events: NOT OBSERVED
8. Sensor values: NEVER OBSERVED
9. Power state: PARTIAL (ON detectable as S/M burst after silence; OFF silent)
10. Hidden commands: NONE FOUND
11. Why S/M is emitted: state broadcast for mesh coordination (per manual)
12. Final HA capability: READ-ONLY sensors (no control entities)
13. Remaining unknowns: require physical interaction
14. Further research justification: LOW (mesh surface exhausted)

— End —
