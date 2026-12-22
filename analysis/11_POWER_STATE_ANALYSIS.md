# 11 — POWER STATE ANALYSIS

**Date:** 2026-09-10
**Status:** Power-ON detectable. Power-OFF and standby are NOT detectable from the mesh.

## What the manual documents

- FUNZIONE (function) button toggles power
- IR remote has a power button
- Standby is a low-power mode (no fan, but WiFi/mesh still active)
- Mains power cycle forces full restart

## What the mesh sees (EXPERIMENTAL EVIDENCE)

### Power-ON broadcast

**OBSERVED (session 4/5):** When the device is power-cycled (mains removed and restored), it boots, applies the last saved speed and mode from EEPROM, and **broadcasts the current S+M within a few seconds**.

This is a state-restore broadcast. The mesh can detect:
- A burst of S/M after a period of silence (device came back)
- The last saved speed and mode (from the S/M values)

### Power-OFF (FUNZIONE or IR)

**OBSERVED (session 4/5):** When the user presses the power button, the device goes into standby. **No mesh message is sent on power-off.**

### Standby state

**OBSERVED:** While the device is in standby:
- No S/M broadcasts
- No new NODE_SYNC (existing connections stay)
- TCP 5555 stays open
- The mesh node connection stays open

### Session 11 passive observation

During 2 minutes of pure listening, the device sent:
- TIME_SYNC pings (mesh management, not state)
- One NODE_SYNC_REQUEST (mesh management)
- 0 type 8 BROADCAST (no state changes)
- 0 type 9 SINGLE

This is consistent with: device in standby OR in normal mode with no user interaction.

## Distinguishing states from the mesh

| State | TCP 5555 | WiFi | Mesh | S/M |
|-------|----------|------|------|-----|
| Power ON, running | open | connected | connected | on state change |
| Power ON, idle | open | connected | connected | silent |
| Standby (FUNZIONE OFF) | open | connected | connected | silent |
| Mains off | closed | disconnected | disconnected | absent |
| Mains on, booting | closed→open | connecting | re-establishing | S+M burst when ready |

The mesh **cannot distinguish** "Power ON, idle" from "Standby" without additional information.

## Detecting power state

| Method | What it detects |
|--------|-----------------|
| TCP 5555 open/closed | Mains power on/off (not standby) |
| S/M activity | State change events |
| Absence of S/M | Either idle or standby (ambiguous) |
| Time since last S/M | Heuristic: >24h = probably standby |
| Mains power cycle | Triggers S+M burst |

## Implementation hypothesis

When the device is in standby:
- The WiFi/mesh stack stays running (TCP 5555 open)
- The motor controller is off
- The button handlers don't broadcast S/M (no state change)
- The mesh sees a "silent" device

This is a deliberate design choice: standby should not generate mesh traffic.

## Live test (REQUIRES HUMAN)

To definitively confirm standby behavior:
1. Capture baseline mesh traffic
2. Press FUNZIONE button (or IR power)
3. Wait 30 seconds
4. Capture mesh traffic during standby
5. Press FUNZIONE again
6. Capture mesh traffic on power-on
7. Compare

**Predicted outcome:**
- During standby: 0 S/M, 0 application messages, but TIME_SYNC and NODE_SYNC continue
- On power-on: S+M burst within a few seconds

## Cross-references

- `analysis/manual_remote_pages.txt` (cod. 5.671.084.784)
- `analysis/11_POWER_STATE.md` (session 10)
- `captures/ir-session*/` (IR power button press, no mesh messages observed)
- `analysis/04_MESH_MANAGEMENT_CAPTURE.md` (session 11 mesh management)

## Conclusion

**Power state is partially observable from the mesh.**

**L0 (documented):** Power is a physical button or IR remote control.

**L1 (observed):** Power-ON broadcasts S+M (state restore after power cycle).

**L2 (observed):** Power-OFF does NOT broadcast.

**L2 (observed):** Standby does NOT broadcast anything.

**L2 (partial):** TCP 5555 connection state indicates mains power.

**L3 (rejected):** No way to remotely control power via mesh.

**L3 (rejected):** No way to distinguish ON-idle from standby via mesh alone.

— End —
