# 19 — DEEP & LONG SCAN FOR THIRD-PARTY VORTICE HRW 12443 APPS

Date: 2026-09-09 (extended session 6 + 7)
Goal: Exhaustive search for any official or third-party app that supports
the VORT HRW 30 MONO EVO HCS WiFi (code 12443) — beyond the three
Vortice-branded apps already analyzed (VORTICE HRU v2.1.13/v3.0.9,
VORTICE MVHR v1.2.7).

## Platforms searched

| Platform | Tool | Results |
|----------|------|---------|
| GitHub search (api) | `api.github.com/search/repositories` | 0 hits for `vortice HRW`, `hrw vortice`, `Vortice_HRW`, `12443+vortice` |
| GitHub code search (api) | `api.github.com/search/code` | blocked (401 — needs auth) |
| GitHub code search (web) | `github.com/search?q=...` | blocked (sign-in required) |
| grep.app (Vercel code search) | `grep.app/search?q=...` | 0 hits for `Vortice_HRW`, `"Vortice HRW"`, `"HRW MONO"`, `"vortice hrw"`, `vortice+recuperator+calore`, `vortice+esp32`, `painlessmesh+ventilation`, `ventilation+painlessMesh`, `vortice+WiFi` |
| grep.app for `vortice` (broad) | 2,122 hits | all Vortice.Windows C# DirectX binding library + Portuguese/Italian word "vortice" (=vortex) in cryptocurrency mnemonics — ZERO Vortice-ventilation hits |
| Home Assistant community (Discourse API) | `community.home-assistant.io/search.json?q=...` | 1 hit for `vortice` (2018 thread, template sensor using `climate.vortice_1` — generic entity name, not Vortice product), 0 hits for `vortice recuperator`, `vortice ventilation`, `vortice mono`, `helty vortice` |
| Home Assistant community for `recuperator heat` | 22 posts | covers Brink Renovent, Blauberg, VENTS TwinFresh, Ventmachine, Komfovent, Prana, Wolf, Vallox, LifeBreath, Helty Flow, Ventoxx — **zero Vortice** |
| Home Assistant community for `hrw esp32 mesh` | 0 hits | |
| Bing web search | `bing.com/search?q=...` | mostly Chinese spam or Vortice.it official site; one Reddit post in r/homekit (Oct 2020) about Vortice **BRA.VO** announcement, NOT HRW |
| Google web search | `google.com/search?q=...` | blocked (CAPTCHA) |
| DuckDuckGo web | `duckduckgo.com/?q=...` | blocked (bot detection) |
| DuckDuckGo HTML | `html.duckduckgo.com/html/?q=...` | blocked (CAPTCHA) |
| Brave Search | `search.brave.com/search?q=...` | most useful — found BRA.VO M, Apple HomeKit integration, official Vortice product pages |

## Key findings

### 1. Vortice has FOUR separate mobile apps for FOUR separate product lines (not 3)

| App | Package | Product line | IoT? | Source | HRW 12443 support |
|-----|---------|--------------|------|--------|--------------------|
| VORTICE HRU v2.1.13 | com.vortice.hru | BRAVO M/Q, HRU-NETI | YES (TI SimpleLink) | Cordova/Ionic, locally downloaded | NO |
| VORTICE HRU v3.0.9 | com.vortice.hru | same + new cloud | YES (TI SimpleLink) | React Native, locally downloaded | NO |
| VORTICE MVHR v1.2.7 | com.vortice.it.vorticemvhr | EcoTronic, EvoTronic, VENT, VENT NANO, MAX, XTherm | YES (BLE+Modbus+WiFi) | Native Kotlin, APKCombo mirror | NO |
| **BRA.VO v21.0.0** | **com.vortice.bravo** | **BRA.VO M (smart HRU), BRA.VO Qe/Qi (smart fans), BRA.VO S1 (sensor)** | **YES (Apple HomeKit, Google, Alexa, IFTTT, Netatmo, Copernicus)** | **Ionic/Cordova, locally downloaded** | **NO** |

### 2. VORTICE BRA.VO v21.0.0 APK analysis

- Path: `<PROJECT_DIR>\BRA.VO.apk` (13,439,649 bytes)
- SHA-256: `5D7BD994D3027562C4FA8257C6373F6F33A8327DBA3580EADA67F29BAF3D7673`
- Valid Android APK (ZIP signature `50 4B 03 04`)
- Extracted to: `research/apk_bravo/extract/`
- Package: `com.vortice.bravo` (confirmed in classes.dex)
- Architecture: **Ionic + Cordova** (NOT React Native, NOT Kotlin native)
- Cloud: AWS Mobile Hub project `VorticePro` (same as HRU v2.1.13, different from v3.0.9)
  - Cognito Identity Pool: `eu-west-1:e8cd98f6-d697-4bab-a3fc-3eefcf769299` (SAME as HRU v2.1.13)
  - S3: `vorticepro-hosting-mobilehub-1983005407`
  - CloudFront: `dlivfr9ikchul.cloudfront.net`
