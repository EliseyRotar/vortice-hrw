# 08 — PROGRAMMING ANALYSIS

**Date:** 2026-09-10
**Status:** MANUAL + ANALYSIS. Live test requires physical buttons.

## What the official manual documents

### Programming mode entry
- Press SPEED + MODE + FUNCTION simultaneously for >2 seconds
- All 5 speed LEDs blink briefly to confirm entry
- 20-second timeout for sequence entry
- After timeout, device returns to normal without changes

### Programming sequences
1. **Set MASTER**: M M V V F F → press MODE
2. **Set SLAVE**: M M V V F F → press SPEED
3. **Set EVEN**: V V F F M M → press SPEED
4. **Set ODD**: V V F F M M → press FUNCTION
5. **Set unique SSID (on MASTER)**: M M V V M M → press SPEED
6. **Global SSID reset (all units)**: M V F M V F → press MODE
7. **Local SSID reset (single SLAVE)**: M M V V M M → press SPEED

### Confirmation
- All 5 speed LEDs blink briefly on successful operation
- After 20s without confirmation, LEDs light up for 1 second (not blinking) to indicate return to normal without change

## What programming mode produces (DOCUMENTED)

- LED blink to confirm
- EEPROM write for role change (MASTER/SLAVE/EVEN/ODD)
- WiFi softAP reconfiguration (for SSID operations)
- 20-second timeout (auto-exit)

## What the manual does NOT document

- Any network traffic for programming operations
- Any mesh-layer change for role/SSID operations
- Any broadcast to other mesh units when role changes
- Any indication that other units need to be notified

## Live test: passive capture during programming (REQUIRES HUMAN)

To definitively determine whether programming operations produce network traffic, a human would need to:

1. Connect to the device's WiFi (already done)
2. Start a packet capture (raw + parsed)
3. Enter programming mode
4. Perform one of the documented sequences (e.g., set EVEN)
5. Confirm
6. Exit programming mode (wait 20s or perform action)
7. Compare capture before/after

## Expected outcomes (PREDICTED)

Based on the absence of any related traffic in 6+ hours of capture and the lack of any documented mesh application behavior:

| Operation | Predicted mesh traffic | Predicted WiFi change |
|-----------|------------------------|------------------------|
| Enter programming | NONE | NONE |
| Set MASTER | NONE | NONE |
| Set SLAVE | NONE | NONE |
| Set EVEN | NONE | NONE |
| Set ODD | NONE | NONE |
| Set unique SSID | NONE | New SSID VOR_XXXXXXXX appears |
| Global SSID reset | NONE | All VOR_ SSIDs disappear |
| Local SSID reset | NONE | This device's SSID reverts to VORTICE_HRW |

## Implementation hypothesis (HYPOTHESIS)

The programming mode handler in the Vortice firmware:
1. Detects button presses during the 20-second window
2. Decodes the sequence
3. Writes to EEPROM
4. For SSID operations, calls `WiFi.softAP(newSSID, ...)` which:
   - Disconnects all clients
   - Starts the new softAP
   - Mesh re-establishes when clients reconnect
5. Returns to normal operation

**No mesh application-layer traffic is produced at any step.**

## Cross-references

- `analysis/manual_wifi_pages.txt` line 1-260: complete programming section
- `analysis/05_MASTER_SLAVE_ANALYSIS.md`: MASTER/SLAVE analysis
- `analysis/06_EVEN_ODD_ANALYSIS.md`: EVEN/ODD analysis
- `analysis/07_SSID_MANAGEMENT_ANALYSIS.md`: SSID analysis
- `research/painlessmesh_v1.4.2/arduino_wifi.hpp:39`: softAP configuration

## Conclusion

**Programming mode is local-only at the mesh application layer.**

**L0 (documented):** Programming mode is a physical button operation for configuration.

**L2 (inferred from lack of evidence):** Programming operations produce no mesh application-layer traffic. The 6+ hours of capture show zero related packets. The manual is silent on any network behavior.

**L3 (rejected):** No way to remotely trigger programming mode or its operations via the mesh.

**HUMAN ACTION REQUIRED to definitively confirm:**
1. Connect to the device (already done)
2. Start packet capture
3. Press programming sequences
4. Compare before/after capture
5. Report what is observed (not what is expected)

**If the human test reveals unexpected mesh traffic, this analysis would need revision.** However, the consistent absence of such traffic across 6+ hours of capture strongly suggests programming is local-only.

— End —
