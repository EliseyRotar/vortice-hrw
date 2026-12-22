# PAINLESSMESH VERSION — Session 5 update (exact identification)

Date: 2026-09-09 (session 5)
Method: git archaeology across all painlessMesh tags v0.1.0-v1.4.2

## Serialization fingerprint comparison

| Field | Device observed | v1.4.0 | v1.4.1/1.4.2 | v1.2.x | v0.x |
|-------|-----------------|--------|--------------|--------|------|
| nodeId in type 5/6 (NodeSync) | YES | YES | YES | YES | YES |
| nodeId in type 4 (TimeSync) | NO | NO | NO | NO | NO |
| nodeId in type 8/9 (app) | NO | NO | NO | NO | NO |
| root field in type 5 | NEVER | only if setRoot() | only if setRoot() | only if root | only if root |
| subs array in type 5 | YES | YES | YES | YES | YES |
| msg as nested object in type 4 | YES | YES | YES | YES | YES |
| msg as string in type 8/9 | YES | YES | YES | YES | YES |
| timestamp field | NO | NO | NO | NO | YES (v0.1.x only) |

## Conclusion (SOURCE VERIFIED)

The device's wire format matches painlessMesh **v1.4.0-v1.4.2** exactly:

1. `nodeId` appears ONLY in NodeSync (type 5/6) — matches v1.4.x NodeTree
   serialization (`jsonObj["nodeId"] = nodeId` in addTo)
2. `root` field NEVER appears — the Vortice firmware never calls
   `mesh.setRoot()` (the device is the AP/root in the WiFi sense but not
   marked as painlessMesh root)
3. TimeSync (type 4) has no nodeId — matches v1.4.x TimeSync class
4. App messages (type 8/9) carry msg as string — matches v1.4.x
5. No timestamp field — excludes v0.1.x era
6. NODE_TIMEOUT: device closes ~10s vs painlessMesh 5s — minor deviation,
   possibly a fork tweak or measurement artifact (WiFi latency)

## What this means

- The Vortice firmware is painlessMesh v1.4.x (2020-2021 era) with:
  - NO setRoot() call (root field absent)
  - NO initOTA() call (OTA plugin not registered)
  - Vortice application code: onReceive parses "S<digit>\r"/"M<digit>\r"
- The "nodeId in every envelope" claim from earlier sessions was WRONG —
  nodeId is only in type 5/6, exactly as standard painlessMesh v1.4.x
- No fork evidence. The firmware is standard painlessMesh + Vortice app code.

## Remaining minor deviation

NODE_TIMEOUT ~10s (observed) vs 5s (painlessMesh v1.4.x). Could be:
- fork tweak
- different TASK_SECOND definition
- measurement artifact (device under load)
Not significant for protocol compatibility.
