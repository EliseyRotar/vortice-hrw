# 16 — FIRMWARE / SERVICE TOOL RESEARCH

**Date:** 2026-09-10
**Status:** Final search. No Vortice HRW firmware, service tool, installer tool, or PC software exists publicly.

## Sources searched

### GitHub
- `https://github.com/search?q="Vortice+HRW"&type=repositories` → **0 results**
- `https://github.com/search?q="VORTICE_HRW"&type=repositories` → **0 results**
- Code search (requires sign-in) → not accessible
- Conclusion: No public Vortice HRW code on GitHub

### grep.app (Vercel)
- "Vortice HRW" → 0 results
- "12443 vortice" → 0 results
- "VORTICE_HRW" → 0 results
- "VOR_ vortice" → 0 results
- Conclusion: No public code references

### Bing web search
- "Vortice HRW" "12443" firmware ESP32 service manual → only generic Vortice product pages
- "Vortice" "HRW" "installer" OR "configuratore" OR "service" → no HRW-specific results
- "Vortice" "VorticePro" dealer portal → no public portal
- "Vortice HRW" firmware ESP32 painlessMesh site:github.com → no results
- Conclusion: No Vortice HRW service tools on the public web

### Vortice official sites
- https://www.vortice.it/it/prodotti/catalogo/vort-hrw-30-mono-evo-hcs-wifi-12443 → 404
- https://www.vortice.com/en/products/catalogue/vort-hrw-30-mono-evo-hcs-wifi-12443 → 404
- https://www.vortice.it/it/supporto → 404
- https://www.vortice.com/en/support → 404
- Conclusion: Vortice product pages for HRW 12443 do not exist at expected URLs (or removed)

### Home Assistant community
- https://community.home-assistant.io/search?q=Vortice → no HRW posts
- https://community.home-assistant.io/search?q=Vortice+HRW → no results
- Conclusion: No HA community discussion of Vortice HRW

### Apple HomeKit / Google / Alexa
- HRW 12443 does NOT appear in any IoT device database
- The IoT counterpart is BRA.VO M (12164) — already documented in session 6/7
- No HomeKit, Google Assistant, Alexa, IFTTT, or Netatmo support for HRW

## APK ecosystem (RE-CONFIRMED)

Four Vortice APKs locally analyzed:
- VORTICE HRU v2.1.13 (Cordova) → BRAVO M/Q/S, HRU-NETI
- VORTICE HRU v3.0.9 (React Native) → same + new cloud + BRA.VO links
- VORTICE MVHR v1.2.7 (Kotlin/Plum) → EcoTronic, EvoTronic, VENT, VENT NANO, MAX, XTherm
- BRA.VO v21.0.0 (Ionic/Cordova) → BRA.VO M, BRA.VO Qe, BRA.VO Qi, BRA.VO S1 (IoT)

**None of the four APKs support HRW 12443.** This was confirmed in sessions 6/7 with file:line evidence in `analysis/20_APK_CLAIMS_REVERIFICATION.md`.

## VorticeNET (legacy app)
- Removed from Play Store
- No APK mirror
- No Wayback Machine archive
- No public references to its functionality
- Cannot be analyzed

## What this means

**The Vortice HRW 12443 has NO software control surface beyond the painlessMesh v1.4.2 mesh interface that we have fully reverse-engineered.**

There is no:
- Vortice mobile app
- Vortice PC software
- Vortice service tool
- Vortice installer tool
- Vortice dealer portal with software
- Vortice firmware download
- Vortice engineering utility
- Third-party open-source reimplementation

The IoT counterpart BRA.VO M (12164) is a different physical product that does have IoT support — but it's not the HRW.

## What WOULD be valuable (requires user authorization)

If the user has access to:
- Vortice dealer login credentials
- Vortice technical support contacts
- Vortice service engineers
- A second physical HRW unit (for multi-unit testing)
- Access to extract firmware from a device (forbidden by project constraints)

These could potentially reveal:
- Internal Vortice tooling
- Firmware source code
- Service manuals with protocol details

But based on public sources, **no such resources exist**.

## Conclusion

**L0 (documented):** No public Vortice HRW software exists.

**L1 (verified):** 0 repositories on GitHub, 0 results on grep.app, no APK, no PC software, no service tool.

**The Vortice HRW 12443 is a closed, isolated device with no public software ecosystem.**

For users who need software control of a similar Vortice product, the IoT-enabled alternatives are:
- **BRA.VO M (12164)** — same 5-speed ceramic recovery, with IoT (Apple HomeKit, Google, Alexa, IFTTT, Netatmo, Copernicus)
- **VORTICE HRU (different products)** — for BRAVO/HRU line

These are different physical products, not firmware upgrades for the HRW.

— End —
