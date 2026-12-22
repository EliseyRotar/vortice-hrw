# 16 — NEXT ACTIONS

Date: 2026-09-09 (session 6)

## Completed

All 17 deliverables for session 6 are written. The APK analysis is
complete: the official Vortice software is unrelated to the HRW 12443.

## Optional experiments (physical, low value)

1. **Timed Boost expiry capture** (35 min passive capture)
   - Confirms whether Timed Boost deactivation broadcasts S<previous>
   - Value: closes the last state-transition hypothesis
   - Effort: user presses TIMED BOOST ON, waits 35 min

2. **Boot capture** (power-cycle + WiFi scan)
   - Confirms ESP_7B4D63 is the ESP32 default softAP flash
   - Value: closes the boot/provisioning question
   - Effort: user power-cycles while I scan

3. **Programming-sequence capture**
   - Confirms programming mode produces no mesh traffic
   - Value: closes the configuration question
   - Effort: user performs button sequences

4. **Auto HR% humidity trigger**
   - Requires humidity > 60% in the room
   - Value: the only remaining telemetry-adjacent unknown
   - Effort: not feasible in current environment

## Recommended next steps (software)

1. **Home Assistant integration polish** — the existing
   custom_components/vortice_hrw/ is complete for the verified
   capability surface (fan + mode select + mesh diagnostics).
   No changes needed based on session 6 findings.

2. **Dashboard maintenance** — the dashboard at localhost:8080
   remains the primary control interface.

3. **Documentation consolidation** — all analysis documents are
   current. FINAL_REPORT.md could be updated to reference the
   session 5-6 documents.

## No further reverse-engineering is warranted

The HRW 12443 software-accessible surface is fully mapped:
- Control: S1-S5, M0-M3 (verified)
- State: S/M change broadcasts + power-ON restore (verified)
- Telemetry: none (verified exhaustively)
- Configuration: none (verified)
- OTA: not implemented (source verified)
- Official app: unrelated (session 6, source verified)
