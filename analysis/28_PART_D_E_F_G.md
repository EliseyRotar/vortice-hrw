# PART D / E / F / G — PCB PHOTOS, IR PROTOCOL, IR↔MESH CORRELATION, IR-AS-HA OPTIONS

Date: 2026-09-30. Scope: follow-up adversarial investigation after `26_SM_CONTROL_CONTRADICTION.md`
and `27_PARTA_B_C_DOCUMENTATION.md`. Evidence labels: [CONFIRMED] / [STRONG INFERENCE] /
[WEAK INFERENCE] / [HYPOTHESIS] / [UNKNOWN]. No hardware was purchased, probed, or modified.

---

## PART D — PCB / INTERNAL PHOTOS (possibility evidence only)

### D.1 What was found

| Source | Item | Evidence |
|---|---|---|
| filtrocappa.it product 1333 | **SCHEDA ELETTRONICA … VORT HRW 40 12437, part 1.247.000.210**, €170 | page + photo |
| filtrocappa.it remote listing | remote part **1.662.000.089** compatibility explicitly lists **12443** (also 12444/12436/12432/12442) | listing text |
| filtrocappa.it category 50 (Schede elettroniche Vortice, full enumeration) | **only ONE HRW board exists** in the shop — no WiFi-variant board listing, no second HRW photo | category scrape |
| Downloaded artifact | `docs/pcb_1.247.000.210_hrw40_board.jpg` (1500×1500, 175 KB, og:image) | file on disk |

No teardown photos, service-manual board drawings, or ESP32-module photos for 12443 were
found in any search session (this session and prior). Public PCB imagery for **our WiFi unit
does not exist** as far as research can reach.

### D.2 What the photo actually shows — read from the image only

Board: curved ("boomerang") 2-layer FR4 front panel, Pb-free marking. Silkscreen + sticker:

```
1.247.000.210   SW 980.145
EC2206/3 DB Rev.00     Board 806     Sett. 23/21
```

Visible components [CONFIRMED as photo content]:

- 1× QFP MCU (centre, U2-position area) — the UI/decision MCU;
- 1× SOIC-8 (U8) — EEPROM/driver-class part;
- **3× tactile switches** (SW1 + 2 more, upper right) — matches the on-unit button set;
- **8× LEDs** (LED1–LED8 + resistor arrays R11–R22) — the status/speed indicator row;
- TVS2 suppression diode, U5 2-pin black component (buzzer or board connector);
- mounting holes, stitching vias, connector pads at lower left;
- **NO** ESP32 / Wi-Fi module, **NO** IR receiver, **NO** screw terminal block,
  **NO** mains wiring parts visible.

### D.3 Inferences (and their limits)

- The photographed board is the **control/UX board of the non-WiFi HCS 12437**.
  [CONFIRMED for that product — the listing title says 12437.]
- Our 12443 = same family front panel **plus** a Wi-Fi module (ESP32-class, per established
  mesh evidence) either on a board variant or a daughter module. [WEAK INFERENCE — the
  WiFi variant board is not publicly pictured; existence of a separate UX board for 12443
  is not proven.]
- The manual's terminal block (L N GND IN, fig.6 p35) is **not on this board** — it must sit
  on the mains/power board, for which **no photo exists**. [STRONG INFERENCE]
- **Consequence for the standing A/B question:** this photo does NOT answer it. The physical
  RS485 A/B presence test on our unit remains open: tier-A photo of the real terminal block
  with mains OFF, 0 EUR. [PHYSICAL VORTICE ACTION REQUIRED]
- Photo is a vendor marketing image of a genuine spare part — legitimate possibility-level
  evidence about board family/layout, never about our specific unit's internals.

---

## PART E — IR PROTOCOL RESEARCH

### E.1 Documentation search result: nothing published

