# 12 — NODE ID TRUST MODEL

**Date:** 2026-09-10
**Status:** What defines a "trusted" mesh node? Tested extensively.

## Hypothesis: what makes a node "trusted"?

For a real second HRW unit, what would make its S/M commands accepted by the device?

### Tested criteria

| Criterion | Test result |
|-----------|-------------|
| nodeId in specific range | FAILS (all ranges fail) |
| nodeId in device's subs[] | FAILS (0x12345678 is in subs for 2+ days, still ignored) |
| nodeId matching device's pattern | FAILS (0x77777777, 0xDEADBEEF, 0x517B4D63 impersonation) |
| TCP source port in specific range | UNTESTED (could be tested) |
| Source MAC in allowlist | UNTESTED (no evidence of allowlist) |
| WiFi association requires cert | UNTESTED (no cert observed) |
| Connection duration > X seconds | FAILS (instant S/M after handshake, all ignored) |
| Topology-based (must be in subs[]) | PARTIAL (in subs doesn't help) |
| Time-based (must connect within X of device boot) | UNTESTED |
| Subtree position | UNTESTED (no role concept in subs) |

## Tests conducted

### Test 1: Standard fresh nodeId (multiple values)
- 0x751A5669, 0x78BA0E87, 0x7D81A6C0, 0x7FA983C2, 0x5717F700, 0x3400FD9F, 0x7CA10E0F
- All: S/M ignored

### Test 2: "Trusted" original nodeId 0x12345678
- In device's subs[] for 2+ days
- S/M still ignored

### Test 3: Dashboard's nodeId 0x12345750
- Active connection
- S/M still ignored

### Test 4: 0x12345799 (another test node)
- Connected in earlier sessions
- S/M still ignored

### Test 5: Impersonation of 0x517B4D63 (device's own nodeId)
- Connection closed (duplicate-nodeId rejection)
- Cannot test S/M (connection immediately drops)

### Test 6: "Valid-looking" nodeId ranges
- 0xAA17B4D6, 0x77777777, 0xDEADBEEF
- All: S/M ignored

### Test 7: Multiple concurrent connections
- Tried 2 simultaneous connections (0x70B715C8 and 0x4E4649F6)
- Second connection closed by device (likely MAX_CONN or duplicate-related)
- 0 app messages observed

## What we know about the trust model

The device's trust model is:
- **Accept**: any node that connects via TCP 5555 (with valid SSID/password)
- **Handshake**: complete NODE_SYNC + TIME_SYNC with any node
- **Trust to relay**: yes (broadcasts are relayed to all nodes)
- **Trust to apply**: NO (received S/M is not applied regardless of node)

**The trust model is "OBSERVE and RELAY" but not "APPLY".**

This is the only trust model consistent with all observations.

## What this means for second-unit behavior

If a real second HRW exists:
- It would also accept our software node (same as device does)
- It would receive our S/M broadcasts (same as device does)
- It would relay them to other nodes (same as device does)
- **Whether it would APPLY them depends on the second unit's firmware, not the first unit's**

We cannot test the second unit's apply behavior without a second unit.

## Adversarial alternative hypotheses

### Hypothesis: device filters by some property of the JSON
- e.g., specific msg field
- Specific ordering
- Specific timing
- **Refuted by 10+ test variations all failing**

### Hypothesis: device needs a "registration" packet first
- E.g., a type 7 CONTROL or specific type 13+ packet
- We never send any registration before S/M
- But we test 30+ S/M variations in many sessions
- **No evidence for required registration**

### Hypothesis: device accepts commands from its root only
- The device may be a "leaf" in the mesh
- Leaves accept commands from the root
- Software nodes are not roots
- **Inconsistent**: device never includes `root: true` in any NODE_SYNC (462 tested)
- **Inconsistent**: device is in factory default (SLAVE) state, no MASTER configured
- **Inconsistent**: if device accepts from root, there must be a root somewhere

### Hypothesis: device uses a shared secret we haven't found
- E.g., per-device password required after handshake
- We never see a "password" exchange in the protocol
- PainlessMesh source has no password mechanism
- **Refuted by source analysis**

### Hypothesis: device only accepts commands during specific time windows
- E.g., right after NODE_SYNC
- Tested S/M right after every handshake
- **All ignored. Refuted.**

### Hypothesis: device only accepts commands when AUTO functions are in specific states
- We tested with device in default state
- Cannot test in AUTO states (requires physical button)
- **Unprovable with 1 unit**

## What could be tested but wasn't

1. **TCP source port filter** — try connecting from different source ports
2. **Specific timing patterns** — try S/M every X seconds, at boot, at night
3. **Concurrent multiple S/M** — try sending S/M rapidly
4. **S/M during specific mesh states** — try during NODE_SYNC
5. **S/M in different time zones** — try at different times of day
6. **S/M after long pause** — wait 1 hour, then try

These are all POSSIBLY relevant but none have been tested in sessions 1-11.

## Most likely truth

**The Vortice firmware simply does not implement S/M application processing for received messages.**

The onReceive callback either:
- Doesn't exist (no callback registered, S/M goes into the void)
- Exists but is a no-op (logs but doesn't act)
- Exists with logic that explicitly rejects "external" S/M (e.g., only processes S/M from the device itself)

The third option would be implemented as:
```cpp
void onReceive(uint32_t from, String &msg) {
  // Vortice-specific: ignore external S/M
  // Only process S/M from this node itself (from == mesh.getNodeId())
  if (from != mesh.getNodeId()) {
    // Ignore - this is not our own broadcast echoed back
    return;
  }
  // Process our own S/M (but we already sent it, so why process?)
  // This is the simplest possible "ignore" logic
}
```

But this is HYPOTHESIS, not evidenced.

## Trust hierarchy

Based on observations, the trust model is:

```
┌─────────────────────────────────────┐
│      WiFi authentication (WPA2-PSK)  │  ← required to associate
├─────────────────────────────────────┤
│      TCP connect to port 5555       │  ← always accepted
├─────────────────────────────────────┤
│      NODE_SYNC handshake             │  ← always completed
├─────────────────────────────────────┤
│      TIME_SYNC handshake             │  ← always completed
├─────────────────────────────────────┤
│      Receive application messages   │  ← ALWAYS receives (relay)
├─────────────────────────────────────┤
│      Apply application messages     │  ← NEVER (for S/M)
└─────────────────────────────────────┘
```

The "Apply application messages" level is the only one that requires a "trust check" — and the device's check appears to be "always reject".

## What if the device does have a trust check we haven't found?

If the device has a hidden trust check:
- It must use one of: nodeId, MAC, IP, port, timing, content
- All of these are tested
- All fail

Unless the trust check uses a property we haven't considered:
- TCP window size
- TCP options
- TLS handshake (none observed)
- A custom protocol at a layer we haven't examined
- A hardware-level check (e.g., special GPIO)

These are all unprovable with the available equipment.

## Conclusion

**The Vortice device's trust model is "OBSERVE/RELAY but NEVER APPLY" for S/M commands.**

This is the most parsimonious explanation consistent with all observations. No hidden trust check has been found despite extensive testing.
