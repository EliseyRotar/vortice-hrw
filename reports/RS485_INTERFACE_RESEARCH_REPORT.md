# RS485 WIRED-BUS ADVERSARIAL RESEARCH REPORT — VORTICE VORT HRW 30 MONO EVO HCS WiFi (12443)

**Session:** 14 (fresh adversarial investigation; sessions 1–13 = prior project)
**Date:** 2026-09-30
**Question:** Does the physical RS485 A/B bus exist on the WiFi hardware, and does it offer a larger
control/telemetry surface than the painlessMesh Wi-Fi interface?
**Constraints (verbatim):** software/WiFi-only preference; no ESP32/Arduino/Pi bridge, no relays,
no IR blaster, no hardware mod, no destructive OTA; allowed = Windows 11 PC, Wi-Fi adapter,
PowerShell, Python, web research; user does NOT own an RS485 adapter and would consider a cheap
plug-and-play one only if it unlocks real capability; one unit only; original IR remote available;
HA integration wanted with existing dashboard preserved; no permanent appliance modification;
**do NOT recommend buying an adapter until it is proven to unlock something.**
**Method (this session):** acquisition and text-diffing of 10 official PDFs, wiring-drawing
forensics, cross-edition phrase comparison, exhaustive web evidence search (protocol / reverse
engineering / community / service software / IR / teardown). **Zero physical actions performed.**

---

## 1. Evidence labels

| Label | Meaning |
|---|---|
| `[CONFIRMED — official documentation]` | Stated in a Vortice-published or official-distributor document; URL + page given |
| `[CONFIRMED — experiment]` | Reproduced in this project's live tests (sessions 1–12) |
| `[CONFIRMED — source code]` | Verified in downloaded source (painlessMesh v1.4.2) |
| `[CONFIRMED — artifact]` | Verified in a local file / PDF byte extraction this session |
| `[STRONG INFERENCE]` | Best explanation of two or more independent confirmed facts; not directly observed |
| `[WEAK INFERENCE]` | Plausible, single-thread evidence |
| `[UNKNOWN]` | Not answerable from documents/software; requires physical access |

Legacy labels (`DOCUMENTED`, `OBSERVED`, `INFERRED`, `EXPERIMENTALLY VERIFIED`) appear only when
quoting prior sessions. `PHYSICAL VORTICE ACTION REQUIRED` marks anything needing the user's hands.
**RS485 is never equated with Modbus without evidence; no baud rate, register map, address, or
function code is assumed anywhere in this report.**

## 2. Safety tiers

| Tier | Action | Required here? |
|---|---|---|
| **A** | Look at / photograph the terminal block **with mains OFF at the breaker** (terminal-cover screw only) | **Yes — one observation, §19** |
| B | Open the front cover / pull the unit from the flange | No |
| C | Remove the unit from the wall | No |
| D | Soldering, cutting, jumper wires | No |
| E | PCB exposure, test points | No |
| F | Probing live mains or live terminals | **No — forbidden** |
| G | Firmware flash / bootloader / chip-off | **No — forbidden** |

Mains warning: L/N carry 230 V whenever the breaker is on, even with the small terminal cover off.
Turn the circuit off for any tier-A inspection. If in doubt, photograph an identical display unit
in a shop instead — the observation is identical.

## 3. Subject and prior baseline (unchanged)

VORT HRW 30 MONO EVO HCS WiFi, article **12443**, 100 mm duct, ESP32 + painlessMesh v1.4.2,
softAP `VORTICE_HRW`, TCP/5555, app messages `S1–S5` / `M0–M3`.

Prior sessions established (sessions 9–12, verdict **D** `[CONFIRMED — experiment]`):
- **RX proven:** device broadcasts `S/M` on physical/IR state change (195 type-8 messages captured).
- **TX rejected:** 10+ test scenarios, full handshake, trusted nodeId, impersonation, JSON/binary
  wrappers → 0 device responses. The mesh is **read-only observation**, not control.
- **Telemetry: none** (6+ hours capture, 0 sensor values; humidity/temp/light never leave device).
- **Working control surfaces:** on-device buttons, IR remote (10 buttons mapped), dry-contact
  input (GND+IN).
- Session 13 concluded from **local documents only** that no local file mentions RS485 — correct
  for the local corpus, but it could not survey what Vortice publishes elsewhere.
  **This session is that missing survey.**

