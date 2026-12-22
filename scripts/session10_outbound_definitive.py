#!/usr/bin/env python3
"""
Definitive S/M outbound control test.

The session 9 result needs to be re-verified with the cleanest possible approach:
1. Connect to device
2. Receive device's NODE_SYNC (we learn device's nodeId)
3. Reply with type 6 (NODE_SYNC_REPLY)
4. Send our type 5 (NODE_SYNC_REQUEST)
5. Receive device's type 6 reply
6. Wait for device to send us a TIME_SYNC
7. Reply to TIME_SYNC with proper t0,t1,t2
8. Continue syncing for 5+ seconds to ensure stability
9. Then send a properly-formatted S3 broadcast
10. Then send a properly-formatted S3 single to device
11. Continue listening 30+ seconds
12. Check if any S3 echo, M0, S1, or other app message arrives
"""
import socket, time, json, sys, random, os

HOST = '10.77.99.1'
PORT = 5555
NODE_ID = random.randint(0x10000000, 0x7FFFFFFF) & 0xFFFFFFFF
while NODE_ID == 0x517B4D63:
    NODE_ID = random.randint(0x10000000, 0x7FFFFFFF) & 0xFFFFFFFF
DEVICE_NODE_ID = 0x517B4D63

LOG_DIR = r"<PROJECT_DIR>\captures\session10-soutbound"
os.makedirs(LOG_DIR, exist_ok=True)
LOG_FILE = open(os.path.join(LOG_DIR, f"test-{NODE_ID:08X}.log"), "w", encoding="utf-8")

def log(msg):
    ts = time.strftime("%H:%M:%S.") + f"{int(time.time()*1000)%1000:03d}"
    line = f"[{ts}] {msg}"
    print(line)
    LOG_FILE.write(line + "\n")
    LOG_FILE.flush()

def send_json(s, obj, label=''):
    payload = json.dumps(obj, separators=(',', ':')).encode() + b'\x00'
    s.sendall(payload)
    log(f"  SENT {label} {payload.hex()}")

def recv_loop(s, end, label=''):
    """Read until end-time. Returns (app_msgs, handshake_msgs, alive)."""
    app = []
    hs = []
    node_time = int(time.monotonic() * 1_000_000) & 0xFFFFFFFF
    last_t0 = 0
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
                if t == 4:  # TIME_SYNC
                    msg = j.get('msg', {})
                    mt = msg.get('type')
                    if mt == 0:  # TIME_SYNC_REQUEST - send TIME_REQUEST
                        nt = int(time.monotonic() * 1_000_000) & 0xFFFFFFFF
                        send_json(s, {'type': 4, 'dest': j['from'], 'from': NODE_ID, 'msg': {'type': 1, 't0': nt}}, 'TIME_REQUEST')
                    elif mt == 1:  # TIME_REQUEST - send TIME_REPLY
                        nt1 = int(time.monotonic() * 1_000_000) & 0xFFFFFFFF
                        nt2 = int(time.monotonic() * 1_000_000) & 0xFFFFFFFF
                        send_json(s, {'type': 4, 'dest': j['from'], 'from': NODE_ID, 'msg': {'type': 2, 't0': msg.get('t0', 0), 't1': nt1, 't2': nt2}}, 'TIME_REPLY')
                    else:
                        hs.append(j)
                        log(f"  RECV type4 msg.type={mt}: {j}")
                elif t == 5:  # NODE_SYNC_REQUEST - reply
                    send_json(s, {'nodeId': NODE_ID, 'type': 6, 'dest': j['from'], 'from': NODE_ID}, 'NS_REPLY')
                    hs.append(j)
                    log(f"  RECV type5 (NS_REQ) subs={j.get('subs')}")
                elif t == 6:  # NODE_SYNC_REPLY
                    hs.append(j)
                    log(f"  RECV type6 (NS_REPLY) subs={j.get('subs')}")
                elif t in (8, 9):
                    app.append(j)
                    log(f"  *** APP MSG: {j}")
                else:
                    log(f"  RECV type={t}: {j}")
        except socket.timeout:
            pass
    return app, hs, True

log(f"=== Test for nodeId=0x{NODE_ID:08X} ===")
log(f"Connecting to {HOST}:{PORT}...")

s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
s.settimeout(10)
s.connect((HOST, PORT))
log("Connected")

# Phase 1: Wait for device NODE_SYNC
log("\n=== Phase 1: Wait for device NS, reply, send our NS ===")
app, hs, alive = recv_loop(s, time.time() + 15, 'phase 1')
if not alive:
    log("Connection died during phase 1")
    s.close()
    sys.exit(1)

