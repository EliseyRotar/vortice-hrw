#!/usr/bin/env python3
"""Live test: connect to device with a fresh nodeId and observe subs[] patterns."""
import socket, time, json, random, sys, os

HOST = '10.77.99.1'
PORT = 5555
NODE_ID = random.randint(0x10000000, 0x7FFFFFFF) & 0xFFFFFFFF
while NODE_ID == 0x517B4D63 or NODE_ID == 0x12345678:
    NODE_ID = random.randint(0x10000000, 0x7FFFFFFF) & 0xFFFFFFFF
DEVICE_NODE_ID = 0x517B4D63

LOG_DIR = r"<PROJECT_DIR>\captures\session11-live-mesh"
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
                    log(f"  RECV type5 subs={j.get('subs')} dest={hex(j.get('dest', 0))}")
                elif t == 6:
                    hs.append(j)
                    log(f"  RECV type6 subs={j.get('subs')} dest={hex(j.get('dest', 0))}")
                elif t in (8, 9):
                    app.append(j)
                    log(f"  *** APP: {j}")
                else:
                    log(f"  RECV type={t}: {j}")
        except socket.timeout:
            pass
    return app, hs, True

log(f"=== Live mesh test: nodeId=0x{NODE_ID:08X} ===")
s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
s.settimeout(10)
s.connect((HOST, PORT))
log("Connected")

# 1: Handshake
log("\n=== Phase 1: Wait for NS, reply, send ours, time sync ===")
app, hs, alive = recv_loop(s, time.time() + 12, 'phase 1')
if not alive:
    sys.exit(1)

send_json(s, {'nodeId': NODE_ID, 'type': 5, 'dest': 0, 'from': NODE_ID}, 'OUR NS')
app, hs, alive = recv_loop(s, time.time() + 8, 'after our NS')
if not alive:
    sys.exit(1)

send_json(s, {'type': 4, 'dest': DEVICE_NODE_ID, 'from': NODE_ID, 'msg': {'type': 0}}, 'TIME_SYNC_REQ')
app, hs, alive = recv_loop(s, time.time() + 10, 'time sync')
if not alive:
    sys.exit(1)

# Stabilize 5s
log("\n=== Phase 2: Stabilize 5s ===")
app, hs, alive = recv_loop(s, time.time() + 5, 'stabilize')
if not alive:
    sys.exit(1)

# 3: Send several NS requests to see how device reports us
log("\n=== Phase 3: Send 5 NS requests spaced 1s, observe device replies ===")
for i in range(5):
    send_json(s, {'nodeId': NODE_ID, 'type': 5, 'dest': 0, 'from': NODE_ID}, f'NS #{i+1}')
    time.sleep(1)
app, hs, alive = recv_loop(s, time.time() + 8, 'after 5 NS')
if not alive:
    sys.exit(1)

# 4: Try S/M
log("\n=== Phase 4: S/M tests ===")
for cmd in ['S1', 'S3', 'S5', 'M0', 'M1', 'M3']:
    send_json(s, {'type': 8, 'dest': 0, 'from': NODE_ID, 'msg': f'{cmd}\\r'}, f'{cmd} bcast')
    time.sleep(0.5)
app, hs, alive = recv_loop(s, time.time() + 15, 'after S/M')
log(f"  S/M: {len(app)} app msgs")
for a in app:
    log(f"    {a}")

# 5: Long listen to see all device-originated messages
log("\n=== Phase 5: Long listen 30s, capture all device msgs ===")
app, hs, alive = recv_loop(s, time.time() + 30, 'long listen')
log(f"  Long listen: {len(app)} app msgs")
for a in app:
    log(f"    APP: {a}")

# 6: Send a forged "EVEN" or "ODD" or "MASTER" command - just to see if anything responds
log("\n=== Phase 6: Try various Vortice-specific command strings ===")
for cmd in ['EVEN', 'ODD', 'MASTER', 'SLAVE', 'PAIR', 'RESET', 'TIMER', 'BOOST', 'BOOST_ON', 'BOOST_OFF', 'FILTER', 'FILTER_RESET', 'RESTART']:
    send_json(s, {'type': 8, 'dest': 0, 'from': NODE_ID, 'msg': cmd}, f'cmd:{cmd}')
    time.sleep(0.3)
app, hs, alive = recv_loop(s, time.time() + 10, 'after cmds')
log(f"  Commands: {len(app)} app msgs")

# 7: Long listen again
log("\n=== Phase 7: Long listen 30s ===")
app, hs, alive = recv_loop(s, time.time() + 30, 'long listen 2')
log(f"  Long listen 2: {len(app)} app msgs")
for a in app:
    log(f"    APP: {a}")

log("Done")
s.close()
LOG_FILE.close()
