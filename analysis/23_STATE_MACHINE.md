# 23 — STATE MACHINE RECONSTRUCTION

Date: 2026-09-10
Status: COMPLETE (from official manual + painlessMesh source + observed captures)

## Device states (per official manual)

| State | Persistent? | Set by | Observed in mesh? | Software-controllable? |
|-------|------------|--------|-------------------|----------------------|
| **Power** (ON/STANDBY) | No (volatile) | FUNZIONE button (long press) or IR remote | NO | NO (button only) |
| **Speed** (S1-S5) | YES (EEPROM) | VELOCITÀ button or IR remote | YES (S1-S5 broadcasts) | **YES (hypothesis, unverified)** |
| **Mode** (M0-M3) | YES (EEPROM) | MODALITÀ button or IR remote | YES (M0-M3 broadcasts) | **YES (hypothesis, unverified)** |
| **Auto Night** (ON/OFF) | YES | Programming seq (FUNZIONE 2s + VELOCITÀ + MODALITÀ + FUNZIONE 2s save) | NO | NO (button sequence) |
| **Auto HR%** (ON/OFF) | YES | Same programming seq | NO | NO (button sequence) |
| **Auto Comfort** (ON/OFF) | YES | Same programming seq | NO | NO (button sequence) |
| **Auto HR% threshold** (OFF/60/75/90%) | YES | IR remote SOGLIA UMIDITÀ button | NO | NO (IR only) |
| **Timed Boost** (ON/OFF + 30min timer) | NO (volatile) | IR remote TIMED BOOST button | NO | NO (IR only) |
| **Humidity threshold** (OFF/LOW/MED/HIGH) | YES | IR remote SOGLIA UMIDITÀ | NO | NO (IR only) |
| **Filter timer** (90/180/365 days) | YES (internal) | IR remote | NO | NO (IR only) |
| **Filter saturated** (LED D on) | NO (resets on reset) | IR remote filter reset | NO | NO (IR only) |
| **MASTER/SLAVE** | YES | Programming seq (Section 9.1) | NO (only WiFi layer) | NO (button sequence) |
| **EVEN/ODD** | YES | Programming seq | NO (only affects vent pairing) | NO (button sequence) |
| **Network SSID** (VORTICE_HRW / VOR_XXXXXXXX) | YES | Programming seq (Section 9.1) | NO (only WiFi layer) | NO (button sequence) |
| **Remote I/O 1** (extract @ max) | NO | Hardware contact closure | NO | NO (hardware) |
| **Programming mode** (entered) | NO | All 3 buttons simultaneously | NO | NO (button) |

## Mode-state transitions

```
                    FUNZIONE short press
                    (or IR remote)
                          │
                          ▼
   ┌────────────────────────────────────────────┐
   │              STANDBY                        │
   │   • all speed LEDs OFF                     │
   │   • fan not running                        │
   │   • mesh still active (TCP 5555)           │
   └────────────────────────────────────────────┘
                    ▲ FUNZIONE short press
                    │
                    ▼
   ┌────────────────────────────────────────────┐
   │  RUNNING (Power=ON)                         │
   │  Speed: S1-S5                              │
   │  Mode:  M0-M3                              │
   │  Auto:  AN/HR%/AC (configurable)           │
   └────────────────────────────────────────────┘
                    │ Speed change
                    ▼
   Speed = {S1, S2, S3, S4, S5}
                    │ Mode change
                    ▼
   Mode = {M0 (Recovery), M1 (Intake), M2 (Extract), M3 (Natural Vent)}

   M0 (Recovery): bidirectional, auto-reverses every ~30s (or faster if Auto Comfort)
   M1 (Intake):  fan pulls air IN only
   M2 (Extract): fan pushes air OUT only
   M3 (Natural Vent): unit pair = ODD=Intake, EVEN=Extract (requires ≥2 units in mesh)
```

## Auto-function state interactions

