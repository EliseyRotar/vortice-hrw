# 18 — FINAL STATE MACHINE

**Date:** 2026-09-10
**Status:** Complete state machine with transitions, persistence, and software visibility.

## POWER state machine

```
                    mains power
                         │
                         ▼
              ┌─────────────────────┐
              │   BOOT (cold)       │ ◄── mains removed+restored
              │   - load EEPROM     │
              │   - init WiFi       │
              │   - init painlessMesh│
              │   - broadcast S+M   │ ◄── ALWAYS emits S+M on boot
              └──────────┬──────────┘
                         │
                         ▼
              ┌─────────────────────┐
              │   ON (running)      │ ◄── normal operation
              │   - mesh active     │
              │   - S/M on change   │
              └──────────┬──────────┘
                         │
       FUNZIONE/IR power  │
                         ▼
              ┌─────────────────────┐
              │   STANDBY           │ ◄── NO broadcast
              │   - mesh active     │     (silent state)
              │   - no S/M          │
              └──────────┬──────────┘
                         │
       FUNZIONE/IR power  │
                         ▼
                    ON (running)
```

- **Trigger:** physical FUNZIONE button or IR power button
- **Internal effect:** motor controller on/off
- **Physical effect:** fan on/off
- **Mesh effect (ON):** new S/M broadcast
- **Mesh effect (STANDBY):** none (silent)
- **Persistence:** ON state restored on boot
- **Software visibility:** ON detectable (S/M), STANDBY NOT detectable
- **Software control:** none
- **Confidence:** OBSERVED for ON, INFERRED for STANDBY

## SPEED state machine (1-5)

```
       S1 (Night)  ◄── VELOCITÀ button or IR
           ▲              │
           │              ▼
       S2 (Quiet)  ────►  S3 (Performance)
                            │
                            ▼
       S5 (Boost)  ◄───  S4 (High Performance)
            ▲                 │
            └─────────────────┘
```

- **Trigger:** physical VELOCITÀ button, IR remote, AUTO NIGHT (→S1)
- **Internal effect:** fan speed setting
- **Physical effect:** fan RPM
- **Mesh effect:** broadcast `S<n>\r` on change
- **Persistence:** EEPROM (restored on boot)
- **Software visibility:** L2 (read latest S broadcast)
- **Software control:** L3 REJECTED
- **Confidence:** OBSERVED (RX), REJECTED (TX)

## MODE state machine (0-3)

```
       M0 (Recupero) ◄── MODALITÀ button or IR
           ▲
           │
       M1 (Immissione)
           ▲
           │
       M2 (Estrazione)
           ▲
           │
       M3 (Naturale)
```

- **Trigger:** physical MODALITÀ button, IR remote, AUTO HR% (→M2)
- **Internal effect:** direction control (heat recovery / intake / extract / natural)
- **Physical effect:** motor direction
- **Mesh effect:** broadcast `M<n>\r` on change
- **Persistence:** EEPROM (restored on boot)
- **Software visibility:** L2 (read latest M broadcast)
- **Software control:** L3 REJECTED
- **Confidence:** OBSERVED (RX), REJECTED (TX)

## AUTO NIGHT state machine

```
       AUTO NIGHT OFF  ◄── AUTO NIGHT button or programming
           ▲
           │ (button toggle, not mesh)
           │
       AUTO NIGHT ON
           │
           │ (light sensor)
           ▼
       ┌─────────────────────────┐
       │  DARK detected          │
       │  → reduce speed (S1)    │  ◄── LOCAL ONLY
       │  → no mesh broadcast    │
       └─────────────────────────┘
           │
           │ (light sensor)
           ▼
       ┌─────────────────────────┐
       │  LIGHT detected         │
       │  → restore speed        │
       │  → no mesh broadcast    │
       └─────────────────────────┘
```

- **Trigger:** physical button OR ambient light sensor
- **Internal effect:** auto speed adjustment
- **Physical effect:** fan RPM changes
- **Mesh effect:** NONE (state change is local)
- **Persistence:** EEPROM
- **Software visibility:** L0 (NOT EXPOSED)
- **Software control:** L0 (NOT EXPOSED)
- **Confidence:** OBSERVED via session 4/5 light test

## AUTO HR% state machine

