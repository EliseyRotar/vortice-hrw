# RESEARCH AUDIT V2 — VORTICE VORT HRW 30 MONO EVO HCS WiFi (12443)

> **[CORRECTED 2026-09-30]** Claims in this document labeled "EXPERIMENTALLY VERIFIED" for mesh **control** (S/M → physical reaction) are superseded by `analysis/26_SM_CONTROL_CONTRADICTION.md`: the 05/09 evidence is anecdotal/confounded (no device echo anywhere in any capture; the dashboard "end-to-end" corroboration was a self-capture from=0x12345750). Mesh TX read-only stands as **STRONGLY SUPPORTED**, not verified; the 5-minute blinded S1→S5 pattern test remains open (HUMAN ACTION REQUIRED). Sessions 9–12 "correct wire format" premise is inverted: device sends `S<n>`+CR = wire `5c 72` (one backslash + r = JSON escape for CR), not `5c 5c 72`; both variants still drew 0 responses.

Date: 2026-09-09 (session 4, v2 mission)
Purpose: categorize every existing conclusion, identify contradictions, list untested paths.

Legend: DOCUMENTED / OBSERVED / EXPERIMENTALLY VERIFIED / SOURCE VERIFIED /
INFERRED / HYPOTHESIS / UNKNOWN / UNSUPPORTED

## 1. TRANSPORT LAYER (high confidence, keep)

| Claim | Category | Notes |
|-------|----------|-------|
| ESP32 module (OUI 40:91:51 Espressif) | SOURCE VERIFIED | BSSID 42:91:51:7b:4d:63, locally-administered bit |
| SSID "VORTICE_HRW " 12 bytes trailing space | EXPERIMENTALLY VERIFIED | WinRT raw scan + connects |
| PSK = PBKDF2-SHA1("12345678    ", "VORTICE_HRW ", 4096) | EXPERIMENTALLY VERIFIED | v2_pw_pad12 profile connects |
| AP IP 10.77.99.1 = painlessMesh apInit() formula | SOURCE VERIFIED | exact match |
| nodeId 0x517B4D63 = last 4 bytes of softAP MAC | SOURCE VERIFIED | encodeNodeId() match |
| TCP 5555 only open port | EXPERIMENTALLY VERIFIED | full 1-65535 scan |
| Null-terminated JSON framing | EXPERIMENTALLY VERIFIED | captures |
| type 3/4/5/6/8/9 semantics = painlessMesh | SOURCE VERIFIED | protocol.hpp match |
| type 7 CONTROL deprecated | SOURCE VERIFIED | no handler in painlessMesh |
| type 10/11/12 OTA not implemented | OBSERVED | probes got no response — but see §5 |
| Node sync ~61.5s, time sync ~61.5s, first sync ~10s | EXPERIMENTALLY VERIFIED | captures |
| adopt() time-master logic | SOURCE VERIFIED | matches observed |
| Duplicate nodeId connection rejected | EXPERIMENTALLY VERIFIED | observed |
| DHCP lwIP fingerprint (MTU 576, lease 12h) | EXPERIMENTALLY VERIFIED | dhcp.pcapng |

## 2. APPLICATION LAYER (verified, keep)

| Claim | Category | Notes |
|-------|----------|-------|
| S1-S5 = speed control via type 8 broadcast | EXPERIMENTALLY VERIFIED | user observed fan reaction |
| M0-M3 = mode control via type 8 broadcast | EXPERIMENTALLY VERIFIED | user observed LED reaction |
| M0=RECUPERO M1=IMMISSIONE M2=ESTRAZIONE M3=NATURALE | EXPERIMENTALLY VERIFIED | user-confirmed LEDs |
| Device broadcasts S/M on physical button press | EXPERIMENTALLY VERIFIED | captures |
| Device broadcasts S/M on IR remote speed/mode press | EXPERIMENTALLY VERIFIED | physical2.log 18:09-18:12 |
| Device broadcasts S+M on power-ON (state restore) | OBSERVED | physical2.log 18:09:09 S1 + 18:09:15 M0 |
| Device does NOT re-broadcast state after mesh command | OBSERVED | relay only |
| Device relays broadcasts to all registered nodes | EXPERIMENTALLY VERIFIED | multi-node captures |
| Case-sensitive (lowercase s1 ignored) | OBSERVED | enum |
| S0/S6/S9, M4/M5 ignored | OBSERVED | enum |
| 156 commands A0-Z5 → zero device responses | OBSERVED | enum.log — but see §4 |

