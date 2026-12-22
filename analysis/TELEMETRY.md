# TELEMETRY — Vortice 12443

Date: 2026-09-05 (session 3)
Status: INVESTIGATED — no telemetry exposed

## Investigation summary

The device contains RH, temperature, and ambient light sensors (HCS version,
DOCUMENTED in manual). The question: does the firmware expose any sensor data
or derived state over the mesh?

## Evidence

### 1. Long-duration passive observation (OBSERVED)

- Telemetry watcher node (0x12345720) connected 17:09-19:30+ (2+ hours)
- Device messages received: type 5 (node sync), type 4 (time sync) ONLY
- Zero spontaneous application messages from device during idle
- Zero sensor data, zero state broadcasts

### 2. Physical action correlation (OBSERVED)

| Action | Device mesh message |
|--------|---------------------|
| VELOCITÀ press | S<1-5>\r |
| MODALITÀ press | M<0-3>\r |
| FUNZIONE (power) | NONE |
| FUNZIONE (config mode) | NONE |
| IR AUTO NIGHT | NONE |
| IR TIMED BOOST | NONE |
| IR AUTO COMFORT | NONE |
| IR humidity threshold | NONE |
| Power-ON restore | S<current>\r then M<current>\r |

### 3. Query attempts (OBSERVED, zero responses)

Sent via type 8 broadcast: S\r, M\r, S?\r, M?\r, ?\r, STATUS\r, GET\r,
INFO\r, VER\r, VERSION\r, ID\r, TEMP\r, HUM\r, LIGHT\r, LUX\r, FILTER\r,
TIME\r, UPTIME\r, STATE\r, ALL\r — no responses.

### 4. Command enumeration (OBSERVED, zero responses)

156 commands (A0-Z5) — no responses. The device only relays broadcasts.

## Conclusion

The firmware does NOT expose telemetry over the mesh. The mesh application
layer is limited to speed/mode state synchronization between units.

- Temperature: NOT EXPOSED
- Humidity: NOT EXPOSED
- Ambient light: NOT EXPOSED
- Filter state: NOT EXPOSED
- Auto-function state: NOT EXPOSED
- Power state: NOT EXPOSED

## What IS observable (indirect state)

| State | How | Confidence |
|-------|-----|------------|
| Speed | device broadcasts on physical change; locally tracked after mesh commands | HIGH |
| Mode | same | HIGH |
| Power | NOT observable (no broadcast on power change) | UNKNOWN |
| Mesh topology | type 5 subs tree | HIGH |
| Mesh time | type 4 time sync | HIGH |
| Device uptime | t1/t2 timestamps in time sync (32-bit µs, wraps 71.6 min) | INFERRED |

## Remaining unknowns

- Whether sensor-driven automatic state changes (Auto HR% triggering
  extraction at max speed) broadcast S/M messages. This would require
  humidity crossing the threshold while capturing. NOT YET TESTED.
- Whether a second REAL Vortice unit would exchange more message types.