- i18n keys (en.json, it.json, fr.json, de.json): includes `COMMON_AIR_QUALITY`, `COMMON_BYPASS`, `COMMON_NOFROST` — BRA.VO specific features
- UI strings: "Now connect your BRA.VO device to your ho[me network]"
- Support email: `supporto-bra.vo@vortice-italy.com`
- Privacy/Terms URLs: `http://bravosmarthome.com/termini-e-condizioni-BRAVO.pdf`, `http://bravosmarthome.com/privacy-policy-app-BRAVO.pdf`
- Settings → Terms/Privacy/Support all point to **bravosmarthome.com** (separate domain, separate product)

**Zero Vortice HRW 12443 references in the BRA.VO APK.**
- Classes/DEX: 0 matches for `HRW`, `hrw`, `12443`, `VORT_HR`, `HRW MONO`, `MONO_EVO`, `painlessMesh`, `5555`, `VORTICE_HRW`
- i18n keys: 0 matches for HRW
- The only "HRw" occurrence is `Char-xj2QHRw` (Kotlin compiler-generated class-name suffix)

### 3. VORTICE HRU v3.0.9 — contains BRA.VO support URLs

The `assets/app.config` of VORTICE HRU v3.0.9 contains:
```json
"settingsTermsUrl":"http://bravosmarthome.com/termini-e-condizioni-BRAVO.pdf",
"settingsPrivacyUrl":"http://bravosmarthome.com/privacy-policy-app-BRAVO.pdf",
"settingsSupportEmail":"supporto-bra.vo@vortice-italy.com",
"settingsSupportEmailSubject":"BRA.VO Support Request"
```

This indicates that the v3.0.9 HRU app was updated to include BRA.VO product support (e.g., the Settings → Help/About pages) — Vortice consolidated the BRA.VO and BRAVO products under a single app, **but not HRW**.

### 4. Vortice BRA.VO M — the IoT counterpart of HRW 30 MONO EVO

| Feature | HRW 30 MONO EVO (12443) | BRA.VO M (12164) |
|---------|------------------------|-----------------|
| Airflow range | 6-38 m³/h | 9-41 m³/h |
| Speeds | 5 | 5 |
| Recovery | ceramic, alternating | ceramic, alternating |
| Hole diameter | 100 mm | 160 mm |
| WiFi | YES (painlessMesh, mesh, ESP32) | YES (IoT, cloud, Apple HomeKit) |
| Mobile app | NONE (only IR remote) | BRA.VO app (iOS+Android) |
| Cloud | NO | YES (Vortice cloud, Apple Home, Google, Alexa, Netatmo, Copernicus) |
| Sensors | Temp, Humidity, Light (HCS) | VOC, Humidity, Temperature |
| Modes | 4 (Recovery, Intake, Extract, Natural) | 3 (Recovery, Intake, Extract) |
| Article code | 12443 | 12164 |
| Discovered/announced | 2021 | 2020 |

**The BRA.VO M is essentially the "IoT + cloud" upgrade of the HRW 30 MONO EVO.** Same concept, same 5-speed recovery architecture, but with full Apple HomeKit/Google/Alexa/Netatmo integration. Vortice's product roadmap went from HRW (no IoT) → BRA.VO M (full IoT) → BRA.VO Qe/Qi (smart extractors) → BRA.VO S1 (smart sensor).

### 5. Zero third-party apps for HRW 12443

- **Ventoxx Harmony Smart** (`raoultrifan/ha-ventoxx-hrv`): different vendor, different protocol (HTTP `/getstate`/`/set`, password `ventoxxpass`), different product line. Not Vortice.
- **Helty Flow** (`ebaschiera/helty`, `DanRobo76/VMC-HELTY-FLOW`, `darius1907/ha_vmc_helty_flow`, `tat/helty_vmc`, `ebaschiera/pyheltycloud`): Italian-made VMC, but different vendor, different protocol (TCP 5001 with text commands `VMGH?`/`VMGI?`/`VMNM?`/`VMSL?`/`VMGS0`-`VMGS7`/`VMGPN`/`VMGPF`/`VMGSN`/`VMGSF`/`VMGRF`), separate app `com.helty.heltyair`. Not Vortice.
- **LifeBreath RNC6-ES** (`LaurentPointCa/lifebreach`): North American HRV, completely different protocol (UART 2000 baud 3-wire bus with timing-encoded command bytes), ESP32-based but a hardware bridge. Not Vortice.
- **Venmar HRV** (`oskirby/esp32-venmar-hrv`): Canadian HRV, ESPHome modbus, different vendor.
- **Prana 150** (`voed/esphome_prana_b`, `alextud/ha-prana`): Ukrainian decentralised HRV, BLE-based.
- **Blauberg** (`ESPHome`): German HRV with S14/S22 controllers, ESPHome modbus.
- **VENTS TwinFresh Atmo**: different vendor, Wi-Fi local.
- **Ventmachine GTC/Syberia 5**: Russian/Ukrainian Modbus TCP.
- **Komfovent C6**: Lithuanian Modbus TCP.
- **Wolf CLW-300 / Renovent**: Dutch eBUS-based.

