# 06 — APP NETWORK PROTOCOL

Date: 2026-09-09 (session 6)

## Transports used by VORTICE HRU

| Transport | Library | Destination | Purpose |
|-----------|---------|-------------|---------|
| HTTPS | AWS Amplify REST | *.execute-api.eu-west-1.amazonaws.com | cloud CRUD (systems/devices/rooms/scenarios) |
| WSS (MQTT) | AWS IoT SDK | aesw5zvmf4b6f-ats.iot.eu-west-1.amazonaws.com/mqtt | device telemetry + commands (cloud) |
| HTTP (cleartext) | cordova-plugin-advanced-http / fetch | http://10.123.45.1:80 (device SoftAP gateway) | TI SimpleLink provisioning |
| mDNS | cordova-plugin-zeroconf / NSBonjourServices | _vtx-iot._tcp. local. | device discovery on home network |
| WiFi scan | WifiWizard2 | — | SoftAP discovery (SSID prefix VORTICE) |
| GraphQL | AWS AppSync | appsync endpoint | realtime subscriptions |
| Push | AWS Pinpoint | — | notifications |

## Local device API (TI SimpleLink, SOURCE VERIFIED)

| Endpoint | Method | Params | Purpose |
|----------|--------|--------|---------|
| /hello | GET | — | device info: macAddress, serialNumber, modelType, modelVersion, firmwareVersion, maxSpeed, provJSON |
| /api/1/wlan/profile_add | POST | __SL_P_P.A=SSID, __SL_P_P.C=key, __SL_P_P.B=security, __SL_P_P.D=priority | send WiFi credentials |
| /api/1/wlan/confirm_req | POST | — | confirm profile |
| /api/1/wlan/en_ap_scan | POST | __SL_P_SC1, __SL_P_SC2 | AP scan |
| /api/1/netapp/set_urn | POST | __SL_P_S.B | set device name |
| /param_cfg_result.txt | GET | — | provisioning result |
| /param_device_name.txt | GET | — | device name |
| /mqtt_config | POST | systemId, deviceId, macAddress, topic, certificatePem, privateKey | AWS IoT credentials |

## Cloud API (AWS Amplify, SOURCE VERIFIED)

- POST /vortice/phone-pairing
- GET/POST/PATCH/DELETE /vortice/systems[/{system_id}]
- POST /vortice/systems/{system_id}/activate
- GET/PATCH /vortice/systems/{system_id}/activities[/{activity_id}]
- GET /vortice/systems/{system_id}/status
- GET/PATCH /vortice/systems/{system_id}/devices[/{device_ref}]
- GET /vortice/systems/{system_id}/devices/{device_ref}/status
- PATCH /vortice/systems/{system_id}/devices/{device_ref}/working
- PATCH /vortice/systems/{system_id}/devices/{device_ref}/reset-filters-alarm
- PATCH /vortice/systems/{system_id}/devices/{device_ref}/force-update/{mode}
- POST /vortice/scenarios, /activate-scenario, /generate-json, /reset-scenario
- GET /vortice/room_types, /rooms
- GET /vortice/remote-config
- TP services: breezometer, netatmo, google-home, ifttt

## Local vs Cloud

| Feature | Local | Cloud | Both |
|---------|-------|-------|------|
| Device discovery (SoftAP) | YES (WiFi scan) | — | — |
| Device discovery (provisioned) | YES (mDNS) | — | — |
| WiFi credential provisioning | YES (TI API) | — | — |
| Device registration | — | YES | — |
| Device control (speed/mode) | — | YES (MQTT via cloud) | — |
| Telemetry | — | YES (MQTT via cloud) | — |
| Filter reset | — | YES (cloud API) | — |
| Scenarios/geofence | — | YES | — |

The app is CLOUD-DEPENDENT for control and telemetry. Local access is
provisioning-only (TI SimpleLink HTTP on the device SoftAP).
