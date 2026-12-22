# 05 — PROGRAMMING TRAFFIC ANALYSIS

Date: 2026-09-10
Status: **NOT TESTABLE LIVE** (PSK mismatch)

## Manual documentation of programming mode (Section 9, "Sequenze programmazione parametri")

The device has a 20-second programming mode entered by holding VELOCITÀ + MODALITÀ + FUNZIONE for >2 seconds. All 5 speed LEDs blink to confirm entry. Operations performed in this mode:

| Operation | Sequence | Confirm key | After effect |
|-----------|----------|-------------|--------------|
| Set MASTER | M M V V F F | M | All units' LEDs blink 1x |
| Set SLAVE | M M V V F F | V | All units' LEDs blink 1x |
| Set EVEN | V V F F M M | V | All units' LEDs blink 1x |
| Set ODD | V V F F M M | F | All units' LEDs blink 1x |
| Set unique SSID (MASTER) | M M V V M M | V | All units broadcast VOR_XXXXXXXX |
| Global SSID reset (any unit) | M V F M V F | M | All units revert to VORTICE_HRW |
| Local SSID reset (SLAVE) | M M V V M M | V | One unit reverts to VORTICE_HRW |
| Enable AUTO Night | (programming: F 2s + V sel LED 1 + M toggle + F 2s save) | LED blinks 4x | EEPROM write |
| Enable AUTO HR% | Same as above, select LED 2 | LED blinks 4x | EEPROM write |
| Enable AUTO Comfort | Same as above, select LED 3 | LED blinks 4x | EEPROM write |

## What happens at the network layer?

### 20-second programming mode (entry, no operation)
- Device is "in programming mode" for 20 seconds
- Mesh layer continues to function normally (NODE_SYNC, TIME_SYNC still happen on schedule)
- No S/M state change
- **Expected: no application-level mesh traffic**

### Set MASTER/SLAVE (no SSID change)
- Local EEPROM write
- No S/M state change
- No network SSID change (still VORTICE_HRW)
- **Expected: no application-level mesh traffic**

### Set EVEN/ODD (changes ventilation pairing)
- Local EEPROM write
- No S/M state change
- No network SSID change
- **Expected: no application-level mesh traffic**

### Set unique SSID (becomes VOR_XXXXXXXX)
- Device's WiFi AP SSID changes
- All stations connected to it lose connection
- All units re-scan, find new SSID, reconnect
- **Expected: WiFi layer disconnect/reconnect storms, no application-level mesh traffic**

### Global SSID reset
- All units' AP SSIDs revert to VORTICE_HRW
- All stations connected to old SSID lose connection
- All units re-scan, find VORTICE_HRW, reconnect
- **Expected: WiFi layer disconnect/reconnect storms, no application-level mesh traffic**

### Enable/disable AUTO function
- Local EEPROM write
- No S/M state change
- No SSID change
- **Expected: no application-level mesh traffic**

## Capture procedure (recommended when connection is restored)

```
T0  - Start capture, note current state
T+0 - Press VELOCITÀ + MODALITÀ + FUNZIONE for >2 sec (entry)
T+5 - Press M M V V F F (sequence, no confirm)
T+15 - Press V (confirm SLAVE)
T+20 - LEDs blink, exit programming mode automatically
T+30 - Continue capture for 5 minutes

Expected observations:
- Type 4, 5, 6 continue at normal cadence
- Type 8 NOT observed (unless AUTO HR% triggered something)
- No new type 3, 7, 9
- No new payload patterns
- No changes to NODE_SYNC subs array
- No changes to BSSID
```

If any new pattern appears, it must be:
- Reproducible (run sequence again, check for same pattern)
- Correlated with the operation (start, end, side effect)
- Tested for direction (was it sent TO us, or did we overhear it being relayed)
- Tested for persistence (does it reappear if we reconnect)

— End —