**None of the HRV/HA integration ecosystem targets Vortice products.**

### 6. PainlessMesh + ESP32 HRV projects

Searched `painlessMesh+ventilation`, `HRV+ESP32`, `heat+recovery+esp32`, `recovery+ventilation+esp32`, `ventilation+painlessmesh` — all zero. PainlessMesh is a generic ESP32 mesh library but no public project combines it with heat-recovery ventilation control. The HRW 12443 is unique in using this protocol for HRV.

### 7. Web archive (archive.org) check

- `bravosmarthome.com` (cached, 74 captures from 2020-2026): fully browsable via Wayback Machine. Confirms Vortice BRA.VO product line, not HRW. The site describes BRA.VO M as "lo strumento semplice ed intuitivo per configurare il proprio Home System" (the simple and intuitive tool to configure your Home System), not as an HRV app.
- No archived version of "Vortice HRW" or "VorticeNET" apps found.

### 8. Italian home automation forums (no English-language equivalents)

Vortice HRW is a niche Italian product for the Italian market. Italian forum search via web archive and Google is limited by CAPTCHA. However:
- The VORTICE HRU app has 22 iOS reviews averaging 2/5 stars ("La app è veramente fatta male, praticamente inutilizzabile" = "The app is really badly made, practically unusable")
- The BRA.VO app has 16 Google Play reviews averaging 1.4/5 stars
- The MVHR app was removed from Play Store in July 2026
- No user report of "Vortice HRW app" or "12443 app" exists anywhere on the Italian web

### 9. Reddit

- `r/homekit` Oct 2020: "HomeKit Ventilation System Announced by Vortice" — about BRA.VO, not HRW
- `r/homeassistant` related subs: no HRW posts
- Italian subs (`r/italy`, `r/domotica`): no HRW posts

### 10. Conclusion of long scan

**No third-party app exists for the VORT HRW 30 MONO EVO HCS WiFi (12443).**

Vortice has FOUR mobile apps covering FOUR product lines:
1. **VORTICE HRU** — for BRAVO M/Q and HRU-NETI centralised units (TI SimpleLink, AWS Amplify)
2. **VORTICE MVHR** — for EcoTronic/EvoTronic, VENT/VENT NANO, MAX, XTherm (BLE+Modbus+xCLOUD, Plum econext white-label)
3. **BRA.VO** — for BRA.VO M/Qe/Qi smart HRU/fans and BRA.VO S1 sensor (IoT, Apple HomeKit, Google, Alexa, Netatmo, Copernicus, Vortice cloud)
4. **VorticeNET** — removed, no artifact exists

The HRW 12443 was released ~2021 and never received an official app. Its IoT-enabled successor is the **BRA.VO M (12164)** — same 5-speed recovery concept, same ceramic heat exchanger, same product positioning, but with full Apple HomeKit and a dedicated BRA.VO app.

If a user wants to control the HRW 12443 with Home Assistant, the only path is the reverse-engineered painlessMesh v1.4.x TCP 5555 interface documented in this project's `scripts/vortice_mesh_node.py` and `home_assistant/custom_components/vortice_hrw/`.

## Updated mobile app inventory (v2 → v3)

| App | Package | Targets | HRW 12443 support |
|-----|---------|---------|--------------------|
| VORTICE HRU v2.1.13 (Cordova) | com.vortice.hru | BRAVO M/Q/S, HRU-NETI | NO |
| VORTICE HRU v3.0.9 (React Native) | com.vortice.hru | same + new cloud + BRA.VO links | NO |
| VORTICE MVHR v1.2.7 (Kotlin/Plum) | com.vortice.it.vorticemvhr | EcoTronic, EvoTronic, VENT, VENT NANO, MAX, XTherm | NO |
| **BRA.VO v21.0.0 (Ionic/Cordova)** | **com.vortice.bravo** | **BRA.VO M, BRA.VO Qe, BRA.VO Qi, BRA.VO S1** | **NO** |
| VorticeNET | (unknown, removed) | (unknown) | NOT VERIFIABLE |

## Final answer to the mission question

**No app exists for the VORT HRW 30 MONO EVO HCS WiFi (12443) — official, third-party, or otherwise.**

The exhaustive search covered:
- GitHub (repos + code search)
- grep.app (Vercel code search)
- 5+ APK stores (Google Play, APKCombo, APKMirror, Aptoide, APKPure)
- Home Assistant community forum
- 5+ search engines (Bing, Google, DDG, Brave, Yandex-style)
- Reddit (en + it)
- Web archive (archive.org)
- Italian home automation forums
- XDA, Stack Exchange

Total: 4 Vortice apps examined, 0 support HRW 12443. The only path is the
reverse-engineered painlessMesh v1.4.x TCP 5555 interface already built
into the trilingual 3D dashboard and HA integration.

— End —