## 4. Document corpus examined (new this session)

| # | Document | Code / date | Pages | Scope | Source |
|---|---|---|---|---|---|
| W1 | WiFi manual (2021) | COD 5571.084.855, 08/07/2021 | 200 | HRW 30/40 **WiFi** + HCS | `https://en.ventilatory.net/media/catalog/product/data/manual-hrw-wifi.pdf` |
| W2 | WiFi manual (2023) | COD 5.671.084.412, 21/11/2023 | 200 | WiFi models | `https://www.vortice.it/media2/Matele/Italiano/Libretti_Istruzioni/01_IT_12444_Libretti_Istruzioni_5671084412__22-11-2023_182871.pdf` |
| W3 | WiFi manual (2025) | COD 5.671.084.685, 30/06/2025 | 240 | HRW 30/40/60 **WiFi** | `https://www.vortice.com/media2/Export/Inglese/Libretti_Istruzioni/70_EN_12443_Libretti_Istruzioni_5671084685__30-06-2025_190180.pdf` (linked from official EN 12443 page) |
| W4 | WiFi manual (2026, current) | COD 5.671.084.784, 27/05/2026 | 264 | HRW 30/40/60 **WiFi** | `https://www.vortice.it/media2/Matele/Italiano/Libretti_Istruzioni/01_IT_12443_Libretti_Istruzioni_5671084784___27-05-2026_193454.pdf` |
| N1 | Non-WiFi manual (2025) | COD 5.671.084.684, 31/07/2025 | 25 | HRW 30/40/60 **non-WiFi** | `https://cdn.myshoptet.com/usr/www.ventishop.cz/user/documents/upload/soubory_ke_stazeni/en_navod_k_pouziti_lokalni_rekuperace_vortice_vort_hrw_mono_evo_ventishop_cz.pdf` (official distributor mirror, byte-size verified 8,769,016) |
| N2 | Non-WiFi manual (2026, current) | COD 5.671.084.752, 16/01/2026 | 268–272 | HRW 30/40/60 **non-WiFi** | `https://www.vortice.it/media2/Matele/Italiano/Libretti_Istruzioni/01_IT_12434_Libretti_Istruzioni_5671084752___16-01-2026_192338.pdf` |
| C1 | **Combined manual (2022)** | COD 5.671.084.096, 22/09/2022 | 196 | HRW 60 **non-WiFi + WiFi** | `https://www.vortice.com/media2/Export/Inglese/Libretti_Istruzioni/70_EN_12431_Libretti_Istruzioni_5671084096__22-09-2022_177909.pdf` (WiFi 12432 variant `..._177910.pdf`) |
| D1 | Wiring drawing, non-WiFi | E960533A / 9.993.000.533, 13/05/2019 | 1 | linked from official 12436 page | `https://www.vortice.it/media2/Matele/Italiano/Schemi_collegamento/01_IT_12436_Schemi_collegamento_E960533A_156775.pdf` |
| D2 | Wiring drawing, WiFi | E960583B / 9.993.000.583, 15/07/2021 | 1 | linked from official 12441 / 12442 / **12443** / 12444 pages | `https://www.vortice.it/media2/Matele/Italiano/Schemi_collegamento/01_IT_12443_Schemi_collegamento_E960583B_172110.pdf` |
| B1 | SK range brochure (2021) | InDesign 07/10/2021 | 16 | full range | `https://www.czvzduchotechnika.cz/user/documents/upload/vortice-vort-hrw-decentralni-rekuperace.pdf` (mirror byte-size ≈ local copy) |
| B2 | EN range brochure (2025) | InDesign 20/01/2025 | 32 | full range | `https://www.czvzduchotechnika.cz/user/documents/upload/vortice-vort-hrw-evo.pdf` (= local `range_hrw_czvzduchotechnika.pdf`, same size 1,583,812) |
| B3 | EN range brochure (2022) | media ID 177689, 29/07/2022 | 28 | full range | local `docs/web_manuals/brochure_vort_mono_range_177689.pdf` (URL not persisted at download) |
| B4 | CZ range brochure (2025) | InDesign 10/07/2025 | 20 | full range | local `brochure_CZ_klimavex.pdf` (host `klimavex.cz`, distributor mirror; exact path not persisted) |
| B5 | MEV brochures | 175424 (2022), 188510 (2025) | 144 / 164 | MEV / HR lines | local copies |

