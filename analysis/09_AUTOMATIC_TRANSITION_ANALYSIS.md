# 09 — AUTOMATIC TRANSITION ANALYSIS

**Date:** 2026-09-10
**Status:** MANUAL + ANALYSIS. Live test requires physical/environmental conditions.

## AUTO NIGHT (light sensor triggered)

### Manual specification
- HCS models have an ambient light sensor
- AUTO NIGHT toggles via the AUTO NIGHT button (or programming)
- Dark → night mode (reduced speed)
- Light → normal speed

### Session 4/5 finding (light sensor test)
- Speed = 3, AUTO NIGHT enabled
- Light off/on cycles (multiple)
- **0 mesh messages observed on light transitions**
- CONCLUSION: ambient light sensor changes do NOT broadcast over mesh

### Session 11 verification
- 2-minute passive observation with no user interaction
- 0 device-originated app messages
- Consistent with session 4/5: AUTO NIGHT is local-only

### Conclusion
**L0 (documented):** AUTO NIGHT is a sensor-driven mode change.

**L1 (observed):** Light sensor transitions do NOT generate mesh messages.

**L3 (rejected):** No way to remotely read AUTO NIGHT state.

## AUTO HR% (humidity threshold)

### Manual specification
- Thresholds: 60%, 75%, 90% (default 75%, from cod. 5.671.084.784)
- Only active in RECOVERY (M0) mode
- Humidity > threshold → device auto-switches to EXTRACTION (M2) at MAXIMUM speed (S5)
- Humidity < threshold → return to RECOVERY

### Session 4/5 observation
- AUTO HR% test: humidity threshold was changed during testing, possibly disabling the feature
- No observed mesh message specifically attributable to AUTO HR% trigger

### Indirect evidence
- 2 unexplained S1 broadcasts at 15:05:02 and 15:06:15 in session 4/5
- HYPOTHESIS: could be AUTO HR% trigger or TIMED BOOST expiry
- **UNCONFIRMED** — would need controlled humidity change

### Conclusion
**L0 (documented):** AUTO HR% is a sensor-driven mode change.

**L2 (inferred):** If triggered, the device would broadcast S5+M2 (state change to max extraction).

**L3 (rejected):** No way to remotely set humidity threshold or read current RH.

**HUMAN ACTION REQUIRED:** Increase humidity above 75% to trigger AUTO HR%, observe mesh.

## AUTO COMFORT (temperature-driven)

### Manual specification
- Active only in M0 (recovery) mode
- Adjusts cycle time (direction reversal period) based on incoming air temperature
- If too cold: cycle time is reduced
- No user-visible change

### Observation
- Cycle time is an internal parameter
- No broadcast expected
- Not testable without precise temperature control

### Conclusion
**L0 (documented):** AUTO COMFORT is a sensor-driven cycle adjustment.

**L2 (rejected):** No broadcast expected; cycle time has no mesh-visible side effect.

**L3 (rejected):** Not applicable — nothing to control or read.

## TIMED BOOST (30-minute max-speed)

### Manual specification
- Press TIMED BOOST to activate (ON) or deactivate (OFF)
- Icon stays lit for 30 minutes
- Auto-expires after 30 minutes
- Returns to previous speed on expiry
- Press button again to cancel early

### Session 4/5 observation
- 6+ hours of capture, no S5-then-S(previous) sequence observed
- HYPOTHESIS: TIMED BOOST expiry = S5 → S(previous) broadcast
- **UNVERIFIED** — would need to activate TIMED BOOST and wait 30 minutes

### Session 11 passive observation
- 2 minutes of pure listen
- 0 S/M traffic (consistent with no user interaction)
- No TIMED BOOST-related traffic

### Conclusion
**L0 (documented):** TIMED BOOST is a 30-min timed mode with auto-expiry.

**L2 (inferred):** Activation may broadcast S5. Expiry may broadcast S(previous). UNVERIFIED.

**L3 (rejected):** No way to remotely trigger or cancel TIMED BOOST.

**HUMAN ACTION REQUIRED:**
1. Press TIMED BOOST button
2. Wait 30+ minutes
3. Observe mesh for S5 → S(previous) sequence at the 30-min boundary
4. Document the actual sequence

## Cross-cutting observation

ALL four AUTO functions are:
- Activated/deactivated via physical button or IR remote
- Driven by local sensor input (where applicable)
- Decided by the device's local firmware
- **NOT exposed over the mesh** in any way that allows external software to:
  - Read the current state (enabled/disabled)
  - Read the current threshold (for HR%)
  - Read the current sensor value
  - Override the local decision

The S/M broadcasts that result from some AUTO functions (e.g., AUTO HR% triggering S5+M2) are **indistinguishable from button-driven S/M**.

## Implementation hypothesis

The Vortice firmware's AUTO function handlers:
1. Poll sensors at regular intervals (HCS sensors)
2. Compare against thresholds
3. Make local decisions (mode change, speed change, cycle time)
4. If the local decision changes S/M state, call `mesh.sendBroadcast("S<n>\r")` or `mesh.sendBroadcast("M<n>\r")`
5. The mesh sees the S/M as if it were a button press

There is no flag, no "auto_triggered" marker, no separate "auto function state" broadcast.

## HCS sensor summary (DOCUMENTED + INFERRED)

| Sensor | Used for | Exposed via mesh? |
|--------|----------|-------------------|
| Humidity (RH) | AUTO HR% | NO |
| Temperature | AUTO COMFORT | NO |
| Ambient light | AUTO NIGHT | NO |

The HCS sensors are REAL (per the manual), but their values are NEVER broadcast.

## Live test (REQUIRES HUMAN + ENVIRONMENTAL CONTROL)

| Test | Required conditions | Time | Value |
|------|---------------------|------|-------|
| TIMED BOOST | Press button, wait 30 min | 30 min | HIGH |
| AUTO HR% | Raise humidity > 75% | 15 min | MEDIUM |
| AUTO NIGHT | Light on/off cycle | 10 min | LOW (already done) |
| AUTO COMFORT | Change temperature | 60 min | LOW |

**Without environmental control, only the TIMED BOOST test is practically feasible.**

## Conclusion

**All four AUTO functions are L0 (documented) at the mesh application layer.**

The device has the sensors and the AUTO function logic, but the mesh only sees the resulting S/M changes — not the sensor values or the auto-function state.

The S/M changes that result from AUTO functions are identical to button-driven S/M. External software cannot distinguish them.

— End —
