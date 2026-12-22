# 05 — S/M SEMANTICS: WHY DOES THE DEVICE BROADCAST S/M?

**Date:** 2026-09-10
**Status:** Definitive analysis with falsification attempts

## The 5 semantic models

### MODEL A: device broadcasts S/M, OTHER HRW units receive, OTHER UNITS CHANGE MOTOR STATE

**Description:** The Vortice mesh is a control network. Each unit broadcasts its S/M. Other units receive and apply the change.

**Evidence for:**
- Manual says: "WiFi module creates a mesh network to SYNCHRONIZE the units" (synchronization implies coordination)
- "S/M broadcasts" pattern is consistent with state sharing
- The mesh exists for some purpose

**Evidence against:**
- Software nodes also receive these broadcasts (we observe them)
- If software nodes can receive but not apply, that's a bug in Vortice's filter
- More likely: the device broadcasts state, doesn't care who receives

**Test:** Send S/M from software node → does device apply? **No** (10+ tests).
This is consistent with "device broadcasts for other HRW units" but doesn't prove it.

### MODEL B: device broadcasts S/M, OTHER HRW units receive, OTHER UNITS USE FOR COORDINATION LOGIC ONLY

**Description:** The Vortice mesh is a coordination network. Each unit broadcasts its state. Other units receive and use it for timing/coordination but do NOT change their motor state.

**Evidence for:**
- Same as Model A
- This is a more nuanced version of the same idea
- Could explain why the device's own state doesn't change when it receives S/M (it's not a "command" but a "status")

**Test:** Cannot be distinguished from Model A with one unit. Would need two units to verify.

### MODEL C: device broadcasts state, callback intentionally ignores external commands from arbitrary nodes

**Description:** The Vortice firmware's onReceive callback has logic that filters out commands from "non-HRW" nodes. Only S/M from legitimate HRW peers (recognized by some criteria) is applied.

**Evidence for:**
- Could explain why software nodes fail (we're not "legitimate HRW")
- Manual describes unit-to-unit coordination

**Evidence against:**
- "Legitimate HRW" criteria would have to be defined in firmware
- No such criteria visible (no shared secret, no MAC allowlist, no role check)
- The dashboard uses nodeId 0x12345678 and also gets ignored when S/M is sent
- 0x12345678 has been in the device's mesh for days (subs[0]) yet S/M still ignored
- 0x517B4D63 impersonation causes connection close (duplicate nodeId)

**Test:** We already tested this (sessions 9, 10, 11). Trusted nodeId = same result. Impersonation = connection close. NO filtering criteria observed.

### MODEL D: S/M are event notifications only

**Description:** S/M is a notification that "I (the device) just changed to state S3". Other units are free to interpret this however they want (apply, ignore, log).

**Evidence for:**
- Same wire format used for all S/M
- Manual: "synchronization" is consistent with notifications
- Simplest explanation

**Evidence against:**
- Notification alone doesn't justify the mesh
- S/M would more naturally be embedded in NODE_SYNC subs if they were just metadata

**Test:** This is consistent with our observations. Cannot be disproven with one unit.

### MODEL E: DIFFERENT application messages are used for actual cross-unit control

**Description:** S/M is just one application message type. The "real" control between units uses a different message type (maybe custom types >= 13, or some other protocol).

**Evidence for:**
- We see only S/M in our 195 type 8 messages
- But there could be other types we're not capturing (we only see what the device sends in our sessions)

**Evidence against:**
- Custom types >= 13 NEVER observed (0 messages)
- Type 7 CONTROL is dead code (0 messages)
- Types 10/11/12 OTA never used (0 messages)
- No type 9 SINGLE from device (0 messages)
- The device uses ONLY type 8 BROADCAST (98%+ of its traffic)
- If there were a "real" control channel, it would have to be hidden — but we see all traffic (no encryption, no obfuscation)

**Test:** 0 evidence of any non-S/M application traffic. The S/M channel is the only one.

## Most likely model

Based on the evidence:

**MODEL D is most consistent with all observations.**

The S/M messages are event notifications:
- "I, the device, just changed to speed 3"
- "I, the device, just changed to mode 0"

Other HRW units would receive these and decide what to do (most likely: mirror the change for synchronized operation).

Software nodes also receive these but don't act on them (because they're not HRW units with motor controllers).

The Vortice firmware's onReceive callback either:
- Doesn't exist (no callback registered)
- Exists but does nothing (logs but doesn't act)
- Exists but has a filter that excludes software nodes (no evidence of such filter)

## The "software node not legitimate" hypothesis (Model C variant)

What COULD make software nodes "not legitimate"?
- nodeId in a specific range (we tested many - all fail)
- nodeId matching a specific pattern (no evidence)
- TCP source port in a specific range (no evidence)
- TCP connection requires a specific MAC address (no evidence)
- WiFi association requires a specific certificate (no WiFi certs observed)
- An undocumented "registration" step (no evidence)
- A timing requirement (connections must be within X seconds of device boot)

None of these are evidenced. The device accepts our connections, completes handshakes, and simply does not apply our S/M.

## What we CANNOT rule out

1. **A second real HRW might interpret S/M differently.** We have only 1 unit. If Vortice implemented a "trust tree" based on physical topology, a real second HRW might have access to commands we don't.

2. **The Vortice firmware might have a different code path for S/M in certain conditions** (e.g., only when AUTO functions are active, or only during specific time windows).

3. **A very specific bug or feature might require exact byte sequences** that we haven't tried.

But all of these are HYPOTHESES, not evidenced.

## What the manual explicitly says

From `analysis/manual_wifi_pages.txt`:
- "The WiFi module creates a mesh wifi network to synchronize the units"
- "The mesh network is identified by a particular SSID"
- All configuration (MASTER/SLAVE/EVEN/ODD/SSID) is via physical button sequences

The manual never says:
- "Software can send S/M to control the device"
- "S/M is a command protocol"
- "Other units send S/M to control this unit"

The manual's silence on software control is itself evidence that the device is NOT designed to be software-controlled.

## Test that would distinguish models

If we had a second real HRW unit, we could:
1. Set up a mesh with both units
2. Send S/M from software node
3. Observe whether the SECOND unit changes motor state in response

This would distinguish:
- Model A (both units change) from Model B (only the second unit changes)
- Model D (no unit changes) from Models A/B

Without a second unit, we cannot distinguish.

## Conclusion

**MODEL D is most likely**: S/M are event notifications that the device broadcasts. The device does not apply received S/M (confirmed by 10+ tests). The most parsimonious explanation is that the Vortice firmware's onReceive callback either doesn't exist or is a no-op.

**A second real HRW unit might interpret S/M differently** (Model A or B), but this cannot be tested with 1 unit.

**The user's concern ("device broadcasts S/M but ignores them") is resolved by:**
- The device's S/M is a one-way broadcast for other HRW units (or for diagnostic/debugging)
- The device's onReceive callback doesn't act on received S/M
- This is by design (per the manual: "synchronize" doesn't imply "control")

This conclusion is **HIGHLY LIKELY** but **NOT MATHEMATICALLY CERTAIN** without:
- A second physical HRW unit
- Or the Vortice firmware binary
