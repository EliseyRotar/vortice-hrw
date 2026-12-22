# 09 — AUTOMATIC FUNCTIONS REAUDIT

**Date:** 2026-09-10
**Status:** All 4 AUTO functions analyzed. Most produce no mesh traffic.

## AUTO NIGHT (light sensor)

### What the manual says
- HCS models only
- "Press AUTO NIGHT to enable/disable"
- "AUTO NIGHT is always available"
- Ambient light sensor determines auto night mode

### Light sensor test (session 4/5)
- Light OFF/ON cycles with speed 3
- **0 mesh messages** on light transition
- AUTO NIGHT decision is local-only

### Session 11 verification
- 2-minute passive observation
- 0 device-originated app messages
- Consistent: no AUTO NIGHT → mesh traffic

### Conclusion
**L0/L1 (documented, not exposed):** AUTO NIGHT is local sensor decision. No mesh traffic.

## AUTO HR% (humidity threshold)

### What the manual says
- Thresholds: 60%, 75%, 90% (default 75%)
- Only active in M0 (Recupero)
- Humidity > threshold → device switches to M2+S5 (extraction at max speed)
- Humidity < threshold → returns to M0

### Observations
- 0 AUTO HR% trigger events observed in 6+ hours of capture
- Cannot test without controlled humidity

### Indirect evidence
- If AUTO HR% triggered, device would broadcast S5+M2 (as if user pressed FAN SPEED)
- 2 unexplained S1 events at 15:05:02 and 15:06:15 (session 4/5)
- These could be AUTO HR% deactivation (return from M2+S5 to M0?)
- But 73s interval is not consistent with humidity threshold crossing

### Conclusion
**L0 (documented, not directly observed):** AUTO HR% is local. If it triggers, S5+M2 is broadcast (indistinguishable from manual button press).

## AUTO COMFORT (temperature-driven)

### What the manual says
- Active in M0 only
- "If incoming air too cold, cycle time is reduced"
- No user-visible change

### Observations
- Cycle time is internal parameter
- Not broadcast
- Cannot test without temperature control

### Conclusion
**L0 (documented, not exposed):** AUTO COMFORT is local cycle-time adjustment. No mesh traffic.

## TIMED BOOST (30-minute timer)

### What the manual says
- "Press TIMED BOOST to activate (ON) or deactivate (OFF)"
- "If TIMED BOOST is ON, the icon stays lit for 30 minutes and then turns off"
- "If TIMED BOOST is ON and the button is pressed, the icon turns off immediately"
- "If TIMED BOOST is ON, the 5-speed icon is lit"

### Observations
- 6+ hours of capture, no S5→S(previous) sequence
- 17:04:41-43 event: S4 → S5 → S1 in 2 seconds
  - This could be: user pressed FAN SPEED button (S4) → TIMED BOOST activated (S5) → ??? → S1
  - But the timing is too short for 30-min expiry
  - More likely: button presses for FAN SPEED (cycling) + something else
- 15:05:02 and 15:06:15 unexplained S1 events
  - 73s apart, not 30 minutes
  - Likely unrelated to TIMED BOOST

### Test that would verify TIMED BOOST behavior
1. Activate TIMED BOOST (IR remote)
2. Wait 30 minutes
3. Capture mesh traffic at the 30-min boundary
4. If S5 → S(previous) is observed at 30 min, TIMED BOOST broadcasts expiry

### Conclusion
**L0 (documented, activation not directly observed):** TIMED BOOST may broadcast S5 on activation and S(previous) on expiry. UNVERIFIED.

## Pattern analysis of S/M events

Looking at the 40 device-originated S/M events with timestamps (session 4/5):
- Most events are clearly user button presses
- 2 unexplained S1 events (15:05:02, 15:06:15) - 73s apart
- 0 events with TIMED BOOST pattern (S5 → long wait → S(previous))
- 0 events with AUTO HR% pattern (S5 → S1 transition)

**The 2 unexplained S1 events are NOT consistent with any documented AUTO function.**

Possible explanations:
- Local-only AUTO NIGHT state change (not broadcast)
- Remote control via separate HRW (not in our test setup)
- Some internal state change (e.g., mode restore)
- Power-related transition

## What the manual says about mesh visibility of AUTO

The manual is silent on any network traffic for AUTO functions. It describes:
- "The icon stays lit for 30 minutes" — local LED
- "The device auto-switches to extraction at maximum speed" — local motor

**The manual does not describe ANY mesh traffic for AUTO functions.**

## Implementation hypothesis (most likely)

Vortice firmware AUTO handlers:
1. Read sensor at intervals
2. Compare to threshold
3. Change local state (motor speed/mode)
4. If state changed: call `mesh.sendBroadcast("S<n>\\r")` or `mesh.sendBroadcast("M<n>\\r")`
5. The mesh sees the same S/M as for button presses (indistinguishable)

This is **consistent** with our observations but **unprovable** without environmental control.

## What would prove AUTO functions are mesh-broadcasted

| Test | Required | Predicted |
|------|----------|-----------|
| Raise humidity > 75% | humidifier | S5+M2 broadcast |
| Lower light below threshold | cover sensor | (NO broadcast if not changing speed) |
| Cool incoming air | open window | (NO broadcast) |
| Activate TIMED BOOST | IR button | S5 broadcast (if motor speed changes) |
| Wait 30 min | patience | S(previous) broadcast (if speed changes) |

## Conclusion

| AUTO function | Mesh effect | Confidence |
|---------------|-------------|------------|
| AUTO NIGHT | None observed | high |
| AUTO HR% | Indirect (S5+M2 if triggered) | medium |
| AUTO COMFORT | None (cycle time is internal) | high |
| TIMED BOOST (activation) | S5 broadcast (HYPOTHESIS) | low |
| TIMED BOOST (expiry) | S(previous) broadcast (HYPOTHESIS) | low |

**AUTO functions do not have a dedicated mesh traffic channel.** They use the same S/M broadcast channel as button presses.

**HUMAN ACTION REQUIRED** to definitively test TIMED BOOST and AUTO HR% (requires environmental control or 30-min patience).
