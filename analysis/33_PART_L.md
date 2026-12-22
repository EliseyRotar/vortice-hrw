# PART L — STATE MACHINE (strict evidence labels)

Date: 2026-09-30. Purpose: one consolidated state machine for the VORT HRW 30 MONO EVO
HCS WiFi (12443) built strictly from verified material — every transition carries a
label. Supersedes informal mixing of "verified"/"confirmed" elsewhere; does NOT
contradict `26` (read-only verdict) — it *formalizes* it.
Labels: **PROVEN** = demonstrated by captures in this repo; **STRONGLY SUPPORTED** =
official docs + consistent with all captures; **HYPOTHESIS** = plausible, untested;
**UNKNOWN** = no evidence either way. Companion: `26`–`32`.

## L.1 Observation model (what can even be seen)

| channel | carries | never carries |
|---|---|---|
| Mesh type-8 broadcast FROM device | `S<n>\r` (speed 1–5), `M<n>\r` (mode 0–3) **on state change only** | filter, HR% value/threshold, lux, temperature, auto flags, acks, telemetry, heartbeat (no periodic app frames exist — 40/40 frames are event-driven) [PROVEN] |
| Mesh type-8 to device | our messages — **no effect, no response** [PROVEN] |
| Mesh types 4/5/6 | stock painlessMesh time/node sync, always running while a client is connected [PROVEN] |
| IR / physical buttons / remote input / auto functions | actuate locally; surface to mesh *only* as S/M changes [PROVEN for buttons/IR; HYPOTHESIS for auto] |
| IR remote LCD | mirrors remote's own state (one-way) [STRONGLY SUPPORTED] |

**Consequence:** the observable state vector is only `⟨power, mode, speed⟩` plus
connection-layer liveness. Everything else (auto flags, thresholds, filter, sensors) is
internal state that has *documented* behavior but *zero* wire visibility.

## L.2 State variables

| variable | domain | provenance |
|---|---|---|
| POWER | ON / STANDBY / off(mains) | PROVEN (physical tests; standby produces no traffic) |
| MODE | M0 recovery · M1 supply · M2 extraction · M3 natural ventilation | PROVEN (per-button IR captures, `REMOTE_TO_PROTOCOL_MATRIX` re-verified in `28` §F) |
| SPEED | S1…S5 | PROVEN |
| AUTO_NIGHT | enabled (default ON) / disabled — gates boosts at night | STRONGLY SUPPORTED (manual) |
| AUTO_HR | enabled (default ON), threshold 60/75/90 % (default 75) | STRONGLY SUPPORTED (manual; product page conflicts 50/65/80 — `27` §B) |
| AUTO_COMFORT | enabled (default ON) | STRONGLY SUPPORTED (manual) |
| REMOTE_IN | open / closed (closed ⇒ extraction max + keyboard lock, "all connected fans") | STRONGLY SUPPORTED (manual, `27`) |
| NET_ROLE | MASTER / SLAVE, EVEN / ODD (multi-unit) | STRONGLY SUPPORTED (manual); empirically untested — single unit [UNKNOWN as behavior] |
| FILTER | clean / clogging timer state (3/6/12 mo) | STRONGLY SUPPORTS local-only; never on mesh [PROVEN absence] |
| TIME | painlessMesh-synced clock (t0 validated) | PROVEN |

## L.3 Transition table (observable core)

