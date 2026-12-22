# REMOTE STATE SYNC — Vortice 12443 IR remote state synchronization algorithm

Date: 2026-09-09 (session 5)
Method: re-analysis of session 4 IR captures (ir-session2/raw.log) with the
"remote transmits full state" model from the manual

## Documented behavior (manual)

"Il telecomando trasmette all'apparecchio il suo stato di default e
aggiorna di conseguenza lo stato sull'apparecchio."
(The remote transmits its state to the device and updates the device state.)

"Se lo stato della macchina non si sincronizza con lo stato del
telecomando puntare il telecomando in direzione dell'apparecchio e
premere un tasto sul telecomando per attivare la sincronizzazione."
(If device state doesn't match remote state, point the remote at the
device and press any button to re-synchronize.)

## Observed capture (session 2, 14:59-15:06)

| Time | Message | Interpretation |
|------|---------|----------------|
| 14:59:09 | S1 | remote state sync (first press transmits stored state) |
| 14:59:20 | S2 | FAN SPEED press (1→2) |
| 14:59:21 | S3 | FAN SPEED press (2→3) |
| 14:59:21 | S3 | IR repeat (same state re-transmitted) |
| 14:59:22 | S5 | FAN SPEED press (3→5, IR missed S4) |
| 14:59:22 | S1 | FAN SPEED press (5→1, cycle wrap) |
| 15:03:35 | M2 | EXTRACTION press |
| 15:04:17 | M0 | HEAT RECOVERY press |
| 15:04:20 | S1 | FAN SPEED press (5→1 wrap) OR state sync |
| 15:04:21 | M2 | EXTRACTION press |
| 15:04:22 | M0 | HEAT RECOVERY press |
| 15:04:33-39 | S2,S3,S4,S5,S1 | FAN SPEED full cycle (5 presses) |
| 15:05:02 | S1 | **UNEXPLAINED** — candidate: TIMED BOOST deactivation |
| 15:06:15 | S1 | **UNEXPLAINED** — candidate: POWER-ON restore |

## State-sync algorithm reconstruction

### Model A: remote transmits full state, device broadcasts changes

1. Remote stores its own state (speed, mode, auto flags, threshold)
2. On ANY button press, remote transmits its FULL state via IR
3. Device receives IR state, compares with its own state
4. Device applies differences and broadcasts ONLY changed S/M dimensions
5. Auto-function flags (night/comfort/HR/boost/threshold) are applied
   silently (no mesh broadcast)

Evidence FOR: S1+M2 pair at 15:04:20-21 (single EXTRACTION press
transmitting speed=1 + mode=2); S3 duplicate at 14:59:21 (IR repeat of
same state).

### Model B: remote transmits button events only

Evidence AGAINST: the S1 at 15:04:20 has no corresponding speed button
press in the user's reported sequence.

Model A is preferred (DOCUMENTED + OBSERVED).

## The two unexplained S1 broadcasts

### Candidate 1: TIMED BOOST deactivation (15:05:02)

Manual: TIMED BOOST runs the fan at boost speed for 30 minutes, then
switches off automatically. The LCD shows all 5 fan icons while active.

If TIMED BOOST activation does NOT broadcast S5 (temporary override,
not a speed change), then deactivation restores the previous speed and
broadcasts S<previous>. The user pressed TIMED BOOST 2x (ON then OFF).
The OFF press at ~15:05:02 would restore speed 1 → broadcast S1.

This would mean: **TIMED BOOST deactivation IS mesh-observable** as an
S broadcast restoring the previous speed.

### Candidate 2: POWER-ON restore (15:06:15)

The user pressed POWER 2x (OFF then ON). Power-ON broadcasts the stored
state (S1 + M0). Only S1 observed — consistent with mode already being
0 (no change → no M broadcast).

This would mean: **POWER-ON is mesh-observable** (already known from
physical2.log 18:09:08-09 where S1+M0 pair was captured).

## Verification needed

1. TIMED BOOST deactivation: press TIMED BOOST ON, wait for the 30-min
   auto-expiry (or press OFF), capture the S broadcast. If S<previous>
   appears at deactivation → CONFIRMED.
2. POWER-ON: already confirmed in physical2.log (S+M pair).

## Conclusion

The remote state-sync model explains all observed traffic:
- Every S/M broadcast = a state CHANGE on the device
- Changes come from: IR press, physical button, mesh command, boot
  restore, and (hypothesis) TIMED BOOST deactivation
- Auto-function flags never broadcast (local-only)
- The device is a state-change broadcaster, not a state reporter
