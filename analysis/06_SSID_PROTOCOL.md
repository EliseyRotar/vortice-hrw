# 06 — SSID PROTOCOL

Date: 2026-09-10
Status: Verified from manual + captured + observed in WiFi scan

## What the manual documents (Section 9.1)

### Default SSID
**SSID: "VORTICE_HRW " (12 bytes, trailing space, ASCII)**
**Password: "12345678" (8 bytes, ASCII, non-modifiable)**

### After configuration (SSID becomes unique)
**SSID: "VOR_XXXXXXXX" (8 hex digits derived from master MAC)**
- The XXXXXXXX is the **last 4 bytes of the MASTER's BSSID MAC address** (8 hex chars)
- Example: if master BSSID is `42:91:51:7B:34:F5:E4:E7`, the SSID is `VOR_34F5E4E7`

### Reset operations
- **Global SSID reset** (on any unit): all units revert to VORTICE_HRW
- **Local SSID reset** (on a SLAVE only): one unit reverts to VORTICE_HRW

## What we observed in current scan

```
SSID  : VORTICE_HRW        (12 bytes, with trailing space)
BSSID : 42:91:51:7b:4d:63
Auth  : WPA2-Personal
Cipher: CCMP (and AES-GCMP-128 in 4-way handshake)
Signal: 69%
Radio : 802.11g (2.4 GHz)
```

The device is currently in the **factory-default** state (SSID = VORTICE_HRW). Either:
- It was never configured with a unique SSID, OR
- The user performed a global or local SSID reset, OR
- It was factory-reset

## MAC-to-SSID relationship (per manual)

**If VOR_XXXXXXXX is active:**
- Take the last 4 bytes of the master's BSSID (in hex, big-endian)
- These become the 8 hex chars in the SSID
- Example: master BSSID `42:91:51:7B:34:F5:E4:E7` → SSID `VOR_34F5E4E7`

**Current device:**
- BSSID = 42:91:51:7b:4d:63
- Last 4 bytes = 51:7b:4d:63 = "517B4D63"
- **If a unique SSID was set with this device as MASTER, the SSID would be "VOR_517B4D63"**
- But it's still "VORTICE_HRW", so no unique SSID has been set yet

## How the password is handled

**Per manual**: "default password = 12345678, which cannot be changed."

**Source-verified** (`painlessMesh v1.4.2` arduino_wifi.hpp L238-239):
```cpp
WiFi.softAP(_meshSSID.c_str(), _meshPassword.c_str(), _meshChannel,
            _meshHidden, _meshMaxConn);
```

The device passes the password to `WiFi.softAP` which calls the underlying ESP32 WiFi driver. The PMK is computed by the WiFi driver (or by the user's code before calling `mesh.init()`).

The PSK is NOT changeable in the HRW MONO EVO family (unlike the BRAVO M which has a richer configuration model).

## Current PSK issue (session 8)

The user connected successfully 2 days ago. Now the connection fails with PSK mismatch on all 6+ pre-computed PSK variants:

| Variant | Passphrase | SSID | PBKDF2 result |
|---------|-----------|------|---------------|
| v1_std | 12345678 | "VORTICE_HRW " (padded) | 9ed56294... |
| v2_pw_pad12 | "12345678    " (padded) | "VORTICE_HRW " (padded) | 0167e3dd... |
| v3_ssid_nospace | 12345678 | "VORTICE_HRW" (no pad) | 0300b8f1... |
| v4_both_pad | "12345678    " | "VORTICE_HRW" | a21347eb... |
| v5_pw_pad16 | "12345678        " | "VORTICE_HRW " | 5754ee5a... |
| v6_pw_pad16_ssid_nospace | "12345678        " | "VORTICE_HRW" | 8d2a0b92... |

The device's actual PMK may have been changed via:
- A factory reset to a different default
- A firmware change
- An undocumented configuration change

**Recommendation:** Power-cycle the device. If still failing, hold down a specific button (factory reset, not publicly documented) for 10 seconds.

## Mesh-level SSID changes vs WiFi-level changes

- **WiFi layer SSID change** (e.g., VORTICE_HRW → VOR_517B4D63): all stations must disconnect and reconnect. The TCP 5555 connection is broken and re-established. painlessMesh handles this automatically (StationScan reconnects to the strongest known AP).

- **Application layer SSID change**: there is none. The device does not broadcast SSID changes over the mesh. The mesh is a peer-to-peer network; each device's AP SSID is locally configured.

— End —
