# 17 — SECURITY FINAL

**Date:** 2026-09-10
**Status:** Final security analysis. Mesh has minimal attack surface due to read-only app.

## Threat model

The Vortice 12443's mesh interface security:

### Authentication

**WiFi:** WPA2-PSK with hardcoded password `12345678    ` (12 bytes).
Any client with this password can associate and obtain IP 10.77.99.x.

**Mesh:** NO authentication. Any node that connects to TCP 5555
is accepted as a mesh member. There is no shared secret, no
challenge-response, no per-node identity verification.

**Application layer:** NO authentication. Any registered mesh node
can send any application message. The Vortice firmware does not
verify the `from` field of incoming messages.

### Confidentiality

**WiFi:** WPA2-PSK provides on-air encryption.

**Mesh:** PainlessMesh does not add application-layer encryption.
Anyone with the WiFi password can sniff all mesh traffic.

### Integrity

**WiFi:** WPA2-PSK CCMP provides integrity.

**Mesh:** PainlessMesh does not add application-layer MAC.
An attacker could replay, forge, or modify messages.

### Authorization

**Application layer:** NONE. The Vortice firmware does not check
the `from` field against any allow-list.

## Weaknesses (CONFIRMED)

| ID | Weakness | Severity | Notes |
|----|----------|----------|-------|
| W1 | Hardcoded WiFi password | LOW | "not changeable" per manual |
| W2 | No mesh authentication | HIGH | Anyone with WiFi password can join |
| W3 | No application authentication | MEDIUM | Forged S/M accepted (but ignored by device) |
| W4 | `from` field not verified | MEDIUM | Impersonation possible |
| W5 | Duplicate nodeId causes disconnect (DoS) | MEDIUM | Attackable |
| W6 | No rate limiting | LOW | Spam possible |
| W7 | Mesh visible to all WiFi clients | MEDIUM | Full sniff |
| W8 | TCP 5555 open with no auth | MEDIUM | Anyone on WiFi can connect |
| W9 | BSSID is locally-administered | n/a | Identifier, not secret |
| W10 | MAX_CONN=10 DoS via connection flood | MEDIUM | 10 connections = no new legit ones |

## What's protected

- WiFi password is 12 bytes (more entropy than "12345678" suggests)
- WPA2-PSK provides on-air encryption
- DHCP server assigns IPs in 10.77.99.0/24 (local only)
- The firmware does not allow remote state corruption via mesh (read-only)

## What's NOT protected

- Mesh membership (anyone on WiFi can join)
- Application layer commands (forged S/M accepted, but ignored)
- Sniffing (full visibility of all mesh traffic)
- DoS (duplicate nodeId, connection floods, message floods)

## Attack scenarios

### Scenario 1: Sniffing
- Attacker on WiFi connects to 10.77.99.1:5555
- Receives all S/M broadcasts
- Learns user's fan speed/mode preferences
- Detects when device is in use
- Severity: LOW (privacy leak, not financial/safety)

### Scenario 2: Forged S/M
- Attacker connects to mesh
- Sends S/M with arbitrary `from` value
- Other mesh nodes receive and may apply
- The Vortice device ignores forged S/M
- Severity: LOW for device, but other nodes may not

### Scenario 3: DoS via duplicate nodeId
- Attacker claims an existing node's nodeId
- Device closes real node's connection
- Repeat to keep real node disconnected
- Severity: MEDIUM (disrupts HA integration)

### Scenario 4: Connection flood
- Attacker opens 10 TCP connections (MAX_CONN=10)
- Device's resources tied up
- Legitimate nodes can't connect
- Severity: MEDIUM (DoS)

### Scenario 5: Persistent state corruption
**Not possible** because device doesn't accept state changes from mesh.

## Session 11 specific tests

- **Impersonation of 0x517B4D63**: device closes connection (duplicate rejection)
- **Impersonation of 0x12345678 (trusted)**: device accepts but S/M still ignored
- **All forged S/M variants**: device ignores
- **All forged type 7 CONTROL variants**: device ignores
- **All forged Vortice-specific command strings**: device ignores

**The device's read-only app behavior is the strongest security feature.** Even an attacker who joins the mesh cannot control the device.

## Recommendations for HA deployment

1. **Isolate the mesh network:** Use a guest WiFi network for the Vortice
2. **Monitor connection state:** Alert if unexpected nodes join
3. **Don't expose port 5555 to internet:** It's local by design
4. **Use unique nodeId:** Avoid collision with other software nodes
5. **Log all mesh traffic:** Helps detect anomalies
6. **Don't rely on HA control:** It's fundamentally read-only

## Conclusion

**L0 (documented):** The mesh has no built-in authentication.

**L2 (observed):** Device is permissive on join, restrictive on application layer.

**L3 (verified):** Device's read-only app behavior limits attack surface.

The Vortice 12443's mesh is designed for trusted peer-to-peer coordination, not for hostile environments. The lack of application-layer control is actually a security feature in this context — the device cannot be subverted via the mesh.

— End —
