# 27 — PARTS A+B+C: OFFICIAL DOCUMENTATION, REVISION CHRONOLOGY, REMOTE INPUT, RS485 ATTRIBUTION

**Date:** 2026-09-30. Method: full text extraction of 24 official/distributor PDFs
(`scripts/_extract_pdf_texts.py`, pymupdf), per-document keyword page-mapping, figure
renders, official site research. All claims labeled: [CONFIRMED official doc] /
[STRONG INFERENCE] / [WEAK INFERENCE] / [UNKNOWN]. Product family = VORT MONO
(decentralized heat recovery), our unit = **cod. 12443 VORT HRW 30 MONO EVO HCS WiFi**.

---

## PART A — DOCUMENT CORPUS + REVISION CHRONOLOGY

### A.1 Complete 12443-family document chronology (all dates from PDF covers, [CONFIRMED])

| Date | COD | Doc | Product | RS485 pages | Notes |
|---|---|---|---|---|---|
| 05/08/2020 | 5.571.084.252 | HRW manual (11 lang) | **non-WiFi HRW range** | 40 pages (core) | RS485 = "communication BUS to synchronize pairs"; Master/Slave/Even/Odd via RS485 menus |
| 08/07/2021 | 5.571.084.855 | HRW WiFi ventilatory | WiFi HRW | **1 page: FR p56 only** | leftover non-WiFi FR figure (A,B RS485 + "Remote dry contact") |
| 02/04/2021 → 15/07/2021 | E960583B (9.993.000.583) | Wiring drawing "VORT MONO EVO WIFI" | WiFi family | none | **L N GND IN** + "Remote dry Contact" — no A/B (`docs/schemi_collegamento_12443.pdf`) |
| 22/09/2022 | 5.671.084.096 | Combined manual "12431" (196 p) | 12431 family, WiFi+RS485 dual | 44 pages (core) | RS485 bus AND WiFi Mesh documented together; "Master di rete RS485 **o** Master di rete WiFi Mesh (solo modelli WiFi)" |
| 21/11/2023 | 5.671.084.412 | 12444 WiFi manual | 12444 (HRW40 HCS WiFi) | **1 page: FR p56 only** | same leftover |
| **10/06/2024** | 5.671.084.502 | 12443 manual (EN edition) | 12443 | **2 pages: FR p56 + p132(AR/ZH) only** | last revision still carrying the leftover RS485 pages |
| **21/10/2024** | 5.671.084.542 | 12443 manual | 12443 | **ZERO** | **RS485 leftovers removed between Jun–Oct 2024** |
| 22/10/2024 | 5.671.084.544 | 12434 manual | **non-WiFi 12434/36/35/37** | 50 pages (core) | terminals `L N GND IN A B` (dry contact AND RS485) |
| 30/06/2025 | 5.671.084.685 | 12443 manual | 12443 | ZERO | |
| 31/07/2025 | 5.671.084.684 | Ventishop manual | VENTISHOP (other line) | 5 pages (core) + **Modbus ×1** | RS485 core + one "via Modbus" sentence |
| 16/01/2026 | 5.671.084.752 | 12434 manual (2026) | non-WiFi 12434 family | 55 pages (core) + **Modbus ×9** | **Modbus language ADDED vs 2024 ed. (544: Modbus=0)** |
| **27/05/2026** | 5.671.084.784 | 12443 manual (11 lang) | **12443** | **ZERO** | current manual; `docs/manual_12443_EN_2026.pdf` |

Brochures/datasheets (all [CONFIRMED] documents, distributor tier for CZ/SK/MEV):
- `brochure_vort_mono_range_177689.pdf` (EN VORT MONO range): RS485 **zero** — WiFi = "local MESH network, no router needed".
- `brochure_CZ_klimavex` / `brochure_SK_12443_inspi`: "communication **either via RS485 or wirelessly via own Wi-Fi Mesh**" [range-level wording; different models within range — NOT an attribution of RS485 to 12443 specifically, WEAK for our unit].
- `brochure_mev_*` (MEV line catalogues): "ModBus protocol on **RS485 SLAVE mode**" — **different product line (MEV MVHR), must NOT be attributed to HRW 12443.**
- Datasheets: `5.671.084.474` (IT 12443), fastlec, aspirastore — RS485 zero.

