# 13 — BOOT AND PROVISIONING NETWORK (ESP_7B4D63)

**Date:** 2026-09-10
**Status:** Source-verified ESP32 default SoftAP naming. Live test not yet performed.

## painlessMesh source: ESP_ prefix (SOURCE VERIFIED)

From the painlessMesh v1.4.2 source, the softAP is configured with
the user-supplied SSID (defaulting to whatever the user passes).
There is NO automatic `ESP_<mac>` fallback in the library itself.

The `ESP_<mac>` naming convention is a feature of the ESP32 Arduino
WiFi library's `WiFi.softAP()` default behavior when no SSID is
provided. In painlessMesh's `init()`, the SSID is always provided
as a parameter, so the default ESP_ fallback is NOT triggered
during normal operation.

## When ESP_7B4D63 could appear (HYPOTHESIS)

The `ESP_7B4D63` SSID could appear if:
1. The device's EEPROM-stored WiFi config is corrupted
2. The device's first-time boot (no config stored)
3. The device is in a recovery/reset mode
4. The SSID parameter to WiFi.softAP() is empty

The pattern `ESP_<last 3 bytes of MAC>` is the default for
ESP32's `WiFi.softAP()` when called with an empty SSID. So
`ESP_7B4D63` would be the default fallback for our device.

## What we observed

In the Wi-Fi scans during session 8 + 10:
- `VORTICE_HRW ` is the ONLY Vortice SSID visible
- No `ESP_7B4D63` SSID is visible
- The device is in normal operating mode (configured softAP)

This means:
- The device is NOT in first-boot or recovery mode
- The WiFi config is intact
- No `ESP_` fallback has been triggered

## Live test (requires human + power cycle)

**HUMAN ACTION REQUIRED + POWER CYCLE:**

1. **Baseline:** ensure device is running, capture WiFi scan
2. **Power off the device** (pull mains)
3. **Power on the device** (restore mains)
4. **IMMEDIATELY (within 1 second of power-on) start WiFi scanning**
5. **Capture scan output** for the next 30 seconds
6. **Look for:**
   - `ESP_7B4D63` SSID (transient provisioning AP)
   - The VORTICE_HRW  SSID (normal)
   - Any other Vortice-related SSID

Expected: A brief flash of `ESP_7B4D63` during boot, then it
disappears once the device's full firmware takes over and configures
the proper softAP. The transient should be < 5 seconds.

Alternative: If the device's firmware is correctly written, it
may go DIRECTLY to VORTICE_HRW  without showing ESP_7B4D63.

## DHCP behavior on boot

When the device boots:
1. ESP32 WiFi initializes
2. softAP starts with configured SSID (or default ESP_)
3. DHCP server starts (if softAP is up)
4. Mesh task starts: scans for other nodes, sends NODE_SYNC

Our observed boot behavior (from the session 4/5 mains-cycle test):
- Device disappears from mesh (TCP 5555 closes)
- Reappears within 5-10 seconds
- Sends NODE_SYNC + TIME_SYNC to re-establish mesh
- Broadcasts S+M (state restore from EEPROM)

This is consistent with a normal boot sequence.

## What we have NOT observed

- The `ESP_7B4D63` SSID was reported in session 6/7 but never
  captured. It may have been a transient observation during a
  power cycle in the user's environment, not in our test setup.
- No HTTP server, mDNS, or other provisioning service was observed
  on 10.77.99.1:80
- The device has no documented provisioning flow (no WPS, no WPS2,
  no SmartConfig, no BluFi, no ESP-Touch)

## Conclusion

**L0 (documented):** ESP32's `WiFi.softAP()` defaults to `ESP_<last
3 bytes of MAC>` when called with empty SSID. The Vortice firmware
passes a proper SSID, so this default is not used during normal
operation.

**L1 (observed):** Device currently shows only `VORTICE_HRW `.
No `ESP_` SSID observed in any current scan.

**L2 (inferred):** If the Vortice firmware's EEPROM config is
corrupted or first-boot, the device may briefly show `ESP_7B4D63`
before transitioning to the configured SSID.

**L2 (inferred):** The Vortice firmware has no HTTP server, mDNS,
or other provisioning service on the softAP. The only network
service is TCP 5555 (painlessMesh).

**L3 (rejected):** No way to provision the device via the mesh.
Provisioning is a local physical-button operation (SSID/password
are fixed: `VORTICE_HRW ` / `12345678    `).

**UNCONFIRMED:** Whether `ESP_7B4D63` actually appears during boot.
Requires physical power cycle to verify.

— End —
