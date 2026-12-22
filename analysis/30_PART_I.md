# PART I — APK SECOND-PASS (FRESH TOOL RUNS)

Date: 2026-09-30. Method: brand-new Python zipfile/regex scans executed this session over
every APK in the repo (no reliance on prior APK reports; prior claims were treated as
hypotheses to re-test). Companion: `29` (PART H). Labels: [CONFIRMED] /
[STRONG INFERENCE] / [WEAK INFERENCE] / [HYPOTHESIS] / [UNKNOWN].

## I.1 Artifact inventory (freshly verified)

| file | size | zip? | verdict |
|---|---|---|---|
| `VORTICE HRU.apk` (root) | 22,726,679 | yes (2 dex) | VALID — React Native build, dex refs `Lcom/vortice/hru/MainActivity` |
| `BRA.VO.apk` (root) | 13,439,649 | yes | VALID — Ionic/Cordova, package `com.vortice.bravo` |
| `research/vortice_hru2.apk` | 13,628,121 | yes | VALID — Cordova (`assets/www/`), package `com.vortice.hru` |
| `research/vortice_mvhr.apk` | 10,350,827 | yes (2 dex) | VALID — package `com.vortice.it.vorticemvhr` |
| `research/vortice_bravo.apk` | 97,458 | **NO — `<!DOCTYPE html>`** | **HTML page, failed download (not an APK)** |
| `research/vortice_hru.apk` | 142,330 | **NO — `<!DOCTYPE html>`** | **HTML page, failed download (not an APK)** |

SHA-256 prefixes: HRU.apk `66881279b58a94d2`, BRA.VO `5d7bd994d3027562`,
hru2 `595900e96a432180`, mvhr `72f700216c836925`.
**Note:** the two HTML stubs are harmless (valid counterparts exist), but any prior claim
citing *those two paths* as APKs would be invalid — none was found: `20` correctly cites
root `BRA.VO.apk`.

## I.2 The decisive scan: do ANY APKs know the HRW mesh protocol?

Fresh extraction of ASCII + UTF-16LE strings from **all `classes*.dex` and all
`assets/www/**/*.{js,html,json}`**, then pattern set:

| pattern | result across all 4 APKs |
|---|---|
| `painless` | **0** |
| `VORTICE_HRW` | **0** |
| `NODE_SYNC` | **0** |
| `10.77.` (device AP net) | **0** |
| mesh JSON keys / port 5555 usage | **0** (see false-positive list) |
| `RECUPERO / ESTRAZIONE / IMMISSIONE / AUTONIGHT / AUTOCOMFORT / TIMED_BOOST` | **0** |
| `HRW` as literal (case-sensitive) | **0** |

**Conclusion: not one APK in the repo contains any identifier, command word, port, or
address of the HRW 12443 mesh protocol.** [CONFIRMED — fresh run] This re-derives, with
new tool output, the prior conclusions of `07_APP_VS_HRW_PROTOCOL_COMPARISON` /
`16_APP_ECOSYSTEM_FINAL_CHECK` / `19_LONG_SCAN_THIRD_PARTY`: **no official app controls the
HRW family**; the app-controllable successor is BRA.VO M (12164), a different product.

## I.3 False positives explicitly rejected (adversarial rigor)

Each of these *looks* like a hit and is NOT:

1. `sendBroadcast` in every dex = **Android framework API** (broadcast Intents), not
   painlessMesh `sendBroadcast`.
2. `MESH`/`Mesh` in `vortice_mvhr` dex = **Google MLKit `FACE_MESH`** telemetry enums
   (`ON_DEVICE_FACE_MESH_CREATE`, `aggregatedOnDeviceFaceMeshLogEvent`, …) — face
   detection, not networking.
3. `HR%` (first-pass case-insensitive hit in BRAVO/hru2/HRU/mvhr) = **binary noise**: raw
   scan shows occurrences only inside `prov_ios_step_5.png` image bytes, a dex bytecode
   region, and MVHR `.bin` firmware blobs. Zero real HR%-label/command strings exist.
4. `nodeId` in Cordova `aws-sdk.js`/`aws-iot-sd` = AWS IoT SDK **47-bit random node id**
   generator — unrelated to painlessMesh nodeIds.
5. `5555` in `vendor.js`/`aws-sdk` = hex constants (`0x55555555` Feistel round, hash
   fragments) — not TCP port usage.
6. `mesh` in `umd-tough-cookie.js` = HTTP cookie library text.

## I.4 What the APKs DO contain that is real (freshly confirmed)

- **Local provisioning gateway (BRAVO + hru2, `assets/www/build/main.js`):**
  `this.gatewayIpAddress = "10.123.45.1"; this.gatewayPort = 80;` + retry logic —
  TI SimpleLink-style local HTTP setup AP (prior claim **re-confirmed** on fresh run).
  [CONFIRMED] Relevant only to the HRU/BRAVO product lines (different Wi-Fi silicon than
  the ESP32 HRW mesh).
- Cloud identity: AWS Cognito (`Authorization`, `password`, `X-Amz`, `Cognito` strings);
  BRAVO/hru2 share the `VorticePro` AWS Mobile Hub backend (prior finding, consistent).
  [CONFIRMED]
- **NEW find — MVHR app ships firmware images:** `vortice_mvhr.apk` contains
  `assets/default_software/scpx/SCP_V_S002.13.bin`, `xcloud/xCLOUD_S002.13.bin` and
  `xcloud/xCLOUD_Modbus_S002.13.bin` — updatable gateway/controller firmware for the
  MVHR/xCLOUD line, one variant explicitly **Modbus**. Shows Vortice *does* ship OTA
  firmware inside apps **for other product lines**; nothing HRW-related. [CONFIRMED
  contents; applicability to HRW = NONE]
- Apps identified: `VORTICE HRU.apk` = React Native v3.x line; `vortice_hru2.apk` =
  Cordova v2.x line (both package `com.vortice.hru`); `BRA.VO.apk` = Ionic/Cordova
  `com.vortice.bravo`; `vortice_mvhr.apk` = `com.vortice.it.vorticemvhr`.

## I.5 Answers to the PART I questions

- **Q: Does any APK send type 9 / use OTA types 10–12 for HRW?** No — none of them
  speaks the protocol at all. (Question moot for these artifacts.) [CONFIRMED]
- **Q: Is the official app the user's phone used present in the repo?** The protocol-level
  answer stands: no artifact here could ever have driven the HRW mesh; all observed
  client nodeIds in captures are our own tooling (see `29` H.8). Whether the user's phone
  ever ran one of these apps is [UNKNOWN] and irrelevant to protocol behavior — the device
  never responded to any client anyway (`26`).
- **Q: Missed capabilities?** No new HRW command vocabulary exists in any APK. Only new
  lead: MVHR `.bin` firmware bundles (other line — noted for `28`/M, not actionable).

## I.6 Status

PART I complete: fresh runs executed, prior "no official HRW app" conclusion independently
re-derived, two bogus APK files identified as HTML, one misleading `MESH` hit defused,
one genuine new cross-line observation (in-app firmware bins) recorded. No prior APK claim
was found to require correction.