### A.2 What changed between revisions (chronology narrative, [CONFIRMED] for document facts)
1. **2020–2023:** non-WiFi HRW manuals document RS485 as a core feature (pair sync,
   Master/Slave, Even/Odd balancing). WiFi manuals inherit the multilingual template whose
   FR (and AR/ZH) sections keep the non-WiFi wiring figure → pages with `A,B RS485` survive
   **only in far-language sections** of 855/412/502.
2. **Jun→Oct 2024:** Vortice cleaned the 12443 manual template — 502 (10/06/2024) still has
   the leftover RS485 pages; 542 (21/10/2024) has none. [STRONG INFERENCE: deliberate
   removal of misleading RS485 remnants from the WiFi manual.]
3. **2024→2026:** non-WiFi 12434 line gains Modbus documentation (544 → 752); Ventishop
   (684) documents RS485+Modbus. **The 12443 WiFi line never gains RS485/Modbus — zero in
   542/685/784.**
4. Remote I/O §9.2 ("clean contacts on remote input 1") is **stable in every WiFi
   revision** (855→412→502→542→685→784) — it is the real wired control interface of 12443.
5. Accessory/sensor wording drift found: product page/brochure says humidity threshold
   levels **50/65/80%**, manual 784 says **60/75/90% (default 75)** [documented conflict —
   manual (2026) is authoritative; product page text is 2015-era legacy].

### A.3 RS485 verdict by product code (PART C output, [CONFIRMED] per document)

| Product code | Family | RS485 documented? | Modbus documented? |
|---|---|---|---|
| **12443 (OUR UNIT)** HRW 30 HCS WiFi | WiFi | **NO** (only leftover FR/AR pages in ≤06/2024 eds., never IT/EN body) | NO |
| 12441/12442/12444/12432 WiFi siblings | WiFi | NO (412 = FR leftover only) | NO |
| 12434/12436/12435/12437 non-WiFi | non-WiFi | **YES** (544/752, core, terminal A B) | 752 (2026) YES; 544 (2024) NO |
| 12431 (096 combined, 2022) | mixed | YES + WiFi Mesh dual networking | NO |
| VENTISHOP 684 | ? | YES | YES (single sentence) |
| MEV line | other | YES (brochures, RS485 slave Modbus) | YES |
| **Terminal block of 12443** | | **L N GND IN — NO A/B** (drawing E960583B + manual fig.6 p35, zoomed: 7 cage positions, 4 labeled) | |

**Answer to "does RS485 apply to 12443":** NO in every official document where 12443 is the
subject [CONFIRMED for documents]. Physical A/B terminals on the actual unit = the only
remaining check (tier-A photo, mains off) — but the official figure now documents the WiFi
terminal block without A/B, raising the prior for H1 substantially [STRONG INFERENCE].

---

## PART B — REMOTE INPUT / C-TEMP / C-HCS (DOCS-FIRST ELECTRICAL)

### B.1 The input exists — official statements [CONFIRMED]
- Manual 784 §2.1 (EN p30): "**1 input suitable for remote connection with cable compatible
  with external modules VORTICE 'C TEMP' (temperature sensor) and 'C HCS' (humidity sensor)
  or equivalent. Cable length ≤30 m.**"
- Manual 784 §9.2 (EN p46 / IT p20, all revisions 2021–2026): "The connected device can be
  remotely controlled via **clean contacts** (contatti puliti / potentialfreien Kontakten /
  contactos libres de tensión / styki bezpotencjałowych) on **remote input 1**. **If the
  remote input is active, the keyboard on the machine is disabled.**"
- §9.2.1: "**With input contact 1 closed, all the connected fans work in extraction at
  maximum speed.** If 20 s since last key press have not elapsed: white EXTRACTION LED
  lights up; white LEDs 1–5 light up."
- fanselectionpro official page (12443): "Possibility of **enslavement to remote sensors
  C-TEMP and C-HCS** for automatic management of operating logic."
- Wiring figure (784 p35 fig.6, zoomed `docs/zoom_784_p35_fig6_terminal.png`): terminal
  block L N + **GND, IN** where the leader lines label the GND/IN pair as
  "**LOW VOLTAGE / Remote Unit Sync Bus**". HRW 40/60 figure (p38 fig.17) labels the same
  pair "**Remote dry Contact**". Drawing E960583B = L N GND IN.
