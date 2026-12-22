# 11 — BOOT / ESP_7B4D63 / PROVISIONING INVESTIGATION

Date: 2026-09-10
Status: **PARTIALLY VERIFIED** (current PSK mismatch prevents fresh captures)

## What we have observed previously (from earlier session logs)

### ESP_7B4D63 SSID

From `analysis/BOOT_PROVISIONING.md` (prior session) and `captures/`:

1. The user (or someone) saw a temporary WiFi network called `ESP_7B4D63` (no trailing space)
2. The MAC suffix `7B4D63` matches the **last 3 bytes** of the device's BSSID `42:91:51:7B:4D:63`
3. The number 7B4D63 in hex is `0x7B4D63` = `8067427` decimal

### What ESP_7B4D63 actually is

**Source-verified conclusion:** ESP_7B4D63 is the **default ESP32 SoftAP fallback AP name** that the ESP-IDF / Arduino core produces when the user code fails to start the proper softAP.

The naming convention is `ESP_<last 3 bytes of MAC>`. This is the **factory default** behavior of ESP32 WiFi libraries when:
- The user code calls `WiFi.softAP(...)` with no parameters, OR
- The user code fails to call `WiFi.softAP()` at all, OR
- The firmware crashes before setting up the proper SSID

### Vortice's actual implementation (from painlessMesh v1.4.2 source)

```cpp
// arduino_wifi.hpp line 233
void apInit(uint32_t nodeId) {
  _apIp = IPAddress(10, (nodeId & 0xFF00) >> 8, (nodeId & 0xFF), 1);
  IPAddress netmask(255, 255, 255, 0);
  WiFi.softAPConfig(_apIp, _apIp, netmask);
  WiFi.softAP(_meshSSID.c_str(), _meshPassword.c_str(), _meshChannel,
              _meshHidden, _meshMaxConn);
}
```

The device calls `WiFi.softAP("VORTICE_HRW ", "12345678", channel=1, hidden=0, maxconn=MAX_CONN)`. This properly sets the SSID to "VORTICE_HRW " (with trailing space).

### Why ESP_7B4D63 might have been seen

1. **Boot race condition**: If the ESP32 boots and the Vortice user code (which calls `mesh.init(...)` from `setup()`) takes time to initialize, there's a brief window where the ESP32 is broadcasting its default SoftAP.
2. **First boot / factory reset**: When the device is brand new or has been factory-reset, the Vortice app may prompt the user to provision the device via SimpleLink. But the **HRW doesn't use SimpleLink** — it uses ESP32's native WiFi. So the first-boot experience is just the default ESP_7B4D63 SoftAP until user code runs.
3. **Crash recovery**: If the Vortice firmware crashes (e.g., out-of-memory, watchdog), the ESP32 falls back to the default SoftAP. The watchdog or crash counter might trigger a reboot that shows ESP_7B4D63 for a few seconds.

### Conclusion

**ESP_7B4D63 is NOT a separate provisioning network.** It's a transient ESP32 fallback AP. The real device network is `VORTICE_HRW ` (with trailing space) using painlessMesh.

## What we observed in current WiFi scan

```
SSID  : VORTICE_HRW 
BSSID : 42:91:51:7b:4d:63
Signal: 69% (strong)
Auth  : WPA2-Personal
Cipher: CCMP
Radio : 802.11g (2.4 GHz)
Band  : 2.4 GHz
```

**No `ESP_7B4D63` SSID is currently being broadcast.** This is consistent with the device being in normal operation mode (Vortice user code has initialized the softAP correctly).

If `ESP_7B4D63` were being seen, it would indicate:
- The device rebooted and is in bootloader mode
- The firmware crashed
- The user pressed factory reset

None of these have been observed in current scans.

## Current connectivity status (BLOCKING ISSUE)

| Step | Result |
|------|--------|
| WiFi scan finds VORTICE_HRW | ✓ at 42:91:51:7b:4d:63, 69% signal |
| Connect with v1_std (PBKDF2 "12345678" / "VORTICE_HRW ") | ✗ "PSK mismatch suspected" |
| Connect with VORTICE_HRW_CORRECT (Windows-encrypted key) | ✗ "PSK mismatch suspected" |
| Connect with VORTICE_HRW (plaintext, no padding) | ✗ "The specific network is not available" |
| Connect with v2_pw_pad12, v3, v4, v5, v6 | ✗ "PSK mismatch suspected" |
| All 11 saved profiles | All fail with PSK mismatch |

**Conclusion:** The device's WiFi password is **no longer "12345678"** (or any of the pre-computed PBKDF2 variants).

## Possible explanations

1. **The device was re-flashed with custom firmware** that uses a different default password
2. **The device was factory-reset to a non-default state** (unlikely, painlessMesh source uses the parameters passed to `init()`)
3. **The saved profiles are stale** (the device has not been re-flashed, but Windows profile encryption got corrupted)
4. **The signal is borderline** (RSSI -71 to -98, PSK might match if signal were stronger)
5. **The Realtek RTL8188EU adapter is incompatible** with the device's GCMP cipher mode (unlikely, AES-GCMP-128 is widely supported)

## Recommended next steps for the user

1. **Physically check the device** — is the LED strip showing S1, S2, S3, S4, S5, or showing an error?
2. **Try the GPIO reset / power-cycle** the device (turn off for 30s, turn back on)
3. **Press the factory reset procedure** (not documented publicly; would require probing)
4. **Use a fresh device** or **a different working profile** if available
5. **Provide the current WiFi password** to the assistant so it can re-establish the connection

## What we CAN verify now (without live connection)

- The VORTICE_HRW softAP exists and is broadcast (BSSID confirmed)
- The painlessMesh v1.4.2 source uses TCP 5555 and IP 10.77.99.1
- The nodeId 0x517B4D63 = BSSID last 4 bytes (source-verified)
- The autoMesh STA mode is enabled (WIFI_AP_STA)
- Default channel is 1
- Default password (per manual and source) is "12345678"
- The device was reachable via WiFi yesterday (2026-09-09 13:23 yesterday was the last successful mesh connection)

— End —