Product pages (fetch-verified): IT `https://www.vortice.it/it/vmc_recupero_calore/recupero-calore-residenziale/decentralizzati-da-muro/12443` and `/12436`; EN `https://www.vortice.com/en/wet-and-dry-vacuum-cleaners/residencial-heat-recovery/wall-decentralized/12443` and `/12432`.

## 5. Evidence A — WiFi-only manuals contain no RS485 `[CONFIRMED — official documentation]`

Keyword sweep over full page text of every WiFi-only edition:

| Edition | `RS485` | `Modbus` | `A, B` | `Sync Bus` (leftover labels) |
|---|---|---|---|---|
| W1 (2021, 200 pp) | **1 page only — p56** (FR installation figure, leftover non-WiFi artwork) | 0 | 1 page (p56) | p32 (EN figure label) |
| W2 (2023, 200 pp) | 1 page (same FR leftover) | 0 | 1 page | EN label only |
| W3 (2025, 240 pp) | **0** | **0** | **0** | p35, p219, p222 (label leftovers) |
| W4 (2026, 264 pp) | **0** | **0** | **0** | p35, p216, p219 (label leftovers) |

- The only RS485 trace in W1/W2 is a **leftover French figure**; the same edition's FR terminal
  figure still labels the block `L N GND IN` only — the document is internally inconsistent.
  W4 (2026) has removed even that leftover.
- Terminal figures: non-WiFi artwork labels six positions `L N GND IN A B` with two leaders
  (`Remote Unit Sync BUS`, `Remote dry contact`); WiFi editions keep the **same block artwork**
  but label only `L N GND IN` and draw **no wires** from the last two positions.
- Programming wording: W1 EN p41 and W4 EN p43 both say exactly
  `To set the device as “WiFi Mesh” Master:` — never “RS485”.
- Inter-unit installation figure (W1 EN fig. 7): the link between UNIT 1 and UNIT 2 is labeled
  `WiFi Mesh Network`, not RS485.

**Conclusion:** every manual edition whose scope is WiFi-only documents no wired bus. The three
internal artifacts (EN/FI label translation, FR figure) are demonstrably leftovers of shared
artwork, not documentation of a feature.

## 6. Evidence B — Current non-WiFi manuals document RS485 **and say “Modbus”** `[CONFIRMED — official documentation]`

N1 (COD 684, 2025), p4, feature list:
> “**RS485 communication BUS to synchronize together pairs of devices.**”

N1, p4, general operating description:
> “To create a system of connected units, one unit must ALWAYS be set as MASTER, and the others as SLAVE. —
> **In the case of connecting multiple units via Modbus** in ‘natural ventilation’ or ‘heat recovery’ mode,
> to maintain balanced airflow, the number of units set as ‘even’ must be equal to the number of units set as ‘odd’.”

N1, p10, EN installation figure — inter-unit wiring explicitly drawn and labeled:
> `L, N   A, B    RS485    RS485    L, N   A, B    220-240V~50-60Hz`

(two units joined by an A/B RS485 pair).

N2 (COD 752, 2026): `RS485` on **40+ pages** (feature lists, natural ventilation, balance note,
master/slave programming) and the **same “via Modbus” sentence translated in all 11 language
sections** — EN p28, IT p4, FR p52, DE p77, ES p102, DA p126, HU p150, SK p175, ZH p199,
FI p223, PL p247 (272-page edition).

**So: the word “Modbus” does exist in current official HRW documentation — only in the non-WiFi
manuals, only in that one sentence, and with zero accompanying protocol parameters.**

## 7. Evidence C — The 2022 combined manual says RS485 applies to **WiFi models** — and is still served today `[CONFIRMED — official documentation]`

C1 (COD 096, scope = HRW 60 non-WiFi **and** HRW 60 WiFi):

p25, common features:
> “- **RS485 communication BUS to synchronize together pairs of devices.**
>  - Integrated WiFi module for synchronizing different units (**Mesh network, WiFi models only**)”

p33:
> “NATURAL VENTILATION — If the device is connected to one or more units **via RS485 communication
> bus, (or Mesh network, WiFi models only)** …”
> “Note 2: **The RS485 bus (or the WiFi module, WiFi models only)**, allows to balance the air flow rates …”

