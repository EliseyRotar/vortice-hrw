# PART M — MISSED-CAPABILITY REGISTER + CONSOLIDATED ADVERSARIAL REPORT

Date: 2026-09-30. Closes the PART A–M reopening campaign. Companion documents:
`26` (S/M contradiction), `27` (A–C docs), `28` (D–G), `29` (H mesh), `30` (I APKs),
`31` (J security), `32` (K auto functions), `33` (L state machine).
Labels: [PROVEN]/[CONFIRMED] · [STRONGLY SUPPORTED] · [HYPOTHESIS] · [UNKNOWN].

## M.1 Consolidated verdicts (adversarial, evidence-tied)

1. **Control via software (mesh): does NOT work — and now is not just "unverified" but
   affirmatively characterized.** Zero device responses to any inbound app message across
   10+ test scenarios; device never echoes, never relays, executes nothing; only outbound
   observable is change-driven `S<n>`/`M<n>` state broadcast. The old "EXPERIMENTALLY
   VERIFIED control" claim is REVOKED (`26`); read-only status is the working assumption
   for all planning. [PROVEN both directions]
2. **RS485 on 12443: absent from documentation** in every document where 12443 is the
   subject; RS485 was deliberately excised from WiFi manuals Jun→Oct 2024. Physical A/B
   terminals: still unverified — one tier-A photo settles it. [STRONGLY SUPPORTED /
   photo pending]
3. **No official app controls this product** — re-derived with fresh APK scans; four
   valid APKs (HRU RN, HRU Cordova, BRA.VO, MVHR) contain zero mesh-protocol identifiers;
   two extra "APKs" are HTML failed downloads. [PROVEN]
4. **Remote input (dry contact IN↔GND, ≤30 m, C-TEMP 12992 / C-HCS 12994 or any clean
   contact) = the one documented network-wide actuator** ("all connected fans"), keyboard
   lockout while active, gated by Auto Night. [STRONGLY SUPPORTED — docs]
5. **IR remote**: one-way, full-state push with resync semantics; button→mesh mapping
   fully verified from captures (SPEED→S1..S5, HEAT→M0, SUPPLY→M1, EXTRACTION→M2,
   NATURAL→M3; POWER/AUTO family/LIGHT → no traffic); wire protocol UNKNOWN (no IR
   capture exists, no published spec). [PROVEN mapping / UNKNOWN encoding]
6. **Mesh stack = stock painlessMesh v1.4.2** (tag v1.4.2, be52fd0): type table 4/5/6/8
   (+our 9), no type 7, no OTA types 10/11/12 ever seen, no encryption, stock
   nodeId→`10.77.99.1` addressing, subtree tracking of up to 18 clients, `root` never set.
   Vortice customization = SSID `VORTICE_HRW `, password `12345678    `, nodeId scheme.
   [PROVEN]
7. **Security posture: "local-only, display-grade channel behind a published key."** The
   only secret (WPA2 PSK) is printed in the manual and unchangeable; app layer has no
   auth; `from` spoofable; realistic worst case = state eavesdropping, HA-state spoofing,
   connection DoS — **never fan manipulation**. One refinement this pass: duplicate-
   nodeId handling closes the *incoming* connection, it does not evict the incumbent.
   [PROVEN/`31`]
8. **Auto functions are local-only state machines** whose network visibility was never
   observed (no auto event ever captured) — falsifiable predictions recorded (T7–T9).
   [docs STRONGLY SUPPORTED; wire HYPOTHESIS]
9. **Key corrections of the corpus this campaign** (applied to MAXIMUM_CAPABILITY_REPORT,
   FINAL_REPORT, RESEARCH_LOG sessions 2/9 + dashboard note, banners on 8 analysis files,
   session-24 bug wrap, two script headers): wire format is ONE backslash (`5c 72`);
   dashboard 19:35–19:45 "end-to-end" was self-capture (`from=305420112`); the four
   "device S3/S2" hits were our own spoofed sends. [PROVEN]

## M.2 Missed-capability register (the "u…" hunt, made explicit)

