# 12 — PAINLESSMESH v1.4.2 SOURCE CORRELATION

See `analysis/12_PAINELESSMESH_SOURCE_CORRELATION.md` for the full analysis.

## Key facts (source-verified from github.com/gmag11/painlessMesh v1.4.2, commit be52fd0)

### Message types — `src/painlessmesh/protocol.hpp`
```cpp
enum Type {
  TIME_DELAY = 3,
  TIME_SYNC = 4,
  NODE_SYNC_REQUEST = 5,
  NODE_SYNC_REPLY = 6,
  CONTROL = 7,    // deprecated
  BROADCAST = 8,  // application data for everyone
  SINGLE = 9      // application data for a single node
};
```

### TIME_SYNC subtypes — `src/painlessmesh/protocol.hpp`
```cpp
enum TimeType {
  TIME_SYNC_ERROR = -1,
  TIME_SYNC_REQUEST,  // = 0
  TIME_REQUEST,        // = 1
  TIME_REPLY           // = 2
};
```

### Library defaults — `src/painlessmesh/configuration.hpp`
- `MAX_CONN`: 10 (ESP32) or 4 (ESP8266)
- `NODE_TIMEOUT`: 5 seconds
- `SCAN_INTERVAL`: 30 seconds
- `PAINLESSMESH_ENABLE_OTA`: defined (available, not used by Vortice)
- `PAINLESSMESH_ENABLE_ARDUINO_WIFI`: defined

### Mesh init signature — `src/arduino/wifi.hpp`
```cpp
void init(TSTRING ssid, TSTRING password, uint16_t port = 5555,
          WiFiMode_t connectMode = WIFI_AP_STA, uint8_t channel = 1,
          uint8_t hidden = 0, uint8_t maxconn = MAX_CONN);
```
- **Default port: 5555** ✓ (matches our capture)
- **Default channel: 1** ✓
- **Default mode: WIFI_AP_STA** (simultaneous AP + station)
- **Default maxconn: 4 (ESP8266) or 10 (ESP32)**
- **Default hidden: 0** (SSID is broadcast)

### AP IP formula — `src/arduino/wifi.hpp` line 233
```cpp
void apInit(uint32_t nodeId) {
  _apIp = IPAddress(10, (nodeId & 0xFF00) >> 8, (nodeId & 0xFF), 1);
  ...
  WiFi.softAPConfig(_apIp, _apIp, netmask);
  WiFi.softAP(_meshSSID.c_str(), _meshPassword.c_str(), _meshChannel,
              _meshHidden, _meshMaxConn);
}
```
- **For nodeId 0x517B4D63: IP = 10.77.99.1** ✓ (EXACTLY matches our capture)

### nodeId from BSSID — `src/painlessmesh/tcp.hpp` lines 8-16
```cpp
inline uint32_t encodeNodeId(const uint8_t *hwaddr) {
  uint32_t value = 0;
  value |= hwaddr[2] << 24;  // big-endian
  value |= hwaddr[3] << 16;
  value |= hwaddr[4] << 8;
  value |= hwaddr[5];
  return value;
}
```
- **For BSSID 42:91:51:7b:4d:63: nodeId = 0x517B4D63** ✓ (EXACTLY matches)

### Routing classification — `src/painlessmesh/protocol.hpp`
```cpp
router::Type routing() {
  if (jsonObj.containsKey("routing"))
    return (router::Type)jsonObj["routing"].as<int>();
  auto type = this->type();
  if (type == SINGLE || type == TIME_DELAY) return router::SINGLE;
  if (type == BROADCAST) return router::BROADCAST;
  if (type == NODE_SYNC_REQUEST || type == NODE_SYNC_REPLY || type == TIME_SYNC)
    return router::NEIGHBOUR;
  return router::ROUTING_ERROR;
}
```

## Downloaded source files (saved to `research/painlessmesh_v1.4.2/`)

| File | Size | Lines |
|------|------|-------|
| `protocol.hpp` | 15,659 | 380 |
| `mesh.hpp` | 14,217 | 440 |
| `arduino_wifi.hpp` | 10,732 | 327 |
| `ntp.hpp` | 8,413 | ~250 |
| `painlessMeshConnection.cpp` | 9,018 | ~250 |
| `painlessMeshSTA.cpp` | 6,375 | 206 |
| `tcp.hpp` | 1,957 | ~70 |
| `configuration.hpp` | 1,192 | 57 |
| `painlessMesh.h` | 1,874 | ~80 |
| `mesh_defaults.hpp` | 14,217 | (same as mesh.hpp, downloaded twice) |

## Source-verified conclusions

1. **painlessMesh v1.4.2 is the exact library** used by the HRW 12443 device (all observed type codes and subtypes match exactly)
2. **Port 5555, channel 1, maxconn 4** are the library defaults — device uses all defaults
3. **IP 10.77.99.1** is computed by the `apInit()` formula — device uses formula unmodified
4. **nodeId 0x517B4D63** is computed from BSSID last 4 bytes — device uses unmodified formula
5. **Type 7 CONTROL is deprecated** — not implemented in v1.4.2 (our type 7 probes correctly got no response)
6. **Types 10/11/12 don't exist** in the wire protocol (no OTA, no custom types defined)
7. **Application payloads are plain TSTRING** — Vortice could put any text here but chose S/M
8. **Vortice's onReceive callback handles BOTH SINGLE and BROADCAST equivalently** (mesh.hpp onReceive)

## Vortice-specific (NOT in painlessMesh) — does not exist in source

- No `STATUS`, `HUM`, `TEMP`, `LUX`, `LIGHT`, `FILTER`, `STATE`, `UPTIME`, `VERSION` query command
- No MASTER/SLAVE/EVEN/ODD/SSID broadcast
- No telemetry or sensor data path
- No OTA update protocol (despite `PAINLESSMESH_ENABLE_OTA` being defined, device doesn't use it)
- No command format beyond simple ASCII strings

The "Vortice application protocol" is exactly: **type 8 BROADCAST or type 9 SINGLE with `msg` = "S1\r" through "S5\r" or "M0\r" through "M3\r"**. Nothing more.

— End —