p36, programming:
> “To set the device as **“RS485 network master”, or Mesh Network master (WiFi models only)**:
>  • Press simultaneously the SPEED - MODE - FUNCTION buttons …” (identical button sequence in all editions)

Qualifier discipline: wherever a feature is WiFi-only, 096 writes “(WiFi models only)” —
**RS485 is never so qualified.** Reading: 096 presents RS485 as a range-wide feature that WiFi
models also carry. `[STRONG INFERENCE]`

**Not a dead link.** The official EN product page for the **WiFi** model 12432
(`…/wall-decentralized/12432`) currently lists, side by side:
- manual 096 (2022) — `…_5671084096__22-09-2022_177910.pdf`,
- manual 685 (2025) — zero RS485,
- manual 784 (2026) — zero RS485,
- wiring diagram **E960583B** — no A/B.

Vortice’s own product page for one WiFi SKU serves both conflicting documents simultaneously.
(The IT version of the same page now lists only 784 + E960583B.)

## 8. Evidence D — Wiring drawings, side by side `[CONFIRMED — official documentation]`

Rendered and compared (`docs/wire_nonwifi_12436.png`, `docs/wire_wifi_12443.png`,
PDFs `docs/wiring_12436_nonwifi_E960533A.pdf` + `docs/schemi_collegamento_12443.pdf`):

| | **D1 = E960533A** (non-WiFi) | **D2 = E960583B** (WiFi) |
|---|---|---|
| Title-block description | `VORT HRW 15-20` (2019) | `VORT MONO EVO WIFI` (2021) |
| First issue / current | 13/05/2019 | 02/04/2021 → **15/07/2021** |
| Linked from | official 12436 product page | official 12441 / 12442 / **12443** / 12444 pages |
| Terminal labels | **`L  N  GND  IN  A  B`** (6) | **`L  N  GND  IN`** (4) |
| Leaders | `LOW VOLTAGE / Remote Unit Sync BUS` (A,B) **+** `LOW VOLTAGE / Remote dry contact` (GND,IN) | `LOW VOLTAGE / Remote dry contact` (GND,IN) only |
| Block artwork | 6 screw positions | **same 6-position artwork — positions 5–6 unlabeled, no wires drawn** |

Honest caveats: D1’s title block says `VORT HRW 15-20` (a 2019 drawing reused on the 12436 page),
so it evidences Vortice’s non-WiFi terminal standard, not a dedicated 12436 drawing; and the
12434/12435/12437 non-WiFi EVO pages currently link **no** wiring diagram at all. Unambiguous:
**the only wiring document that exists for every WiFi SKU says L N GND IN — nothing else.**

## 9. Evidence E — Brochures and marketing `[CONFIRMED — official documentation]`

- B1 (SK, 2021), cover: the range communicates “**(cez RS485 alebo bezdrôtovo pomocou vlastnej
  Wi-Fi siete typu Mesh)**” — RS485 **or** wireless. Per-model lines: “**svorky pre prepojenie
  jednotiek cez RS485 komunikáciu (2-žilovým káblom)**” (terminals for inter-unit RS485 over
  2-wire cable) is attached **only to the non-WiFi model entries**; the separate section
  “Modely s označením Wi-Fi” says the mesh works “**bez potreby káblového prepojenia**” (no wiring).
- B4 (CZ, 2025): same structure (“díky RS485 nebo bezdrátově…”).
- B2 (EN, 2025, 32 pp) and B3 (EN, 2022, 28 pp): **zero `RS485`, zero `Modbus` in either** —
  the English range literature for the same products never mentions RS485.
- Official 12443 product page (IT): the mesh communicates between units “**senza ricorrere al
  tradizionale cablaggio**” (without traditional wiring); documentation section = 784 + E960583B
  + datasheet 474 only.
- B5 (MEV brochures): `RS485`/`ModBus` appear only on NETI / AVEL / PROMETEO / HRI-DH pages —
  **other product lines**; VORT MONO / HRW pages are clean (same for MEV IoT brochure 188510).

## 10. Evidence F — No protocol, reverse-engineering, firmware, or community artifact exists `[CONFIRMED — exhaustive search]`

