# 06 — EVEN / ODD ANALYSIS

**Date:** 2026-09-10
**Status:** MANUAL + HYPOTHESIS. Live test requires physical buttons + 2 units.

## What the official manual documents

From `analysis/manual_wifi_pages.txt`:

### Set EVEN Unit:
1. Press SPEED + MODE + FUNCTION simultaneously
2. Press in sequence: SPEED - SPEED - FUNCTION - FUNCTION - MODE - MODE
3. Press the SPEED button within 20 sec
4. All speed LEDs blink briefly

### Set ODD Unit:
1. Press SPEED + MODE + FUNCTION simultaneously
2. Press in sequence: SPEED - SPEED - FUNCTION - FUNCTION - MODE - MODE
3. Press the FUNCTION button within 20 sec
4. All speed LEDs blink briefly

## What EVEN/ODD does (per manual)

EVEN/ODD is for **coordinated natural ventilation** in installations with two units in the same room:
- EVEN unit and ODD unit alternate their mode cycles
- When EVEN is in extraction, ODD is in intake (and vice versa)
- This prevents the two units from "fighting" each other

The cycle synchronization is presumably based on the existing painlessMesh TIME_SYNC — units with synchronized clocks can compute the same cycle phase.

## Current observation

- Only 1 physical HRW unit available
- Cannot test EVEN/ODD behavior between two units
- The device's mesh behavior does not expose any EVEN/ODD role indicator

## Hypothesis: what happens at the network level

### Most likely implementation (HYPOTHESIS)
- EVEN/ODD bit stored in local EEPROM
- Affects the local cycle phase (e.g., EVEN = phase 0, ODD = phase 180°)
- No mesh application-layer traffic
- No NODE_SYNC field change

### If a paired unit exists (multi-unit scenario)
- Both units would have the same TIME_SYNC base
- Each unit computes its own phase based on EEPROM role
- Mode (M0/M1/M2/M3) switches at predetermined intervals
- Each unit independently broadcasts its own M as it cycles

**Crucially: each unit still broadcasts its own S/M independently.** The mesh sees the regular S/M stream from each unit. There is no "this is an EVEN unit" marker in any packet.

## Live test feasibility

- Cannot test with only 1 unit
- Would need 2 units in the same room
- Both units would need to be set up with different roles
- The test would observe: do the two units alternate M0↔M1? Do they broadcast in sync?

## Cross-references

- `analysis/manual_wifi_pages.txt` line 182-195: complete EVEN/ODD sequences
- `analysis/manual_wifi_pages.txt` line 288-292: ASCII diagram showing EVEN/ODD role assignment
- `research/painlessmesh_v1.4.2/mesh.hpp` and `ntp.hpp`: TIME_SYNC mechanism for cycle synchronization

## Conclusion

**EVEN/ODD is local-only at the mesh application layer.**

**L0 (documented):** EVEN/ODD is a physical button programming operation for paired installations.

**L1 (inferred):** EVEN/ODD affects the local cycle phase, not the mesh layer.

**L2 (rejected):** No network-visible indicator of EVEN/ODD state. The device's NODE_SYNC never includes any role field.

**L3 (rejected):** No way to remotely set EVEN/ODD via the mesh.

**HUMAN ACTION REQUIRED to confirm:**
1. Set unit 1 as EVEN, unit 2 as ODD (requires 2 units)
2. Observe both units' broadcasts
3. Verify they alternate mode cycles
4. Check if any mesh-level coordination happens (it shouldn't)

**Without a second unit, the EVEN/ODD feature is effectively non-functional for testing.** It is a documented capability that has no software-accessible surface in the current mesh implementation.

— End —
