# 08 — SSID MANAGEMENT REAUDIT

**Date:** 2026-09-10
**Status:** WiFi-layer only, not mesh-layer

## Manual documentation (DOCUMENTED, HIGH)

From `analysis/manual_wifi_pages.txt` (cod. 5.671.084.784, 2026-05-27):

### Set unique SSID (on MASTER unit)
- Entry: SPEED + MODE + FUNCTION simultaneously (>2 sec)
- Sequence: MODE - MODE - SPEED - SPEED - MODE - MODE
- Confirm: press SPEED within 20 sec
- "All speed LEDs from 1 through 5 will briefly blink to indicate that SSID = VOR_XXXXXXXX has been set on EACH SINGLE UNIT IN THE NETWORK"

### Reset mesh SSID (global, all units)
- Entry: SPEED + MODE + FUNCTION simultaneously
- Sequence: MODE - SPEED - FUNCTION - MODE - SPEED - FUNCTION
- Confirm: press MODE within 20 sec
- "Reset the SSID = VORTICE_HRW (default) FOR ALL UNITS ON THE NETWORK"

### Reset mesh SSID (local, single SLAVE)
- Sequence: MODE - MODE - SPEED - SPEED - MODE - MODE
- Confirm: press SPEED
- "Reset the SSID = VORTICE_HRW (default) FOR THE SINGLE UNIT ONLY"

## SSID generation formula (DOCUMENTED)

> "The last 4 hexadecimal digits of the MAC Address (UAA = Unique Address Assignment) of the master unit are used to generate the unique SSID of the network: VOR_XXXXXXXX (e.g. VOR_34F5E4E7)"

Format: `VOR_` + 8 hex chars (4 bytes)

For our device: BSSID 42:91:51:7b:4d:63, last 4 bytes = 51:7b:4d:63
Expected SSID if set: `VOR_517B4D63`

(Note: this assumes the last 4 BYTES. The wording "last 4 hex digits" could be interpreted as last 2 bytes = 4 hex digits. The format `VOR_XXXXXXXX` (8 hex chars) is more consistent with 4 bytes.)

## Current SSID observation (LIVE)

`netsh wlan show networks mode=bssid`:
- Only `VORTICE_HRW ` visible (12 bytes, trailing space)
- BSSID 1: 42:91:51:7b:4d:63 (signal 48%)
- No `VOR_XXXXXXXX` SSID detected

**Conclusion:** The device has not been through the "Set unique SSID" programming sequence. It is in factory default (SLAVE) state.

## What SSID management produces at each layer

| Layer | What happens |
|-------|--------------|
| 802.11 | New SSID broadcast on new channel (1 → maybe different) |
| DHCP | DHCP server may restart, clients need new lease |
| TCP 5555 | All existing connections drop (WiFi change) |
| painlessMesh | New connections, handshake restarts |
| Application | May or may not broadcast state restore S+M (per power-cycle observation) |

## Hidden network traffic during SSID change

If the device is the MASTER and changes its SSID:
- WiFi layer: 802.11 beacon changes to new SSID
- WiFi layer: All clients see the SSID disappear (if they don't re-associate to new SSID)
- Mesh layer: All TCP connections drop
- Mesh layer: When clients re-associate to new SSID, they reconnect to TCP 5555
- Mesh layer: New handshakes occur (NODE_SYNC, TIME_SYNC)
- Application layer: S+M may be broadcast (state restore) on boot

**No "hidden" mesh traffic is required for SSID change.** The SSID change is purely a WiFi-layer operation.

## Could SSID change have hidden mesh-layer effects?

### Hypothesis: SSID change triggers a special mesh packet
- E.g., "new SSID = VOR_517B4D63" broadcast to mesh peers
- No such packet observed in any capture
- 0 packets of any type containing SSID string
- **Refuted by evidence**

### Hypothesis: SSID change causes topology change visible in NODE_SYNC
- E.g., subs[] changes after SSID change
- subs[] is always 1-2 entries, no special pattern
- **Inconsistent with no observed special packet**

### Hypothesis: SSID change requires app-layer coordination
- Other units need to know the new SSID
- This is done at the WiFi layer (they re-associate to the new SSID)
- No mesh-layer coordination needed
- **Not required, not observed**

## Multi-network SSID behavior

The manual says:
- "In the case of two installed networks (e.g., two apartments), switch off the units that are not part of the network to prevent them from being assigned the same SSID"
- "Or, if there are units with unknown SSIDs or different from the network SSID, set each unit to SLAVE mode"

This suggests:
- The unique SSID is per-mesh, not per-unit
- All units in the same mesh use the same SSID
- Other units in adjacent networks would need to be set to SLAVE to use the default SSID

**The SSID is a WiFi-layer property that defines mesh membership. There is no mesh-layer "SSID registration" packet.**

## Live test procedure (HUMAN ACTION REQUIRED)

1. **Baseline:** capture SSID, mesh, device state
2. **Set device as MASTER** (via button sequence)
3. **Capture:** any new mesh packet, any change in NODE_SYNC
4. **Set unique SSID** (via button sequence)
5. **Wait 30s for SSID to change**
6. **Capture:** any new SSID, any new packet, any change in NODE_SYNC
7. **Reconnect** to the new SSID
8. **Verify** new SSID is `VOR_517B4D63` (last 4 bytes of BSSID)
9. **Try global SSID reset**
10. **Capture:** SSID reverts to `VORTICE_HRW `

## Predicted outcomes

| Operation | Predicted SSID | Predicted mesh traffic |
|-----------|-----------------|------------------------|
| Set unique SSID | `VOR_517B4D63` | All connections drop, re-establish |
| Local SSID reset | `VORTICE_HRW ` | All connections drop, re-establish |
| Global SSID reset | `VORTICE_HRW ` | All paired units reset, drop, re-establish |
| Set MASTER (no SSID change) | Unchanged | Unchanged (no `root: true` expected) |
| Set SLAVE (no SSID change) | Unchanged | Unchanged |

**No hidden mesh-layer packets predicted for any SSID operation.**

## Current state evidence

- Device is in factory default (SLAVE) state
- SSID is `VORTICE_HRW ` (12 bytes)
- Password is `12345678    ` (12 bytes, 4 trailing spaces)
- WiFi scan confirms only this SSID
- The 12-byte padded password is the firmware's fixed buffer
- The 12-byte padded SSID is the firmware's fixed buffer

The 12-byte padding is a firmware quirk (fixed-size buffers for SSID and password). It is NOT a hidden protocol.

## Conclusion

**SSID management is WiFi-layer only. Not mesh-layer.**

- L0 (documented): SSID management is physical button programming
- L2 (observed): Current SSID is readable via WiFi scan
- L3 (rejected): No way to remotely set SSID via mesh
- L2 (read-only): Current SSID = "VORTICE_HRW "

**HUMAN ACTION REQUIRED** to verify Set unique SSID behavior, but predicted: pure WiFi-layer change, no hidden mesh traffic.
