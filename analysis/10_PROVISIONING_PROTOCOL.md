# 10 — PROVISIONING PROTOCOL

Date: 2026-09-09 (session 6)

## VORTICE HRU provisioning (BRAVO/BRAVO-S devices)

Full reconstruction in 03_BRAVO_S_PROVISIONING_ANALYSIS.md. Summary:

- Transport: HTTP (cleartext) to device SoftAP gateway 10.123.45.1:80
- API: Texas Instruments SimpleLink provisioning API
- Endpoints: /hello, /api/1/wlan/profile_add, /api/1/wlan/confirm_req,
  /api/1/wlan/en_ap_scan, /api/1/netapp/set_urn, /mqtt_config
- Discovery: WiFi scan (SSID prefix "VORTICE") + mDNS (_vtx-iot._tcp.)
- Post-provisioning: device joins home WiFi, connects to AWS IoT

## HRW 12443 provisioning

The HRW has NO provisioning interface:
- SSID is factory-fixed (VORTICE_HRW, 12-byte padded)
- Password is factory-fixed (12345678, 12-byte padded, "non-modifiable"
  per manual)
- The only SSID change mechanism is the physical button programming
  sequence (VORTICE_HRW → VOR_XXXXXXXX)
- No HTTP, no mDNS, no TI SimpleLink, no ESP provisioning (verified:
  full port scan shows only TCP 5555)

## ESP_7B4D63 correlation

The transient ESP_7B4D63 SSID (same BSSID as VORTICE_HRW) is the ESP32
Arduino core DEFAULT softAP name (ESP_ + last 6 MAC hex digits), which
appears briefly during boot before the Vortice firmware configures its
own SSID. Evidence:

- The app's SoftAP filter is WIFI_SSID_VTX_PREFIX = 'VORTICE' — it
  would NEVER match ESP_7B4D63
- The app's provisioning API is TI SimpleLink — the HRW is ESP32
- No ESP provisioning strings (protocomm, esptouch, SmartConfig,
  captive portal) exist in either APK

Conclusion: ESP_7B4D63 is NOT a provisioning interface. It is the
ESP32 default softAP flash during boot. The current boot hypothesis
stands (see BOOT_PROVISIONING.md).
