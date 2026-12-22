# STATE MACHINE V2 — Vortice 12443

> **[CORRECTED 2026-09-30]** Claims in this document labeled "EXPERIMENTALLY VERIFIED" for mesh **control** (S/M → physical reaction) are superseded by `analysis/26_SM_CONTROL_CONTRADICTION.md`: the 05/09 evidence is anecdotal/confounded (no device echo anywhere in any capture; the dashboard "end-to-end" corroboration was a self-capture from=0x12345750). Mesh TX read-only stands as **STRONGLY SUPPORTED**, not verified; the 5-minute blinded S1→S5 pattern test remains open (HUMAN ACTION REQUIRED). Sessions 9–12 "correct wire format" premise is inverted: device sends `S<n>`+CR = wire `5c 72` (one backslash + r = JSON escape for CR), not `5c 5c 72`; both variants still drew 0 responses.

Date: 2026-09-09 (session 4)
Updated with: IR session 1+2, light test, grammar fuzzing, painlessMesh source audit

## State dimensions (updated)

| Dimension | Values | Local-only? | Broadcast? | Writable via mesh? | Evidence |
|-----------|--------|-------------|------------|--------------------|----------|
| Power | on/standby | YES | NO | NO | IR POWER press → no msg (2 sessions) |
| Speed | 1-5 | YES | YES (S<1-5>\r) | YES | EXPERIMENTALLY VERIFIED |
| Mode | 0-3 | YES | YES (M<0-3>\r) | YES | EXPERIMENTALLY VERIFIED |
| Auto Night | on/off | YES | NO | NO | IR press → no msg |
| Auto HR% | on/off | YES | NO | NO | IR press → no msg |
| Auto Comfort | on/off | YES | NO | NO | IR press → no msg |
| Timed Boost | on/off (30min) | YES | NO | NO | IR press → no msg |
| Humidity threshold | off/60/75/90 | YES | NO | NO | IR press → no msg |
| Filter timer | days (3/6/12mo) | YES | NO | NO | no msg observed |
| Light sensor | lux | YES | NO | NO | light test → no msg |
| Humidity sensor | %RH | YES | NO | NO | not testable |
| Temperature sensor | °C | YES | NO | NO | not testable |
| Cycle time | 1-2 min | YES | NO | NO | no msg observed |
| MASTER/SLAVE | role | YES | NO | NO | programming sequence only |
| EVEN/ODD | parity | YES | NO | NO | programming sequence only |
| Mesh SSID | VORTICE_HRW/VOR_* | YES | NO | NO | programming sequence only |
| nodeId | 0x517B4D63 | YES | YES (type 5/6) | NO | SOURCE VERIFIED |
| Mesh topology | subs tree | YES | YES (type 5/6) | NO | OBSERVED |
| Mesh time | µs counter | YES | YES (type 4) | NO | OBSERVED |
| Uptime | µs since boot | YES | PARTIAL (t1/t2) | NO | INFERRED |

## State transitions (updated with session 4 evidence)

### IR remote press
- FAN SPEED: speed++ (cyclic 1-5) → broadcast S<new>\r
- HEAT RECOVERY: mode=0 → broadcast M0\r
- AIR SUPPLY: mode=1 → broadcast M1\r
- EXTRACTION: mode=2 → broadcast M2\r
- NATURAL VENTILATION: mode=3 → broadcast M3\r
- POWER: standby toggle → NO broadcast
- AUTO NIGHT / AUTO COMFORT / TIMED BOOST / HUMIDITY: → NO broadcast
- Remote full-state sync: remote transmits speed+mode on every press;
  device broadcasts BOTH if either changed (OBSERVED: S1+M2 pair on single
  EXTRACTION press)

### Physical button press
- VELOCITÀ: speed++ → broadcast S<new>\r
- MODALITÀ: mode++ → broadcast M<new>\r
- FUNZIONE short: power toggle → NO broadcast
- FUNZIONE long: config mode → NO broadcast

### Mesh command received (from any registered node)
- S<1-5>\r: speed applied → NO re-broadcast (relay only)
- M<0-3>\r: mode applied → NO re-broadcast (relay only)
- All other payloads (200+ grammar classes): IGNORED (no response, no crash)

### Power-ON (mains)
- Broadcasts S<current>\r then M<current>\r (state restore)

### Light transition (Auto Night active)
- NO broadcast (internal speed change only)

## Key insight (unchanged but now stronger)

The mesh synchronizes ONLY speed and mode. The firmware's onReceive
handler parses S/M commands; the button/IR handler broadcasts S/M changes.
All sensor-driven behavior (Auto HR%, Auto Night, Auto Comfort) is
local-only with NO mesh visibility.

## Open questions

1. Does Auto HR% triggering (humidity > threshold) broadcast S5/M2?
   NOT TESTABLE in current environment (can't raise humidity).
2. Do the unexplained S1 broadcasts (15:05:02, 15:06:15) come from
   TIMED BOOST deactivation or remote state sync? Needs one more
   controlled test with LCD state confirmation.
3. Does a second REAL Vortice unit exchange more message types?
   No second unit available.
