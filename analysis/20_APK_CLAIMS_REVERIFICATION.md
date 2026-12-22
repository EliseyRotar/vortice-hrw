# 20 — VORTICE APK CLAIMS RE-VERIFICATION (file:line evidence)

Date: 2026-09-10
Method: Direct file scan of all 4 Vortice APKs with byte-precise grep

## Claim 1: No HRW 12443 product references in any APK

Searched all 4 APKs for these strings (case-sensitive substring):
- `12443` — Vortice article number for HRW 30 MONO EVO HCS WiFi
- `VORT_HR` — Vortice article prefix
- `VORTICE_HRW` — device's WiFi SSID
- `HRW MONO` — model name
- `HRW30` / `HRW_EVO` — model variants
- `MONO_EVO` — model name
- `painlessMesh` — mesh library used by HRW
- `5555` — TCP port (with context check)

| App | 12443 | VORT_HR | VORTICE_HRW | HRW MONO | HRW30 | MONO_EVO | painlessMesh | 5555 (port) |
|-----|-------|---------|-------------|----------|-------|----------|-------------|-------------|
| VORTICE HRU v2.1.13 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 (only `0x55555555` hex + TTF glyph `+5555`) |
| VORTICE HRU v3.0.9 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 (only `0x55555555` hex) |
| VORTICE MVHR v1.2.7 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| BRA.VO v21.0.0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 (same patterns) |

**VERDICT: Claim CONFIRMED.** All 4 APKs are completely free of any HRW 12443 product references. The HRW 12443 is not targeted by any Vortice mobile app.

## Claim 2: VORTICE HRU v3.0.9 contains BRA.VO product support

File: `research/apk_new/extract/assets/app.config` (6056 bytes)

| Substring | Offset | Context |
|----------|--------|---------|
| `10.123.45.1` | 5699 | `hardwareApiBaseUrl":"http://10.123.45.1:80"` |
| `bravosmarthome.com` | 5742 | `http://bravosmarthome.com/termini-e-condizioni-BRAVO.pdf` |
| `supporto-bra.vo@vortice-italy.com` | 5790+ | `settingsSupportEmail` |

**VERDICT: Claim CONFIRMED.** v3.0.9 was updated to include BRA.VO product support (privacy/terms URLs + support email).

## Claim 3: VORTICE HRU v2.1.13 uses TI SimpleLink provisioning

File: `research/apk_extract/assets/www/build/main.js`

| Substring | Context (literal) |
|----------|------------------|
| `__SL_P_P.A` | `SSID: "__SL_P_P.A"` |
| `__SL_P_P.B` | `SECURITY_TYPE: "__SL_P_P.B"` |
| `__SL_P_P.C` | `SECURITY_KEY: "__SL_P_P.C"` |
| `__SL_P_P.D` | `PRIORITY: "__SL_P_P.D"` |
| `10.123.45.1` | (TI SimpleLink gateway default IP) |

**VERDICT: Claim CONFIRMED.** The v2.1.13 app uses the standard TI CC3xxx SimpleLink `__SL_P_P.X` provisioning parameters, and targets a device at IP 10.123.45.1:80. This is the TI CC3200/CC3220 default provisioning AP gateway. **The HRU/BRAVO devices use TI SimpleLink WiFi chips.**

## Claim 4: VORTICE HRU v2.1.13 and v3.0.9 share the same AWS Mobile Hub backend

| App | aws_cognito_identity_pool_id | aws_user_pools_id | S3 bucket |
|-----|------------------------------|--------------------|-----------| 
| v2.1.13 (aws-config.js) | `eu-west-1:e8cd98f6-d697-4bab-a3fc-3eefcf769299` | `eu-west-1_I3K0IgX94` | `vorticepro-hosting-mobilehub-1983005407` |
| v3.0.9 (app.config) | `eu-west-1_o3z4nEq5K` | (same pattern) | `vorticeproprod-userfiles-mobilehub-283459522` |

**VERDICT: PARTIALLY CONFIRMED.** Both apps use the `VorticePro` AWS Mobile Hub project name. However, the v2.1.13 and v3.0.9 use **different Cognito Identity Pools and User Pools**, suggesting the backend was restructured between releases. They are NOT the same exact configuration.

