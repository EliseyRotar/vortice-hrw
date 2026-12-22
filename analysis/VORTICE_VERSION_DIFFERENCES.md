# VORTICE VERSION DIFFERENCES — 12443 documentation across years

Date: 2026-09-09 (session 5)
Method: comparison of official manuals + product pages across editions

## Manual editions found

| Edition | Code | Date | Pages | Languages |
|---------|------|------|-------|-----------|
| 2021 | COD. 5571.084.855 | 08/07/2021 | 56 | EN/DK |
| 2026 | COD. 5.671.084.784 | 27/05/2026 | 264 | IT/EN/FR/DE/ES/ZH/SK/DA/FI/PL |

## RH THRESHOLD DISCREPANCY (critical)

| Source | Thresholds | Default |
|--------|-----------|---------|
| 2021 manual (5571.084.855) | 60% / 75% / 90% | 90% (HIGH) |
| 2026 manual (5.671.084.784) | 60% / 75% / 90% | 75% (MED) |
| Current product page (vortice.it 12443) | 50% / 65% / 80% | not stated |
| fanselectionpro.vortice.com | 50% / 65% / 80% | not stated |

### Analysis

- The two official MANUALS agree: 60/75/90. Only the DEFAULT changed
  (90% in 2021 → 75% in 2026).
- The two WEBSITE sources agree: 50/65/80.
- The website values (50/65/80) appear in the fan-selection tool and the
  product page — likely a MARKETING/EDITORIAL error or a planned future
  firmware revision, since the actual instruction booklets (which ship
  with the product) consistently say 60/75/90.
- The user's physical unit: UNKNOWN which firmware generation. The
  remote LCD shows 1-3 water drops (LOW/MED/HIGH) without numeric values,
  so the physical unit cannot directly confirm the numbers.
- HYPOTHESIS: the 50/65/80 values belong to a NEWER hardware revision
  (2025-2026 production) not yet reflected in the printed manual, OR the
  website copy is simply wrong. The 2026 manual (May 2026) still says
  60/75/90, which argues for website error.

## Other documented differences

| Feature | 2021 manual | 2026 manual |
|---------|-------------|-------------|
| "Remote Unit Sync Bus" diagram label | YES (page 8, per session-5 notes; PDF not stored locally) | YES (EN fig.6 p.35, FI fig.6 p.216, FI fig.18 p.219 — prior claim "not mentioned" was WRONG) |
| Remote dry contact | YES | YES (Remote I/O section) |
| WiFi mesh | YES | YES |
| MASTER/SLAVE/EVEN/ODD | YES | YES |
| IR remote default state | recovery+autocomfort+autoHR+autonight ON, hum 90%, speed 5 | same but hum default 75% |
| Filter timer | 3/6/12 months | 3/6/12 months |
| Cycle time | 1-2 min (recovery inversion) | same |
| RS485 | No RS485 in WiFi editions of either year (855/412/685/784 — 0 hits except leftover FR p56 in 855/412) | same — 0 hits; but non-WiFi editions (684/752) and combined 096 document RS485 — see correction below (session 14) |

## "Remote Unit Sync Bus" label (corrected 2026-09-10, session 13)

The wiring diagrams label the low-voltage `GND`+`IN` terminal pair.
The label wording varies by translation: "Remote Unit Sync Bus"
(EN fig.6, FI fig.6+fig.18 — 3 of ~16 instances) vs. "dry/clean/
potential-free contact" (IT/FR/DE/ES/SK/DA — 13 instances), including
the official electrical drawing E960583B ("LOW VOLTAGE / Remote dry
contact"). The ONLY functional documentation (manual §9.2) describes a
clean-contact switch input: closed → extraction at max speed.

**CORRECTED 2026-09-30 (session 14, web evidence):** the absolute
claim above held only for the local corpus (the WiFi manual and
drawing). The official documentation set is in open conflict:

- WiFi-only manuals 855 (2021) / 412 (2023) / 685 (2025) /
  784 (2026): zero RS485/Modbus (only leftover artifacts in
  855/412: FR figure p56, EN/FI figure labels).
- Non-WiFi manuals 684 (2025) / 752 (2026): "RS485 communication
  BUS to synchronize together pairs of devices." + one sentence
  "connecting multiple units **via Modbus**" (11 languages in 752);
  684 p10 EN figure draws `A, B RS485` between two units.
- Combined manual 096 (2022, non-WiFi + WiFi): RS485 as an
  unqualified common feature (p25/p33/p36 — "(WiFi models only)"
  qualifiers added to mesh alternatives, never to RS485); still
  served today on the official WiFi 12432 product page.
- WiFi drawing E960583B: `L N GND IN` only (6-position artwork,
  last two unwired). Non-WiFi drawing E960533A: `L N GND IN A B`
  + "Remote Unit Sync BUS" leader (title block: VORT HRW 15-20).
- SK/CZ brochures attribute RS485 terminals only to non-WiFi
  models; EN brochures: zero RS485.

No baud/register/CRC/function-code evidence exists for the HRW
anywhere (all sources). Physical A/B presence on the user's 12443
= UNKNOWN (one tier-A terminal photo decides). Full audit:
`RS485_INTERFACE_RESEARCH_REPORT.md` + revised
`analysis/25_RS485_MODBUS_AUDIT.md`.

## Which documentation matches the user's unit?

- The user's unit broadcasts SSID VORTICE_HRW (default, never changed)
- The user's unit is a single unit (no second unit, no wired sync bus)
- The user's remote shows 3-drop humidity icons (LOW/MED/HIGH)
- The user's unit was purchased recently (2026)
- Most likely: 2026 manual applies (60/75/90, default 75%)
- The 50/65/80 website values remain UNKNOWN for the physical unit

## Conclusion

The 50/65/80 vs 60/75/90 discrepancy is most likely a WEBSITE
DOCUMENTATION ERROR (the printed manuals consistently say 60/75/90).
The default changed from 90% (2021) to 75% (2026) — a firmware revision
indicator. The user's unit is likely the 2026 generation (default 75%).
