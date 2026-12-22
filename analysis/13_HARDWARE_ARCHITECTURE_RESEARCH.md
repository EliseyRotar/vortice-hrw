# 13 — HARDWARE ARCHITECTURE RESEARCH

**Date:** 2026-09-10
**Status:** Without opening the device. Public information only.

## What is known (from earlier sessions)

The Vortice HRW 30 MONO EVO HCS WiFi uses:
- **WiFi module**: ESP32 (confirmed by painlessMesh compatibility, MAC pattern, BSSID)
- **Mesh protocol**: painlessMesh v1.4.2 (confirmed by source correlation)
- **AP TCP port**: 5555 (standard painlessMesh)

## PCB and component information (PUBLIC)

The Vortice HRW uses a 1.247.000.210 board (or similar, per public parts listing) and a 1.662.000.089 remote control unit. These are documented on Vortice parts distributor sites (e.g., filtrocappa.it).

The board likely has:
- ESP32-WROOM or similar module (handles WiFi + mesh)
- Motor driver IC (handles fan speed/direction)
- Sensor ICs for HCS models (humidity, temp, light)
- EEPROM for state persistence
- Power supply (mains)
- Buttons (SPEED, MODE, FUNCTION)
- LEDs (5 speed indicators, mode indicators, function)
- IR receiver

## Architecture hypothesis (most likely)

The device has TWO main functional blocks:
1. **ESP32 (WiFi/MCU)**: Runs painlessMesh, handles WiFi, broadcasts S/M
2. **Motor driver board**: Controls fan speed/direction, reads sensors

These are likely connected via:
- **UART** (most common for ESP32 to motor controller)
- **I2C** (also possible)
- **GPIO** (less likely for a full motor controller)

## Why inbound S/M is ignored (HYPOTHESIS from architecture)

If the architecture is:
```
ESP32 (WiFi) <--UART--> Motor controller (fan+sensors)
```

Then the flow of state changes is:
- Button/IR → Motor controller → Fan speed changes
- ESP32 gets state from motor controller via UART (periodic poll?)
- ESP32 broadcasts S/M to mesh

The reverse direction (mesh → ESP32 → motor controller) is:
- ESP32 receives S/M from mesh
- ESP32 should send command to motor controller via UART
- Motor controller applies the change

**If the ESP32 firmware does NOT send the S/M to the motor controller**, then inbound S/M has no effect.

This is the most likely explanation. The ESP32's `onReceive` callback may be:
- Registered for monitoring/debugging only
- Not wired to the UART-to-motor-controller path

## What the architecture means for software control

If the architecture is as hypothesized:
- **Software can OBSERVE**: ESP32 reads state from motor controller, broadcasts to mesh
- **Software CANNOT CONTROL**: ESP32 firmware does not write S/M to motor controller

This is consistent with all observations:
- The device broadcasts its own state changes (ESP32 reads from motor controller, broadcasts)
- The device ignores received S/M (ESP32 firmware doesn't write to motor controller)

## What an alternative architecture would mean

If the ESP32 is the master controller (not just a WiFi bridge), then:
- The ESP32 would have to apply received S/M to the motor directly
- The painlessMesh onReceive callback would have to drive the motor
- This would be visible in the source

But paineslessMesh v1.4.2 source does NOT have any motor control APIs. The motor control is entirely in the Vortice firmware (which we don't have).

The Vortice firmware MUST contain the logic that decides whether to apply received S/M. Our tests show it does NOT apply.

## Alternative: what if the device is BOTH ESP32 and motor controller?

The ESP32 has GPIO pins that could drive a motor directly. Some simple HRV units use:
- ESP32 GPIO → Motor driver (e.g., via PWM)
- ESP32 ADC → Sensors
- ESP32 EEPROM (NVS) → State

In this case:
- The Vortice firmware runs ENTIRELY on the ESP32
- The "motor controller" is just ESP32 GPIO
- The painlessMesh onReceive callback would need to update motor GPIO

If this is the case, the fact that S/M is ignored means the onReceive callback simply doesn't drive the motor GPIO.

Either way, **the conclusion is the same**: the Vortice firmware does not apply received S/M.

## What a second HRW would mean

If a second physical HRW unit exists:
- It has the same architecture
- It has the same firmware (or similar)
- It receives S/M via mesh
- It has the same onReceive callback behavior
- It probably ignores S/M too

But if the Vortice firmware DOES have logic to apply S/M from "trusted" sources (e.g., from MASTER), then a second HRW with MASTER role might apply S/M.

This cannot be tested with 1 unit.

## Conclusion

The hardware architecture is consistent with our observations:
- ESP32 + motor controller (likely UART-connected)
- ESP32 runs painlessMesh, broadcasts S/M
- ESP32's onReceive callback does NOT apply S/M to motor controller

The exact architecture is not critical to our conclusions. The conclusion is: **the Vortice firmware does not implement software control of the motor via the mesh interface.**

HUMAN ACTION REQUIRED to confirm: open the device, inspect PCB, identify components. NOT in scope.
