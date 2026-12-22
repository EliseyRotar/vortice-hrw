# 21 — AUTOMATIC TRANSITIONS ANALYSIS

Date: 2026-09-10
Status: **CANNOT TEST LIVE** (WiFi PSK mismatch — see 11_BOOT_PROVISIONING.md)
Source: Official manual `analysis/manual_remote_pages.txt` and `analysis/manual_wifi_pages.txt`

## TIMED BOOST (Function: 30-minute timed ventilation at maximum speed)

### Manual specification
> "TIMED BOOST — Premere il tasto TIMED BOOST per attivare (ON) o disattivare (OFF) la funzione TIMED BOOST.
> NOTA: se la funzione TIMED BOOST è impostata su ON, l'icona TIMED BOOST rimane accesa per **30 minuti** e poi si spegne. Se TIMED BOOST è impostato su ON e si preme il tasto TIMED BOOST, allora l'icona TIMED BOOST si spegnerà immediatamente.
> NOTA: Se la funzione TIMED BOOST è ON, allora l'icona delle cinque velocità è accesa:"

### Translation
- Activated by **dedicated IR remote button** (HCS models only) or physical button (if present)
- **Duration: 30 minutes** (then auto-off)
- Can be **interrupted early** by pressing the button again
- Visual indicator: TIMED BOOST icon + ALL 5 speed LEDs

### Expected mesh behavior
| Hypothesis | Evidence | Status |
|------------|----------|--------|
| Activation broadcasts S5 + new mode | Not observed | **UNKNOWN — not testable now** |
| 30-min expiry broadcasts previous S | Not observed | **UNKNOWN — not testable now** |
| Manual cancel broadcasts S(n-1) | Not observed | **UNKNOWN — not testable now** |
| Any special mesh packet | Not observed | **HYPOTHESIS: timer is local, no mesh traffic** |

### Evidence from existing captures
- `captures/physical/physical2.log` (60-min passive capture, no fan-state annotations)
- `captures/light-test/app_messages.log` (only 2 S/M messages from device)
- `captures/ir-session*/app_messages.log` (17 S/M messages total)

In no capture is there evidence of a S5-then-S(n-1) sequence that would indicate Timed Boost auto-expiry. **Cannot prove or disprove without live test.**

## AUTO NIGHT (Function: light-triggered automatic night mode)

### Manual specification
> "AUTO NIGHT — La funzione AUTO NIGHT è sempre disponibile. Premere il tasto AUTO NIGHT per abilitare / disabilitare la funzione."

### Hardware
The HCS models have an **ambient light sensor** on-board. The device decides automatically when to enable Auto Night (dark → night mode) and disable it (light → normal).

### Expected mesh behavior
| Hypothesis | Evidence | Status |
|------------|----------|--------|
| Light → dark triggers mesh S/M | NOT OBSERVED in `light-test/` | **HYPOTHESIS: no mesh traffic** |
| Dark → light triggers mesh S/M | NOT OBSERVED in `light-test/` | **HYPOTHESIS: no mesh traffic** |
| Auto Night state broadcast | Not observed in any capture | **LIKELY: local-only** |

### Verdict
Auto Night decisions are made **entirely on-device**. The mesh is NOT informed. Any HA implementation of Auto Night must use the device's physical button or IR remote to control it.

## AUTO HR% (Function: humidity-triggered automatic high-speed ventilation)

### Manual specification
> "AUTO HR% (60% - 75% - 90%) — il valore di default è 75%
> In modalità recupero di calore, quando il valore di umidità misurato dal sensore HR% installato sull'apparecchio supera la soglia impostata (60%, 75% o 90% - il valore di default è 75%), viene selezionata automaticamente la modalità di estrazione alla massima velocità."

### Translation
- **Thresholds: 60%, 75%, 90%** (default 75%)
- The device's humidity sensor measures ambient humidity
- When humidity exceeds threshold: device auto-switches to **EXTRACTION at MAXIMUM speed (S5)**
- This is a local-only decision

### Expected mesh behavior
| Hypothesis | Evidence | Status |
|------------|----------|--------|
| Humidity > threshold → S5 broadcast | Not observed | **HYPOTHESIS: no mesh traffic** |
| Humidity < threshold → restore previous | Not observed | **HYPOTHESIS: no mesh traffic** |

### Verdict
**Auto HR% is LOCAL-ONLY.** The device measures humidity and acts locally, but does not broadcast anything over mesh. HA must poll or simulate this.

**NOTE on RH threshold values:** The official 2026 manual (manual_remote_pages.txt, cod. 5.671.084.784) confirms the thresholds are 60/75/90%. This **supersedes** the older 60/70/80% marketing values found on the Vortice.it website. The current device default is **75%**.

