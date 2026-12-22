#!/usr/bin/env python3
"""
Test if the ORIGINAL trusted nodeId 0x12345678 makes a difference.

The original fake_vortice_mesh_node used 0x12345678. The dashboard uses 0x12345678.
This nodeId has been in the device's mesh for days. Does the device apply S/M from it?
"""
import socket, time, json, sys, os, random

HOST = '10.77.99.1'
PORT = 5555
# Try the trusted original nodeId
NODE_ID = 0x12345678
DEVICE_NODE_ID = 0x517B4D63

LOG_DIR = r"<PROJECT_DIR>\captures\session10-trusted-nodeid"
os.makedirs(LOG_DIR, exist_ok=True)
LOG_FILE = open(os.path.join(LOG_DIR, f"trusted-test.log"), "w", encoding="utf-8")

def log(msg):
    ts = time.strftime("%H:%M:%S.") + f"{int(time.time()*1000)%1000:03d}"
    line = f"[{ts}] {msg}"
    print(line)
    LOG_FILE.write(line + "\n")
    LOG_FILE.flush()

def send_json(s, obj, label=''):
    payload = json.dumps(obj, separators=(',', ':')).encode() + b'\x00'
    s.sendall(payload)
    log(f"  SENT {label}")

def recv_loop(s, end, label=''):
    app = []
    hs = []
    while time.time() < end:
        try:
            data = s.recv(8192)
            if not data:
                log(f"  CONN CLOSED during {label}")
                return app, hs, False
            for f in data.split(b'\x00'):
                if not f.strip():
                    continue
                try:
                    j = json.loads(f)
                except Exception:
                    continue
                t = j.get('type')
                if t == 4:
                    msg = j.get('msg', {})
                    mt = msg.get('type')
                    if mt == 0:
                        nt = int(time.monotonic() * 1_000_000) & 0xFFFFFFFF
                        send_json(s, {'type': 4, 'dest': j['from'], 'from': NODE_ID, 'msg': {'type': 1, 't0': nt}}, 'TIME_REQUEST')
                    elif mt == 1:
                        nt1 = int(time.monotonic() * 1_000_000) & 0xFFFFFFFF
                        nt2 = int(time.monotonic() * 1_000_000) & 0xFFFFFFFF
                        send_json(s, {'type': 4, 'dest': j['from'], 'from': NODE_ID, 'msg': {'type': 2, 't0': msg.get('t0', 0), 't1': nt1, 't2': nt2}}, 'TIME_REPLY')
                elif t == 5:
                    send_json(s, {'nodeId': NODE_ID, 'type': 6, 'dest': j['from'], 'from': NODE_ID}, 'NS_REPLY')
                    hs.append(j)
                    log(f"  RECV type5 subs={j.get('subs')}")
                elif t == 6:
                    hs.append(j)
                    log(f"  RECV type6 subs={j.get('subs')}")
                elif t in (8, 9):
                    app.append(j)
                    log(f"  *** APP: {j}")
                else:
                    log(f"  RECV type={t}: {j}")
        except socket.timeout:
            pass
    return app, hs, True

log(f"=== Trusted nodeId test: 0x{NODE_ID:08X} ===")
log(f"Connecting to {HOST}:{PORT}...")
s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
s.settimeout(10)
s.connect((HOST, PORT))
log("Connected")

# Phase 1: Wait for device NS, reply, send our NS
app, hs, alive = recv_loop(s, time.time() + 15, 'phase 1')
if not alive:
    log("Connection died during phase 1")
    s.close()
    sys.exit(1)

send_json(s, {'nodeId': NODE_ID, 'type': 5, 'dest': 0, 'from': NODE_ID}, 'OUR NS')
app, hs, alive = recv_loop(s, time.time() + 8, 'after our NS')
if not alive:
    s.close()
    sys.exit(1)

# Phase 2: Time sync
send_json(s, {'type': 4, 'dest': DEVICE_NODE_ID, 'from': NODE_ID, 'msg': {'type': 0}}, 'TIME_SYNC_REQ')
app, hs, alive = recv_loop(s, time.time() + 10, 'time sync')
if not alive:
    s.close()
    sys.exit(1)

# Phase 3: Send S3 broadcast - "trusted" nodeId
log("\n=== Phase 3: S3 broadcast from TRUSTED nodeId ===")
test_s3 = 'S3\\r'
send_json(s, {'type': 8, 'dest': 0, 'from': NODE_ID, 'msg': test_s3}, 'S3 bcast')
app, hs, alive = recv_loop(s, time.time() + 15, 'after S3')
log(f"  After S3: {len(app)} app msgs")
for a in app:
    log(f"    {a}")

# Phase 4: Send M0 broadcast
log("\n=== Phase 4: M0 broadcast from TRUSTED nodeId ===")
test_m0 = 'M0\\r'
send_json(s, {'type': 8, 'dest': 0, 'from': NODE_ID, 'msg': test_m0}, 'M0 bcast')
app, hs, alive = recv_loop(s, time.time() + 15, 'after M0')
log(f"  After M0: {len(app)} app msgs")
for a in app:
    log(f"    {a}")

# Phase 5: S5 broadcast
log("\n=== Phase 5: S5 broadcast from TRUSTED nodeId ===")
test_s5 = 'S5\\r'
send_json(s, {'type': 8, 'dest': 0, 'from': NODE_ID, 'msg': test_s5}, 'S5 bcast')
app, hs, alive = recv_loop(s, time.time() + 15, 'after S5')
log(f"  After S5: {len(app)} app msgs")
for a in app:
    log(f"    {a}")

# Phase 6: Long listen
log("\n=== Phase 6: Long listen 60s ===")
app, hs, alive = recv_loop(s, time.time() + 60, 'long listen')
log(f"  Long listen: {len(app)} app msgs")
for a in app:
    log(f"    APP: {a}")

log("Done")
s.close()
LOG_FILE.close()