```
       AUTO HR% OFF  ◄── SOGLIA UMIDITÀ button (IR)
           ▲                       │
           │                       │ (IR button cycles 60/75/90)
           │                       ▼
           │              ┌──────────────────┐
           │              │  THRESHOLD 60%   │
           │              │  THRESHOLD 75%   │  (default)
           │              │  THRESHOLD 90%   │
           │              └──────────────────┘
           │
       AUTO HR% ON (in M0)
           │
           │ (humidity sensor)
           ▼
       ┌─────────────────────────┐
       │  RH > threshold         │
       │  → switch to M2 + S5    │  ◄── triggers S/M broadcast
       │  → broadcast S5+M2      │
       └─────────────────────────┘
           │
           │ (humidity sensor)
           ▼
       ┌─────────────────────────┐
       │  RH < threshold         │
       │  → return to M0         │
       │  → broadcast S+M0       │
       └─────────────────────────┘
```

- **Trigger:** physical button OR humidity sensor
- **Internal effect:** mode/speed change
- **Physical effect:** fan behavior
- **Mesh effect:** indirect (S/M broadcast on state change)
- **Persistence:** EEPROM (threshold setting)
- **Software visibility:** L2 (read S/M but not "AUTO HR% triggered" marker)
- **Software control:** L0 (NOT EXPOSED)
- **Confidence:** OBSERVED via S/M state changes

## AUTO COMFORT state machine

```
       AUTO COMFORT ON (in M0)  ◄── programming
           │
           │ (temperature sensor)
           ▼
       ┌─────────────────────────┐
       │  COLD air incoming     │
       │  → reduce cycle time   │  ◄── LOCAL ONLY
       │  → no mesh broadcast    │
       └─────────────────────────┘
           │
           │ (temperature sensor)
           ▼
       ┌─────────────────────────┐
       │  WARM air incoming     │
       │  → restore cycle time  │
       │  → no mesh broadcast    │
       └─────────────────────────┘
```

- **Trigger:** temperature sensor
- **Internal effect:** cycle time adjustment
- **Physical effect:** direction reversal frequency
- **Mesh effect:** NONE
- **Persistence:** EEPROM
- **Software visibility:** L0 (NOT EXPOSED)
- **Software control:** L0 (NOT EXPOSED)
- **Confidence:** DOCUMENTED, NOT OBSERVED

## TIMED BOOST state machine

```
       TIMED BOOST OFF
           ▲
           │ (IR TIMED BOOST button, or 30-min timeout)
           │
       TIMED BOOST ON
           │ (force S5)
           │ (start 30-min timer)
           ▼
       ┌─────────────────────────┐
       │  30 minutes elapsed     │
       │  → return to previous S │  ◄── HYPOTHESIS: broadcast S(prev)
       └─────────────────────────┘
```

- **Trigger:** IR remote only
- **Internal effect:** temporary S5 for 30 minutes
- **Physical effect:** max fan for 30 minutes
- **Mesh effect:** S5 on activation; S(prev) on expiry (HYPOTHESIS, unverified)
- **Persistence:** none (timer is volatile)
- **Software visibility:** L0 (NOT EXPOSED, except possibly indirect via S/M)
- **Software control:** L0 (NOT EXPOSED)
- **Confidence:** DOCUMENTED, EXPIRY NOT OBSERVED

## HUMIDITY THRESHOLD state machine

```
       THRESHOLD OFF
           ▲
           │ (IR SOGLIA UMIDITÀ button)
           │
       THRESHOLD 60% / 75% / 90%
```

- **Trigger:** IR SOGLIA UMIDITÀ button
- **Internal effect:** AUTO HR% threshold
- **Physical effect:** triggers AUTO HR% at the set level
- **Mesh effect:** NONE
- **Persistence:** EEPROM
- **Software visibility:** L0 (NOT EXPOSED)
- **Software control:** L0 (NOT EXPOSED)
- **Confidence:** DOCUMENTED

## FILTER state machine

```
       FILTER OK
           ▲
           │ (90/180/365 days elapsed)
           ▼
       FILTER SATURATED (LED D on)
           ▲
           │ (IR FILTER RESET button)
           │
       FILTER OK (timer reset)
```

- **Trigger:** internal timer OR IR reset
- **Internal effect:** filter status indicator
- **Physical effect:** LED D lights up when saturated
- **Mesh effect:** NONE
- **Persistence:** EEPROM (timer)
- **Software visibility:** L0 (NOT EXPOSED)
- **Software control:** L0 (NOT EXPOSED)
- **Confidence:** DOCUMENTED

## MASTER/SLAVE state machine

```
       SLAVE (factory default)
           ▲
           │ (programming: M M V V F F + M)
           │
       MASTER
           │
           │ (programming: M M V V F F + V)
           ▼
       SLAVE
```

