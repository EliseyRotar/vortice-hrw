# 13 — MAC / NODE ID / AP IP ANALYSIS

**Date:** 2026-09-10
**Status:** SOURCE VERIFIED + EXPERIMENTALLY VERIFIED.

## The three identifier chain (SOURCE VERIFIED)

### 1. BSSID → nodeId

From `research/painlessmesh_v1.4.2/tcp.hpp`:

```cpp
inline uint32_t encodeNodeId(uint8_t* mac) {
  return (mac[2] << 24) | (mac[3] << 16) | (mac[4] << 8) | mac[5];
}
```

Takes the last 4 bytes of the MAC and packs them into a uint32_t.

### 2. nodeId → AP IP

From `research/painlessmesh_v1.4.2/arduino_wifi.hpp`:

```cpp
void apInit(uint32_t nodeId) {
  _apIp = IPAddress(10, (nodeId & 0xFF00) >> 8, (nodeId & 0xFF), 1);
  IPAddress netmask(255, 255, 255, 0);
  WiFi.softAPConfig(_apIp, _apIp, netmask);
  WiFi.softAP(_meshSSID.c_str(), _meshPassword.c_str(), _meshChannel,
              _meshHidden, _meshMaxConn);
}
```

The AP IP:
- 2nd octet = (nodeId >> 8) & 0xFF
- 3rd octet = nodeId & 0xFF
- 4th octet = 1

## Device verification (EXPERIMENTALLY VERIFIED)

### BSSID
- Wi-Fi scan (live): `42:91:51:7b:4d:63` (signal 48% as of 2026-09-10)

### nodeId (computed from BSSID)
- mac[0] = 0x42
- mac[1] = 0x91
- mac[2] = 0x51
- mac[3] = 0x7b
- mac[4] = 0x4d
- mac[5] = 0x63

nodeId = (0x51 << 24) | (0x7b << 16) | (0x4d << 8) | 0x63
       = 0x517B4D63

### Observed nodeId in mesh
- Device's `from` field: 1367035235 = 0x517B4D63 ✓
- Device's `nodeId` field: 1367035235 = 0x517B4D63 ✓
- Match: EXACT

### AP IP (computed from nodeId)
- (0x517B4D63 >> 8) & 0xFF = 0x4D = 77
- 0x517B4D63 & 0xFF = 0x63 = 99
- IP = 10.77.99.1

### Observed AP IP
- DHCP gateway: 10.77.99.1 ✓
- DHCP server: 10.77.99.1 ✓
- Match: EXACT

### SSID verification
- painlessMesh v1.4.2: SSID is user-supplied via `init(ssid, password, port)`
- Vortice firmware passes `VORTICE_HRW ` (12 bytes, trailing space)
- Observed: SSID is `VORTICE_HRW ` (12 bytes, trailing space)
- Match: EXACT (including the trailing space)

### Password verification
- PSK = PBKDF2-SHA1("12345678    ", "VORTICE_HRW ", 4096)
       = 0167e3dda09bb56e525bfb83fbf44808462a0a22eba653d371d017794a42fa84
- Observed: this PSK works for connection (v2_pw_pad12 profile)
- Match: EXACT (12-byte padded password)

### Channel
- painlessMesh default: channel 1
- Observed: channel 1 (Wi-Fi scan)
- Match: EXACT

### Authentication
- Observed: WPA2-Personal/CCMP
- painlessMesh: standard WiFi (no special config)
- Match: STANDARD

## BSSID analysis

The BSSID 42:91:51:7b:4d:63:
- First byte 0x42: bit 1 set (0x02) = "locally administered" address
- The locally-administered bit means the MAC is NOT a factory OUI MAC
- This is consistent with ESP32's default behavior of using a locally-administered MAC for the softAP interface
- ESP32 generates the MAC from a fixed internal seed + AP interface offset

## Summary table

| Property | Expected (computed) | Observed | Match |
|----------|---------------------|----------|-------|
| BSSID | (WiFi scan only) | 42:91:51:7b:4d:63 | n/a |
| nodeId (from BSSID) | 0x517B4D63 | 0x517B4D63 (mesh) | EXACT |
| AP IP (from nodeId) | 10.77.99.1 | 10.77.99.1 (DHCP) | EXACT |
| SSID | `VORTICE_HRW ` (12 bytes) | `VORTICE_HRW ` (12 bytes) | EXACT |
| Password (12 bytes) | `12345678    ` | works with PSK | EXACT |
| Channel | 1 (painlessMesh default) | 1 (WiFi scan) | EXACT |
| Auth | WPA2-Personal | WPA2-Personal | EXACT |
| Cipher | CCMP/AES | CCMP/AES | EXACT |

All seven properties match exactly. The chain BSSID → nodeId → AP IP is **fully verified**.

## Implications

1. The device firmware is a **STANDARD painlessMesh v1.4.x application** — no Vortice-specific code affects:
   - The nodeId derivation
   - The AP IP assignment
   - The SSID format
   - The TCP port (5555)
   - The mesh transport (NODE_SYNC, TIME_SYNC, BROADCAST, SINGLE)

2. The Vortice-specific code is in the **application layer**:
   - What S/M values to broadcast on button press
   - What (if anything) to do on received S/M
   - Sensor reading and AUTO function logic

3. The locally-administered BSSID (42:91:51:7b:4d:63) is consistent with ESP32's default behavior. The MAC is **deterministic** — based on the chip's internal seed + AP interface. Same chip will always have same MAC. Same BSSID → same nodeId → same AP IP.

## Conclusion

**L0 (documented):** painlessMesh v1.4.x defines the BSSID/nodeId/IP formulas.

**L1 (observed):** All three match exactly for the real device.

**L3 (verified):** No Vortice-specific customization in the transport layer. The device is a stock painlessMesh node with a Vortice app.

This is the strongest evidence that:
- We are talking to a Vortice HRW 12443 (not a clone or different product)
- The mesh protocol is the standard one
- Any anomalies in app behavior are due to Vortice firmware, not the transport

— End —
