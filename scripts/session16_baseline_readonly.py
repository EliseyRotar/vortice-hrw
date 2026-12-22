#!/usr/bin/env python3
"""Session 16 read-only baseline: fresh nodeId join, handshake, observe only.

No actuator strings (S*/M*) are ever sent. Verifies:
- TCP 5555 reachable, NUL-framed JSON
- NODE_SYNC (type 5/6) behavior + device subs[] census
- TIME_SYNC (type 4) round trips (auto-replies, passive capture)
- any device-originated type 8/9 app messages (S/M census)
"""
import socket, time, json, random, sys, os

HOST = '10.77.99.1'
PORT = 5555
NODE_ID = random.randint(0x10000000, 0x7FFFFFFF) & 0xFFFFFFFF
while NODE_ID in (0x517B4D63, 0x12345678):
    NODE_ID = random.randint(0x10000000, 0x7FFFFFFF) & 0xFFFFFFFF
DEVICE_NODE_ID = 0x517B4D63

LOG_DIR = r"<PROJECT_DIR>\captures\session16-baseline"
os.makedirs(LOG_DIR, exist_ok=True)
LOG_FILE = open(os.path.join(LOG_DIR, f"readonly-{NODE_ID:08X}.log"), "w", encoding="utf-8")

app_msgs = []
hs_msgs = []
ts_msgs = []
closed_flag = [False]

def log(msg):
    ts = time.strftime("%H:%M:%S.") + f"{int(time.time()*1000)%1000:03d}"
    line = f"[{ts}] {msg}"
    print(line, flush=True)
    LOG_FILE.write(line + "\n")
    LOG_FILE.flush()

def send_json(s, obj, label=''):
    payload = json.dumps(obj, separators=(',', ':')).encode() + b'\x00'
    s.sendall(payload)
    log(f"  SENT {label}")

def recv_loop(s, end, label=''):
    while time.time() < end:
        try:
            data = s.recv(8192)
            if not data:
                log(f"  CONN CLOSED during {label}")
                closed_flag[0] = True
                return
            for f in data.split(b'\x00'):
                if not f.strip():
                    continue
                try:
                    j = json.loads(f)
                except Exception:
                    log(f"  NON-JSON FRAME: {f[:200]!r}")
                    continue
                t = j.get('type')
                if t == 4:
                    ts_msgs.append(j)
                    m = j.get('msg', {})
                    mt = m.get('type')
                    if mt == 0:
                        nt = int(time.monotonic() * 1_000_000) & 0xFFFFFFFF
                        send_json(s, {'type': 4, 'dest': j['from'], 'from': NODE_ID,
                                      'msg': {'type': 1, 't0': nt}}, 'TIME_REQ')
                    elif mt == 1:
                        nt1 = int(time.monotonic() * 1_000_000) & 0xFFFFFFFF
                        nt2 = int(time.monotonic() * 1_000_000) & 0xFFFFFFFF
                        send_json(s, {'type': 4, 'dest': j['from'], 'from': NODE_ID,
                                      'msg': {'type': 2, 't0': m.get('t0', 0),
                                              't1': nt1, 't2': nt2}}, 'TIME_REPLY')
                    else:
                        log(f"  RECV type4 sub={mt}: {j}")
                elif t == 5:
                    send_json(s, {'nodeId': NODE_ID, 'type': 6, 'dest': j['from'],
                                  'from': NODE_ID}, 'NS_REPLY')
                    hs_msgs.append(j)
                    log(f"  RECV type5 subs={j.get('subs')} dest={hex(j.get('dest', 0))}")
                elif t == 6:
                    hs_msgs.append(j)
                    log(f"  RECV type6 subs={j.get('subs')} dest={hex(j.get('dest', 0))}")
                elif t in (8, 9):
                    app_msgs.append(j)
                    log(f"  *** APP: {j}")
                else:
                    log(f"  RECV type={t}: {j}")
        except socket.timeout:
            pass

log(f"=== Session16 read-only baseline: nodeId=0x{NODE_ID:08X} ===")
s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
s.settimeout(10)
t_conn = time.time()
s.connect((HOST, PORT))
log(f"Connected to {HOST}:{PORT} (took {time.time()-t_conn:.2f}s)")

# Phase 1: passive handshake observe
log("\n=== Phase 1: passive handshake 12s ===")
recv_loop(s, time.time() + 12, 'phase1')
if closed_flag[0]:
    sys.exit(1)

# send our NS once (session-layer membership, still non-actuator)
send_json(s, {'nodeId': NODE_ID, 'type': 5, 'dest': 0, 'from': NODE_ID}, 'OUR NS')
recv_loop(s, time.time() + 8, 'after NS')
if closed_flag[0]:
    sys.exit(1)

# one time-sync request (session layer)
send_json(s, {'type': 4, 'dest': DEVICE_NODE_ID, 'from': NODE_ID,
              'msg': {'type': 0}}, 'TIME_SYNC_REQ')
recv_loop(s, time.time() + 10, 'tsync')
if closed_flag[0]:
    sys.exit(1)

# Phase 2: observe 5 spaced NS replies (device subs view of us)
log("\n=== Phase 2: 5 spaced NS, observe device view ===")
for i in range(5):
    send_json(s, {'nodeId': NODE_ID, 'type': 5, 'dest': 0, 'from': NODE_ID}, f'NS #{i+1}')
    time.sleep(1)
recv_loop(s, time.time() + 8, 'after NS x5')

# Phase 3: long passive listen for device-originated app traffic / broadcasts
log("\n=== Phase 3: long passive listen 60s ===")
recv_loop(s, time.time() + 60, 'long listen')

log("\n=== SUMMARY ===")
log(f"session msgs (type5/6): {len(hs_msgs)}")
for h in hs_msgs:
    log(f"  subs={h.get('subs')} from={hex(h.get('from',0))} dest={hex(h.get('dest',0))}")
log(f"time-sync msgs (type4): {len(ts_msgs)}")
log(f"app msgs (type8/9): {len(app_msgs)}")
for a in app_msgs:
    log(f"  {a}")
log("Done")
s.close()
LOG_FILE.close()
