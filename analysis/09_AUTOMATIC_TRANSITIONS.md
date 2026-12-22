# 09 — AUTOMATIC TRANSITIONS (AUTO NIGHT, AUTO HR%, AUTO COMFORT, TIMED BOOST)

**Date:** 2026-09-10
**Status:** All four AUTO functions analyzed. NO mesh traffic confirmed for any.

## AUTO NIGHT (light-triggered)

### What the manual says (DOCUMENTED)
- "AUTO NIGHT — always available. Press the AUTO NIGHT button to enable/disable."
- HCS models have an ambient light sensor
- Dark ambient → unit enters night mode (reduced speed)
- Light ambient → unit returns to normal speed

### What the network sees (SESSION 4/5 finding + session 10 verification)
- Light sensor is polled by the device's local firmware
- When light changes, the device adjusts speed INTERNALLY
- **NO mesh broadcast** of the speed change if the speed doesn't actually change
- **NO dedicated AUTO NIGHT status broadcast**
- The light sensor differential test (`captures/light-test/`) shows
  zero mesh messages on light transition

### Conclusion
**L0 (documented):** AUTO NIGHT is a physical button enable/disable +
local sensor-driven behavior.

**L2 (observed):** Light sensor changes do NOT generate mesh messages.
The device decides locally and may silently change speed without
notifying the mesh.

**L3 (rejected):** No way to remotely enable/disable AUTO NIGHT via mesh.
**L3 (rejected):** No way to remotely read AUTO NIGHT state via mesh.

## AUTO HR% (humidity-triggered)

### What the manual says (DOCUMENTED)
- Thresholds: 60%, 75%, 90% (default 75%, from cod. 5.671.084.784)
- Only active in RECUPERO (M0) mode
- When ambient RH exceeds threshold: device auto-switches to
  ESTRAZIONE (M2) at MAXIMUM speed (S5)
- When RH drops below threshold: device returns to M0

### What the network sees
- Humidity sensor is polled locally
- The device makes a local decision and may change mode/speed
- If mode/speed changes, the device BROADCASTS the new S/M
  (consistent with how it broadcasts all state changes)
- The mesh sees the same S/M as if a user pressed the button

### Important nuance
The mesh SEES a S5+M2 broadcast that may originate from a humidity
trigger (not a button press). But there is no flag in the broadcast
indicating "this is an auto-trigger, not a button press." The mesh
cannot distinguish.

### Conclusion
**L0 (documented):** AUTO HR% is a local sensor-driven mode change.
**L2 (inferred):** AUTO HR% state changes are reflected in S/M
broadcasts, but indistinguishable from manual button presses.

**L3 (rejected):** No way to remotely set the humidity threshold
(60/75/90) via mesh.

**L3 (rejected):** No way to remotely read the humidity threshold
or the current RH value via mesh.

## AUTO COMFORT (temperature-triggered cycle adjustment)

### What the manual says (DOCUMENTED)
- "In RECUPERO mode, the period that determines the direction
  inversion of the fans is set based on the temperature of the
  air being brought into the room: if too cold, the cycle time is
  reduced."
- Active only in M0
- Local-only decision
- No user-visible change

### What the network sees
- Cycle time is an internal parameter, not a broadcast
- The device changes the cycle locally
- **NO mesh message** for cycle time changes
- The temperature sensor value is NOT broadcast

### Conclusion
**L0 (documented):** AUTO COMFORT is a local cycle-time adjustment.

**L2 (observed):** AUTO COMFORT does NOT generate any mesh messages.
There is nothing for HA to monitor or control.

**L3 (rejected):** Not applicable — nothing to control or read.

## TIMED BOOST (30-min max-speed)

### What the manual says (DOCUMENTED)
- "Press TIMED BOOST to activate (ON) or deactivate (OFF)."
- "If TIMED BOOST is ON, the icon stays lit for 30 minutes and then
  turns off."
- "If TIMED BOOST is ON and the button is pressed, the icon turns off
  immediately."
- "If TIMED BOOST is ON, the 5-speed icon is lit:"

So TIMED BOOST:
- Forces S5 (max speed)
- Auto-expires after 30 minutes
- Returns to previous speed on expiry

### What the network sees (existing evidence)
- 6+ hours of captures show NO S5-then-S(n-1) sequence
- The only S5 we see is when user manually pressed FAN SPEED to max
- The 30-min expiry pattern has NOT been observed in any capture
- Hypothesized: TIMED BOOST expiry = S5 → S(previous) broadcast
- **HYPOTHESIS UNVERIFIED — never observed**

### Why this hasn't been observed
1. The current device may not have TIMED BOOST enabled
2. The current device may not be in a state where it would trigger
3. The 30-min window may not have aligned with any capture
4. The expiry may not broadcast at all (local-only)

### Conclusion
**L0 (documented):** TIMED BOOST is a 30-min max-speed mode with
auto-expiry.

**L2 (inferred):** TIMED BOOST activation broadcasts S5. Expiry may
broadcast the previous speed. UNVERIFIED.

**L3 (rejected):** No way to remotely trigger or cancel TIMED BOOST
via mesh. The IR remote button is the only documented interface.

## Cross-cutting observation

ALL four AUTO functions are:
- Activated/deactivated via physical button or IR remote
- Driven by local sensor input (where applicable)
- Decided by the device's local firmware
- **NOT exposed over the mesh** in any way that allows external
  software to:
  - Read the current state (enabled/disabled)
  - Read the current threshold (for HR%)
  - Read the current sensor value
  - Override the local decision

The S/M broadcasts that result from some AUTO functions are
indistinguishable from button-driven S/M.

## HCS sensor summary (DOCUMENTED + INFERRED)

| Sensor | Used for | Exposed via mesh? |
|--------|----------|-------------------|
| Humidity (RH) | AUTO HR% | NO |
| Temperature | AUTO COMFORT | NO |
| Ambient light | AUTO NIGHT | NO |

The HCS sensors are REAL (per the manual), but their values are
NEVER broadcast. They are entirely internal to the device.

## Live test (requires human)

**HUMAN ACTION REQUIRED:**

For each AUTO function, the user would need to:
1. Establish the trigger condition (e.g., turn off room lights for
   AUTO NIGHT, breathe near the device to raise RH for AUTO HR%,
   cool the room for AUTO COMFORT)
2. Capture mesh traffic for 5+ minutes
3. Look for: S/M broadcasts triggered by sensor (not button)

This is unlikely to produce different results than session 4/5
which already tested light sensor transitions with zero mesh
messages. But a definitive test requires the user to push the
RH above 75% and observe.

## HA implementation guidance

For ALL AUTO functions, the only software access is:
- Indirect: detect speed/mode change (S5/M2 burst for AUTO HR%)
- The HA system cannot enable/disable AUTO functions
- The HA system cannot read sensor values
- The HA system cannot set thresholds

This is a fundamental limitation of the device's mesh interface.

— End —
