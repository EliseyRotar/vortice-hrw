# 07 — APP VS HRW PROTOCOL COMPARISON

Date: 2026-09-09 (session 6)

## Does the app talk to VORTICE_HRW / 10.77.99.1 / TCP 5555 / painlessMesh?

| String/pattern | v2.1.13 | v3.0.9 | HRW device |
|----------------|---------|---------|------------|
| VORTICE_HRW | 0 | 0 | SSID |
| 10.77.99.1 | 0 | 0 | AP IP |
| 5555 | 0 | 0 (2 false positives: color codes) | TCP port |
| painlessMesh | 0 | 0 | firmware |
| nodeId / NodeSync | 0 | 0 | protocol |
| S1-S5 / M0-M3 as commands | 0 (only UI speed images) | 0 | app commands |
| 10.123.45.1 | 4 | 1 (hardwareApiBaseUrl) | NOT the HRW |

## Protocol comparison

| Aspect | HRW 12443 (verified) | VORTICE HRU app |
|--------|----------------------|-----------------|
| Silicon | ESP32 | TI SimpleLink (BRAVO) / unknown (HRU NETI) |
| Transport | TCP 5555, null-terminated JSON | HTTP (provisioning) + WSS MQTT (cloud) |
| Mesh | painlessMesh v1.4.x | none (cloud MQTT) |
| Discovery | fixed SSID VORTICE_HRW | WiFi scan prefix "VORTICE" + mDNS _vtx-iot._tcp |
| Provisioning | none | TI SimpleLink /api/1/wlan/* |
| Control | S<1-5>\r, M<0-3>\r broadcast | cloud API + MQTT |
| Telemetry | none | cloud MQTT (BRAVO/BRAVO-S/HRU-NETI only) |
| Auth | none (WPA2 only) | Cognito + AWS IoT certs |

## Classification

- Serialization: UNRELATED
- Node IDs: UNRELATED
- Type codes: UNRELATED
- JSON structure: UNRELATED
- TCP 5555: ABSENT from app
- Topology: UNRELATED (app has no mesh)
- Broadcast/single: UNRELATED
- App message as string: UNRELATED

## Verdict

The VORTICE HRU app has **zero protocol overlap** with the HRW 12443
painlessMesh stack. The app cannot communicate with the HRW device.
