# 15 — COMMAND INDEX

Date: 2026-09-09 (sessions 1-6)

## HRW 12443 mesh commands (EXPERIMENTALLY VERIFIED)

| Command | Transport | Meaning | Verified |
|---------|-----------|---------|----------|
| `S1\r` | type 8 broadcast / type 9 single | Speed 1 (Night, 6 m³/h) | fan reacts |
| `S2\r` | same | Speed 2 (Quiet, 10 m³/h) | fan reacts |
| `S3\r` | same | Speed 3 (Performance, 15-16 m³/h) | fan reacts |
| `S4\r` | same | Speed 4 (High Performance, 21 m³/h) | fan reacts |
| `S5\r` | same | Speed 5 (Boost, 38 m³/h) | fan reacts |
| `M0\r` | same | Mode 0 (RECUPERO / heat recovery) | LEDs react |
| `M1\r` | same | Mode 1 (IMMISSIONE / intake) | LEDs react |
| `M2\r` | same | Mode 2 (ESTRAZIONE / extraction) | LEDs react |
| `M3\r` | same | Mode 3 (VENTILAZIONE NATURALE) | LEDs react |

## painlessMesh transport messages (SOURCE VERIFIED)

| Type | Name | Direction |
|------|------|-----------|
| 3 | TIME_DELAY | both |
| 4 | TIME_SYNC (msg 0/1/2) | both |
| 5 | NODE_SYNC_REQUEST | both |
| 6 | NODE_SYNC_REPLY | both |
| 7 | CONTROL (deprecated) | none |
| 8 | BROADCAST (app string) | both |
| 9 | SINGLE (app string) | both |
| 10-12 | OTA (not implemented) | none |

## VORTICE HRU app commands (SOURCE VERIFIED, NOT for HRW)

| Endpoint | Method | Product |
|----------|--------|---------|
| /hello | GET | BRAVO (TI SimpleLink) |
| /api/1/wlan/profile_add | POST | BRAVO |
| /api/1/wlan/confirm_req | POST | BRAVO |
| /api/1/wlan/en_ap_scan | POST | BRAVO |
| /api/1/netapp/set_urn | POST | BRAVO |
| /mqtt_config | POST | BRAVO |
| /vortice/systems/{id}/devices/{ref}/status | GET/PATCH | cloud (all) |
| /vortice/systems/{id}/devices/{ref}/working | PATCH | cloud |
| /vortice/systems/{id}/devices/{ref}/reset-filters-alarm | PATCH | cloud |
| /vortice/systems/{id}/devices/{ref}/force-update/{mode} | PATCH | cloud |
| /vortice/phone-pairing | POST | cloud |

## IR remote → mesh mapping (EXPERIMENTALLY VERIFIED)

| Remote button | Mesh message |
|---------------|--------------|
| FAN SPEED | S<1-5>\r |
| HEAT RECOVERY | M0\r |
| AIR SUPPLY | M1\r |
| EXTRACTION | M2\r |
| NATURAL VENTILATION | M3\r |
| POWER / AUTO NIGHT / TIMED BOOST / AUTO COMFORT / HUMIDITY | none |
