# 04 — APPLICATION LAYER RECONSTRUCTION

**Date:** 2026-09-10
**Status:** Smallest possible Vortice application layer consistent with observations

## What we know (ground truth from observations)

1. The device uses painlessMesh v1.4.2 (wire format matches source)
2. The device only sends type 8 BROADCAST (no type 9 SINGLE, no type 4 only)
3. All type 8 messages contain only `S1-S5` or `M0-M3` strings
4. The device never sends types 3, 7, 10, 11, 12
5. The device accepts our handshakes (NODE_SYNC, TIME_SYNC)
6. The device ignores S/M we send (no echo, no application response)
7. The device does not include `root: true` in NODE_SYNC
8. The device includes subs[] with 1-2 sub nodes (our test software nodes)

## Smallest possible Vortice application code

Based on observations, the Vortice firmware's application layer is approximately:

```cpp
#include "painlessMesh.h"

painlessMesh mesh;
Scheduler userScheduler;

uint8_t currentSpeed = 3;  // EEPROM
uint8_t currentMode = 0;   // EEPROM

void receivedCallback(uint32_t from, String &msg) {
  // Vortice-specific handler for received S/M
  // HYPOTHESIS: this function may exist but does not call motor control
  // because we never observe speed/mode changes after S/M from software
}

void setup() {
  Serial.begin(115200);
  
  // Load saved state from EEPROM
  currentSpeed = EEPROM.read(0);
  currentMode = EEPROM.read(1);
  
  mesh.init("VORTICE_HRW ", "12345678    ", 5555);
  mesh.onReceive(&receivedCallback);
  
  // Register button handlers
  attachInterrupt(SPEED_BTN, onSpeedButton, FALLING);
  attachInterrupt(MODE_BTN, onModeButton, FALLING);
  attachInterrupt(FUNC_BTN, onFunctionButton, FALLING);
  
  // IR receiver
  irrecv.enableIRIn();
  
  // Boot: broadcast current state
  String bootMsg = "S" + String(currentSpeed) + "\\r";
  mesh.sendBroadcast(bootMsg);
  delay(100);
  String modeMsg = "M" + String(currentMode) + "\\r";
  mesh.sendBroadcast(modeMsg);
}

void loop() {
  mesh.update();
  // Handle buttons, IR, sensors
}

void onSpeedButton() {
  currentSpeed = (currentSpeed % 5) + 1;
  String msg = "S" + String(currentSpeed) + "\\r";
  mesh.sendBroadcast(msg);
  EEPROM.write(0, currentSpeed);
}

void onModeButton() {
  currentMode = (currentMode + 1) % 4;
  String msg = "M" + String(currentMode) + "\\r";
  mesh.sendBroadcast(msg);
  EEPROM.write(1, currentMode);
}
```

This is approximately **50-100 lines of application code** on top of the painlessMesh library.

## What MUST be in Vortice firmware (deduced from observations)

| Component | Evidence | Confidence |
|-----------|----------|------------|
| `mesh.init("VORTICE_HRW ", "12345678    ", 5555)` | Wire format | high |
| `mesh.onReceive(callback)` | TCP 5555 accepts, no other listener | high |
| `mesh.sendBroadcast("S<n>\\r")` on speed change | 195 type 8 messages | high |
| `mesh.sendBroadcast("M<n>\\r")` on mode change | 195 type 8 messages | high |
| EEPROM read on boot | S+M on boot | high |
| Button/IR input handling | S+M on press | high |

## What MIGHT be in Vortice firmware (could exist but not observable)

| Component | Evidence | Confidence |
|-----------|----------|------------|
| AUTO NIGHT logic (light sensor) | HCS hardware | medium |
| AUTO HR% logic (humidity sensor) | HCS hardware | medium |
| AUTO COMFORT logic (temp sensor) | HCS hardware | medium |
| TIMED BOOST timer | IR button | low (not observed) |
| Programming mode handler | button sequence | low (not tested) |
| MASTER/SLAVE/EVEN/ODD EEPROM | manual | low (not observed) |
| SSID management | manual | low (not observed) |

## What CANNOT be in Vortice firmware (no evidence, would be observable)

| Component | Evidence | Confidence |
|-----------|----------|------------|
| Type 7 CONTROL handler | 0 type 7 from any source | high |
| Type 9 SINGLE from device | 0 type 9 from device | high |
| OTA plugin | 0 type 10/11/12 | high |
| Custom type handlers (>= 13) | 0 such types | high |
| Software control of S/M | 10+ tests, 0 responses | high |
| Sensor data broadcasting | 0 sensor data in 6+ hrs | high |
| Firmware version broadcasting | 0 version packets | high |
| `setRoot(true)` call | no `root: true` in NODE_SYNC | high |
| `setContainsRoot(true)` call | no `containsRoot` in subs | high |
| `initOTA(role)` call | no OTA | high |
| HTTP/mDNS server | port 80 closed | high |
| `mesh.sendSingle()` from device | 0 type 9 from device | high |

## What COULD be in Vortice firmware but we cannot prove

| Component | Why unknown |
|-----------|-----------|
| Secondary mesh layer | we see only painlessMesh transport |
| Vendor-specific AT commands | AT command set is ESP32 internal |
| Programming mode network behavior | requires physical button test |
| TIMED BOOST exact behavior | requires 30-min physical test |
| AUTO HR% humidity trigger | requires controlled humidity |
| Internal motor control protocol | firmware-internal, not on mesh |
| IR receiver custom codes | IR is a separate input |

## The 30-line "essence" of Vortice application code

```cpp
void speedButtonHandler() {
  currentSpeed = (currentSpeed % 5) + 1;
  mesh.sendBroadcast("S" + String(currentSpeed) + "\\r");
}
void modeButtonHandler() {
  currentMode = (currentMode + 1) % 4;
  mesh.sendBroadcast("M" + String(currentMode) + "\\r");
}
void receivedCallback(uint32_t from, String &msg) {
  // Vortice's choice: do nothing with received S/M
}
```

## What the Vortice firmware PROBABLY does NOT have

- A state machine for S/M inbound (would need to be triggered by something)
- A motor control path triggered by received S/M
- A command parser for received S/M
- A sensor data broadcaster
- A firmware version broadcaster
- A configuration broadcaster
- A diagnostic broadcaster

The minimal application code does NOT need a "received S/M handler" because the S/M is one-way out only.

## What CAN'T be ruled out

In principle, the Vortice firmware could have:
- A code path that runs only under specific conditions we haven't tested
- A hidden command triggered by very specific msg content (e.g., the device's own S/M)
- A bug that causes the mesh to misbehave in certain conditions

But NONE of these are evidenced in the 6+ hours of captures.

## Conclusion

**The Vortice firmware is a minimal painlessMesh v1.4.2 application:**
- 50-100 lines of app code
- Standard painlessMesh transport
- One broadcast application: S/M
- No sensor exposure
- No config protocol
- No custom types
- No OTA
- No mesh-level role indicators

The application code is too small to support any hidden control surface within the mesh interface.