Queries run this session and prior (sequential; DuckDuckGo hard rate-limited, searches issued one
per message): Vortice HRW RS485/Modbus reverse engineering; Arduino / ESPHome / Python libraries;
packet / frame / sniff captures; GitHub, grep.app, Reddit (r/homeassistant), HA community, patents,
BMS/PLC integration; `VORTICE_HRW` + HA/ESPhome; Italian serial/sniffing phrasings; firmware/OTA
binaries; YouTube teardowns and terminal-block photos; IR code databases (irdb, Broadlink, LIRC,
inDomus).

**Result: zero artifacts for HRW RS485.** The only technical crumbs online belong to other lines:
HR 300 NETI (RS485 at **19200 baud**) and AVEL D (Modbus function codes 01/03/04/15/16,
addresses 1–254). **Different products — recorded here explicitly so they are never transferred
to the HRW as assumptions.** `[UNKNOWN]` HRW baud, framing, addressing: no source anywhere states
them. No Vortice HRW firmware binary exists publicly either.

## 11. Evidence G — No service/installer software for HRW `[CONFIRMED — search]`

- **VorticeNET** (cloud remote configuration/diagnostics platform for installers) and
  **VORTICE MVHR** (Bluetooth: read parameters / change settings / schedules / firmware update)
  are documented for the **HRI PHANTOM BP IoT** and **MVHR** lines (VorticeNET pairing flow in
  HRI 200 PHANTOM BP IoT manual §8.1, pp. 82–84) — **not for HRW**.
- Prior sessions: 4 Vortice APKs statically analyzed (HRU v2.1.13, HRU v3.0.9, MVHR v1.2.7,
  BRA.VO v21.0.0) → **zero** HRW / 12443 / MONO_EVO references. No archived HRW service APK
  surfaced on APK mirrors or Internet Archive queries.
- HRW configuration is documented as **on-device button sequences only** (every edition).

## 12. Evidence H — The IR remote `[CONFIRMED — official documentation]` + `[OBSERVED — sessions 1–5]`

Documented remote surface (HCS, §10 in every edition): power, operating modes incl. natural
ventilation, 5 speeds, humidity threshold 60/75/90 (LCD shows 1–3 drops), Night mode, timed
boost, filter-status indication, full-state sync to the unit (“point the remote at the unit and
press a button”).
- The remote mirrors **exactly** the local control-panel functions. It adds **no telemetry**
  beyond its own LCD icons, and nothing the mesh does not already lack.
- Public IR code databases: **no Vortice HRW entries** (only the old HRW 20 RC remote,
  part 22693 — different generation). `[UNKNOWN]` carrier/protocol/codes would require a receiver
  and learning — no IR blaster allowed.

## 13. The conflict register (preserved, not papered over)

| # | Statement A | Statement B | Status |
|---|---|---|---|
| 1 | WiFi manuals W1–W4: no RS485 (0 hits in current editions) | Combined manual 096: RS485 common feature; programming wording “RS485 network master … (WiFi models only)” (p25/p33/p36) | **OPEN conflict** — both official, both currently served (096 still on the 12432 EN product page) |
| 2 | WiFi drawing D2: `L N GND IN` only | Non-WiFi drawing D1: `L N GND IN A B` + Sync-BUS leader | Consistent with different hardware **or** undocumented artwork reuse — D2 still draws 6 positions |
| 3 | SK/CZ brochures: RS485 **or** Wi-Fi; RS485 terminals attributed only to non-WiFi models | EN brochures: zero RS485 | Consistent with H1 (no RS485 on WiFi) |
| 4 | Non-WiFi N1/N2: “RS485 communication BUS” + “via Modbus” sentence | WiFi W4 p30: the **same** MASTER/SLAVE bullet with the “via Modbus” clause **deleted** (compare N2 EN p28) | **Deliberate divergence** `[STRONG INFERENCE]` |
| 5 | Product marketing: mesh “without traditional wiring” (12443 page) | 096 lists RS485 as unqualified common feature | OPEN conflict |

## 14. Three hypotheses for “does A/B exist on the user’s 12443?”

| | Hypothesis | Supporting | Against | Weight |
|---|---|---|---|---|
| **H1** | **No RS485 hardware** on WiFi units (block artwork reused; 096 stale) | All four WiFi manuals; D2 drawing; SK/CZ terminal attribution; EN brochures; product-page wording; “Modbus” clause deleted from WiFi edition | 096’s qualifier discipline; D2 still draws 6 positions | `[STRONG INFERENCE]` — best fit to current documentation |
| **H2** | **Terminals physically present but undocumented/disabled** (flange/block shared across variants) | D2’s 6-position artwork; 096; identical flange wording in all editions | No current document shows A/B for WiFi | `[WEAK INFERENCE]` |
| **H3** | **RS485 present AND active** on WiFi units, documented only in 2022 | 096 alone | §5, §9 and all current editions | `[WEAK INFERENCE]` |

