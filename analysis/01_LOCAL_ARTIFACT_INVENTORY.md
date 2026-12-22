# 01 — LOCAL ARTIFACT INVENTORY

Date: 2026-09-09 (session 6)

## Artifacts found in <PROJECT_DIR>

| File | Type | Size | SHA256 | Package | Version | Likely app | Confidence |
|------|------|------|--------|---------|---------|------------|------------|
| VORTICE HRU.apk | APK (ZIP) | 22,726,679 | 66881279B58A94D252579119D33C5F3D2B93D06F12A8ADB4F97FC21D5C148DB0 | com.vortice.hru | 3.0.9 | VORTICE HRU (React Native rewrite) | VERY HIGH |
| BRA.VO.apk | APK (ZIP) | 13,439,649 | 5D7BD994D3027562C4FA8257C6373F6F33A8327DBA3580EADA67F29BAF3D7673 | com.vortice.bravo | 21.0.0 | VORTICE BRA.VO (Ionic/Cordova) | VERY HIGH |
| research/vortice_hru2.apk | APK (ZIP) | 13,628,121 | 595900E96A4321802B44A92E899234F89D799899CAD578609A5372CD3462FFB1 | com.vortice.hru | 2.1.13 | VORTICE HRU (Cordova/Ionic) | VERY HIGH |
| research/vortice_hru.apk | HTML page (not APK) | 142,330 | 77B79522C9696D82EDDB2C26713A11C251E1D17E51C4E711F61DAA77DE5A82C4 | — | — | failed download (apkcombo HTML) | VERY HIGH |
| research/vortice_mvhr.apk | APK (ZIP) | 10,350,827 | (not computed) | com.vortice.it.vorticemvhr | 1.2.7 | VORTICE MVHR (Plum econext white-label) | VERY HIGH |
| research/vortice_bravo.apk | HTML (failed dl) | 97,458 | — | — | — | APKCombo bot protection | HIGH |
| research/apk_extract/ | extracted 2.1.13 | — | — | com.vortice.hru | 2.1.13 | Cordova www/ + classes.dex | VERY HIGH |
| research/apk_new/extract/ | extracted 3.0.9 | — | — | com.vortice.hru | 3.0.9 | React Native bundle + 2 DEX | VERY HIGH |
| research/apk_mvhr/extract/ | extracted 1.2.7 | — | — | com.vortice.it.vorticemvhr | 1.2.7 | Native Android (Kotlin), com.plum.pl.econext code, 412 classes | VERY HIGH |
| research/apk_bravo/extract/ | extracted 21.0.0 | — | — | com.vortice.bravo | 21.0.0 | Ionic/Cordova www/ + classes.dex, 658 files | VERY HIGH |

## VorticeNET

NOT PRESENT in the local folder. No VorticeNET APK was ever downloaded.
VorticeNET is removed from Google Play and absent from all APK mirrors
(verified in session 4-5). Deliverable 04 is therefore a negative result.

## Key metadata (v3.0.9, from app.config)

- name: VORTICE HRU, slug: VORTICE HRU, version: 3.0.9
- scheme: vorticehru
- iOS bundleIdentifier: com.vortice.hru
- iOS Bonjour services: ["_vtx-iot._tcp."]
- iOS NSLocalNetworkUsageDescription: "Local network access is required to
  discover and connect to your devices during setup."
- Android permissions: ACCESS_WIFI_STATE, ACCESS_NETWORK_STATE,
  CHANGE_WIFI_MULTICAST_STATE, CHANGE_WIFI_STATE, INTERNET,
  ACCESS_FINE_LOCATION
- usesCleartextTraffic: true
- extra.flavour: "HRC"
- extra.hardwareApiBaseUrl: "http://10.123.45.1:80"
- AWS Amplify config: 6 API gateways (prod-vortice-pro-*), Cognito pool
  eu-west-1:3ebaf99b-0a3f-4724-9973-3d9ae3452162, AWS IoT MQTT endpoint
  wss://aesw5zvmf4b6f-ats.iot.eu-west-1.amazonaws.com/mqtt
- sdkVersion: 55.0.0 (Expo SDK 55, React Native)

## Key metadata (v2.1.13, from build-data.properties)

- Cordova/Ionic app, AWS Mobile Hub project "VorticePro"
- AWS Cognito pool eu-west-1:e8cd98f6-d697-4bab-a3fc-3eefcf769299
- AWS IoT MQTT endpoint aesw5zvmf4b6f-ats.iot.eu-west-1.amazonaws.com
- jmdns.version: 3.5.5 (Java mDNS library)

## Preservation

Originals preserved at their original paths. Analysis copies in
research/apk_extract/ and research/apk_new/. No originals modified.