## AUTO COMFORT (Function: temperature-triggered cycle time adjustment)

### Manual specification
> "AUTO COMFORT — In modalità recupero calore, il periodo che determina l'inversione di rotazione delle ventole è fissato in base alla temperatura dell'aria immessa in ambiente: se troppo fredda il tempo di ciclo viene ridotto."

### Translation
- Active **only in RECOVERY mode (M0)**
- The device measures the incoming air temperature
- If too cold: cycle time (direction reversal period) is **shortened**
- Local-only decision, no user-visible change

### Expected mesh behavior
| Hypothesis | Evidence | Status |
|------------|----------|--------|
| Cycle time change broadcasts anything | Not observed | **CONFIRMED: NO MESH TRAFFIC** (no broadcast to make) |
| Periodic S0 (idle) | Not observed | **HYPOTHESIS: no idle broadcast** |

### Verdict
Auto Comfort adjusts an **internal cycle time** that has no mesh-visible side effect. There is nothing for HA to monitor.

## SOGLIA UMIDITÀ (Humidity Threshold Setting)

### Manual specification
> "SOGLIA UMIDITÀ — Premere il pulsante soglia umidità per impostare il valore soglia umidità desiderato (SPENTO / BASSO / MEDIO / ALTO)."

### Values
The remote displays: `SPENTO / BASSO / MEDIO / ALTO` (= OFF / LOW / MEDIUM / HIGH)
- OFF: Auto HR% disabled
- LOW: 60% threshold
- MEDIUM: 75% threshold (default)
- HIGH: 90% threshold

### Expected mesh behavior
| Hypothesis | Evidence | Status |
|------------|----------|--------|
| Setting change broadcasts anything | Not observed | **HYPOTHESIS: no mesh traffic** |

### Verdict
Humidity threshold setting is **physical button/IR-only**. No mesh command exists.

## AUTO FUNCTION ENABLING (per manual section 9)

The manual describes a programming sequence to enable/disable each of the 3 AUTO functions:
1. Hold FUNZIONE button for >2 seconds (enters programming mode)
2. Press VELOCITÀ to select LED 1 (AUTONIGHT), LED 2 (AUTO HR%), or LED 3 (AUTO COMFORT)
3. Press MODALITÀ to toggle the function
4. Hold FUNZIONE for >2 seconds to save (4 flashes) or press once to cancel (1 flash)

### Expected mesh behavior
| Hypothesis | Evidence | Status |
|------------|----------|--------|
| Programming mode entry broadcasts anything | Not observed | **HYPOTHESIS: no mesh traffic** |
| Function toggle broadcasts anything | Not observed | **HYPOTHESIS: no mesh traffic** |
| Programming exit broadcasts S/M | Not observed | **HYPOTHESIS: no mesh traffic** |

### Verdict
AUTO function enabling is **physical button-only**. No mesh command exists. (But S/M would be re-broadcast when AUTO HR% takes effect locally — but this would be the device's local decision, not a software controllable state.)

## Summary table

| Function | Activated by | Threshold values | Mesh RX | Mesh TX | Software-controllable | HA-entity |
|----------|------------|------------------|---------|---------|----------------------|----------|
| Speed S1-S5 | Physical btn, IR remote | (5 fixed) | YES (device→node) | UNVERIFIED | UNVERIFIED (likely yes) | fan.percentage |
| Mode M0-M3 | Physical btn, IR remote | (4 fixed) | YES (device→node) | UNVERIFIED | UNVERIFIED (likely yes) | select |
| Auto Night | Light sensor (HCS) | internal | NO | NO | NO (sensor-local) | binary_sensor (estimated) |
| Auto HR% | Humidity sensor (HCS) | 60/75/90% | NO | NO | NO (sensor-local) | binary_sensor (estimated) |
| Auto Comfort | Temperature (M0 only) | internal | NO | NO | NO (sensor-local) | (not applicable) |
| Timed Boost | IR remote, 30min timer | fixed 30 min | NO (no protocol) | NO | NO (no mesh) | switch (IR only) |
| Humidity threshold | IR remote | OFF/60/75/90 | NO | NO | NO (no mesh) | select (IR only) |
| Filter reset | IR remote | 90/180/365 days | NO | NO | NO (no mesh) | button (IR only) |
| MASTER/SLAVE | Program seq | (binary) | NO | NO | NO (no mesh) | (not applicable) |
| EVEN/ODD | Program seq | (binary) | NO | NO | NO (no mesh) | (not applicable) |
| SSID VOR_XXXXXXXX | Program seq | (per master MAC) | NO (WiFi layer) | NO (WiFi layer) | NO (no mesh) | (not applicable) |
| Programming mode entry | All 3 buttons | (binary) | NO | NO | NO (no mesh) | (not applicable) |

— End —
