# 17 — SECURITY ANALYSIS

**Date:** 2026-09-10
**Status:** Security review with focus on what is and is not accessible.

## Threat model

The Vortice 12443's mesh interface has the following security
properties:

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

**WiFi:** WPA2-PSK provides confidentiality on the air. All mesh
traffic is encrypted in transit.

**Mesh:** PainlessMesh does not add application-layer encryption.
Anyone with the WiFi password can sniff all mesh traffic.

### Integrity

**WiFi:** WPA2-PSK CCMP provides integrity (replay protection,
MIC).

**Mesh:** PainlessMesh does not add application-layer MAC or
signatures. An attacker could:
- Replay captured messages
- Forge messages with arbitrary `from` field
- Send malicious S/M commands (though they are ignored)

### Authorization

**Application layer:** NONE. The Vortice firmware does not check
the `from` field against any allow-list.

## Weaknesses (CONFIRMED)

| ID | Weakness | Severity | Notes |
|----|----------|----------|-------|
| W1 | Hardcoded WiFi password | LOW | Documented as "not changeable"; known to anyone who reads the manual |
| W2 | No mesh authentication | HIGH | Anyone with the WiFi password can join the mesh |
| W3 | No application authentication | MEDIUM | Anyone in the mesh can broadcast forged S/M |
| W4 | `from` field is not verified | MEDIUM | Impersonation possible (the device won't act on forged S/M, but the messages can confuse other nodes) |
| W5 | Duplicate nodeId causes disconnect (DoS) | MEDIUM | Any client can claim an existing nodeId and cause a real node to be disconnected |
| W6 | No rate limiting | LOW | A client could spam messages |
| W7 | Mesh visible to all WiFi clients | MEDIUM | All mesh traffic can be sniffed |
| W8 | No encryption of nodeId | n/a | nodeId is the device's MAC-derived identifier; not a secret |
| W9 | TCP 5555 open with no auth | MEDIUM | Anyone on the WiFi can connect |
| W10 | BSSID is locally-administered | n/a | Not a security issue per se, but makes the device identifiable |

## What's protected

- The WiFi password is 12 bytes (more entropy than the documented
  "12345678" suggests, but still brute-forceable in minutes given
  the firmware's known 12-byte padding behavior)
- WPA2-PSK provides on-air encryption
- The DHCP server assigns IPs in 10.77.99.0/24 (not directly reachable
  from outside the local WiFi)

## What's NOT protected

- Mesh membership (anyone on WiFi can join)
- Application layer commands (forged S/M accepted, but ignored)
- Sniffing (full visibility of all mesh traffic)
- DoS (duplicate nodeId, connection floods, message floods)

## Attack scenarios

### Scenario 1: Sniffing

An attacker with the WiFi password (e.g., a guest on the network)
can:
- Connect to 10.77.99.1:5555
- Receive all S/M broadcasts
- Learn the user's fan speed and mode preferences
- Detect when the device is in use

Severity: LOW (privacy leak, not financial/safety harm)

### Scenario 2: Forged S/M

An attacker can:
- Connect to the mesh
- Send S/M broadcasts with any `from` value
- Other mesh nodes (e.g., other physical HRW units) would receive
  and apply these as if they were real state changes
- The Vortice device itself ignores them, so the attacker's device
  is not affected

Severity: LOW (Vortice device ignores, but other nodes may not)

### Scenario 3: DoS via duplicate nodeId

An attacker can:
- Listen for a node's nodeId (e.g., the dashboard)
- Connect to 10.77.99.1:5555 with the same nodeId
- The device closes the real node's connection (duplicate rejection)
- The real node is now disconnected from the mesh
- The attacker can repeat to keep the real node disconnected

Severity: MEDIUM (disrupts HA integration)

### Scenario 4: Connection flood

ESP32 MAX_CONN is 10. An attacker can:
- Open 10 TCP connections to 10.77.99.1:5555
- All 10 connections accepted
- The device's resources are tied up
- New legitimate nodes cannot connect

Severity: MEDIUM (DoS)

### Scenario 5: Persistent state corruption

**Not possible** in current firmware because:
- The device does not accept state changes from mesh (S/M ignored)
- The device does not have any "write" command surface

## What Vortice did right

- Fixed SSID and password (predictable, no rogue AP)
- WPA2-PSK (standard, not WEP)
- The mesh itself is encrypted on air
- The firmware does not allow remote state corruption via mesh

## What Vortice did wrong

- No mesh authentication (any client can join)
- No application authentication (forged S/M accepted)
- The mesh is designed for trusted peer-to-peer; not for hostile
  environments

## Recommendations for HA

1. **Isolate the mesh network:** Run the Vortice mesh on a separate
   WiFi network (guest network) to prevent unauthorized clients from
   joining.
2. **Monitor for unexpected connections:** Track the number of
   connected nodes; alert if it exceeds expected.
3. **Don't expose the mesh to the internet:** The mesh is local
   by design. Never forward port 5555 to the internet.
4. **Use a software nodeId that doesn't impersonate other devices:**
   Avoid nodeId collisions.
5. **Log all mesh traffic:** Helps detect anomalies.

## Conclusion

**L0 (documented):** The mesh has no built-in authentication.
Anyone with the WiFi password can join.

**L2 (observed):** The device is permissive on join, restrictive
on application layer (ignores S/M inbound).

**L3 (verified):** The device's read-only app behavior limits
the attack surface significantly. Even if an attacker joins, they
cannot control the device.

**UNSUPPORTED:** No evidence of a "trust" or "allow-list" mechanism
in the Vortice firmware.

— End —