## 3. CONTRADICTIONS AND WEAK CONCLUSIONS (re-examine)

### 3.1 "NO TELEMETRY" — WEAK, MUST RE-TEST
Previous conclusion: "firmware does not expose telemetry".
Evidence was: 2h passive capture + query forms + 156-command enum.
GAPS:
- Sensor-TRIGGERED state changes were NEVER observed. Auto HR% crossing the
  humidity threshold → device switches to extraction at max speed. If that
  transition broadcasts S5/M2, it IS observable telemetry (indirect).
- Auto Night light-sensor transition (dark → min speed) NEVER tested.
  User CAN control room light. TESTABLE NOW.
- Power-ON state restore broadcasts S+M — this IS a state readout.
- The device may only emit state on TRANSITIONS, not periodically. A 2h
  capture with no transitions proves nothing about transition behavior.
- Query forms tested were ASCII guesses. The firmware may use a different
  query grammar (see §4).

### 3.2 "IR AUTO FUNCTIONS PRODUCE NO MESH MESSAGES" — WEAK
Previous test: user pressed AUTO NIGHT / TIMED BOOST / AUTO COMFORT /
humidity threshold → no mesh messages observed.
GAPS:
- The IR remote transmits its FULL STATE on every button press (manual:
  "Il telecomando trasmette all'apparecchio il suo stato di default").
  Pressing AUTO NIGHT may change device speed (night → min speed) which
  WOULD broadcast S1 — but only if the light sensor says it's night.
- The previous test did not correlate WHICH button was pressed at WHICH
  timestamp with the capture. physical2.log shows S/M messages at
  18:09-18:12 but no button-press log. Correlation was verbal.
- Timed Boost ON → device runs at boost speed → may broadcast S5.
- Humidity threshold change → if humidity is above new threshold, device
  switches to extraction max → may broadcast S5/M2.
- NEED: proper differential tool with per-button BEFORE/AFTER capture.

### 3.3 "POWER ON/OFF NOT OBSERVABLE" — PARTIALLY WRONG
Power-ON produces S+M state restore broadcasts (OBSERVED). Power-OFF
(standby) produces nothing. So power state is PARTIALLY observable:
power-on event = S+M broadcast pair. Power-off = silence (ambiguous).

### 3.4 "SINGLE (type 9) ACCEPTED BUT NOT CONFIRMED" — GAP
SINGLE S/M commands were sent, no error, no response, but physical
application was NOT individually confirmed. SINGLE may:
- apply the command without relay (different from BROADCAST)
- be ignored (only BROADCAST applies)
- trigger a response
NEED: differential test with user observing fan.

### 3.5 "nodeId FIELD IN EVERY ENVELOPE" — UNEXPLAINED
painlessMesh master does NOT include nodeId in type 4/8/9 envelopes.
Vortice DOES. This suggests a fork or an older painlessMesh version.
NEED: identify which painlessMesh version/fork has nodeId in all envelopes.

### 3.6 "DEVICE REBOOTED DURING IMPERSONATION PROBE" — UNEXPLAINED QUIRK
PROTOCOL_NOTES.md: "device REBOOTED during impersonation probe (t0 went
from 4287557121 to 1589723)". Sending messages with the device's own
nodeId may crash/reboot it. This is a potential vulnerability/quirk.
NEED: careful re-test (documented, non-destructive).

