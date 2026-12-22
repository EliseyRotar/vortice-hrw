# OTA ANALYSIS — Vortice 12443

Date: 2026-09-05 (session 3)

## painlessMesh OTA background (SOURCE VERIFIED)

painlessMesh has an OTA plugin (src/painlessmesh/ota.hpp) with message types:
- type 10: Announce (broadcast, md5/hardware/role/noPart)
- type 11: DataRequest (single, partNo)
- type 12: Data (single, base64 data)

The plugin is opt-in: `mesh.initOTA(role)` must be called by the application.

## Vortice OTA probes (OBSERVED)

Sent from registered node:
- type 10 Announce: `{"type":10,"dest":0,"from":X,"md5":"d41d8...","hardware":"ESP32","role":"","noPart":1}` → NO response
- type 11 DataRequest: `{"type":11,"dest":1367035235,...}` → NO response
- type 12 Data: `{"type":12,"dest":1367035235,...,"data":"AA=="}` → NO response

## Conclusion

The Vortice firmware does NOT implement the painlessMesh OTA plugin.
No OTA mechanism is exposed over the mesh.

## Firmware acquisition

- No public firmware found (searched Vortice site, web, APK sources)
- No OTA endpoint exists on the device
- No update mechanism documented in the manual
- Firmware analysis NOT POSSIBLE without hardware extraction (forbidden)

## Related findings

- The device briefly broadcast an OPEN network "ESP_7B4D63" (ESP32 default
  softAP SSID) with the same BSSID — likely a provisioning/boot state.
  No DHCP on that network. No services found.
- No HTTP, no mDNS, no SSDP, no other TCP/UDP services (full scan).
