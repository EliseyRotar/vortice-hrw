# 12 — BOOT ANALYSIS

**Date:** 2026-09-10
**Status:** Source-verified ESP32 default. Live boot capture NOT performed in this session.

## What painlessMesh v1.4.2 does on boot

From `arduino_wifi.hpp`:

```cpp
void init(TSTRING ssid, TSTRING password, uint16_t port = 5555, ...) {
  ...
  WiFi.mode(connectMode);  // WIFI_AP_STA
  _meshSSID = ssid;
  _meshPassword = password;
  ...
  WiFi.softAP(_meshSSID.c_str(), _meshPassword.c_str(), _meshChannel,
              _meshHidden, _meshMaxConn);
}
```

The mesh starts the softAP with the user-supplied SSID immediately. There is no `ESP_` fallback in painlessMesh itself.

## ESP_ prefix source

The `ESP_<last 3 bytes>` naming is the **ESP32 Arduino WiFi library's default** when `WiFi.softAP()` is called with an EMPTY SSID:

```cpp
WiFi.softAP("");  // empty SSID -> ESP_<last 3 bytes of MAC>
```

But painlessMesh always passes a non-empty SSID, so this should never trigger under normal operation.

## When ESP_7B4D63 could appear (HYPOTHESIS)

- First boot with empty/corrupted NVS
- Recovery from firmware crash
- Bootloader before main app loads
- A separate "recovery mode" in Vortice firmware (unconfirmed)

## Current observation

In all Wi-Fi scans during this session:
- Only `VORTICE_HRW ` is visible (single BSSID 42:91:51:7b:4d:63)
- No `ESP_7B4D63` SSID observed
- The device is in normal operating mode

This means:
- The device is NOT in first-boot or recovery mode
- The NVS is intact
- The configured SSID is being used

## Previous ESP_7B4D63 observation (from earlier sessions)

A previous session reported observing `ESP_7B4D63`. This was:
- Brief, unconfirmed
- Possibly during a power cycle
- Never re-captured
- Possibly a transient during ESP32 boot

## Live boot capture (REQUIRES HUMAN + POWER CYCLE)

To definitively determine boot behavior:

1. **Baseline**: ensure device is running, capture WiFi scan and mesh traffic
2. **Pull mains power** (or unplug)
3. **Restore mains power**
4. **IMMEDIATELY (within 1 second) start WiFi scanning** with high frequency
5. **Capture scan output** for the next 30 seconds
6. **Look for:**
   - `ESP_7B4D63` SSID (transient provisioning AP)
   - The `VORTICE_HRW ` SSID (normal)
   - Any other Vortice-related SSID
   - DHCP leases
   - TCP connections
   - mDNS queries
   - HTTP responses

**Expected: A brief flash of `ESP_7B4D63` during boot (if at all), then it disappears once the device's full firmware takes over.**

**Alternative: The device may go DIRECTLY to `VORTICE_HRW ` without showing `ESP_7B4D63` if the Vortice firmware handles boot correctly.**

## What we can say now

**L1 (observed):** The device currently shows only `VORTICE_HRW ` (BSSID 42:91:51:7b:4d:63). No `ESP_` SSID is visible.

**L2 (inferred):** The Vortice firmware has no HTTP server, mDNS, or other provisioning service on the softAP. The only network service is TCP 5555 (painlessMesh).

**L2 (inferred from source):** If the Vortice firmware's NVS config is corrupted or first-boot, the device may briefly show `ESP_7B4D63` before transitioning to the configured SSID.

**UNCONFIRMED:** Whether `ESP_7B4D63` actually appears during boot. Requires physical power cycle to verify.

## Cross-references

- `research/painlessmesh_v1.4.2/arduino_wifi.hpp:39`: softAP init
- `analysis/13_BOOT_NETWORK.md` (session 10)
- `analysis/11_BOOT_PROVISIONING.md` (session 8)
- `analysis/manual_wifi_pages.txt`: device's SSID is `VORTICE_HRW` by default

## Conclusion

**Boot behavior: not exhaustively tested due to power cycle requirement.**

**L0 (documented):** The device has a default SSID `VORTICE_HRW ` and password `12345678    ` (12 bytes).

**L1 (observed):** Device is in normal operating mode with `VORTICE_HRW ` visible.

**L2 (source-verified):** painlessMesh v1.4.2 does not implement an `ESP_` fallback. The device uses the configured SSID directly.

**UNCONFIRMED:** Whether `ESP_7B4D63` actually appears during boot. Requires physical power cycle.

— End —
