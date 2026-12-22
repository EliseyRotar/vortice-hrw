# 05 — MASTER / SLAVE ANALYSIS

**Date:** 2026-09-10
**Status:** MANUAL + HYPOTHESIS. Live test requires physical buttons.

## What the official manual documents

From `analysis/manual_wifi_pages.txt` (cod. 5.671.084.784, English section):

### Set MASTER:
1. Press SPEED + MODE + FUNCTION simultaneously
2. Press in sequence: MODE - MODE - SPEED - SPEED - FUNCTION - FUNCTION
3. Press the MODE button within 20 sec
4. All speed LEDs blink briefly

### Set SLAVE:
1. Press SPEED + MODE + FUNCTION simultaneously
2. Press in sequence: MODE - MODE - SPEED - SPEED - FUNCTION - FUNCTION
3. Press the SPEED button within 20 sec
4. All speed LEDs blink briefly

### Notes:
- "In a specific network only one unit must be set as MASTER. The other units must be set as SLAVE."
- "The machines are set as SLAVE by factory default."

## Current device state

- Device is in factory default state (SLAVE)
- SSID is `VORTICE_HRW ` (not unique `VOR_XXXXXXXX`)
- The device has not been through the "Set MASTER" programming sequence

## Hypothesis: what happens at the network level

Three possible implementations:

### A) Pure local EEPROM (HYPOTHESIS, most likely)
- MASTER/SLAVE bit stored in EEPROM
- Affects only local WiFi configuration
- No mesh application-layer traffic
- No NODE_SYNC field change

### B) painlessMesh root/non-root distinction (POSSIBLE)
- MASTER = `setRoot(true)` 
- SLAVE = no root
- NODE_SYNC would include `root: true/false` field
- **But we never observed a `root` field in 615+ device-originated NODE_SYNC messages**

### C) Custom mesh management (UNLIKELY)
- Vortice implements a custom mesh management protocol
- No such protocol is documented in painlessMesh source
- No custom packet types observed

**Evidence favors A**: The device never includes a `root` field in NODE_SYNC, which is what `setRoot(true)` would produce. So the device is either (a) calling setRoot(false) or (b) not calling setRoot at all. Either way, the device is not currently a mesh root.

## Live test: can we detect MASTER/SLAVE from the mesh?

**Current observation: NO.**

- Device is currently SLAVE (factory default, confirmed by SSID)
- Subs[] array shows 1-2 child nodeIds (our test software nodes)
- No `root` field
- No `master` field
- No `slave` field
- No SLAVE/MASTER/role indicator in any packet

**If we set the device to MASTER, the predicted mesh effects:**

1. **WiFi SSID changes** from `VORTICE_HRW ` to `VOR_<8 hex digits>` (derived from device's MAC last 4 bytes)
2. **All connections drop** (SSID change = WiFi layer change)
3. **No new mesh management packets** before/after the change
4. **Device's role indicator absent** — there is no way to detect "this device is MASTER" from a software node connecting to it after the change

## Cross-references

- `analysis/manual_wifi_pages.txt` line 168-194: complete MASTER/SLAVE/EVEN/ODD sequences
- `research/painlessmesh_v1.4.2/mesh.hpp:88`: `setRoot(bool on = true) { this->root = on; }` — would add `root: true` to NODE_SYNC
- `analysis/04_MESH_MANAGEMENT_CAPTURE.md`: confirmed device never sets `root`

## Conclusion

**MASTER/SLAVE is local-only at the mesh application layer.**

**L0 (documented):** MASTER/SLAVE is a physical button programming operation.

**L1 (observed):** Device is in SLAVE state (factory default), confirmed by SSID.

**L2 (rejected):** No network-visible indicator of MASTER/SLAVE state. The device's NODE_SYNC never includes any role field, and the device does not call `setRoot()`.

**L3 (rejected):** No way to remotely set MASTER/SLAVE via the mesh.

**HUMAN ACTION REQUIRED to confirm:**
1. Press the documented MASTER sequence on the device
2. Capture WiFi scan for new `VOR_XXXXXXXX` SSID
3. Try connecting to the new SSID
4. Observe device's NODE_SYNC (does it now have `root: true`?)

**PREDICTED outcome of human test:**
- New `VOR_<8 hex digits>` SSID appears
- No `root: true` in NODE_SYNC (Vortice likely uses EEPROM, not setRoot)
- The "MASTER" role is therefore only meaningful for SSID hosting, not for mesh management

— End —
