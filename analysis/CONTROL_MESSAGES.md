# CONTROL MESSAGES — Vortice 12443 application protocol

Date: 2026-09-05
Status: DISCOVERED AND VERIFIED (user-observed physical reaction)

## Discovery method

1. Fake mesh node (0x12345678) registered with device, stable 20 min
2. User pressed physical buttons (VELOCITÀ / MODALITÀ / FUNZIONE)
3. Device emitted type 8 BROADCAST messages with its state vocabulary
4. Same vocabulary sent back to device → user observed fan/LED reaction

## Observed device-emitted messages (physical button presses)

| Time | Message | Interpretation |
|------|---------|----------------|
| 16:23:42 | `{"type":8,"dest":0,"from":1367035235,"msg":"S3\r"}` | Speed 3 (Performance) |
| 16:25:21 | `"S4\r"` | Speed 4 (High Performance) |
| 16:25:27 | `"S5\r"` | Speed 5 (Boost) |
| 16:25:33 | `"S1\r"` | Speed 1 (Night) |
| 16:25:50 | `"S2\r"` | Speed 2 (Quiet) |
| 16:26:02 | `"M3\r"` | Mode 3 |
| 16:26:07 | `"M0\r"` | Mode 0 |
| 16:26:13 | `"M1\r"` | Mode 1 |
| 16:26:19 | `"M2\r"` | Mode 2 |

## Message format

- Envelope: painlessMesh type 8 (BROADCAST), dest=0, from=sender nodeId
- Payload: ASCII string, format `<LETTER><DIGIT>\r` (CR-terminated)
- S = Speed (1-5: Night/Quiet/Performance/High Performance/Boost)
- M = Mode (0-3: 4 modes per manual: Immissione/Estrazione, Recupero calore,
  Ventilazione naturale + one more)

## Control verification

- Sent `S1\r`, `S5\r`, `M0\r`, `M1\r` as type 8 broadcast from fake node
- Device relayed them to other registered mesh nodes (painlessMesh broadcast
  routing confirmed)
- USER OBSERVED: fan speed and LEDs changed in response to software commands
- Pattern test S1→S5→S1→S5 executed 16:51-16:53 for final confirmation

## painlessMesh mechanism (why this works)

From painlessMesh source (router.hpp routePackage):
```cpp
} else if (variant->routing() == BROADCAST) {
    broadcast<T>((*variant), layout, connection->nodeId);
}
auto calls = cbl.execute(variant->type(), (*variant), connection, receivedAt);
```
Broadcast messages are (1) relayed to all other connections AND (2) passed to
the local onReceive callback. Vortice firmware registers an onReceive handler
that parses "S<digit>\r" / "M<digit>\r" and applies them to the fan/mode state.
This is the same handler that broadcasts state when physical buttons are
pressed — the mesh is the unit-to-unit synchronization channel documented in
the manual ("Il modulo WiFi crea una rete wifi mesh per sincronizzare le unità").

## Remaining unknowns

- F (FUNCTION) commands: F0/F1 sent, reaction not individually confirmed
- B (BOOST), N (NIGHT), P (POWER), H (humidity), A (AUTO) letters: sent,
  reactions not individually confirmed
- Whether device re-broadcasts its own state after applying a mesh command
  (not observed — device only relays; state broadcast appears tied to the
  physical button handler)
- Telemetry: no sensor data observed in mesh traffic yet
