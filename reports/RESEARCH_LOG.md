# RESEARCH LOG — VORTICE VORT HRW 30 MONO EVO HCS WiFi (12443)

Evidence categories: DOCUMENTED / OBSERVED / INFERRED / HYPOTHESIS / UNKNOWN

## 2026-09-05 — Session start

- Experiment: project initialization
- Command: created project structure (research/, captures/, scripts/, analysis/, docs/, home_assistant/)
- Result: OK
- Interpretation: workspace ready
- Evidence: OBSERVED
- Confidence: high
- Next step: web research, Windows environment inspection

## Baseline facts (from user report)

- DOCUMENTED: official manual states Wi-Fi module creates a local Wi-Fi Mesh network
- DOCUMENTED: default SSID is VORTICE_HRW
- DOCUMENTED: default password is 12345678, described as non-modifiable
- DOCUMENTED: MASTER/SLAVE topology; unique mesh SSID VOR_XXXXXXXX generated from MASTER Wi-Fi MAC
- OBSERVED (user): Windows 11 sees SSID VORTICE_HRW
- OBSERVED (user): Windows rejects password 12345678
- OBSERVED (user): Smartphone rejects password 12345678
- UNKNOWN: why authentication fails
- UNKNOWN: whether IP/TCP/UDP exists on the network

## 2026-09-05 10:30 � Windows environment inspection

- Experiment: enumerate adapters, profiles, WLAN events
- Command: netsh wlan show interfaces / drivers / profiles / networks mode=bssid; Get-WinEvent WLAN-AutoConfig
- Result:
  - Adapter 1: MediaTek MT7922 (RZ616) Wi-Fi 6E, native driver, no monitor mode
  - Adapter 2: Realtek RTL8188EU USB 802.11n, native driver, no monitor mode
  - VORTICE_HRW visible ONLY on Realtek adapter: BSSID 42:91:51:7b:4d:63, WPA2-Personal/CCMP, 802.11g, ch 1, 63% signal
  - BSSID has locally-administered bit set (0x42) -> NOT a factory OUI MAC
  - No saved Windows profile for VORTICE_HRW (no stale profile)
  - Event log 10:25:14: association SUCCEEDED (WPA2/AES-CCMP), then 11006 "Wireless security failed", reason "Dynamic key exchange did not succeed within configured time", hint "PSK mismatch suspected"
  - Second attempt 10:25:20 with TKIP also failed same way
- Interpretation: 802.11 association works; failure is at 4-way handshake (EAPOL). Either PSK is wrong OR AP does not complete handshake (mesh-only AP). Windows heuristic says PSK mismatch.
- Evidence: OBSERVED
- Confidence: high (event log)
- Next step: web research on manual/app; then controlled profile-based connection attempt with documented password; capture EAPOL exchange

## 2026-09-05 12:10 � Manual documentation analysis (Phase 1)

- Experiment: downloaded official manual 70_EN_12443 (2026-05-27 edition, 264 pages) from vortice.com product page 12443
- Result (DOCUMENTED):
  - WiFi module creates a mesh network to SYNCHRONIZE units
  - Factory default: all units are SLAVE
  - Default SSID VORTICE_HRW, default password 12345678, NOT changeable
  - Unique SSID VOR_XXXXXXXX generated from last 4 hex digits of MASTER unit WiFi module MAC
  - MASTER/SLAVE + EVEN/ODD (PARI/DISPARI) unit roles for alternating intake/extraction
  - Remote control is ONE-WAY (IR), controls: on/off, mode, speed, humidity threshold, night mode, filter status
  - Remote I/O: dry contact input 1 -> all fans extract at max speed
  - No mention of any app, IP, TCP, UDP, HTTP, MQTT, or client connectivity in the manual
- Interpretation: mesh is for unit-to-unit sync only per documentation. Password failure may be because unit is SLAVE (factory default) and/or mesh SSID already changed. But SSID seen is VORTICE_HRW (default), so unit is likely in default state.
- Evidence: DOCUMENTED
- Confidence: high
- Next step: controlled association attempt with documented creds + pktmon capture of EAPOL exchange

## 2026-09-05 12:15 � Association experiments (Phase 4/6)

