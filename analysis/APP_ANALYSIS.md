# APP ANALYSIS — Vortice mobile applications

Date: 2026-09-05 (session 3)

## Official Vortice apps found (DOCUMENTED)

### VORTICE HRU (com.vortice.hru)
- Google Play: 500+ installs, v2.1.13 (2024-05-28)
- Description: "intelligent ventilation system... sensors... air quality"
- Support email: bra.vo@vortice-italy.com
- Website: bravosmarthome.com
- Targets: BRAVO-S sensors (different product line, NOT HRW units)
- "Aggiunto il supporto per i sensori BRAVO-S" (changelog)

### VorticeNET
- Google Play listing exists, package unknown
- No details found

## HRW family app

NO app exists for the VORT HRW MONO EVO HCS WiFi family. The manual
documents only:
- on-board buttons
- IR remote (HCS versions)
- dry contact remote input
- Wi-Fi mesh for unit-to-unit synchronization

The manual explicitly says the mesh exists "per sincronizzare le unità"
(to synchronize units) — not for user control.

## APK analysis

Not performed: the VORTICE HRU app targets BRAVO-S sensors, not the HRW
family. No HRW-specific app exists to analyze.

## Conclusion

No official app controls the HRW family. The mesh protocol we reverse
engineered is the only software interface, and it exposes speed/mode
synchronization only.