Targeted searches (LIRC/IRDB/remote-code databases, "Vortice" + IR/NEC/protocol, vendor
sites, manuals corpus) return **zero** IR protocol specifications for the HRW remote:
no carrier frequency, no encoding (NEC/RC5/etc.), no key codes, no raw timings. Official
manuals only describe *function* (section 10 "IR remote control (HCS models only)") and the
remote's LCD/state behavior. Conclusion: **protocol = UNKNOWN [CONFIRMED as "not published"**].

### E.2 What IS known about the remote (docs + local captures)

- Remote is **one-way** ("monodirezionale", 12443 product page) — no IR feedback path to
  the remote's LCD other than its own mirrored state. [CONFIRMED docs]
- **Full-state semantics:** "The remote control transmits its default state to the device
  and the product updates its state accordingly; if states do not synchronize, point the
  remote at the appliance and press a button to activate the synchronization." [CONFIRMED
  docs — manuals 784/855/ventishop/manuals.plus all identical wording.] This explains the
  observed **S+M restore pair after power-cycle**: remote pushes its whole state, device
  adopts it (or the device re-announces) — consistent with the 05/09 and 09/09 restore
  captures in `RESEARCH_LOG`.
- Remote functions: on/off, 4–5 modes, 5 speeds, RH threshold (3 levels), Night mode,
  filter status display, backlight (10 s), LCD, battery-low icon, rear reset hole.
  [CONFIRMED docs]
- Likely carrier 38 kHz + NEC-class frame [HYPOTHESIS — plausible for this appliance class,
  **unverified: no IR frame was ever captured**; there is no IR receiver in our setup].

### E.3 Acquisition paths if protocol capture becomes necessary (evaluation only)

1. Learn-and-replay TX without ever decoding: Broadlink/ESP32/IRremoteESP8266 learning
   receivers can store raw frames — HA control possible **without** knowing the protocol.
2. Capture with a TSOP-style receiver + logic capture (ESP32, `IRremoteESP8266`) → decode
   offline; also settles E.2's 38 kHz hypothesis.
