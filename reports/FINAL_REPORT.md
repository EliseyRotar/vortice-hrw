# FINAL REPORT v8 — VORTICE VORT HRW 30 MONO EVO HCS WiFi (12443)

**Date:** 2026-09-10 (sessions 1-12 complete, including forensic audit)
**v8, 2026-12-21 (sessione 19):** verdetto di controllo ribaltato dopo l'audit del test cieco
di sessione 18. Fonte: `analysis/37_session19_blind_test_audit.md`. Le sezioni marcate
[SUPERATO] sotto restano come storico e non vanno più citate come conclusione.

## AGGIORNAMENTO v9 (2026-12-22, sessione 20)

Con la nuova telecamera K30 (video preso dall'app in emulatore) i LED del pannello sono visibili.
- **Velocità: tutte e 5 verificate.** S2, S4, S1, S3 inviati in ordine fisso: la colonna LED mostra 2, 4, 1, 3.
- **Modalità: tutte e 4 accettate.** M1, M2, M3, M0 inviati in ordine fisso: quattro schemi LED
  diversi e stabili; M0 torna allo schema visto prima delle prove (unità in recupero). Verificato
  sul pannello; il flusso d'aria in sé non è stato misurato.
- Payload usato: literal (`S<n>`/`M<n>` + backslash + `r`). La variante con CR vero resta non provata.
- Dettagli: `analysis/38_session20_k30_speed_test.md`.

Livello da software: **L3 per velocità e modalità**, L0 per il resto.

## VERDETTO v8 (sostituisce il VERDICT v7 qui sotto)

**CONTROLLO VELOCITÀ DA SOFTWARE: FUNZIONA (CONFERMATO, telecamera + audio, sessione 18).**
Un broadcast type 8 `{"type":8,"dest":0,"from":<nodeId>,"msg":"S<n>\\r"}` inviato dopo
registrazione (type 5) e time sync (type 4) cambia la velocità: il pannello mostra la nuova
barra entro 1 s e la ventola cambia rumore. Due transizioni informative verificate (3→1, 1→5),
decodifica automatica a soglia fissa, nessun caso ambiguo.

**Il device NON fa eco** ai comandi ricevuti via mesh: li applica in silenzio. Per questo le
sessioni 9-12, che cercavano solo un'eco e non avevano nessuno a guardare il pannello, hanno
concluso per errore "sola lettura".

**Non ancora verificato con strumenti:** comandi `M0`-`M3` da software; payload con CR vero
(il test confermato usava `S<n>` + backslash + `r`, 4 caratteri); `S2`/`S4`. Test di conferma
pronto: `scripts/session19_confirm_test.py`.

**Invariato:** nessuna telemetria sensori, nessuna configurazione via rete, nessuna app
ufficiale per questo modello, protocollo painlessMesh v1.4.2.

Livello massimo da software: **L3 per velocità** (lettura dei cambi locali + scrittura),
**L2 per modalità** finché il test M non è fatto, L0 per tutto il resto.

**Method:** painlessMesh v1.4.2 source correlation (downloaded, source-verified)
+ software mesh-node emulation + systematic command enumeration +
physical differential testing + APK static analysis (4 Vortice apps) +
cloud endpoint analysis + Vortice product-line audit + exhaustive
third-party app search + official manual extraction (cod. 5.671.084.784,
publication 2026-05-27) + **live S/M transmission test with full handshake
(sessions 9, 10, 11, 12)** + **2-minute passive observation (session 11)** +
**trusted nodeId test (session 11)** + **exhaustive packet inventory across
62 capture files / 10,771+ messages (session 11)** + **forensic audit with
8+ falsification attempts (session 12)**.

## VERDICT v7 [SUPERATO, vedi VERDETTO v8 sopra]

**SOFTWARE-ONLY CONTROL: NOT VIABLE — STRONGLY SUPPORTED (relabeled 2026-09-30;
see analysis/26_SM_CONTROL_CONTRADICTION.md — sessions 1–12 all negative, but no
human observer on the unit during TX, and sessions 9–12 used the WRONG byte format;
open falsifier = 5-minute blinded S1→S5 pattern test, HUMAN ACTION REQUIRED).**
**RECEIVE: PROVEN. SEND: 10+ test scenarios, 0 reactions, 0 device echoes (STRONGLY
SUPPORTED, not "experimentally verified" — 05/09 anecdotal quotes unrefuted by a
blinded test).**
**TELEMETRY: NOT OBSERVED (6+ hours capture, 0 sensor values).**
**THIRD-PARTY APP: DOES NOT EXIST (4 Vortice APKs analyzed, 0 match HRW).**
**PROTOCOL: painlessMesh v1.4.2 (source-verified, github.com/gmag11).**
**FIRMWARE/SERVICE TOOL: NONE FOUND (multiple search engines, GitHub, grep.app).**

The device's mesh application layer is **read-only state broadcast**:
the device emits S/M messages when physical buttons/IR/internal events
trigger, but the device does **NOT apply** S/M commands sent from other
mesh nodes — even with a complete, valid painlessMesh handshake, even
with the original "trusted" nodeId, even with impersonation of the device
itself, even with namedMesh-style JSON wrappers, even with binary content.

Everything else (power, sensors, auto functions, filter, configuration,
SSID management, MASTER/SLAVE/EVEN/ODD, programming mode) is local-only
and not reachable over the network. No official or third-party mobile
app targets this product.

## Maximum software capability: L2 (read-only observation) [SUPERATO: velocità = L3, vedi v8]

| Capability | Level |
|------------|-------|
| Read current speed (S1-S5) | L2 |
| Read current mode (M0-M3) | L2 |
| Read mesh topology | L2 |
| Read mesh time offset | L2 |
| Read connection state | L2 |
| Read WiFi network info | L2 |
| Join mesh as new node | L2 |
| **Set ANY function** | **L0 (REJECTED)** |
| Read sensor values | L0 |
| Read configuration | L0 |
| Read firmware version | L0 |
| Update firmware | L0 (no OTA) |

## Why the device emits S/M but refuses software S/M commands [SUPERATO]

> Sessione 19: la premessa è falsa. Il device applica gli S ricevuti, semplicemente non li
> ribroadcasta. L'ipotesi "sincronizzazione unidirezionale" sotto non regge.

The most likely explanation, supported by overwhelming evidence:

**The Vortice firmware's design intent is mesh coordination, not remote control.**

The mesh is for unit-to-unit synchronization. Each unit:
- Broadcasts its own S/M on local state change (button, IR, AUTO trigger)
- Receives S/M from other nodes
- **Does NOT apply received S/M to its own state**

The Vortice firmware's `mesh.onReceive()` callback is registered but does
NOT include the code path that translates incoming `S<n>\r` or `M<n>\r`
into motor changes. The mesh manual explicitly says: "the Wi-Fi module
creates a local Wi-Fi Mesh network to SYNCHRONIZE the units."
Synchronization = one-way broadcasting, not two-way control.

## The 20 final questions (session 12 directive §29)

> Sessione 19: le risposte 1, 4, 5, 7, 18 e 20 sono superate. Risposte corrette: S/M
> ricevuti via mesh vengono applicati (S confermato, M da verificare); massimo = L3 per la
> velocità; ulteriori test sono razionali (M e variante CR).

| # | Question | Answer |
|---|----------|--------|
| 1 | What is unquestionably proven? | painlessMesh v1.4.2, BSSID/nodeId/IP chain, S/M-only app layer, no control from software, 4 Vortice APKs unsupported, 0 GitHub repos |
| 2 | What is only inferred? | S/M for unit-to-unit coordination; ESP32 + motor controller architecture; ~50-100 lines of Vortice app code |
| 3 | What did previous sessions get wrong? | Sessions 4-5 "user confirmed physical reaction" was likely misattribution (correctly identified as fake in 9-11) |
| 4 | What software packets can the HRW receive? | Types 4, 5/6, 8/9 (accepted; S/M ignored) |
| 5 | Which packets cause physical effects? | NONE from software |
| 6 | Why does it broadcast S/M? | For unit-to-unit coordination (manual: "synchronize the units") |
| 7 | Are S/M synchronization events? | YES per manual; device does not act on received S/M |
| 8 | Could a second real HRW interpret S/M differently? | POSSIBLY (most critical unknown); cannot test with 1 unit |
| 9 | Is there any hidden application layer? | NO |
| 10 | Is configuration network-visible? | NO |
| 11 | Are MASTER/SLAVE actually network-visible? | NO (`root` field never set in 462 NODE_SYNC) |
| 12 | Are EVEN/ODD network-visible? | NO |
| 13 | Does SSID management create hidden traffic? | NO (WiFi-layer only) |
| 14 | Are automatic functions network-visible? | INDIRECT only (AUTO NIGHT/Comfort: 0 msgs) |
| 15 | Are sensor values network-visible? | NO (0 sensor data in 6+ hours) |
| 16 | Is there an alternative protocol? | NO |
| 17 | Is there any official software for HRW? | NO |
| 18 | What is the maximum software-only capability? | L2 (read-only) |
| 19 | What requires a second physical HRW? | Definitive answer to S/M apply behavior, MASTER/SLAVE network effects, EVEN/ODD coordination |
| 20 | Is further investigation rational? | NO (for software control) |

## Final verdict: D [SUPERATO: smentito dal test cieco di sessione 18, vedi v8]

Per session 12 directive §30:
**D: software surface is genuinely read-only and S/M is synchronization only.**

This verdict was reached by actively trying to falsify it across 8+ distinct
falsification attempts. None succeeded. The conclusion is **highly reliable**
within the testable surface.

## Capability surface (final, all features)

| Feature | Direction | Level | Source |
|---------|-----------|-------|--------|
| Speed S1-S5 (state) | device → software | L2 | sessions 1-12, 6+ hours capture |
| Speed S1-S5 (control) | software → device | **REJECTED** | sessions 9, 10, 11, 12 |
| Mode M0-M3 (state) | device → software | L2 | sessions 1-12 |
| Mode M0-M3 (control) | software → device | **REJECTED** | sessions 9, 10, 11, 12 |
| State broadcasts (when changed) | device → software | L2 | session 1 |
| Mesh topology | painlessMesh type 5/6 NODE_SYNC | L2 (read) | session 12 |
| Mesh time | painlessMesh type 4 TIME_SYNC | L2 (read) | session 12 |
| Power ON broadcast | device → software | L2 | session 4/5 |
| Power OFF/standby | none | L0 | not exposed |
| AUTO Night (state) | none | L0 | not exposed |
| AUTO HR% (state) | indirect via S/M | L0 | not exposed |
| AUTO Comfort | none | L0 | not exposed |
| TIMED BOOST | none | L0 | not exposed |
| Humidity threshold | none | L0 | not exposed |
| Filter state/timer/reset | none | L0 | not exposed |
| MASTER/SLAVE, EVEN/ODD, SSID | none | L0 | not exposed |
| Humidity sensor value (HCS) | none | L0 | not exposed |
| Temperature sensor value (HCS) | none | L0 | not exposed |
| Ambient light sensor value (HCS) | none | L0 | not exposed |
| Remote I/O 1 (clean contact) | hardware-only | L0 | not exposed |
| Firmware version | none | L0 | not exposed |
| Firmware update (OTA) | none (types 10/11/12 not enabled) | L0 | source-verified |

## Mobile app search (12 sessions, complete)

| App | Package | Targets | HRW support |
|-----|---------|---------|-------------|
| VORTICE HRU v2.1.13 (Cordova) | com.vortice.hru | BRAVO M/Q/S, HRU-NETI | NO |
| VORTICE HRU v3.0.9 (React Native) | com.vortice.hru | same + new cloud + BRA.VO links | NO |
| VORTICE MVHR v1.2.7 (Kotlin/Plum) | com.vortice.it.vorticemvhr | EcoTronic, EvoTronic, VENT, VENT NANO, MAX, XTherm | NO |
| **BRA.VO v21.0.0 (Ionic/Cordova)** | **com.vortice.bravo** | **BRA.VO M, BRA.VO Qe, BRA.VO Qi, BRA.VO S1** (Apple HomeKit, IoT) | **NO** |
| VorticeNET | (unknown, removed) | (unknown) | NOT VERIFIABLE |

**Vortice has FOUR separate mobile apps for FOUR separate product lines, and NONE of them support HRW 12443.**

The HRW 12443's IoT counterpart is the **BRA.VO M (12164)**: same
5-speed ceramic recovery concept, but with Apple HomeKit/Google/Alexa/
IFTTT/Netatmo/Copernicus integration. They are physically different
products (different hole diameter, motor controller, provisioning
hardware) — no upgrade path.

## Protocol (painlessMesh, SOURCE VERIFIED)

- Wi-Fi: softAP `VORTICE_HRW ` (12-byte padded), WPA2-PSK CCMP, ch 1
- PSK = PBKDF2-SHA1("12345678    ", "VORTICE_HRW ", 4096)
  = 0167e3dda09bb56e525bfb83fbf44808462a0a22eba653d371d017794a42fa84
- IP: 10.77.99.1 (painlessMesh apInit formula from nodeId 0x517B4D63)
- TCP 5555, null-terminated JSON
- type 3 TIME_DELAY, 4 TIME_SYNC, 5/6 NODE_SYNC, 8 BROADCAST, 9 SINGLE
- type 7 CONTROL: deprecated, dead code (no handler in v1.4.2)
- type 10/11/12 OTA: not enabled (Vortice doesn't call initOTA)
- Device nodeId = 0x517B4D63 = (BSSID[2]<<24)|(BSSID[3]<<16)|(BSSID[4]<<8)|BSSID[5]
  = (0x51<<24)|(0x7b<<16)|(0x4d<<8)|0x63 (SOURCE VERIFIED, EXPERIMENTALLY VERIFIED)

## Exhaustive capture inventory (session 11-12)

62 capture files, 10,771+ messages analyzed, 615+ device-originated.

**All device-originated type 8 payloads (195):** exclusively S1-S5 or M0-M3.

**Zero payloads contain:** RH, temperature, light, filter, uptime, version, state, status, info, config, master, slave, even, odd, ssid, or any sensor/diagnostic data.

**All device-originated type 5 NODE_SYNC:** 462 with subs (no `root` field ever), 153 without subs.

**All device-originated type 4 TIME_SYNC:** standard painlessMesh subtypes 0/1/2, no vendor fields.

**Device never sends:** type 3, type 7, type 9, types 10/11/12.

## Application (Vortice-specific) — tabella TX aggiornata in v8

| Command | Meaning | RX observed | TX da software (v8) |
|---------|---------|-------------|-------------|
| `S1\r` | Speed 1 (Night, 6 m³/h) | YES | **CONFERMATO** (run46 step 5, 3→1) |
| `S2\r` | Speed 2 (Quiet, 10 m³/h) | YES | non testato con strumenti |
| `S3\r` | Speed 3 (Performance, 15 m³/h) | YES | coerente (run46 step 4, non discriminante) |
| `S4\r` | Speed 4 (High Performance, 21 m³/h) | YES | non testato con strumenti |
| `S5\r` | Speed 5 (Boost, 38 m³/h) | YES | **CONFERMATO** (run46 step 6, 1→5) |
| `M0\r` | RECUPERO (heat recovery) | YES | non verificato |
| `M1\r` | IMMISSIONE (intake) | YES | non verificato |
| `M2\r` | ESTRAZIONE (extraction) | YES | non verificato |
| `M3\r` | VENTILAZIONE NATURALE | YES | non verificato |

Nota v8 sul formato: i test confermati hanno inviato `S<n>` + backslash + `r` (sul filo
`5c 5c 72`), non `S<n>` + CR come il device. Probabilmente il firmware legge solo i primi due
caratteri, ma la variante CR non è stata verificata con la telecamera.

Wire format (type 8 BROADCAST): `{"type":8,"dest":0,"from":<nodeId>,"msg":"S3\r"}`
(raw bytes of msg = `53 33 5c 72`; the wire contains ONE backslash + r = JSON escape
for CR (0x0D) — device payload decodes to `S3`+CR, 3 bytes. **[2026-09-30 correction:
earlier text claimed literal backslash+r / `5c 5c 72`; that was a JSON-escape misread
from check_my_bytes.py — sessions 9–12 "fixed format" tests actually diverged from
the device; both variants still got 0 responses]**)

**Status of TX (software → device)** [v7, SUPERATO: il device applica senza eco, quindi
"0 device-originated app messages" non dimostrava nulla sul controllo]: STRONGLY SUPPORTED FAILURE (read-only).
Across sessions 9, 10, 11, 12 — 10+ different test scenarios, multiple nodeIds,
multiple message formats (S/M plain, JSON wrapper, binary, namedMesh-style
topic), full handshake before each test. **0 device-originated app
messages in response to any software-originated S/M or any other
application-layer message.** Even the original "trusted" nodeId
0x12345678 (in device's subs[] for 2+ days) is treated identically
to any other nodeId. Impersonation of the device's own nodeId results
in connection close (duplicate rejection).

**Status of RX (device → software)**: PROVEN. Captured 195 type-8
device-originated S/M messages across all sessions. The device's S/Ms
are independent state-change broadcasts triggered by physical buttons,
IR, or internal events. Each unit broadcasts its own S/M for the other
units to mirror — the mesh is for coordination, not control.

## Evidence (12 sessions, exhaustive)

- 156-command enumeration (A0-Z5) + 200+ grammar-class payloads + targeted
  fuzzing with real formats → zero responses
- 6+ hours passive capture → zero spontaneous device messages outside
  S/M change events (in 4+ sessions across multiple days)
- 10+ different live S/M tests with full handshake (sessions 9, 10, 11, 12) →
  0 responses to S/M sends
- 18 different type 7 CONTROL payloads (session 10) → 0 responses
- 13 Vortice-specific command strings (EVEN/ODD/MASTER/SLAVE/PAIR/RESET/TIMER/BOOST/FILTER/RESTART) (session 12) → 0 responses
- Trusted nodeId test (0x12345678) (session 11) → 0 responses
- 2-minute passive observation (session 11) → 0 app messages
- 8+ distinct falsification attempts (session 12) → all survived
- Impersonation tests (sessions 9, 10) → connection close for duplicate
  nodeId, 0 responses otherwise
- Light sensor differential test (light on/off with speed 3) → zero
  mesh messages → sensor changes are local-only
- Multi-node test (2 nodes, MAX_CONN=10 ESP32) → broadcast relay +
  SINGLE routing confirmed
- 4 Vortice APKs statically analyzed: zero HRW/12443/MONO_EVO references
- Vortice HRW firmware/source code: not findable on GitHub, GitLab,
  grep.app, or any web source
- PainlessMesh v1.4.2 + main repo source code: complete review
- 22 analysis documents written for session 12

## Deliverables (12 sessions total)

Session 12: 22 new analysis files in `analysis/01_FORENSIC_EVIDENCE_INDEX.md`
through `22_FINAL_PROJECT_VERDICT.md`.

Session 11: 22 new analysis files in `analysis/01_SESSION11_GROUND_TRUTH.md`
through `22_FINAL_PROJECT_VERDICT.md`.

Session 10: 21 new analysis files in `analysis/01_SESSION10_GROUND_TRUTH.md`
through `21_HIGH_VALUE_NEXT_STEPS.md`.

Sessions 1-9: 50+ analysis files, APKs, source code, test scripts, captures.

## Home Assistant (v8)

La raccomandazione v7 ("solo sensori, niente fan.set_speed") è ritirata. L'integrazione
`home_assistant/custom_components/vortice_hrw/` (v0.2.0) fa così:

- **Fan**: controllo velocità 1-5, attivo. Invia il payload nel formato verificato in
  sessione 18 (`S<n>` + backslash + `r`), configurabile nelle opzioni.
- **Stato ottimistico** (`assumed_state`): il device non conferma i comandi remoti, quindi
  HA mostra l'ultima velocità inviata, corretta appena il device broadcasta un cambio
  locale (tasti, IR, sensori).
- **Select modalità**: presente ma **disattivata di default**, perché M da software non è
  ancora verificato. Si attiva a mano dal registro entità.
- **Spegnimento**: non esiste via mesh; `turn_off` porta a velocità 1 (come prima).
- Sensori: velocità, nodi mesh, node ID del device.

Nessuna entità di telemetria: il firmware non la espone.

## Final answer to the mission question

"Can this exact Vortice 12443 be controlled or monitored by software
over the existing Wi-Fi interface, including via any third-party app?"

- **CONTROLLED: SÌ per la velocità** (v8, test cieco con telecamera, sessione 18; audit in
  analysis/37). Modalità da verificare. Il "NO" di v7 si basava sull'assenza di eco, che
  non dimostra nulla: il device applica i comandi ricevuti senza ribroadcastarli.
- **MONITORED: PARTIAL** — current speed and mode are broadcast when
  changed physically. Mesh topology and mesh time are readable. Power-ON
  is detectable (S+M burst after silence). Power-OFF and standby are
  not detectable. No sensor telemetry exists in the firmware's mesh
  application layer.
- **THIRD-PARTY APP: NONE** — four Vortice-branded apps exist for
  other product lines; none target the HRW MONO EVO 12443. No
  third-party app was found via web search of APK mirrors, GitHub,
  GitLab, grep.app, forums, or Home Assistant community. The IoT
  counterpart of the HRW is the BRA.VO M (12164), which is a
  physically different product.

**v8: la mesh del Vortice 12443 è anche un canale di controllo per la velocità.** Chiunque
sia nel raggio del WiFi con la password di default (`12345678`, non modificabile secondo la
documentazione) può cambiarla: nessuna autenticazione a livello di nodo. Per la modalità
serve ancora il test di conferma.

[Testo v7 superato: "read-only state broadcast, not a control channel ... the device firmware
does not translate incoming S/M strings into motor commands".]

— End —
