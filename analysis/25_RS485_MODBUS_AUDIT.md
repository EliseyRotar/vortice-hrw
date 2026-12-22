# 25 — RS485 / MODBUS AUDIT (HRW 12443) — REVISED WITH WEB EVIDENCE

**Date:** 2026-09-10 (original, local-docs-only) → **revised 2026-09-30 (session 14, web evidence)**
**Question:** Is the HRW's alleged RS485 interface actually Modbus RTU or a proprietary RS485
protocol — and does the WiFi 12443 even have it?
**Superseded by (in full):** `RS485_INTERFACE_RESEARCH_REPORT.md` (19 sections, session 14).
This file is kept as the local-corpus audit; its §7 verdict is corrected below.

## 1. Sources searched (original, local corpus)

| Source | Size | Status |
|--------|------|--------|
| `docs/manual_12443_EN_2026.pdf` (COD 5.671.084.784, 264 pp, 10 languages) | 54.3 MB | Text extracted, full keyword sweep + diagram rendering |
| `docs/schemi_collegamento_12443.pdf` (drawing E960583B, 9.993.000.583, 15/07/2021) | 1.1 MB | Text extracted + rendered |
| `analysis/manual_*.txt` extracts, all `analysis/*.md`, root `*.md` | — | Swept |
| 4 Vortice APKs (HRU v2.1.13, v3.0.9, MVHR v1.2.7, BRA.VO v21.0.0) | — | Swept (Modbus exists ONLY in MVHR/Plum code for OTHER products) |
| 2021 manual (COD 5571.084.855) | — | **was NOT present locally at the time** — see §10 |

## 2. Keyword results — WiFi manual 784 (264 pages, 10 languages)

| Term | Hits | Verdict (for the WiFi manual) |
|------|------|------|
| `RS485` / `RS-485` | **0** | ABSENT |
| `Modbus` | **0** | ABSENT |
| `baud` / `9600` / `19200` / `38400` / `115200` | **0** | ABSENT |
| `holding register` / `function code` / `slave address` | **0** | ABSENT |
| `A` / `B` (bus terminals) | **0** — terminals are `GND` and `IN` | ABSENT |
| `master`/`slave` | WiFi-Mesh **role** only (§9/§10) | not a bus address |
| `RTU`, `CRC` | 0 protocol hits (false positives inside words) | ABSENT |

Drawing E960583B: full low-voltage annotation = `LOW VOLTAGE / Remote dry contact`. No A/B.

## 3. The "Remote Unit Sync Bus" label — translation audit (unchanged)

Both wiring figures label the same `GND`+`IN` pair; wording varies by language:
**3 of 20 label instances say "Remote Unit Sync Bus"** (EN fig.6, FI fig.6, FI fig.18);
**17 of 20 say dry/clean/potential-free contact** — including every instance of the official
drawing E960583B. Functional documentation (§9.2 Remote I/O): contact **closed → extraction at
maximum speed, onboard keyboard disabled** — a binary switch input, no address/baud/frame.

## 4. Every documented electrical parameter (WiFi unit, unchanged)

| Parameter | Value | Source |
|-----------|-------|--------|
| Mains | 220–240 V~ 50–60 Hz via main bipolar switch | fig.6, E960583B |
| Terminal block | 6 positions drawn; **4 labeled**: `L N GND IN` (+2 unlabeled, no wires) | fig.6, E960583B |
| Low-voltage pair | `GND`+`IN`, class "LOW VOLTAGE", dry-contact input 1 | fig.6, §9.2 |
| Sensor modules | `C TEMP` / `C HCS` or equivalent, cable ≤ 30 m | §2.1 |
| Control-port cable (EMC) | < 7.5 m | fig.6 EMC note |
| Baud / bus levels / protocol / node address | **NOT DOCUMENTED (WiFi edition)** | — |

Note: `RS/UT` in the drawing title block = draftsman's initials, not a protocol.

## 5. What changed with session 14 (web evidence)

The original audit's implicit scope was "every Vortice document **in this project**". Session 14
acquired the documents that were missing and surveyed everything Vortice publishes:

1. **Non-WiFi manuals DO say RS485 — and DO say "Modbus":**
   - COD 5.671.084.684 (31/07/2025), p4: "RS485 communication BUS to synchronize together pairs
     of devices." + "In the case of connecting multiple units **via Modbus** in 'natural
     ventilation' or 'heat recovery' mode…" (EN installation figure p10 draws two units wired
     `A, B RS485`).
   - COD 5.671.084.752 (16/01/2026): RS485 on 40+ pages; the "via Modbus" sentence translated in
     **all 11 language sections** (EN p28, IT p4, FR p52, DE p77, ES p102, DA p126, HU p150,
     SK p175, ZH p199, FI p223, PL p247).
2. **The 2022 combined manual COD 5.671.084.096 (HRW 60 non-WiFi + WiFi) says RS485 applies to
   WiFi models:** p25 feature list; p33 "(or Mesh network, WiFi models only)" qualifiers **added
   only to the WiFi alternatives, never to RS485**; p36 `To set the device as "RS485 network
   master", or Mesh Network master (WiFi models only)`. This manual is **still served today** on
   the official EN product page of WiFi model 12432 (`..._5671084096__22-09-2022_177910.pdf`),
   alongside 685 (2025) and 784 (2026) which have zero RS485.
