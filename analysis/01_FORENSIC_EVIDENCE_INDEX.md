# 01 — FORENSIC EVIDENCE INDEX

**Date:** 2026-09-10
**Session:** 12 (Forensic Audit)
**Scope:** Complete project evidence inventory with provenance

## Project root
`<PROJECT_DIR>`

## File inventory (4,047 files total)

| Type | Count | Notes |
|------|-------|-------|
| .xml | 1,779 | Mostly APK extract resources, Windows WiFi profiles |
| .txt | 433 | Manual extracts, log files, pre-connect captures |
| .png | 398 | APK icons, screenshots |
| .py | 141 | Scripts: 50+ analysis, 50+ control, 40+ dashboard |
| .md | 118 | Analysis documents, reports |
| .log | 71 | Capture logs, mesh node logs, fuzz logs |
| .json | 33 | APK config, Firebase config |
| .hpp | 28 | painlessMesh source |
| .pcapng | 14 | 802.11 captures (link type 1 = Ethernet, not 802.11) |
| .etl | 12 | Windows pktmon captures |

## Evidence classification

### A = Raw packet/file evidence (highest)

| Artifact | Path | Type | Date | Confidence |
|----------|------|------|------|------------|
| Vortice_HRW WiFi scan | `captures/wifi_scan_20260905_101914.txt` | WiFi scan | 2026-09-05 | high |
| TCP 5555 connection state | live `Test-NetConnection` (2026-09-10) | network probe | 2026-09-10 | high |
| Device BSSID | `netsh wlan show networks mode=bssid` (live) | WiFi scan | 2026-09-10 | high |
| Device IP | DHCP lease (10.77.99.100) | DHCP | 2026-09-10 | high |
| 6+ hour raw frames | `captures/telemetry/raw_frames.log` | TCP capture | 2026-09-05/09 | high |
| Mesh node live capture | `captures/autostart-20260910-070445/raw_frames.log` | TCP capture | 2026-09-10 | high |
| ir-session captures | `captures/ir-session*/raw.log` | TCP capture | 2026-09-09 | high |
| light-test capture | `captures/light-test/raw.log` | TCP capture | 2026-09-09 | high |
| physical2.log (60 min) | `captures/physical/physical2.log` | TCP capture | 2026-09-05 | high |
| multi-node test | `captures/multinode/*.log` | TCP capture | 2026-09-09 | high |

### B = Source code evidence (highest)

| Artifact | Path | Type | Confidence |
|----------|------|------|------------|
| painlessMesh v1.4.2 source | `research/painlessmesh_v1.4.2/` (11 files) | C++ headers | high |
| painlessMesh main repo | `research/painlessMesh/src/painlessmesh/` (12+ files) | C++ headers | high |
| painlessMesh examples | `research/painlessMesh/examples/*.ino` | Arduino sketches | high |
| painlessMesh tests | `research/painlessMesh/test/catch/*.cpp` | C++ unit tests | high |

### C = Official Vortice documentation (high)

| Artifact | Path | Type | Date |
|----------|------|------|------|
| Manual 12443 (264 pages) | `analysis/manual_remote_pages.txt` (256KB) | PDF text extract | 2026-05-27 |
| Manual WiFi section | `analysis/manual_wifi_pages.txt` (73KB) | PDF text extract | 2026-05-27 |
| Manual pages 17-19 | `analysis/manual_pages_17_19.txt` (9KB) | PDF text extract | 2026-05-27 |

### D = Controlled physical experiment (high but limited)

| Experiment | Date | Result |
|------------|------|--------|
| IR button presses (sessions 4-5) | 2026-09-09 | Confirmed speed/mode buttons broadcast S/M |
| Power cycle (session 4-5) | 2026-09-09 | Confirmed S+M burst on boot |
| Light sensor differential | 2026-09-09 | **0 messages** on light transition |
| AUTO NIGHT toggle | 2026-09-09 | **0 messages** on enable/disable |
| TIMED BOOST test | NEVER | Requires 30-min wait, not done |

