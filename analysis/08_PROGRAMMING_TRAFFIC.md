# 08 — PROGRAMMING TRAFFIC ANALYSIS

**Date:** 2026-09-10
**Status:** Procedure + prediction. Live test requires human physical action.

## What is "programming mode"

From the official manual `analysis/manual_wifi_pages.txt`:

Programming mode is entered by holding VELOCITÀ + MODALITÀ + FUNZIONE
(speed + mode + function) simultaneously for >2 seconds. While in
programming mode:
- All 5 speed LEDs blink briefly to confirm entry
- The user has 20 seconds to enter a button sequence
- After 20 seconds with no input, the device returns to normal mode
- After a valid sequence + confirmation, the device performs the
  operation (MASTER/SLAVE/EVEN/ODD/SSID/reset) and returns to normal

Programming mode is purely a UI state. The user's button presses
are interpreted by the device's firmware to set EEPROM or trigger
a WiFi-layer change.

## What programming mode produces on the network

**HYPOTHESIS:** No mesh application-level traffic.

**Reasoning:**
- All documented operations are local (EEPROM, WiFi config)
- No "configuration broadcast" type is defined in painlessMesh
- The 6+ hour telemetry capture shows zero programming-related
  packets
- The VOR_ SSID change is a WiFi-layer operation (re-softAP)
- The MASTER/SLAVE/EVEN/ODD change is a local EEPROM write
- The SSID reset is a WiFi-layer operation (re-softAP to default)

**Possible exception:** The device may briefly disconnect from the
mesh during a WiFi-layer change (softAP restart takes 1-3 seconds).
This would manifest as a TCP connection drop, not as a new packet type.

## Capture procedure (requires human)

**HUMAN ACTION REQUIRED:**

### Step 0: Baseline
- Verify WiFi connected
- Verify mesh node (PID or background) connected
- Verify TIME_SYNC active
- Capture 2 minutes of raw + parsed traffic
- Expected: ~2 NODE_SYNC, ~2 TIME_SYNC, no app messages

### Step 1: Enter programming mode
- Press VELOCITÀ + MODALITÀ + FUNZIONE simultaneously (>2s)
- LEDs should blink
- Capture 30 seconds
- Look for: any new mesh packet type, any new S/M, any MFG IE,
  any TDLS, any anomaly

### Step 2: Set SLAVE (lowest risk operation)
- Press M M V V F F
- Press V to confirm
- LEDs blink
- Capture 30 seconds
- Expected: nothing
- Look for: any change in subs[] array (would indicate topology change)

### Step 3: Repeat for each documented operation
- MASTER
- EVEN
- ODD
- Set unique SSID (MASTER must be set first; or this fails silently)
- Local SSID reset
- Global SSID reset (LAST, highest risk)

### Step 4: Diff captures
- Compare before/after packet streams
- Look for: new type 8 payload, new type 9, new type 3, new JSON
  field, changed NODE_SYNC subs, changed BSSID, changed SSID

## Predicted outcomes

Based on the lack of any related traffic in 6+ hours of capture:

| Operation | Predicted mesh traffic | Predicted WiFi change |
|-----------|------------------------|------------------------|
| Enter programming | NONE | NONE |
| Exit programming (no action) | NONE | NONE |
| Set MASTER | NONE | NONE (just EEPROM) |
| Set SLAVE | NONE | NONE |
| Set EVEN | NONE | NONE |
| Set ODD | NONE | NONE |
| Set unique SSID | NONE | New SSID VOR_XXXXXXXX appears |
| Global SSID reset | NONE | All VOR_ SSIDs disappear, back to VORTICE_HRW |
| Local SSID reset | NONE | This device's SSID reverts to VORTICE_HRW |

## Risk assessment

| Operation | Risk | Notes |
|-----------|------|-------|
| Enter/exit programming | NONE | Just UI |
| Set MASTER/SLAVE/EVEN/ODD | LOW | EEPROM only, no WiFi change |
| Set unique SSID | MEDIUM | WiFi SSID changes; need to reconnect |
| Local SSID reset | MEDIUM | SSID reverts; need to reconnect |
| Global SSID reset | HIGH | All paired units reset; may require re-pairing |

## Source-verified facts

- Programming mode is a documented physical UI operation
- All operations involve either EEPROM write or WiFi softAP change
- painlessMesh source has no provision for "configuration broadcast"
- 6+ hours of captures show zero related traffic
- The current device is in default state (SLAVE, VORTICE_HRW)

## Conclusion

**L0 (documented):** Programming mode is a physical button operation
that configures the device's role and WiFi network.

**L2 (inferred from lack of evidence):** Programming mode produces
NO mesh application-layer traffic. All changes are local to the
device or affect only the WiFi layer.

**L3 (rejected):** No way to remotely trigger programming mode or
its operations via the mesh.

**UNCONFIRMED:** The exact WiFi behavior during SSID change (does
the device reboot? does the password reset? does it retain the
connection to the current mesh?).

**HUMAN ACTION REQUIRED for definitive answer.**

— End —
