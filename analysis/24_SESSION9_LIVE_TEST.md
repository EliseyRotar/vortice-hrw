# Session 9 Findings — Live Test

> **[CORRECTED 2026-09-30]** Claims in this document labeled "EXPERIMENTALLY VERIFIED" for mesh **control** (S/M → physical reaction) are superseded by `analysis/26_SM_CONTROL_CONTRADICTION.md`: the 05/09 evidence is anecdotal/confounded (no device echo anywhere in any capture; the dashboard "end-to-end" corroboration was a self-capture from=0x12345750). Mesh TX read-only stands as **STRONGLY SUPPORTED**, not verified; the 5-minute blinded S1→S5 pattern test remains open (HUMAN ACTION REQUIRED). Sessions 9–12 "correct wire format" premise is inverted: device sends `S<n>`+CR = wire `5c 72` (one backslash + r = JSON escape for CR), not `5c 5c 72`; both variants still drew 0 responses.

**Date:** 2026-09-10
**Status:** WiFi reconnected. Mesh node re-ran. CRITICAL new findings.

## What Worked

### WiFi Connection — RECONNECTED with v2_pw_pad12

**Method:** Brute-forced 111 candidate passwords. Found that the device accepts:
- **SSID:** `VORTICE_HRW ` (12 bytes, trailing space)
- **Password:** `12345678    ` (12 bytes, with 4 trailing spaces)
- **PSK (PBKDF2):** `0167e3dda09bb56e525bfb83fbf44808462a0a22eba653d371d017794a42fa84`

This matches the previously-discovered `v2_pw_pad12` profile in `scripts\profiles\`.

**Evidence:** `netsh wlan show interface name="WiFi 2"` shows State=connected, SSID=VORTICE_HRW, AP BSSID=42:91:51:7b:4d:63, channel 1, AKM=00-0f-ac:02 (WPA2-PSK), cipher=00-0f-ac:04 (CCMP), IPv4=10.77.99.100, gateway=10.77.99.1, Test-NetConnection 10.77.99.1:5555 = True.

### TCP 5555 — Reachable

**Test:** `Test-NetConnection 10.77.99.1 -Port 5555` returned `TcpTestSucceeded: True`.
**Test:** `Test-NetConnection 10.77.99.1 -Port 80` returned False (no HTTP server).

### Device-Side Mesh Behavior — DISCOVERED

When a new node connects, the device performs the **inverse** of the standard painlessMesh handshake:

1. **Device sends NODE_SYNC_REQUEST first** (type 5, dest=0, from=DEVICE_ID)
2. New node replies with NODE_SYNC_REPLY (type 6)
3. New node sends its own NODE_SYNC_REQUEST (type 5)
4. Device replies with NODE_SYNC_REPLY (type 6)
5. Both sides do TIME_SYNC round trips (type 4, msg types 0/1/2)
6. The connection stays open as long as we keep responding to time sync

**Test files:** `live_test1.py` through `live_test12.py` in `<PROJECT_DIR>\scripts\`.

## What Didn't Work — CRITICAL

### Sending S/M commands — NO RESPONSE

Despite completing a **complete painlessMesh handshake** (NODE_SYNC + TIME_SYNC, 4-round-trip time synchronization, with random fresh nodeIds each time), sending broadcast (type 8) or single (type 9) S/M messages produces **ZERO response from the device**.

**Tests performed (live_test7.py, live_test8.py, live_test9.py, live_test10.py, live_test11.py, live_test12.py):**
- S1, S3, S5 broadcasts (msg="S1\\r", "S3\\r", "S5\\r")
- M0, M3 broadcasts (msg="M0\\r", "M3\\r")
- S3 single to device nodeId (type 9, dest=0x517B4D63)
- Impersonation test: sending S/M with from=DEVICE_ID
- Variations: with/without \r, with/without \n, with/without JSON wrapper
- TIMER 30 (boost command)
- Bare digits ("3", "1")

**Result: 0 app messages in response to any of these. Device only sends back time-sync requests.**

### ~~Bug Found in Original Test Code~~ — **[2026-09-30: THE "BUG" WAS REAL, THE "FIX" WAS WRONG — inverted]**

> **Correction (analysis/26 §6):** The original tests (`live_test1–6`, `'S3\r'` →
> `5c72`) were **byte-identical to the device**. Device wire bytes `5c 72` inside a
> JSON string are the standard **escape for CR (0x0D)** — the payload decodes to
> `S3`+CR (3 bytes, codepoints 0x53 0x33 0x0d, verified across 4 captures / 40
> device messages). `check_my_bytes.py` misread the escape as literal characters,
> so the "fix applied" below made our sends (`5c5c72`, 4-char payload) **diverge**
> from the device. Both variants got 0 responses, so the read-only verdict is
> unaffected — but every "correct wire format" statement in sessions 9–12 is
> backwards.

<details><summary>Original (incorrect) text</summary>

In earlier live tests (live_test1.py through live_test6.py), I was sending S/M with **msg=`'S3\r'`** (Python escapes \r as CR byte), which JSON-encodes to:
- My bytes: `5c72` (backslash + r) — wrong
- Device bytes: `5c5c72` (backslash + backslash + r) — correct

The device's app messages are JSON strings with `\\r` (two backslashes + r as literal characters), which JSON-encodes to `5c5c72` on the wire. This is the same as `'S3\\r'` in Python source.

**Fix applied** in live_test7.py+ and verified: the on-wire bytes now match the device's format exactly. But still no response.

</details>

## What This Means

**CONFIRMED EXPERIMENTALLY:**

The Vortice 12443 HRW device's painlessMesh interface is a **read-only state broadcast** for the device's own S/M state. When a button is pressed, IR is received, or an internal event triggers, the device broadcasts S/M to all nodes. But the device does **NOT accept or apply** S/M commands sent from other nodes over the mesh.

**This was previously INFERRED (session 8).** It is now **EXPERIMENTALLY VERIFIED** with a complete, valid painlessMesh handshake.

## Implications

1. **The device is in "fan-mode" only over mesh** — mesh gives us the current state but not control.
2. **Control may require a separate channel** — possibly:
   - IR remote (we observed no IR receiver yet)
   - Direct GPIO/clean contact (manual mentions "Remote I/O")
   - A different app/protocol
   - Or, the device may need to be put into a specific "remote control" mode first
3. **The painlessMesh integration is essentially useless for control** — it only confirms what the device is doing via physical buttons or sensors.

## Files Generated

- `scripts/live_test1.py` through `live_test13.py` — all test scripts
- `scripts/check_raw.py` — verified S3 message format
- `scripts/check_my_bytes.py` — confirmed bug in early tests

## Connection Note

- The connection drops periodically (likely deauth after too many requests, or after some idle period)
- Currently connected via v2_pw_pad12 profile on WiFi 2 (Realtek RTL8188EU)
- TCP 5555 reachable
- All 111 password candidates tested in psk_brute_v2.py — only "12345678    " (12 bytes) works
