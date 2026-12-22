#!/usr/bin/env python3
"""Vortice auto-start: connect WiFi, run mesh node, run dashboard."""
import subprocess
import time
import os
import sys
import socket
import random

ROOT = r"<PROJECT_DIR>"
SCRIPTS = os.path.join(ROOT, "scripts")
PROFILES = os.path.join(SCRIPTS, "profiles")
LOGS = os.path.join(ROOT, "logs")
CAPTURES = os.path.join(ROOT, "captures")
PROFILE_NAME = "v2_pw_pad12"
INTERFACE = "WiFi 2"
DEVICE = "10.77.99.1"
DEVICE_PORT = 5555
DASHBOARD_PORT = 8080

os.makedirs(LOGS, exist_ok=True)
os.makedirs(CAPTURES, exist_ok=True)

def log(msg, also_print=True):
    ts = time.strftime("%H:%M:%S")
    line = f"[{ts}] {msg}"
    if also_print:
        print(line, flush=True)
    with open(os.path.join(LOGS, "autostart.log"), "a", encoding="utf-8") as f:
        f.write(line + "\n")

def run(cmd, shell=True, capture=True, timeout=30):
    log(f"  $ {cmd}")
    try:
        r = subprocess.run(cmd, shell=shell, capture_output=capture, text=True, timeout=timeout)
        return r.returncode, r.stdout, r.stderr
    except Exception as e:
        return -1, "", str(e)

def ensure_wifi(max_retries=3):
    log("=== Step 1: WiFi connection ===")
    for i in range(max_retries):
        rc, out, err = run(f'netsh wlan show interface name="{INTERFACE}"')
        if "connected" in out and "VORTICE_HRW" in out:
            log(f"  already connected")
            return True
        log(f"  attempt {i+1}: connecting to {PROFILE_NAME}")
        run(f'netsh wlan connect name="{PROFILE_NAME}" interface="{INTERFACE}"')
        time.sleep(8)
    rc, out, err = run(f'netsh wlan show interface name="{INTERFACE}"')
    if "connected" in out and "VORTICE_HRW" in out:
        log("  connected!")
        return True
    log("  FAILED to connect")
    return False

def ensure_tcp_reachable(max_retries=5):
    log("=== Step 2: TCP 5555 reachability ===")
    for i in range(max_retries):
        try:
            s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            s.settimeout(3)
            s.connect((DEVICE, DEVICE_PORT))
            s.close()
            log("  TCP 5555 open")
            return True
        except Exception as e:
            log(f"  attempt {i+1}: {e}")
            time.sleep(3)
    return False

def start_mesh_node():
    log("=== Step 3: Start mesh node ===")
    log_dir = os.path.join(CAPTURES, f"autostart-{time.strftime('%Y%m%d-%H%M%S')}")
    os.makedirs(log_dir, exist_ok=True)
    node_id = random.randint(0x10000000, 0x7FFFFFFF) & 0xFFFFFFFF
    while node_id == 0x517B4D63:
        node_id = random.randint(0x10000000, 0x7FFFFFFF) & 0xFFFFFFFF
    log(f"  nodeId=0x{node_id:08X}, log_dir={log_dir}")
    out_log = os.path.join(log_dir, "out.log")
    err_log = os.path.join(log_dir, "err.log")
    # Use pythonw so it doesn't open a window. The mesh node runs forever (-d 0).
    cmd = f'start "VorticeMesh" /B python "{SCRIPTS}\\vortice_mesh_node.py" --node-id 0x{node_id:08X} --log "{log_dir}" > "{out_log}" 2> "{err_log}"'
    run(cmd)
    time.sleep(3)
    # Verify it started
    rc, out, _ = run('tasklist /FI "IMAGENAME eq python.exe"')
    log(f"  python processes:\n{out}")
    return log_dir

def start_dashboard():
    log("=== Step 4: Start dashboard ===")
    out_log = os.path.join(LOGS, "dashboard.out")
    err_log = os.path.join(LOGS, "dashboard.err")
    cmd = f'start "VorticeDash" /B python "{SCRIPTS}\\vortice_dashboard\\server.py" --port {DASHBOARD_PORT} > "{out_log}" 2> "{err_log}"'
    run(cmd)
    time.sleep(3)
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.settimeout(3)
        s.connect(("127.0.0.1", DASHBOARD_PORT))
        s.close()
        log(f"  dashboard up on http://127.0.0.1:{DASHBOARD_PORT}")
        return True
    except Exception as e:
        log(f"  dashboard check failed: {e}")
        return False

def main():
    log("===== Vortice Auto-Start =====")
    if not ensure_wifi():
        sys.exit(1)
    if not ensure_tcp_reachable():
        log("  device not reachable on TCP 5555, continuing anyway")
    log_dir = start_mesh_node()
    if not start_dashboard():
        log("  dashboard failed to start")
    log("===== Done. Mesh node and dashboard should be running. =====")
    log(f"  Mesh logs: {log_dir}")
    log(f"  Dashboard: http://127.0.0.1:{DASHBOARD_PORT}")
    log(f"  Auto-start log: {os.path.join(LOGS, 'autostart.log')}")
    log("")
    log("  NOTE (session 9): S/M control is NOT viable over mesh.")
    log("  Mesh shows current device state but does not apply commands.")
    log("  The dashboard is in MONITOR-ONLY mode.")

if __name__ == "__main__":
    main()
