# 19 — FINAL CAPABILITY MATRIX (Session 12 Forensic Audit)

**Date:** 2026-09-10
**Status:** Definitive capability matrix. All evidence levels classified.

## Capability levels

- **L0:** Documented physical function only
- **L1:** Physically observed (user-confirmed or sensor-detected)
- **L2:** Device → software observed (broadcast/readable)
- **L3:** Software → device experimentally verified (control)
- **L4:** Software control + software readback
- **L5:** Software control + readback + persistence/configuration

## Final matrix

| Feature | DOC | PHYS | IR | D→S | S→D | READ | WRITE | PERSIST | 2-UNIT | LEVEL | CONF | EVIDENCE |
|---------|-----|------|----|----|-----|------|-------|---------|--------|-------|------|----------|
| Power ON (mains) | ✓ | ✓ | ✗ | S+M | ✗ | L2 | L0 | ✓EEP | n/a | L2 | OBS | session 4/5 |
| Power OFF / Standby | ✓ | ✓ | ✓ | ✗ | ✗ | L0 | L0 | ✗ | n/a | L0 | OBS | session 4/5 |
| Speed S1-S5 (state) | ✓ | ✓ | ✓ | S1-S5 | ✗ | L2 | L0 | ✓EEP | n/a | L2 | OBS | 195 msgs |
| Speed S1-S5 (control) | ✗ | ✗ | n/a | n/a | **REJECTED** | n/a | **REJECTED** | n/a | UNK | **L0** | **REJ** | 10+ tests |
| Mode M0-M3 (state) | ✓ | ✓ | ✓ | M0-M3 | ✗ | L2 | L0 | ✓EEP | n/a | L2 | OBS | 195 msgs |
| Mode M0-M3 (control) | ✗ | ✗ | n/a | n/a | **REJECTED** | n/a | **REJECTED** | n/a | UNK | **L0** | **REJ** | 10+ tests |
| Auto Night enable | ✓ | ✓ | ✓ | ✗ | ✗ | L0 | L0 | ✓EEP | n/a | L0 | OBS | light test |
| Auto Night (sensor→S) | ✓ | ✓ | n/a | ✗ | ✗ | L0 | n/a | n/a | n/a | L0 | OBS | 0 light msgs |
| Auto HR% enable | ✓ | ✓ | ✓ | ✗ | ✗ | L0 | L0 | ✓EEP | n/a | L0 | DOC | not tested |
| Auto HR% (RH→M2+S5) | ✓ | ✓ | n/a | (S+M) | ✗ | L0 | L0 | n/a | n/a | L0 | INF | not tested |
| Auto Comfort | ✓ | ✓ | ✗ | ✗ | ✗ | L0 | L0 | ✓EEP | n/a | L0 | DOC | not testable |
| Timed Boost (activate) | ✓ | ✓ | ✓ | (S5?) | ✗ | L0 | L0 | ✗ | n/a | L0 | INF | not tested |
| Timed Boost (expiry) | ✓ | ✓ | ✗ | (S?) | ✗ | L0 | L0 | ✗ | n/a | L0 | HYP | not tested |
| Humidity threshold (60/75/90) | ✓ | ✗ | ✓ | ✗ | ✗ | L0 | L0 | ✓EEP | n/a | L0 | DOC | not tested |
| Temperature value | ✓ | ✓ | n/a | ✗ | ✗ | L0 | n/a | n/a | n/a | L0 | OBS | 0 sensor msgs |
| Humidity value | ✓ | ✓ | n/a | ✗ | ✗ | L0 | n/a | n/a | n/a | L0 | OBS | 0 sensor msgs |
| Ambient light value | ✓ | ✓ | n/a | ✗ | ✗ | L0 | n/a | n/a | n/a | L0 | OBS | 0 sensor msgs |
| Filter timer (90/180/365) | ✓ | ✗ | ✓ | ✗ | ✗ | L0 | L0 | ✓EEP | n/a | L0 | DOC | not tested |
| Filter saturation (LED) | ✓ | ✓ | ✗ | ✗ | ✗ | L0 | L0 | ✗ | n/a | L0 | OBS | physical LED |
| Filter reset | ✓ | ✗ | ✓ | ✗ | ✗ | L0 | L0 | ✓EEP | n/a | L0 | DOC | not tested |
| MASTER | ✓ | ✓ | ✗ | (none) | ✗ | L0 | L0 | ✓EEP | ✓ | L0 | INF | not tested |
| SLAVE | ✓ | ✓ | ✗ | (none) | ✗ | L0 | L0 | ✓EEP | ✓ | L0 | OBS | current state |
| EVEN | ✓ | ✓ | ✗ | (none) | ✗ | L0 | L0 | ✓EEP | ✓ | L0 | INF | not tested |
| ODD | ✓ | ✓ | ✗ | (none) | ✗ | L0 | L0 | ✓EEP | ✓ | L0 | INF | not tested |
| SSID (current value) | ✓ | ✓ | ✗ | ✗ | ✗ | L2 | L0 | ✓EEP | n/a | L2 | OBS | WiFi scan |
| SSID change | ✓ | ✓ | ✗ | ✗ | ✗ | n/a | L0 | ✓EEP | n/a | L0 | DOC | not tested |
| SSID reset (local/global) | ✓ | ✓ | ✗ | ✗ | ✗ | n/a | L0 | ✓EEP | n/a | L0 | DOC | not tested |
| Programming mode | ✓ | ✓ | ✗ | ✗ | ✗ | L0 | L0 | ✗ | n/a | L0 | DOC | not tested |
| Remote I/O 1 (contact) | ✓ | n/a | n/a | ✗ | ✗ | L0 | L0 | ✗ | n/a | L0 | DOC | hardware |
| Mesh topology (subs) | n/a | n/a | n/a | L2 | (L2) | L2 | L2 | ✗ | ✓ | L2 | OBS | NODE_SYNC |
| Mesh time | n/a | n/a | n/a | L2 | L2 | L2 | L2 | ✗ | n/a | L2 | OBS | TIME_SYNC |
| Mesh root indicator | ✗ | ✗ | ✗ | ✗ | ✗ | L0 | n/a | n/a | n/a | L0 | OBS | never set |
| Firmware version | ✓ | n/a | n/a | ✗ | ✗ | L0 | n/a | ✓EEP | n/a | L0 | DOC | never broadcast |
| OTA firmware update | ✗ | ✗ | ✗ | ✗ | ✗ | n/a | L0 | n/a | n/a | L0 | SRC | initOTA not called |

