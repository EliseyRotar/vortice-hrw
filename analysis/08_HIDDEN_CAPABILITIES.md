# 08 — HIDDEN CAPABILITIES

Date: 2026-09-09 (session 6)

## Capabilities found in VORTICE HRU code

| Capability | Product | Local/Cloud | Notes |
|-----------|---------|-------------|-------|
| setSpeed/setMode (updateStatus) | BRAVO/HRU-NETI/EVO | CLOUD (PATCH device status) | body {Speed, Mode} |
| resetFiltersAlarm | BRAVO/HRU | CLOUD (PATCH reset-filters-alarm) | sets filtersAlarm=false |
| force-update/{mode} | all | CLOUD | force device firmware/state update |
| phone-pairing | all | CLOUD | device registration |
| setDeviceName | BRAVO | LOCAL (TI /api/1/netapp/set_urn) | provisioning only |
| setMqttConfig | BRAVO | LOCAL (TI /mqtt_config) | AWS IoT cert injection |
| setNetworkProfile | BRAVO | LOCAL (TI /api/1/wlan/profile_add) | WiFi credentials |
| scenarios (activate/generate-json/reset) | system-level | CLOUD | automation |
| geofence | system-level | CLOUD | location automation |
| Netatmo/Breezometer/Google Home/IFTTT | system-level | CLOUD | third-party integrations |

## Hidden capabilities relevant to HRW 12443?

NONE. Every capability above is tied to:
- BRAVO/BRAVO-S devices (TI SimpleLink local API)
- centralized HRU NETI/EVO (cloud MQTT)
- system-level cloud features

The HRW 12443 has no cloud connection, no TI SimpleLink, no MQTT.
None of these capabilities can reach it.

## Filter reset (interesting but inapplicable)

The app's filter reset is a CLOUD API call (PATCH reset-filters-alarm)
that clears the cloud-side alarm flag. The HRW's filter timer is
local-only (LED D + remote LCD) with no cloud and no mesh exposure.
