#!/usr/bin/env python3
"""Try connecting with various auth modes against the Vortice."""
import subprocess
import time
import os
import tempfile

def run_ps(snippet, capture=True):
    return subprocess.run(["powershell", "-NoProfile", "-Command", snippet],
                          capture_output=capture, text=True, timeout=30).stdout

def scan_for_vortice():
    out = run_ps("(netsh wlan show networks mode=bssid) | Select-String 'VORTICE|BSSID|Signal|Channel|Auth|Encryption|Radio'")
    if "VORTICE_HRW" not in out:
        return None
    # parse
    info = {}
    for line in out.splitlines():
        line = line.strip()
        if "BSSID 1" in line:
            info["bssid"] = line.split(":")[1].strip()
        elif "Signal" in line and "VORTICE" not in line:
            pass
        if "Channel" in line and ":" in line:
            try: info["channel"] = int(line.split(":")[1].strip().split()[0])
            except: pass
    # crude: just find the line containing VORTICE, then within it find BSSID and Signal and Channel
    return info

def make_profile(ssid, auth, encryption, key=None):
    hex_ssid = ''.join(f'{ord(c):02X}' for c in ssid)
    if auth == "OPEN":
        return f"""<?xml version="1.0"?>
<WLANProfile xmlns="http://www.microsoft.com/networking/WLAN/profile/v1">
  <name>{ssid}_{auth}</name>
  <SSIDConfig><SSID><hex>{hex_ssid}</hex><name>{ssid}</name></SSID></SSIDConfig>
  <connectionType>ESS</connectionType><connectionMode>manual</connectionMode>
  <MSM><security><authEncryption><authentication>{auth}</authentication><encryption>none</encryption><useOneX>false</useOneX></authEncryption></security></MSM>
</WLANProfile>"""
    elif auth == "WPA2PSK":
        # keyMaterial must be encrypted DPAPI blob OR plain (with protected=false)
        # We use protected=false with plaintext key (Windows accepts).
        return f"""<?xml version="1.0"?>
<WLANProfile xmlns="http://www.microsoft.com/networking/WLAN/profile/v1">
  <name>{ssid}_{auth}</name>
  <SSIDConfig><SSID><hex>{hex_ssid}</hex><name>{ssid}</name></SSID></SSIDConfig>
  <connectionType>ESS</connectionType><connectionMode>manual</connectionMode>
  <MSM><security><authEncryption><authentication>{auth}</authentication><encryption>{encryption}</encryption><useOneX>false</useOneX></authEncryption>
  <sharedKey><keyType>passPhrase</keyType><protected>false</protected><keyValue>{key}</keyValue></sharedKey></security></MSM>
</WLANProfile>"""
    elif auth == "WPA3SAE":
        return f"""<?xml version="1.0"?>
<WLANProfile xmlns="http://www.microsoft.com/networking/WLAN/profile/v1">
  <name>{ssid}_{auth}</name>
  <SSIDConfig><SSID><hex>{hex_ssid}</hex><name>{ssid}</name></SSID></SSIDConfig>
  <connectionType>ESS</connectionType><connectionMode>manual</connectionMode>
  <MSM><security><authEncryption><authentication>{auth}</authentication><encryption>{encryption}</encryption><useOneX>false</useOneX></authEncryption>
  <sharedKey><keyType>passPhrase</keyType><protected>false</protected><keyValue>{key}</keyValue></sharedKey></security></MSM>
</WLANProfile>"""

print("=== Scanning ===")
# wait until Vortice is visible
for i in range(120):
    r = scan_for_vortice()
    if r:
        print(f"  Vortice visible after {i}s")
        break
    time.sleep(1)
else:
    print("Vortice NOT visible after 120s")
    raise SystemExit(0)

# Disconnect any current attempts
run_ps("netsh wlan disconnect 2>$null")

profiles = [
    ("VORTICE_HRW_WPA2_AES_12345678", "WPA2PSK", "AES", "12345678"),
    ("VORTICE_HRW_WPA2_TKIP_12345678", "WPA2PSK", "TKIP", "12345678"),
    ("VORTICE_HRW_WPA3SAE_12345678", "WPA3SAE", "AES", "12345678"),
    ("VORTICE_HRW_OPEN", "OPEN", "none", None),
    ("VORTICE_HRW_WPA2_AES_vortice", "WPA2PSK", "AES", "vortice"),
    ("VORTICE_HRW_WPA2_AES_airguard", "WPA2PSK", "AES", "airguard"),
    ("VORTICE_HRW_WPA2_AES_VMC", "WPA2PSK", "AES", "VMC"),
    ("VORTICE_HRW_WPA2_AES_password", "WPA2PSK", "AES", "password"),
    ("VORTICE_HRW_WPA2_AES_12345678_0", "WPA2PSK", "AES", "12345678"),
]

for name, auth, encryption, key in profiles:
    xml = make_profile("VORTICE_HRW", auth, encryption, key)
    with tempfile.NamedTemporaryFile("w", delete=False, suffix=".xml", encoding="ascii") as f:
        f.write(xml); path = f.name
    res = run_ps(f"netsh wlan delete profile name='{name}' 2>$null; netsh wlan add profile filename='{path}' interface=WiFi user=all 2>&1")
    print(f"  Added {name}: {res.strip()}")

# Try each in turn while the Vortice is visible
attempts = 0
for i in range(60):
    if not scan_for_vortice():
        continue
    for name, *_ in profiles:
        run_ps(f"netsh wlan connect name='{name}' interface=WiFi 2>$null")
        attempts += 1
        time.sleep(0.5)
    time.sleep(2)
    state = run_ps("(netsh wlan show interfaces) | Select-String 'State\\s+:\\s+(\\w+)'")
    print(f"[t={i*3}s] state after {attempts} connects: {state.strip()}")
    if "connected" in state.lower():
        print("CONNECTED!")
        break

print("Done")