Legend:
- DOC: documented in manual
- PHYS: physical button exists
- IR: IR remote control exists
- D→S: device → software (broadcast direction)
- S→D: software → device (control direction)
- EEP: stored in EEPROM
- OBS: observed
- INF: inferred
- HYP: hypothesis
- SRC: source-verified
- REJ: rejected

## Maximum software capability: L2 (read-only)

| Capability | Level | Verified |
|------------|-------|----------|
| Read current speed (S1-S5) | L2 | 195 messages |
| Read current mode (M0-M3) | L2 | 195 messages |
| Read mesh topology | L2 | 615+ messages |
| Read mesh time | L2 | 1,454 messages |
| Read connection state | L2 | TCP 5555 |
| Read WiFi network info | L2 | WiFi scan |
| Join mesh as new node | L2 | 10+ successful joins |
| Send S/M to device | L0 | 0/10 tests |
| Read sensor values | L0 | 0 sensor msgs in 6+ hours |
| Set any configuration | L0 | 0 config msgs |
| Update firmware | L0 | no OTA |

## What's NOT available from software

- **Control** of any function (10+ tests, 0 responses)
- **Sensor data** (6+ hours, 0 sensor msgs)
- **Configuration** (no MASTER/SLAVE/SSID/threshold traffic)
- **Firmware version** (never broadcast)
- **OTA updates** (no OTA plugin enabled)
- **Power control** (no power messages)
- **Filter state** (no filter traffic)
- **Distinguishing MASTER/SLAVE/EVEN/ODD** at network level

## What CAN be observed (L2)

- Current speed (S1-S5)
- Current mode (M0-M3)
- Mesh topology (subs[])
- Mesh time offset
- Connection state
- WiFi SSID, BSSID, channel

## What CANNOT be observed (L0)

- All configuration (MASTER/SLAVE/EVEN/ODD/SSID/programming)
- All AUTO functions
- All sensor values
- Filter state, filter timer
- Firmware version
- Uptime
- Power state (standby silent)

## What's UNKNOWN (requires second unit or human action)

- Whether a second real HRW would apply S/M (most critical unknown)
- Whether MASTER/SLAVE affects network behavior
- Whether EVEN/ODD causes network coordination
- Whether SSID change produces mesh traffic
- Whether programming mode produces mesh traffic
- Whether TIMED BOOST expiry broadcasts
- Whether AUTO HR% trigger broadcasts

## Strongest current statement

> "External software nodes cannot make the single tested Vortice 12443 HRW act on received S/M. The mesh interface provides read-only observability (L2) of the current S/M state, mesh topology, and mesh time. Configuration, sensor data, and firmware version are not exposed. A second physical HRW unit might interpret S/M differently, but this cannot be tested with the available equipment."
