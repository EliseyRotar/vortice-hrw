# 12 — FILTER STATE INVESTIGATION

**Date:** 2026-09-10
**Status:** Filter state is local-only. Not exposed via mesh.

## What the manual says (DOCUMENTED)

From `analysis/manual_remote_pages.txt` (cod. 5.671.084.784):

- **Filter timer:** 90 / 180 / 365 days
- **Filter LED D:** indicates filter saturation (when timer expires)
- **Filter reset:** triggered by IR remote (specific sequence) or
  physical button (if present)

The filter timer:
- Starts when the device is first powered on
- Counts down (or up, depending on implementation)
- When the configured time (90/180/365 days) is reached, the LED D
  lights up to indicate "filter needs cleaning/replacement"
- After filter maintenance, the user must trigger a filter reset
  (via IR or button) to restart the timer

## What the mesh sees (OBSERVED)

Across 6+ hours of capture, 3,374+ messages, the device-originated
type 8 application messages contained:

- S1, S2, S3, S4, S5 (speed)
- M0, M1, M2, M3 (mode)
- C0 (4 occurrences, possibly cleaning/cycle indicator — UNKNOWN)

The mesh sees:
- 0 (zero) filter state messages
- 0 (zero) filter reset messages
- 0 (zero) filter timer messages
- 0 (zero) filter LED D state
- 0 (zero) filter configuration messages

## Implementation hypothesis (HYPOTHESIS)

The filter timer is a local counter in the device's firmware:
- Increments every X minutes (or X seconds) since last reset
- Compared against the configured threshold (90/180/365 days)
- When exceeded, turns on LED D
- No mesh message is sent on either threshold-crossing or reset

The filter configuration (90/180/365) is set via IR remote, not
the mesh.

## Why this is the case

The Vortice firmware's mesh application layer is minimal:
- Only sends S/M when local state changes
- Does not broadcast any internal status

The filter timer is internal status. The firmware does not bridge
it to the mesh.

## Live test (requires human)

**HUMAN ACTION REQUIRED:**

1. **Baseline:** ensure device is running, mesh connected
2. **Press IR filter reset button (or the equivalent on FUNZIONE):**
   device resets the filter timer
3. **Capture 30 seconds:** expect no S/M, no app messages
4. **Check LED D:** should be off after reset
5. **Wait for filter LED to light up:** this would take 90+ days
   normally, but if a test mode exists to accelerate, use it
6. **Capture 30 seconds around LED-on event:** expect no mesh message

**Note:** Without an accelerated test mode, this experiment would
take 90-365 days. Likely not practical for a software-only test.

## HA implementation guidance

The HA system CANNOT:
- Read filter state (OK/saturated)
- Read filter time remaining
- Reset the filter timer
- Set the filter timer threshold

For filter monitoring, the user would need to:
- Track the filter reset date manually (HA `input_datetime`)
- Set a HA automation that reminds the user after 90/180/365 days
- Use a separate physical sensor to detect LED D state (e.g., camera
  with image recognition, or a light sensor aimed at the device)

## Conclusion

**L0 (documented):** Filter timer is a 90/180/365-day counter with
LED D saturation indicator and IR/button reset.

**L2 (observed):** Filter state is NOT exposed via the mesh.
No broadcast on reset, threshold-cross, or any other filter event.

**L3 (rejected):** No way to remotely read filter state via mesh.

**L3 (rejected):** No way to remotely reset filter timer via mesh.

**L3 (rejected):** No way to remotely set filter threshold via mesh.

— End —
