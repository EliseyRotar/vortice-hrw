# ALL CONTROL COMMANDS — Vortice 12443

Date: 2026-09-05 (session 3)
Method: physical action → capture → replay → physical verification

## Confirmed command vocabulary (EXPERIMENTALLY VERIFIED)

| Command | Payload | Transport | Meaning | Physical result | Reversible | Confidence |
|---------|---------|-----------|---------|-----------------|------------|------------|
| Speed 1 | `S1\r` | type 8 broadcast | Night (6 m3/h) | LED 1, min speed | YES | VERIFIED |
| Speed 2 | `S2\r` | type 8 broadcast | Quiet (10 m3/h) | LED 2 | YES | VERIFIED |
| Speed 3 | `S3\r` | type 8 broadcast | Performance (15 m3/h) | LED 3 | YES | VERIFIED |
| Speed 4 | `S4\r` | type 8 broadcast | High Performance (21 m3/h) | LED 4 | YES | VERIFIED |
| Speed 5 | `S5\r` | type 8 broadcast | Boost (38 m3/h) | LED 5, max speed | YES | VERIFIED |
| Mode 0 | `M0\r` | type 8 broadcast | RECUPERO (heat recovery) | RECUPERO LED | YES | VERIFIED |
| Mode 1 | `M1\r` | type 8 broadcast | IMMISSIONE (intake) | IMMISSIONE LED | YES | VERIFIED |
| Mode 2 | `M2\r` | type 8 broadcast | ESTRAZIONE (extraction) | ESTRAZIONE LED | YES | VERIFIED |
| Mode 3 | `M3\r` | type 8 broadcast | VENTILAZIONE NATURALE | IMM+EST LEDs | YES | VERIFIED |

## Device-emitted state broadcasts (OBSERVED)

The device emits type 8 broadcasts ONLY on:
1. Physical button press (VELOCITÀ → S<1-5>, MODALITÀ → M<0-3>)
2. IR remote state change (same vocabulary)
3. Power-ON state restore (broadcasts current speed, then mode)

## NOT synchronized over the mesh (OBSERVED, no message emitted)

| Feature | Test | Result |
|---------|------|--------|
| Power ON/OFF (standby) | FUNZIONE short press ×3 | NO mesh message |
| Auto-function config mode | FUNZIONE long press + exit | NO mesh message |
| AUTO NIGHT | IR remote press | NO mesh message |
| TIMED BOOST | IR remote press | NO mesh message |
| AUTO COMFORT | IR remote press | NO mesh message |
| Humidity threshold (SOGLIA UMIDITÀ) | IR remote press ×5 | NO mesh message |

## Command grammar

- Format: `<LETTER><DIGIT>\r` (CR-terminated, no LF)
- Letters observed from device: S, M only
- Digits: S=1-5, M=0-3
- Case-sensitive (lowercase `s1\r` produced no device response)
- No multi-digit, no parameters, no query forms observed

## Enumeration results (156 commands A0-Z5 + query forms)

- Sent: A0-A5, B0-B5, ..., Z0-Z5 via type 8 broadcast
- Sent: S\r, M\r, S?\r, STATUS\r, GET\r, INFO\r, VER\r, TEMP\r, HUM\r,
  LIGHT\r, FILTER\r, TIME\r, UPTIME\r, STATE\r, ALL\r, S0\r, M4\r, M5\r,
  S6\r, S9\r, S1\n, S1\r\n, S1, s1\r, S 1\r, S1 \r
- Device responses: ZERO (device only relays broadcasts to other nodes)
- Device did not crash or reboot during enumeration

## SINGLE (type 9) vs BROADCAST (type 8)

- SINGLE S1/S3/S5/M0/M1/M2 to device nodeId: accepted, no error, no response
- One transient connection reset observed after first SINGLE S1 (not
  reproducible; device stayed up)
- Physical application of SINGLE commands: not individually confirmed
- BROADCAST is the proven control path

## Conclusion

The firmware's mesh application layer synchronizes ONLY:
- speed (S1-S5)
- mode (M0-M3)

All other features (power, auto functions, boost, night, humidity threshold,
filter, sensors) are LOCAL-ONLY and not exposed over the mesh.
