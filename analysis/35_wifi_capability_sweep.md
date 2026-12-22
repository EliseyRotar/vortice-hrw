# PART N — WiFi CAPABILITY SWEEP + CONTROL-SURFACE EXPANSION (overnight, read-only)

Date: 2026-09-30/10-01 (session 17). Conducted under user directive: user asleep →
**no actuator sends (no S/M, no type 7, no OTA types, nothing altering fan/mode), no UAC.**
All tests read-only or research. Companion docs: `26`..`34` (campaign A–M), this = N.
Labels: [CONFIRMED]/[STRONG INFERENCE]/[WEAK INFERENCE]/[UNKNOWN]. Evidence in
`captures/nmap/`, `captures/session16-baseline/`, `captures/link_watch.log`.

## N.1 Full TCP sweep — verdict: exactly one service

Complete 1–65535 SYN sweep of 10.77.99.1 in 4 detached chunks (nmap 7.80, -sS -Pn -T4
--max-retries 2) + verification pass:

| range | pass 1 | verification pass 2 |
|---|---|---|
| 1–16384 | **5555 open**; 5 "filtered" (3196,3348,4238,6697,8986) | all 23 named "filtered" ports from pass 1+2+4 → **closed** (`pass2_named_reprobe.txt`, 3.06 s) |
| 16385–32768 | 9 "filtered" (20482,21849,21948,22924,23524,26690,27040,29870,32188) | ↑ included in named reprobe → closed |
| 32769–49152 | 0 open, 100 unnamed "filtered" | full re-scan `--max-retries 3` → **all 16384 closed** (`pass2_chunk3_range.txt`, 216.6 s) |
| 49153–65535 | 9 "filtered" (50554,52427,53130,55372,60896,61398,64091,64147,64782) | ↑ named reprobe → closed |

Verdict: **TCP/5555 (painlessMesh) is the only open TCP port.** Every "filtered" state
was a transient loss artifact — random port spread, all confirmed closed on retry. Two
"0 hosts up" blips during pass 2 (23:03:53, 23:09:53) = momentary WiFi association drops
(watchdog log corroborates ping FAIL at 23:07:40), not host death (t0 monotonic through
the whole night). [CONFIRMED]

## N.2 Targeted UDP — verdict: no responsive service

`-sU` on 15 ports (`udp_targeted.txt`): **definitively closed via ICMP unreachable**:
68, 111, 123(NTP), 137, 514, 1900(SSDP/UPnP), 4500. **Silent (open|filtered)**: 53, 67,
138, 161, 500, 623, 5353(mDNS), 5355. The silent set = lwIP simply not answering (ESP32
does not send ICMP unreachable for non-listening UDP sockets in this build); mDNS silence
matches stock painlessMesh (no zeroconf), SSDP/NTP absence removes local discovery/cloud
time paths. DHCP(67) silence also matches our earlier observation that the softAP never
answered DHCP when associated (APIPA fallback). Net: **no UDP control/discovery surface
responds**; only observable service remains TCP/5555. [CONFIRMED for the 7 closed;
UNKNOWN-but-silent for the 8]

## N.3 Robustness finding — SYN scan degrades the device (DoS-adjacent)

