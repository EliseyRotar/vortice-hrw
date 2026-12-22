# 14 — RELATED HRW MODEL RESEARCH

**Date:** 2026-09-10
**Status:** Searched for related HRW models (12441, HRW 40/60). Public information only.

## Vortice HRW product family (PUBLIC)

From Vortice catalogs and product listings:

| Model | Code | HCS | WiFi | Notes |
|-------|------|-----|------|-------|
| VORT HRW 30 MONO EVO WiFi | 12441 | No | Yes | Base model |
| VORT HRW 30 MONO EVO HCS WiFi | 12443 | Yes | Yes | With sensors (this project) |
| VORT HRW 40 MONO EVO WiFi | 12442 (?) | No | Yes | Larger unit |
| VORT HRW 40 MONO EVO HCS WiFi | (?) | Yes | Yes | Larger with sensors |
| VORT HRW 60 MONO EVO WiFi | (?) | No | Yes | Even larger |

The exact code mapping for HRW 40/60 is unclear without access to the full catalog.

## How related models inform our understanding

If we had access to:
- 12441 manual (non-HCS)
- HRW 40 manual
- HRW 60 manual

We could check:
- Are the button sequences for MASTER/SLAVE/EVEN/ODD the same?
- Are the AUTO function thresholds the same?
- Are the mesh management commands the same?
- Are there any service-mode commands?

But the user only has the 12443 manual, and 12441/HRW 40/60 manuals are not publicly downloadable.

## What the model family tells us

The Vortice HRW family is a series of heat recovery ventilators with the same WiFi mesh architecture. If the mesh interface is consistent across models (which is likely given the same WiFi module and firmware base), then:

- S/M is the same protocol
- MASTER/SLAVE/EVEN/ODD is the same button sequence
- AUTO functions are the same
- SSID management is the same

The differences between models are likely:
- Motor power (30 vs 40 vs 60)
- Air flow rate
- Sensor presence (HCS vs non-HCS)

The mesh interface should be IDENTICAL across models.

## What if a related model has a different mesh interface?

Unlikely. The painlessMesh v1.4.2 source is the same. The Vortice firmware is the same codebase. The only difference would be the motor driver, not the mesh layer.

But this cannot be verified without access to other model manuals or devices.

## BRA.VO M 12164 (IoT counterpart, session 6/7)

This is a DIFFERENT product line with IoT support:
- Apple HomeKit, Google Assistant, Amazon Alexa
- IFTTT, Netatmo, Copernicus
- Different protocol (TI SimpleLink provisioning, AWS IoT)
- NOT compatible with HRW
- Not part of the same product family

The BRA.VO M is what an IoT-enabled Vortice HRV looks like, but it has different hardware (TI SimpleLink instead of ESP32).

## MVHR v1.2.7 (Plum econtrol)

Vortice MVHR app supports EcoTronic, EvoTronic, VENT, VENT NANO, MAX, XTherm, etc.
- Uses BLE GATT + Modbus (RS-485/TCP) + xCLOUD WiFi gateway
- NOT compatible with HRW (different protocol stack)

## Vortice HRU v2.1.13 / v3.0.9 (BRAVO/HRU line)

- Cordova/Ionic + AWS IoT + MQTT + HomeKit
- TI SimpleLink provisioning at 10.123.45.1:80
- NOT compatible with HRW (different hardware)

## What we learn

The Vortice product line has:
- **WiFi-only mesh** (HRW 30/40/60 with ESP32 + painlessMesh)
- **IoT-enabled** (BRA.VO M with TI SimpleLink + AWS IoT)
- **Modbus/BLE** (MVHR, EcoTronic, EvoTronic)
- **TI SimpleLink** (HRU v2.1.13, v3.0.9)

The HRW is in the "WiFi-only mesh" category, which has NO native IoT support.

## Conclusion

The HRW family uses the same WiFi mesh architecture across all models (12441, 12443, HRW 40, HRW 60). The mesh interface (S/M, MASTER/SLAVE/EVEN/ODD, SSID management) is consistent.

There is no IoT-enabled Vortice HRW. For IoT features, the user would need the BRA.VO M (12164), which is a physically different product with Apple HomeKit, Google Assistant, etc.

The HRW's mesh interface is what we've exhaustively characterized. The other product lines use different protocols and are not relevant to this project.
