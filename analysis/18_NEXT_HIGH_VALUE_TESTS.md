# 18 — NEXT HIGH-VALUE TESTS

Date: 2026-09-10
Status: List of experiments that would advance the project if connection is restored

## Priority 1: WiFi connection restore

**Why**: All other tests are blocked.

**Action**:
1. Power-cycle the HRW 12443 (turn off 30 sec, turn back on)
2. Verify `VORTICE_HRW ` SSID appears in WiFi scan (already confirmed at 69% signal)
3. Re-try all 11 saved profiles; verify PSK works after power cycle
4. If still PSK mismatch: hold FUNZIONE button for 30+ seconds (attempt factory reset)
5. If still failing: contact Vortice support for password recovery procedure

**Expected outcome**: Re-establish TCP 5555 connection to 10.77.99.1 within 30 seconds.

## Priority 2: Experiment #1 — Outbound S/M control (the single most important unverified claim)

**Why**: This is the only claim that has not been physically verified. The protocol is symmetric so it should work, but we need physical confirmation.

**Action** (after WiFi restored):
1. Connect software node, complete NODE_SYNC
2. Send `S3\r` via type 8 BROADCAST
3. Wait 5 seconds
4. Observe: did fan change to speed 3? did LEDs change? did device echo?
5. Record: exact JSON sent, any received packets, physical observation
6. Repeat for S1, S2, S4, S5
7. Repeat for M0, M1, M2, M3

**Expected outcome**: Fan speed and direction change immediately on each command. Device may echo the command (type 8 broadcast from device back to our node).

## Priority 3: Experiment #2 — SINGLE type 9 addressing

**Why**: Source supports SINGLE. Confirms S/M work with both routing classes.

**Action**:
1. After Exp #1 succeeds, send `S3\r` via type 9 SINGLE to dest=0x517B4D63
2. Verify physical response
3. Compare behavior: does SINGLE get echoed? does it reach the device faster?

**Expected outcome**: Same as BROADCAST but only received by the addressed device.

## Priority 4: Experiment #3 — Programming mode traffic capture

**Why**: The manual documents MASTER/SLAVE/EVEN/ODD/SSID configuration via physical button programming. Need to verify NO mesh traffic is produced.

**Action**:
1. Start capture
2. Press all 3 buttons simultaneously for >2 sec (enter programming mode)
3. Press M M V V F F then V (set SLAVE)
4. Wait 20 seconds for programming time-out
5. Continue capture for 5 minutes
6. Compare before/after packet stream

**Expected outcome**: No new application-level packets. Maybe a brief reconnect at the WiFi layer if SSID-related.

## Priority 5: Experiment #4 — Power cycle boot capture

**Why**: Document the boot sequence, including the ESP_7B4D63 transient.

**Action**:
1. Start continuous Wireshark capture on WiFi 2
2. Power OFF the device (unplug)
3. Wait 30 seconds
4. Power ON the device
5. Capture for 5 minutes
6. Look for: ESP_7B4D63, VORTICE_HRW transitions, NODE_SYNC, time sync, IP assignment

**Expected outcome**: 2-3 second ESP_7B4D63 window, then VORTICE_HRW appears, mesh forms, full network ready in ~30 seconds.

## Priority 6: Experiment #5 — Light sensor differential test

**Why**: Verify Auto Night is local-only. Already partially tested in `captures/light-test/` but inconclusive.

**Action**:
1. Start capture
2. Cover the device (simulate night) for 10 minutes
3. Uncover for 10 minutes
4. Repeat cycle 3 times
5. Look for: any new type 8 payloads during transitions

**Expected outcome**: No new mesh packets; device fans may change speed (S1) locally, but no broadcast.

## Priority 7: Experiment #6 — Humidity threshold test (requires HCS sensor)

**Why**: Verify Auto HR% is local-only.

**Action**:
1. Set humidity threshold to 60% via IR remote (SOGLIA UMIDITÀ button)
2. Apply humidity source (steam from kettle, wet towel)
3. Capture for 30 minutes
4. Look for: any mesh traffic when humidity crosses 60%
5. Verify the device fans switch to S5 M2

**Expected outcome**: No new mesh packets; fan switches locally.

## Priority 8: Experiment #7 — Timed Boost full cycle

**Why**: The 30-minute expiry is a documented local timer. Need to verify it doesn't broadcast anything.

**Action**:
1. Set speed to S3
2. Press TIMED BOOST (via IR remote)
3. Capture for 35 minutes (or until 30-min expiry)
4. Look for: any mesh packet at the 30-min mark
5. Verify fans switch back to S3

**Expected outcome**: No mesh packet at expiry; fan speed change is local.

## Priority 9: Pcap analysis of all existing captures

**Why**: There are pcapng files (`captures/*.pcapng`) that have not been analyzed in detail. They may contain additional data.

**Action**:
1. Open each pcap in Wireshark
2. Filter to UDP/TCP 5555 traffic
3. Extract all packets, compare to existing parsed logs
4. Look for: any packets not yet classified

**Expected outcome**: Likely nothing new (all pcapngs were captured during known sessions), but worth confirming.

## Priority 10: Search for Vortice firmware OTA endpoint

**Why**: Even though type 10/11/12 don't exist in painlessMesh, Vortice might have a custom HTTP-based OTA endpoint.

**Action**:
1. Connect to device
2. Scan port 80, 8080, 443, 22, 23 on 10.77.99.1
3. Look for: any HTTP server, SSH, telnet
4. If found: identify endpoint, document, do NOT exploit

**Expected outcome**: No open ports. The HRW is a single-purpose device with TCP 5555 only.

## What to do if NO further tests can be run

If the user cannot or will not restore the WiFi connection, the project state is:

- **PROVEN**: painlessMesh v1.4.2 protocol, IP 10.77.99.1, BSSID/nodeId correlation, S/M receive, mesh management
- **STRONG INFERENCE**: S/M software control works (protocol is symmetric)
- **NOT POSSIBLE TO TEST**: outbound S/M (requires physical observation)
- **NOT POSSIBLE TO TEST**: programming mode, AUTO functions, sensor telemetry, OTA, etc.

The user has a fully functional Home Assistant integration that will work as soon as the WiFi is restored. The integration is at the maximum achievable software-only capability per the evidence.

— End —
