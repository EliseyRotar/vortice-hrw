# 10 — SENSOR TELEMETRY ANALYSIS

**Date:** 2026-09-10
**Status:** EXHAUSTIVE NEGATIVE EVIDENCE. No sensor values ever observed.

## What the HCS device has (DOCUMENTED)

From `analysis/manual_remote_pages.txt` (cod. 5.671.084.784):

- Humidity sensor (RH%)
- Temperature sensor (°C)
- Ambient light sensor (lux)
- Filter timer (90/180/365 days)
- Internal uptime counter
- Firmware version (in EEPROM)

## What the mesh has seen across all captures

Across 62 capture files, 10,771 messages, 615+ device-originated messages:

**Device-originated type 8 payloads**: ALL are exclusively S1-S5 or M0-M3.

**Zero payloads contain:**
- RH, humidity, %, lux, light
- TEMP, temperature, °C
- FILTER, FILTER_DAYS, FILTER_RESET
- UPTIME, BOOT_TIME
- VERSION, FW, FIRMWARE
- STATE, STATUS, INFO, CONFIG
- Any numeric value
- Any JSON-wrapped state object

## What this means

The Vortice firmware has the sensors but **does not broadcast their values over the mesh interface**.

## Conditional search

If the device broadcasts sensor values, it would likely be:
- On a state change (humidity crosses threshold, light changes significantly)
- Periodically (every N minutes)
- On query (which would require a query protocol — NONE exists)

**None of these have been observed:**
- No state-change broadcasts (only S/M on button/IR)
- No periodic sensor broadcasts (only S/M on state change)
- No query protocol (multiple fuzz tests, 0 responses)

## Light sensor differential test (session 4/5)

Specific test: AUTO NIGHT enabled, speed 3, light off/on cycles.

**Result: 0 mesh messages observed.**

The light sensor's effect (changing internal speed) is a local-only decision.

## Humidity test (NOT PERFORMED, would require environmental control)

The test was planned but not executed because:
- No way to safely raise ambient humidity above 75%
- The user cannot easily provide controlled humidity in their home

**HYPOTHESIS:** If humidity crosses 75%, device would change to S5+M2, which would broadcast as a normal S/M state change. The mesh would see "S5, M2" but would not know it was triggered by humidity.

## Temperature test (NOT PERFORMED, would require temperature change)

Similar to humidity. Cannot easily control ambient temperature.

## Implementation hypothesis

The Vortice firmware's sensor handling:
1. Reads sensor values via I2C/ADC
2. Stores in local variables
3. Compares against thresholds
4. Makes local decisions
5. **Does NOT call mesh.sendBroadcast() with sensor data**

The sensors are entirely internal. The mesh is only told about S/M state changes (which may be triggered by sensors or by buttons — indistinguishable).

## Cross-references

- `analysis/21_AUTOMATIC_TRANSITIONS.md` (session 10)
- `analysis/09_AUTOMATIC_TRANSITION_ANALYSIS.md` (session 11)
- `captures/light-test/` (session 4/5 light sensor differential)
- `captures/telemetry/raw_frames.log` (full 6+ hour capture)

## Conclusion

**Sensor telemetry over the mesh: UNOBSERVED in 6+ hours of capture, multiple sessions, and 615+ device-originated messages.**

**L0 (documented):** HCS device has RH, temperature, light sensors.

**L2 (rejected):** Sensor values are NEVER broadcast over the mesh.

**L3 (rejected):** No way to remotely read sensor values.

**Correct wording (per session 11 directive):**
> "Sensors are confirmed physically/documentationally, but telemetry over the software-observed mesh protocol remains unobserved."

This is NOT a claim that sensor telemetry is impossible. It is a strong negative evidence statement based on extensive observation.

## Future hypothesis

It is possible that:
- A different firmware version exposes sensor data
- A specific trigger condition (low battery, error state) would broadcast sensor data
- A different mesh protocol variant would include sensor data

But none of these have been observed in the current device's behavior.

— End —