# Send our NODE_SYNC
send_json(s, {'nodeId': NODE_ID, 'type': 5, 'dest': 0, 'from': NODE_ID}, 'OUR NS')
app, hs, alive = recv_loop(s, time.time() + 8, 'after our NS')
if not alive:
    log("Connection died after our NS")
    s.close()
    sys.exit(1)

# Phase 2: Sync time
log("\n=== Phase 2: Time sync ===")
send_json(s, {'type': 4, 'dest': DEVICE_NODE_ID, 'from': NODE_ID, 'msg': {'type': 0}}, 'TIME_SYNC_REQ')
app, hs, alive = recv_loop(s, time.time() + 10, 'time sync')
if not alive:
    log("Connection died during time sync")
    s.close()
    sys.exit(1)

# Phase 3: Stable sync for 5 more seconds
log("\n=== Phase 3: Stabilize for 5s ===")
app, hs, alive = recv_loop(s, time.time() + 5, 'stabilize')
if not alive:
    log("Connection died during stabilize")
    s.close()
    sys.exit(1)
log(f"  After stabilize: {len(app)} app msgs, {len(hs)} handshake msgs")
for h in hs:
    if h.get('type') in (5, 6):
        log(f"    NS: subs={h.get('subs')} root={h.get('root')}")

# Phase 4: Send S3 with EXACT format from device captures
# [2026-09-30 CORRECTION] The two comment lines below are WRONG: the device does
# NOT broadcast a 4-char literal "S3\r"; its payload is 'S3' + CR (0x0D), which the
# JSON wire encodes as the 2-byte escape 5c 72. This script therefore sent
# 5c5c72 = a format the device never uses. (Both formats drew 0 responses, so the
# read-only verdict stands.) See analysis/26_SM_CONTROL_CONTRADICTION.md Q6.
# Device sends: {"type":8,"dest":0,"from":DEVICE_ID,"msg":"S3\r"} with msg = 'S3' + CR (JSON escape \r = 5c72)
# In Python: 'S3\r' (3 chars incl. CR) = what the device broadcasts

# Verify the exact format by checking bytes:
import json as _json
for cmd in ['S3', 'M0', 'S1']:
    test_str = f'{cmd}\\r'  # Python source: S3\r is 4 chars
    payload = _json.dumps({'type': 8, 'dest': 0, 'from': NODE_ID, 'msg': test_str}, separators=(',', ':')).encode() + b'\x00'
    expected_hex = '7b2274797065223a382c2264657374223a302c2266726f6d223a3830353330353337392c226d7367223a2253335c5c72227d00'
    # NOTE: expected_hex uses our test nodeId. What matters is the msg part.
    msg_part = _json.dumps(test_str)  # "S3\\r" with escaped backslash
    log(f"  Test {cmd}: msg string in Python = {test_str!r}, JSON-encodes to {msg_part!r}")

# Send S3 broadcast
log("\n=== Phase 4a: S3 broadcast ===")
test_s3 = f'S3\\r'  # S, 3, \, r
send_json(s, {'type': 8, 'dest': 0, 'from': NODE_ID, 'msg': test_s3}, 'S3 bcast')
app, hs, alive = recv_loop(s, time.time() + 12, 'after S3')
log(f"  After S3: {len(app)} app msgs")
for a in app:
    log(f"    {a}")

# Send S3 single to device
log("\n=== Phase 4b: S3 single to device ===")
send_json(s, {'type': 9, 'dest': DEVICE_NODE_ID, 'from': NODE_ID, 'msg': test_s3}, 'S3 single')
app, hs, alive = recv_loop(s, time.time() + 12, 'after S3 single')
log(f"  After S3 single: {len(app)} app msgs")
for a in app:
    log(f"    {a}")

# Send M0 broadcast
log("\n=== Phase 4c: M0 broadcast ===")
test_m0 = f'M0\\r'
send_json(s, {'type': 8, 'dest': 0, 'from': NODE_ID, 'msg': test_m0}, 'M0 bcast')
app, hs, alive = recv_loop(s, time.time() + 12, 'after M0')
log(f"  After M0: {len(app)} app msgs")
for a in app:
    log(f"    {a}")

# Phase 5: Long listen 30s
log("\n=== Phase 5: Long listen 30s ===")
app, hs, alive = recv_loop(s, time.time() + 30, 'long listen')
log(f"  Long listen: {len(app)} app msgs, {len(hs)} handshake msgs")
for a in app:
    log(f"    APP: {a}")
for h in hs:
    if h.get('type') in (5, 6):
        log(f"    NS: subs={h.get('subs')}")

log("\n=== Done ===")
s.close()
LOG_FILE.close()
