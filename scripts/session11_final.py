#!/usr/bin/env python3
"""Final live test: connect as a new node, observe ALL device behavior for 2 minutes."""
import socket, time, json, sys, os, random

HOST = '10.77.99.1'
PORT = 5555
NODE_ID = random.randint(0x10000000, 0x7FFFFFFF) & 0xFFFFFFFF
while NODE_ID == 0x517B4D63:
    NODE_ID = random.randint(0x10000000, 0x7FFFFFFF) & 0xFFFFFFFF
DEVICE_NODE_ID = 0x517B4D63

LOG_DIR = r"<PROJECT_DIR>\captures\session11-final"
os.makedirs(LOG_DIR, exist_ok=True)
LOG_FILE = open(os.path.join(LOG_DIR, f"final-{NODE_ID:08X}.log"), "w", encoding="utf-8")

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

def recv_all(s, end, label=''):
    msgs = []
    while time.time() < end:
        try:
            data = s.recv(8192)
            if not data:
                log(f"  CONN CLOSED during {label}")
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
                    log(f"  RECV type5: keys={list(j.keys())} subs={j.get('subs')} root={j.get('root')}")
                elif t == 6:
                    log(f"  RECV type6: keys={list(j.keys())} subs={j.get('subs')} root={j.get('root')}")
                else:
                    msgs.append(j)
                    log(f"  RECV type={t}: {j}")
        except socket.timeout:
            pass
    return msgs

log(f"=== Final live test: nodeId=0x{NODE_ID:08X} ===")
s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
s.settimeout(10)
s.connect((HOST, PORT))
log("Connected")

# Phase 1: full handshake
log("\n=== Phase 1: full handshake ===")
recv_all(s, time.time() + 12, 'phase 1')
send_json(s, {'nodeId': NODE_ID, 'type': 5, 'dest': 0, 'from': NODE_ID}, 'OUR NS')
recv_all(s, time.time() + 8, 'after our NS')
send_json(s, {'type': 4, 'dest': DEVICE_NODE_ID, 'from': NODE_ID, 'msg': {'type': 0}}, 'TIME_SYNC_REQ')
recv_all(s, time.time() + 10, 'time sync')

# Phase 2: 2-minute passive observation
log("\n=== Phase 2: PASSIVE 2-min observation ===")
log("(no sends during this period - capture everything the device does)")
msgs = recv_all(s, time.time() + 120, 'passive 2min')
log(f"  Total received during 2min: {len(msgs)} msgs")
by_type = {}
for m in msgs:
    t = m.get('type')
    by_type.setdefault(t, 0)
    by_type[t] += 1
for t, c in sorted(by_type.items()):
    log(f"  type {t}: {c}")

# Phase 3: ask device for time sync state
log("\n=== Phase 3: Time sync round trip ===")
send_json(s, {'type': 4, 'dest': DEVICE_NODE_ID, 'from': NODE_ID, 'msg': {'type': 0}}, 'TIME_SYNC_REQ')
recv_all(s, time.time() + 5, 'time sync')

# Phase 4: close
s.close()
log("Done")
LOG_FILE.close()
