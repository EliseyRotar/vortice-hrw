# PART H — painlessMesh v1.4.2 CLEAN SECOND-PASS + VORTICE APP LAYER

Date: 2026-09-30. Method: fresh adversarial read of the local library checkout
(`research/painlessMesh`, git tag **v1.4.2**, HEAD `be52fd0 "Merge branch 'release/1.4.2'"`)
plus a re-scan of ALL files under `captures/` — prior conclusions were re-derived from
source lines and raw logs, not copied. Companion files: `26` (S/M verdict), `28` (A–G).
Labels: [CONFIRMED] / [STRONG INFERENCE] / [WEAK INFERENCE] / [HYPOTHESIS] / [UNKNOWN].

## H.1 Library identity (source)

- `library.properties` / `library.json`: **version 1.4.2** — matches the version previously
  established for the Vortice firmware stack [CONFIRMED local checkout].
- Dependencies: ArduinoJson, TaskScheduler, AsyncTCP (ESP32) / ESPAsyncTCP (ESP8266).
- Feature macros (`src/painlessmesh/configuration.hpp`): `PAINLESSMESH_ENABLE_ARDUINO_WIFI`
  (L18), `PAINLESSMESH_ENABLE_OTA` (L21 — OTA compiled into the library by default),
  `NODE_TIMEOUT 5 * TASK_SECOND` (L23), `SCAN_INTERVAL 30s` (L24), `MAX_CONN 10` on ESP32 /
  4 on ESP8266 (L51–55).

## H.2 Message types — source enum vs. observed traffic

`src/painlessmesh/protocol.hpp` L29–37 (`protocol::Type`):

| value | name | observed in captures (all logs) | notes |
|---|---|---|---|
| 3 | TIME_DELAY | 0 | defined, unused here |
| 4 | TIME_SYNC | 4082 | NTP-style sync, ~1 min interval (`ntp.hpp` TIME_SYNC_INTERVAL) |
| 5 | NODE_SYNC_REQUEST | 3938 | subtree advertisement |
| 6 | NODE_SYNC_REPLY | 1922 | subtree advertisement |
| 7 | CONTROL | **0** | "deprecated" in source — never seen |
| 8 | BROADCAST (app) | 2819 | ALL application traffic |
| 9 | SINGLE (app) | 40 | **every single one is ours** (fuzz/impersonation) |
| 10/11/12 | OTA plugin (see H.3) | **0** | never observed |

Inner TIME_SYNC sub-protocol (`TimeType`, `protocol.hpp` L39–44) appears nested as
`"msg": {"type": 0|1|2, ...}` = TIME_SYNC_REQUEST / TIME_REQUEST / TIME_REPLY with
`"t0"/"t1"/"t2"` timestamps (`ntp.hpp`) — this is the `{0,1,2}` triple that previously
looked "unknown" in log type counts. [CONFIRMED by source + samples]

**Device origin analysis (telemetry/messages.log):** frames with `from=1367035235`
(device) are types **4 (×769), 5 (×270), 6 (×453), 8 (×40) only**. The device has
**never** sent type 9, never type 7, never 10/11/12 in any capture. [CONFIRMED]

## H.3 OTA plugin (source read, never exercised)

`src/painlessmesh/ota.hpp`: OTA is a painlessMesh *plugin* using **package type 10 =
Announce** (broadcast, fields md5/hardware/role), **11 = DataRequest** (single),
**12 = Data** (single) (L54, L118, L166). A node only accepts firmware data whose
role+hardware match its own registered firmware and md5 chain (L290–332).

- Zero type 10/11/12 frames across every capture ⇒ either Vortice never called
  `initOTA()`/no other announcer was present, or no announce window was captured.
  [CONFIRMED as "absent from captures"; root cause UNKNOWN].
- **Safety directive:** do NOT craft type 11/12 frames toward the device (firmware-write
  path). Observation of inbound type 10 announces is safe and is the only OTA test
  needed until the Wi-Fi adapter is restored. [PROTOCOL SAFETY RULE]

## H.4 Routing and frame format (source)

- `router::Type` (`protocol.hpp` L24): NEIGHBOUR / SINGLE / BROADCAST (L2 error) — routing
  class, not serialized as JSON "type".
- App frames: `{"type": 8|9, "dest": <u32>, "from": <u32>, "msg": "<string>"}` (Single/
  Broadcast classes L57–108); sync frames additionally carry `"nodeId"` and `"subs"`
  subtree array (NodeTree L138–149). `root` is serialized **only when true** (L140).
- **No captured frame ever contained `"root": true`** (0/1451 sync frames) ⇒ no node in
  our tests (device included) was in external-station/root mode — the device ran pure
  softAP/local-mesh during all sessions. [CONFIRMED from captures + source semantics]

## H.5 softAP addressing — 10.77.99.1 is STOCK, not a Vortice customization

