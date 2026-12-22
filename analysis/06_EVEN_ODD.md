# 06 — EVEN / ODD PAIRING ANALYSIS

**Date:** 2026-09-10
**Status:** Manual documentation + observation. Live test not possible.

## What the manual says (DOCUMENTED)

From `analysis/manual_wifi_pages.txt`:

> EVEN/ODD assignment is part of the programming mode. The button
> sequence `V V F F M M` followed by `V` (EVEN) or `F` (ODD)
> configures a unit's role in a paired installation.

In paired installations:
- Two units installed in the same room
- They must alternate their direction cycle
- EVEN unit: extracts (M2) during one half-cycle, intakes (M1) during the other
- ODD unit: opposite — intakes when EVEN extracts, extracts when EVEN intakes

This prevents the two units from "fighting" each other (one blowing
out while the other blows in).

## Implementation hypothesis (HYPOTHESIS)

EVEN/ODD is a **local-only** setting. The paired units:
1. Are on the same mesh (via MASTER's VOR_XXXXXXXX SSID)
2. Each unit knows its own role (EVEN/ODD) from EEPROM
3. Each unit independently times its mode-switching cycle
4. The roles are deterministic (EVEN units switch at the start of an
   even-numbered cycle, ODD at odd-numbered)

The cycle is presumably synchronized via the existing painlessMesh
TIME_SYNC. If both units have synchronized clocks, they can compute
the same "cycle number" and switch modes at the right boundary.

## Evidence

- No EVEN/ODD-related broadcasts in any capture
- No "cycle number" or "phase" field in any painlessMesh message
- The manual does not document any mesh traffic for EVEN/ODD
- painlessMesh source has no concept of paired roles

This is consistent with EVEN/ODD being a **local cycle phase
selector** that does not require explicit mesh communication.

## Live test feasibility

EVEN/ODD programming requires:
1. Two physical HRW units (we have only 1)
2. Pressing physical buttons in a specific order
3. Waiting for a complete mode cycle to observe behavior

With only one unit, we cannot observe the alternating behavior.
We could observe:
- Whether the device switches modes (M0 <-> M1) on a timer
- Whether the mesh broadcasts the mode switch
- The frequency of the mode switching (typically 30-60 seconds)

In existing captures:
- The device does broadcast M0/M1/M2/M3 transitions (observed)
- The mode change is presumably triggered by AUTO COMFORT or by
  user input, not by EVEN/ODD pairing

In the current device (default factory state, no MASTER configured),
EVEN/ODD is not actively relevant. It's only relevant in a paired
installation.

## Conclusion

**L0 (documented):** EVEN/ODD pairing is a physical button configuration
for installations with two units.

**L1 (inferred):** EVEN/ODD is a local-only setting. It controls the
unit's phase in a 2-unit alternating cycle, but does not require any
mesh-layer communication.

**L2 (rejected):** No application-layer EVEN/ODD notification packets
exist or are needed.

**L3 (rejected):** No way to remotely set EVEN/ODD via the mesh.

— End —