### 3.7 "ESP_7B4D63 PROVISIONING NETWORK" — NEVER INVESTIGATED
Device briefly broadcast OPEN network "ESP_7B4D63" (ESP32 default softAP
SSID) with same BSSID. Likely a boot/provisioning state. No DHCP observed.
NEED: power-cycle capture to catch this state + scan for services
(protocomm HTTP on port 80, ESP provisioning protocol).

### 3.8 "NO APP EXISTS FOR HRW" — PARTIALLY VERIFIED, RE-CHECK
VORTICE HRU app targets BRAVO-S. VorticeNET exists (package unknown).
NEED: deeper search — APK mirrors, VorticeNET package, any HRW-specific
app, firmware repositories.

## 4. UNTESTED COMMAND GRAMMARS (Phase 5 targets)

Previous enum covered: LETTER+DIGIT+CR (A0-Z5), query words, S/M variants.
NOT tested:
- multi-character tokens (e.g. "BOOST\r", "NIGHT\r", "AUTO\r", "FILTER\r")
- key=value / key:value forms
- comma/semicolon delimited
- JSON strings inside msg (e.g. {"cmd":"speed","v":3})
- numeric-only payloads
- single-character commands
- CR vs LF vs CRLF variants (partially tested)
- commands via SINGLE with device as dest (partially tested)
- multi-command sequences in one msg ("S1\rS2\r")
- binary-looking payloads
- commands sent BEFORE registration vs AFTER
- commands sent with from=device's own nodeId (impersonation — caused reboot)

## 5. OTA — RE-EXAMINE

Previous: type 10/11/12 probes → no response → "OTA not implemented".
GAPS:
- painlessMesh OTA is opt-in (mesh.initOTA(role)). Absence of response
  confirms the plugin is not enabled, but the ESP32 bootloader may still
  accept OTA via other paths (e.g. provisioning network, UART, HTTP).
- The ESP_7B4D63 provisioning network suggests ESP-IDF provisioning
  (protocomm) may exist during boot — protocomm supports OTA via
  security1 scheme. NEVER TESTED.
- Firmware files: never found. Search again (Phase 12).

## 6. STATE MACHINE GAPS

- Cycle time (recovery inversion interval) — never observed over mesh.
  BUT: if two units sync cycles via time sync, the cycle phase may be
  derivable from mesh time + parity. INFERRED only.
- Auto Comfort shortens cycle when incoming air cold — temperature
  dependent. Not observable without temperature changes.
- Filter timer (3/6/12 months, daily increment) — LED D on device.
  No mesh message observed. Filter reset via remote? Manual mentions
  filter status on remote LCD. NEED: check remote filter button behavior.
- MASTER/SLAVE/EVEN/ODD programming sequences — button sequences only.
  No mesh messages observed during programming. UNTESTED: capture mesh
  traffic WHILE user performs a programming sequence.

## 7. PRIORITY EXPERIMENTS (this session)

1. IR differential mapping — every remote button, BEFORE/AFTER capture
   (Phase 3, needs user).
2. Auto Night light transition — room light OFF/ON while capturing
   (Phase 8, needs user, TESTABLE NOW).
3. Power-cycle capture — catch boot sequence + ESP_7B4D63 provisioning
   network (Phase 4, needs user to power-cycle).
4. SINGLE vs BROADCAST differential (Phase 5, needs user to observe fan).
5. New command grammars (Phase 5, autonomous).
6. Impersonation re-test (Phase 13, careful — caused reboot before).
7. Web research: firmware, APK, painlessMesh fork with nodeId envelopes
   (Phases 1/2/12, autonomous).
8. Programming-sequence capture (Phase 6/7, needs user to press button
   sequences — MASTER/SLAVE/EVEN/ODD/SSID).

## 8. PRESERVED ASSETS (do not touch)

- captures/ (all logs, pcapng, etl)
- scripts/ (all working scripts)
- analysis/ (all documents)
- home_assistant/ (working integration)
- scripts/vortice_dashboard/ (working dashboard)
