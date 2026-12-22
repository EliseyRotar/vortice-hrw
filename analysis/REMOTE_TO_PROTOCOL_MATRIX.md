# REMOTE TO PROTOCOL MATRIX — Vortice 12443 IR remote → mesh traffic

Date: 2026-09-09 (session 4)
Method: timed capture + user button presses (2 sessions, multi-press)
Legend: DOCUMENTED / OBSERVED / EXPERIMENTALLY VERIFIED / INFERRED / UNKNOWN

## Remote button inventory (from manual + user's remote)

| # | Button (icon) | Function | LCD icon |
|---|---------------|----------|----------|
| 1 | Circle | POWER (standby toggle) | — |
| 2 | Propeller | FAN SPEED (cycles 1-5) | 1-5 fan icons |
| 3 | Cloud + moon | AUTO NIGHT toggle | moon icon |
| 4 | Bar chart + up arrow | TIMED BOOST toggle | boost icon (30 min) |
| 5 | House + X | HEAT RECOVERY (M0) | recovery icon |
| 6 | House + thermometer | AUTO COMFORT toggle | comfort icon |
| 7 | House + water drop | HUMIDITY THRESHOLD (OFF/LOW/MED/HIGH) | 1-3 drops |
| 8 | House + arrow in | AIR SUPPLY (M1) | intake icon |
| 9 | House + arrow through | EXTRACTION (M2) | extraction icon |
| 10 | House + double arrows | NATURAL VENTILATION (M3) | natural icon |

## Observed mesh behavior per button (EXPERIMENTALLY VERIFIED)

| Button | Mesh message | Notes |
|--------|--------------|-------|
| POWER | NONE | standby toggle is local-only |
| FAN SPEED | `S<1-5>\r` broadcast | one message per speed change |
| AUTO NIGHT | NONE | local-only toggle |
| TIMED BOOST | NONE | local-only toggle (30 min timer) |
| HEAT RECOVERY | `M0\r` broadcast | |
| AUTO COMFORT | NONE | local-only toggle |
| HUMIDITY THRESHOLD | NONE | local-only setting |
| AIR SUPPLY | `M1\r` broadcast | |
| EXTRACTION | `M2\r` broadcast | |
| NATURAL VENTILATION | `M3\r` broadcast | |

## Remote full-state sync behavior (OBSERVED, session 2)

The remote transmits its FULL state on every button press (manual: "Il
telecomando trasmette all'apparecchio il suo stato di default"). Evidence:

- 15:04:20 S1 + 15:04:21 M2 = single EXTRACTION press
  (remote transmitted speed=1 AND mode=2 together)
- 15:05:02 S1 = unexplained broadcast (candidate: TIMED BOOST deactivation
  restoring previous speed, or remote state sync)
- 15:06:15 S1 = unexplained broadcast (same candidates)

This means the device broadcasts S/M pairs when the remote syncs state,
even if only one dimension changed on the device.

## Light sensor test (EXPERIMENTALLY VERIFIED, negative)

- AUTO NIGHT state set, speed 3, room light OFF/ON cycles
- Result: ZERO mesh messages during light transitions
- Conclusion: ambient light sensor does NOT broadcast over mesh
- AUTO NIGHT forces min speed internally without mesh notification

## Humidity sensor test (NOT YET DONE)

- Would require humidity crossing the threshold (60/75/90%) while capturing
- User cannot easily change room humidity
- UNKNOWN: whether Auto HR% triggering broadcasts S5/M2

## Confidence summary

| Capability | Mesh observable? | Confidence |
|-----------|------------------|------------|
| Speed change (IR) | YES (S broadcast) | EXPERIMENTALLY VERIFIED |
| Mode change (IR) | YES (M broadcast) | EXPERIMENTALLY VERIFIED |
| Power toggle | NO | EXPERIMENTALLY VERIFIED (negative) |
| Auto Night toggle | NO | EXPERIMENTALLY VERIFIED (negative) |
| Timed Boost toggle | NO | EXPERIMENTALLY VERIFIED (negative) |
| Auto Comfort toggle | NO | EXPERIMENTALLY VERIFIED (negative) |
| Humidity threshold | NO | EXPERIMENTALLY VERIFIED (negative) |
| Light sensor transition | NO | EXPERIMENTALLY VERIFIED (negative) |
| Humidity sensor transition | UNKNOWN | not testable in current environment |
| Remote full-state sync | YES (S+M pairs) | OBSERVED |
