# 17 — EVIDENCE MAP

> **[CORRECTED 2026-09-30]** Claims in this document labeled "EXPERIMENTALLY VERIFIED" for mesh **control** (S/M → physical reaction) are superseded by `analysis/26_SM_CONTROL_CONTRADICTION.md`: the 05/09 evidence is anecdotal/confounded (no device echo anywhere in any capture; the dashboard "end-to-end" corroboration was a self-capture from=0x12345750). Mesh TX read-only stands as **STRONGLY SUPPORTED**, not verified; the 5-minute blinded S1→S5 pattern test remains open (HUMAN ACTION REQUIRED). Sessions 9–12 "correct wire format" premise is inverted: device sends `S<n>`+CR = wire `5c 72` (one backslash + r = JSON escape for CR), not `5c 5c 72`; both variants still drew 0 responses.

Date: 2026-09-09 (session 6)

| # | Claim | Source | File/class/method | Evidence | Confidence | Exp. verified | Applies to 12443 |
|---|-------|--------|-------------------|----------|------------|---------------|------------------|
| 1 | VORTICE HRU v3.0.9 is React Native | app.config | assets/app.config | sdkVersion 55.0.0, expo-router | SOURCE VERIFIED | — | NO |
| 2 | VORTICE HRU v2.1.13 is Cordova/Ionic | build-data.properties | assets/www/ | cordova.js, Ionic | SOURCE VERIFIED | — | NO |
| 3 | App uses AWS IoT MQTT | app.config + main.js | awsMqttConfig, MQTTHelper.connect | wss://aesw5zvmf4b6f-ats.iot.eu-west-1.amazonaws.com/mqtt | SOURCE VERIFIED | — | NO |
| 4 | App local API is TI SimpleLink | main.js | Constants.VORTICE_API | /api/1/wlan/profile_add, __SL_P_P.* | SOURCE VERIFIED | — | NO |
| 5 | App device SoftAP gateway is 10.123.45.1:80 | main.js + app.config | ProvisioningFormPage, hardwareApiBaseUrl | gatewayIpAddress="10.123.45.1", port 80 | SOURCE VERIFIED | — | NO |
| 6 | App discovers via SSID prefix VORTICE | main.js | HotspotHelper.scanVorticeWifi | WIFI_SSID_VTX_PREFIX='VORTICE' | SOURCE VERIFIED | — | NO |
| 7 | App discovers via mDNS _vtx-iot._tcp | main.js + app.config | BonjourHelper, NSBonjourServices | BONJOUR_VTX_SERVICE_TYPE | SOURCE VERIFIED | — | NO |
| 8 | App model types: M/Q/H/S | main.js | models/device.js | DeviceModelTypeEnum | SOURCE VERIFIED | — | NO |
| 9 | "Mono" in app = BRAVO MONO, not HRW | main.js | ContentHelper, DeviceDetailPage | mono.png assets, isDeviceTypeMono | SOURCE VERIFIED | — | NO |
| 10 | "HRU" in app = centralized NETI/EVO | main.js | DeviceDetailPage | isDeviceTypeHRU + ModelVersion.NETI/EVO | SOURCE VERIFIED | — | NO |
| 11 | No HRW/12443 identifiers in app | both APKs | all layers | zero matches for 12443/HRW/VORTICE_HRW/5555 | SOURCE VERIFIED | — | NO |
| 12 | App telemetry is cloud-only | main.js | Devices.fetchStatus | GET device status via Amplify | SOURCE VERIFIED | — | NO |
| 13 | App filter reset is cloud API | main.js | Devices.resetFiltersAlarm | PATCH reset-filters-alarm | SOURCE VERIFIED | — | NO |
| 14 | App force-update is cloud API | app.config | prod-vortice-pro-system paths | force-update/{mode} | SOURCE VERIFIED | — | NO |
| 15 | VorticeNET has no artifact | web research | — | Play 404, no mirrors, no Wayback | OBSERVED | — | NO |
| 16 | HRW uses ESP32 + painlessMesh | sessions 1-5 | captures + painlessMesh source | apInit IP, nodeId, type codes | SOURCE VERIFIED | YES | YES |
| 17 | HRW control = S1-S5/M0-M3 | sessions 2-3 | captures/telemetry | device broadcasts + fan/LED reaction | EXPERIMENTALLY VERIFIED | YES | YES |
| 18 | HRW has no HTTP/mDNS/provisioning | sessions 1-5 | port scans, captures | only TCP 5555 open | EXPERIMENTALLY VERIFIED | YES | YES |
| 19 | ESP_7B4D63 = ESP32 default softAP | session 5 | BOOT_PROVISIONING.md | ESP_ + MAC suffix pattern | INFERRED | NO | YES |
| 20 | App cannot communicate with HRW | this session | 07_APP_VS_HRW_PROTOCOL_COMPARISON.md | zero protocol overlap | SOURCE VERIFIED | — | YES |
