# 13b — THIRD-PARTY APP SEARCH (VORTICE MVHR)

Date: 2026-09-09 (extended session 6)

## What was searched

After exhausting the Vortice official app (VORTICE HRU v2.1.13 + v3.0.9) and
confirming VorticeNET is no longer available, a broader web search
surfaced a **third** Vortice-branded Android app:

**VORTICE MVHR** (package `com.vortice.it.vorticemvhr`, version 1.2.7)

Listed on Google Play (now removed, July 2026) and still mirrored on
APKCombo. Description: "Reading device parameter values, modification
of settings, change schedules, updating device software".

## Downloaded and analyzed

`research/vortice_mvhr.apk` (10,350,827 bytes) was downloaded, extracted
to `research/apk_mvhr/extract/`, and statically analyzed (see
`18_VORTICE_MVHR_STATIC_ANALYSIS.md`).

## What it actually is

VORTICE MVHR is a **white-label rebrand** of Plum Sp. z o.o.'s "econext"
HVAC controller platform (Polish vendor). The actual code lives in
`com.plum.pl.econext.*` with 412 classes.

Supported products (per `assets/profiles/*`):
- `coil` — heating coil
- `eco_tronic` / `evo_tronic` — EcoTronic/EvoTronic heat pumps
- `floor` — underfloor heating
- `max` — Vortice MAX centralised unit
- `minimulti` — multi-zone controller
- `modbus_device` — generic Modbus
- `vent` — VENT decentralised HRU
- `vent_nano` — VENT NANO decentralised HRU
- `wifi` — Wi-Fi provisioning
- `xtherm60p` — XTherm thermostat

Transport stack: Bluetooth Low Energy (BLE GATT) + Modbus (RS-485/TCP)
+ Wi-Fi provisioning (xCLOUD gateway with TI SimpleLink style) + cloud
(Plum's own AWS Amplify backend).

## Does it support VORT HRW MONO EVO 12443?

**No.**

Verified by:
1. **Class-name search** (412 `Lcom/plum/pl/econext/[a-zA-Z/]+;` classes)
   — none contain HRW, 12443, MONO_EVO, VORT_HR.
2. **Profile search** — no HRW profile in `assets/profiles/`.
3. **Translation search** — no HRW string in any `assets/translations/*`.
4. **Raw string search across the entire APK** — only one match for
   "HRW" and it is a Kotlin compiler-generated class-name suffix
   (`Char-xj2QHRw`). No `12443`, `VORTICE_HRW`, `painlessMesh`, `5555`,
   `MONO_EVO`, or `VORT_HR` anywhere.
5. **Transport mismatch** — VENT NANO (the closest product in concept)
   uses Plum's Modbus protocol (parameter names `u6205`, `u6338`,
   `u6342`), not painlessMesh v1.4.x.

## Updated app inventory

| App | Package | Targets | HRW support |
|-----|---------|---------|-------------|
| VORTICE HRU v2.1.13 | com.vortice.hru | BRAVO M/Q, HRU-NETI, sensor | NO |
| VORTICE HRU v3.0.9 | com.vortice.hru | same + new cloud | NO |
| VORTICE MVHR v1.2.7 | com.vortice.it.vorticemvhr | EcoTronic, EvoTronic, VENT, VENT NANO, MAX, XTherm | NO |
| VorticeNET | (unknown, removed) | (unknown) | NOT VERIFIABLE |
| BRA.VO v21.0.0 | com.vortice.bravo | BRA.VO M, Qe, Qi, S1 (Apple HomeKit, IoT) | NO |

## Conclusion

Vortice has **four** separate mobile apps for **four** separate product
lines, and **none** of them target the VORT HRW MONO EVO 12443 family.
The HRW 12443 remains a closed system with no official or third-party
mobile app, and the only software-only control path is via the
painlessMesh v1.4.x TCP 5555 interface that we have already
reverse-engineered.

— End —
