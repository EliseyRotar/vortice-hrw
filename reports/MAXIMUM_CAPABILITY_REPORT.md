# MAXIMUM CAPABILITY REPORT — VORTICE VORT HRW 30 MONO EVO HCS WiFi (12443)

Date: 2026-09-09 (sessions 1-5)
Aggiornato: 2026-12-21 (sessione 19): controllo velocità confermato, sezioni 2, 14 e
FINAL VERDICT riviste. Fonte: analysis/37_session19_blind_test_audit.md
Method: painlessMesh source correlation + software mesh-node emulation +
systematic command enumeration + grammar fuzzing + targeted fuzzing +
IR differential capture + light-sensor differential + multi-node topology +
impersonation re-test + documentation archaeology + web research

## 1. What can the machine definitely do?

DOCUMENTED + OBSERVED: 5 fan speeds, 4 operating modes, heat recovery
with alternating flow, humidity-triggered boost (Auto HR%), light-
triggered night mode (Auto Night), temperature-adaptive cycle (Auto
Comfort), 30-minute timed boost, filter timer with saturation warning,
MASTER/SLAVE/EVEN/ODD mesh roles, WiFi mesh synchronization,
dry-contact remote input (terminals GND+IN; diagram label varies
by translation: "Remote Unit Sync Bus" / "Remote dry contact" /
"clean contact" — see analysis/25_RS485_MODBUS_AUDIT.md).
CORRECTION 2026-09-30 (session 14, web evidence): no LOCAL WiFi
document says RS485 or Modbus, but official non-WiFi manuals
(684 p4, 752 11 languages) document an "RS485 communication BUS"
plus one parameter-less "via Modbus" sentence, and the 2022
combined manual 096 — still served on the official WiFi 12432
product page — applies RS485 to WiFi models too; all current
WiFi-only manuals/drawings say no. Open conflict, physical A/B on
12443 = UNKNOWN. Full 19-section evidence:
RS485_INTERFACE_RESEARCH_REPORT.md).

## 2. What can we control entirely through software?

**[AGGIORNATO 2026-12-21, sessione 19: vedi analysis/37_session19_blind_test_audit.md]**
Il test cieco "falsificatore" richiesto qui sotto è stato fatto (sessione 18, 6 ottobre,
telecamera + audio) e ha dato esito positivo:

- **Velocità via mesh: FUNZIONA (CONFERMATO).** `S1` e `S5` inviati come type 8 broadcast
  hanno cambiato la velocità (transizioni 3→1 e 1→5, barra LED decodificata a soglia fissa,
  rumore della ventola coerente anche dopo lo spegnimento del pannello).
- Il device **non fa eco** ai comandi remoti: per questo le sessioni 9-12 non vedevano
  "reazioni". Non c'era nessuno a guardare il pannello.
- **Modalità `M0`-`M3` da software: NON VERIFICATA** con strumenti.
- Formato verificato: `S<n>` + backslash + `r`. La variante con CR vero non è verificata.
- Le testimonianze del 5 settembre ("YES THE FAN AND THE SPEED CHANGES") sono quindi
  coerenti con il risultato, anche se restano aneddotiche.

Testo del 2026-09-30, superato:

**[CORRECTED 2026-09-30 — see analysis/26_SM_CONTROL_CONTRADICTION.md]**
The old claim below ("EXPERIMENTALLY VERIFIED: fan physically reacts") is retracted:
uncontrolled second-hand quotes, no device echo in any capture, dashboard "end-to-end"
was a self-capture (from=0x12345750). Current standing:

- CONTROL via mesh: **NOT VIABLE — STRONGLY SUPPORTED (read-only)**, not
  "experimentally verified" either. 10+ TX scenarios (sessions 9–12, both byte formats,
  type 8/9, trusted/fake/spoofed node IDs) produced zero device reaction and zero
  device-originated app messages. Open falsifier: 5-minute blinded S1→S5 pattern test
  with human observer (HUMAN ACTION REQUIRED).
- Still open (anecdotal, confounded): the 2026-09-05 16:27–16:53 user quotes
  ("YES THE FAN AND THE SPEED CHANGES"). Cannot be ruled in or out without the blind test.

NOT CONTROLLABLE (no mesh command exists):
- Power, Auto Night, Auto HR%, Auto Comfort, Timed Boost, humidity
  threshold, filter reset, MASTER/SLAVE, EVEN/ODD, SSID

## 3. What can we read?

- Speed/mode: device broadcasts on physical/IR change (state-change
  broadcaster, not a state reporter)
- Power-ON: broadcasts S+M restore pair
- Mesh topology: type 5/6 subs tree
- Mesh time: type 4 time sync
- Device uptime: t1/t2 µs timestamps (wraps every 71.6 min)

## 4. What sensor data can we obtain?

NONE. Temperature, humidity, and ambient light sensors exist physically
(HCS version) but their values never leave the device over the mesh.
Verified by: 2h+ passive capture, 200+ grammar fuzz payloads, targeted
fuzz, light-sensor differential test, query-form enumeration.

## 5. What remote-control functions have been mapped?