3. **All four WiFi-only manual editions (855/412/685/784) contain zero RS485** — except two
   leftover-artifact pages in 855/412 (FR installation figure p56; EN/FI figure labels), removed
   by 685/784. WiFi programming wording is `To set the device as "WiFi Mesh" Master` (855 EN p41,
   784 EN p43) — never "RS485".
4. **Wiring drawings side by side:** non-WiFi E960533A (linked from official 12436 page) labels
   `L N GND IN A B` with a `Remote Unit Sync BUS` leader; WiFi E960583B (linked from 12441/42/43/44)
   labels only `L N GND IN` — same 6-position block artwork, last two positions unwired.
5. **Brochures:** SK/CZ range brochures attribute "svorky … cez RS485" (RS485 terminals) **only to
   non-WiFi models**; EN range brochures (2022, 2025) contain **zero** RS485; MEV brochures show
   RS485/ModBus only for NETI/AVEL/PROMETEO/HRI — other lines.
6. **The WiFi manual's MASTER/SLAVE bullet is the non-WiFi one with the "via Modbus" clause
   deleted** (784 EN p30 vs 752 EN p28) — deliberate divergence `[STRONG INFERENCE]`.
7. **No protocol artifact exists anywhere:** reverse-engineering, GitHub/grep.app, Reddit, HA
   community, patents, service software (VorticeNET/VORTICE MVHR = HRI IoT/MVHR lines), IR code
   databases, firmware binaries — zero HRW RS485 traces.

## 6. Conflicts preserved (both sides official)

| WiFi documentation (855/412/685/784 + E960583B + brochures + product page) | Non-WiFi / combined documentation (684, 752, 096) |
|---|---|
| No RS485, terminals `L N GND IN`, "WiFi Mesh" master, "without traditional wiring" | "RS485 communication BUS", terminals `A B`, "RS485 network master", "via Modbus" sentence |

Both are currently published by Vortice. The 096 manual even serves the WiFi 12432 page today.
Full analysis with URLs: `RS485_INTERFACE_RESEARCH_REPORT.md` §13.

## 7. REVISED verdict

**Original (2026-09-10) verdict:** "premise UNSUPPORTED — no evidence of RS485 at all."
**Status: CORRECTED — it was correct only for the local corpus.**

- **Does the HRW range have RS485?** `[CONFIRMED — official documentation]` **YES** for non-WiFi
  models (684, 752, D1, SK/CZ brochures). **OPEN CONFLICT** for WiFi models: current WiFi docs
  say no; the 2022 combined manual (still served) says yes; nothing was ever withdrawn explicitly.
- **Does the word "Modbus" appear?** `[CONFIRMED — official documentation]` **YES** — one sentence,
  in the non-WiFi manuals only, with **zero** baud/address/register/function-code parameters.
  Equating it with a verified Modbus RTU implementation remains **unsupported**; so does denying
  it flatly. Status: `[UNKNOWN]`.
- **Does the physical WiFi 12443 carry A/B terminals?** `[UNKNOWN]` — cannot be resolved by any
  further document or software search; requires one tier-A observation (terminal block photo with
  mains off). See `RS485_INTERFACE_RESEARCH_REPORT.md` §14/§19.
- **Documented capability ceiling of that bus (where documented):** unit sync, master/slave,
  even/odd, natural ventilation, airflow balancing — **no telemetry, no registers** (report §15).
- The original audit's local facts (sections 1–4 above) remain valid and unchanged: the WiFi
  manual and drawing themselves say no RS485, and the only functional wiring documentation for
  the WiFi unit is the dry-contact input.

**Answer to the directive question (updated):** RS485 and the word "Modbus" both exist in
official HRW documentation, but only in the non-WiFi/combined editions, and Modbus is documented
as a phrase, never as a protocol. For the WiFi 12443 the documentation is in open conflict, the
protocol parameters are unknown from every source, and the physical presence of A/B terminals is
a single photograph away from being settled — after which the buy/don't-buy decision on a USB
RS485 adapter follows mechanically (report §18–§19).

## 8. Corrections applied to project documents

| File | Error | Correction |
|------|-------|-----------|
| This file, §7 (original) | "premise UNSUPPORTED — no evidence of RS485 at all" | Corrected in §7 above: RS485 is documented for the range; conflict for WiFi preserved |
| `MAXIMUM_CAPABILITY_REPORT.md` §1 | "no local document says RS485 or Modbus" | Rewritten: local WiFi docs say none; official non-WiFi/2022 docs do (with URL refs) |
| `VORTICE_VERSION_DIFFERENCES.md` | "There is NO evidence of RS485" absolute claim | Rewritten to scope the claim to WiFi-specific current docs + conflict note |
| `RESEARCH_LOG.md` session 13 entry | implied project-wide conclusion | Annotated; session 14 entry appended |
| (session 14 additions) | — | `RS485_INTERFACE_RESEARCH_REPORT.md`, drawings `docs/wire_*.png`, `docs/wiring_12436_nonwifi_E960533A.pdf`, renders `docs/render_684_p4.png` / `render_684_p10.png` |

## 9. Hardware-dependent questions (OUT OF SCOPE, require physical access)

- Do A/B positions physically exist on the 12443 terminal block? — `PHYSICAL VORTICE ACTION REQUIRED` (tier A)
- Voltage/current levels on `GND`/`IN`? Any data waveform? — requires powered measurement (tier F, forbidden here)
- What does the unlabeled fan-control output look like electrically? — not documented, tier E+
