# 01 — GROUND TRUTH RE-VERIFICATION

Date: 2026-09-10

## Target device

**Inferred ID:** Vortice VORT HRW 30 MONO EVO HCS WiFi, product code 12443
**Inferred from:**
- WiFi scan shows `VORTICE_HRW ` SSID (12-byte padded), BSSID `42:91:51:7b:4d:63`, signal 69%
- Manual `analysis/manual_remote_pages.txt` (cod. 5.671.084.784, 27/05/2026) describes 5 models in HRW MONO EVO family
- 100mm hole diameter matches "VORT HRW 30 MONO EVO" only
- 6-38 m³/h airflow matches S1-S5 spec (6/10/15/21/38)
- 5W power, 220-240V 50-60Hz, 100mm hole → VORT HRW 30 MONO EVO
- nodeId 0x517B4D63 = BSSID last 4 bytes (source-verified)

**NOT confirmed:** Serial number on physical label not inspected.

## Verified ground truth

| Fact | Evidence | Source |
|------|----------|--------|
| SoftAP SSID = "VORTICE_HRW " (12 bytes, trailing space) | WiFi scan + profile hex 564F52544943455F48525720 | `netsh wlan show networks` |
| BSSID = 42:91:51:7b:4d:63 | WiFi scan | `netsh wlan show networks mode=bssid` |
| NodeId = 0x517B4D63 = BSSID last 4 bytes (big-endian) | `tcp::encodeNodeId` source | painlessMesh v1.4.2 tcp.hpp L11-15 |
| Device IP = 10.77.99.1 | `apInit` source formula `10.(nodeId>>8).(nodeId&0xFF).1` = 10.77.99.1 | painlessMesh v1.4.2 arduino_wifi.hpp L233-240 |
| TCP port = 5555 | Library default | painlessMesh v1.4.2 arduino_wifi.hpp L39 |
| Default channel = 1 | Library default | painlessMesh v1.4.2 arduino_wifi.hpp L40 |
| Default password = "12345678" (non-modifiable) | Manual + library default | `analysis/manual_wifi_pages.txt` + source |
| Default maxconn = 4 (ESP8266) / 10 (ESP32) | Library default | painlessMesh v1.4.2 configuration.hpp L52-55 |
| Transport = JSON null-terminated | Library default | all captures (raw_frames.log) |
| Protocol = painlessMesh v1.4.2 | Source-verified | github.com/gmag11/painlessMesh v1.4.2 |
| Device runs ESP32 (not ESP8266) | nodeId from BSSID | `tcp::encodeNodeId` source |
| Max 4 mesh nodes connected | Observed in `telemetry/messages.log` subs array | sessions 1-4 |

## NOT verified / current unknowns

- Whether device WiFi password is still "12345678" (current PSK mismatch)
- Whether device is currently powered (last activity 2026-09-10 05:08:08)
- Current firmware version
- Current MASTER/SLAVE/EVEN/ODD configuration
- Current SSID (VORTICE_HRW or VOR_XXXXXXXX)
- Whether AUTO functions are enabled
- Current filter timer state
- Current humidity threshold setting

## Verifications pending physical action

- S/M command actually changes the fan (sending only proven receive-side)
- Timed Boost 30-minute expiry behaviour
- Light/RH/temperature sensor → mesh correlation
- Programming mode → mesh correlation

— End —
