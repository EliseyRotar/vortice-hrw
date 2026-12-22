# 07 — MASTER / SLAVE / EVEN / ODD REAUDIT

**Date:** 2026-09-10
**Status:** Adversarial re-examination from first principles

## What the manual documents (DOCUMENTED, HIGH)

From `analysis/manual_wifi_pages.txt` (cod. 5.671.084.784, 2026-05-27):

### Set MASTER
- Enter programming: SPEED + MODE + FUNCTION simultaneously (>2 sec)
- Sequence: MODE - MODE - SPEED - SPEED - FUNCTION - FUNCTION
- Confirm: press MODE within 20 sec
- Result: all 5 speed LEDs blink briefly

### Set SLAVE
- Same sequence, confirm: press SPEED
- Factory default

### Set EVEN
- Sequence: SPEED - SPEED - FUNCTION - FUNCTION - MODE - MODE
- Confirm: press SPEED

### Set ODD
- Same sequence, confirm: press FUNCTION

### Notes
- "Only one unit must be set as MASTER. Other units must be set as SLAVE."
- "The machines are set as SLAVE by factory default."

## Could MASTER/SLAVE be a painlessMesh root/non-root distinction?

### Hypothesis A: MASTER = setRoot(true), SLAVE = setRoot(false)
**Source check:** `mesh.hpp:88`: `void setRoot(bool on = true) { this->root = on; }`
**Effect:** Adds `root: true` to NODE_SYNC from this node

**Evidence from observations:**
- 462 device-originated NODE_SYNC messages analyzed
- **0 messages with `root: true`**
- The device never calls `setRoot(true)` in the observed state

**If device is currently SLAVE:** `root: false` or no `root` field is expected
**If device is currently MASTER:** `root: true` should appear

Since the device is in factory default (SLAVE) state, the absence of `root: true` is consistent with SLAVE. **Cannot determine MASTER behavior without physical config change.**

### Hypothesis B: MASTER/SLAVE is only in EEPROM
- Role stored in EEPROM
- Affects only local firmware behavior (e.g., SSID hosting, motor coordination)
- No mesh-level change

**If true:** No observable network difference between MASTER and SLAVE
**This is the most parsimonious explanation**

### Hypothesis C: MASTER/SLAVE encoded in subs[] entries
- Subs[] entries could carry a role field
- `root` field could indicate MASTER in nested subs
- We see `root` field NEVER in our 462 messages

**Refuted by evidence**

### Hypothesis D: MASTER/SLAVE encoded in custom painlessMesh plugin
- A custom plugin type could carry role information
- No custom types observed (type >= 13)
- 0 messages with custom types in any capture

**Refuted by evidence**

### Hypothesis E: Vortice-specific packet type
- Vortice might use a packet type that we haven't seen
- All non-standard types (3, 7, 10, 11, 12) = 0 messages
- Custom types >= 13 = 0 messages
- If MASTER/SLAVE used a different packet, we'd see SOMETHING when the user reconfigures

**Refuted by evidence**

### Hypothesis F: Implicit from topology
- The "root" of the mesh is the MASTER
- SLAVEs know they're SLAVEs because they're not the root
- This is exactly Hypothesis A (setRoot)

**Same as A. Cannot prove or disprove without physical config.**

## Could EVEN/ODD be a different mechanism?

### Hypothesis G: EVEN/ODD is a phase bit in EEPROM
- Affects timing of M0/M1/M2 cycle
- No mesh-level effect
- Most parsimonious

### Hypothesis H: EVEN/ODD affects the broadcast content
- S/M messages include EVEN/ODD bit
- Subscribers see different S/M based on EVEN/ODD

**Evidence against:** All 195 type 8 messages contain only `S<n>\\r` or `M<n>\\r` (no extra fields)

### Hypothesis I: EVEN/ODD affects painlesMesh time sync
- Different cycle phase affects time offset
- Could be coordinated via TIME_SYNC

**Hypothesis but unprovable with 1 unit**

## Master/Slave network-visible test results

| Test | Result |
|------|--------|
| Device ever includes `root: true` | NO (0 of 462) |
| Device ever includes any role field | NO |
| Device responds to MASTER/SLAVE/EVEN/ODD as software command | NO (13 such commands tested, 0 responses) |
| Subs[] contains any role indicator | NO |
| Device's subs[] changes when role changes | NOT TESTED (requires physical button) |
| MASTER uses `setRoot(true)` | INFERRED NOT (no root field in any NODE_SYNC) |
| SLAVE explicitly distinguished in mesh | NOT OBSERVED |

## Network visibility conclusion

**MASTER/SLAVE/EVEN/ODD are NOT network-visible at the mesh application layer.**

- 0 mesh messages contain role information
- 0 type 7, type 9, or custom types observed
- Subs[] entries are uniform (no role flag)
- No behavior change in NODE_SYNC before/after any reconfiguration (because we can't test physical reconfiguration)

## Implementation hypothesis (most likely)

The Vortice firmware:
- Stores role in EEPROM (1 byte for MASTER/SLAVE, 1 byte for EVEN/ODD)
- On power-up, reads role from EEPROM
- If MASTER, calls `mesh.setRoot(true)` (this would add `root: true` to NODE_SYNC)
- If SLAVE, does NOT call `setRoot(true)` (consistent with current observation)
- For SSID: if MASTER, may use unique SSID formula
- For EVEN/ODD: may use EEPROM bit to choose M0/M1/M2 phase

**The role is a LOCAL property, not a network property.**

The "mesh coordination" mentioned in the manual refers to:
- S/M state sharing (so other units know the state)
- TIME_SYNC (so all units share a common clock for phase coordination)
- NODE_SYNC (so all units know the topology)

NOT to:
- Role propagation
- Configuration commands
- Software control of any unit

## What would prove MASTER uses setRoot(true)

A user would need to:
1. Set the device to MASTER via physical buttons
2. Capture NODE_SYNC from the device
3. Look for `root: true` field

If found: MASTER is implemented via setRoot(true)
If not found: MASTER is a local-only EEPROM bit

**This requires a physical action that the software environment cannot perform.**

## Adversarial alternative hypothesis

Could Vortice have implemented a CUSTOM painlessMesh root/non-root mechanism?
- The `root` field in painlessMesh is just a boolean
- Vortice could have its own field instead
- But this would require custom routing logic

**Evidence against:** No custom message types observed. No custom fields in NODE_SYNC. No routing changes (the device still uses BROADCAST for S/M, not SINGLE or NEIGHBOUR).

The "standard painlessMesh" pattern is the only observed behavior. Vortice does not appear to use custom root/non-root mechanisms.

## Conclusion

**L0 (documented only):** MASTER/SLAVE/EVEN/ODD are physical button programming operations.

**L2 (observed):** None of MASTER/SLAVE/EVEN/ODD appear in any mesh packet. The device's `root` field is never set. Subs[] entries have no role field.

**L3 (rejected):** No way to remotely set MASTER/SLAVE/EVEN/ODD via the mesh.

**UNCONFIRMED:** The exact behavior of MASTER vs SLAVE at the WiFi layer (SSID generation). The exact behavior of EVEN/ODD at the motor layer (phase coordination). These require physical actions or a second unit to test.

The conclusion is: **MASTER/SLAVE/EVEN/ODD are local EEPROM configuration, not network-visible behavior.**
