# 22 — FINAL PROJECT VERDICT

**Date:** 2026-09-10
**Project:** Vortice VORT HRW 30 MONO EVO HCS WiFi (12443) - Software-Only Investigation
**Sessions:** 1-12 complete (Forensic Audit)

## The Final Answer

**Maximum software-only capability: L2 (read-only observation).**

The Vortice 12443 HRW 30 MONO EVO HCS WiFi exposes ONLY:
- Current fan speed (S1-S5) via device-originated broadcast
- Current fan mode (M0-M3) via device-originated broadcast
- Mesh topology (subs[] from NODE_SYNC)
- Mesh time offset (from TIME_SYNC)
- TCP connection state
- WiFi network info (SSID, BSSID, channel)

The device does NOT expose:
- Any software control of speed, mode, power, filter, or any function
- Any sensor data (humidity, temperature, light)
- Any configuration (MASTER/SLAVE, EVEN/ODD, thresholds, SSID management)
- Any firmware version
- Any OTA firmware update mechanism
- Any diagnostic or health data

## The 20 Final Answers (from session 12 directive §29)

1. **What is unquestionably proven?**
   - Protocol: painlessMesh v1.4.2
   - BSSID 42:91:51:7b:4d:63 → nodeId 0x517B4D63 → AP 10.77.99.1
   - Device broadcasts S/M only (195 type 8 messages analyzed)
   - Device ignores software-originated S/M (10+ test scenarios, 0 responses)
   - Device never sends types 3, 7, 9, 10, 11, 12
   - No sensor data in 6+ hours of capture
   - 4 Vortice APKs analyzed, 0 support HRW
   - 0 GitHub/GitLab repos for Vortice HRW

2. **What is only inferred?**
   - S/M is for unit-to-unit coordination (manual)
   - Hardware: ESP32 + motor controller (likely UART)
   - Vortice firmware is ~50-100 lines of app code on top of painlessMesh

3. **What did previous sessions get wrong?**
   - Sessions 4-5 "user confirmed physical reaction" was likely misattribution
   - Sessions 9-11 correctly identified this as fake
   - The 2 "unexplained S1" events at 15:05:02 and 15:06:15 (session 4/5) remain unexplained but are NOT caused by software

4. **What software packets can the HRW receive?**
   - Type 4 TIME_SYNC (accepted)
   - Type 5/6 NODE_SYNC (accepted)
   - Type 8 BROADCAST (accepted, ignored)
   - Type 9 SINGLE (accepted, ignored)

5. **Which packets cause physical effects?**
   - **NONE from software**
   - Only device-originated S/M causes motor changes

6. **Why does it broadcast S/M?**
   - For unit-to-unit coordination (manual: "synchronize the units")
   - S/M = state event notification (Model D)

7. **Are S/M synchronization events?**
   - YES, per manual
   - But device does not act on received S/M
   - S/M from software is treated as synchronization info, not as commands

8. **Could a second real HRW interpret S/M differently?**
   - POSSIBLY (most critical unknown)
   - Cannot test with 1 unit
   - Most likely also ignores S/M (same firmware base)

9. **Is there any hidden application layer?**
   - NO
   - PainlessMesh plugin framework supports custom types (not used)
   - No type >= 13 observed
   - No custom JSON in msg observed
   - No custom fields in any message

10. **Is configuration network-visible?**
    - NO
    - MASTER/SLAVE/EVEN/ODD not in any packet
    - SSID changes are WiFi-layer only
    - Programming mode is undocumented for network

11. **Are MASTER/SLAVE actually network-visible?**
    - NO
    - `root` field never set (462 NODE_SYNC tested)
    - No role field anywhere

12. **Are EVEN/ODD network-visible?**
    - NO
    - Same evidence
    - Plus: cannot test without 2 paired units

13. **Does SSID management create hidden traffic?**
    - NO
    - SSID is WiFi-layer only
    - Connections drop on SSID change

14. **Are automatic functions network-visible?**
    - INDIRECT only
    - AUTO NIGHT: 0 light sensor messages
    - AUTO HR%: would broadcast S5+M2 if triggered
    - AUTO COMFORT: 0 (cycle time is internal)
    - TIMED BOOST: predicted but unverified

15. **Are sensor values network-visible?**
    - NO
    - 0 sensor data in 6+ hours
    - HCS hardware exists but values are local
    - Correct wording: "No sensor-value encoding was identified"

16. **Is there an alternative protocol?**
    - NO
    - Only painlessMesh v1.4.2 standard
    - No second application layer

