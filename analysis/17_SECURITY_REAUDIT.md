# 17 — SECURITY REAUDIT

**Date:** 2026-09-10
**Status:** Final security review. Read-only app behavior is a feature, not a bug.

## Threat model (UNCHANGED from prior sessions)

### Authentication

| Layer | Mechanism | Notes |
|-------|-----------|-------|
| WiFi | WPA2-PSK | Password `12345678    ` (12 bytes) |
| Mesh | NONE | No per-node authentication |
| Application | NONE | No command authentication |

### Confidentiality
- WiFi: WPA2-PSK on-air encryption
- Mesh: PainlessMesh plaintext
- Application: Plaintext

### Integrity
- WiFi: WPA2-PSK CCMP MIC
- Mesh: PainlessMesh has no app-layer MAC
- Application: No signatures

### Authorization
- Application: NONE
- The Vortice firmware does not check `from` field

## Weaknesses (CONFIRMED, UNCHANGED)

| ID | Weakness | Severity | Confirmed |
|----|----------|----------|-----------|
| W1 | Hardcoded WiFi password | LOW | yes |
| W2 | No mesh authentication | HIGH | yes |
| W3 | No app authentication | MEDIUM | yes |
| W4 | `from` not verified | MEDIUM | yes |
| W5 | Duplicate nodeId DoS | MEDIUM | yes |
| W6 | No rate limiting | LOW | yes |
| W7 | Mesh visible to WiFi clients | MEDIUM | yes |
| W8 | TCP 5555 open no auth | MEDIUM | yes |
| W9 | BSSID locally-administered | n/a | yes |
| W10 | MAX_CONN=10 DoS | MEDIUM | yes |

## NEW: Session 12 security findings

### New finding: S/M is a public broadcast, no encryption at app layer
- Anyone on the WiFi can see all S/M
- Anyone on the WiFi can send S/M
- S/M has no authentication
- Confirmed by 195 device-originated S/M and 13+ adversarial test commands

### New finding: Impersonation of device causes disconnect (DoS)
- 0x517B4D63 impersonation → CONNECTION CLOSED
- This is duplicate-nodeId rejection
- An attacker can claim the device's nodeId to cause a DoS
- BUT: the device does NOT then accept S/M from that connection
- The attack vector: claim a known nodeId, force a real node to reconnect
- Severity: MEDIUM (DoS only, not data corruption)

### New finding: Trusted nodeId has no special privilege
- 0x12345678 in subs[] for 2+ days
- 0x12345750 (dashboard) active
- Both treated identically to fresh nodeIds
- S/M from "trusted" nodeIds = same result as fresh nodeIds
- **Trust is NOT based on nodeId persistence**

## Attack scenarios (revisited)

### Scenario 1: Sniffing (LOW)
- Connect to WiFi (password is documented/default)
- TCP to 10.77.99.1:5555
- Receive all S/M (195 device-originated)
- **Impact: Privacy leak only** (no financial/safety harm)

### Scenario 2: Forged S/M (LOW for device, MEDIUM for other nodes)
- Connect to mesh
- Send S/M with arbitrary `from`
- **Device ignores forged S/M** (confirmed)
- **Other nodes** would receive and possibly apply
- This is the most concerning attack vector
- Severity: depends on what other nodes do

### Scenario 3: DoS via duplicate nodeId (MEDIUM)
- Attacker connects and claims an existing nodeId
- Real node's connection is closed
- Repeat to keep real node disconnected
- **Impact: disrupts HA integration**
- Mitigation: Vortice could add nodeId+password requirement, but doesn't

### Scenario 4: Connection flood DoS (MEDIUM)
- Open 10 TCP connections (MAX_CONN=10)
- New legitimate nodes can't connect
- **Impact: DoS only**

### Scenario 5: State corruption (NOT POSSIBLE)
- Cannot force S/M to be applied
- Cannot change persistent state via mesh
- Cannot read sensors
- Cannot update firmware
- **Impact: NONE**

### Scenario 6: Persistent state read (NONE)
- No sensor data exposed
- No configuration exposed
- Only current S/M and mesh topology
- **Impact: MINIMAL privacy leak**

## What Vortice did right

1. **Fixed SSID and password** - predictable, no rogue AP issue
2. **WPA2-PSK** - standard, not WEP
3. **painlessMesh no encryption** - intentional, designed for trusted local
4. **Read-only app** - even with full mesh access, can't change anything

## What Vortice did wrong

1. **No mesh authentication** - anyone on WiFi can join
2. **No app authentication** - forged S/M accepted (but ignored)
3. **No rate limiting** - spam possible
4. **painlessMesh not designed for hostile networks** - assumes trusted peers

## Security in the read-only context

The most important security finding: **The Vortice firmware's app behavior is read-only, so even an attacker who joins the mesh cannot control the device.**

This is actually a STRONG security property:
- The attacker can READ the S/M (privacy)
- The attacker can FAKE S/M (but it's ignored)
- The attacker CANNOT cause physical state changes
- The attacker CANNOT extract sensor data
- The attacker CANNOT read firmware version
- The attacker CANNOT change persistent state

If the device's app were "read-write" (as I initially hypothesized in session 4-5), the attack surface would be much larger.

## Recommendations for HA deployment

1. **Isolate the mesh network:** Use a guest WiFi for the Vortice
2. **Monitor connection state:** Alert on unexpected nodes
3. **Don't expose port 5555 to the internet:** It's local by design
4. **Use unique nodeId:** Avoid collision with other software nodes
5. **Log all mesh traffic:** Helps detect anomalies
6. **Use HA sensors, not HA controls:** Accept the read-only surface

## Attack surface comparison

| Surface | Severity | Notes |
|---------|----------|-------|
| WiFi password brute force | LOW | 12-byte padded, but known default |
| Mesh join (no auth) | MEDIUM | Anyone on WiFi can join |
| Sniff S/M | LOW | Privacy only |
| Forge S/M | LOW for device | Device ignores; MEDIUM for other HRW |
| DoS via duplicate nodeId | MEDIUM | Disrupts real connections |
| DoS via connection flood | MEDIUM | 10 connections |
| State corruption | NOT POSSIBLE | App is read-only |
| Sensor data extraction | NOT POSSIBLE | Not exposed |
| Firmware extraction | NOT POSSIBLE | Not exposed |
| Configuration modification | NOT POSSIBLE | Not exposed |

## Conclusion

**L0 (documented):** Mesh has no built-in authentication.

**L2 (observed):** Device is permissive on join, restrictive on application.

**L3 (verified):** Read-only app behavior limits attack surface significantly.

The Vortice 12443's mesh security is "DESIGNED FOR TRUSTED LOCAL NETWORKS" - not for hostile environments. But because the app layer is read-only, the actual attack surface is limited.

**The strongest security feature is the read-only app behavior.**
