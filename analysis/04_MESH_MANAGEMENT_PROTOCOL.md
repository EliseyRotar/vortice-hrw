# 04 — MESH MANAGEMENT PROTOCOL (MASTER/SLAVE/EVEN/ODD/SSID)

Date: 2026-09-10
Status: **NOT TESTABLE LIVE**; analysis from official manual + captured observations

## What the official manual documents (from `analysis/manual_wifi_pages.txt` and `analysis/manual_remote_pages.txt`)

The device has a "programming mode" entered by pressing VELOCITÀ + MODALITÀ + FUNZIONE simultaneously. From there, button sequences configure:

| Function | Sequence | Confirm |
|----------|----------|---------|
| Set MASTER | M M V V F F | M |
| Set SLAVE | M M V V F F | V |
| Set EVEN | V V F F M M | V |
| Set ODD | V V F F M M | F |
| Set unique SSID (on MASTER) | M M V V M M | V |
| Global SSID reset (all units) | M V F M V F | M |
| Local SSID reset (single SLAVE) | M M V V M M | V |

After confirmation, all 5 speed LEDs blink briefly. After 20 seconds without confirmation, the device returns to normal operation without changes.

## Critical observations

1. **The Vortice manual is silent on whether any of these operations produce mesh traffic.** It only documents physical behavior (LEDs blink).

2. **The Vortice manual does not document any network command for these operations.** They are explicitly "physical button sequences".

3. **painlessMesh v1.4.2 source is silent on any "Vortice-specific" commands.** The library is generic. Any application-specific commands would have to be implemented in Vortice's user code on top of the painlessMesh API.

4. **The Vortice HRU/HRW/HRU-NETI/BRAVO products use a different app code path (TI SimpleLink / Bravosmarthome.com / AWS Amplify), but the mesh management features are exclusively in the physical button programming mode** (per the manual).

## Inference: do programming mode operations produce mesh traffic?

**Hypothesis: NO.**

Reasons:
- The Vortice manual's silence suggests this is a purely local operation
- No app broadcasts for "MASTER changed" or "EVEN set" have ever been observed in any capture
- painlessMesh v1.4.2 does not have any built-in mechanism to broadcast configuration changes; it only supports S/M application messages and the standard mesh management (NODE_SYNC, TIME_SYNC)

**However, there is one possibility:** the device might broadcast the new S/M state immediately after exiting programming mode (because the function change might also affect the current state). This would be observable as a "burst" of S/M messages with no physical button press. **No such burst has been observed in any existing capture.**

## Programming traffic capture procedure (recommended)

### Prerequisites
- WiFi connection to device
- Connected software node (NODE_SYNC complete)
- TIME_SYNC active
- Continuous packet capture (raw + parsed)

### Step 1: Baseline
- Note current state (S, M, master/slave, even/odd, SSID)
- Capture for 2 minutes (should see ~2 NODE_SYNC, ~2 TIME_SYNC, NO app messages unless user interacts)

### Step 2: Enter programming mode
- Press all 3 buttons simultaneously
- Hold for >2 seconds
- All 5 speed LEDs should blink
- Capture for 30 seconds (programming mode time-out)
- Look for: any new mesh packet type, any new S/M, any MFG/Vendor IE, any TDLS, anything out of the ordinary

### Step 3: Set SLAVE (most common state)
- Press M M V V F F then V
- Capture for 30 seconds
- Look for: same as above
- Repeat for: MASTER, EVEN, ODD, unique SSID, global SSID reset, local SSID reset

### Step 4: Diff and analyze
- Compare before/after packet stream
- Any new type 8 payload
- Any type 9
- Any type 3 (TIME_DELAY)
- Any new JSON field
- Any change in NODE_SYNC subs array (would indicate topology change)
- Any new MAC address or BSSID

## Expected outcomes (predictions)

Based on the manual's silence and the lack of any Vortice-specific code in painlessMesh, I predict:
- Programming mode entry: NO mesh traffic (or at most a brief disconnect/reconnect)
- MASTER/SLAVE change: NO mesh traffic (only WiFi layer change if SSID is changed)
- EVEN/ODD change: NO mesh traffic (local EEPROM write)
- SSID change: WiFi layer disconnects/reconnects (visible in beacon changes), no application-level mesh traffic
- Global SSID reset: All units reboot, lose connections, then rejoin with new SSID (visible as multiple disconnects)
- Local SSID reset: Single unit reboots (visible as one disconnect)

If any application-level mesh traffic is observed, it would be a **major discovery** indicating Vortice has implemented undocumented mesh commands.

— End —
