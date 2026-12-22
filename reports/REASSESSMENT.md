# REASSESSMENT — VORTICE 12443 vs painlessMesh

Date: 2026-09-05 (session 2)
Method: comparison of prior observations with painlessMesh master source (cloned 2026-09-05)

## CONFIRMED (prior research correct)

| Claim | Evidence |
|-------|----------|
| ESP32 (OUI 40:91:51 Espressif) | BSSID 42:91:51:7b:4d:63, locally-administered bit |
| SSID 12 bytes "VORTICE_HRW " (trailing space) | WinRT raw scan |
| PSK = PBKDF2-SHA1("12345678    ", "VORTICE_HRW ", 4096) | connects |
| Channel 1, WPA2-PSK CCMP | netsh scan |
| 10.77.99.0/24, DHCP at 10.77.99.1, lwIP fingerprint | DHCP capture |
| TCP 5555 only open port | full scan |
| Null-terminated JSON framing | captures |
| nodeId 1367035235 = 0x517B4D63 = last 4 bytes of MAC | captures |
| type 5 -> type 6 ack cycle ~61.5s | captures |
| type 4 msg 0/1/2 with t0/t1/t2, 32-bit µs clock | captures |
| Device validates t0 plausibility | probes |
| Device closes connection if no ack | probes |

## LIKELY (now strongly supported)

- Device firmware = painlessMesh (or fork) — see PAINLESSMESH_COMPARISON.md
- Device is AP/root node of the mesh (softAP + DHCP + TCP server)
- Device is time master for smaller nodeIds (adopt() logic)

## UNPROVEN (prior research overclaimed)

- "No control API exists" — prior probes were MALFORMED for painlessMesh:
  - type 9 SINGLE requires msg = STRING (painlessMesh sends TSTRING msg). Prior probes
    sent msg as JSON OBJECT or omitted msg entirely.
  - type 3 TIME_DELAY with msg.type 3+ is ignored by handleTimeDelay (valid: 0/1/2).
  - type 7 CONTROL is deprecated in painlessMesh; no handler exists.
  - Prior probes never completed proper node registration + time sync before probing.
- "Protocol is sync-only" — only true for the transport layer observed so far.
  Application payloads (type 8/9) were never observed because no real SLAVE unit
  exists and no physical state changes were performed while a registered node
  was connected.

## CONTRADICTED (prior research wrong)

- "type 5/6 = heartbeat" — WRONG. They are NODE_SYNC_REQUEST / NODE_SYNC_REPLY
  carrying the mesh topology tree (subs). The device sends its node tree in them.
- "type 4 = data wrapper" — imprecise. type 4 = TIME_SYNC (painlessMesh).
- "type 3 = broadcast relay" — imprecise. type 3 = TIME_DELAY (routing SINGLE).
  The observed "relay" was likely forwarding to unregistered (nodeId=0) connections.
- "Device pushes time to plausible nodeIds, asks time from unknown nodeIds" —
  WRONG interpretation. painlessMesh adopt() logic: if device's sub count >
  client's, device is time master and sends msg.type 0 (TIME_SYNC_REQUEST).
  If client nodeId > device nodeId with equal sub counts, device adopts client
  time and sends msg.type 1 (TIME_REQUEST). This explains the observed
  nodeId-dependent behavior exactly.
- "ESP-WIFI-MESH" — WRONG. This is painlessMesh (TCP-based JSON mesh), not
  ESP-IDF ESP-WIFI-MESH (802.11 vendor-IE based).

## NEW OBSERVATIONS (this session)

- Device also broadcasts OPEN network "ESP_7B4D63" (same BSSID) — ESP32 default
  softAP SSID. Observed coexisting with VORTICE_HRW. Suggests device reboots
  or cycles through a provisioning state. No DHCP on the open network.
- painlessMesh apInit() IP formula: 10.(nodeId>>8 & 0xFF).(nodeId & 0xFF).1
  = 10.77.99.1 for nodeId 0x517B4D63 — EXACT MATCH with observed network.
  This is definitive evidence of painlessMesh.

## MISSING EXPERIMENTS (to do now)

1. Proper fake mesh node: register nodeId, complete node sync + time sync,
   maintain connection 15+ min (Phase D/E).
2. Second observer connection to verify device includes fake node in its
   topology tree (subs).
3. Physical control differential tests with registered fake node connected
   (Phase F) — the critical experiment.
4. Well-formed type 9 SINGLE / type 8 BROADCAST application messages
   (msg = string) after registration.
5. App/APK search, firmware search (Phases O/Q).
6. OTA plugin types 10/11/12 probe (painlessMesh OTA) — Phase P.
