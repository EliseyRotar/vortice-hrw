# 02 — VORTICE HRU STATIC ANALYSIS

Date: 2026-09-09 (session 6)
Artifacts: v2.1.13 (Cordova) + v3.0.9 (React Native), both com.vortice.hru

## Architecture evolution

| Aspect | v2.1.13 (2024) | v3.0.9 (2026) |
|--------|----------------|---------------|
| Framework | Ionic/Angular + Cordova | Expo SDK 55 / React Native |
| JS bundle | assets/www/build/main.js (1.4MB) | assets/index.android.bundle (7.7MB) |
| DEX | 1 (3.2MB) | 2 (6.8MB + 1.9MB) |
| Cloud | AWS Mobile Hub (VorticePro) | AWS Amplify (VorticeProPROD) |
| MQTT | AWS IoT wss (aesw5zvmf4b6f) | same endpoint |
| Local device API | TI SimpleLink HTTP (10.123.45.1:80) | same (hardwareApiBaseUrl) |
| mDNS | _vtx-iot._tcp. (Bonjour) | _vtx-iot._tcp. (NSBonjourServices) |

## Product model (SOURCE VERIFIED, v2.1.13 models/device.js)

```js
var DeviceModelTypeEnum;
DeviceModelTypeEnum["Mono"] = "M";      // BRAVO mono
DeviceModelTypeEnum["Quadro"] = "Q";    // BRAVO quadro
DeviceModelTypeEnum["HRU"] = "H";       // centralized HRU (VORT HR 300 NETI / FLAT EVO)
DeviceModelTypeEnum["Sensore"] = "S";   // BRAVO-S sensor

var ModelVersion;
ModelVersion["EVO"] = "EVO";            // VORT HR ... FLAT EVO
ModelVersion["NETI"] = "NETI";          // VORT HR 300 NETI
```

Device type IDs used in device naming: M / Q / H / S + MAC last 4 digits.

## HRW / 12443 identification

Searched both APKs (JS bundles + DEX + resources) for:
12443, 12442, 12444, 12436, 12437, 12441, 12431, 12432, 12434, 12435,
HRW, HRW30, "HRW 30", MONO EVO, HCS, HRW_MONO, VORTICE_HRW

Result: **ZERO matches in both APKs.**

The "Mono" model type in the app is the BRAVO MONO (a different product
line: BRAVO smart ventilation with VOC sensor), NOT the HRW MONO EVO.

The "HRU" model type is the CENTRALIZED HRU line (VORT HR 300 NETI,
VORT HR FLAT EVO) — a different product family from the decentralized
HRW MONO EVO.

## Classification

12443 is: **D) ABSENT** from the official VORTICE HRU app.

## Device detail fields (v2.1.13, cloud device status)

detail.Speed, detail.Mode, detail.aqi, detail.co2, detail.pm10,
detail.pm25, detail.temp, detail.voc, detail.hcs (4-digit humidity),
detail.alertBYPASS, detail.alertNOFROST, filtersAlarm

These come from the CLOUD API (GET /vortice/systems/{id}/devices/{ref}/status),
not from a local device protocol. They apply to BRAVO/BRAVO-S/HRU-NETI
devices that connect to AWS IoT.

## Cloud API surface (v3.0.9 app.config)

- prod-vortice-pro-device: phone-pairing, devices CRUD, status, working,
  reset-filters-alarm
- prod-vortice-pro-system: systems CRUD, activate, activities, users,
  remote-config, force-update/{mode}
- prod-vortice-pro-scenario: scenarios, activate-scenario, generate-json
- prod-vortice-pro-tp-services: breezometer, netatmo, google-home, ifttt
- prod-vortice-pro-room: room_types, rooms
- prod-vortice-pro-message: messages

## Conclusion

The VORTICE HRU app is a cloud-first (AWS IoT + Amplify) controller for
BRAVO, BRAVO-S, and centralized HRU (NETI/EVO) products. It contains
NO code, string, or identifier for the HRW MONO EVO family or 12443.