- EMC note (same pages): "**the length of the cables connected to the control ports must be
  less than 7.5 m**" — [DOCUMENTED CONFLICT with the ≤30 m C-TEMP statement in §2.1 of the
  same manual; unreconciled → both recorded, flagged UNKNOWN which governs].

### B.2 What kind of signal (electrical model) [CONFIRMED for module side, UNKNOWN for input internal circuit]
- **C TEMP cod. 12992** (vortice.it product page 12992): mains module **220–240 V, IP20**,
  switch activates extractor when temperature exceeds threshold (external trimmer
  +10…+40 °C above setpoint), internal timer 3–20 min hold. **C HCS cod. 12994**: 220–240 V,
  activates at RH > 65%, also light-linked start (seconds after light on) + 3–20 min timer;
  catalogue: "**max applicable load 3 A**".
- Official wiring scheme **E960289A** (`docs/web_manuals/scheme_E960289A_*.pdf`, render
  saved): C-TEMP/C-PIR/C-SMOKE module = **mains supply L,N + SPDT dry contact terminals
  1/2/3** feeding the fan's control block. → The module's output to the HRW is a
  **potential-free contact**, matching the HRW's "clean contacts" wording.
- Therefore the C-TEMP→HRW interface = **1-bit: contact open/closed across IN↔GND
  (polarity/encoding UNKNOWN)**. No protocol, no analog value, no addressing. [CONFIRMED
  at docs level; the HRW input's internal voltage/pull-up = UNKNOWN — measurement would
  require live probing (tier F) — NOT attempted.]
- Behavior on close = **extract-at-max-speed override + local keyboard lock**. Open-state
  behavior (release) = not documented explicitly [UNKNOWN — likely restore + keyboard
  re-enable; needs observation].
- Note: "all the **connected** fans" + "Remote Unit Sync Bus" naming suggests the GND/IN
  pair may be **bussed in parallel across multiple units** (wired sync), so one sensor can
  drive the whole room [STRONG INFERENCE]. Whether mesh propagates a remote-input event to
  non-wired units = UNKNOWN (no capture shows it).

### B.3 Network effects of auto functions (feeds PART K)
- **Auto Night (light sensor, HCS only):** fixed SW light threshold (not user-adjustable);
  at "night" the unit is forced to minimum speed and **speed-ups via remote input or HR%
  sensor are forbidden**; on daylight return, previous speed resumes. [CONFIRMED manual §8]
- **Auto HR%:** RH > threshold (manual: 60/75/90%, default 75; legacy pages: 50/65/80%)
  → automatic extraction at max speed. [CONFIRMED, threshold values conflict]
- **Auto Comfort:** recovery-cycle timing shortened when intake air is too cold. [CONFIRMED]
- Mesh visibility of these transitions: sensor-triggered state changes DO broadcast S/M
  (proven: light-test 09/09 15:15:00 `S2`, 15:15:03 `S3` device-originated) [CONFIRMED capture].

### B.4 PART B answers (direct)
1. **Exist?** YES — official §2.1 + §9.2 in every WiFi manual revision. [CONFIRMED]
2. **Purpose?** Remote 1-bit override: closed → all connected fans extraction at max,
   local keyboard disabled while active; intended for C-TEMP/C-HCS or equivalent dry-contact
   sensors. [CONFIRMED]
3. **Electrical interface?** Potential-free (clean) contact on GND/IN pair, called "Remote
   Unit Sync Bus" / "Remote dry Contact"; module side = 230 V mains-powered SPDT contact
   (1/2/3). Internal input voltage/current = [UNKNOWN, no doc]. **No random voltages were
   assumed.**
4. **Simulation?** Possible in principle with any potential-free switch (relay, optocoupler,
   GPIO-driven transistor **with wetting-voltage caveat**: if the input needs a voltage to
   sense, a bare transistor may not suffice [UNKNOWN]) — 100% hardware-safety-safe to try
   ONLY as contact closure, mains off for wiring. Not attempted yet.
5. **30 m cable?** Documented ≤30 m (§2.1) vs ≤7.5 m control-port EMC note (fig.6) —
   conflict recorded; 30 m is the sensor-connection statement, 7.5 m the generic EMC line
   [likely 30 m governs the C-TEMP use-case; UNRESOLVED].
6. **Direct fan-speed control via this input?** NO — single fixed function (extract max).
   Speed selection via this input = NOT documented [UNKNOWN as executed, but no mechanism
   documented].