**Documents and software cannot separate these.** Exactly one observation discriminates H1 from
H2/H3 — §19.

## 15. What RS485 would give even if it exists (documented ceiling)

Taking the non-WiFi/096 documentation at face value, the **entire documented function set** is:

- synchronize **sets of units** (one MASTER, rest SLAVE),
- **even/odd** unit assignment,
- **natural ventilation** mode (even = extraction, odd = intake),
- **airflow balancing** between intake and exhaust (requires an even number of units),
- cycle-time programming runs on the master,
- EMC constraint: control-port cables **< 7.5 m** (fig. EMC note), sensor input cable ≤ 30 m.

**Not documented anywhere for RS485:** telemetry (humidity, temperature, light, filter, alarms),
register maps, node addressing scheme, baud rate, framing, function codes, power/energy data.
The only “Modbus” evidence is the single “connecting multiple units via Modbus” sentence with
**zero parameters** `[CONFIRMED — official documentation]` — so even on non-WiFi models,
“RS485 carries some sync traffic” is confirmed while “it is Modbus RTU” remains `[UNKNOWN]`.
**RS485 ≠ Modbus without evidence, and neither is equated with extra capability here.**

## 16. Answer, part 1 — maximum capability with ZERO new hardware

Everything below uses only: the unit, its IR remote, its buttons, its dry-contact terminals, the
existing PC/Wi-Fi adapter, and software.

| Capability | How | Label |
|---|---|---|
| Read current **speed** (`S1–S5`) and **mode** (`M0–M3`) into HA/dashboard | join mesh as passive node; device broadcasts on every physical/IR change | `[CONFIRMED — experiment]` |
| Detect **power-ON** (S+M burst after silence), mesh topology, mesh time, node count, SSID/BSSID/IP | painlessMesh types 4/5/6 + observed bursts | `[CONFIRMED — experiment]` |
| **Full control** (power, 5 speeds, 4 modes, humidity threshold, Night, timed boost, filter reset, MASTER/SLAVE, EVEN/ODD, SSID) | IR remote + on-device button sequences (as today) | `[CONFIRMED — official documentation]` |
| Read threshold level / filter icon locally | remote LCD | `[CONFIRMED — official documentation]` |
| Automatic boost/stop from an external switch | dry contact GND+IN (closed → extraction at max, keyboard disabled); C TEMP / C HCS modules or equivalents ≤ 30 m | `[CONFIRMED — official documentation]` |
| HA integration preserving the existing dashboard | read-only sensors + documented local control; refactor `custom_components/vortice_hrw` to read-only per FINAL_REPORT v7 recommendation | `[CONFIRMED — experiment]` |
| Restore live testing after the post-BSOD adapter failure | reinstall/repair the Realtek RTL8188EU driver (pure software, no purchase) | `[STRONG INFERENCE]` |

**Hard ceiling (unchanged):** no sensor values over any channel, no remote control over any
channel, no configuration read/write, no energy data, no filter diagnostics, no OTA. The mesh
stays verdict **D (read-only)**. This session found **nothing** that raises this ceiling without
touching hardware — see §17.

## 17. Wi-Fi re-assessment — genuinely new avenues only (exhausted work not repeated)

Excluded as already exhausted: painlessMesh RE, TCP/5555 fuzzing, S1–S5/M0–M3 TX attempts,
master/slave/even-odd implications, HRU/BRA.VO APKs, outbound-port probes, grammar enumeration.

| # | New avenue | Status | Needs |
|---|---|---|---|
| 1 | Repair the post-BSOD Wi-Fi adapter (driver reinstall) | not done | software only |
| 2 | Capture the brief `ESP_7B4D63` boot softAP: beacon IEs, DHCP fingerprint | `[UNKNOWN]` — observed as a quirk, never profiled | adapter (existing) |
| 3 | Full TCP+UDP port sweep of 10.77.99.1 beyond 5555 (if prior captures show it was not done) | verify against `captures/` first | adapter (existing) |
| 4 | mDNS/SSDP/DHCP-option fingerprinting on the mesh subnet | `[UNKNOWN]` | adapter (existing) |
| 5 | 802.11 monitor-mode capture of mesh beacons/probes (vendor IEs) | partially covered in Phase 7 of old TODO — re-check before running | adapter with monitor mode |

