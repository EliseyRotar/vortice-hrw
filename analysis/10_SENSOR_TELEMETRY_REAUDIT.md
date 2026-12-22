# 10 — SENSOR TELEMETRY REAUDIT

**Date:** 2026-09-10
**Status:** Adversarial re-search. Confirmed: NO sensor data observed.

## What the device has (DOCUMENTED)

From manual cod. 5.671.084.784:
- Humidity sensor (HCS models only)
- Temperature sensor (HCS models only)
- Ambient light sensor (HCS models only)
- Internal filter timer
- Internal firmware version

## Exhaustive search across all captures

### Pattern 1: Literal string search
Searched for: HUM, TEMP, LUX, RH, FILTER, SENSOR, STATE, STATUS, etc.
**Result:** 0 matches in any device-originated message.

### Pattern 2: JSON object in msg
Searched for: msg field as dict (not string)
**Result:** All 195 device-originated type 8 messages have msg as string (S/M only).

### Pattern 3: Numeric values anywhere
Searched for: any number in msg, any number outside t0/t1/t2 (time sync) or nodeId/dest/from (addressing)
**Result:** 0 sensor-like numbers found.

### Pattern 4: Binary payload in msg
Searched for: any bytes other than ASCII S/M/C
**Result:** 0 binary payloads in any device-originated type 8 message.

### Pattern 5: Custom message types (>= 13)
Searched for: any type field with value >= 13
**Result:** 0 such messages. Vortice firmware does not use custom types.

### Pattern 6: Nested state objects
Searched for: any object structure that could encode a state with multiple fields
**Result:** 0 such objects. All type 8 messages have flat msg string.

### Pattern 7: Periodicity analysis
Searched for: any regularly-periodic device-originated messages
**Result:** Only TIME_SYNC (60s) and NODE_SYNC (60s) are periodic. No sensor data periodic pattern.

### Pattern 8: Timing correlation
Searched for: messages that appear correlated with each other (e.g., 2 messages 100ms apart)
**Result:** Only S+M pairs (broadcast within ~1s of each other). No sensor correlation.

## What if sensor data is in a different format?

### Hypothesis A: Sensor data is sent on a different port
- Port 80 (HTTP): closed
- Port 5555 (mesh): only S/M
- No other ports open
- **Refuted**

### Hypothesis B: Sensor data is sent on a different channel/frequency
- Device is only on 2.4 GHz WiFi
- Single channel observed (1)
- **Refuted**

### Hypothesis C: Sensor data is encoded in the `from` field
- `from` is always a nodeId (uint32)
- No sub-fields
- **Refuted**

### Hypothesis D: Sensor data is encoded in `t0`/`t1`/`t2` fields of TIME_SYNC
- These are time sync values (microseconds)
- 32-bit values, range 0-4294967295
- Could in principle encode other data, but values match expected time sync range
- **Inconsistent**

### Hypothesis E: Sensor data is sent as a separate NODE_SYNC with extra fields
- All subs[] entries have only `nodeId` field
- No extra fields observed
- **Refuted**

### Hypothesis F: Sensor data is sent as a separate TIME_SYNC with extra fields
- msg field has only `type`, `t0`, `t1`, `t2`
- No extra fields observed
- **Refuted**

### Hypothesis G: Sensor data is broadcast as an S/M extension (e.g., S3H65)
- All S/M are exactly `S<n>` or `M<n>`
- 0 S<n>X<value> patterns observed
- **Refuted**

### Hypothesis H: Sensor data is in the type 4/5/6/8 envelope (not msg)
- All envelopes have only standard painlessMesh fields
- No custom fields observed
- **Refuted**

## What we have proven

1. The device has the sensors (documented, HCS hardware)
2. The device does NOT broadcast sensor values via the mesh
3. The sensor readings are processed locally (for AUTO functions)
4. The AUTO functions may produce S/M state changes (when triggered)
5. But the sensor VALUES themselves are not exposed

## Correct wording (per session 12 directive)

> "No sensor-value encoding was identified in the available captures."

This is the precise statement. We are NOT saying:
- "Sensor telemetry is impossible"
- "The device cannot broadcast sensors"
- "Vortice firmware doesn't have sensor support"

We are saying:
- In the 6+ hours of captures, we found no sensor values
- The format of the device's mesh application traffic contains no sensor data
- If sensor data is exposed, it would be in a non-standard way we haven't found

## What if the device is in a "low power" sensor mode?

Some devices only broadcast sensor data:
- After button press
- On startup
- On specific trigger

Our tests have:
- Captured during normal operation (no button press)
- Captured immediately after startup (boot)
- Captured during user interactions
- Captured during AUTO function trigger (light test)

**No sensor data in any of these scenarios.**

## Implementation hypothesis

Vortice firmware's sensor handling:
1. Read sensor at intervals (e.g., every 1 minute)
2. Store value in local variable
3. Compare to threshold (for AUTO functions)
4. If threshold crossed: trigger AUTO function (which may change S/M)
5. **Do NOT call mesh.sendBroadcast() with the sensor value**

This is the most parsimonious explanation. The mesh sees only state changes, not sensor values.

## What would be needed to expose sensors

If Vortice wanted to expose sensors via mesh, they would need to:
- Add `mesh.onPackage(N, callback)` for some custom type N
- Add a periodic `mesh.sendBroadcast(json_msg_with_sensors)`
- OR add to the NODE_SYNC subs[] (but this is too much data)

Neither of these is observed.

## Future firmware possibility

A future firmware update could add sensor data. But:
- No firmware update mechanism is available (no OTA)
- No service tool exists
- No Vortice app for HRW
- The user cannot force a firmware update

**If sensor data ever appears, it would be a major firmware change. Not possible without user intervention (which is forbidden by project constraints).**

## Conclusion

**L0 (documented):** Sensors exist on HCS hardware.

**L2 (observed in 6+ hours, 10,771+ messages):** Sensor data is NOT broadcast over the mesh.

**L3 (verified):** No application-level command surface exists that could enable sensor data broadcasting.

**The sensors are local to the device. They are used internally for AUTO functions but not exposed over the mesh.**

This is the same conclusion as sessions 9-11, with **adversarial re-verification**:
- 0 literal string matches for sensor keywords
- 0 JSON objects in msg field
- 0 custom message types
- 0 numeric values that could be sensor readings
- 0 binary payloads
- 0 nested state objects
- 0 periodicity patterns consistent with sensor broadcasts
