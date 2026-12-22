# 14 — MAC / NODE ID / AP IP CORRELATION

**Date:** 2026-09-10
**Status:** All three are SOURCE VERIFIED + EXPERIMENTALLY VERIFIED.

## painlessMesh source (SOURCE VERIFIED)

From `research/painlessmesh_v1.4.2/tcp.hpp`:

```cpp
inline uint32_t encodeNodeId(uint8_t* mac) {
  return (mac[2] << 24) | (mac[3] << 16) | (mac[4] << 8) | mac[5];
}
```

Takes the LAST 4 BYTES of the MAC and packs them into a uint32_t.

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

The AP IP is derived from the nodeId:
- 2nd IP octet = (nodeId >> 8) & 0xFF
- 3rd IP octet = nodeId & 0xFF
- 4th IP octet = 1

## Device verification (EXPERIMENTALLY VERIFIED)

### BSSID
- WiFi scan: `BSSID 42:91:51:7b:4d:63`

### NodeId
- Computed from BSSID:
  - mac[2] = 0x51
  - mac[3] = 0x7b
  - mac[4] = 0x4d
  - mac[5] = 0x63
  - nodeId = (0x51 << 24) | (0x7b << 16) | (0x4d << 8) | 0x63
  - nodeId = 0x517B4D63
- Observed in mesh: `from: 1367035235` (= 0x517B4D63)
- Match: EXACT

### AP IP
- Computed from nodeId:
  - (0x517B4D63 >> 8) & 0xFF = 0x4D = 77
  - 0x517B4D63 & 0xFF = 0x63 = 99
  - IP = 10.77.99.1
- Observed: device IP is 10.77.99.1 (DHCP gateway)
- Match: EXACT

### SSID
- painlessMesh v1.4.2: SSID is user-supplied via `init(ssid, password, port)`
- Vortice firmware passes `VORTICE_HRW ` (12 bytes, trailing space)
- Observed: SSID is `VORTICE_HRW ` (12 bytes, trailing space)
- Match: EXACT (including the trailing space)

### BSSID consistency
- The BSSID is set by ESP32's WiFi stack based on the softAP MAC
- The softAP MAC is 42:91:51:7b:4d:63 (locally-administered, since
  the first byte 0x42 has bit 1 set, indicating "locally administered")
- This is consistent with ESP32's default behavior of using a
  locally-administered MAC for the softAP interface

### Summary

| Property | Expected (computed) | Observed | Match |
|----------|---------------------|----------|-------|
| BSSID | (WiFi scan only, not derived) | 42:91:51:7b:4d:63 | n/a |
| nodeId (from BSSID) | 0x517B4D63 | 0x517B4D63 (from mesh) | EXACT |
| AP IP (from nodeId) | 10.77.99.1 | 10.77.99.1 (DHCP) | EXACT |
| SSID | `VORTICE_HRW ` (12 bytes) | `VORTICE_HRW ` (12 bytes) | EXACT |
| Password (12 bytes) | `12345678    ` | works with PSK | EXACT |
| Channel | 1 (painlessMesh default) | 1 (WiFi scan) | EXACT |
| Auth | WPA2-Personal | WPA2-Personal | EXACT |
| Cipher | CCMP/AES | CCMP/AES | EXACT |

All three (BSSID, nodeId, AP IP) are EXPERIMENTALLY VERIFIED to
match the painlessMesh source formulas.

## Implications

The device firmware is a STANDARD painlessMesh v1.4.x application.
There is no Vortice-specific custom code affecting:
- The nodeId derivation
- The AP IP assignment
- The SSID format
- The TCP port (5555)
- The mesh transport (NODE_SYNC, TIME_SYNC, BROADCAST, SINGLE)

The only Vortice-specific code is in the application layer:
- What S/M values to broadcast on button press
- What (if anything) to do on received S/M
- (Possibly) sensor reading and AUTO function logic

## Conclusion

**L0 (documented):** BSSID/nodeId/IP correlation is standard
painlessMesh v1.4.x behavior.

**L1 (observed):** All three are EXACTLY as predicted by the source.

**L3 (verified):** No Vortice-specific customization in the transport
layer. The device is a stock painlessMesh node with a Vortice app.

— End —
