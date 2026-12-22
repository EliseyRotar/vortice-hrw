# 07 — MASTER / SLAVE / EVEN / ODD

Date: 2026-09-10
Status: Verified from manual; current device state UNKNOWN

## What the manual documents (Section 9.1)

### Default state
- All units are **SLAVE by factory default** (one unit must be promoted to MASTER)
- A mesh network has **exactly ONE MASTER**; all other units are SLAVE

### MASTER / SLAVE function (per manual)
- The MASTER coordinates mesh formation
- The MASTER's MAC determines the unique SSID (VOR_XXXXXXXX)
- SLAVE units join the MASTER's SSID

### EVEN / ODD function (per manual)
- EVEN units extract (M2) during M3 (Natural Vent) mode
- ODD units intake (M1) during M3 (Natural Vent) mode
- This pairing creates a cross-flow ventilation effect between rooms
- The natural-vent pair balance requires EQUAL numbers of EVEN and ODD units

### How to set
- Programming mode entry: VELOCITÀ + MODALITÀ + FUNZIONE (all 3 simultaneously) for >2 sec
- Then enter the sequence for the desired operation
- Then press the confirm key
- All 5 speed LEDs blink briefly to confirm

### Side effects on the network
- **Setting MASTER/MASTER on a different unit**: causes the OLD master to demote to SLAVE. The mesh re-organizes.
- **Setting EVEN/ODD**: does not affect mesh topology, only local EEPROM and behavior during M3.
- **No mesh traffic** is produced by these operations (per manual silence and lack of observed evidence).

## Current state (UNKNOWN, cannot test)

The current device could be:
- MASTER (if it was the first one configured in the user's setup)
- SLAVE (factory default)
- EVEN or ODD (for M3 pairing)

We **cannot determine** the current state without:
- A button press sequence to query (the manual doesn't describe one)
- A direct EEPROM read (requires physical access or firmware exploit)
- A packet capture during the brief LED blink (would need to correlate with manual operation)

## How HA can interact with these states

**Cannot directly** (no mesh command exists for these states).

**Indirect options** (none software-only):
- IR remote cannot change these (per manual: only physical button programming)
- No state broadcast means HA cannot mirror these states

**Recommendation for HA**: Treat MASTER/SLAVE/EVEN/ODD as **out-of-scope**. The user configures these once at install time and never changes them. HA doesn't need to know.

— End —
