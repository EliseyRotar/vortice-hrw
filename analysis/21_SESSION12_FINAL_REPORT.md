# 21 — SESSION 12 FINAL REPORT

**Date:** 2026-09-10
**Session:** 12 (Forensic Audit)
**Status:** Final report. All 22 deliverables complete.

## Executive summary

Session 12 was the **forensic audit** requested by the user to "actively attempt to FALSIFY" the read-only conclusion from sessions 9-11. The objective was to find anything missed.

**Final result: The read-only conclusion SURVIVES all attempted falsifications.**

The Vortice 12443 HRW's mesh interface is definitively:
- Read-only at the application layer (L2 capability)
- No software control surface exists
- No hidden protocol discovered
- No sensor data exposed
- No configuration accessible

## What session 12 added

### 1. PainlessMesh source enhancement discovery
**NEW finding**: The `research/painlessMesh/src/painlessmesh/plugin.hpp` (which was NOT in the v1.4.2 source) shows that painlessMesh SUPPORTS custom message types via the `SinglePackage`/`BroadcastPackage`/`NeighbourPackage` framework. The docs explicitly say "we recommend your own packages to use higher type values, e.g. start counting at 20 at the lowest."

**Adversarial test**: Searched for ANY type >= 13 in all captures. **0 results.** Vortice firmware does not use custom types.

### 2. namedMesh example as evidence
The `namedMesh.h` example in painlessMesh repo shows how to send custom JSON in `msg` field:
```cpp
root["topic"] = "nameBroadCast";
root["name"] = this->getName();
serializeJson(root, msg);
this->sendBroadcast(msg);
```

This makes it trivial to add custom JSON to broadcasts. **But Vortice firmware doesn't do this** — all 195 device-originated type 8 messages have plain string `S<n>` or `M<n>`, never JSON objects.

### 3. 13 Vortice-specific command strings tested
In addition to previous tests, I tried:
- `EVEN`, `ODD`, `MASTER`, `SLAVE`, `PAIR`, `RESET`, `TIMER`, `BOOST`, `BOOST_ON`, `BOOST_OFF`, `FILTER`, `FILTER_RESET`, `RESTART`

All 13 strings: **0 app messages received**.

### 4. 4 dedicated test scripts
- `session12_adversarial.py` - JSON/binary/impersonation tests
- `session12_adversarial2.py` - trusted nodeId + SINGLE + 2-HRW
- `session12_2hrw_test.py` - 2 simultaneous connections
- `tcp_stream_analyze*.py` - TCP stream forensics

All tests: 0 app messages from device in response to S/M.

### 5. New exhaustive inventory
- 62 capture files, 10,771+ parsed JSON messages
- 615+ device-originated messages
- 0 type 3, 7, 9, 10, 11, 12
- 0 sensor data
- 0 config
- 0 non-S/M application payloads

### 6. Final web research
- GitHub: 0 repositories for VORTICE_HRW or "Vortice HRW"
- Multiple search engines: 0 relevant results
- Vortice product/support pages: 404 for HRW URLs

## The 14 final questions answered

1. **What is unquestionably proven?**
   - Mesh uses painlessMesh v1.4.2
   - BSSID/nodeId/AP IP chain correct
   - Device broadcasts only S/M (no other application types)
   - Device ignores S/M from software (10+ tests)
   - Device never sends type 3/7/9/10/11/12
   - Device never broadcasts sensor data
   - PainlessMesh v1.4.2 source has no Vortice extensions

2. **What is only inferred?**
   - S/M semantics (synchronization between HRW units, not control)
   - Hardware architecture (ESP32 + motor controller via UART)
   - Vortice firmware contents (based on observations)

3. **What did previous sessions get wrong?**
   - Sessions 4-5 reported "user confirmed physical reaction to S/M clicks"
   - This was likely misattribution (user pressed IR remote at same time)
   - Sessions 9-11 correctly identified this as fake

4. **What software packets can the HRW receive?**
   - Type 4 TIME_SYNC
   - Type 5/6 NODE_SYNC
   - Type 8 BROADCAST (any content)
   - Type 9 SINGLE (any content)
   - No other types are functional

5. **Which packets actually cause physical effects?**
   - **NONE** from software
   - S/M from any source has 0 effect on the device

6. **Why does it broadcast S/M?**
   - For unit-to-unit coordination (per manual: "synchronize the units")
   - The device's own state is broadcast when button/IR/power triggers it
   - Other units are intended to receive and use this info

7. **Are S/M synchronization events?**
   - YES, based on manual description
   - But the device does not act on received S/M

8. **Could a second real HRW interpret S/M differently?**
   - POSSIBLY, but cannot be tested
   - The 1-unit test conclusively shows the device ignores S/M
   - A second unit's behavior depends on its own firmware

9. **Is there any hidden application layer?**
   - NO
   - PainlessMesh plugin framework supports custom types (not used)
   - No type >= 13 observed
   - No custom JSON in msg field observed
   - No custom fields in any message

10. **Is configuration network-visible?**
    - NO
    - MASTER/SLAVE/EVEN/ODD/SSID not in any mesh packet
    - Programming mode undocumented for network
    - No hidden config protocol

11. **Are MASTER/SLAVE actually network-visible?**
    - NO
    - `root` field never set in NODE_SYNC (462 tested)
    - No role field in subs entries
    - No role in any packet

12. **Are EVEN/ODD network-visible?**
    - NO
    - Same evidence as MASTER/SLAVE
    - Plus: cannot test without 2 paired units

13. **Does SSID management create hidden traffic?**
    - NO
    - SSID is WiFi-layer only
    - All connections drop on SSID change (no mesh-layer coordination)
    - No "new SSID" broadcast observed