All 10 remote buttons mapped (REMOTE_TO_PROTOCOL_MATRIX.md):
- FAN SPEED → S broadcast
- HEAT RECOVERY → M0, AIR SUPPLY → M1, EXTRACTION → M2, NATURAL → M3
- POWER, AUTO NIGHT, TIMED BOOST, AUTO COMFORT, HUMIDITY → no mesh traffic
- Remote transmits full state on every press (state sync, not button events)

## 6. What hidden commands exist?

NONE FOUND. 156-command enumeration (A0-Z5), 200+ grammar-class payloads,
targeted fuzzing with real formats as seeds — zero responses. The
application layer parses ONLY `S<1-5>\r` and `M<0-3>\r`.

## 7. What configuration exists?

MASTER/SLAVE, EVEN/ODD, SSID, filter timer, humidity threshold, cycle
time — all local-only, set via physical button sequences or IR. None
exposed over the mesh.

## 8. What diagnostics exist?

Mesh-level only: topology tree, time sync, uptime timestamps. No
firmware version, no error codes, no sensor diagnostics.

## 9. What topology/mesh features exist?

- Star topology: device (AP/root) + up to 4 registered nodes
- Broadcast relay: any node's broadcast reaches all nodes
- SINGLE routing: device routes to destination node
- Duplicate nodeId: connection rejected
- Time-master adoption: painlessMesh adopt() logic confirmed

## 10. Is OTA implemented?

NO. The painlessMesh OTA plugin (types 10/11/12) is opt-in via
mesh.initOTA(role) — the Vortice firmware never calls it. No OTA
endpoint, no firmware files, no update mechanism.

## 11. Is firmware available?

NO. Searched: Vortice site, GitHub, GitLab, APK mirrors, Wayback
Machine, sourcegraph, grep.app, reseller sites. No firmware files exist
publicly. Firmware analysis requires hardware extraction (forbidden).

## 12. What vulnerabilities or protocol weaknesses exist?

- No application authentication: any node that completes the painlessMesh
  handshake can command the device
- Replay: app messages have no timestamps; old commands can be replayed
- Source spoofing: from field not validated for app messages
- No encryption at application layer (WPA2 protects transport only)
- Impact limited: only speed/mode controllable, no destructive commands

## 13. What undocumented quirks exist?

- SSID/password are 12-byte padded ("VORTICE_HRW " + "12345678    ")
- Device does NOT re-broadcast its own state after applying mesh commands
- Power-ON broadcasts S+M restore pair
- Remote full-state sync produces S+M pairs on single presses
- ESP_7B4D63 (default ESP32 softAP) flashes briefly during boot
- NODE_TIMEOUT ~10s (vs painlessMesh 5s)
- Device survives malformed payloads, impersonation, and fuzzing

## 14. Which capabilities are safe to expose to Home Assistant?

[Aggiornato 2026-12-22]

VERIFICATO (sessioni 18 e 20, LED del pannello in video):
- Fan entity: 5 velocità, stato ottimistico (il device non conferma i comandi remoti)
- Select modalità M0-M3, stato ottimistico, attiva di default

DA VERIFICARE:
- Payload con CR vero (il default literal è quello verificato)

Lista precedente:
SAFE (verified):
- Fan entity: 5 speeds + 4 preset modes
- Mode select entity
- Speed/mode sensors (mesh + local tracking)
- Power binary sensor (power-ON detection only)
- Mesh diagnostics (topology, time, uptime)

NOT SAFE (unverified or unsupported):
- Everything else — no mesh path exists

## 15. What remains genuinely unknown?

1. Auto HR% humidity-triggered transition: would it broadcast S5/M2?
   Requires humidity > threshold in the room — not testable in the
   user's environment. UNKNOWN.
2. Timed Boost deactivation: does it broadcast the restored speed?
   The unexplained S1 at 15:05:02 suggests yes. Needs a 35-minute
   capture. HYPOTHESIS.
3. Programming sequences: do they produce mesh traffic? Needs user to
   perform button sequences. UNKNOWN (likely no).
4. A second real Vortice unit: would it exchange more message types?
   No second unit available. UNKNOWN.

## FINAL VERDICT

The Vortice 12443's software-accessible surface is:

- CONTROL: velocità (5 livelli) — **CONFERMATO** (test cieco sessione 18, audit in
  analysis/37); modalità (4) — **CONFERMATO** sul pannello (sessione 20, analysis/38).
  (La revoca del 2026-09-30 è superata.)
- STATE: speed/mode change broadcasts + power-ON restore — VERIFIED
- TELEMETRY: NONE — VERIFIED (exhaustively)
- CONFIGURATION: NONE — VERIFIED
- DIAGNOSTICS: mesh-level only — VERIFIED
- OTA: NOT IMPLEMENTED — SOURCE VERIFIED
- FIRMWARE: NOT PUBLICLY AVAILABLE — VERIFIED

The device is a state-change broadcaster over painlessMesh v1.4.x.
Everything beyond speed/mode is local-only. This conclusion is now
backed by five sessions of evidence: source-code correlation, physical
verification, exhaustive fuzzing, IR differential capture, sensor
differential testing, and documentation archaeology.
