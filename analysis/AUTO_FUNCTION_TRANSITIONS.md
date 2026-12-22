# AUTO FUNCTION TRANSITIONS — Vortice 12443

Date: 2026-09-09 (session 5)

## AUTO NIGHT (light sensor)

| Test | Result | Evidence |
|------|--------|----------|
| Enable/disable via IR | NO mesh message | session 1+2 |
| Light OFF/ON with Auto Night ON | NO mesh message | light test (session 4) |
| Speed forced to min at night | NOT mesh-observable | internal only |

Conclusion: Auto Night transitions are NOT mesh-observable. The light
sensor forces min speed internally without broadcasting.

## AUTO HR% (humidity sensor)

| Test | Result | Evidence |
|------|--------|----------|
| Enable/disable via IR | NO mesh message | session 1+2 |
| Threshold change via IR | NO mesh message | session 1+2 |
| Humidity crossing threshold | NOT TESTED | cannot raise room humidity |

Conclusion: UNKNOWN whether Auto HR% triggering broadcasts S5/M2.
The manual says it "selects extraction at max speed" — if that state
change goes through the same handler as IR speed/mode changes, it WOULD
broadcast. This remains the single most important untested path.

## AUTO COMFORT (temperature sensor)

| Test | Result | Evidence |
|------|--------|----------|
| Enable/disable via IR | NO mesh message | session 1+2 |
| Cycle time change | NOT mesh-observable | no cycle messages exist |

Conclusion: Auto Comfort is local-only. Cycle timing is not broadcast.

## TIMED BOOST (30-min timer)

| Test | Result | Evidence |
|------|--------|----------|
| Enable/disable via IR | NO mesh message | session 1+2 |
| Activation | NO S5 broadcast observed | session 2 (boost press produced nothing) |
| Deactivation | HYPOTHESIS: broadcasts S<previous> | unexplained S1 at 15:05:02 |
| Auto-expiry after 30 min | NOT TESTED | needs 35-min capture |

Conclusion: Timed Boost activation is silent (temporary override, not a
speed change). Deactivation MAY broadcast the restored speed. Needs one
35-minute capture to confirm.

## Summary

| Function | Activation broadcast? | Deactivation broadcast? | Sensor transition broadcast? |
|----------|----------------------|------------------------|------------------------------|
| Auto Night | NO | NO | NO (light test) |
| Auto HR% | NO | NO | UNKNOWN (humidity untestable) |
| Auto Comfort | NO | NO | NO (no cycle messages) |
| Timed Boost | NO | HYPOTHESIS: S<prev> | UNKNOWN (30-min expiry untested) |
