# 06 — SECOND-UNIT DEPENDENCIES

**Date:** 2026-09-10
**Status:** What 1-unit testing can and cannot prove

## Hardware constraint
The user has **ONE** physical HRW unit. This is a fundamental constraint that affects what can be conclusively proven.

## What 1-unit testing PROVES

| Feature | Proven? | How |
|---------|---------|-----|
| WiFi SSID/password/PSK | YES | WiFi scan, password recovery |
| BSSID/nodeId/AP IP chain | YES | WiFi + DHCP + mesh |
| painlessMesh protocol | YES | Wire format matches source |
| Device sends S/M on state change | YES | 195 type 8 messages |
| Device does NOT apply received S/M (from software) | YES | 10+ tests, 0 responses |
| Device accepts handshake from any node | YES | Multiple nodeIds, all accepted |
| Device never sends type 3/7/9/10/11/12 | YES | Exhaustive search, 0 found |
| Device never broadcasts sensor data | YES | 0 sensor values in 6+ hrs |
| AUTO NIGHT does not produce mesh traffic | YES | Light test, 0 messages |
| AUTO HR% not observed (not tested, but consistent) | MEDIUM | Manual + no observed auto events |
| Power-ON broadcasts S+M | YES | Mains cycle test |

## What 1-unit testing CANNOT prove

| Feature | Cannot prove because... |
|---------|------------------------|
| **Whether a real second HRW would apply S/M** | Requires second physical unit |
| **Whether S/M is used for state coordination between units** | Requires second unit to observe behavior |
| **Whether MASTER/SLAVE causes different unit behavior** | Requires second unit in different role |
| **Whether EVEN/ODD causes synchronization** | Requires two paired units |
| **Whether the device's S/M is consumed by another HRW** | Requires a second HRW listening |
| **Whether S/M causes any physical effect on a peer** | Requires a peer with observable motor |
| **The exact S/M broadcast timing (every X sec vs on-change-only)** | Cannot be observed on isolated unit |

## Critical unanswerable question

> "Does a real second HRW unit change its motor state when it receives S/M from a peer?"

This is **the most important unanswered question** about the Vortice mesh. With one unit, we cannot answer it.

## What we CAN say about second-unit behavior

Based on the manual:
- "The WiFi module creates a mesh wifi network to synchronize the units" → S/M IS used for synchronization
- "ONLY one MASTER per network" → implies MASTER is meaningful within a mesh
- "EVEN/ODD for coordinated ventilation" → implies roles matter

These suggest that:
- S/M is used for coordination between units
- Roles (MASTER/SLAVE/EVEN/ODD) affect behavior
- The synchronization has a functional purpose

But the manual does NOT say:
- "S/M controls other units"
- "S/M forces other units to mirror"

## Possible interpretations of the S/M broadcast

If a second HRW unit were available, the most likely behaviors are:

### Interpretation 1: S/M is a state mirror
- Unit A presses button → A sends S3
- Unit B receives S3 → B's motor also goes to S3
- This is "synchronization" in the strictest sense

### Interpretation 2: S/M is a status update (no effect on peers)
- Unit A presses button → A sends S3
- Unit B receives S3 → B does nothing
- Just "informing" other units of state

### Interpretation 3: S/M affects peer timing/coordination
- Unit A presses button → A sends S3
- Unit B receives S3 → B uses S3 for coordination (e.g., phase alignment)
- B's motor doesn't change directly but timing does

### Interpretation 4: S/M is for the user/operator
- Just for monitoring/display purposes
- Maybe the original Vortice app used to receive these?
- We confirmed no current Vortice app receives them

The 4 interpretations cannot be distinguished without a second unit.

## The "trust tree" hypothesis

A more nuanced model:
- The device uses painlessMesh's subs[] to track which nodes are in the mesh
- A node is "trusted" if it has been in subs[] for a while
- S/M from trusted nodes is applied, from new nodes is ignored

**Test that could verify this**: Wait 24 hours after joining, then try S/M. Compare with 5-minute-old connection.

We don't have time to do this test. But the data we have suggests:
- 0x12345678 has been in the device's subs for 2+ days
- Yet S/M from 0x12345678 still ignored (session 11 test)

This refutes the "trust tree" hypothesis (or at least: persistent membership does not grant trust).

## Possible second-unit tests (if a second unit becomes available)

| Test | Procedure | Expected outcome (Model A) | Expected outcome (Model B) |
|------|-----------|----------------------------|----------------------------|
| S/M from software → peer | Software sends S3, peer observes | Peer changes to S3 | Peer does nothing |
| S/M from peer → software | Peer sends S3, software observes | Software sees S3 | Same |
| S/M from software → both units | Send S3, both observe | Both change to S3 | Only sender's S/M |
| MASTER vs SLAVE behavior | Configure as MASTER vs SLAVE | MASTER controls, SLAVE follows | No difference |
| EVEN/ODD coordination | Two units, configure EVEN+ODD | They alternate phases | They act independently |

## Risk of false conclusion

The most likely FALSE conclusion is:
- "S/M from software is ignored" → extrapolated to "S/M is always ignored"
- Reality: S/M from software IS ignored, but S/M from a real second HRW might NOT be ignored
- The Vortice firmware might filter by some property of the source (not nodeId, not trust time)

## Strongest current statement

> "External software nodes cannot make the single tested HRW act on S/M. The strongest current supportable claim is that the device's mesh interface is effectively read-only for external software. A second physical HRW unit might interpret S/M differently, but this cannot be tested with the available equipment."

## What HA users should do

1. Use the HRW as a state observer (L2 capability)
2. Do not pretend to have control (it would be misleading)
3. For actual control, get a BRA.VO M (12164) which has real IoT
4. Wait for a future Vortice product with IoT support (no evidence one is coming)

## What the final verdict should reflect

The final verdict (D vs E from the 5 categories) should reflect:
- 1-unit testing proves read-only for software
- Multi-unit behavior is UNKNOWN
- Most likely (based on manual) is that the mesh does coordinate between HRW units
- The current product's mesh surface does not include any software-accessible control

## Conclusion

**The current project conclusions are valid for SOFTWARE-ONLY access via the existing mesh interface. They are NOT valid for HARDWARE-COORDINATED multi-unit behavior.**

If a second physical HRW unit becomes available, several conclusions would need re-verification. Until then, the user's question is best answered by:
- 1-unit software testing results (read-only)
- Manual's explicit documentation (synchronization, configuration via buttons)
- Inference from protocol design (no custom types, no command surface)
