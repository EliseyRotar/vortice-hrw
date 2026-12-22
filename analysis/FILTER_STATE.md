# FILTER STATE — Vortice 12443

Date: 2026-09-09 (session 5)

## Documented behavior (manual)

- Filter timer: 3/6/12 months (programmable), daily increment
- Filter saturation: LED D on the device + remote LCD indication
- Filter reset: via remote (filter status button) or programming sequence
- The remote can SHOW filter status

## Observed behavior

| Test | Result |
|------|--------|
| IR filter-related presses | no dedicated filter button on the user's remote (10 buttons: power, speed, auto night, timed boost, recovery, auto comfort, humidity, supply, extraction, natural) |
| Mesh traffic during any IR press | only S/M broadcasts |
| Boot with filter alarm | NOT TESTED (filter not saturated) |
| Filter reset via remote | NOT TESTED (no filter button on remote) |

## Analysis

The user's remote (1.662.000.089) has NO dedicated filter button. The
manual's "filter status on remote LCD" refers to the filter alarm icon
appearing on the LCD when the device signals saturation — the remote
displays it but cannot reset it.

Filter reset is done via the device's programming sequence (physical
buttons) or possibly automatically when the filter is replaced.

## Mesh exposure

- Filter state: NOT mesh-observable (no broadcast observed)
- Filter reset: NOT mesh-controllable (no command exists)
- The filter timer is local-only state

## Conclusion

Filter state is UNSUPPORTED over the mesh. The only observable filter
indication is physical (LED D on the device, LCD icon on the remote).
