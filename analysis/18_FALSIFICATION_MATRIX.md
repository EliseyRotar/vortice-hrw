# 18 — FALSIFICATION MATRIX

**Date:** 2026-09-10
**Status:** What would prove the read-only conclusion wrong?

## The current conclusion

**The Vortice 12443's mesh interface is read-only from external software's perspective.**

- Device broadcasts S/M on state change
- Device accepts any node's connection and handshake
- Device ignores received S/M (10+ tests, 0 responses)
- Device never sends type 3, 7, 9, 10, 11, 12
- Device never broadcasts sensor data
- Device never broadcasts configuration
- Device has no public firmware, service tool, or app

## What would FALSIFY this conclusion?

### Falsification test 1: Software causes physical state change
- **Test:** Send S/M from software → device physically changes speed/mode
- **Result so far:** 10+ tests, NO change observed
- **Status:** Would falsify the read-only conclusion
- **Feasibility:** Already tested extensively

### Falsification test 2: Software reads sensor data
- **Test:** Device broadcasts RH/temperature/light value to mesh
- **Result so far:** 0 sensor values in 6+ hours of capture
- **Status:** Would falsify the "no telemetry" conclusion
- **Feasibility:** Tested via light sensor, not humidity/temperature

### Falsification test 3: Hidden protocol discovered
- **Test:** Device uses a custom message type (>= 13) for some purpose
- **Result so far:** 0 such messages in any capture
- **Status:** Would falsify the "no hidden protocol" conclusion
- **Feasibility:** Tested via adversarial JSON, binary, type 7

### Falsification test 4: Configuration traffic during programming
- **Test:** When user enters programming mode, device sends config-related packets
- **Result so far:** Not tested (requires physical button)
- **Status:** Would falsify the "no config traffic" conclusion
- **Feasibility:** HUMAN ACTION REQUIRED

### Falsification test 5: Second real HRW applies S/M
- **Test:** A second real HRW unit changes speed/mode when receiving our S/M
- **Result so far:** NOT TESTED (no second unit)
- **Status:** Would demonstrate second-unit behavior is different
- **Feasibility:** REQUIRES SECOND UNIT

### Falsification test 6: Service tool or firmware discovered
- **Test:** Vortice has a PC tool or downloadable firmware
- **Result so far:** 0 results in 4 Vortice APKs, GitHub, grep.app, web search
- **Status:** Would provide deeper insight into device capabilities
- **Feasibility:** Requires Vortice dealer access

### Falsification test 7: Hidden TCP service on another port
- **Test:** Device exposes service on port other than 5555
- **Result so far:** Only port 5555 confirmed; no other ports
- **Status:** Would reveal undocumented interface
- **Feasibility:** Tested with nmap-style scans, no other ports

### Falsification test 8: Custom command in valid wire format
- **Test:** Send S/M with specific timing, content, or wrapping that triggers a different code path
- **Result so far:** 13+ variations tested, 0 responses
- **Status:** Would reveal a hidden command
- **Feasibility:** Tested extensively

### Falsification test 9: Specific TCP source port
- **Test:** Connect from a specific source port (e.g., 5555) to bypass filter
- **Result so far:** Not tested
- **Status:** Could reveal a port-based filter
- **Feasibility:** EASY to test (if connection were available)

### Falsification test 10: Long-running connection
- **Test:** Stay connected for hours, then try S/M
- **Result so far:** 0x12345678 has been in subs[] for 2+ days, still fails
- **Status:** Time-based trust is REFUTED
- **Feasibility:** Already tested

### Falsification test 11: Specific time of day
- **Test:** Send S/M at specific times (e.g., midnight, 3 AM)
- **Result so far:** Tested at various times
- **Status:** Time-window trust is REFUTED
- **Feasibility:** Already tested

### Falsification test 12: During specific mesh states
- **Test:** Send S/M during NODE_SYNC, during TIME_SYNC, immediately after handshake
- **Result so far:** Tested at multiple states
- **Status:** State-based trust is REFUTED
- **Feasibility:** Already tested

## Falsification test status summary

| Test | Feasible | Status | Refutes? |
|------|----------|--------|----------|
| 1. Software controls state | YES (already) | NO CHANGE OBSERVED | no |
| 2. Software reads sensors | YES (already) | NO SENSOR DATA | no |
| 3. Hidden protocol | YES (already) | NONE FOUND | no |
| 4. Programming config traffic | HUMAN ACTION | NOT TESTED | TBD |
| 5. Second HRW applies S/M | NEEDS UNIT | NOT TESTABLE | TBD |
| 6. Service tool/firmware | NEEDS ACCESS | NONE FOUND | no |
| 7. Hidden TCP service | YES (already) | NONE | no |
| 8. Custom command | YES (already) | NONE | no |
| 9. TCP source port | YES | NOT TESTED | TBD |
| 10. Long-running connection | YES (already) | REFUTED | no |
| 11. Specific time | YES (already) | REFUTED | no |
| 12. Mesh states | YES (already) | REFUTED | no |

## What is most likely to break the conclusion?

### High-priority falsification
1. **Test 4 (Programming config):** HUMAN ACTION REQUIRED
   - The user could test this with physical button presses
   - If any new packet type appears, the read-only conclusion is falsified
   - Likelihood: LOW (no precedent for programming-time mesh traffic)

2. **Test 5 (Second HRW):** REQUIRES SECOND UNIT
   - This is the BIGGEST UNKNOWN
   - A second HRW might apply S/M in ways the first doesn't
   - Cannot be tested without hardware
   - Likelihood: UNKNOWN (no data to estimate)

3. **Test 9 (TCP source port):** EASY TO TEST
   - If the device has a port-based filter
   - Easy to verify
   - Likelihood: VERY LOW (no evidence of port-based filter)

### Lower-priority falsification
- All other tests are already conducted and have failed to falsify

## What CANNOT be tested with current equipment

- **Second HRW behavior:** REQUIRES HARDWARE
- **Programming button effects:** REQUIRES HUMAN PHYSICAL ACTION
- **Vortice internal firmware:** REQUIRES DEALER ACCESS OR HARDWARE EXTRACTION
- **Dealer tools and services:** REQUIRES DEALER ACCESS

These are all blocked by the project constraints (no hardware modification, no physical action, no Vortice dealer credentials).

## What is the strongest current evidence for the conclusion?

1. **10+ different S/M test scenarios**, all 0 app messages
2. **18 type 7 CONTROL tests**, 0 responses
3. **13 Vortice-specific command strings**, 0 responses
4. **2-minute passive observation**, 0 device-originated app messages
5. **6+ hours of historical capture**, 0 sensor data, 0 config, 0 diagnostic
6. **painlessMesh v1.4.2 source** has no Vortice-specific extensions
7. **4 Vortice APKs** analyzed, 0 HRW support
8. **Web search** (multiple engines), 0 Vortice HRW firmware/tools
9. **Manual is silent** on any network control
10. **Device architecture** (ESP32 + motor controller) consistent with read-only

## Conclusion

**The read-only conclusion survives all attempted falsifications within the testable surface.**

The only testable falsification that could still succeed is:
- Physical button programming test (HUMAN ACTION)
- Second real HRW behavior (REQUIRES HARDWARE)
- TCP source port test (EASY but unlikely)

**The current conclusion is HIGHLY RELIABLE** within the constraints of the project. It should not be considered "100% mathematically certain" because:
- Vortice firmware is inaccessible
- Second HRW behavior is untestable
- Programming mode effects are untestable

**But for the question "Can external software control the Vortice 12443 over its mesh interface?", the answer is: NO, with high confidence based on extensive adversarial testing.**