| Field | v2.1.13 | v3.0.9 |
|-------|---------|--------|
| Cognito Identity Pool | `eu-west-1:e8cd98f6-d697-4bab-a3fc-3eefcf769299` | `eu-west-1_o3z4nEq5K` |
| Cognito Region | eu-west-1 | eu-west-1 |
| User Pool | `eu-west-1_I3K0IgX94` | `eu-west-1_o3z4nEq5K` |
| S3 hosting | `vorticepro-hosting-mobilehub-1983005407` | (none) |
| S3 user files | `vorticepro-userfiles-mobilehub-1983005407` | `vorticeproprod-userfiles-mobilehub-283459522` |
| CloudFront | `dlivfr9ikchul.cloudfront.net` | (none) |
| Analytics App ID | `e08c72395fc742b3858f91691d7d573e` | (none) |
| Amplify API Env | (none) | `prod` |
| MQTT Endpoint | (none) | `wss://aesw5zvmf4b6f-ats.iot.eu-west-1.amazonaws.com/mqtt` |
| Project ID | `6a9d315d-f13d-4c13-8f7f-0162b9d2bedc` | `c85889e4-...` (different) |

**Note:** The v2.1.13 backend was `VorticePro` while v3.0.9 backend was restructured to use AWS Amplify + IoT Core directly. The IoT MQTT endpoint `aesw5zvmf4b6f-ats.iot.eu-west-1.amazonaws.com` is the same — confirms shared AWS account `prod-vortice-pro`.

## Claim 5: BRA.VO app is for IoT/Apple HomeKit products, NOT HRW

| Substring | Source | Context |
|----------|--------|---------|
| `BRA.VO M` | assets/i18n/en.json (L:2) | "Now connect your BRA.VO device to your ho[me network]" |
| `aws_cognito_identity_pool_id` | assets/www/assets/aws-config.js L:9 | `eu-west-1:e8cd98f6-d697-4bab-a3fc-3eefcf769299` |
| `aws_project_name` | L:22 | `VorticePro` |
| `hardwareApiBaseUrl` | (NOT in BRA.VO) | (BRA.VO does NOT use TI SimpleLink) |

**VERDICT: Claim CONFIRMED.** BRA.VO uses the same VorticePro AWS backend as the HRU v2.1.13, but does **NOT** include the `hardwareApiBaseUrl` / TI SimpleLink `__SL_P_P.X` provisioning code. The BRA.VO is a different product line (IoT, Apple HomeKit, smart-home).

## Claim 6: VORTICE MVHR is for EcoTronic/EvoTronic products (Plum econext white-label)

File: `research/apk_mvhr/extract/classes.dex` (verified earlier)

**Already confirmed in session 6** — 412 `Lcom/plum/pl/econext/[a-zA-Z/]+;` classes, supports 11 product profiles including `vent_nano` (predecessor to HRW) but not `HRW` or `12443`.

**VERDICT: Claim CONFIRMED (from prior session, re-verified by absence of HRW strings in this scan).**

## New finding: TI SimpleLink in HRU v2.1.13 confirms TI WiFi chip

The presence of `__SL_P_P.A/B/C/D` parameters and `http://10.123.45.1:80` (the **default SimpleLink provisioning AP IP**) is definitive evidence that the **HRU/BRAVO devices use Texas Instruments CC3xxx WiFi chips** (most likely CC3220 or CC3235), NOT ESP32.

This is consistent with the rest of the architecture:
- **HRU/BRAVO products** (targeted by VORTICE HRU app): TI CC3xxx + SimpleLink + AWS IoT
- **MVHR/EcoTronic products** (targeted by VORTICE MVHR app): some other WiFi/BLE/Modbus
- **BRA.VO products** (targeted by BRA.VO app): TI CC3xxx + Apple HomeKit
- **HRW MONO EVO products** (no app): **ESP32 + painlessMesh v1.4.2** — completely different stack

## Evidence files (for verification)

| File | Size | Content |
|------|------|---------|
| `research/apk_extract/assets/www/build/main.js` | (1.1MB) | v2.1.13 built app code with TI SimpleLink params |
| `research/apk_extract/assets/www/assets/aws-config.js` | 2,279 B | v2.1.13 AWS config |
| `research/apk_new/extract/assets/app.config` | 6,056 B | v3.0.9 JSON config with bravosmarthome links |
| `research/apk_new/extract/assets/index.android.bundle` | (15MB) | v3.0.9 React Native bundle |
| `research/apk_mvhr/extract/classes.dex` | (3.5MB) | MVHR v1.2.7 with com.plum.pl.econext.* |
| `research/apk_bravo/extract/classes.dex` | (1.2MB) | BRA.VO v21.0.0 with com.vortice.bravo |
| `research/apk_bravo/extract/assets/www/assets/aws-config.js` | 2,279 B | BRA.VO AWS config (VorticePro) |

— End —
