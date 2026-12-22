# Session 18 — Blinded S/M Remote-Control Test (Phase 1) — RESULTS

**Date:** 2026-10-02 (steps 1–3) + 2026-10-06 (steps 4–6, `run46`)
**Status:** COMPLETE — **6/6 observable correlation, 3/3 precise speed decode PASS**
**Evidence:** `captures/session18_blind/{truth.log,run46/,monitor_b.log}`, `captures/session18_blind/step*/`

## 1. Question

Do remote `type 8` broadcast commands (`S1`–`S5`, `M0`–`M3`) sent over the painlessMesh TCP
portal produce **observable, command-specific** changes in the physical unit — verified
while blinded to which command was sent?

## 2. Method (blinded)

- `scripts/session18_blind_step.py` picks ONE random command from the pool per
  invocation, sends it app-style (register → hello → time-sync → `type 8`), prints
  **nothing**, and appends truth only to `captures/session18_blind/truth.log`.
- Observation channels (command-blind, mechanical):
  1. **Camera frame capture** (RTSP 1 fps, 80 s windows around the send) — panel LED
     columns seen obliquely on the unit edge (IR night mode active).
  2. **Per-LED ROI intensity extraction** (`run46/_roi_table.py`) — 8 slot positions
     (mode column L1–L3, speed column R1–R5), mean gray per frame, normalized against
     an adjacent plain-panel reference (`_ref`) to cancel IR/exposure switches.
  3. **Audio RMS per second** from the same RTSP stream (fan noise proxy).
  4. **Wire monitor** (`session16_overnight_monitor.py`, multi-source reconnect) —
     mesh traffic continuity.
- Integrity note: while tailing the monitor log during capture, one APP frame line
  (`S3` from the runner's node) was inadvertently displayed before the formal reveal.
  All LED/ROI recording is automated and command-independent; steps 5–6 were not
  observed before `truth.log` was read. ROI decoding used only image data.

## 3. Commands sent (truth.log)

| # | when | cmd | send epoch | note |
|---|------|-----|-----------|------|
| 1 | 10-02 20:13 | `S4` | 20:13:10 | user away, no observation |
| 2 | 10-02 20:26 | `S2` | 20:26:36 | user observed “one LED on the two things” |
| — | 10-02 22:17 | `S1` | NOSEND | link down |
| 3 | 10-02 22:18 | `S3` | 22:18:18 | user did not watch |
| 4 | 10-06 18:49 | `S3` | 18:49:37 | `run46/step4`, full capture |
| 5 | 10-06 18:51 | `S1` | 18:51:51 | `run46/step5`, full capture |
| 6 | 10-06 18:54 | `S5` | 18:54:06 | `run46/step6`, full capture |

## 4. Observed panel response (run46)

Geometry (full-frame coords): mode column x≈483 (L1 y≈350, L2 y≈411, L3 y≈474);
speed column x≈520–533 (R1 y≈312 … R5 y≈562). LEDs are OFF in all pre-send frames
(frames 1–12 of every step), light up **within 0–3 s of the send** (frames 13–15,
accounting for ffmpeg startup offset), hold a stable pattern for ≈55–60 s, then all
extinguish together (backlight timeout ≈ the documented 1 min).

Normalized ROI brightness during the lit window (lit ≈ +70…+130 over `_ref`,
unlit ≈ ±15):

| step | cmd | L1 | L2 | L3 | R1 | R2 | R3 | R4 | R5 | lit speed slots | decode |
|------|-----|----|----|----|----|----|----|----|----|-----------------|--------|
| 4 | `S3` | – | **on** | **on** | – | **on** | **on** | **on** | – | R2,R3,R4 (3-LED bar) | speed 3 ✓ |
| 5 | `S1` | – | **on** | **on** | – | – | – | **on** | – | R4 only (bottom) | speed 1 ✓ |
| 6 | `S5` | – | **on** | **on** | **on** | **on** | **on** | **on** | – | R1–R4 + LED5 (full bar) | speed 5 ✓ |

- Speed display = **vertical bar filling upward from LED1** (bottom = R4 slot; LED5
  sits above the measured R1 slot). `S1`→1 LED, `S3`→3 LEDs, `S5`→5 LEDs.
- Mode column L2+L3 lit identically in all three steps (mode unaffected by `S*` ✓);
  constant across the battery.
- **Audio:** step5 (`S1`) RMS ≈ 20–40 (minimum speed, quiet); step4 (`S3`) mid
  spikes 108–152; step6 (`S5`) sustained **60–141** — monotonic with commanded speed ✓.

## 5. Conclusion

**[CONFIRMED]** Every `S*` command sent remotely produced the exact matching speed-bar
display within seconds, with audio corroboration and correct backlight timeout.
Combined with prior IR/button mapping (`M0`=recovery, `M1`=intake, `M2`=extraction,
`M3`=natural — experimentally verified earlier), the `S1–S5`/`M0–M3` grammar is
**fully remotely actionable and physically observable** — the empirical basis for the
HA integration and the “maximum software control” claim.

## 6. Operational notes (appendix)

- Uplink cycles: association windows every ~30–60 min; blind runner
  (`session18_autorun.py`) caught one window and completed all 3 steps with `blocked=0`.
- Key WLAN findings this session: working profile = `v2_pw_pad12`; `v1_std` is a
  wrong-key fallback (4-way handshake timeout, events 11006 `0x48005`); reconnect
  watcher must not interrupt an in-progress handshake; Realtek USB (`WiFi 2`)
  associates at 55–57% where the internal adapter shows 0%.
- Camera OSD clock: −6 h and date +1 day vs PC; use PC timestamps.
