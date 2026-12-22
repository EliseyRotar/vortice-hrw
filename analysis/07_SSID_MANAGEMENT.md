# 07 — SSID MANAGEMENT (VOR_XXXXXXXX)

**Date:** 2026-09-10
**Status:** Algorithm derived from manual. Live test requires physical action.

## What the manual says (DOCUMENTED)

The unique mesh SSID is generated as:

> SSID = `VOR_` + last 4 hex digits of MASTER unit's WiFi MAC

For a BSSID like `42:91:51:7b:4d:63`:
- Last 4 bytes = 7b:4d:63 (only 3 bytes used? or 4? unclear from manual)
- Possible SSIDs:
  - `VOR_7B4D63` (3 bytes = 6 hex chars)
  - `VOR_7B4D6363` (4 bytes = 8 hex chars - matches "VOR_XXXXXXXX" format)

The official manual text uses "VOR_XXXXXXXX" (8 hex chars), which
matches 4 bytes. So:

```
SSID = "VOR_" + mac[2..5].hex().upper()  (4 bytes, 8 hex chars)
```

For the current device's BSSID 42:91:51:7b:4d:63:
- mac[2] = 0x51
- mac[3] = 0x7b
- mac[4] = 0x4d
- mac[5] = 0x63
- SSID = `VOR_517B4D63`

This is the unique SSID the device WOULD use if it were MASTER with
that BSSID. Currently the device is in default factory state (SLAVE,
no unique SSID).

## SSID observation (live)

`netsh wlan show networks mode=bssid` returns only:
```
SSID 1 : VORTICE_HRW 
```

No `VOR_XXXXXXXX` SSID is broadcasting. The device is in default state.

## SSID reset sequences (DOCUMENTED)

| Action | Sequence | Confirm |
|--------|----------|---------|
| Set unique SSID (on MASTER) | M M V V M M | V |
| Global SSID reset (all units) | M V F M V F | M |
| Local SSID reset (single SLAVE) | M M V V M M | V |

Global reset makes ALL paired units revert to `VORTICE_HRW `.
Local reset makes only the current unit revert.

## Implementation hypothesis (HYPOTHESIS)

Three possible implementations:

### A) Unique SSID via `WiFi.softAP()`

When the device is configured as MASTER with the "Set unique SSID"
sequence, it calls:

```cpp
WiFi.softAP(uniqueSSID, password, channel, hidden, maxconn);
```

The SSID becomes `VOR_XXXXXXXX` permanently. Other units on
`VORICE_HRW ` (or the same `VOR_XXXXXXXX`) can join.

### B) Per-connection STA scan

When a unit is configured as SLAVE, it scans for the unique SSID
on the channel. If it finds one, it joins as a station. If not,
it stays in default SLAVE mode on `VORTICE_HRW `.

### C) Mesh-layer SSID broadcast

Some painlessMesh-style packet announces the new SSID to other units.
This is NOT in the painlessMesh protocol — would require a custom
extension.

## Evidence (live, current)

- WiFi scan: only `VORTICE_HRW ` visible
- DHCP lease from device: 10.77.99.100 (device's default AP)
- No other Vortice HRW unit broadcasting VOR_ SSID

## Live test procedure (requires human)

**HUMAN ACTION REQUIRED:**

1. **Capture baseline:** WiFi scan, log to file
2. **Set unique SSID on device (MASTER mode):**
   - Press VELOCITÀ + MODALITÀ + FUNZIONE simultaneously (>2s)
   - Press M M V V M M
   - Press V to confirm
3. **Wait 30s**
4. **Capture:** WiFi scan, look for `VOR_XXXXXXXX` SSID
5. **Try connecting** to the new SSID with original password
6. **Try SSID reset:** press M V F M V F then M, wait 30s
7. **Capture:** WiFi scan again

Expected outcomes:
- After Set unique SSID: a new SSID `VOR_XXXXXXXX` appears
- After Global reset: all VOR_ SSIDs disappear, only VORTICE_HRW remains
- The password may or may not change (manual is unclear)

## Conclusion

**L0 (documented):** SSID management is a physical button operation
involving MASTER mode + Set unique SSID sequence.

**L1 (observed in this session):** Device is in default factory state.
No VOR_ SSID detected.

**L2 (inferred):** SSID change is a WiFi-layer operation, not a
mesh-layer application packet. The painlessMesh protocol does not
have an SSID broadcast mechanism.

**L3 (rejected):** No way to remotely set the SSID via the mesh.

**UNCONFIRMED:** The exact SSID reset behavior (does the device
reboot? does it re-broadcast VORTICE_HRW? does it stay on VOR_?
does the password reset to default 12345678    ?).

— End —
