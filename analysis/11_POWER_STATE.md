# 11 — POWER STATE INVESTIGATION

**Date:** 2026-09-10
**Status:** Power-ON is observable. Power-OFF and standby are NOT observable.

## What the manual says (DOCUMENTED)

The device has a "FUNZIONE" (function) button that toggles power.
The IR remote also has a power button.

- Power ON: device operates, fan may run
- Power OFF (standby): device is in low-power state, no fan
- The device has a mains power input; removing mains = full power cycle

## What the mesh sees (OBSERVED)

### Power-ON (after mains power cycle)

**OBSERVED (session 4/5, physical test):**

When the device is power-cycled (mains removed and restored), it
boots, applies the last saved speed and mode from EEPROM, and
**broadcasts the current S+M** within a few seconds.

This is a state-restore broadcast, not a "power on" notification.
The mesh can detect:
- A burst of S/M after a period of silence (= device came back)
- The last saved speed and mode (from the S+M values)

### Power-OFF (FUNZIONE button or IR power button)

**OBSERVED (session 4/5, IR test):**

When the user presses the power button on the IR remote or the
FUNZIONE button on the device, the device goes into standby.
**NO mesh message is sent on power-off.**

The mesh cannot detect:
- When the device went to standby
- The current power state
- Whether the device is on, off, or in standby

### Standby state

**OBSERVED:** While the device is in standby:
- No S/M broadcasts
- No NODE_SYNC (mesh task continues but no new connections)
- The device is still connected to WiFi (TCP 5555 still open)
- The mesh node connection stays open

So the mesh node can detect:
- "The device hasn't sent S/M in a while" (last_seen)
- But this is ambiguous: could be standby, could be normal (no state change)

## Distinguishing states

| State | TCP 5555 | WiFi | Mesh | S/M |
|-------|----------|------|------|-----|
| Power ON, running | open | connected | connected | regular |
| Power ON, idle (no state change) | open | connected | connected | silent (until next change) |
| Standby (FUNZIONE OFF) | open | connected | connected | silent |
| Mains off | closed | disconnected | disconnected | absent |
| Mains on, booting | closed→open | connecting | re-establishing | S+M burst when ready |

The mesh cannot distinguish "Power ON, idle" from "Standby" without
additional information.

## Captures supporting this

- `captures/physical/physical2.log` (60-min passive, no power events)
- `captures/ir-session/`, `ir-session2/` (IR power button pressed,
  no mesh traffic observed)

## Live test (requires human)

**HUMAN ACTION REQUIRED:**

1. **Baseline:** ensure device is running, mesh connected
2. **Press FUNZIONE button (or IR power):** device enters standby
3. **Capture 30 seconds:** expect no S/M, mesh connection stays open
4. **Press FUNZIONE again:** device returns to ON
5. **Capture 30 seconds:** expect S+M broadcast (state restore)
6. **Pull mains power** (or unplug): device fully powers off
7. **Capture 30 seconds:** expect mesh connection drop
8. **Restore mains power:** device reboots
9. **Capture 60 seconds:** expect device to re-establish mesh,
   then broadcast S+M (state restore)

## Implementation for HA

The HA system can implement a `binary_sensor.device_online` based on:
- TCP 5555 connection state
- last_seen timestamp
- Whether mesh handshake is complete

This gives a "reachable" indication, but not a true "powered on" vs
"standby" distinction. For full power state, the user would need
to either:
- Use a smart plug with energy monitoring (detects standby load)
- Use the FUNZIONE button signal via a separate sensor
- Infer from S/M activity (silent = maybe standby)

## Conclusion

**L0 (documented):** Power is a physical button or IR remote control.

**L1 (observed):** Power-ON broadcasts S+M (state restore).

**L2 (observed):** Power-OFF does NOT broadcast.

**L2 (observed):** Standby does NOT broadcast anything.

**L3 (rejected):** No way to remotely control power via mesh.

**L3 (rejected):** No way to remotely read power state via mesh
(distinguishing ON-idle from standby is not possible from mesh alone).

— End —
