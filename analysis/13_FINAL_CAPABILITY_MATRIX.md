# 13 — FINAL CAPABILITY MATRIX (SESSION 6)

Date: 2026-09-09
Legend: DOCUMENTED / OBSERVED / EXPERIMENTALLY VERIFIED / SOURCE VERIFIED /
INFERRED / HYPOTHESIS / UNKNOWN / UNSUPPORTED

| Feature | Documented | Physical | IR | HRW mesh | VORTICE HRU app | VorticeNET | Readable | Writable | Local | Cloud | Confidence |
|---------|-----------|----------|-----|----------|-----------------|------------|----------|----------|-------|-------|------------|
| Power | YES | YES | YES | NO | NO (HRW absent) | unknown | PARTIAL (power-ON S+M) | NO | YES | NO | VERY HIGH |
| Speed | YES | YES | YES | S1-S5 (VERIFIED) | NO | unknown | PARTIAL | YES | YES | NO | VERY HIGH |
| Mode | YES | YES | YES | M0-M3 (VERIFIED) | NO | unknown | PARTIAL | YES | YES | NO | VERY HIGH |
| Auto Night | YES | YES | YES | NO | NO | unknown | NO | NO | YES | NO | VERY HIGH |
| Auto HR% | YES | YES | YES | NO | NO | unknown | NO | NO | YES | NO | VERY HIGH |
| Auto Comfort | YES | YES | YES | NO | NO | unknown | NO | NO | YES | NO | VERY HIGH |
| Timed Boost | YES | YES | YES | NO (deactivation HYPOTHESIS) | NO | unknown | NO | NO | YES | NO | HIGH |
| Humidity threshold | YES | YES | YES | NO | NO | unknown | NO | NO | YES | NO | VERY HIGH |
| Temperature | YES (HCS) | YES | NO | NO | NO (app has temp for BRAVO only) | unknown | NO | NO | YES | NO | VERY HIGH |
| Humidity | YES (HCS) | YES | NO | NO | NO (app has hcs for BRAVO only) | unknown | NO | NO | YES | NO | VERY HIGH |
| Ambient light | YES (HCS) | YES | NO | NO | NO | unknown | NO | NO | YES | NO | VERY HIGH |
| Filter state | YES | YES | YES (LCD) | NO | NO (cloud flag for BRAVO/HRU) | unknown | NO | NO | YES | NO | HIGH |
| Filter reset | YES | YES | programming | NO | NO (cloud API, other products) | unknown | NO | NO | YES | NO | HIGH |
| MASTER/SLAVE | YES | YES | no | NO | NO | unknown | NO | NO | YES | NO | HIGH |
| EVEN/ODD | YES | YES | no | NO | NO | unknown | NO | NO | YES | NO | HIGH |
| SSID | YES | YES | no | NO (network-level observable) | NO | unknown | NO | NO | YES | NO | HIGH |
| Cycle time | YES | YES | no | NO | NO | unknown | NO | NO | YES | NO | HIGH |
| Schedules | NO | NO | NO | NO | YES (cloud scenarios, other products) | unknown | NO | NO | NO | YES | VERY HIGH |
| Diagnostics | NO | NO | NO | mesh-level only | NO (cloud state) | unknown | PARTIAL | NO | YES | NO | HIGH |
| Firmware version | NO | NO | NO | NO | NO (hello returns it for BRAVO) | unknown | NO | NO | YES | NO | VERY HIGH |
| Firmware update | NO | NO | NO | NO (OTA not implemented) | NO (force-update is cloud, other products) | unknown | NO | NO | NO | NO | VERY HIGH |
| Provisioning | NO | NO | NO | NO | YES (TI SimpleLink, BRAVO only) | unknown | NO | NO | YES | NO | VERY HIGH |
| Topology | YES | YES | no | YES (type 5/6) | NO | unknown | YES | NO | YES | NO | VERY HIGH |
| Mesh time | YES | YES | no | YES (type 4) | NO | unknown | YES | NO | YES | NO | VERY HIGH |

## Key session-6 conclusions

1. VORTICE HRU app: NO HRW support (zero identifiers in both versions)
2. App provisioning = TI SimpleLink (BRAVO silicon), incompatible with HRW ESP32
3. App telemetry = cloud MQTT (BRAVO/HRU-NETI), no HRW path
4. VorticeNET: no artifact exists, nothing to analyze
5. HRW capability surface UNCHANGED: S/M control + state broadcasts only