### E = Inference (medium)

| Claim | Basis |
|-------|-------|
| S/M is synchronization only | manual + observed behavior |
| MASTER/SLAVE is local EEPROM | no network evidence |
| ESP_7B4D63 may appear on first boot | ESP32 source, not observed |
| AUTO HR% triggers S5+M2 broadcast | hypothesis, not tested |

### F = Hypothesis (low)

| Claim | Basis |
|-------|-------|
| S/M may have a hidden wrapper | no evidence |
| Second HRW may interpret S/M differently | unprovable with 1 unit |
| Device has hidden firmware commands | no evidence |

## Claims and their evidence levels

| Claim | Evidence | Level |
|-------|----------|-------|
| BSSID is 42:91:51:7b:4d:63 | A (WiFi scan) | high |
| nodeId is 0x517B4D63 | A (mesh) + B (formula) | high |
| AP IP is 10.77.99.1 | A (DHCP) + B (formula) | high |
| Protocol is painlessMesh v1.4.2 | A (wire format) + B (source match) | high |
| S/M are the only app-layer data | A (62 files, 10,771+ msgs) | high |
| Device never sends type 3/7/9/10/11/12 | A (exhaustive search) | high |
| Software cannot control speed/mode | A (11 sessions, 12+ tests) | high |
| Sensors are not exposed | A (6+ hours, 0 sensor data) | high |
| Config (MASTER/SLAVE/SSID) is not exposed | A (no related traffic ever) | high |
| AUTO functions produce no dedicated traffic | A + D (light test 0 msgs) | high |
| Firmware version is not exposed | A (never broadcast) | high |
| Power is partially observable | A (boot S+M burst) + D | high |
| S/M semantics: synchronization only | A + B + C (manual) | medium |
| MASTER/SLAVE works only between physical units | A (no traffic) + E | medium |
| Second HRW may have different S/M behavior | unprovable (no 2nd unit) | unknown |
| Vortice firmware has hidden commands | no evidence | unsupported |

## Reproducibility of key claims

| Claim | Reproducible? | How |
|-------|--------------|-----|
| WiFi connection | YES | v2_pw_pad12 profile |
| TCP 5555 reachable | YES | Test-NetConnection |
| Mesh handshake | YES | session12 adversarial test |
| S/M ignored | YES | session12 adversarial test |
| No type 3/7/9/10/11/12 | YES | grep all captures |
| All msgs from device are S/M | YES | grep 0x517B4D63 from= field |

## Confidence levels

The 11-session investigation is **highly reproducible**:
- All scripts in `scripts/` are functional
- All captures in `captures/` are preserved
- All source code in `research/` is version-controlled
- The WiFi password and TCP port are confirmed working

A new investigator could:
1. Run `scripts/session12_adversarial.py` to verify S/M is ignored
2. Grep `captures/` for type 3/7/9/10/11/12 (find zero)
3. Grep `captures/telemetry/raw_frames.log` for `from:1367035235` (find only S/M)
4. Compare `research/painlessmesh_v1.4.2/` source with observed wire format
5. Read `analysis/22_FINAL_PROJECT_VERDICT.md` for the synthesis

## Files that are NOT evidence

- `research/painlessMesh/` (main repo) — not the version we use
- `wlan_trace.pcapng` (14MB) — link type 1 (Ethernet), not 802.11
- `wlan_trace.etl` (22MB) — Windows pktmon, not parsed
- Pre-connect captures — pre-connection state, not useful
- Most APK extract files — not relevant to HRW

## Evidence gaps

1. No second physical HRW unit (1-unit testing only)
2. No firmware binary extraction
3. No service manual from Vortice
4. No dealer portal access
5. No IR blaster for automated IR tests
6. No environmental control (humidity, light, temperature)
