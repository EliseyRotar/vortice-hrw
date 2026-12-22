# 05 — MASTER / SLAVE / EVEN / ODD ANALYSIS

**Date:** 2026-09-10
**Status:** Manual + observation. Live test requires physical button operation.

## What the official manual says (DOCUMENTED)

From `analysis/manual_wifi_pages.txt` and `analysis/manual_remote_pages.txt`:

Programming mode is entered by pressing VELOCITÀ + MODALITÀ + FUNZIONE
simultaneously. From there, button sequences configure:

| Function | Sequence | Confirm | Notes |
|----------|----------|---------|-------|
| Set MASTER | M M V V F F | M (mode button) | Single unit becomes the mesh master |
| Set SLAVE | M M V V F F | V (speed button) | Single unit becomes a slave (default factory state) |
| Set EVEN | V V F F M M | V | Unit pairs with sibling on EVEN cycle |
| Set ODD | V V F F M M | F | Unit pairs with sibling on ODD cycle |
| Set unique SSID (on MASTER) | M M V V M M | V | Generates VOR_XXXXXXXX from last 4 bytes of MAC |
| Global SSID reset (all units) | M V F M V F | M | All paired units reset to VORTICE_HRW |
| Local SSID reset (single SLAVE) | M M V V M M | V | Single slave unit resets to VORTICE_HRW |

After confirmation, all 5 speed LEDs blink briefly. After 20 seconds
without confirmation, the device returns to normal operation without
changes.

## Semantic meaning (DOCUMENTED, INFERRED)

- **MASTER:** The single unit that creates a unique mesh SSID
  (VOR_XXXXXXXX) and presumably the only one that can broadcast
  configuration to others.
- **SLAVE:** A unit that joins the master's unique SSID mesh.
  Default factory state for all units.
- **EVEN/ODD:** Pairing for two units in close proximity. EVEN unit
  does one direction (e.g., extraction), ODD unit does the opposite
  (e.g., intake) on a coordinated cycle. This prevents the two units
  from blowing air at each other.

## How it could be implemented (HYPOTHESIS)

Three possible implementations:

### A) Pure local EEPROM

Each unit stores its role in EEPROM. The role is checked locally:
- MASTER: generates unique SSID, hosts mesh
- SLAVE: scans for unique SSID, joins mesh
- EVEN/ODD: only affects local motor cycle timing

No mesh traffic. The mesh membership is implicit (SSID + BSSID).

### B) Topology-based

Each unit's role determines its place in the nodeSync tree:
- MASTER = root (sets `setRoot(true)`)
- SLAVE = child
- EVEN/ODD = child with pairing flag

A `role` field could be added to NODE_SYNC or a new app packet.

### C) Broadcast notifications

When a unit changes role, it broadcasts a special mesh message
(type 7? type 8 with custom format?) to notify other units.

## Evidence

- `captures/telemetry/app_messages.log` (6+ hours, 3,374+ messages)
- `captures/autostart-20260910-070445/raw_frames.log` (current capture)
- `captures/light-test/`, `captures/ir-session*/` (button/IR tests)

In all captures, the device-originated messages are ONLY S/M.
There are no MASTER/SLAVE/EVEN/ODD-related broadcasts.

In the current session 10 test, the device's subs array is
`[{"nodeId": 305419896}]` (1 sub: the dashboard). If the device
were MASTER, we'd expect `root: true` in its NODE_SYNC. We don't see
this field — consistent with `setRoot(true)` not being called.

This is consistent with **implementation A (pure local EEPROM)** —
no mesh-layer role notification.

## SSID observation

`netsh wlan show networks mode=bssid` shows ONLY the default
`VORTICE_HRW ` SSID. No `VOR_XXXXXXXX` SSID is broadcasting.

This means:
- The device has not been through "Set unique SSID" programming
- The device's role is in default factory state (SLAVE)
- There is no other Vortice HRW unit in the vicinity operating as MASTER
- The mesh is a single-device SoftAP

## Programming mode requires human physical action

The programming sequences require pressing physical buttons in a
specific order. The software environment cannot perform this action
without violating the "no physical user" constraint of session 10.

**HUMAN ACTION REQUIRED for definitive test:**
1. Press VELOCITÀ + MODALITÀ + FUNZIONE simultaneously for >2s
   (enter programming mode — all 5 speed LEDs blink)
2. Press M M V V F F to attempt Set MASTER, then M to confirm
3. Wait 30 seconds
4. **Capture:** any new mesh packet type? Any change in subs[]?
   Any change in SSID? Any reboot?
5. Repeat for SLAVE, EVEN, ODD, unique SSID, resets

**Result will be UNKNOWN until human performs this experiment.**

## Conclusion

**L0 (documented):** MASTER/SLAVE/EVEN/ODD are physical button operations
that configure the device's role in a multi-unit mesh.

**L1 (observed in this session):** The device is in default factory state
(SSID `VORTICE_HRW `, no unique SSID). No `VOR_` mesh detected.

**L2 (inferred):** No application-layer role notifications are sent on
role change. Roles are likely stored in EEPROM and affect only local
behavior (SSID, motor cycle for EVEN/ODD).

**L3 (rejected):** No way to remotely trigger MASTER/SLAVE/EVEN/ODD
configuration via the mesh (no testable surface).

— End —
