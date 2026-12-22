# BOOT PROVISIONING — Vortice 12443

Date: 2026-09-09 (session 5)

## The ESP_7B4D63 observation

Previous session observed a transient OPEN network "ESP_7B4D63" with
the same BSSID (42:91:51:7b:4d:63) as VORTICE_HRW.

## Analysis

ESP_7B4D63 = ESP32 default softAP SSID pattern: "ESP_" + last 6 hex
digits of the MAC (7B4D63). This is the ESP32's DEFAULT softAP name
used by the Arduino core when no custom SSID is set.

The Vortice firmware sets the softAP SSID to "VORTICE_HRW " (12-byte
padded). The ESP_7B4D63 network appears during BOOT, before the
firmware's WiFi initialization completes — a transient state where the
ESP32's default softAP is briefly active.

## What this means

1. NOT a provisioning mode (no protocomm, no HTTP observed)
2. NOT a bootloader state (bootloader doesn't run softAP)
3. It IS the ESP32 Arduino core's default softAP initialization
   happening before the Vortice firmware configures its own SSID
4. The window is brief (seconds) — explains why it was only observed
   once

## Test plan (requires user)

1. Start continuous WiFi scan (both adapters)
2. User power-cycles the device (mains off, wait 10s, mains on)
3. Capture: beacons, DHCP, TCP/UDP/HTTP/mDNS/SSDP during boot
4. Look for ESP_7B4D63 window and any services on it

## Status

UNKNOWN — pending user power-cycle. Low priority: the ESP_7B4D63
network is almost certainly just the default softAP flash during boot,
not a usable provisioning interface.