None of 1–5 is expected to create control or telemetry (the application layer is source-proven
S/M-only), but 2–5 are the only **non-repeated** Wi-Fi questions left. All are software-only.

## 18. Answer, part 2 — what ONE cheap plug-and-play adapter could unlock

The adapter under discussion: a generic USB–RS485 dongle (CH340/FT232 + MAX485-style, ~5–15 EUR,
virtual COM port, driver install = plug-and-play).

**It is a measurement tool, not a capability.** What it would unlock depends entirely on §14:

| If reality is | The adapter unlocks | Expected value |
|---|---|---|
| **H1** (no A/B terminals — most likely) | **Nothing.** There is nowhere to connect. Purchase wasted. | Negative |
| **H2** (terminals present, inactive/undocumented) | Bus listening (noise/idle vs. traffic), scan of common bauds (4800/9600/19200/38400/115200) `[UNKNOWN — none documented]`, observation of any master poll emitted by the unit when set as MASTER. Converts `[UNKNOWN]` into `[CONFIRMED — experiment]` or a hard NULL. | Informational — resolves the question definitively |
| **H3** (RS485 active) | Same as H2 **plus** a real second control/telemetry path **if** frames are discoverable. Note: a Modbus FC-01/03/04 probe would be a **hypothesis test**, not an assumption — no HRW register map exists in any source, and one unit alone may emit nothing unless it is set as MASTER. | Potentially high, but speculative |

What the adapter **cannot** unlock under any hypothesis: documented telemetry (§15 shows none
exists), a known protocol (§10: none exists anywhere), firmware access (§11: none exists), or
any change to the verified read-only mesh.

**Decision rule:** the §19 terminal observation costs **0 EUR** and separates the table rows.
Therefore: **do not buy the adapter yet** — the constraint is satisfied only after the free check
shows A/B terminals. If A/B are absent, the RS485 question is closed for this unit and the
adapter stays unjustified.

## 19. VERDICT — the one question

**“What is the maximum capability with zero new hardware, and what could one cheap plug-and-play
adapter unlock?”**

**Zero new hardware (maximum, today):** a fully working read-only HA dashboard (speed, mode,
power-ON, mesh diagnostics) plus complete local control via the IR remote and buttons, plus
dry-contact/C-module automation — all `[CONFIRMED]`, with the mesh remaining strictly
**read-only (verdict D)**. No sensor telemetry, no remote control, no configuration exists on
any software channel, and this session's documentation survey found **no hidden wired surface
proven to exist on the WiFi unit**.

**The RS485 question itself:** Vortice’s official documentation is in open, currently-published
conflict — WiFi manuals/drawings/brochures say **no RS485** (§5, §8, §9), while the 2022 combined
manual says **RS485 is a range feature including WiFi models** and is still served on the WiFi
12432 product page (§7), and non-WiFi manuals say RS485 **and** “Modbus” (§6). The word “Modbus”
appears only in one parameter-less sentence (§15). Whether **your** 12443 physically carries A/B
terminals is `[UNKNOWN]` and cannot be settled by any amount of further software or web research.

**The adapter:** unlocks a real experiment **only if** A/B terminals physically exist; under the
most probable hypothesis (H1) it unlocks nothing and wastes money; under any hypothesis it
unlocks *evidence*, not guaranteed control — no protocol, baud, or register map exists anywhere
to exploit.

`PHYSICAL VORTICE ACTION REQUIRED` **(tier A, ~60 seconds, 0 EUR):** with the circuit breaker
off, remove the terminal-cover screw, photograph the terminal block, and count the positions /
read the silkscreen.
- **Four positions (`L N GND IN`) → H1 confirmed. RS485 closed. Adapter: do not buy. Max
  capability stays exactly at the zero-hardware ceiling above.**
- **Six positions or any `A/B` marking → H2/H3 alive. The ~10 EUR USB–RS485 adapter becomes the
  only software-adjacent path to test an undocumented bus, and is then justified** (listen first;
  never drive unknown lines; mains off while connecting).