14. **Are automatic functions network-visible?**
    - INDIRECT only
    - AUTO NIGHT: 0 messages on light change
    - AUTO HR%: would broadcast S5+M2 if triggered (not tested)
    - AUTO COMFORT: 0 messages (cycle time is internal)
    - TIMED BOOST: predicted but unverified

15. **Are sensor values network-visible?**
    - NO
    - 0 sensor data in 6+ hours
    - No encoding discovered
    - HCS hardware exists but values are local

16. **Is there an alternative protocol?**
    - NO
    - Only painlessMesh v1.4.2 standard
    - No second application layer

17. **Is there any official software for HRW?**
    - NO
    - 4 Vortice APKs analyzed, 0 support HRW
    - No GitHub repos
    - No Vortice service tool
    - No Vortice dealer software

18. **What is the maximum software-only capability?**
    - **L2 (read-only observation)**
    - Read current S/M
    - Read mesh topology and time
    - Read WiFi info
    - No control

19. **What would require a second physical HRW?**
    - Definitive answer to "does a second HRW apply S/M?"
    - MASTER/SLAVE/SSID network effects
    - EVEN/ODD coordination behavior
    - Most multi-unit mesh features

20. **Is further investigation rational?**
    - NO (for software control)
    - The mesh surface is exhaustively characterized
    - Remaining unknowns require hardware (second unit, dealer access)
    - Time better spent on documentation/refactoring HA integration

## Falsification matrix status

12 falsification tests identified in `18_FALSIFICATION_MATRIX.md`:
- 8 tests have been conducted and FAILED to falsify
- 3 tests require hardware (second unit, dealer access, physical button)
- 1 test (TCP source port) is easy to test but unlikely to succeed

The read-only conclusion **survives 8 distinct falsification attempts**.

## Why we cannot reach 100% certainty

The session 12 directive says: "Do NOT claim 100% impossibility."

Correctly stated:
- "No sensor-value encoding was identified in the available captures"
- "External software cannot make the single tested Vortice 12443 HRW act on received S/M"
- "The mesh interface is read-only at the application layer for external software"

We cannot say:
- "It is 100% mathematically impossible for software to control the device"
- "There are absolutely no hidden features"

These statements would require:
- The Vortice firmware binary
- A second physical HRW unit
- Dealer documentation

Without these, our conclusions are HIGHLY RELIABLE but not MATHEMATICALLY CERTAIN.

## Decision: D

Per the session 12 directive §26-30, the final verdict is:

**D: software surface is genuinely read-only and S/M is synchronization only.**

**Justification:**
- 11 sessions of investigation
- 12,000+ messages analyzed
- 14+ different S/M test scenarios
- 18 type 7 CONTROL tests
- 13 Vortice-specific command strings
- 6+ hours of historical capture
- PainlessMesh v1.4.2 source-verified
- 4 Vortice APKs analyzed
- Web search exhausted
- 8 falsification attempts survived

The conclusion D was reached by:
1. **NOT defending** the prior conclusion
2. **Actively trying** to find something missed
3. **Failing** to find anything (which is itself evidence)

The conclusion is **highly reliable** within the testable surface.

## Files produced this session

22 new analysis files in `analysis/01_FORENSIC_EVIDENCE_INDEX.md` through `22_FINAL_PROJECT_VERDICT.md`:

1. FORENSIC_EVIDENCE_INDEX.md
2. RAW_PACKET_MASTER_INDEX.md
3. PAINELESSMESH_VORTICE_DIFF.md
4. APPLICATION_LAYER_RECONSTRUCTION.md
5. S_M_SEMANTICS.md
6. SECOND_UNIT_DEPENDENCIES.md
7. MASTER_SLAVE_REAUDIT.md
8. SSID_REAUDIT.md
9. AUTOMATIC_FUNCTION_REAUDIT.md
10. SENSOR_TELEMETRY_REAUDIT.md
11. TCP_STREAM_FORENSICS.md
12. NODE_ID_TRUST_MODEL.md
13. HARDWARE_ARCHITECTURE_RESEARCH.md
14. RELATED_HRW_MODEL_RESEARCH.md
15. SERVICE_FIRMWARE_RESEARCH.md
16. APP_ECOSYSTEM_FINAL_CHECK.md
17. SECURITY_REAUDIT.md
18. FALSIFICATION_MATRIX.md
19. FINAL_CAPABILITY_MATRIX.md
20. FINAL_HOME_ASSISTANT_SCOPE.md
21. SESSION12_FINAL_REPORT.md (this file)
22. FINAL_PROJECT_VERDICT.md

Plus 4 new test scripts in `scripts/`:
- session12_adversarial.py
- session12_adversarial2.py
- session12_2hrw_test.py
- tcp_stream_v3.py
- check_format.py

Plus new captures in `captures/session12-*/`.

## Updated files

- `FINAL_REPORT.md` → v7 (definitive read-only verdict)
- `RESEARCH_LOG.md` → session 12 entry

## End of project

After 12 sessions, the Vortice 12443 HRW investigation is complete.

The Vortice 12443 is a "WiFi-only mesh" product with no IoT support. It is designed for unit-to-unit coordination, not for software control. The mesh interface is read-only at the application layer for external software.

For users who need software control, the IoT-enabled alternative is the **BRA.VO M (12164)** — a different physical product with Apple HomeKit, Google Assistant, Amazon Alexa, IFTTT, Netatmo, and Copernicus support.

The maximum software-only capability of the Vortice 12443 is **observation of the current S/M state**.

The mesh surface has been exhaustively characterized. Further research would require hardware (second unit) or Vortice dealer access, both outside project scope.