3. Android IR-blaster phone (user's, partially broken): most blasters are TX-only, so this
   path is unreliable for capture.
No purchase is recommended yet (see G.4 decision order).

---

## PART F — IR ↔ MESH CORRELATION (verified from raw captures)

Method: per-button statements in `analysis/REMOTE_TO_PROTOCOL_MATRIX.md` re-checked against
raw evidence: `captures/ir-session*/app_messages.log`, `captures/light-test/*`,
`captures/physical-test/physical_test.log`, `captures/physical/physical2.log`, plus
`RESEARCH_LOG` sessions 2 (09/09 IR series, L285–360) and the byte-codepoint raw logs.
Matrix claims are consistent with the captures. [CONFIRMED where a single press → immediate
single mesh line in a controlled session.]

| Remote button / action | Mesh traffic observed | Evidence | Label |
|---|---|---|---|
| FAN SPEED | `S1`…`S5` (one per press, cycling) | session 2 cycles; light-test | [CONFIRMED] |
| HEAT RECOVERY | `M0` | session 2 | [CONFIRMED] |
| AIR SUPPLY | `M1` | session 2 | [CONFIRMED] |
| EXTRACTION | `M2` | session 2, 15:03:35 | [CONFIRMED] |
| NATURAL VENTILATION | `M3` | session 2 | [CONFIRMED] |
| POWER | none | controlled test — power handled locally/offline | [CONFIRMED as "no traffic"] |
| AUTO NIGHT / TIMED BOOST / AUTO COMFORT / RH THRESHOLD | none | controlled test | [CONFIRMED as "no traffic"] |
| LIGHT OFF / ON (remote's light key, controlled) | none | `captures/light-test` | [CONFIRMED as "no traffic"] |
| Standby (unit off) | none | session 2 | [CONFIRMED] |
| Mains power-cycle of unit | `S<n>` + `M<n>` restore pair | physical tests 05/09, 09/09 | [CONFIRMED] |
| Unexplained `S1` bursts | — | 09/09 15:05:02 and 15:06:15 during IR series | [HYPOTHESIS] remote full-state sync (state-push semantics, E.2) or boost deactivation; not attributable from logs alone |

Caveats: no IR frames were ever captured, so correlation is *human-action-log* based —
strong in single-press controlled sessions (session 2), weak/anecdotal for the 05/09
sessions. **This table documents what the REMOTE does to mesh, not what mesh sends do to the
unit** — the control direction remains unverified (see 26, verdict).

---

## PART G — IR-AS-HOME-AUTOMATION OPTIONS (evaluation; no purchase)

Constraint check: IR is only one of four proven control surfaces (physical buttons, IR
remote, dry-contact remote input GND/IN, mesh). Mesh control is *unverified*, so IR is the
leading software-only fallback for HA actuation.

| Option | Cost | TX | RX (capture) | HA integration | Verdict |
|---|---|---|---|---|---|
| User's Android IR phone | €0 | yes (app DBs need our protocol) | rare/unreliable | manual | fallback only; device partially broken |
| Broadlink RM4 mini | ~€35 | yes, learning | yes (RM4 mini learns) | native HA Broadlink | good, but purchase deferred |
| ESP8266/ESP32 + IR LED (`IRremoteESP8266`) | ~€10–15 | yes | needs receiver part | native (ESPHome/HACS) | best cost/flexibility **if** needed |
| ESP32 + TSOP receiver + TX LED | ~€15 | yes | **yes — solves PART E** | native | recommended *if* mesh control fails |
| LIRC + USB IR | ~€20 | yes | yes | bridge needed | heavier; Windows-hosted |

G.4 **Decision order (no hardware before this):**
1. Run the free falsifiers from 26: blinded 5-min pattern test (S1→S5, watch the unit) or
   power-cycle restore observation with dashboard stopped. If software control is
   confirmed → **no IR hardware needed at all**.
2. Only if mesh stays read-only: buy the ESP32 TX+RX kit (~€15, plug-and-play) → capture the
   protocol (closes PART E), build HA IR control, keep learning-based replay as plan B.
3. Note for whichever path: because the remote is a **state-push** device (E.2), HA sends
   should push complete state frames, not momentary "press" frames, to avoid the
   desync/resync loop the manual documents.

---

## Cross-cutting findings this session

1. **Threshold documentation conflict sharpened:** the official vortice.com **12443** page
   states boost-RH thresholds "50%, 65% and 80%" (same values as legacy datasheets), while
   manual 784 and the official **12432** page state "60%, 75%, 90%" (manual default 75%,
   remote default 90%). Conflict is now *official page vs official manual for the same
   unit*. Manual = [CONFIRMED] as our reference; page copy = [WEAK]. Recorded in 27 §B.
2. **Wired-remote precedent (different line, do not attribute):** VORT HRW 20 MONO RC
   (11635) + wired control unit 22693 / HRW RCD D 21145 / RF remote 22464 control up to
   4–6 units with on/off, 5 speeds, mode select — proves Vortice ships *wired remote panels*
   elsewhere, but **nothing for the HRW MONO EVO line**; not usable for 12443. [CONFIRMED
   as "exists for other lines only"]
3. Remote part **1.662.000.089** fits 12443 [CONFIRMED listing] — useful if a second remote
   is ever needed; irrelevant to protocol (still UNKNOWN).

## Status vs plan

- A, B, C: done — `27_PARTA_B_C_DOCUMENTATION.md`.
- D: done at research level (photo obtained, limits documented; physical A/B check still
  open and still the only way to settle RS485 on our unit).
- E: done at research level (protocol UNKNOWN, acquisition paths listed).
- F: done and verified against raw captures (table above).
- G: done as evaluation with an explicit no-purchase decision order.
- Next: H (painlessMesh v1.4.2 second-pass), I (APK second-pass), J (security), K (auto
  functions), L (state machine), M (missed capabilities + consolidated report).