- **Trigger:** physical button sequence in programming mode
- **Internal effect:** EEPROM role
- **Physical effect:** enables unique SSID assignment (from MASTER)
- **Mesh effect:** predicted NONE (no root field, no role field)
- **Persistence:** EEPROM
- **Software visibility:** L0 (NOT EXPOSED — no role marker in mesh)
- **Software control:** L0 (NOT EXPOSED)
- **Confidence:** DOCUMENTED

## EVEN/ODD state machine

```
       EVEN
           ▲
           │ (programming: V V F F M M + V)
           │
       ODD
           ▲
           │ (programming: V V F F M M + F)
           ▼
       EVEN
```

- **Trigger:** physical button sequence in programming mode
- **Internal effect:** EEPROM phase role
- **Physical effect:** alternate direction cycle (paired installations)
- **Mesh effect:** predicted NONE (S/M still broadcast individually)
- **Persistence:** EEPROM
- **Software visibility:** L0 (NOT EXPOSED)
- **Software control:** L0 (NOT EXPOSED)
- **Confidence:** DOCUMENTED (requires 2 units to test)

## SSID state machine

```
       SSID = VORTICE_HRW  (factory default, with trailing space)
           ▲
           │ (programming on MASTER: M M V V M M + V)
           │
       SSID = VOR_XXXXXXXX (derived from MASTER MAC last 4 bytes)
           ▲
           │ (programming: M V F M V F + M) global reset
           │ OR (programming: M M V V M M + V) local reset
           ▼
       SSID = VORTICE_HRW  (back to default)
```

- **Trigger:** physical button sequence in programming mode
- **Internal effect:** WiFi softAP config
- **Physical effect:** WiFi clients must reconnect
- **Mesh effect:** TCP connections drop (WiFi layer change)
- **Persistence:** EEPROM
- **Software visibility:** L2 (readable via WiFi scan)
- **Software control:** L0 (NOT EXPOSED)
- **Confidence:** DOCUMENTED

## MESH TOPOLOGY state machine

```
       (no nodes)
           ▲
           │ (client connects to TCP 5555)
           ▼
       1 sub node (clients connect)
           ▲
           │ (more clients)
           ▼
       N sub nodes (up to MAX_CONN=10)
           ▲
           │ (client disconnects)
           ▼
       N-1 sub nodes
```

- **Trigger:** TCP connection events
- **Internal effect:** subs[] array
- **Physical effect:** none
- **Mesh effect:** NODE_SYNC with updated subs
- **Persistence:** volatile (connection state)
- **Software visibility:** L2 (readable from NODE_SYNC)
- **Software control:** L2 (can connect/disconnect, but cannot modify subs directly)
- **Confidence:** OBSERVED

## MESH TIME state machine

```
       (no time sync)
           ▲
           │ (TIME_SYNC exchange)
           ▼
       time offset = X us
           ▲
           │ (periodic re-sync every 60s)
           ▼
       time offset = updated
```

- **Trigger:** TIME_SYNC exchange
- **Internal effect:** clock offset calculation
- **Physical effect:** none
- **Mesh effect:** periodic TIME_SYNC traffic
- **Persistence:** volatile
- **Software visibility:** L2 (read offset)
- **Software control:** L2 (can send TIME_SYNC)
- **Confidence:** OBSERVED

## Summary table

| State | Mesh effect | Software visibility | Software control |
|-------|-------------|---------------------|-------------------|
| POWER | S+M on ON | ON: L2, STANDBY: L0 | L0 |
| SPEED | S broadcast on change | L2 | L3 REJECTED |
| MODE | M broadcast on change | L2 | L3 REJECTED |
| AUTO NIGHT | NONE | L0 | L0 |
| AUTO HR% | indirect (S+M) | L2 indirect | L0 |
| AUTO COMFORT | NONE | L0 | L0 |
| TIMED BOOST | predicted S on activation/expiry | L0 | L0 |
| HUMIDITY THRESHOLD | NONE | L0 | L0 |
| FILTER | NONE | L0 | L0 |
| MASTER/SLAVE | predicted NONE | L0 | L0 |
| EVEN/ODD | predicted NONE | L0 | L0 |
| SSID | NONE (WiFi change) | L2 (scan) | L0 |
| MESH TOPOLOGY | NODE_SYNC | L2 | L2 (join only) |
| MESH TIME | TIME_SYNC | L2 | L2 |

— End —