| lead | class | status | next move |
|---|---|---|---|
| Blind 5-min S1→S5 pattern test | falsifier | OPEN, free | human, 5 min (`26`) |
| Power-cycle restore w/ dashboard stopped | falsifier | OPEN, free | human |
| Steam/humidity → Auto HR% broadcast (`M2`+`S5`) | observation | OPEN, free | human (K-T1) |
| Light-sensor cover → Auto Night `S1` broadcast | observation | OPEN, free | human (K-T2) |
| IN↔GND dry-contact closure → network boost | actuation (documented) | OPEN, tier-C physical | human (K-T3), safe per docs |
| MASTER + unique SSID programming (`VOR_517B4D63` predicted) | documented, unexecuted | known since `07`, still pending | physical button sequence; user decision |
| Inbound protocol fuzz types **3 (TIME_DELAY), 7 (CONTROL)** | protocol surface | untested (safe candidates) | after Wi-Fi adapter restored |
| Inbound type 9 variants / nested msg / unknown JSON keys / dest-targeted | protocol surface | partially tested (grammar + targeted fuzz = no effect) | adapter restore |
| NODE_SYNC subtree spoof / time-sync t1,t2 games | protocol surface | untested | adapter restore; low value |
| Device TCP port sweep (only 5555 assumed) | surface | untested | nmap on 10.77.99.1 after adapter |
| Observe inbound type-10 OTA Announce | surface | never seen in any capture | passive watching only; **crafting types 11/12 forbidden** (firmware-write path) |
| IR protocol acquisition (Broadlink/ESP32 RX/phone) | capability | evaluation done (`28` §E–G) | buy ONLY if mesh control stays dead AND user wants IR control |
| Second HRW unit (multi-unit MASTER/SLAVE, even/odd, fan-out) | capability | structurally UNKNOWN | not testable under constraints (no 2nd unit) |
| RS485 A/B physical presence | interface | UNKNOWN | tier-A photo, mains OFF, 0 € |
| Filter/HR%/lux/temp network telemetry | capability | PROVEN absent from protocol | nothing to do — it does not exist |
| VorticeNET / service tooling | ecosystem | null results (prior sessions) | closed unless new lead |
| HA `custom_components/vortice_hrw` read-only refactor | integration | PENDING user confirmation | final deliverable task |
| Adapter #1 (Realtek post-BSOD) / adapter #2 (can't see Vortice SSID) | infra blocker | blocks ALL live tests | driver reinstall / adapter decision |

## M.3 Priority queue (respecting constraints: no purchase before proven need)

**Tier 0 — free, human, minutes:**
1. Blinded pattern test + power-cycle restore (kills or revives Claim A).
2. K-T1 steam test and K-T2 light test (auto-function observability).
**Tier 1 — free, physical, safe:**
3. Tier-A photo of terminal block (A/B question; mains OFF).
4. Optional: IN↔GND dry-contact test; MASTER+SSID sequence (documented button combos).
**Tier 2 — infra:**
5. Fix Realtek adapter (driver) → finish protocol fuzz (types 3/7), port sweep, passive
   OTA watch.
**Tier 3 — only if Tier 0–2 leave control dead AND user wants IR/HA breadth:**
6. ESP32 TX+RX IR kit (~€15) → capture IR protocol, build IR-based HA control.
**Never without explicit user approval:** anything soldered, opened beyond tier-A photo,
flashed, or sending OTA frames.

## M.4 File index of this campaign

`26_SM_CONTROL_CONTRADICTION.md` · `27_PARTA_B_C_DOCUMENTATION.md` ·
`28_PART_D_E_F_G.md` · `29_PART_H.md` · `30_PART_I.md` · `31_PART_J.md` ·
`32_PART_K.md` · `33_PART_L.md` · `34_PART_M.md` (this file) ·
new scripts `_extract_pdf_texts.py`, `_apply_correction_banners.py` ·
new artifacts `docs/pcb_1.247.000.210_hrw40_board.jpg`, figure renders/zooms,
manual text extractions · RESEARCH_LOG session 15 (A–G) + 16 (H–M).

## M.5 Bottom line

The campaign's adversarial re-opening **did not rescue the control claim — it explained
exactly why it failed** (spoofed sends misread as device echoes; dashboard
self-capture) and converted every "experimentally verified" into a labeled, falsifiable
statement. Maximum achievable today, software-only: **full observability of speed/mode
state in HA (read-only mesh), IR state correlation, and — if the human Tier-0/1 tests
agree — documented dry-contact actuation as the deliberate non-software control path.**
Everything else is now an explicitly registered open test rather than an implied
capability.