| # | from → to | trigger | wire evidence | label |
|---|---|---|---|---|
| T1 | * → ⟨ON, m, s⟩ | mains power-up | after boot: device emits `S<n>\r` + `M<n>\r` restore pair | PROVEN |
| T2 | SPEED s → s′ | IR/panel SPEED press | `S<s′>\r` broadcast, immediate | PROVEN |
| T3 | MODE m → m′ | IR/panel mode press (HEAT RECOVERY→M0, SUPPLY→M1, EXTRACTION→M2, NATURAL→M3) | `M<m′>\r` broadcast | PROVEN |
| T4 | ON → STANDBY / STANDBY → ON | POWER (IR/panel) | **no** mesh traffic | PROVEN ("no traffic") |
| T5 | any → same | any software (mesh) S/M/type-9 message | none — ignored | PROVEN (40+ sessions, `26`) |
| T6 | any → same | remote-input closure (predicted `M2`+`S5`, keyboard lock) | never captured | STRONGLY SUPPORTED (docs) / wire behavior HYPOTHESIS |
| T7 | speed → S1 at night; restore by day | Auto Night | never captured | STRONGLY SUPPORTED (docs) / HYPOTHESIS (broadcast) |
| T8 | → M2+S5 on humidity > threshold | Auto HR% | never captured | STRONGLY SUPPORTED (docs) / HYPOTHESIS (broadcast) |
| T9 | recovery cycle inversion internal | Auto Comfort (temp-based) | never captured, no S/M expected | STRONGLY SUPPORTED (docs) / HYPOTHESIS ("no broadcast") |
| T10 | any user action while REMOTE_IN=closed | IR/panel input | keyboard disabled (local) | STRONGLY SUPPORTED (docs) |
| T11 | speed above min blocked at night via remote input/HR% | Auto Night gate | never captured | STRONGLY SUPPORTED (docs) |
| T12 | STANDBY/ON state per IR remote's own LCD | IR power + remote state-push sync | no frames; remote is one-way | STRONGLY SUPPORTED (docs, `28` §E) |

## L.4 Network/session state machine (painlessMesh layer, PROVEN in `29`)

```
mains on ──► softAP "VORTICE_HRW " up, IP 10.77.99.1 (= stock fn of nodeId 0x517B4D63)
      │        TCP/5555 listening, WPA2-PSK "12345678    " (published, fixed)
      ▼
client associates ──► accept (≤10) ──► NODE_SYNC exchange (device adds client to subs[])
      ▼                                TIME_SYNC every ~1 min (t0 plausibility-checked)
app phase: device broadcasts S/M ONLY on local state change; ignores all inbound app msgs;
           duplicate nodeId on new conn ⇒ NEW conn closed (router.hpp L151-159)
      ▼
mains off / disconnect ──► subtree churn tracked; nodeId NOT forgotten immediately
           (0x12345678 tracked 2+ days; duplicate reconnect rejected) [PROVEN session 11]
```

## L.5 Explicit anti-claims (states/transitions NO report may assert)

1. Do NOT mark any software-originated control transition as possible — L3-T5 is PROVEN
   *negative*. [from `26`]
2. Do NOT claim auto-function wire behavior (T7–T9) as observed — zero auto events ever
   captured.
3. Do NOT claim multi-unit MASTER/SLAVE, even/odd balancing, or remote-input fan-out
   across units — untestable with one unit [UNKNOWN].
4. Do NOT claim filter/HR%/lux/temperature states are network-observable [PROVEN absent].
5. Do NOT claim OTA states (types 10/11/12) exist in firmware — never observed
   [UNKNOWN + safety rule].
6. Do NOT claim IR frame structure (carrier/encoding) — no IR capture exists [UNKNOWN,
   `28` §E].
7. Do NOT resurrect "device echoes/responds to app messages" in any form — the four
   "device S3" hits were our own spoofed sends [PROVEN, `26`].

## L.6 Open falsifiers that would rewrite specific cells

| test | cell affected | predicted outcome |
|---|---|---|
| blinded S1→S5 pattern (5 min) | T5 | 0 device frames (read-only holds) — a *single* device-originated non-S/M response or S/M echo flips verdict A back open (`26`) |
| steam/humidity (K-T1) | T8 | `M2\r`+`S5\r` appear spontaneously |
| light-sensor cover / nightfall (K-T2) | T7 | spontaneous `S1\r`, then restore |
| IN↔GND closure (K-T3) | T6 | `M2\r`/`S5\r` + keyboard lock |
| power-cycle restore observation (dashboard stopped) | T1 | S+M pair recurs from device alone |
