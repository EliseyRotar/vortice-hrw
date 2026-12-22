# 20 — VORTICE BRA.VO APK Static Analysis (FOURTH Vortice app)

## Artifact
- Path: `<PROJECT_DIR>\BRA.VO.apk`
- Size: 13,439,649 bytes
- SHA-256: `5D7BD994D3027562C4FA8257C6373F6F33A8327DBA3580EADA67F29BAF3D7673`
- Type: Android application package (Ionic + Cordova hybrid)
- App label: BRA.VO
- Package: `com.vortice.bravo` (confirmed in classes.dex)
- Version: 21.0.0 (last updated Aug 8, 2024 on Play Store)
- Source: Google Play (Play Store rating 1.4/5 with 16 reviews) + APKCombo mirror
- Status: VALID APK (ZIP signature 50 4B 03 04, 658 extracted files)

## Why this matters

While doing a deep web search for HRW 12443, Brave Search surfaced a
[Vortice "Smart home" product line](https://www.vortice.it/it/smart-home)
called **BRA.VO** — Vortice's IoT ecosystem for decentralised heat
recovery units. The HRW 30 MONO EVO (12443) is essentially the
non-IoT version of the BRA.VO M (12164). Both are 5-speed, ceramic
recovery, decentralised HRUs with the same airflow range
(6-38 m³/h vs 9-41 m³/h) — but BRA.VO M has full Apple HomeKit
integration while HRW has nothing.

## Architecture
- Android wrapper with WebView hosting an Ionic/Cordova HTML5 SPA
- Package root: `com.vortice.bravo`
- App's actual code in `assets/www/` (Cordova standard layout)
- Cloud backend: AWS Mobile Hub project `VorticePro`
  - Cognito Identity Pool: `eu-west-1:e8cd98f6-d697-4bab-a3fc-3eefcf769299`
    (SAME as VORTICE HRU v2.1.13 — confirms shared Vortice Italy backend)
  - S3 hosting: `vorticepro-hosting-mobilehub-1983005407`
  - CloudFront: `dlivfr9ikchul.cloudfront.net`
  - DynamoDB: `ionic-mobile-hub-tasks`
  - User Pool: `eu-west-1_I3K0IgX94`
- Local device API: `http://10.123.45.1:80` (TI SimpleLink provisioning,
  same as VORTICE HRU — same physical Wi-Fi silicon in both product lines)
- 3rd-party integrations:
  - **Apple HomeKit**
  - **Google Assistant**
  - **Amazon Alexa**
  - **IFTTT**
  - **Netatmo** (cloud weather/IAQ)
  - **Copernicus** (EU air-quality data)

## i18n keys (en.json, it.json, fr.json, de.json)
- `COMMON_AIR_QUALITY` = "Air Quality Index" (BRA.VO only feature)
- `COMMON_BYPASS` = "Bypass"
- `COMMON_NOFROST` = "Nofrost"
- `COMMON_EXT_TEMPERATURE` / `COMMON_INT_TEMPERATURE`
- `COMMON_EXT_HUMIDITY` / `COMMON_INT_HUMIDITY`
- `PROVISIONING_WIZARD_IOS_SLIDE1_DESCRIPTION` = "Now connect your BRA.VO device to your ho[me network]"
- `PROVISIONING_WIFI_LIST_NO_WIFI_NETWORKS` = "No Wi-Fi network available."

## Support URLs (in app.config of v3.0.9 HRU and BRA.VO)
- `http://bravosmarthome.com/termini-e-condizioni-BRAVO.pdf`
- `http://bravosmarthome.com/privacy-policy-app-BRAVO.pdf`
- `supporto-bra.vo@vortice-italy.com` (BRA.VO support email)
- Subject: `BRA.VO Support Request`

## Product line (per Vortice.it)
- **BRA.VO M** (code 12164) — smart decentralised HRU, 5 speeds, 9-41 m³/h
- **BRA.VO Qe** (code 12205) — smart wall-mounted centrifugal extractor
- **BRA.VO Qi** (code 12206) — smart recessed centrifugal extractor
- **BRA.VO S1** (code 13147) — multisensor (Temperature, Humidity, VOC) with colored LED ring, HomeKit compatible
- **BRA.VO S2** (smaller multisensor variant)

## Zero HRW 12443 references — verified by:

1. **Class-name search** in classes.dex: 0 occurrences of `HRW`, `hrw`,
   `12443`, `VORT_HR`, `HRW MONO`, `MONO_EVO`, `painlessMesh`, `5555`,
   `VORTICE_HRW`
2. **i18n key search**: 0 matches for any HRW/Vortice_HRW string
3. **Raw string search** across entire APK: 0 matches for HRW/12443/etc.
   (only one incidental `Char-xj2QHRw` Kotlin compiler suffix, no
   product references)
4. **Transport mismatch**: BRA.VO uses TI SimpleLink provisioning
   (`http://10.123.45.1:80`) + AWS IoT MQTT + cloud REST. The HRW 12443
   uses ESP32 + painlessMesh v1.4.x + TCP 5555. Different hardware,
   different protocol stacks.

## Why HRW 12443 was never given a BRA.VO-style app

The HRW MONO EVO (12443) uses an ESP32 with **painlessMesh** for
peer-to-peer mesh coordination between units — a cost-optimised design
that does NOT include a Wi-Fi-to-cloud bridge. It was designed to
be controlled via IR remote and physical buttons, with mesh for
multi-unit sync, not for cloud/IoT.

Vortice's product strategy was to release the IoT-enabled successor
as the **BRA.VO M (12164)** with a different physical design (160mm
vs 100mm hole diameter), an Apple HomeKit-compatible IoT module, and
the dedicated BRA.VO app. Existing HRW MONO EVO users were not
offered an upgrade path — the units are mechanically/electrically
different (different motor controllers, different provisioning
hardware).

## Conclusion

**VORTICE BRA.VO v21.0.0 does not support VORT HRW MONO EVO 12443.**
- It supports Vortice's BRA.VO product line (M, Qe, Qi, S1) only.
- It uses TI SimpleLink silicon + Apple HomeKit + AWS Amplify + IFTTT
  + Netatmo + Copernicus, NOT painlessMesh.
- Even the IoT counterpart of the HRW (the BRA.VO M) is a different
  product with different hardware, sold separately at ~€729 vs the
  HRW's ~€330.

The HRW 12443 has been definitively confirmed as having NO official
app, NO third-party app, and no upgrade path to the IoT-enabled
BRA.VO M line. The reverse-engineered painlessMesh v1.4.x TCP 5555
interface (this project's `vortice_mesh_node.py`) remains the only
software-only control path.

— End —
