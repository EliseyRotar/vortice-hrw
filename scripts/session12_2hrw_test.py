#!/usr/bin/env python3
"""Quick second-HRW test: open two simultaneous connections and see
if a 2nd 'fake' HRW broadcasting S/M triggers any response from the real device."""
import socket, time, json, sys, os, random

HOST = '10.77.99.1'
PORT = 5555

# Two node IDs - one for the "first" connection, one for the "second"
NODE_A = random.randint(0x10000000, 0x7FFFFFFF) & 0xFFFFFFFF
NODE_B = random.randint(0x10000000, 0x7FFFFFFF) & 0xFFFFFFFF
while NODE_A == NODE_B or NODE_A == 0x517B4D63 or NODE_B == 0x517B4D63:
    NODE_B = random.randint(0x10000000, 0x7FFFFFFF) & 0xFFFFFFFF
DEVICE_NODE_ID = 0x517B4D63

LOG_DIR = r"<PROJECT_DIR>\captures\session12-2hrw"
os.makedirs(LOG_DIR, exist_ok=True)
LOG_FILE = open(os.path.join(LOG_DIR, f"node-A-{NODE_A:08X}-B-{NODE_B:08X}.log"), "w", encoding="utf-8")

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

def do_handshake(s, node_id, label):
    recv_all(s, time.time() + 8, f'{label} phase 1')
    send_json(s, {'nodeId': node_id, 'type': 5, 'dest': 0, 'from': node_id}, f'{label} OUR NS')
    recv_all(s, time.time() + 5, f'{label} after our NS')
    send_json(s, {'type': 4, 'dest': DEVICE_NODE_ID, 'from': node_id, 'msg': {'type': 0}}, f'{label} TIME_SYNC_REQ')
    recv_all(s, time.time() + 5, f'{label} time sync')

def recv_all(s, end, label=''):
    msgs = []
    while time.time() < end:
        try:
            data = s.recv(8192)
            if not data:
                log(f"  CONN CLOSED ({label})")
                return msgs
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
                    mt = msg.get('type') if isinstance(msg, dict) else None
                    if mt == 0:
                        nt = int(time.monotonic() * 1_000_000) & 0xFFFFFFFF
                        send_json(s, {'type': 4, 'dest': j['from'], 'from': NODE_ID_LIVE, 'msg': {'type': 1, 't0': nt}}, f'TIME_REQ')
                    elif mt == 1:
                        nt = int(time.monotonic() * 1_000_000) & 0xFFFFFFFF
                        send_json(s, {'type': 4, 'dest': j['from'], 'from': NODE_ID_LIVE, 'msg': {'type': 2, 't0': msg.get('t0', 0), 't1': nt, 't2': nt}}, f'TIME_REPLY')
                elif t == 5:
                    send_json(s, {'nodeId': NODE_ID_LIVE, 'type': 6, 'dest': j['from'], 'from': NODE_ID_LIVE}, 'NS_REPLY')
                elif t in (8, 9):
                    msgs.append(j)
                    log(f"  *** APP ({label}): {j}")
        except socket.timeout:
            pass
    return msgs

NODE_ID_LIVE = NODE_A  # Just for the helper

# Connect A
log(f"=== Test 2-HRW: A=0x{NODE_A:08X}, B=0x{NODE_B:08X} ===")
sA = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
sA.settimeout(8)
sA.connect((HOST, PORT))
log("A connected")
do_handshake(sA, NODE_A, 'A')

# Connect B
sB = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
sB.settimeout(8)
sB.connect((HOST, PORT))
log("B connected")
do_handshake(sB, NODE_B, 'B')

# Now: B broadcasts S3 (acting as a "second HRW")
log("\n=== B broadcasts S3 ===")
send_json(sB, {'type': 8, 'dest': 0, 'from': NODE_B, 'msg': 'S3\\r'}, 'B S3 bcast')
time.sleep(2)
app_A = recv_all(sA, time.time() + 5, 'A after B S3')
app_B = recv_all(sB, time.time() + 5, 'B after S3')
log(f"  A got {len(app_A)} app msgs from device")
log(f"  B got {len(app_B)} app msgs from device")

# Check A's perspective: did A receive B's S3 via device relay?
# This is the standard painlessMesh behavior (broadcast relay)
# but it tells us nothing about whether device applied it.

# Now: A also tries to send S3 (as a "first node")
log("\n=== A sends S3 too ===")
send_json(sA, {'type': 8, 'dest': 0, 'from': NODE_A, 'msg': 'S3\\r'}, 'A S3 bcast')
time.sleep(2)
app_A = recv_all(sA, time.time() + 5, 'A after A S3')
app_B = recv_all(sB, time.time() + 5, 'B after A S3')
log(f"  A got {len(app_A)} app msgs from device")
log(f"  B got {len(app_B)} app msgs from device (should receive A's S3 if relay works)")

# Now wait 30s and check if device produces any S/M (e.g., from sensor trigger or auto)
log("\n=== Long listen 30s for any device-originated S/M ===")
all_A = recv_all(sA, time.time() + 30, 'A long listen')
all_B = recv_all(sB, time.time() + 30, 'B long listen')
log(f"  A long listen: {len(all_A)} app msgs")
log(f"  B long listen: {len(all_B)} app msgs")
for a in all_A + all_B:
    log(f"    APP: {a}")

log("Done")
sA.close()
sB.close()
LOG_FILE.close()
