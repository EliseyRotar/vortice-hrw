# PROGRAMMING PROTOCOL — Vortice 12443

Date: 2026-09-09 (session 5)

## Documented programming sequences (manual)

All sequences start with: press VELOCITÀ + MODALITÀ + FUNZIONE
simultaneously (enter programming mode), then a button sequence, then a
confirmation button within 20 seconds.

| Function | Sequence | Confirm |
|----------|----------|---------|
| Set MASTER | M-M-V-V-F-F | MODALITÀ |
| Set SLAVE | M-M-V-V-F-F | VELOCITÀ |
| Set EVEN | V-V-F-F-M-M | VELOCITÀ |
| Set ODD | V-V-F-F-M-M | FUNZIONE |
| Set unique SSID | M-M-V-V-M-M | VELOCITÀ |
| Reset SSID global | M-V-F-M-V-F | MODALITÀ |
| Reset SSID local | M-M-V-V-M-M | VELOCITÀ |

(M=MODALITÀ, V=VELOCITÀ, F=FUNZIONE)

## Mesh behavior during programming

NOT YET TESTED. The key question: does entering programming mode,
changing configuration, or saving produce mesh traffic?

## Hypothesis

Based on all prior evidence (only S/M broadcasts exist), programming
sequences most likely produce NO mesh traffic. Configuration is
local-only. However, the SSID change sequence would cause the WiFi
network to change (VORTICE_HRW → VOR_XXXXXXXX), which IS observable
externally (network disappears).

## Test plan (requires user)

1. Start capture
2. User enters programming mode (3 buttons simultaneously)
3. User performs a sequence (e.g., set EVEN)
4. User confirms within 20s
5. Capture all traffic
6. Compare with baseline

## Status

UNKNOWN — pending user availability for the physical sequence.