`src/arduino/wifi.hpp` **L234**: `_apIp = IPAddress(10, (nodeId & 0xFF00) >> 8,
(nodeId & 0xFF), 1)`. With the device nodeId **0x517B4D63**: 10 . 0x4D(=77) . 0x63(=99) . 1
= **10.77.99.1 — exactly the observed device IP**. Our own nodes follow the same rule
(0x12345750 → 10.87.80.1, 0x12345720 → 10.87.32.1, …). The address scheme is pure
library behavior; Vortice changed only SSID (`VORTICE_HRW ` + trailing space), mesh
password (`12345678    ` + trailing spaces) and nodeId assignment. [CONFIRMED]

## H.6 Trust model (source-level, feeds PART J)

- Grep of the entire library: **no "encrypt" anywhere**. Payloads are plaintext JSON over
  TCP/5555. The mesh password is only the WPA2 softAP passphrase (`wifi.hpp` L238).
- No application-layer authentication of any kind: any TCP client that joins the softAP
  and speaks the JSON framing is accepted as a mesh peer (up to MAX_CONN=10), receives
  time sync + node sync, and is added to the device's subtree (H.7).
- This is exactly the surface the impersonation/forgery tests exercised: `from` is a
  caller-chosen u32. [CONFIRMED — source + `impersonation/test.log`]

## H.7 Device session behavior (captures)

- **Time sync:** device runs full NTP-style exchange with our nodes (type 4 with nested
  0/1/2 and t0/t1/t2) on the library's ~1-minute cadence. [CONFIRMED]
- **Node sync:** device both requests (5) and replies (6) and advertises its subtree:
  its sync frames contained **18 distinct client nodeIds** over the campaign (incl. test
  artifacts like `12345678`), i.e. the device actively tracks connected clients and
  reports them to peers. [CONFIRMED — subtree walk of all device sync frames]
- **Connections churn** appear/disappear in the subtree across sessions (305419896 ×448,
  305420080 ×95, 305420112 ×61, …).

## H.8 Vortice app layer (re-derived)

1. **Transport discipline:** application traffic is exclusively type-8 BROADCAST, both
   directions. Device never uses type 9. The Vortice/dashboard side's 40 type-9 frames
   are all experiment traffic and got zero responses. [CONFIRMED]
2. **Device→app payload set is exactly `S<n>\r` and `M<n>\r`** (40 frames total:
   S1×9, S3×7, S2×6, M0×5, M2×4, S5×3, M1×2, M3×2, S4×2) — state announcements after
   physical/IR changes. No telemetry, no sensor values, no filter status, no
   acknowledgements have ever been broadcast by the device. [CONFIRMED — full JSON parse
   of `telemetry/app_messages.log`, sender-classified]
3. **Byte format (reconfirmed post-correction):** payload content = ASCII `S`/`M` + digit
   + **CR (0x0D)**; the JSON wire escape for that CR is a single backslash+r
   (`5c 72`). `5c 5c 72` (double escape = literal `\r` characters) is the known bad
   format from sessions 9–12 scripts and is NOT what the device sends. [CONFIRMED]
4. **No processing, no relaying of inbound app messages:** none of our type-8 payloads
   (A0–D5 patterns, fuzz wordlist, S/M commands) ever reappeared as type 8 with
   `from=1367035235` — the device does not rebroadcast/relay application messages (no
   amplification) and emits no response of any kind. [CONFIRMED — this is the raw fact
   behind the read-only verdict in `26`]
5. Client population in `app_messages.log`: 13 distinct `from` nodeIds, all consistent
   with our own tooling sessions (observer/sniffer/dashboard nodes). No separately
   fingerprinted "official Vortice app" traffic exists in this log. [CONFIRMED as
   inventory; official-app attribution UNKNOWN]

## H.9 What the second pass changed / confirmed

- Confirmed (re-derived, not inherited): v1.4.2 identity; type table; read-only app
  layer; no relay; subtree tracking; no encryption; stock 10.x.y.1 addressing.
- **New findings this pass:** (a) `10.77.99.1` proven to be stock library math
  (wifi.hpp L234) — removes a lingering "custom firmware addressing" suspicion;
  (b) OTA plugin = types 10/11/12, absent from all captures, safety rule recorded;
  (c) `root:true` never serialized ⇒ no root/station mode observed anywhere;
  (d) device subtree advertises up to 18 clients — the device *does* maintain peer state
  (relevant for any future "second client" behaviors); (e) exact device payload census
  (only S/M, 40 frames).
- Unchanged: verdict D read-only control surface; mesh = softAP star with stock sync
  loops; the only protocol-level unknowns are OTA activation and untested inbound types
  3/7/10/11/12 (of which only 3 and 7 are safe to fuzz later).

## H.10 Open items feeding later parts

- PART I: APK second pass — what the official app sends (does it ever use type 9? OTA?).
- PART J: build on H.6 (plaintext + spoofable `from` + WPA2-only gate).
- PART M leads: observe for type-10 OTA announces; safe fuzz of types 3/7 only after the
  Wi-Fi adapter is restored; capture whether the official app appears as a distinct
  nodeId during a live app session.