```
   Auto Night ON:   if ambient_light < threshold → M1 (Intake) at S1 (Night) ONLY
                     if ambient_light > threshold → restore previous Speed+Mode
   Auto HR% ON:     if humidity > threshold (60/75/90) → M2 (Extract) at S5 (Boost) ONLY
                     if humidity < threshold        → restore previous Speed+Mode
   Auto Comfort:    if M0 active AND incoming_temp < threshold → reduce cycle time
                     (no user-visible change, only internal timing)
   Timed Boost ON:  set Speed=S5, run for 30 minutes, then restore previous Speed
```

**All auto functions are LOCAL decisions by the device's MCU.** The mesh is not informed. (Per the observed captures, no STATE/HUM/TEMP/LUX messages are ever broadcast.)

## Mesh state

```
   Mesh layer:      1 device (0x517B4D63) + N fake nodes
   Mesh protocol:   painlessMesh v1.4.2
   Mesh transport:   TCP 5555, JSON null-terminated
   Mesh types used: 3 (TIME_DELAY), 4 (TIME_SYNC), 5/6 (NODE_SYNC), 8 (BROADCAST)
   Mesh types NOT used: 7 (CONTROL, deprecated), 9 (SINGLE, untested)
   Mesh messages observed: ONLY S1-S5, M0-M3 via BROADCAST
```

## Configuration state (programming mode)

```
   Entry:  VELOCITÀ + MODALITÀ + FUNZIONE (all 3 simultaneously, ≥ 2 sec)
   Time-out: 20 sec
   Visual:  All 5 speed LEDs blink rapidly (4x) on save, 1x on cancel
   
   Operations (each is button sequence + confirm):
     • Set MASTER     : M M V V F F  + confirm M
     • Set SLAVE      : M M V V F F  + confirm V
     • Set EVEN       : V V F F M M  + confirm V
     • Set ODD        : V V F F M M  + confirm F
     • Set unique SSID: M M V V M M  + confirm V  (on MASTER only)
     • Global SSID reset: M V F M V F + confirm M  (on any unit, resets all)
     • Local SSID reset:  M M V V M M + confirm V  (on SLAVE only)
```

**NONE of these operations produce any mesh traffic** (per observations and the manual's silence on the matter).

## Remote I/O state

```
   Input 1 (clean contact):
     OPEN:   no effect
     CLOSED: all units in mesh → M2 (Extract) at S5 (Boost)
             on-board buttons disabled
             white LEDs (Extraction + 1-2-3-4-5) light up
```

The Remote I/O is a **hardware contact closure** on the device's terminal block. There is no mesh command for it.

## Power state

```
   OFF → STANDBY (low power, mesh maintained, fans off)
   STANDBY → RUNNING (fans start at last-known Speed+Mode)
   RUNNING → STANDBY (FUNZIONE button or IR remote)
   STANDBY → OFF (power removed)
   OFF → ON (power restored, device boots, restores last Speed+Mode from EEPROM)
```

**Power state is NOT broadcast over mesh** (no S/M messages on power transitions in any capture).

## BOOT/PROVISIONING state

```
   Power ON
     ↓
   ESP32 default SoftAP "ESP_<last-3-bytes-MAC>" (e.g., ESP_7B4D63) [~2-3 seconds]
     ↓
   painlessMesh.init("VORTICE_HRW ", "12345678", port=5555, ...)
     ↓
   StationScan.init() begins scanning for known SSIDs
     ↓
   If found, connect and join mesh
   If not found, start own AP (VORTICE_HRW ) and become mesh root
     ↓
   Begin NodeSync (type 5) and TimeSync (type 4) exchanges
     ↓
   Ready (S/M controllable)
```

**The ESP_7B4D63 is a TRANSIENT (~2-3 sec) ESP32 default SoftAP during boot.** It is NOT a permanent provisioning network. The Mesh network (VORTICE_HRW) starts as soon as the user code runs.

— End —
