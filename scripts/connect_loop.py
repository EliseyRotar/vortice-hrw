#!/usr/bin/env python3
"""Try to connect to VORTICE_HRW in a loop, watching for success."""
import subprocess
import time

def run(cmd, capture=True):
    return subprocess.run(["powershell", "-NoProfile", "-Command", cmd],
                          capture_output=capture, text=True, timeout=30).stdout

def get_state():
    r = run("(netsh wlan show interfaces) | Select-String 'State\\s+:\\s+(\\w+)' -AllMatches | ForEach-Object { $_.Matches[0].Groups[1].Value }")
    return [s.strip() for s in r.strip().splitlines() if s.strip()]

def get_scan():
    r = run("(netsh wlan show networks mode=bssid) | Select-String 'VORTICE_HRW|BSSID|Signal|Channel'")
    return r

print("=== OUI 42:91:51 ===")
print(get_scan())
print("---")
print("State:", get_state())

# Now loop: poll for Vortice visible, then immediately connect
last_seen = time.time()
attempts = 0
for iteration in range(60):
    scan = get_scan()
    if "VORTICE_HRW" in scan:
        last_seen = time.time()
        print(f"\n[t={iteration*3}s] VORTICE visible — attempting connect")
        attempts += 1
        # Try both adapters
        for iface in ["WiFi", "WiFi 2"]:
            run(f"netsh wlan connect name=VORTICE_HRW interface='{iface}' 2>$null | Out-Null")
            run(f"netsh wlan connect name=VORTICE_HRW_SAE interface='{iface}' 2>$null | Out-Null")
        time.sleep(2)
        state = get_state()
        print(f"  State: {state}")
        if any("connected" in s.lower() for s in state):
            print("CONNECTED!")
            break
    time.sleep(3)

print(f"\nDone. Last seen {time.time()-last_seen:.1f}s ago. Attempts={attempts}")