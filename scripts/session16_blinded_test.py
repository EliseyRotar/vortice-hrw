#!/usr/bin/env python3
"""Session 16 blinded control test sender.

Usage: python session16_blinded_test.py "S1" ["S5" ...]
Joins mesh with fresh nodeId (NODE_SYNC + TIME_SYNC), then sends each command
as type-8 broadcast exactly like the official app: {"type":8,"dest":0,
"from":NODE,"msg":"<CMD>\\r"} — one per second, with [BLIND] timestamps so the
observer can correlate what they see on the unit with what was sent.
"""
import socket, time, json, random, sys, os

HOST, PORT = '10.77.99.1', 5555
NODE_ID = random.randint(0x10000000, 0x7FFFFFFF) & 0xFFFFFFFF
while NODE_ID in (0x517B4D63, 0x12345678):
    NODE_ID = random.randint(0x10000000, 0x7FFFFFFF) & 0xFFFFFFFF

LOG = r"<PROJECT_DIR>\captures\session16-baseline\blind_test.log"
os.makedirs(os.path.dirname(LOG), exist_ok=True)

def log(msg):
    ts = time.strftime("%H:%M:%S.") + f"{int(time.time()*1000)%1000:03d}"
    line = f"[{ts}] {msg}"
    print(line, flush=True)
    with open(LOG, "a", encoding="utf-8") as f:
        f.write(line + "\n")

def frame(obj):
    return json.dumps(obj, separators=(',', ':')).encode() + b'\x00'

def drain(s, seconds):
    end = time.time() + seconds
    s.settimeout(0.5)
    while time.time() < end:
        try:
            data = s.recv(8192)
            if not data:
                return False
            for f in data.split(b'\x00'):
                if not f.strip():
                    continue
                try:
                    j = json.loads(f)
                except Exception:
                    continue
                t = j.get('type')
                if t in (8, 9):
                    log(f"  *** APP RX: {j}")
                elif t == 4:
                    m = j.get('msg', {})
                    if m.get('type') == 0:
                        s.sendall(frame({'type': 4, 'dest': j['from'], 'from': NODE_ID,
                                         'msg': {'type': 1, 't0': int(time.monotonic()*1_000_000) & 0xFFFFFFFF}}))
                elif t == 5:
                    s.sendall(frame({'nodeId': NODE_ID, 'type': 6, 'dest': j['from'], 'from': NODE_ID}))
        except socket.timeout:
            pass
    return True

cmds = sys.argv[1:] or ['S1']
log(f"=== BLINDED TEST start nodeId=0x{NODE_ID:08X} cmds={cmds} ===")
s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
s.settimeout(10)
s.connect((HOST, PORT))
log("connected")
drain(s, 10)
s.sendall(frame({'nodeId': NODE_ID, 'type': 5, 'dest': 0, 'from': NODE_ID}))
log("NS sent")
drain(s, 5)
s.sendall(frame({'type': 4, 'dest': 0x517B4D63, 'from': NODE_ID, 'msg': {'type': 0}}))
drain(s, 5)
log("handshake done, sending commands 1s apart")
for c in cmds:
    s.sendall(frame({'type': 8, 'dest': 0, 'from': NODE_ID, 'msg': f'{c}\\r'}))
    log(f">>> [BLIND] SENT {c}")
    drain(s, 3)
log("post-send listen 15s")
drain(s, 15)
log("=== BLINDED TEST end ===")
s.close()