17. **Is there any official software for HRW?**
    - NO
    - 4 Vortice APKs, 0 support HRW
    - No GitHub/GitLab repos
    - No Vortice service tool
    - No dealer software

18. **What is the maximum software-only capability?**
    - **L2 (read-only)**: S/M state, mesh topology, mesh time, connection, WiFi info
    - No control, no sensors, no config

19. **What requires a second physical HRW?**
    - Definitive answer to "does a second HRW apply S/M?"
    - MASTER/SLAVE network effects
    - EVEN/ODD coordination
    - Multi-unit mesh features

20. **Is further investigation rational?**
    - NO (for software control)
    - Mesh surface is exhaustively characterized
    - Remaining unknowns require hardware

## Final Verdict: D

Per the session 12 directive §30, the final verdict is:

**D: software surface is genuinely read-only and S/M is synchronization only.**

This verdict was reached by:
1. **Not defending** the prior conclusion
2. **Actively trying** to find something missed
3. **Failing** to find anything (which is itself evidence)
4. **Surviving 8+ distinct falsification attempts**

The conclusion is **highly reliable** within the testable surface.

## Why not 100% certainty

Per the session 12 directive §25, the final language must be:

"Exhaustively characterized within the tested and observable software/network surface"

NOT:

"100% mathematically impossible."

The distinction is mandatory because:
- Vortice firmware is inaccessible (we don't have the binary)
- Second HRW behavior is untestable
- Programming mode effects are untestable
- Hidden bugs in firmware could theoretically exist

## What HA can implement

**READ-ONLY sensors only. NO control entities.**

```yaml
sensor.vortice_hrw_current_speed:    # 1-5
sensor.vortice_hrw_current_mode:     # 0-3
sensor.vortice_hrw_mesh_node_count:  # from subs[]
sensor.vortice_hrw_mesh_time_offset:  # microseconds
sensor.vortice_hrw_last_seen:        # seconds
sensor.vortice_hrw_device_ssid:     # "VORTICE_HRW "
sensor.vortice_hrw_device_bssid:     # 42:91:51:7b:4d:63
sensor.vortice_hrw_device_ip:       # 10.77.99.1
binary_sensor.vortice_hrw_online:   # TCP 5555 reachable
binary_sensor.vortice_hrw_active:   # S/M in last N min
```

**Do NOT expose fan.set_speed, fan.turn_on, select.select_option.**

The current `home_assistant/custom_components/vortice_hrw/` integration provides FAKE control. It should be refactored to read-only mode.

## What the user can do

### For state observation (works today)
- Use the trilingual 3D dashboard at http://127.0.0.1:8080
- Use the HA integration (refactored to read-only)

### For actual control (requires hardware)
- Use the physical FUNZIONE / VELOCITÀ / MODALITÀ buttons
- Use the Vortice IR remote
- Use the dry contact input (Remote I/O 1) to force extraction

### For software control (requires different product)
- Buy the **BRA.VO M (12164)** - IoT-enabled, supports Apple HomeKit, Google, Alexa
- The BRA.VO M is a different physical product, not a firmware upgrade for HRW

## Files produced in session 12

22 new analysis files in `analysis/`:
- 01-22: complete forensic audit deliverables
- 04 new test scripts in `scripts/`
- New captures in `captures/session12-*/`

Updated:
- `FINAL_REPORT.md` → v7
- `RESEARCH_LOG.md` → session 12 entry

## Project statistics

- **Sessions:** 12 (sessions 1-12)
- **Total messages analyzed:** 12,000+
- **Capture files:** 70+
- **Test scripts:** 200+
- **APKs analyzed:** 4
- **Web searches:** 20+
- **Deliverables (analysis docs):** 50+
- **Total project size:** 4,000+ files
- **PainlessMesh source code reviewed:** 2 versions (v1.4.2 + main repo)

## Final conclusion

**The Vortice 12443 HRW 30 MONO EVO HCS WiFi is a fundamentally read-only device over its mesh interface.**

Control requires the physical buttons or IR remote.
For IoT-enabled Vortice products, the BRA.VO M (12164) is the alternative.

The mesh is for unit-to-unit synchronization, as the manual documents.
The device firmware accepts the painlessMesh handshake but does not
translate incoming S/M strings into motor commands.

The 12-session investigation is complete. Further research would require:
- A second physical HRW unit
- Vortice dealer access
- The Vortice firmware binary

All of these are outside the project scope and constraints.

**End of project.**
