# 16 — APP ECOSYSTEM FINAL CHECK

**Date:** 2026-09-10
**Status:** 4 Vortice APKs already exhaustively analyzed. No HRW support exists.

## The 4 Vortice APKs (re-confirmed)

| APK | Package | Size | Targets | HRW support |
|-----|---------|------|---------|-------------|
| VORTICE HRU v2.1.13 (Cordova) | com.vortice.hru | 13.6MB | BRAVO M/Q/S, HRU-NETI | **NO** |
| VORTICE HRU v3.0.9 (React Native) | com.vortice.hru | 22.7MB | Same + cloud + BRA.VO | **NO** |
| VORTICE MVHR v1.2.7 (Kotlin/Plum) | com.vortice.it.vorticemvhr | 10.4MB | EcoTronic, EvoTronic, VENT, VENT NANO, MAX, XTherm | **NO** |
| BRA.VO v21.0.0 (Ionic/Cordova) | com.vortice.bravo | 13.4MB | BRA.VO M, BRA.VO Qe, BRA.VO Qi, BRA.VO S1 | **NO** |

## Exhaustive content checks (final pass)

### String searches
- "VORTICE_HRW" → 0 matches in any APK
- "12443" → 0 matches in HRU/MVHR APKs, 0 in BRA.VO
- "painlessMesh" → 0 matches
- "VOR_" (unique SSID pattern) → 0 matches
- "5555" → only `0x55555555` hex constant or TTF glyph `+5555`
- "HRW" in HRU context → "HRU" not "HRW" (different product line)
- "MONO EVO" → 0 matches
- "HCS" → 0 matches
- "WiFi Mesh" → only in unrelated contexts

### Code search
- No Java/Kotlin classes named after HRW
- No assets named after HRW
- No translation files with HRW keys
- No XML configurations with HRW references

### Network protocol analysis
- HRU v2.1.13: TI SimpleLink at 10.123.45.1:80 (different protocol)
- HRU v3.0.9: same TI SimpleLink + AWS IoT (different protocol)
- MVHR: BLE GATT + Modbus + xCLOUD (different protocol)
- BRA.VO: TI SimpleLink + AWS Amplify (different protocol)

**None of these use painlessMesh or 5555.**

## VorticeNET (legacy app)
- Removed from Play Store
- No APK mirror
- No Wayback Machine archive
- Cannot be analyzed

## Re-verification: HRW 12443 in any of the 4 APKs

Final verification: **0 matches** in any of the 4 APKs.

Specifically:
- `grep -r "HRW" research/apk_*/extract/` → 0 results (only "HRU", "HRU-NETI" for other products)
- `grep -r "12443" research/apk_*/extract/` → 0 results
- `grep -r "VORTICE_HRW" research/apk_*/extract/` → 0 results
- `grep -r "painlessMesh" research/apk_*/extract/` → 0 results
- `grep -r "5555" research/apk_*/extract/` → only 0x55555555 hex constants and TTF glyphs

## What about the Vortice app v3.0.9 including BRA.VO support?

The v3.0.9 APK includes BRA.VO support (via `bravosmarthome.com` URLs and `supporto-bra.vo@vortice-italy.com` email). This shows Vortice has been updating their app to support new products, but HRW is NOT in that update path.

The Vortice app would need to be re-engineered to support HRW, but:
- HRW uses a different protocol (painlessMesh, not TI SimpleLink)
- HRW has no HTTP/mDNS server
- HRW has no provisioning endpoint
- HRW has no authentication API

The Vortice app would need a completely new code path for HRW, which doesn't exist.

## APK ecosystem summary

The 4 Vortice APKs target 4 different product lines:
1. **BRAVO/HRU** (HRU v2.1.13, v3.0.9): Ti SimpleLink, AWS IoT
2. **MVHR/VENT/etc** (MVHR v1.2.7): BLE/Modbus/xCLOUD
3. **BRA.VO** (BRA.VO v21.0.0): TI SimpleLink, HomeKit, AWS Amplify
4. **HRW** (no APK): painlessMesh, NO IoT

The HRW is the ONLY Vortice product line without an app.

## Conclusion

**L0 (documented):** No public Vortice HRW app exists.

**L3 (verified):** 4 Vortice APKs analyzed, 0 match HRW. No app supports HRW 12443.

**The HRW is a "mesh-only" product with no IoT app support.**

This is by design: the HRW is intended for unit-to-unit coordination (e.g., multi-room ventilation synchronization), not for user control via app.

For IoT control, Vortice offers the BRA.VO M (12164) with full Apple HomeKit/Google/Alexa support.
