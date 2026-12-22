# PART K — AUTO-FUNCTION NETWORK EFFECTS

Date: 2026-09-30. Question: how do the automatic functions (Auto Night, Auto HR%,
Auto Comfort, boost, filter timer) interact with the network (mesh / remote input /
multi-unit coordination), per documents and per captures? Sources: official manual text
(`docs/manual_12443_EN_2026.pdf.txt`, EN section), `27` (remote input), `29` (app layer),
all `captures/` logs. Companion: `29`–`31`. Labels: [CONFIRMED] / [STRONG INFERENCE] /
[HYPOTHESIS] / [UNKNOWN].

## K.1 The auto functions as documented (EN manual, verbatim basis)

1. **Auto night** — "The ambient light sensor detects the presence or absence of ambient
   light … it allows or prevents both the switch to a speed higher than the minimum both
   the transition to boost speed **via remote input or HR% sensor**. Therefore, at night
   … the appliance switches to minimum speed preventing the switch to a speed higher than
   the minimum one. When the presence of daylight is detected again, the appliance returns
   to operate at the previously set speed…" [CONFIRMED docs]
   → **network effect: Auto Night GATES two other control surfaces** (dry-contact remote
   input and humidity boost) — a purely local function that suppresses network-originated
   actuation at night.
2. **Auto HR%** — "In case of presence of humidity beyond the alarm threshold (60%, 75%
   or 90% — the default value is 75%), it is automatically selected the extraction mode
   at maximum speed." [CONFIRMED docs] → local actuation = **mode M2 (extraction) +
   speed 5**, per the established code table (`REMOTE_TO_PROTOCOL_MATRIX`).
3. **Auto Comfort** — in recovery mode, fan-inversion period follows intake-air
   temperature (colder ⇒ shorter cycle). Purely local, no network statement.
   [CONFIRMED docs]
4. **Remote input 1** (§9/§10) — "With input contact 1 closed, **all the connected fans**
   work in extraction at maximum speed" + white EXTRACTION LED + LEDs 1–5; keyboard on
   the machine is disabled while active; release behavior tied to "20 seconds since the
   last key press". [CONFIRMED docs — `27` §B]
   → **the only documented actuation that is explicitly network-wide**: one dry contact
   drives *all connected fans* (on WiFi models the inter-unit transport is the mesh, since
   these manuals contain no RS485 — see `27` §A.3).
5. **Filter timer** — long-term timer (3/6/12 months) with daily increase for filter
   clogging control. Status is shown on the IR remote LCD / keys, **not** on the mesh:
   device-originated app traffic is exclusively `S<n>\r`/`M<n>\r` (`29` H.8).
   [CONFIRMED absence]
6. **Multi-unit coordination (documented)** — "To create a system of connected units, one
   unit must ALWAYS be set as MASTER, and the others as SLAVE"; for Natural ventilation /
   Heat recovery balanced airflow the count of "even" units must equal "odd" units; two
   separate networks need a unique SSID each (§9.1 WiFi Mesh). [CONFIRMED docs] On WiFi
   units (no RS485), this coordination can only ride the mesh. [STRONG INFERENCE]

## K.2 What the captures show about auto functions

- **All 40 device-originated `S/M` frames are accounted for by human (button/IR) action
  plus the 4 spoof-relay false positives** (`26`). No frame in the entire campaign was
  triggered by an automatic function — no humidity event, no light/night event, no
  comfort-cycle reversal ever appeared as spontaneous traffic. [CONFIRMED from
  `telemetry/app_messages.log` census]
- Consequence: **the network visibility of auto transitions is UNTESTED**, not
  "disproven". The device's broadcast behavior is change-driven (state announcement on
  every observed change), so the natural prediction is:
  - Auto HR% firing ⇒ broadcast **`M2\r` + `S5\r`** (extraction @ max);
  - Auto Night clamping at night ⇒ broadcast **`S1\r`** (return to min) and again the
    restored speed at dawn;
  - Auto Comfort inversion ⇒ **no** broadcast expected (speed/mode unchanged;
    inversion is internal — consistent with inversion happening during M0 recovery with
    no S/M change ever observed).
  [HYPOTHESIS — all three, falsifiable]
- The two unexplained `S1\r` frames (09/09 15:05:02, 15:06:15, IR series) remain dual-
  hypothesis: remote full-state sync **or** an automatic/boost-deactivation event
  (`26`/`29`). [HYPOTHESIS ×2]

## K.3 Interaction matrix (documented network effects of auto functions)

| auto function | acts locally | gates other surfaces | network-visible (documented) | observed on mesh |
|---|---|---|---|---|
| Auto Night | yes (min-speed clamp) | **blocks** boost via remote input AND via HR% at night; restores prior speed at daybreak | not stated | never captured |
| Auto HR% | yes (extraction max) | is itself gated by Auto Night | not stated | never captured |
| Auto Comfort | yes (cycle timing) | — | not stated | never captured |
| Remote input 1 (dry contact) | — | **disables local keyboard** while active | **"all the connected fans"** = network-wide | never captured (needs 2nd unit or contact closure) |
| Filter timer | yes (LED/remote LCD) | — | **no** — not in app traffic | confirmed absent |
| IR remote state push | yes | — | yes — causes the `S/M` announcements we *did* capture | confirmed (via human action) |

## K.4 What is structurally unknowable vs. testable

**Testable with existing hardware (free, human action required):**
- K-T1 **Steam/humidity test**: raise bathroom humidity past the configured threshold
  (default 75%) with the dashboard logger running → look for spontaneous `M2\r`/`S5\r`
  from the device. Predicts auto HR% visibility. [HUMAN ACTION REQUIRED]
- K-T2 **Light/night test**: cover the light sensor (or wait for nightfall) → look for
  spontaneous `S1\r` then restore. Predicts Auto Night visibility.
- K-T3 **Remote-input test**: close IN↔GND (documented clean-contact usage, low-voltage
  terminals, mains untouched) → predicted: mesh announces `M2`/`S5` and keyboard locks.
  With a single unit, "all connected fans" reduces to itself. [PHYSICAL VORTICE ACTION
  REQUIRED — safe per docs; tier-C]

**Structurally unknowable under the project constraints (no 2nd unit, no RS485 hardware):**
- Whether MASTER/SLAVE, even/odd balancing, and remote-input propagation actually
  exchange *additional* mesh message types between two HRW units (no such traffic can
  exist with one unit; all observed inter-node traffic is stock painlessMesh sync +
  S/M broadcasts). [UNKNOWN — recorded so no report ever claims multi-unit behavior as
  verified]

## K.5 Findings worth carrying to L (state machine) and M (missed capabilities)

1. Auto functions are **local state machines that only surface through the same S/M
   channel** as manual actions — the mesh protocol has no dedicated auto-function,
   telemetry, or status message family at all.
2. Auto Night is the one auto function that **modifies the authority of other control
   surfaces** (remote input + HR%) — must appear in the state machine as a gate
   condition, not just a mode.
3. Remote input is the only documented **network-wide actuator**; its mesh propagation
   is documented but empirically untested.
4. New concrete falsifiers (K-T1..T3) appended to the blinded-test queue from `26`.
