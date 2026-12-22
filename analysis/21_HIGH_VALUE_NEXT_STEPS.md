# 21 — HIGH-VALUE NEXT STEPS

**Date:** 2026-09-10
**Status:** Post-session-10 research roadmap.

## What we have PROVEN

1. Mesh interface is read-only (no software control)
2. No sensor data exposure
3. No configuration exposure
4. painlessMesh v1.4.2 SOURCE VERIFIED
5. No third-party Vortice HRW app, firmware, or service tool exists

## What is UNKNOWN

These require human physical action or further research:

### Group A: Human physical experiments (HUMAN ACTION REQUIRED)

| ID | Experiment | Risk | Value | Time |
|----|-----------|------|-------|------|
| A1 | Power cycle, observe ESP_7B4D63 | None | LOW | 5 min |
| A2 | Enter programming mode, observe mesh | None | MEDIUM | 5 min |
| A3 | Set MASTER + unique SSID | Medium (SSID changes) | HIGH | 10 min |
| A4 | Set SLAVE | Low | LOW | 5 min |
| A5 | Set EVEN/ODD | Low | MEDIUM | 5 min |
| A6 | Local SSID reset | Medium (SSID changes) | HIGH | 10 min |
| A7 | Global SSID reset | HIGH (paired units) | LOW | 10 min |
| A8 | Activate TIMED BOOST, wait 30 min, observe | None | MEDIUM | 35 min |
| A9 | AUTO NIGHT light test (with AUTO NIGHT enabled) | None | MEDIUM | 10 min |
| A10 | AUTO HR% humidity test (raise RH > 75%) | None | MEDIUM | 15 min |
| A11 | AUTO COMFORT temperature test | None | LOW | 60 min (wait for cold) |
| A12 | Power OFF/ON with FUNZIONE, observe mesh | None | MEDIUM | 5 min |
| A13 | Press each IR button, observe mesh | None | LOW (already done) | 30 min |
| A14 | Set humidity threshold via IR, observe | None | LOW | 5 min |
| A15 | Set filter timer (90/180/365) via IR, observe | None | LOW | 5 min |
| A16 | Trigger filter reset via IR, observe | None | LOW | 5 min |
| A17 | Capture mesh during fan physical speed change | None | MEDIUM | 5 min |
| A18 | Compare 2 different HRW units if available | None | HIGH | varies |

### Group B: Software experiments (can be done now)

| ID | Experiment | Value | Notes |
|----|-----------|-------|-------|
| B1 | Continuous capture of mesh for 24h+ | MEDIUM | May catch rare events |
| B2 | Try different msg types (e.g., as JSON object instead of string) | LOW | Already tested |
| B3 | Try sending msg as raw bytes (not in JSON) | LOW | Already tested |
| B4 | Try as type 9 SINGLE from device nodeId (impersonation) | LOW | Already tested |
| B5 | Try with `root: true` in NODE_SYNC | LOW | Would require lying about root |
| B6 | Brute-force nodeId space with rapid connects | LOW | Already tested |
| B7 | Inject malformed NODE_SYNC to see if device crashes | LOW | Risk of disconnect |
| B8 | Inject extremely long messages | LOW | Risk of disconnect |
| B9 | Send multiple type 8 in rapid succession | LOW | Already tested |
| B10 | Send with from=0 vs from=our_id vs from=device_id | LOW | Already tested |
| B11 | Try as type 4 (TIME_SYNC) with custom msg | LOW | Already tested |
| B12 | Monitor for OTA announcement (type 10) | LOW | Source-verified: not used |
| B13 | Scan for VOR_ SSID periodically for 24h | LOW | If another user configures |
| B14 | Try connecting to 10.77.99.1:80 with HTTP/HTTPS | LOW | Port closed |
| B15 | Try mDNS queries for the device | LOW | Already tested |

### Group C: Research (web, documentation)

| ID | Research | Value | Status |
|----|---------|-------|--------|
| C1 | Search for Vortice technical service manuals | LOW | web search returns no results |
| C2 | Search for Vortice HRW on GitHub | LOW | 0 results |
| C3 | Search for painlessMesh Vortice fork | LOW | no fork found |
| C4 | Search for Vortice dealer portal content | LOW | requires auth |
| C5 | Search for Vortice firmware dumps | LOW | none exist |
| C6 | Search Italian home automation forums | LOW | already done |
| C7 | Search for Vortice at trade shows / installer docs | LOW | not findable online |
| C8 | Compare with Vortice Nordik (other product line) | LOW | different product |
| C9 | Check for VorticePRO dealer API endpoints | LOW | BRA.VO backend already known |
| C10 | Check for Vortice Italy tech support email/contact | MEDIUM | could request firmware |

### Group D: HA integration improvements (post-session-10)

| ID | Improvement | Value |
|----|-------------|-------|
| D1 | Refactor HA integration to read-only mode | HIGH |
| D2 | Document clearly that control is via IR/buttons only | HIGH |
| D3 | Add diagnostics panel (mesh topology, time, connection) | MEDIUM |
| D4 | Add last_seen tracking with stale-detection | MEDIUM |
| D5 | Add automation triggers on state change | HIGH |
| D6 | Remove `set_speed` and `set_mode` from HA integration | HIGH |
| D7 | Add a "Device is online" binary sensor | MEDIUM |
| D8 | Add error handling for mesh disconnects | MEDIUM |
| D9 | Add a "captive portal" for IR commands? | n/a |
| D10 | Add HomeKit-style "state listener" for automations | MEDIUM |

## Recommended order

1. **A1 (power cycle for ESP_7B4D63)** — low risk, quick
2. **A12 (power OFF/ON with FUNZIONE)** — low risk, quick
3. **A2 (programming mode entry)** — low risk, quick
4. **A3 (Set MASTER + unique SSID)** — medium risk, high value
5. **A6 (Local SSID reset)** — medium risk, high value
6. **A8 (Timed Boost 30-min test)** — none risk, medium value
7. **A9 (Light sensor test with AUTO NIGHT enabled)** — none risk, medium value
8. **A10 (Humidity test)** — none risk, medium value
9. **A5 (EVEN/ODD test)** — low risk, low value (only 1 unit)
10. **D1 (Refactor HA to read-only)** — high value, can be done now

## What is NOT recommended

- **NVS erase / factory reset:** Would lose configuration, including
  the working password `12345678    ` (12 bytes). Re-flashing is
  not possible without hardware.
- **OTA injection attempts:** Source-verified that OTA is not active.
- **Brute-force nodeId crashes:** Could disconnect legitimate nodes.
- **Spoofing another physical HRW:** Don't have one to impersonate.
- **Aggressive fuzzing of mesh:** Already exhausted, low value.

## What WOULD be valuable (requires user authorization)

If the user is willing to share:
- **The current WiFi password (now that it's `12345678    `)**
  - Already known: "12345678    " (12 bytes padded)
  - Working in current session
- **A second physical HRW unit** for multi-node testing
- **The actual firmware binary** (extracted from the ESP32)
  - Would require hardware modification (forbidden)
- **Access to Vortice's dealer portal** for service manuals

## Conclusion

The research has reached a natural conclusion. The Vortice 12443
HRW is well-understood:
- Stock painlessMesh v1.4.2
- Read-only state broadcast
- No software control
- No sensor data
- No configuration

Further research would require either:
- Physical experiments (Group A)
- Or accepting the conclusion and moving on

The user's choice of action items depends on their goals:
- If they want HA: refactor to read-only (D1, D6)
- If they want full control: buy a different product (BRA.VO M 12164)
- If they want research: physical experiments (Group A)

— End —
