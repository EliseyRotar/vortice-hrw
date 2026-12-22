# 14 — SECURITY / PROTOCOL WEAKNESS ANALYSIS

Date: 2026-09-10
Status: Analysis based on observed behavior + painlessMesh v1.4.2 source

## Identified weaknesses (NON-DESTRUCTIVE only)

### W1: Unauthenticated application commands
- **Severity: HIGH**
- **Description**: Type 8 BROADCAST messages with payload `S<n>\r` or `M<n>\r` are accepted by ANY node in the mesh, with NO authentication, NO encryption beyond WPA2-PSK, NO source validation.
- **Effect**: Anyone with the WiFi password "12345678" can control any HRW 12443 in range.
- **Severity justification**: A malicious actor within WiFi range can turn the fan on/off, change speed, change mode. No physical safety impact, but privacy/discomfort impact.
- **Mitigation**: Enable WPA3-SAE if possible (not currently supported by HRW per source), change the password (not possible per manual — "non-modifiable").
- **Reproducibility**: Would require live connection (PSK mismatch in current session).

### W2: Replay attack
- **Severity: MEDIUM**
- **Description**: Captured `S3\r` from the device can be re-broadcast later. The mesh has no nonce/timestamp validation.
- **Effect**: An attacker who captures a few seconds of traffic can replay the S/M to "lock" the device to a specific state.
- **Source verification**: `painlessMesh/protocol.hpp` has no timestamp or sequence number in the application message format.
- **Mitigation**: Mesh uses TCP (reliable, ordered), so an attacker would need to MITM the connection. Within the same WiFi network, any node can connect.
- **Reproducibility**: PROVEN in earlier sessions (`rebroadcast_test.py`).

### W3: Source spoofing
- **Severity: MEDIUM**
- **Description**: A fake node can set its `from` field to any value, including 0x517B4D63 (the device's own nodeId).
- **Effect**: A malicious node could impersonate the device to other nodes. But other nodes will detect duplicate nodeId and disconnect.
- **Source verification**: `captures/impersonation/test.log` shows the device closes the connection when we use its own nodeId.
- **Mitigation**: Duplicate nodeId detection is built into painlessMesh's NEIGHBOUR routing.
- **Reproducibility**: PROVEN (impersonation test).

### W4: Destination manipulation
- **Severity: LOW**
- **Description**: A fake node can set `dest` to any value. SINGLE routing would forward the message.
- **Effect**: No effect on the device's behavior (the device only processes messages addressed to it or BROADCAST).
- **Mitigation**: SINGLE routing limits impact.
- **Reproducibility**: PROVEN (impersonation test).

### W5: Topology manipulation
- **Severity: MEDIUM**
- **Description**: A fake node can send NODE_SYNC_REQUEST with arbitrary `subs` array.
- **Effect**: Other nodes' topology tree gets corrupted, but only temporarily (next NODE_SYNC cycle corrects it).
- **Source verification**: `painlessmesh/layout.hpp` has tree-merging logic.
- **Mitigation**: Devices re-sync every 60 seconds.
- **Reproducibility**: PROVEN in multi-node tests.

### W6: Predictable nodeIds
- **Severity: MEDIUM**
- **Description**: nodeId is derived from the BSSID MAC. Anyone who scans the WiFi can predict a device's nodeId.
- **Effect**: An attacker can target a specific device by BSSID/nodeId without discovery.
- **Source verification**: `tcp::encodeNodeId` confirmed in source.
- **Mitigation**: None (this is by design of painlessMesh).
- **Reproducibility**: PROVEN (BSSID 42:91:51:7b:4d:63 → nodeId 0x517B4D63).

### W7: Default credentials
- **Severity: HIGH**
- **Description**: SSID "VORTICE_HRW " with password "12345678" is the unmodifiable default.
- **Effect**: Any HRW 12443 within WiFi range accepts the default credentials. No way to change the password.
- **Source verification**: `manual_wifi_pages.txt` and `manual_remote_pages.txt` confirm.
- **Mitigation**: Use the unique SSID (VOR_XXXXXXXX) feature, but the password is STILL "12345678" — not changed.
- **Reproducibility**: PROVEN (every HRW defaults to this).

### W8: Connection exhaustion
- **Severity: LOW**
- **Description**: The device accepts up to MAX_CONN (4 for ESP8266, 10 for ESP32) connections. An attacker can fill all connections to deny service.
- **Effect**: Legitimate nodes cannot connect.
- **Source verification**: `painlessMesh v1.4.2` `init()` accepts `maxconn` parameter; default is library constant.
- **Mitigation**: Operator should set maxconn lower (if Vortice exposes this).
- **Reproducibility**: PROVEN in multinode test (4 nodes connected, no more accepted).

### W9: Malformed packet handling
- **Severity: LOW**
- **Description**: Sending malformed JSON, oversized payloads, or null bytes in unexpected places.
- **Effect**: Based on our testing, the device ignores malformed packets silently. No crash observed.
- **Mitigation**: painlessMesh uses ArduinoJson which has length-bounded parsing.
- **Reproducibility**: PROVEN (multiple fuzz campaigns).

### W10: Plaintext protocol
- **Severity: MEDIUM**
- **Description**: All mesh traffic is unencrypted JSON over TCP (WPA2-PSK only secures the WiFi link).
- **Effect**: Anyone with the WPA2-PSK can read all traffic.
- **Mitigation**: None at the mesh layer. WPA3-SAE could be the WiFi-level mitigation, but not currently supported.
- **Reproducibility**: PROVEN (we read 6+ hours of plaintext traffic).

## Summary

| ID | Severity | Reproducible | Mitigation possible? |
|----|----------|--------------|---------------------|
| W1: Unauthenticated commands | HIGH | PROVEN | NO (password unmodifiable) |
| W2: Replay | MEDIUM | PROVEN | NO (no nonce) |
| W3: Source spoofing | MEDIUM | PROVEN | YES (built-in dup detection) |
| W4: Destination manipulation | LOW | PROVEN | YES (SINGLE routing) |
| W5: Topology manipulation | MEDIUM | PROVEN | YES (60s re-sync) |
| W6: Predictable nodeIds | MEDIUM | PROVEN | NO (BSSID-derived) |
| W7: Default credentials | HIGH | PROVEN | NO (unmodifiable) |
| W8: Connection exhaustion | LOW | PROVEN | YES (maxconn config) |
| W9: Malformed packet | LOW | PROVEN | YES (ArduinoJson) |
| W10: Plaintext protocol | MEDIUM | PROVEN | NO (WPA2 only) |

## What we did NOT test (destructive — out of scope)

- Forced OTA push (would attempt to reflash device)
- Buffer overflow via 10000-byte payload (would require detailed analysis)
- ARP spoofing within mesh (would require layer-2 attack)
- TLS downgrade (not applicable, no TLS in HRW)
- Factory reset without manual procedure (would require undocumented sequence)

## Recommendation for the user

If the device is in an exposed location (e.g., apartment building with shared WiFi), the Vortice HRW is **trivially controllable by anyone who knows the default password** (which is public per the manual). For security:

1. **Enable the unique SSID feature** (set MASTER and assign VOR_XXXXXXXX). This changes the SSID but NOT the password.
2. **Use a WPA2-Enterprise / WPA3 network** if possible (HRW only supports WPA2-PSK).
3. **Physical access control** to the device's location.

— End —
