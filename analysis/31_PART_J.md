# PART J — SECURITY / AUTHENTICATION VERIFICATION (second pass)

Date: 2026-09-30. Method: re-verification of the prior security claims
(`analysis/17_SECURITY_FINAL.md`, `12_SECURITY_FINDINGS`, `14_SECURITY_ANALYSIS`)
against (a) painlessMesh v1.4.2 source, (b) the official manual text in
`docs/manual_12443_EN_2026.pdf.txt`, (c) capture evidence. No live tests were run
(Wi-Fi adapter still down) — every line below is source-, document-, or capture-based.
Companion: `29` (PART H source pass). Labels: [CONFIRMED] / [STRONG INFERENCE] /
[HYPOTHESIS] / [UNKNOWN].

## J.1 Authentication inventory — what actually gates this device

| layer | mechanism | verdict |
|---|---|---|
| Wi-Fi | WPA2-PSK, key derived as PBKDF2-SHA1("12345678    ", "VORTICE_HRW ", 4096) — **12-byte fixed buffers** (4 trailing spaces / 1 trailing space) | [CONFIRMED — connect session v2_pw_pad12 + `NETWORK_STATE.md`] |
| Wi-Fi password secrecy | manual states default password `12345678` and **"cannot be changed"** (10-language manual, e.g. L792/L1911) | **the only secret is published in the official manual** [CONFIRMED docs] |
| Mesh membership (TCP/5555) | none — any associated client speaking the JSON framing is accepted (up to `MAX_CONN 10`) | [CONFIRMED — source `wifi.hpp`/`tcp.hpp` + our connections] |
| Identity uniqueness | `handleNodeSync()` closes a *new* connection whose nodeId is already routed (`router.hpp` L151–159: "already connected to %u. Closing the new connection"); also `validSubs` reject (L145–148) | [CONFIRMED source + session-11 capture: our test connection with the tracked id `0x12345678` was closed] — **anti-split-brain check, NOT authentication**: any unused id (e.g. `12345678`) joins freely [CONFIRMED] |
| Application layer | none. `from` is a caller-chosen u32; no secret, challenge, or allow-list anywhere in the library (`H.6`) | [CONFIRMED source + `impersonation/test.log`] |
| Input validation | only observed instance: time-sync `t0` plausibility (rejects 0 / 123456789, accepts plausible epoch) — `PROTOCOL_NOTES` + captures | [CONFIRMED] |

## J.2 Prior weakness table — re-verified status

| ID | prior claim | status this pass | evidence |
|---|---|---|---|
| W1 | hardcoded Wi-Fi password | **CONFIRMED + amplified**: not just hardcoded — *documented and unchangeable*, so the WPA2 "secret" is public knowledge; effective access = "anyone in RF who owns a manual" | manual text + connect session |
| W2 | no mesh authentication, anyone with PSK can join | CONFIRMED | `29` H.6; our joins |
| W3 | "forged S/M accepted (but ignored)" | CONFIRMED with wording fix: forged app messages are **delivered but not processed** — the device executes nothing (no handler side effects observed in 40+ sessions) | `26`; `29` H.8 |
| W4 | `from` not verified | CONFIRMED | spoof test |
| W5 | duplicate nodeId causes disconnect (DoS) | **REFINED**: the library closes the *incoming duplicate*, not the established node (`router.hpp` L151–159) — an attacker cannot evict a legit peer by spoofing its id; the observed session-11 close was our test node being rejected. Residual risk: stale-route lockout of a legitimate reconnect [HYPOTHESIS, untested] | source read this session |
| W6 | no rate limiting | CONFIRMED by absence in source (no rate limiter on accept/handle paths) | source grep |
| W7/W8 | full sniff; TCP 5555 open | CONFIRMED (plaintext JSON, `29` H.6; our sniffer) | captures |
| W9 | BSSID locally administered | CONFIRMED (`42:…` first octet; nodeId 0x517B4D63 = MAC bytes 51:7b:4d:63, consistent with `wifi.hpp` L234 derivation used for 10.77.99.1) | `29` H.5 |
| W10 | MAX_CONN=10 connection-flood DoS | CONFIRMED feasible in principle (10 slots, no auth) — deliberately NOT tested | source L51–55 config |

No prior security claim required correction; one refinement (W5) and one amplification
(W1: published password).

## J.3 What a fully-authenticated local attacker can and cannot do

Assume attacker knows the (published) PSK — trivial.

**Can [CONFIRMED feasible]:**
1. Associate, obtain `10.77.99.x`, join the mesh, be added to the device's subtree
   (device advertises its clients — `29` H.7).
2. Eavesdrop everything: state broadcasts (`S<n>`/`M<n>`), topology subtrees, time sync —
   on-air CCMP is irrelevant once the key is public. Confidentiality ≈ none against a
   local attacker.
3. **Inject fake state:** forge type-8 `from=<device>` `S3\r`/`M0\r`. Our dashboard/HA
   renders broadcasts by `from`, so HA state can be desynced cosmetically. No actuator
   consequence (device ignores inbound messages anyway — `26`).
4. DoS the control channel: occupy all 10 connection slots; spam broadcasts (no rate
   limits) — degrades *our* observability, not the fan.

**Cannot [CONFIRMED]:**
1. **Control the appliance.** Even with perfect credentials, every application-layer
   message type tried (types 8 and 9, full grammar + targeted fuzz, spoofed origins) got
   zero device responses; the device executes no inbound app message. The mesh is a
   *display* channel, not an *actuation* channel.
2. Kick an established legit peer by nodeId spoofing (J.1 — incoming duplicate is closed
   instead).
3. Redirect airflow via time-sync (t0 is plausibility-checked).

## J.4 Remaining untested/unknown security surfaces

- **OTA (types 10/11/12):** absent from all captures (`29` H.3). If Vortice ever enabled
  `initOTA()`, note that its gates (role + hardware + md5) are *integrity* checks, **not
  authentication** — a firmware-push attack would be possible for anyone on the AP.
  [HYPOTHESIS — observation-only test (watch for type-10 announces) is the safe next
  step; crafting type 11/12 is forbidden per safety rule.]
- Stale-route lockout (W5 residual) — requires live adapter [UNKNOWN].
- WPA3/PMF posture: WPA2-PSK/AES works, WPA3SAE attempt rejected in `auth_try.py`
  [CONFIRMED from script logs] — no transition-mode protection.
- Physical openings / debug ports: out of scope per constraints (tier-A photo still
  pending for A/B terminals).

## J.5 Synthesis

Security posture = **"local-only, display-grade channel behind a published key."** The
device's safety property — that software cannot actuate it — ironically *is* the security
boundary: the realistic worst case for a nearby attacker is surveillance of ventilation
state, spoofed telemetry into our HA, and DoS of the mesh, never fan manipulation. All
actuation remains physical/IR/dry-contact. This is consistent with, and now
source-verified against, `17_SECURITY_FINAL`.