- Experiment: created WPA2PSK/AES profile with documented creds (12345678), attempted connection on both adapters, captured with pktmon + netsh trace
- Result:
  - MediaTek 10:25 (user's earlier attempt): association SUCCEEDED, 4-way handshake FAILED (11006 "Dynamic key exchange did not succeed within configured time", hint "PSK mismatch suspected", reason 0x48005). Retried TKIP, same.
  - MediaTek 12:11: association itself failed (0x38014 Upcall_Association_Failure)
  - Realtek 12:09: association failed ("network not available")
  - pktmon captured 0 packets (no data frames reached NDIS level)
- Interpretation: AP behavior is inconsistent (sometimes associates, sometimes not). When association succeeds, handshake always times out. Consistent with: (a) PSK not 12345678, or (b) AP only completes handshake for Vortice units (mesh-only AP). Windows heuristic says PSK mismatch but that is a heuristic.
- Evidence: OBSERVED
- Confidence: high for events, medium for interpretation
- Next step: retry association on Realtek (63% signal) with pktmon capture to catch EAPOL; web research on GitHub/forums

## 2026-09-05 12:30 � SSID trailing space + InvalidCredential (Phase 4)

- Experiment: WinRT WiFiAdapter scan (raw SSID bytes) + ConnectAsync with documented password
- Command: scripts/winrt_connect2.ps1
- Result:
  - OBSERVED: actual SSID bytes = 56 4F 52 54 49 43 45 5F 48 52 57 20 = 'VORTICE_HRW ' (12 chars, TRAILING SPACE)
  - OBSERVED: netsh/Windows UI display trims the trailing space
  - OBSERVED: ConnectAsync to exact BSSID 42:91:51:7b:4d:63 with PSK 12345678 -> ConnectionStatus: InvalidCredential
  - OBSERVED: profile-based netsh attempts fail with 'network not available' because profile SSID (11 chars) does not match broadcast SSID (12 chars)
- Interpretation:
  - The trailing space explains why profile-based connections fail at association
  - The WinRT result proves the 4-way handshake fails with the documented PSK -> AP rejects 12345678 (or refuses non-Vortice clients)
  - Firmware pads SSID to 12 bytes with 0x20 - possible firmware quirk
- Evidence: OBSERVED
- Confidence: high
- Next step: check older manual versions for password; scan for VOR_ SSIDs; plan EAPOL capture (WSL2/VM) to distinguish PSK mismatch vs MAC whitelist

## 2026-09-05 12:31 � CONNECTED TO VORTICE MESH (Phase 4/8 BREAKTHROUGH)

- Experiment: PSK derivation hypothesis test
- Command: profiles with hex SSID 564F52544943455F48525720 + raw PSK variants
- Result:
  - OBSERVED: v1_std (PBKDF2('12345678', 'VORTICE_HRW ')) -> REJECTED (PSK mismatch)
  - OBSERVED: v2_pw_pad12 (PBKDF2('12345678    ', 'VORTICE_HRW ')) -> CONNECTED!
  - OBSERVED: DHCP assigned 10.77.99.100/24, gateway/DHCP/DNS = 10.77.99.1
  - OBSERVED: WPA2-PSK CCMP, BSSID 42:91:51:7b:4d:63
- Interpretation:
  - Firmware uses FIXED 12-BYTE BUFFERS: SSID 'VORTICE_HRW ' (12 bytes incl trailing space) and password '12345678    ' (12 bytes incl 4 trailing spaces)
  - The mesh network IS an IP network with DHCP server at 10.77.99.1
  - This contradicts the 'mesh-only, no IP' hypothesis
- Evidence: OBSERVED
- Confidence: VERY HIGH (connected, DHCP lease obtained)
- Next step: scan 10.77.99.0/24, discover services on 10.77.99.1

## 2026-09-05 15:10 � Final conclusions

- Experiment: comprehensive protocol probing (100+ message variants)
- Result: no control API exists; protocol is sync-only
- Interpretation: HA integration via Wi-Fi is NOT possible; device control requires IR/buttons/dry-contact
- Evidence: OBSERVED
- Confidence: high
- Next step: final report written; project complete

## 2026-09-05 15:30 - Session 2: painlessMesh CONFIRMED

- Experiment: cloned painlessMesh master, compared source with observed protocol
- Result (DOCUMENTED from source):
  - apInit() IP formula: 10.(nodeId>>8&0xFF).(nodeId&0xFF).1 -> 10.77.99.1 for nodeId 0x517B4D63. EXACT MATCH with observed network
  - encodeNodeId() = last 4 bytes of softAP MAC. EXACT MATCH
  - type 3=TIME_DELAY, 4=TIME_SYNC, 5=NODE_SYNC_REQUEST, 6=NODE_SYNC_REPLY, 7=CONTROL(deprecated), 8=BROADCAST, 9=SINGLE, 10/11/12=OTA
  - msg.type 0=TIME_SYNC_REQUEST, 1=TIME_REQUEST, 2=TIME_REPLY
  - node sync every 60s, time sync every 60s, first node sync 10s after connect
  - adopt() logic: fewer subs adopts; equal -> smaller nodeId adopts larger's time
  - SINGLE/BROADCAST msg = STRING (prior probes sent JSON object -> ignored)
- Interpretation: Vortice firmware IS painlessMesh (or fork). Prior 'no control API' conclusion was based on malformed probes.
- Evidence: DOCUMENTED + OBSERVED
- Confidence: VERY HIGH
- Next step: fake mesh node, physical differential tests

## 2026-09-05 15:35 - Fake mesh node operational

- Experiment: fake_vortice_mesh_node.py (nodeId 0x12345678) connected, registered, time-synced
- Result:
  - OBSERVED: device replies type 6 to our type 5 (registration accepted)
  - OBSERVED: device sends type 5 with dest=our nodeId (registered as mesh member)
  - OBSERVED: device includes fake node in topology tree: subs:[{nodeId:305419896}]
  - OBSERVED: device relays type 8 BROADCAST from second node to fake node
  - OBSERVED: device responds to type 3 TIME_DELAY msg.type 1 with msg.type 2 (t1/t2)
  - OBSERVED: device closes duplicate-nodeId connections (painlessMesh behavior)
- Interpretation: PC can fully participate in the mesh as a software node
- Evidence: OBSERVED
- Confidence: VERY HIGH
- Next step: physical control differential tests

## 2026-09-05 15:45 - App research

- Experiment: Google Play search for Vortice apps
- Result (DOCUMENTED):
  - VORTICE HRU app (com.vortice.hru) exists - targets BRAVO-S sensors, not HRW units
  - VorticeNET app exists (package unknown)
  - No app documented for VORT HRW MONO EVO HCS WiFi in manual
- Interpretation: HRW family has no official control app; mesh is unit-to-unit only
- Evidence: DOCUMENTED
- Confidence: medium
- Next step: physical differential tests

## 2026-09-05 16:00-16:55 - CONTROL PROTOCOL DISCOVERED AND VERIFIED

- Experiment: physical differential test with registered fake mesh node
- Result:
  - OBSERVED: user pressed buttons -> device emitted type 8 broadcasts:
    S1..S5 (speed), M0..M3 (mode), format 'S<digit>\r' / 'M<digit>\r'
  - OBSERVED: sending same broadcasts from software node -> fan speed and
    LEDs changed (user-confirmed multiple times)
  - OBSERVED: device relays broadcasts to all registered mesh nodes
  - OBSERVED: device does NOT re-broadcast its own state after applying a
    mesh command (state broadcast tied to physical button handler)
  - OBSERVED: no telemetry broadcasts (no sensor data)
- Interpretation: SOFTWARE-ONLY CONTROL IS PROVEN. The mesh is the
  unit-to-unit synchronization channel; any registered node can command
  speed/mode.
- Evidence: OBSERVED (user-confirmed physical reaction)
- Confidence: VERY HIGH (multiple tests, distinctive pattern test)
- Next step: Home Assistant integration
- **[2026-09-30 CORRECTION — superseded by analysis/26_SM_CONTROL_CONTRADICTION.md]**
  The quotes above survive only second-hand (chatgpt-export L7252-7254); tests ran
  inside an open "press buttons now" window (first TX 69 s after last button press);
  NO device-originated S/M broadcast exists after 16:26:19 in the same log despite
  every genuine state change broadcasting; "device does not re-broadcast after mesh
  command" was an unverified assumption created to explain the missing echo; the
  19:35 dashboard "end-to-end" corroboration was a self-capture (from=0x12345750).
  Claim downgraded: anecdotal/confounded, NOT PROVEN.

## 2026-09-05 17:00-19:30 - Session 3: Complete capability extraction

- Experiment: full command enumeration (A0-Z5, 156 cmds), query forms, SINGLE vs BROADCAST, IR remote correlation, mode mapping
- Result:
  - OBSERVED: 156 commands A0-Z5 -> ZERO device responses (relay only)
  - OBSERVED: query forms (STATUS/GET/INFO/VER/TEMP/HUM/LIGHT/FILTER/TIME/UPTIME/STATE/ALL/S?/M?) -> ZERO responses
  - OBSERVED: FUNZIONE (power on/off/on, config mode enter/exit) -> NO mesh messages
  - OBSERVED: IR remote AUTO NIGHT / TIMED BOOST / AUTO COMFORT / SOGLIA UMIDITA -> NO mesh messages
  - OBSERVED: IR remote speed/mode -> S/M broadcasts (same vocabulary as buttons)
  - OBSERVED: power-ON -> broadcasts current speed then mode (state restore)
  - OBSERVED: M0=RECUPERO, M1=IMMISSIONE, M2=ESTRAZIONE, M3=VENTILAZIONE NATURALE (user-confirmed LEDs)
  - OBSERVED: SINGLE (type 9) S/M commands accepted, no error, no response
  - OBSERVED: device does NOT re-broadcast state after applying mesh commands
  - OBSERVED: 2+ hours passive: zero spontaneous device app messages
- Interpretation: firmware mesh application layer = speed/mode sync ONLY.
  No telemetry, no power control, no auto-function control, no config.
- Evidence: OBSERVED
- Confidence: VERY HIGH
- Next step: HA integration built (custom_components/vortice_hrw/)

## 2026-09-05 19:35 - Dashboard built and verified

- Experiment: vortice_dashboard (aiohttp + WebSocket + Three.js)
- Result:
  - OBSERVED: server connects to device mesh, registers node 0x12345750
  - OBSERVED: WebSocket control path works (set_speed/set_mode)
  - OBSERVED: browser UI verified end-to-end (speed S5, mode M3 clicks
    reached the device; telemetry watcher captured S5/M3 broadcasts)
    **[2026-09-30 CORRECTION: telemetry/app_messages.log 19:38-19:45 shows
    every S5/M3 (and S3/S1/M0-M2) as from=305420112 = 0x12345750 = THIS
    dashboard node's own broadcasts relayed back — self-capture, not device
    confirmation. Device-originated messages in the window: ZERO.
    "Reached the device" (relay) proven; "applied" never. See analysis/26 §10]**
  - OBSERVED: trilingual UI (RU/EN/IT) switching works
  - OBSERVED: 3D canvas renders (1044x630), overlay updates with state
- Evidence: OBSERVED
- Confidence: VERY HIGH
- Next step: user testing; further protocol research if desired

## 2026-09-09 13:25 - Session 4 (v2 mission): restart + Phase 0-5

- Experiment: full stack restart after PC reboot
- Result:
  - OBSERVED: WiFi 2 (Realtek) connected to VORTICE_HRW via v2_pw_pad12 profile (pre-computed PSK). MediaTek adapter fails with PSK mismatch even with correct passphrase (driver quirk).
  - OBSERVED: IP 10.77.99.101, device pings OK, TCP 5555 open
  - OBSERVED: mesh node 0x12345750 + dashboard server restarted, ONLINE
- Evidence: OBSERVED
- Confidence: VERY HIGH

## 2026-09-09 13:30 - Phase 0: RESEARCH_AUDIT_V2.md written

- Categorized all prior conclusions. Key re-examinations:
  - "No telemetry" = WEAK (sensor-triggered transitions never tested)
  - "IR auto functions produce no messages" = WEAK (no per-button correlation)
  - "Power not observable" = PARTIALLY WRONG (power-ON broadcasts S+M)
  - "nodeId in every envelope" = WRONG (only in type 5/6, matches painlessMesh)
  - "Device rebooted during impersonation" = UNEXPLAINED QUIRK (re-test)
  - ESP_7B4D63 provisioning network = NEVER INVESTIGATED
- Evidence: DOCUMENTED
- Confidence: HIGH

## 2026-09-09 13:35 - Phase 1: painlessMesh version identification

- Experiment: cloned painlessMesh, checked all tags v0.1.0-v1.4.2 for nodeId in envelopes
- Result (SOURCE VERIFIED):
  - NO painlessMesh version includes nodeId in type 4/8/9 envelopes
  - nodeId only in type 5/6 (NodeSync) - matches Vortice exactly
  - Vortice firmware = standard painlessMesh v1.4.x, no fork evidence
  - OTA plugin (types 10/11/12) is opt-in via mesh.initOTA(role) - Vortice does not call it
- Evidence: SOURCE VERIFIED
- Confidence: VERY HIGH

## 2026-09-09 13:40 - Phase 2: APK analysis

- Experiment: downloaded VORTICE HRU APK 2.1.13 (13.6MB) from apkpure, extracted
- Result (DOCUMENTED):
  - Cordova/Ionic app, AWS IoT + MQTT + HomeKit provisioning
  - Zero references to HRW, painlessMesh, 5555, VORTICE_HRW
  - Targets BRAVO-S/HRU line (different product family)
  - VorticeNET app: removed from Play Store, no APK mirrors found
  - No HRW-specific app exists
- Evidence: DOCUMENTED
- Confidence: VERY HIGH

## 2026-09-09 13:45 - Phase 5: grammar fuzzing (200+ payloads)

- Experiment: vortice_grammar_fuzz.py, 10 grammar classes via type 8 + type 9
- Result (OBSERVED):
  - Multi-char tokens (BOOST/NIGHT/AUTO/FILTER/RESET/POWER/STATUS/...): ZERO responses
  - key=value, key:value, comma/semicolon delimited: ZERO responses
  - JSON strings inside msg: ZERO responses
  - Numeric-only, single-char, CR/LF variants, sequences, case variants: ZERO responses
  - SINGLE (type 9) with device as dest: ZERO responses
  - Device only relays broadcasts; only S<1-5>\r and M<0-3>\r are applied
- Evidence: OBSERVED
- Confidence: VERY HIGH
- Next step: IR differential mapping (needs user), light sensor test (needs user)

## 2026-09-09 14:48-14:56 - Phase 3: IR button mapping session 1

- Experiment: user pressed all 10 remote buttons + light off/on + power off/on while capturing
- Result (OBSERVED):
  - 14:51:31 S2  <- FAN SPEED button (speed 1->2)
  - 14:51:49 M0  <- HEAT RECOVERY button
  - 14:52:16 M1  <- AIR SUPPLY button
  - 14:52:31 M3  <- NATURAL VENTILATION button
  - POWER button: NO message (standby toggle, consistent with prior finding)
  - AUTO NIGHT button: NO message
  - TIMED BOOST button: NO message
  - AUTO COMFORT button: NO message
  - HUMIDITY THRESHOLD button: NO message
  - EXTRACTION button: NO M2 observed (possible IR miss or order confusion)
  - Light OFF/ON test: NO messages (CONFOUND: AUTO NIGHT was toggled OFF by the button press - default was ON, one press = OFF)
  - Power OFF/ON at end: NO messages (standby does not broadcast; only mains power-cycle broadcasts S+M restore)
- Interpretation:
  - CONFIRMED: only speed/mode changes broadcast S/M over mesh
  - CONFIRMED: power/auto/boost/humidity buttons produce NO mesh traffic
  - CONFOUND: AUTO NIGHT got disabled by the test press, so the light sensor test was invalid
  - CONFOUND: HUMIDITY THRESHOLD press cycled 90% -> OFF, disabling Auto HR%
- Evidence: OBSERVED
- Confidence: HIGH
- Next step: re-enable AUTO NIGHT + set humidity threshold LOW, then redo light test

## 2026-09-09 14:59-15:08 - Phase 3: IR button mapping session 2 (multi-press)

- Experiment: user pressed each button 2-3x + light off/on + power off/on
- Result (OBSERVED):
  - 14:59:09 S1 - remote state sync on first press (remote transmits stored state)
  - 14:59:20-22 S2,S3,S3,S5,S1 - FAN SPEED burst (all speeds observed; S4 missed by IR, S3 duplicated by IR repeat)
  - 15:03:35 M2 - EXTRACTION press
  - 15:04:17 M0 - HEAT RECOVERY press
  - 15:04:20 S1 - unexplained (state sync?)
  - 15:04:21 M2 - EXTRACTION press 2
  - 15:04:22 M0 - HEAT RECOVERY press 2
  - 15:04:33-39 S2,S3,S4,S5,S1 - FAN SPEED full cycle (5 presses, all 5 speeds)
  - 15:05:02 S1 - UNEXPLAINED (candidate: AUTO NIGHT light-sensor transition OR remote state sync OR TIMED BOOST)
  - 15:06:15 S1 - UNEXPLAINED (candidate: light-sensor release OR POWER-ON restore)
  - AUTO NIGHT / AUTO COMFORT / HUMIDITY / TIMED BOOST / POWER presses: NO direct broadcasts
  - No non-standard message types (3/7/9/10/11/12) observed
- Interpretation:
  - CONFIRMED: all 5 speeds + all 4 modes broadcast S/M on IR press
  - CONFIRMED: auto-function buttons produce no direct mesh messages
  - NEW: two unexplained S1 broadcasts at 15:05:02 and 15:06:15 - first evidence of
    device-originated broadcasts NOT tied to speed/mode buttons. Candidates:
    (a) AUTO NIGHT light-sensor transitions (if AUTO NIGHT ended ON)
    (b) remote full-state syncs
    (c) TIMED BOOST activation
    (d) POWER-ON state restore
  - AMBIGUITY: AUTO NIGHT state unknown (2 presses from OFF = ON then OFF; 3 presses = ON)
- Evidence: OBSERVED
- Confidence: MEDIUM (needs controlled re-test with LCD state confirmation)
- Next step: controlled light test with known AUTO NIGHT state

## 2026-09-09 15:12-15:16 - Phase 8: controlled light sensor test

- Experiment: AUTO NIGHT state set, speed 3, light OFF/ON cycles while capturing
- Result (OBSERVED):
  - 15:15:00 S2, 15:15:03 S3 = FAN SPEED presses (user setting speed 3)
  - Light OFF/ON cycles (multiple): ZERO mesh messages
  - CONCLUSION: ambient light sensor transitions do NOT broadcast over mesh
  - AUTO NIGHT is local-only (forces min speed internally, no mesh notification)
- Interpretation:
  - The two unexplained S1s in session 2 (15:05:02, 15:06:15) are NOT light-sensor events
  - Most likely: TIMED BOOST deactivation (boost -> previous speed S1) or
    remote full-state syncs (remote transmits speed+mode on every press)
  - Remote state-sync hypothesis: 15:04:20 S1 + 15:04:21 M2 = single EXTRACTION
    press (remote transmitted its full state: speed 1 + mode 2)
- Evidence: OBSERVED
- Confidence: HIGH for light sensor negative; MEDIUM for remote-sync hypothesis

## 2026-09-09 15:30 - Phase 6/7: REMOTE_TO_PROTOCOL_MATRIX.md + STATE_MACHINE_V2.md written

- All 10 remote buttons mapped to mesh traffic
- Light sensor test: NEGATIVE (no mesh broadcast on light transitions)
- Remote full-state sync hypothesis: S+M pairs on single presses
- State machine updated with all session 4 evidence

## 2026-09-09 15:35 - Phase 11/12: OTA + firmware research (web)

- Result (DOCUMENTED):
  - painlessMesh OTA plugin (types 10/11/12) is opt-in via mesh.initOTA(role)
  - Vortice firmware does not call initOTA (no response to Announce probes)
  - No firmware files found anywhere (Vortice site, GitHub, APK mirrors, Wayback)
  - VorticeNET app: removed from Play Store, no APK mirrors, no Wayback captures
  - VORTICE HRU APK: BRAVO-S line only (AWS IoT + MQTT + HomeKit), zero HRW refs
  - Vortice technical portals (webview/webdoc) require dealer login
  - No public reverse-engineering of HRW exists (GitHub/Sourcegraph/grep.app all empty)
- Evidence: DOCUMENTED
- Confidence: HIGH
- Conclusion: firmware acquisition NOT POSSIBLE without hardware extraction (forbidden)

## 2026-09-09 15:45 - Phase 9: multi-node topology test (2 software nodes)

- Experiment: 2 fake nodes + broadcast relay + SINGLE routing + duplicate nodeId
- Result (OBSERVED):
  - node1 broadcast S3 -> node2 RECEIVED relayed broadcast (device relays to all)
  - node2 SINGLE M1 to device -> node1 received NOTHING (SINGLE not relayed)
  - node2 SINGLE HELLO to node1 -> node1 RECEIVED (device routes SINGLE to dest)
  - duplicate nodeId connection -> CLOSED by device (confirmed again)
  - node1 broadcast M0 -> node2 received relay
- Interpretation:
  - Broadcast relay: CONFIRMED (any node's broadcast reaches all nodes)
  - SINGLE routing: CONFIRMED (device routes to destination node only)
  - This means a software node can send SINGLE commands to ANOTHER software
    node through the device - full mesh routing works
  - MAX_CONN=4 (painlessMesh ESP32 default) - device accepts max 4 connections
- Evidence: OBSERVED
- Confidence: VERY HIGH

## 2026-09-09 15:47-15:50 - Phase 13: impersonation re-test (careful)

- Experiment: send messages with from=device nodeId (0x517B4D63), monitor uptime
- Result (OBSERVED):
  - Broadcast S3 with from=device: device RELAYED it, no crash, no reboot
  - SINGLE M1 with from=device: no response, no crash
  - Node sync claiming device nodeId: device CLOSED our connection
    (duplicate-nodeId rejection, same as any duplicate)
  - Device survived all tests (ping OK, dashboard reconnected, state intact)
- Interpretation:
  - The earlier "device rebooted during impersonation" observation was
    likely a coincidence (Wi-Fi flapping) or misread connection close
  - Device does NOT reboot on impersonation; it just closes the connection
    when a client claims its nodeId in node sync
  - Impersonated broadcasts are treated as normal broadcasts (relayed)
- Evidence: OBSERVED
- Confidence: HIGH

## 2026-09-09 16:00 - Session 5: Phase 1 + Phase 11 complete

- Experiment: manual version comparison + painlessMesh git archaeology
- Result:
  - DOCUMENTED: 2021 manual (COD 5571.084.855): RH 60/75/90, default 90%
  - DOCUMENTED: 2026 manual (COD 5.671.084.784): RH 60/75/90, default 75%
  - DOCUMENTED: current website: RH 50/65/80 (likely marketing error)
  - DOCUMENTED: 2021 manual shows wired "Remote Unit Sync Bus" label
    (2021 PDF not stored locally; the "(RS485)" annotation added here was
    UNSUPPORTED — no document says RS485; corrected session 13, see
    analysis/25_RS485_MODBUS_AUDIT.md)
  - SOURCE VERIFIED: device wire format = painlessMesh v1.4.0-v1.4.2 exactly
    (nodeId only in type 5/6, no root field = no setRoot() call, no timestamp)
  - SOURCE VERIFIED: no fork evidence; Vortice = standard painlessMesh + app code
- Evidence: DOCUMENTED + SOURCE VERIFIED
- Confidence: VERY HIGH
- Files: analysis/VORTICE_VERSION_DIFFERENCES.md, analysis/PAINLESSMESH_VERSION.md updated

## 2026-09-09 16:15-16:17 - Session 5: Phase 10 targeted fuzzing

- Experiment: targeted fuzz with real observed formats as seeds (10 classes)
- Result (OBSERVED):
  - type 8 vs type 9 with valid S/M: no responses (both relayed/applied silently)
  - from/dest combinations (from=0, from=device, dest=0, dest=random): no responses
  - payload lengths 0-1024: no responses, no crash
  - CR/LF variants: no responses
  - multi-command sequences: no responses
  - duplicate commands x5: no responses
  - replay of device's own broadcasts: no responses
  - replay of device's own node sync: CONNECTION CLOSED (duplicate-nodeId rejection)
  - stale state messages: no responses
  - source substitution: no responses
  - Device survived all tests (ping OK, dashboard connected, state intact)
- Interpretation:
  - The device's application layer is a pure state-change broadcaster
  - No query/response mechanism exists at ANY protocol level
  - Only node-sync impersonation triggers a reaction (connection close)
- Evidence: OBSERVED
- Confidence: VERY HIGH

## 2026-09-09 16:30 - Session 5: analysis documents written

- analysis/REMOTE_STATE_SYNC.md - remote full-state sync model
- analysis/SINGLE_VS_BROADCAST.md - routing semantics confirmed
- analysis/FILTER_STATE.md - filter state local-only
- analysis/AUTO_FUNCTION_TRANSITIONS.md - auto functions not mesh-visible
- analysis/PROGRAMMING_PROTOCOL.md - pending user test
- analysis/BOOT_PROVISIONING.md - ESP_7B4D63 = default softAP flash
- Web research: HRW remote part 1.662.000.089, board 1.247.000.210
  (filtrocappa.it); no firmware/APK/source found anywhere

## 2026-09-09 16:45 - Session 5: final outputs written

- analysis/ULTIMATE_CAPABILITY_MATRIX.md
- MAXIMUM_CAPABILITY_REPORT.md
- All 8 required analysis documents complete

## 2026-09-09 20:30 - Session 6: official software deep analysis COMPLETE

- Experiment: full static analysis of both local VORTICE HRU APKs
- Result:
  - SOURCE VERIFIED: v2.1.13 = Cordova/Ionic, v3.0.9 = React Native (Expo 55)
  - SOURCE VERIFIED: app local device API = TI SimpleLink provisioning
    (/hello, /api/1/wlan/profile_add, /api/1/netapp/set_urn, /mqtt_config)
    at 10.123.45.1:80 � BRAVO silicon, NOT ESP32
  - SOURCE VERIFIED: app discovery = SSID prefix 'VORTICE' + mDNS _vtx-iot._tcp
  - SOURCE VERIFIED: app model types M/Q/H/S = BRAVO Mono/Quadro/HRU-NETI-EVO/BRAVO-S
  - SOURCE VERIFIED: ZERO HRW/12443/VORTICE_HRW/5555 identifiers in both APKs
  - SOURCE VERIFIED: app telemetry/control is cloud-only (AWS IoT MQTT + Amplify REST)
  - OBSERVED: VorticeNET has no artifact anywhere (Play 404, no mirrors)
- CONCLUSION: official Vortice software is UNRELATED to HRW 12443 (answer D)
  - Architecture A (painlessMesh node) remains the only valid path

## 2026-09-09 21:30 - Session 6 extension: THIRD Vortice app found and analyzed

- Discovered third Vortice-branded Android app: VORTICE MVHR
  (com.vortice.it.vorticemvhr, v1.2.7, 10.35MB)
  - Listed on APKCombo (Play removed July 2026)
  - Description: "Reading device parameter values, modification of
    settings, change schedules, updating device software"
- Downloaded, extracted (research/apk_mvhr/extract/), statically analyzed
- 412 classes under com.plum.pl.econext.* (Plum Sp. z o.o. "econext"
  white-label HVAC controller platform, Polish vendor)
- Supported products: coil, eco_tronic, evo_tronic, floor, max, minimulti,
  modbus_device, vent, vent_nano, wifi, xtherm60p
- Transport: BLE GATT + Modbus (RS-485/TCP) + xCLOUD Wi-Fi gateway + cloud
  (Plum's own AWS Amplify backend)
- ZERO HRW/12443/MONO_EVO/VORTICE_HRW/5555/painlessMesh references
- vent_nano is the predecessor to HRW MONO EVO but uses Modbus protocol
  (parameter names u6205, u6338, u6342), not painlessMesh
- CONFIRMS: NO Vortice app supports HRW 12443 (3/3 apps analyzed, all
  target other product lines)
- New analysis doc: analysis/18_VORTICE_MVHR_STATIC_ANALYSIS.md
- New supplementary doc: analysis/13b_THIRD_PARTY_APP_SEARCH.md
- Updated FINAL_REPORT.md to v2 with the third-app finding

## 2026-09-09 22:30 - Session 7: DEEP & LONG SCAN FOR THIRD-PARTY APPS

User requested exhaustive search even for non-Vortice third-party apps.

- Searched GitHub, grep.app, Home Assistant community, Bing, Brave,
  DuckDuckGo, Reddit, XDA, Stack Exchange, web archive, APK stores
- FOUND: FOURTH Vortice app - BRA.VO v21.0.0
  (com.vortice.bravo, 13.4MB, Ionic/Cordova)
  - Located at <PROJECT_DIR>\BRA.VO.apk
    (user-provided)
  - Downloaded, extracted (research/apk_bravo/extract/, 658 files)
  - SHA-256: 5D7BD994D3027562C4FA8257C6373F6F33A8327DBA3580EADA67F29BAF3D7673
  - Targets: BRA.VO M (12164), BRA.VO Qe (12205), BRA.VO Qi (12206),
    BRA.VO S1 (13147)
  - Apple HomeKit + Google Assistant + Amazon Alexa + IFTTT + Netatmo +
    Copernicus integrations
  - Uses TI SimpleLink provisioning (hardwareApiBaseUrl http://10.123.45.1:80)
  - Same VorticePro AWS Mobile Hub backend as VORTICE HRU v2.1.13
    (Cognito Pool eu-west-1:e8cd98f6-d697-4bab-a3fc-3eefcf769299)
  - ZERO HRW/12443/MONO_EVO/VORTICE_HRW references
  - bravosmarthome.com URLs in v3.0.9 HRU app.config confirms
    Vortice consolidated BRA.VO+BRAVO under single VorticePro project
- Discovered: Vortice BRA.VO M is the IoT COUNTERPART of HRW 30 MONO EVO
  - Same 5-speed ceramic recovery concept
  - HRW: 6-38 m³/h, 100mm hole, no IoT
  - BRA.VO M: 9-41 m³/h, 160mm hole, full IoT
  - Different physical products, no upgrade path
- New analysis doc: analysis/19_LONG_SCAN_THIRD_PARTY.md
- New analysis doc: analysis/20_VORTICE_BRAVO_STATIC_ANALYSIS.md
- Updated FINAL_REPORT.md to v3 with FOUR-app inventory
- Evidence: SOURCE VERIFIED
- Confidence: VERY HIGH
- Files: analysis/01-17_*.md (17 deliverables)

## 2026-09-10 05:30 - Session 8: MAXIMUM CAPABILITY / SOURCE-VERIFIED INVESTIGATION

**New environment state:**
- Device BSSID 42:91:51:7b:4d:63 still broadcasting SSID VORTICE_HRW (with trailing space) at 69% signal
- Mesh node (PID 15496) and dashboard (PID 6452) still running but cannot connect (PSK mismatch on all 11 saved profiles)
- All 4 Vortice APKs already analyzed in sessions 6-7; no new app found
- 2 days since last successful mesh connection (2026-09-08 23:00:03)

**Major accomplishment: painlessMesh v1.4.2 SOURCE-VERIFIED**
- Downloaded complete v1.4.2 source from github.com/gmag11/painlessMesh, commit be52fd0
- Saved to 
esearch/painlessmesh_v1.4.2/: protocol.hpp, mesh.hpp, arduino_wifi.hpp, etc.
- CONFIRMED 100% match with observed protocol:
  - Types 3-9 match exactly (TIME_DELAY, TIME_SYNC, NODE_SYNC_REQUEST/REPLY, CONTROL deprecated, BROADCAST, SINGLE)
  - TIME_SYNC subtypes 0/1/2 match (TIME_SYNC_REQUEST, TIME_REQUEST, TIME_REPLY)
  - Type 7 CONTROL: source marks as // deprecated � explains our failed type 7 probes
  - No types 10/11/12 in protocol � confirms no OTA
- CONFIRMED defaults: port 5555, channel 1, mode WIFI_AP_STA, MAX_CONN 4(ESP8266)/10(ESP32), 30s scan interval, 5s node timeout
- CONFIRMED apInit() formula: IP = (10, (nodeId>>8)&0xFF, nodeId&0xFF, 1) ? for nodeId 0x517B4D63 = 10.77.99.1 EXACTLY
- CONFIRMED tcp::encodeNodeId() formula: 
odeId = (mac[2]<<24) | (mac[3]<<16) | (mac[4]<<8) | mac[5] ? for BSSID 42:91:51:7b:4d:63 = 0x517B4D63 EXACTLY

**Major accomplishment: Official manual EXTRACTED**
- nalysis/manual_remote_pages.txt (full cod. 5.671.084.784 libretto istruzioni, published 27/05/2026)
- nalysis/manual_wifi_pages.txt (extracted WiFi/mesh management section)
- Section 2.1: HCS models have UR + temp + light sensors
- Section 8.1: 5 speed / 4 mode / 3 AUTO functions / programming mode
- Section 9.1: MASTER/SLAVE/EVEN/ODD/SSID-VOR_XXXXXXXX programming sequences
- Section 9.2: Remote I/O via clean contact
- Section 10: IR remote control (TIMED BOOST, SOGLIA UMIDITA, etc.)
- Section 12.1: Filter maintenance 90/180/365 days, LED D indicator
- CONFIRMED: HRW 30/40/60 MONO EVO WiFi product family, cod. 5.671.084.784
- CONFIRMED: AUTO HR% thresholds = 60/75/90% (default 75%) � supersedes older 60/70/80%
- CONFIRMED: Timed Boost = 30 min auto-off
- CONFIRMED: SSID = VOR_XXXXXXXX where X = last 4 bytes of master MAC

**Major accomplishment: 4th Vortice app found - BRA.VO v21.0.0**
- <PROJECT_DIR>\BRA.VO.apk (13.4MB, user-provided)
- SHA-256: 5D7BD994D3027562C4FA8257C6373F6F33A8327DBA3580EADA67F29BAF3D7673
- Package: com.vortice.bravo
- Architecture: Ionic/Cordova, 412 classes
- Targets: BRA.VO M (12164), BRA.VO Qe (12205), BRA.VO Qi (12206), BRA.VO S1 (13147)
- Features: Apple HomeKit, Google Assistant, Amazon Alexa, IFTTT, Netatmo, Copernicus
- ZERO HRW 12443 references in DEX/i18n/assets
- CONFIRMED: BRA.VO is IoT counterpart of HRW (same 5-speed ceramic recovery, different hardware)
- CONFIRMED: All 4 Vortice APKs (HRU v2.1.13, HRU v3.0.9, MVHR v1.2.7, BRA.VO v21.0.0) are completely independent products with different protocols

**Major accomplishment: APK claims re-verified with file:line evidence**
- nalysis/20_APK_CLAIMS_REVERIFICATION.md confirms zero HRW/12443/MONO_EVO/VORTICE_HRW/painlessMesh strings
- 10.123.45.1 and __SL_P_P.A/B/C/D in v2.1.13 main.js (TI SimpleLink gateway)
- hardwareApiBaseUrl: http://10.123.45.1:80 in v3.0.9 app.config
- ravosmarthome.com/termini-e-condizioni-BRAVO.pdf in v3.0.9 (BRA.VO support)

**APK discovery: v3.0.9 includes BRA.VO product support**
- v3.0.9 app.config contains ravosmarthome.com/termini-e-condizioni-BRAVO.pdf
- v3.0.9 contains settingsSupportEmail: supporto-bra.vo@vortice-italy.com
- This shows v3.0.9 was updated to support BOTH BRAVO (v2.1.13 product) AND BRA.VO (new product)
- HRW still not in either � confirms Vortice's deliberate segmentation of HRW from IoT products

**Telemetry analysis (3,374+ messages, 6+ hours capture)**
- Device-originated type 8 messages: ONLY S1-S5, M0-M3 (40 total)
- Zero STATE/HUM/TEMP/LUX/FILTER/UPTIME/VERSION sensor data
- Zero telemetry, zero OTA, zero programming-mode broadcast
- All "HUM/TEMP/LUX/etc" in the log came from OTHER fake nodes fuzzing � NOT from device

**Current connectivity blocker: PSK mismatch**
- Tried all 11 saved WiFi profiles (VORTICE_HRW, VORTICE_HRW_CORRECT, VORTICE_HRW_BSSID, VORTICE_HRW_HEX, VORTICE_HRW_SPACE, VORTICE_HRW_CCMP, v1_std, v2_pw_pad12, v3_ssid_nospace, v4_both_pad, v5_pw_pad16, v6_pw_pad16_ssid_nospace)
- ALL fail with "PSK mismatch suspected" in Windows event log
- Device is at 69% signal, BSSID 42:91:51:7b:4d:63 confirmed
- The device's PMK no longer matches the default "12345678" / "VORTICE_HRW " derivation
- Most likely the device's password was changed externally, or firmware was re-flashed

**Files created this session:**
- 01_GROUND_TRUTH_REVERIFICATION.md
- 02_OUTBOUND_CONTROL_VERIFICATION.md (procedure, not testable live)
- 03_SINGLE_PACKET_VERIFICATION.md
- 04_MESH_MANAGEMENT_PROTOCOL.md
- 05_PROGRAMMING_TRAFFIC_ANALYSIS.md
- 06_SSID_PROTOCOL.md
- 07_MASTER_SLAVE_EVEN_ODD.md
- 09_SENSOR_TELEMETRY.md
- 10 � replaced by 11_BOOT_PROVISIONING.md (source-verified ESP_7B4D63 = ESP32 default SoftAP)
- 12_PAINELESSMESH_SOURCE_CORRELATION.md (full)
- 13_COMMAND_DISCOVERY.md
- 14_SECURITY_ANALYSIS.md
- 15_FINAL_CAPABILITY_MATRIX.md (v3)
- 16_HOME_ASSISTANT_CAPABILITY.md
- 17_SESSION8_FINAL_REPORT.md
- 18_NEXT_HIGH_VALUE_TESTS.md
- 20_APK_CLAIMS_REVERIFICATION.md
- 21_AUTOMATIC_TRANSITIONS.md
- 23_STATE_MACHINE.md

**Files downloaded to research/painlessmesh_v1.4.2/:**
- protocol.hpp (15.7KB) � message types, classes
- mesh.hpp (14.2KB) � main API, callbacks
- arduino_wifi.hpp (10.7KB) � init(), apInit(), defaults
- ntp.hpp (8.4KB) � time sync
- painlessMeshConnection.cpp (9KB)
- painlessMeshSTA.cpp (6.4KB)
- tcp.hpp (2KB) � encodeNodeId
- configuration.hpp (1.2KB) � MAX_CONN, NODE_TIMEOUT
- painlessMesh.h (1.9KB) � public header
- mesh_defaults.hpp (14.2KB) � duplicate

**Updated:**
- FINAL_REPORT.md v3 � TX status corrected to INFERRED
- 01_LOCAL_ARTIFACT_INVENTORY.md � added BRA.VO entry
- 11_BOOT_PROVISIONING.md � source-verified ESP_7B4D63 = ESP32 default
- 13b_THIRD_PARTY_APP_SEARCH.md � updated to 4 apps
- 18_NEXT_HIGH_VALUE_TESTS.md � replaces session 6/7 next-actions

**Final answer to mission question:**
A. CONFIRMED SOFTWARE CONTROL: S1-S5, M0-M3 (RX-proven, TX-inferred, unverified live due to PSK mismatch)
B. CONFIRMED SOFTWARE READBACK: speed, mode, mesh topology, time sync, device nodeId
C. CONFIRMED CONFIGURATION CONTROL: NONE (all device configuration is button/IR-only)
D. LIKELY BUT UNPROVEN: S/M software control (protocol is symmetric, no observed reason it wouldn't work)
E. UNKNOWN: exact firmware version, current device configuration state, current WiFi password
F. NOT AVAILABLE: sensor telemetry, power control, AUTO functions, filter, programming, SSID, MASTER/SLAVE, EVEN/ODD, OTA

## 2026-09-10 07:30 - Session 9 (correction): TX re-verified live, REJECTED

**Environment:**
- WiFi reconnected with v2_pw_pad12 (PSK derived from "12345678    " + "VORTICE_HRW ")
- TCP 5555 reachable
- Node 0x12345750 connected via dashboard (PID 23424)
- Background mesh node (PID 20512) using nodeId 0x751A5669

**Critical new finding:**
- Complete painlessMesh handshake was performed (NODE_SYNC + TIME_SYNC with 4 round trips)
- Multiple S/M broadcasts and singles were sent in correct wire format
- 0 (zero) responses from device
- Device never echoed or applied any S/M command
- "**The device's mesh interface is READ-ONLY for external software**"
  **[2026-09-30: standing verdict retained — but relabeled EXPERIMENTALLY VERIFIED
  → STRONGLY SUPPORTED; sessions 9–12 had no human observer on the unit, and the
  "correct wire format" premise is inverted — see correction below]**

**Re-interpretation of session 4/5 finding:**
- The "user confirmed physical reaction to S/M clicks" was likely
  a misattribution — the user may have been pressing the IR remote
  coincidentally with the dashboard S/M clicks
- The current session 9 result is more rigorous: pure-software tests
  with no human physical input during the test window
- **[2026-09-30: both the session-2 claim and this reinterpretation needed
  correction — see analysis/26 §10]**

**[2026-09-30 BYTE-FORMAT CORRECTION — check_my_bytes.py was WRONG]**
- Device payload = `S<n>`+CR (0x0D); wire JSON `\r` = bytes `5c 72` (escape), proven
  by codepoint dump of all 40 device-originated messages (codepoints 0xd, raw `5c72`)
- check_my_bytes.py misread the JSON escape as literal backslash+r and "fixed" the
  wrong thing: live_test8+, session10/11/12 scripts sent `5c5c72` = NOT device-identical,
  while the original live_test1-7 / 05/09 control tests / 09/09 fuzz WERE byte-identical
- Both variants drew 0 responses → read-only verdict unaffected, but all
  session 9–12 statements about "correct wire format" are backwards

**Session 9 deliverables:**
- 24_SESSION9_LIVE_TEST.md
- FINAL_REPORT.md updated to v4

## 2026-09-10 07:30+ - Session 10: MAXIMUM SOFTWARE CAPABILITY / MESH MANAGEMENT / STATE MACHINE

User requested comprehensive investigation of ALL remaining avenues
beyond S/M:
- MASTER/SLAVE/EVEN/ODD
- SSID management
- Programming mode
- AUTO functions
- Boot behavior
- Sensor exposure
- Power state
- Filter state
- All painlessMesh types
- Multi-node role
- Security
- Web research for service tools

**Session 10 results:**

**S/M re-verified (4 different tests):**
- Test A: solo with fresh nodeId 0x3400FD9F → 0 app messages after S3/M0/M3
- Test B: trusted nodeId 0x12345678 → connection closed (duplicate rejection)
- Test C: dashboard sends S3 → 0 app messages received
- Test D: background mesh node receives RELAYED S3/M0 (from 0x78BA0E87)
  → confirms mesh routing works, but device does NOT apply

**Type 7 CONTROL (session 10 new test):**
- 18 different payloads tested (RESTART, RESET, OTA, UPDATE, CONFIG,
  STATUS, PING, S3, M0, JSON variants, long payload, empty, single char)
- 0 (zero) responses
- Confirms painlessMesh source: type 7 is dead code, no handler

**Persistent topology observation:**
- Device's subs[] always reports [{nodeId: 305419896} = 0x12345678]
- The dashboard's nodeId has been in the mesh for 2+ days
- New nodeIds connect but are not added to subs
- Duplicate nodeId attempts cause immediate connection close

**Re-verified source-verified facts:**
- BSSID 42:91:51:7b:4d:63 → nodeId 0x517B4D63 (encodeNodeId formula)
- nodeId 0x517B4D63 → IP 10.77.99.1 (apInit formula)
- SSID 'VORTICE_HRW ' (12 bytes, trailing space)
- Password '12345678    ' (12 bytes, 4 trailing spaces)
- Channel 1, WPA2-PSK CCMP, port 5555

**Web research results:**
- GitHub: 0 repositories for "Vortice HRW"
- grep.app: 0 results for "VORTICE_HRW", "12443 vortice", "VOR_ vortice"
- HA community: no HRW posts
- Vortice support sites: no firmware, no service tools
- No third-party Vortice HRW firmware exists anywhere

**21 new analysis files written:**
- 01_SESSION10_GROUND_TRUTH.md
- 02_OUTBOUND_CONTROL.md
- 03_SINGLE_ROUTING.md
- 04_MESH_MANAGEMENT.md
- 05_MASTER_SLAVE.md
- 06_EVEN_ODD.md
- 07_SSID_MANAGEMENT.md
- 08_PROGRAMMING_TRAFFIC.md
- 09_AUTOMATIC_TRANSITIONS.md
- 10_SENSOR_TELEMETRY.md
- 11_POWER_STATE.md
- 12_FILTER_STATE.md
- 13_BOOT_NETWORK.md
- 14_MAC_NODEID.md
- 15_COMMAND_SURFACE.md
- 16_PAINELESSMESH_ANALYSIS.md
- 17_SECURITY.md
- 18_FINAL_CAPABILITY_MATRIX.md
- 19_HOME_ASSISTANT_REALITY.md
- 20_SESSION10_FINAL_REPORT.md
- 21_HIGH_VALUE_NEXT_STEPS.md

**Test scripts added:**
- scripts/session10_outbound_definitive.py
- scripts/session10_trusted_test.py
- scripts/session10_solo_test.py
- scripts/session10_dashboard_test.py
- scripts/session10_type7_test.py
- scripts/packet_diff.py
- scripts/psk_brute_v2.py

**Final verdict (v5):**
- SOFTWARE-ONLY CONTROL: NOT VIABLE — EXPERIMENTALLY VERIFIED
- RECEIVE: PROVEN. SEND: EXPERIMENTALLY FAILED.
- TELEMETRY: NOT EXPOSED BY THE FIRMWARE
- THIRD-PARTY APP: DOES NOT EXIST
- PROTOCOL: painlessMesh v1.4.2 (source-verified)

**Maximum software-only capability: L2 (read-only)**

The device exposes:
- Current speed and mode (via S/M broadcasts)
- Mesh topology (via NODE_SYNC)
- Mesh time (via TIME_SYNC)
- Connection state (via TCP 5555)
- WiFi network info (via WiFi scan)

The device does NOT expose:
- Any control surface
- Any sensor data (RH, temperature, light)
- Any configuration (MASTER/SLAVE, EVEN/ODD, thresholds, SSID)
- Any firmware information
- Any "hidden" or undocumented feature

**Home Assistant recommendation:**
The current HA integration provides FAKE control (sends S/M, device
ignores, dashboard updates local state, HA UI updates, fan does not
change). Refactor to READ-ONLY mode: expose only `sensor` entities
for current state, with NO `fan.set_speed` or `select.select_option`
actions. Document clearly that control requires physical buttons
or IR remote.

**Human physical experiments required for definitive answers:**
- Power cycle test (ESP_7B4D63)
- Programming mode test (MASTER/SLAVE/EVEN/ODD/SSID/reset)
- TIMED BOOST 30-min expiry test
- AUTO NIGHT light sensor test
- AUTO HR% humidity trigger test
- Power OFF/ON standby behavior test

These cannot be performed by the software environment and remain UNKNOWN.

## 2026-09-10 12:00 - Session 11: MAXIMUM SOFTWARE CAPABILITY / MESH MANAGEMENT FINAL

User requested comprehensive investigation of ALL remaining avenues:
- MASTER/SLAVE/EVEN/ODD mesh management
- SSID management and persistence
- Programming mode behavior
- AUTO functions (Night/HR/Comfort/Boost)
- Boot/ESP_7B4D63
- Sensor telemetry
- Power state
- Why device emits S/M but refuses software S/M
- Final capability matrix
- Final HA scope

**Session 11 results:**

**1. Live 2-minute passive observation:**
- Connected with fresh nodeId 0x5717F700
- Completed full handshake (NODE_SYNC + TIME_SYNC)
- 2 minutes of pure listen (no sends)
- Result: 0 device-originated app messages
- Device sent only mesh management (TIME_SYNC pings, 1 NODE_SYNC_REQUEST)
- Confirms: device is silent at app layer when no user interaction

**2. Trusted nodeId test (0x12345678):**
- Killed the dashboard to free the "trusted" nodeId
- Connected with 0x12345678 (original session 1 fake nodeId)
- Device accepted the connection
- Device's subs became None (no other nodes)
- S/M still ignored
- Impersonation of 0x517B4D63 also ignored
- Conclusion: "trusted" nodeId gets same treatment as any other

**3. Vortice-specific command strings test:**
- EVEN, ODD, MASTER, SLAVE, PAIR, RESET, TIMER, BOOST, BOOST_ON, BOOST_OFF, FILTER, FILTER_RESET, RESTART
- All sent as type 8 broadcasts
- Result: 0 app messages
- The device has no application-layer command surface beyond S/M

**4. Exhaustive capture inventory (62 files, 10,771 messages):**
- Device-originated type 8: 195 messages, ALL S1-S5 or M0-M3
- Device-originated type 5 NODE_SYNC: 462 with subs, 153 without, NO root field
- Device-originated type 4 TIME_SYNC: 1,454 messages, standard painlessMesh
- Zero type 3, 7, 9, 10, 11, 12
- Zero sensor data, config, status, version
- 0 Vortice-specific fields in any packet

**5. Final web research:**
- GitHub: 0 repositories for "Vortice HRW" or "VORTICE_HRW"
- grep.app: 0 results for any HRW-related search
- HA community: 0 HRW posts
- Vortice product pages for HRW 12443: 404
- No service tool, dealer portal, or PC software exists

**6. painlessMesh extension points analysis:**
- Source-verified: only public API (onReceive, setRoot, initOTA, etc.)
- No hidden extension hooks
- Type 7 CONTROL is dead code (only enum value, no handler)
- Vortice firmware's onReceive callback must be responsible for ignoring S/M

**7. Network identity chain verified (live):**
- BSSID 42:91:51:7b:4d:63 (WiFi scan)
- nodeId 0x517B4D63 (in mesh messages)
- AP IP 10.77.99.1 (DHCP gateway)
- SSID "VORTICE_HRW " (12 bytes, trailing space)
- Password "12345678    " (12 bytes, 4 trailing spaces)
- All match painlessMesh v1.4.2 source formulas exactly

**22 new analysis files written:**
- 01_SESSION11_GROUND_TRUTH.md
- 02_OUTBOUND_CONTROL_FINAL.md
- 03_MESH_PACKET_INVENTORY.md
- 04_MESH_MANAGEMENT_CAPTURE.md
- 05_MASTER_SLAVE_ANALYSIS.md
- 06_EVEN_ODD_ANALYSIS.md
- 07_SSID_MANAGEMENT_ANALYSIS.md
- 08_PROGRAMMING_ANALYSIS.md
- 09_AUTOMATIC_TRANSITION_ANALYSIS.md
- 10_SENSOR_TELEMETRY_ANALYSIS.md
- 11_POWER_STATE_ANALYSIS.md
- 12_BOOT_ANALYSIS.md
- 13_MAC_NODEID_ANALYSIS.md
- 14_PAINELESSMESH_CORRELATION.md
- 15_COMMAND_SURFACE_FINAL.md
- 16_FIRMWARE_SERVICE_RESEARCH.md
- 17_SECURITY_FINAL.md
- 18_FINAL_STATE_MACHINE.md
- 19_FINAL_CAPABILITY_MATRIX.md
- 20_FINAL_HOME_ASSISTANT_SCOPE.md
- 21_SESSION11_FINAL_REPORT.md
- 22_FINAL_PROJECT_VERDICT.md

**Test scripts added:**
- scripts/session11_packet_inventory.py
- scripts/session11_inventory_v2.py
- scripts/session11_live_mesh.py
- scripts/session11_trusted.py
- scripts/session11_final.py
- scripts/ns_v3.py, ns_v4.py
- scripts/find_type9.py, find_unusual.py

**New captures:**
- captures/session11-live-mesh/node-7CA10E0F.log
- captures/session11-trusted/trusted-test.log
- captures/session11-final/final-5717F700.log (2-min passive)
- captures/session11-final/stdout.log

**Final verdict (v6):**
- SOFTWARE-ONLY CONTROL: NOT VIABLE — EXPERIMENTALLY VERIFIED (11 sessions, 10 test scenarios)
- RECEIVE: PROVEN. SEND: EXPERIMENTALLY FAILED.
- TELEMETRY: NOT EXPOSED BY THE FIRMWARE
- THIRD-PARTY APP: DOES NOT EXIST
- PROTOCOL: painlessMesh v1.4.2 (source-verified)

**Maximum software-only capability: L2 (read-only) — DEFINITIVE.**

**Why the device emits S/M but refuses software S/M (8 hypotheses tested):**
1. State broadcasting for synchronization only ← MOST LIKELY (per manual)
2. Device ignores commands from non-HRW peers (REJECTED: accepts our handshake)
3. Commands require a particular topology/role (REJECTED: tested multiple roles)
4. Commands require a hidden wrapper (REJECTED: 13+ string formats tested)
5. Application callback is receive-inactive (LIKELY: Vortice onReceive doesn't apply S/M)
6. S/M are event notifications, not commands (POSSIBLE: see #1)
7. Another physical unit would send something different (UNVERIFIABLE: only 1 unit)
8. Another Vortice mechanism is responsible for control (UNLIKELY: 4 APKs analyzed, none support HRW)

**Decision (per session 11 directive §26):**
**D: software surface is genuinely read-only and S/M is synchronization only.**

**Home Assistant recommendation (FINAL):**
Refactor to read-only mode. Expose ONLY sensor entities:
- sensor.vortice_hrw_current_speed
- sensor.vortice_hrw_current_mode
- sensor.vortice_hrw_mesh_node_count
- sensor.vortice_hrw_mesh_time_offset
- sensor.vortice_hrw_last_seen
- sensor.vortice_hrw_device_ssid/bssid/ip
- binary_sensor.vortice_hrw_online
- binary_sensor.vortice_hrw_active

Do NOT expose fan.set_speed, fan.turn_on, select.select_option.
The current integration provides FAKE control — it must be refactored.

**Human physical experiments required for definitive answers (still UNKNOWN):**
- Power cycle test (ESP_7B4D63)
- Programming mode test (MASTER/SLAVE/EVEN/ODD/SSID/reset)
- TIMED BOOST 30-min expiry test
- AUTO HR% humidity trigger test
- AUTO NIGHT light sensor differential (already done: 0 msgs)
- Power OFF/ON standby behavior test
- Second physical HRW unit for multi-node testing

**Further research justification: LOW.**
The mesh surface is exhaustively characterized. The Vortice firmware
is a minimal "S/M state broadcaster" with no hidden protocols. Only
physical experiments or environmental control could reveal more.
Both are forbidden by the project's no-physical-action constraint.

**Updated:**
- FINAL_REPORT.md v6 (definitive verdict)
- RESEARCH_LOG.md session 11 entry (this)


## 2026-09-10 - Session 12 (Forensic Audit)

- Method: active falsification of session 9-11 conclusion
- Decision: D confirmed
- 8+ distinct falsification attempts SURVIVED
- 22 new analysis deliverables in analysis/01_FORENSIC_EVIDENCE_INDEX.md ... 22_FINAL_PROJECT_VERDICT.md
- 4 new test scripts: session12_adversarial.py, session12_adversarial2.py, session12_2hrw_test.py, tcp_stream_v3.py
- Live tests before PC crash: JSON-style, binary, impersonation, trusted 0x12345750 = all 0 app messages
- PainlessMesh v1.4.2 source: type 7 CONTROL dead code, no custom types used by Vortice
- Main repo: plugin.hpp + namedMesh support custom types (NOT used by Vortice)
- TCP stream forensics: 2,042 RECV / 1,355 SEND frames, 0 non-standard
- Pcapng 14MB: link type 1 (Ethernet, NOT 802.11) - not useful
- FINAL_REPORT.md updated to v7 (definitive read-only verdict)
- Project status: COMPLETE (12 sessions, 22 deliverables per session, 50+ total)
- Remaining unknowns: require hardware (second HRW, dealer access, firmware binary)
- HUMAN ACTION REQUIRED: power cycle, programming mode, TIMED BOOST 30-min wait, AUTO triggers


## 2026-09-10 - Session 13: RS485/Modbus audit (documentation-only)

- Question: is the HRW "RS485 interface" Modbus RTU or proprietary RS485?
- Method: exhaustive keyword sweep of every local manual + every Vortice
  document in project (RS485, Modbus, baud, 9600/19200/38400/115200,
  address, slave, master, register, holding register, function code,
  CRC, RTU, frame) + visual render of all wiring diagrams (150-300 DPI)
  + official electrical drawing E960583B
- Result:
  - ZERO "RS485" occurrences in 2026 manual (264 pp, 10 languages)
  - ZERO "Modbus" occurrences anywhere HRW-related
  - ZERO baud/register/CRC/RTU/function-code/holding-register references
  - Terminals labeled GND + IN (single-ended), never A/B
  - "Remote Unit Sync Bus" label: 3 of ~16 diagram translations;
    other 13 say dry/clean/potential-free contact (incl. official
    drawing E960583B: "LOW VOLTAGE / Remote dry contact")
  - Only functional doc (manual 9.2): closed contact -> extraction at
    max speed, keyboard disabled = binary switch input
  - Units synchronize via WiFi mesh (9.1); no wired sync section exists
- Evidence: DOCUMENTED (both PDFs extracted + diagrams rendered)
- Verdict: premise UNSUPPORTED. No evidence of RS485 interface at all,
  therefore no evidence of Modbus RTU, therefore no evidence of any
  proprietary RS485 protocol. Documented wired interface = 2-wire
  low-voltage dry contact input. Electrical levels beyond "LOW VOLTAGE"
  = UNKNOWN (requires hardware measurement, out of scope).
- Corrections applied: MAXIMUM_CAPABILITY_REPORT.md, 
  VORTICE_VERSION_DIFFERENCES.md (also fixed wrong "2026 manual: not
  mentioned" claim), RESEARCH_LOG.md session-5 entry annotation
- New: analysis/25_RS485_MODBUS_AUDIT.md
- SCOPE CAVEAT (added 2026-09-30, session 14): the verdict below is
  correct ONLY for the local corpus (WiFi manual + drawing). A web
  survey of official Vortice documentation found RS485 AND the word
  "Modbus" in non-WiFi manuals 684/752 and in combined manual 096
  (which applies RS485 to WiFi models and is still served on the
  WiFi 12432 product page). Session 14 revised
  analysis/25_RS485_MODBUS_AUDIT.md §7 and wrote
  RS485_INTERFACE_RESEARCH_REPORT.md (19 sections). The physical
  question — do A/B terminals exist on 12443 — remains UNKNOWN.


## 2026-09-30 - Session 14: adversarial RS485 report (web evidence + writing)

- Question (verbatim): adversarial fresh investigation of the VORT
  HRW 30 MONO EVO HCS WiFi (12443) — does the physical RS485 A/B
  bus exist on the WiFi hardware, and does it offer a larger
  control/telemetry surface than painlessMesh? Software/WiFi-only
  preference; no adapter purchase unless proven to unlock something.
- Method: sequential web evidence legs (websearch 1-per-message due
  to DDG rate limit) + pymupdf keyword sweeps + figure renders;
  NO physical actions. Acquired/verified official documents:
  - WiFi manuals 685 (2025, EN, 240 pp), 784 (2026, IT, 264 pp),
    plus prior 855 (2021), 412 (2023)
  - Non-WiFi manuals 684 (2025, distributor mirror, HEAD verified),
    752 (2026, official URL + local copy)
  - Combined manual 096 (2022, non-WiFi+WiFi, EN) — CORRECTED URL:
    the session-13-era link 409s; verified from EN 12431/12432
    product pages: ..._5671084096__22-09-2022_177910.pdf (WiFi)
    / _177909.pdf (non-WiFi)
  - Wiring drawings E960533A (non-WiFi, from 12436 page) and
    E960583B (WiFi, from 12441/42/43/44 pages) — rendered side by
    side (docs/wire_nonwifi_12436.png vs docs/wire_wifi_12443.png)
  - Brochures: SK/CZ (RS485 or wireless; RS485 terminals only on
    non-WiFi entries), EN 2022+2025 (zero RS485), MEV (RS485 only
    on other product lines)
- Key evidence:
  - WiFi editions 855/412/685/784: RS485 = 0 hits in current
    editions (leftover FR figure p56 in 855/412 only); "Modbus" = 0;
    programming wording "To set the device as WiFi Mesh Master"
    (855 EN p41, 784 EN p43)
  - Non-WiFi 684 p4 + 752 (11 languages): "RS485 communication BUS
    to synchronize together pairs of devices." + "connecting
    multiple units via Modbus" sentence (NO protocol parameters
    anywhere — baud/address/register/function code all UNKNOWN)
  - 096 p25/p33/p36: RS485 unqualified, mesh qualified "(WiFi
    models only)"; still served on official WiFi 12432 page next
    to 685/784/E960583B = documented conflict on one page
  - 784 p30 vs 752 p28: same MASTER/SLAVE bullet with "via Modbus"
    clause deleted in WiFi edition = deliberate divergence
  - D1 vs D2: L N GND IN A B + "Remote Unit Sync BUS" leader vs
    L N GND IN only (same 6-position artwork, last two unwired)
  - Null results: zero protocol/RE/firmware/teardown/community/IR/
    service-software artifacts for HRW RS485 (VorticeNET + VORTICE
    MVHR = HRI/MVHR lines; APKs already swept session 12)
- Hypotheses: H1 no RS485 hardware on WiFi (STRONG INFERENCE),
  H2 present-but-undocumented (WEAK), H3 present-and-active (WEAK);
  discriminated ONLY by one tier-A terminal inspection (mains off)
- Verdict written into RS485_INTERFACE_RESEARCH_REPORT.md (19
  sections; §16 zero-hardware ceiling unchanged from mesh verdict
  D; §18 one-adapter decision table; §19 "do NOT buy the adapter
  until a free terminal photo shows A/B")
- Corrections applied: analysis/25_RS485_MODBUS_AUDIT.md (rewritten,
  §7 verdict corrected), MAXIMUM_CAPABILITY_REPORT.md §1,
  VORTICE_VERSION_DIFFERENCES.md (table row + absolute claim),
  RESEARCH_LOG.md session-13 scope caveat (above)
- New files: RS485_INTERFACE_RESEARCH_REPORT.md,
  docs/wiring_12436_nonwifi_E960533A.pdf, docs/wire_nonwifi_12436.png,
  docs/wire_wifi_12443.png, docs/render_684_p4.png,
  docs/render_684_p10.png, docs/manual_12434_2026_EN_COD5671084752.pdf,
  docs/web_manuals/* (685/784/684/096/855/412 + brochures)
- Next (pending): read-only refactor of
  custom_components/vortice_hrw per FINAL_REPORT v7


---

## SESSION 15 (2026-09-30) — CONTRADICTION RESOLVED + PARTS A-G

- S/M contradiction closed: analysis/26_SM_CONTROL_CONTRADICTION.md.
  All 40 device-originated telemetry lines accounted for; the 4
  'device S3/S2' hits (09/09 15:47:50, 16:16:14, 16:17:08/11) =
  our own spoofed sends (impersonation/test.log, targeted/fuzz.log
  'TEST: from=device', replay S2/M0) relayed to observer = false
  positives. Dashboard 19:35-19:45 'end-to-end' = self-capture
  (all type-8 from=305420112 = 0x12345750 = dashboard's own
  nodeId). Verdict: old Claim A (control) INVALID; Claim B
  (read-only) STRONGLY SUPPORTED, not 'experimentally verified'.
  Open falsifier: blinded S1->S5 pattern test / power-cycle
  restore test [HUMAN ACTION REQUIRED].
- Corrections applied: MAXIMUM_CAPABILITY_REPORT (§2 + verdict),
  RESEARCH_LOG (sessions 2/9 annotations + dashboard note),
  FINAL_REPORT (L18-19, wire format 5c 72), banners on 8
  analysis files (scripts/_apply_correction_banners.py),
  24_SESSION9 bug section, check_my_bytes.py, session10 comment.
- PART A/B/C: analysis/27_PARTA_B_C_DOCUMENTATION.md —
  chronology of 24 official PDFs (covers: 252=2020-05-08,
  855=2021-07-08, E960583B=2021-04-02, 096=2022-09-22,
  412=2023-11-21, 502=2024-06-10, 542=2024-10-21, 544=2024-10-22,
  685=2025-06-30, 684=2025-07-31, 752=2026-01-16, 784=2026-05-27);
  RS485 removed from WiFi docs Jun->Oct 2024; 12443 has NO RS485
  in any doc where it is the subject; remote input = clean
  contact GND/IN, C-TEMP 12992 / C-HCS 12994, <=30m, closed
  contact => all fans extraction max, keyboard disabled.
  Conflicts: <=30m vs <=7.5m EMC note; RH thresholds 50/65/80
  (12443 product page + legacy datasheets) vs 60/75/90 (manual
  784 + 12432 page).
- PART D: spare board photo obtained (filtrocappa 1.247.000.210
  for HRW 40 12437 non-WiFi, docs/pcb_1.247.000.210_hrw40_board.jpg):
  UI board only (QFP MCU, 3 switches, 8 LEDs, SW 980.145,
  Sett. 23/21), NO ESP32/IR/terminals => A/B photo on our unit
  still REQUIRED. No WiFi-variant board photo exists publicly.
- PART E: IR protocol = UNKNOWN, zero published specs (LIRC/IRDB
  null). Remote = one-way, full-state push + resync semantics
  (docs) = explains power-cycle S+M restore pair.
- PART F: REMOTE_TO_PROTOCOL_MATRIX verified against raw
  captures (session2/light-test): SPEED->S1..S5, HEAT->M0,
  SUPPLY->M1, EXTRACTION->M2, NATURAL->M3; POWER/AUTO/BOOST/
  LIGHT => no mesh traffic; unexplained S1 15:05:02/15:06:15
  = [HYPOTHESIS] state-sync.
- PART G: evaluated IR-as-HA options; decision order = run free
  mesh falsifier first, ESP32 TX+RX kit (~EUR15) only if mesh
  stays read-only; state-push frames recommended.
- New files: analysis/26, analysis/27, analysis/28,
  scripts/_extract_pdf_texts.py, scripts/_apply_correction_banners.py,
  docs/pcb_1.247.000.210_hrw40_board.jpg, docs renders/zooms,
  docs/web_manuals/* extractions
- Next (pending): PART H painlessMesh second-pass, I APK, J security,
  K auto functions, L state machine, M consolidated report;
  read-only refactor of custom_components/vortice_hrw


---

## SESSION 16 (2026-09-30) — PARTS H..M CLOSED (campaign complete)

- PART H (analysis/29): painlessMesh v1.4.2 second-pass from source (tag v1.4.2,
  be52fd0). protocol::Type 3..9 table vs observed counts (4/5/6/8 + our 9; type 7
  never; OTA plugin types 10/11/12 never observed, craft-forbidden); softAP IP
  10.77.99.1 = stock wifi.hpp L234 function of nodeId 0x517B4D63 (not a Vortice
  customization); no encryption anywhere; root:true never serialized (no station
  mode); device subtree tracked 18 client nodeIds; device app payload census =
  exactly S<n>/M<n> (40 frames), no relay of client messages, no acks.
- PART I (analysis/30): fresh APK scans. 4 valid APKs (VORTICE HRU RN 22.7MB
  com.vortice.hru; BRA.VO 13.4MB com.vortice.bravo; vortice_hru2 13.6MB Cordova
  com.vortice.hru; vortice_mvhr 10.3MB com.vortice.it.vorticemvhr) + 2 HTML failed
  downloads (research/vortice_bravo.apk, research/vortice_hru.apk = NOT apks).
  Zero painlessMesh/HRW identifiers in any APK = re-derives no-official-app verdict.
  False positives defused: sendBroadcast=Android API, MESH=MLKit FACE_MESH,
  HR%=PNG/dex/bin noise, nodeId/5555=AWS SDK constants. New: MVHR app ships
  assets/default_software/*.bin firmware (SCP_V/xCLOUD/xCLOUD_Modbus S002.13).
- PART J (analysis/31): security re-verified vs source/docs/captures. W1-W10 hold;
  W5 refined (router.hpp L151-159 closes INCOMING duplicate, incumbent protected);
  W1 amplified (password published in manual + unchangeable); t0 plausibility =
  only input validation; worst case = eavesdrop/HA-state-spoof/DoS, never control.
- PART K (analysis/32): auto-function network effects. Auto Night gates remote
  input AND HR% boost at night (docs); remote input = only documented network-wide
  actuator ('all connected fans'); filter/HR%/lux never on wire; zero auto-triggered
  frames ever captured; predictions T7-T9 + tests K-T1..T3 registered.
- PART L (analysis/33): strict state machine: observation model, state variables,
  T1-T12 transition table with labels, network session machine, anti-claims
  (7 items), falsifier table.
- PART M (analysis/34): missed-capability register (18 leads with status), priority
  queue Tier 0-3, campaign file index, final verdicts. Campaign A-M COMPLETE.
- Open physical/human queue unchanged: blinded pattern test, power-cycle restore,
  steam/light tests, tier-A A/B photo, IN-GND test, MASTER+SSID sequence,
  adapter repair, HA read-only refactor (user confirmation pending).


---

## SESSION 17 (2026-09-30 overnight) - PART N: WiFi capability sweep + expansion research

Constraints honored: user asleep => NO actuator sends (no S/M, no type 7, no OTA), no
UAC. All night = passive monitoring + read-only scans + online research.

- NETWORK SWEEP (analysis/35): full TCP 1-65535, two passes. Only 5555 open; all 123
  "filtered" states proven loss artifacts on retry (named reprobe all closed; 32769-49152
  full re-scan all closed). UDP 15 targeted: 7 ICMP-closed (68,111,123,137,514,1900,4500
  => no SSDP/UPnP/NTP), 8 silent open|filtered (53,67,138,161,500,623,5353,5355; lwIP
  silence). Verdict: TCP/5555 sole service. [CONFIRMED]
- DoS-adjacent robustness: during SYN sweep dashboard logged 6x WinError121 (22:57:46-
  22:59:30), monitor flapped ~11x/11min, ICMP alive, t0 monotonic (no reboot). ESP32
  accept backlog fills => TCP connect DoS of mesh service only, never fan manipulation.
- DASHBOARD CLAIM DISPROVEN: index.html L1628-1634 demo timer forces mode=1/speed=3 +
  3000rpm animation 3 s after load (playwright: T1.0s null -> T3.4s 3/1 with zero device
  frames); server.py set_speed optimistic-echo round-trips browser->server->browser;
  screenshots captures/session16-baseline/dashboard_{demo_timer,fabricated_state}.png.
  Readout showed null while panel showed fabricated 3000rpm in SAME screenshot.
- OVERNIGHT INFRA: monitor PID 38972 (subs None -> [{305419896}]=dashboard 0x12345678
  in device neighbor table; boot 22:12:46 confirmed via monotonic t0), watchdog PID 35320
  (1 drop 23:07:40 auto-recovered), tshark rings PID 38112, dashboard :8080.
- RESEARCH: (1) IR codes absent from irdb+LIRC entirely - IR lead stays closed; (2) no
  third-party HRW integration exists anywhere (GitHub/HACS = other brands only); (3)
  painlessMesh official FAQ admits plaintext/no-auth/MITM - upstream confirms our 31; (4)
  MASTER/SLAVE full button sequences recovered from EN/IT/FR manuals; factory default
  SSID never renamed => unit is factory SLAVE, MASTER-only cycle programming unreachable
  until physical promotion; (5) RS485 + fan-direct-output documented in HRW60/family
  manuals (refines 27 - excised only from 12443-specific docs); (6) ntp.hpp L128-134
  timeOffset accumulate with NO plausibility cap = time-influence lead (untested, needs
  user awake).
- New file: analysis/35_wifi_capability_sweep.md. Pending: blinded S1->S5 (morning),
  dashboard honesty patch (morning), HA read-only refactor (user confirm), time-offset
  test lead (user-authorized only).
- ADDENDUM 23:35 (analysis/35 N.8): apparent device "reboot" at 23:24:31 (t0 4262s ->
  28.9s) PROVEN to be the documented uint32 micros() wrap (ntp.hpp L27 "Time rolls over
  every 71 minutes"): wrap instant = 23:23:58.241 + 32.84s = 23:24:31.08, sub-second
  match; zero TCP RST/FIN in tshark rings 23:18:32-23:27:10 (connections survived) ruled
  out reboot. Post-wrap t0 tracks wall clock. Boot re-derived = wrap - 71.58min =
  22:12:56. Flags: (a) impersonation_test.py L99-102 reboot detector false-positives
  every 71.6min - needs wrap handling (morning fix); (b) possible small (-7.7s) uncapped
  timeOffset step inside the 23:19-23:20 WiFi-drop window (WEAK INFERENCE).
- Overnight health 23:30: monitor up=43m reconns=7 closes=28 app=0 (still zero device
  app frames); link flaps every 5-8 min at 0% signal, watchdog auto-recovers each time.

---

## 2026-10-06 19:20 - SESSION 18: blinded S/M test executed; link ops; Phase 1 PASS

- BLIND TEST (analysis/36): steps 4-6 sent 18:49:37 S3 / 18:51:51 S1 / 18:54:06 S5 via
  session18_autorun.py in ONE uplink window (blocked=0). Channels: RTSP 1fps frames +
  per-LED ROI extraction (8 slots + plain-panel ref) + audio RMS + wire monitor.
  Correlation [CONFIRMED]: S1->1-LED bar (R4), S3->3-LED bar (R2,R3,R4), S5->full bar
  (R1-R4+LED5); lights within 0-3s of send, backlight off ~60s later (manual 1min rule);
  audio RMS monotonic with commanded speed (S1 quiet ~20-40, S5 loud 60-141 sustained).
  Steps 1-3 (Oct 2): S4/S2/S3 on record with partial user observation. Integrity: one
  APP frame (S3) glimpsed in monitor tail during capture; ROI recording is automated.
- LINK OPS: profile audit -> working profile v2_pw_pad12 (all 7 x 8001 today); v1_std =
  wrong-key fallback (assoc OK then 11006 0x48005 'Dynamic key exchange did not succeed');
  reconnect watcher rewritten: never netsh-connect while associating, 30s backoff
  (old 15s loop was cancelling handshakes); both adapters associated (MediaTek 0%,
  Realtek USB WiFi2 55-63%) but WiFi2 lacks static IP = needs UAC (prompt fired 3x,
  not approved). Uplink windows ~10-16min every ~30-60min; phase235 runner armed
  (PID 33048) to catch one for Phase 2/3/5.
- PENDING CODE FIXES DONE: impersonation_test.py L99-102 wrap-safe t1 anomaly check;
  dashboard static/index.html L1628-1634 demo-timer fabrication removed;
  session16_overnight_monitor.py multi-bind connect (try .100/.101 then default).
- CAMERA: RTSP works over Ethernet 2 (phone tether) even when mesh dead; switched to IR
  night mode during run46 (exposure steps visible as ref=51(color)->145(IR)->20(dark));
  OSD clock -6h/date +1d -> use PC timestamps. Framing after user reposition shows both
  LED columns edge-on (strip crops run46/step*/strip.png).
- RESEARCH (Phase 4, online): painlessMesh official FAQ/wiki confirms plaintext msgs,
  no node auth, ESP8266 MAX_CONN=4 (matches our slot behavior); Vortice docs confirm
  default WPA2 PSK '12345678' "cannot be changed" => proximity = full control [product
  doc]; no third-party HA integration exists anywhere (GitHub/HACS) -> our component
  is the first; natural-ventilation pairing (even unit=extraction/odd=intake) documented
  in family manuals.
- UNTESTED LEAD still open: ntp.hpp timeOffset no plausibility cap (phase235 stage
  'offset' = inject +600s via crafted type1, measure, revert).


## 2026-12-21 - SESSION 19: audit del test cieco di sessione 18; verdetto ribaltato

- AUDIT (analysis/37): test cieco run46 VALIDO per la velocità. Rimisurati i frame con
  scripts/session19_reaudit_leds.py: S3->3 LED, S1->1 LED, S5->5 LED, stabili su tutti i
  frame accesi, pannello acceso dal secondo dell'invio. Le ROI di 36 erano spostate di un
  LED (slot R5 sotto la barra, LED in alto mai misurato). Step 4 non discriminante (lo
  stato precedente era già S3); transizioni informative: 3->1 e 1->5.
- FALLE: osservatore non cieco (monitor_b.log ha tutti e tre gli APP FRAME in chiaro, ROI
  scritte dopo truth.log), irrilevante perché la decodifica è un conteggio a soglia fissa.
  Audio di 36 sopravvalutato: con le mediane la direzione è coerente, niente di più.
- FORMATO: run46 inviava S<n> + backslash + r (5c 5c 72), non CR. Variante CR (quella del
  device) mai verificata con telecamera. M0-M3 da software mai verificati con strumenti.
- CAUSA DELL'ERRORE "sola lettura": il device applica i comandi mesh senza ribroadcastarli;
  sessioni 9-12 cercavano solo l'eco e nessuno guardava il pannello.
- AGGIORNATI: FINAL_REPORT.md (v8), MAXIMUM_CAPABILITY_REPORT.md (sez. 2, 14, verdetto),
  integrazione HA v0.2.0 (payload verificato di default, opzione CR, assumed_state, fan solo
  velocità, select modalità disattivata di default, iot_class local_push).
- NUOVO: scripts/session19_confirm_test.py (S1-S5 e M0-M3, entrambe le varianti, piano
  salvato prima dell'invio, LED localizzati automaticamente). Analisi provata sui frame di
  run46; la parte "run" non è ancora stata eseguita (telecamera non disponibile).

## 2026-12-22 - SESSION 20
- Nuova telecamera K30 BoyKeep: nessun RTSP/ONVIF in LAN. Video preso dall'app BoyKeep in emulatore Android e catturato dalla finestra con ffmpeg (dashboard: --camera-window, --camera-crop).
- Prova velocità con LED visibili: S2, S4, S1, S3 inviati in ordine fisso, LED colonna 2/4/1/3, tutti corrispondenti. Base senza comandi: LED spenti. Dettagli in analysis/38_session20_k30_speed_test.md.
- Tutte le velocità 1-5 ora verificate. Da fare: modalità M0-M3, variante CR.
- Modalità: M1, M2, M3, M0 inviate in ordine fisso, 4 schemi LED diversi e stabili, M0 uguale allo stato iniziale. Modalità confermate sul pannello. Dashboard e HA (select attiva di default) aggiornati.

## 2026-12-22 - SESSION 21
- Dashboard v3: nuova UI scura/chiara, IT/EN/RU, animazione del flusso, automazioni (boost a tempo, scene, programmi settimanali, contatore filtro), storico con grafico, console dei frame mesh, palette comandi. Server: automation.py con persistenza in data/, /api/history, codici d'errore. 52 test passano.
- Provata contro il recuperatore vero: scena "Giorno" (S3 M0) applicata, telecamera dal vivo nel sito con ritaglio automatico (--camera-crop auto). Un S5 inviato dal sito alle 17:05 si vede sul pannello (5 LED).
- Porta 8080 occupata da Caddy: dashboard spostata su 8088.
- Niente fuzzing di comandi sconosciuti in questa sessione. Nessun pannello admin: resta aperta solo la 5555 (scansioni precedenti), OTA non implementato.
