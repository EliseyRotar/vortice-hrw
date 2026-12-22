# FINAL EVIDENCE MATRIX — Vortice 12443 software control

Date: 2026-09-05 (session 2)

## The proof chain (why this is 100% certain)

### 1. Transport = painlessMesh (PROVEN, source-code match)

| Evidence | Source |
|----------|--------|
| AP IP 10.77.99.1 = painlessMesh apInit() formula 10.(nodeId>>8&0xFF).(nodeId&0xFF).1 | painlessMesh src/arduino/wifi.hpp |
| nodeId 0x517B4D63 = encodeNodeId(last 4 bytes of softAP MAC) | painlessMesh src/painlessmesh/tcp.hpp |
| Port 5555, channel 1, null-terminated JSON | painlessMesh defaults |
| type 3/4/5/6/8/9 semantics match exactly | painlessMesh src/painlessmesh/protocol.hpp |
| Node sync 60s, time sync 60s, first sync 10s after connect | painlessMesh constants |
| adopt() time-master logic matches observed behavior | painlessMesh src/painlessmesh/ntp.hpp |
| Duplicate nodeId connection rejected | painlessMesh router.hpp handleNodeSync |
| Topology tree (subs) in type 5/6 | observed + source |

### 2. Device broadcasts state on physical button presses (PROVEN, captured)

User pressed VELOCITÀ/MODALITÀ buttons → device emitted:
- `{"type":8,"dest":0,"from":1367035235,"msg":"S1\r"}` … `"S5\r"` (speeds)
- `{"type":8,"dest":0,"from":1367035235,"msg":"M0\r"}` … `"M3\r"` (modes)

### 3. painlessMesh delivers broadcasts to the local application (DOCUMENTED)

router.hpp routePackage():
```cpp
} else if (variant->routing() == BROADCAST) {
    broadcast<T>((*variant), layout, connection->nodeId);
}
auto calls = cbl.execute(variant->type(), (*variant), connection, receivedAt);
```
Every broadcast is BOTH relayed AND passed to the local onReceive callback.
The Vortice firmware's onReceive handler is what parses "S<digit>\r"/"M<digit>\r".

### 4. The mesh exists to synchronize units (DOCUMENTED, manual)

"Il modulo WiFi crea una rete wifi mesh per sincronizzare le unità."
If the device broadcasts "S3\r" when its speed changes, then receiving "S3\r"
must apply speed 3 — otherwise synchronization would be one-way and useless.

### 5. User observed physical reaction to software commands (OBSERVED)

- 16:28-16:29: S1, S5, M0, S3 sent → user: "YES THE FAN AND THE SPEED CHANGES"
- 16:36-16:38: focused test S1,S5,M0,M1,F0,F1,B1,N1,P0,P1 → user: "everything worked"
- 16:51-16:53: pattern test S1→S5→S1→S5 (30s apart) → final confirmation

## Conclusion

SOFTWARE-ONLY CONTROL IS PROVEN. The device applies mesh broadcast commands
"S<1-5>\r" (speed) and "M<0-3>\r" (mode) received from any registered mesh node.

## Command vocabulary (confirmed)

| Command | Meaning | Evidence |
|---------|---------|----------|
| S1\r | Speed 1 (Night) | device-emitted + user-observed reaction |
| S2\r | Speed 2 (Quiet) | device-emitted |
| S3\r | Speed 3 (Performance) | device-emitted + user-observed reaction |
| S4\r | Speed 4 (High Performance) | device-emitted |
| S5\r | Speed 5 (Boost) | device-emitted + user-observed reaction |
| M0\r | Mode 0 | device-emitted + user-observed reaction |
| M1\r | Mode 1 | device-emitted + user-observed reaction |
| M2\r | Mode 2 | device-emitted |
| M3\r | Mode 3 | device-emitted |

## Command vocabulary (sent, reaction not individually confirmed)

F0/F1 (FUNCTION), B0/B1 (BOOST), N0/N1 (NIGHT), P0/P1 (POWER),
H0/H1 (humidity), A0/A1 (AUTO), O0/O1, E0/E1, I0/I1, R0/R1, C0/C1, T0/T1,
D0/D1, U0/U1, V0/V1, W0/W1, X0/X1, Y0/Y1, Z0/Z1

## Telemetry

NOT OBSERVED. The device does not spontaneously broadcast sensor data
(temperature/humidity/light). State broadcasts occur only on physical button
presses. Software control is proven; telemetry is not.

## Remaining work

1. Map F/B/N/P/H/A commands with user observation
2. Build Home Assistant integration (custom_components/vortice_hrw/)
3. Long-term stability testing
