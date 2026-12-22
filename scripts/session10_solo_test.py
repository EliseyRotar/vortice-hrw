#!/usr/bin/env python3
"""
Test S/M with fresh nodeId, but ensure no other node is connected.
- Background mesh node has been killed
- Only the dashboard is using 0x12345678
- We use a fresh nodeId
- Test: send S3 broadcast, check if device applies it
"""
import socket, time, json, sys, os, random

HOST = '10.77.99.1'
PORT = 5555
NODE_ID = random.randint(0x10000000, 0x7FFFFFFF) & 0xFFFFFFFF
while NODE_ID == 0x517B4D63 or NODE_ID == 0x12345678:
    NODE_ID = random.randint(0x10000000, 0x7FFFFFFF) & 0xFFFFFFFF
DEVICE_NODE_ID = 0x517B4D63

LOG_DIR = r"<PROJECT_DIR>\captures\session10-solo-test"
os.makedirs(LOG_DIR, exist_ok=True)
LOG_FILE = open(os.path.join(LOG_DIR, f"node-{NODE_ID:08X}.log"), "w", encoding="utf-8")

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
                        send_json(s, {'type': 4, 'dest': j['from'], 'from': NODE_ID, 'msg': {'type': 1, 't0': nt}}, 'TIME_REQ')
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

log(f"=== Solo test: nodeId=0x{NODE_ID:08X} ===")
log(f"Connecting to {HOST}:{PORT}...")
s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
s.settimeout(10)
s.connect((HOST, PORT))
log("Connected")

# Wait for device NS, reply, send our NS
app, hs, alive = recv_loop(s, time.time() + 12, 'phase 1')
if not alive:
    log("Connection died during phase 1")
    s.close()
    sys.exit(1)

send_json(s, {'nodeId': NODE_ID, 'type': 5, 'dest': 0, 'from': NODE_ID}, 'OUR NS')
app, hs, alive = recv_loop(s, time.time() + 8, 'after our NS')
if not alive:
    s.close()
    sys.exit(1)

# Time sync
send_json(s, {'type': 4, 'dest': DEVICE_NODE_ID, 'from': NODE_ID, 'msg': {'type': 0}}, 'TIME_SYNC_REQ')
app, hs, alive = recv_loop(s, time.time() + 10, 'time sync')
if not alive:
    s.close()
    sys.exit(1)

# Stabilize 5s
log("\n=== Stabilize 5s ===")
recv_loop(s, time.time() + 5, 'stabilize')

# Now test S3 broadcast
log("\n=== S3 broadcast ===")
send_json(s, {'type': 8, 'dest': 0, 'from': NODE_ID, 'msg': 'S3\\r'}, 'S3 bcast')
app, hs, alive = recv_loop(s, time.time() + 15, 'after S3')
log(f"  S3: {len(app)} app msgs")

# S3 single to device
log("\n=== S3 single to device ===")
send_json(s, {'type': 9, 'dest': DEVICE_NODE_ID, 'from': NODE_ID, 'msg': 'S3\\r'}, 'S3 single')
app, hs, alive = recv_loop(s, time.time() + 15, 'after S3 single')
log(f"  S3 single: {len(app)} app msgs")

# M0 broadcast
log("\n=== M0 broadcast ===")
send_json(s, {'type': 8, 'dest': 0, 'from': NODE_ID, 'msg': 'M0\\r'}, 'M0 bcast')
app, hs, alive = recv_loop(s, time.time() + 15, 'after M0')
log(f"  M0: {len(app)} app msgs")

# M3 broadcast
log("\n=== M3 broadcast ===")
send_json(s, {'type': 8, 'dest': 0, 'from': NODE_ID, 'msg': 'M3\\r'}, 'M3 bcast')
app, hs, alive = recv_loop(s, time.time() + 15, 'after M3')
log(f"  M3: {len(app)} app msgs")

# Long listen
log("\n=== Long listen 30s ===")
app, hs, alive = recv_loop(s, time.time() + 30, 'long listen')
log(f"  Long listen: {len(app)} app msgs")
for a in app:
    log(f"    APP: {a}")

log("Done")
s.close()
LOG_FILE.close()