During the SYN sweep window 22:57–22:59 the dashboard hub logged six consecutive
`WinError 121` (semaphore timeout) failures, one every ~26 s, recovering only at 22:59:37
after chunk 3 finished; monitor node similarly closed/reconnected ~11× in 11 min; ICMP
stayed alive throughout. Root cause pinned to the stack: stock me-no-dev AsyncTCP (the
ESP32 TCP layer painlessMesh builds on) hardcodes `static uint8_t backlog = 5` in
`AsyncServer::begin()` — a SYN sweep blows past 5 pending accepts immediately; AsyncTCP's
documented failure modes under accept storms (event-queue congestion throttling, known
`_accept` malloc-fail crash reports e.g. arduino-esp32#7370) match the observed symptom
set. The node stayed up (t0 monotonic, no reboot) — the model's accept path degraded,
not the firmware. This bounds the security statement: worst realistic case of local RF
presence = **TCP connection DoS of the mesh service**, still not fan manipulation. Also
practical: full-port sweeps starve any co-resident TCP client (defer client-heavy tests
until sweeps finish). [STRONG INFERENCE — backlog=5 from upstream source, not device dump]

## N.4 Dashboard "we DO have control" claim — investigated, disproven

User challenged the read-only verdict citing "the website we've built". Blinded S1→S5
test deferred (user asleep, directive = don't change status). Static analysis +
playwright proof instead:

1. **Demo timer fabricates state** — `scripts/vortice_dashboard/static/index.html`
   L1628–1634: 3 s after load, JS forces `state.mode=1; state.speed=3` and animates the
   RPM gauge/flow arrows to 3,000 rpm / S3 / M1. Playwright evidence
   (`captures/session16-baseline/dashboard_demo_timer.png` + `_fabricated_state.png`):
   T≈1.0 s readout `speed:null` → T≈3.4 s readout `speed:3, mode:1`, **without any
   device frame** (event log in the same screenshot shows connection errors only).
2. **Optimistic echo** — `server.py` `set_speed()` (~L254) writes the new value into
   local state *then* pushes that same state back to the UI; `_handle_app` only accepts
   device-sent `S<n>`/`M<n>` frames — which the device has never sent in any capture.
   UI control therefore round-trips browser→server→browser and never reaches hardware.
3. **LIVE READOUT vs panel 03 disagreement in one screenshot** = the tell: readout
   honestly shows `speed:null` (server's true state) while the RPM panel shows the
   fabricated 3,000 rpm. The dashboard *can* display truth; the demo/optimistic paths
   paint over it.
4. What IS real: mesh session layer (type 4/5/6), node/topology view (`topology:
   ["0x36abd575"]` = monitor node at capture time), msg counters, timestamps, the
   device's own historical `S/M` broadcasts replayed as events.

Conclusion: the dashboard is an honest *observability* surface with two cosmetic lies
(demo timer, optimistic echo). **No software control exists on this product tonight** —
unchanged from `26`/`34` verdicts. Morning fix list: delete demo timer, make set_*
commands read-only (show "unsupported" instead of echoing), label panels
device-reported vs synthetic. [CONFIRMED]

## N.5 Overnight infrastructure (all non-elevated, all still running)

- Passive monitor `scripts/session16_overnight_monitor.py` (PID 38972): session-layer
  only, auto-reconnect, `captures/session16-baseline/overnight_monitor.log`. Observations
  through 23:10: device nodeTime monotonic (boot ≈22:12:46 confirmed, t0=2943192816 µs
  @23:01:59), NS/timesync cadence healthy, `subs` went `None`→`[{305419896}]` =
  **0x12345678 dashboard registered in device neighbor table** after its 22:59:37
  reconnect (subs tracks live direct clients). Zero device-originated app frames so far.
- Link watchdog `$env:TEMP\vortice_watchdog.ps1` (PID 35320): ping every 45 s,
  non-elevated `netsh wlan connect` on drop — 1 drop tonight (23:07:40) auto-recovered.
- tshark ring capture (PID 38112): `overnight_rings_*.pcapng`, 1 h / 50 MB × 12 files.
- Dashboard `server.py --port 8080` (PID alive, `connected:true` after 22:59:37).
- Static IP 10.77.99.101/24 on MediaTek (`v2_pw_pad12`), gw 10.77.99.1.

## N.6 Online research findings (this session)

1. **IR remote codes: absent from the planet.** irdb (probonopd/irdb) and LIRC
   remote databases contain zero Vortice entries; Broadlink/HA pipelines have nothing to
   convert. IR wire protocol stays UNKNOWN and unopenable without a receiver. [CONFIRMED
   absence]
2. **No third-party integration exists for HRW anywhere** — GitHub/HACS searches return
   only other brands (Brink→Modbus, Ventoxx→local ESP32, Ambientika threads). Our
   dashboard+HA component = the only implementation of this protocol that exists.
   Competitor Ventoxx proves the pattern (fully local ESP32 control) but shares no code.
3. **painlessMesh official FAQ states the posture we measured**: WPA2 only, plaintext
   JSON, "any device with the password can join", "susceptible to MITM" — plus their own
   suggested mitigations (app-level HMAC etc.) that Vortice does not implement. Academic
   work exists on hardening painlessMesh (PoS-enabled variant, 2025) — none shipped in
   v1.4.2. Confirms our `31` security verdict from upstream's own mouth.
4. **MASTER/SLAVE deep-dive (official manuals, EN+IT+FR)** — full button sequences for
   MASTER / SLAVE / EVEN / ODD / unique-SSID assignment recovered verbatim (manual-hrw-wifi.pdf,
   manuals.plus, idrocrimart mirror, thermex mirror). Decisive inference: unique SSID
   `VOR_XXXXXXXX` can only be issued *from a MASTER*; our SSID is still factory-default
   `VORTICE_HRW` → **this unit has never been promoted to MASTER (still factory SLAVE)**.
   Consequences: (a) cycle-time programming (MASTER-only) unreachable; (b) a future
   multi-unit install must run the physical MASTER sequence first; (c) password
   `12345678` unchangeable by design. [STRONG INFERENCE]
5. **RS485 bus IS documented for the HRW family** — HRW 60 (12432/340480) and shared
   Mono EVO manuals list "RS485 communication BUS to synchronize together pairs of
   devices" alongside "1 direct output for fan control" and remote-input sensors
   (C-TEMP 12992 / C-HCS 12994). Refines PART D (`27`): RS485 was excised from the
   *12443-specific* docs, not the family. Physical terminals on our 12443 remain the
   tier-A photo question.
6. **Time-sync influence lead** — local source `research/painlessMesh/src/painlessmesh/ntp.hpp`
   L128–134: `mesh.timeOffset += offset` with **no plausibility cap**; any mesh peer can
   shift the device's nodeTime arbitrarily (t0 is the only device-side validation input
   we know). Not tested tonight (could alter device timing state). Registered as lead for
   tomorrow with explicit safety framing.
7. Ecosystem confirmation: VORTICE HRU / MVHR / BRA.VO apps are all cloud or different
   product lines; nothing to mine for HRW protocol again.

## N.7 Capability-expansion ranking (what this night actually adds)

Tier 0 (morning, free): blinded S1→S5 (protocol truth for `33` state machine);
dashboard honesty patch (delete demo timer, de-optimistic set_*); report these findings
to user.
Tier 1 (morning, docs): MASTER-promote + unique-SSID sequence decision (physical, user's
choice — enables MASTER-only cycle programming later); wiring-diagram photo for RS485
terminals (one photo settles `27`).
Tier 2 (if mesh stays read-only): IR TX kit (~EUR15) only if codes get captured with a
receiver — currently blocked on absence of codes; remote-input dry-contact path
(documented network-wide actuator, keyboard lockout) is the only *documented* electrical
actuator.
Tier 3: time-offset influence test (ntp.hpp lead, controlled, reversible) — only with
user awake.
Explicit non-goals unchanged: no soldering, no opening, no OTA, no second unit, no
hardware purchases before proof of necessity.

## N.8 Live discovery: nodeTime uint32 wrap at 71.6 min (observed 23:24:31)

At 23:23:58 device `t0` = 4,262,130,816 µs; at 23:25:00 it read 28,850,520 µs — a
seeming "reset to 0". Investigation: **no TCP RST/FIN anywhere between 23:18:32 and
23:27:10** in the tshark rings (connections survived; data flowed continuously through
the window) → not a reboot. Source settles it: `ntp.hpp` L27/L33 — `getNodeTime()` =
`micros() + timeOffset`, "**Time rolls over every 71 minutes**" (uint32 µs). Arithmetic:
4,294,967,296 − 4,262,130,816 = 32.84 s after 23:23:58.241 → **wrap instant =
23:24:31.08**, matching the observed restart to the sub-second. Post-wrap t0 continues
normally (28.9 s @23:25:00 → 90.2 s @23:26:01, +61.3 s over 61.5 s wall). Consequences:
(1) reboot detection based on "t0 decreased" has a built-in false positive every 71.6 min
— `scripts/impersonation_test.py` L99-102 reboot check needs uint32-wrap handling
(morning fix); (2) all prior "t0 monotonic ⇒ no reboot" evidence remains valid within
any <71 min window, and boot ≈22:12:56 re-derived independently (wrap − 71.58 min);
(3) one small non-wrap discontinuity observed 23:19:03→23:20:53 (t0 +117.5 s vs 109.8 s
wall, ≈ −7.7 s step inside the WiFi-drop window) — consistent with the uncapped
`timeOffset +=` applying a real offset during connection churn, magnitudes small and
self-correcting tonight. [CONFIRMED — wrap; WEAK INFERENCE — 7.7 s offset step]

## N.9 File index for this session

`captures/nmap/{chunk_*.txt, pass2_named_reprobe.txt, pass2_chunk3_range.txt,
udp_targeted.txt, chunk_progress.log, pass2_progress.log, session16_full_tcp.txt}`;
`captures/session16-baseline/{readonly-3D9C0467.log, overnight_monitor.log,
overnight_rings_*.pcapng, dashboard_demo_timer.png, dashboard_fabricated_state.png}`;
`captures/{link_fix.log, link_watch.log}`; scripts `session16_{baseline_readonly,
overnight_monitor, blinded_test}.py`; `$env:TEMP\vortice_{chunkscan,pass2,pass2b,watchdog,linkfix2}.ps1`.
Pending: `session16_blinded_test.py` (morning), HA read-only refactor (user confirm),
RESEARCH_LOG session 17 (appended).
