# 07 — SSID MANAGEMENT ANALYSIS

**Date:** 2026-09-10
**Status:** MANUAL + LIVE OBSERVATION.

## What the official manual documents

### Set unique SSID (on MASTER unit):
1. Press SPEED + MODE + FUNCTION simultaneously on the MASTER
2. Press in sequence: MODE - MODE - SPEED - SPEED - MODE - MODE
3. Press the SPEED button within 20 sec
4. All speed LEDs blink briefly to indicate SSID = VOR_XXXXXXXX has been set on EACH SINGLE UNIT IN THE NETWORK

### Reset mesh SSID globally (all units):
1. Press SPEED + MODE + FUNCTION simultaneously
2. Press in sequence: MODE - SPEED - FUNCTION - MODE - SPEED - FUNCTION
3. Press the MODE button within 20 sec
4. All speed LEDs blink to indicate SSID = VORTICE_HRW (default) FOR ALL UNITS

### Reset mesh SSID locally (single SLAVE):
1. Press SPEED + MODE + FUNCTION simultaneously on the SLAVE
2. Press in sequence: MODE - MODE - SPEED - SPEED - MODE - MODE
3. Press the SPEED button within 20 sec
4. All speed LEDs blink to indicate SSID = VORTICE_HRW (default) FOR THE SINGLE UNIT ONLY

## SSID generation algorithm (DOCUMENTED + VERIFIABLE)

From manual:
> "The last 4 hexadecimal digits of the MAC Address (UAA = Unique Address Assignment) of the master unit are used to generate the unique SSID of the network: VOR_XXXXXXXX (e.g. VOR_34F5E4E7)"

For our device's BSSID `42:91:51:7b:4d:63`:
- Last 4 bytes = `7b:4d:63` (only 3 bytes used?) or `51:7b:4d:63` (4 bytes)?
- Manual says "last 4 hexadecimal digits" — 4 hex digits = 2 bytes

But the format `VOR_XXXXXXXX` is 8 hex chars = 4 bytes. The manual example is `VOR_34F5E4E7` = 8 hex chars.

The most likely algorithm: `VOR_` + last 4 bytes of MAC in hex (uppercase):
- For BSSID `42:91:51:7b:4d:63`: `VOR_517B4D63`

The "last 4 hexadecimal digits" wording is ambiguous but the format `XXXXXXXX` (8 hex) matches 4 bytes.

## Current SSID observation (LIVE)

`netsh wlan show networks mode=bssid`:
```
SSID 1 : VORTICE_HRW 
  BSSID 1 : 42:91:51:7b:4d:63  (signal 48%)
  BSSID 2 : 42:91:51:7b:4d:63  (signal 0%)  [same BSSID, Windows quirk]
```

**Only `VORTICE_HRW ` is visible. No `VOR_XXXXXXXX` SSID.**

The device has NOT been configured as MASTER. It is in default SLAVE state with the factory default SSID.

## What SSID management does (per manual)

1. **Set unique SSID**: All units in the network now broadcast a unique SSID derived from the MASTER's MAC. Each unit uses the SAME SSID (not different SSIDs per unit).
2. **Global reset**: All units revert to broadcasting `VORTICE_HRW ` (default).
3. **Local reset**: Only the current unit reverts to broadcasting `VORTICE_HRW `.

## Implementation hypothesis (HYPOTHESIS)

When the user triggers "Set unique SSID", the device firmware calls:
```cpp
WiFi.softAP(uniqueSSID, "12345678    ", channel, hidden, maxconn);
```

This is a **WiFi-layer operation**, not a mesh application operation. After the softAP reconfiguration:
- The new SSID is broadcast
- All existing TCP connections to TCP 5555 drop (because WiFi layer changed)
- Clients need to reconnect to the new SSID
- Then the mesh handshake restarts

**No mesh application-layer traffic precedes, accompanies, or follows the SSID change.** The SSID change is a pure WiFi/AP operation.

## Live test feasibility

**Requires human physical action.**

To test "Set unique SSID":
1. Currently device is SLAVE. Set device as MASTER first.
2. Then perform the unique SSID sequence.
3. Capture WiFi scan — new `VOR_<8 hex>` SSID should appear.
4. Reconnect to the new SSID.
5. Check that the new SSID persists across reboots.

To test "Local SSID reset":
1. Perform the sequence.
2. SSID should revert to `VORTICE_HRW `.
3. Reconnect.

To test "Global SSID reset":
1. Requires 2+ units
2. All units revert to `VORTICE_HRW `
3. Cannot be safely tested with 1 unit

## Cross-references

- `analysis/manual_wifi_pages.txt` line 196-256: complete SSID management section
- `research/painlessmesh_v1.4.2/arduino_wifi.hpp:39`: `void init(TSTRING ssid, TSTRING password, ...)` — softAP config happens here
- `analysis/13_BOOT_NETWORK.md`: ESP_7B4D63 source-verified as default ESP32 fallback

## Conclusion

**SSID management is WiFi-layer only, not mesh-layer.**

**L0 (documented):** SSID management is a physical button programming operation.

**L1 (observed):** Device is in default state with `VORTICE_HRW ` SSID. No `VOR_` SSID detected.

**L2 (rejected):** No mesh application-layer traffic for SSID changes. SSID is a WiFi configuration, not a mesh message.

**L3 (rejected):** No way to remotely set SSID via the mesh.

**L2 (read-only):** Current SSID is readable via WiFi scan (`netsh wlan show networks`).

**HUMAN ACTION REQUIRED to confirm:**
1. Trigger the SSID change sequence
2. Observe WiFi scan before/after
3. Confirm new SSID appears and is unique

**PREDICTED outcome of human test:**
- New `VOR_<8 hex>` SSID appears
- All TCP connections drop (need to reconnect)
- No new mesh messages (no `ssid_changed` packet)
- The password may or may not be reset (manual is unclear; current value `12345678    ` is the default)

— End —
