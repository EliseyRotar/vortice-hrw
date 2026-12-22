# STATE MACHINE — Vortice 12443

Date: 2026-09-05 (session 3)

## State dimensions

| Dimension | Values | Local-only? | Broadcast? | Queryable? | Writable via mesh? | Persisted? | Observable? |
|-----------|--------|-------------|------------|------------|--------------------|------------|-------------|
| Power | on/standby | YES | NO | NO | NO | YES (restores on power-on) | NO |
| Speed | 1-5 | YES | YES (S<1-5>\r on change) | NO | YES (S<1-5>\r) | YES | YES (broadcast on physical change) |
| Mode | 0-3 | YES | YES (M<0-3>\r on change) | NO | YES (M<0-3>\r) | YES | YES (broadcast on physical change) |
| Auto Night | on/off | YES | NO | NO | NO | YES | NO |
| Auto HR% | on/off | YES | NO | NO | NO | YES | NO |
| Auto Comfort | on/off | YES | NO | NO | NO | YES | NO |
| Timed Boost | on/off | YES | NO | NO | NO | NO (30 min timer) | NO |
| Humidity threshold | off/low/med/high | YES | NO | NO | NO | YES | NO |
| Filter timer | days | YES | NO | NO | NO | YES | NO |
| Cycle time | 1-2 min | YES | NO | NO | NO | YES | NO |
| MASTER/SLAVE | role | YES | NO | NO | NO | YES | NO |
| EVEN/ODD | parity | YES | NO | NO | NO | YES | NO |
| Mesh SSID | VORTICE_HRW/VOR_XXXXXXXX | YES | NO | NO | NO | YES | NO |
| nodeId | 0x517B4D63 | YES | YES (in envelopes) | YES (observed) | NO | YES (MAC-derived) | YES |
| Mesh topology | subs tree | YES | YES (type 5/6) | YES (observed) | NO | NO | YES |
| Mesh time | µs counter | YES | YES (type 4) | YES (observed) | NO | NO | YES |
| Uptime | µs since boot | YES | PARTIAL (t1/t2 in time sync) | NO | NO | NO | INFERRED |
| Firmware version | ? | YES | NO | NO | NO | YES | NO |
| Errors/faults | ? | YES | NO | NO | NO | NO | NO |

## State transitions observed

### Physical button press
- VELOCITÀ: speed++ (cyclic 1-5) → broadcast S<new>\r
- MODALITÀ: mode++ (cyclic 0-3) → broadcast M<new>\r
- FUNZIONE short: power toggle → NO broadcast
- FUNZIONE long: config mode → NO broadcast

### IR remote
- ON/OFF: power toggle → on power-on: broadcast S<current>\r, M<current>\r
- Fan speed: speed change → broadcast S<new>\r
- Mode: mode change → broadcast M<new>\r
- AUTO NIGHT / TIMED BOOST / AUTO COMFORT / humidity: NO broadcast

### Mesh command received
- S<1-5>\r: speed applied (fan reacts) → NO re-broadcast (only relay)
- M<0-3>\r: mode applied (LEDs react) → NO re-broadcast (only relay)

## Key insight

The mesh synchronizes ONLY speed and mode. The firmware's onReceive handler
parses S/M commands and applies them; the button/IR handler broadcasts S/M
changes. Everything else is local-only.

## Home Assistant state reconstruction

| Entity | Source | Type |
|--------|--------|------|
| Fan speed | locally tracked after commands + device broadcasts | DEVICE-REPORTED (on physical change) + LOCALLY ASSUMED (after mesh command) |
| Fan mode | same | same |
| Power | NOT AVAILABLE | — |
| All other states | NOT AVAILABLE | — |
